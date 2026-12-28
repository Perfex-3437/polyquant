from web3 import Web3
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app import models


POLYGON_RPC_URL = "https://polygon-rpc.com"
OWNER_WALLET = "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359"
USDC_CONTRACT = "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359"
PRO_PRICE_USDC = 15000000  # 15 * 10^6 (6 decimals)
PRO_DAYS = 30

TRANSFER_TOPIC = Web3.keccak(text="Transfer(address,address,uint256)").hex()

_web3 = None


def get_web3():
    global _web3
    if _web3 is None:
        _web3 = Web3(Web3.HTTPProvider(POLYGON_RPC_URL, request_kwargs={"timeout": 30}))
    return _web3


def verify_payment(tx_hash: str, wallet_address: str):
    w3 = get_web3()
    try:
        tx = w3.eth.get_transaction(tx_hash)
    except Exception as e:
        return {"ok": False, "detail": "Transaction not found on Polygon", "amount_usdc": None}

    if tx is None:
        return {"ok": False, "detail": "Transaction not found on Polygon", "amount_usdc": None}

    try:
        receipt = w3.eth.get_transaction_receipt(tx_hash)
    except Exception as e:
        return {"ok": False, "detail": "Receipt not available yet", "amount_usdc": None}

    if receipt is None:
        return {"ok": False, "detail": "Receipt not available yet", "amount_usdc": None}

    if getattr(receipt, "status", None) != 1:
        return {"ok": False, "detail": "Transaction did not succeed (status != 1)", "amount_usdc": None}

    db = SessionLocal()
    try:
        existing = db.query(models.Payment).filter(models.Payment.tx_hash == tx_hash).first()
        if existing:
            return {"ok": False, "detail": "Transaction hash already redeemed", "amount_usdc": None}

        owner_checksum = Web3.to_checksum_address(OWNER_WALLET)
        usdc_checksum = Web3.to_checksum_address(USDC_CONTRACT)

        transfer_found = False
        amount = 0
        for log in receipt.logs:
            try:
                log_address = Web3.to_checksum_address(log.address)
            except Exception:
                continue
            if log_address != usdc_checksum:
                continue
            if not log.topics or len(log.topics) < 3:
                continue
            if log.topics[0].hex() != TRANSFER_TOPIC:
                continue

            to_topic_hex = log.topics[2].hex()
            to_address = "0x" + to_topic_hex[-40:]
            try:
                to_address = Web3.to_checksum_address(to_address)
            except Exception:
                continue
            if to_address.lower() != owner_checksum.lower():
                continue

            try:
                amount = int(log.data, 16) if isinstance(log.data, str) else int(log.data.hex(), 16)
            except Exception:
                amount = 0
            transfer_found = True
            break

        if not transfer_found:
            return {"ok": False, "detail": "No matching USDC transfer to owner wallet found", "amount_usdc": None}

        if amount < PRO_PRICE_USDC:
            return {
                "ok": False,
                "detail": f"Amount {amount / 1e6} USDC < required {PRO_PRICE_USDC / 1e6} USDC",
                "amount_usdc": amount / 1e6,
            }

        payment = models.Payment(
            tx_hash=tx_hash,
            wallet_address=Web3.to_checksum_address(wallet_address),
            amount_usdc=amount / 1e6,
        )
        db.add(payment)

        from datetime import datetime, timedelta, timezone
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(days=PRO_DAYS)
        wallet = db.query(models.Wallet).filter(
            models.Wallet.wallet_address == Web3.to_checksum_address(wallet_address)
        ).first()
        if wallet:
            wallet.tier = "pro"
            wallet.expires_at = expires_at
        else:
            wallet = models.Wallet(
                wallet_address=Web3.to_checksum_address(wallet_address),
                tier="pro",
                expires_at=expires_at,
            )
            db.add(wallet)

        db.commit()
        return {"ok": True, "detail": "Payment verified; Pro activated for 30 days", "amount_usdc": amount / 1e6}
    finally:
        db.close()
