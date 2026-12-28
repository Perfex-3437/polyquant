from fastapi import APIRouter, Header, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

from app.database import SessionLocal, init_db, get_db
from app import models
from app.services.payment import verify_payment
from app.services.scanner import scan_once
from app.services.telegram import send_pro_alerts, send_free_digest
from app.services.cards import send_chart_card

router = APIRouter()


class VerifyPaymentRequest(BaseModel):
    tx_hash: str
    wallet_address: str


class WhitelistRequest(BaseModel):
    wallet_address: str
    days: int = 30


class AlertSettingsRequest(BaseModel):
    min_edge_score: Optional[float] = None


def get_db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _wallet_to_status(wallet: Optional[models.Wallet]) -> Dict[str, Any]:
    if not wallet:
        return {"tier": "free", "expires_at": None, "alert_settings": {}}
    settings = {}
    if wallet.alert_settings:
        import json
        try:
            settings = json.loads(wallet.alert_settings)
        except Exception:
            settings = {}
    return {
        "tier": wallet.tier,
        "expires_at": wallet.expires_at.isoformat() if wallet.expires_at else None,
        "alert_settings": settings,
    }


def _is_pro_active(wallet: Optional[models.Wallet]) -> bool:
    if not wallet or wallet.tier != "pro":
        return False
    if wallet.expires_at and wallet.expires_at.tzinfo is None:
        wallet.expires_at = wallet.expires_at.replace(tzinfo=timezone.utc)
    if wallet.expires_at and wallet.expires_at < datetime.now(timezone.utc):
        return False
    return True


@router.on_event("startup")
def _startup():
    init_db()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/api/markets")
def markets(x_wallet_address: Optional[str] = Header(None), db: Session = Depends(get_db_session)):
    init_db()
    from app.services.scanner import scan_once
    import asyncio
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    data = loop.run_until_complete(scan_once())

    wallet = None
    if x_wallet_address:
        wallet = db.query(models.Wallet).filter(
            models.Wallet.wallet_address == x_wallet_address
        ).first()
    is_pro = _is_pro_active(wallet)

    free_markets = [m for m in data if not m.get("is_pro_card")]
    pro_cards = [m for m in data if m.get("is_pro_card")][:3]

    response = {
        "markets": free_markets,
        "pro_cards_redacted": len(pro_cards),
        "pro_cards": pro_cards if is_pro else [
            {"market_id": m["market_id"], "question": "Pro Alpha (locked)", "edge_score": None,
             "polymarket_prob": None, "kalshi_prob": None, "is_pro_card": True}
            for m in pro_cards
        ],
        "is_pro": is_pro,
    }
    return response


@router.get("/api/status/{wallet_address}")
def status(wallet_address: str, db: Session = Depends(get_db_session)):
    init_db()
    wallet = db.query(models.Wallet).filter(
        models.Wallet.wallet_address == wallet_address
    ).first()
    return _wallet_to_status(wallet)


@router.post("/api/verify-payment")
def verify_payment_endpoint(req: VerifyPaymentRequest, db: Session = Depends(get_db_session)):
    init_db()
    result = verify_payment(req.tx_hash, req.wallet_address)
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result.get("detail", "Verification failed"))
    return result


@router.post("/api/admin/whitelist")
def admin_whitelist(
    req: WhitelistRequest,
    x_admin_secret: Optional[str] = Header(None),
    db: Session = Depends(get_db_session),
):
    init_db()
    import os
    admin_secret = os.getenv("ADMIN_SECRET", "change-me-admin-secret")
    if x_admin_secret != admin_secret:
        raise HTTPException(status_code=401, detail="Invalid admin secret")

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=req.days)
    wallet = db.query(models.Wallet).filter(
        models.Wallet.wallet_address == req.wallet_address
    ).first()
    if wallet:
        wallet.tier = "pro"
        wallet.expires_at = expires_at
    else:
        wallet = models.Wallet(
            wallet_address=req.wallet_address,
            tier="pro",
            expires_at=expires_at,
        )
        db.add(wallet)
    db.commit()
    return {"ok": True, "wallet_address": req.wallet_address, "tier": "pro", "expires_at": expires_at.isoformat()}


@router.post("/api/alerts/{wallet_address}")
def save_alert_settings(
    wallet_address: str,
    req: AlertSettingsRequest,
    db: Session = Depends(get_db_session),
):
    init_db()
    wallet = db.query(models.Wallet).filter(
        models.Wallet.wallet_address == wallet_address
    ).first()
    if not wallet:
        wallet = models.Wallet(wallet_address=wallet_address, tier="free")
        db.add(wallet)
    import json
    wallet.alert_settings = json.dumps({"min_edge_score": req.min_edge_score or 8.0})
    db.commit()
    return {"ok": True}


@router.post("/api/telegram/link")
def link_telegram(
    wallet_address: str,
    chat_id: str,
    db: Session = Depends(get_db_session),
):
    init_db()
    wallet = db.query(models.Wallet).filter(
        models.Wallet.wallet_address == wallet_address
    ).first()
    if not wallet:
        wallet = models.Wallet(wallet_address=wallet_address, tier="free")
        db.add(wallet)
    wallet.telegram_chat_id = chat_id
    db.commit()
    return {"ok": True}


@router.post("/api/scan")
def manual_scan():
    import asyncio
    data = asyncio.run(scan_once())
    return {"ok": True, "count": len(data)}


@router.post("/api/send-chart-card")
def send_owner_chart_card(market: Dict[str, Any]):
    import asyncio
    result = asyncio.run(send_chart_card(market))
    return result


@router.post("/api/send-pro-alerts")
def send_pro_alerts_endpoint(markets: List[Dict[str, Any]]):
    import asyncio
    asyncio.run(send_pro_alerts(markets))
    return {"ok": True}


@router.post("/api/send-free-digest")
def send_free_digest_endpoint(market: Dict[str, Any]):
    import asyncio
    asyncio.run(send_free_digest(market))
    return {"ok": True}
