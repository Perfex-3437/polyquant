import os
import logging
import json
from datetime import datetime, timezone
from typing import List, Optional

import httpx
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app import models


logger = logging.getLogger("polyquant.telegram")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_SEND_MESSAGE = (
    f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    if TELEGRAM_BOT_TOKEN else ""
)
PRO_ALERT_COOLDOWN_HOURS = int(os.getenv("PRO_ALERT_COOLDOWN_HOURS", "2"))
FREE_DIGEST_HOURS = int(os.getenv("FREE_DIGEST_HOURS", "24"))


def _can_send(db: Session, market_id: str, chat_id: Optional[str], cooldown_hours: int) -> bool:
    if not chat_id:
        return False
    row = db.query(models.AlertCooldown).filter(
        models.AlertCooldown.market_id == market_id,
        models.AlertCooldown.chat_id == chat_id,
    ).first()
    if not row:
        return True
    if not row.last_sent:
        return True
    elapsed = datetime.now(timezone.utc) - row.last_sent.replace(tzinfo=timezone.utc)
    return elapsed.total_seconds() >= cooldown_hours * 3600


def _record_send(db: Session, market_id: str, chat_id: str):
    row = db.query(models.AlertCooldown).filter(
        models.AlertCooldown.market_id == market_id,
        models.AlertCooldown.chat_id == chat_id,
    ).first()
    now = datetime.now(timezone.utc)
    if row:
        row.last_sent = now
        row.updated_at = now
    else:
        db.add(models.AlertCooldown(market_id=market_id, chat_id=chat_id, last_sent=now))


async def send_message(chat_id: str, text: str) -> dict:
    if not TELEGRAM_BOT_TOKEN:
        return {"ok": False, "detail": "Telegram bot not configured"}
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.post(
                TELEGRAM_SEND_MESSAGE,
                data={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"},
            )
            if resp.status_code == 200:
                return {"ok": True}
            return {"ok": False, "detail": f"HTTP {resp.status_code}"}
    except Exception as e:
        logger.exception(f"Telegram send failed: {e}")
        return {"ok": False, "detail": str(e)}


async def send_pro_alerts(markets: List[dict], min_edge: float = 8.0):
    db = SessionLocal()
    try:
        pro_wallets = db.query(models.Wallet).filter(
            models.Wallet.tier == "pro",
            models.Wallet.telegram_chat_id.isnot(None),
        ).all()
        if not pro_wallets:
            return

        now = datetime.now(timezone.utc)
        for wallet in pro_wallets:
            settings = {}
            if wallet.alert_settings:
                try:
                    settings = json.loads(wallet.alert_settings)
                except Exception:
                    settings = {}
            wallet_min_edge = float(settings.get("min_edge_score", min_edge))

            for m in markets:
                if m.get("edge_score", 0) < wallet_min_edge:
                    continue
                chat_id = wallet.telegram_chat_id
                if not _can_send(db, m["market_id"], chat_id, PRO_ALERT_COOLDOWN_HOURS):
                    continue
                text = (
                    f"🔥 *PolyQuant Pro Alert*\n"
                    f"*{m.get('question','')}*\n"
                    f"Edge: {m.get('edge_score',0):.1f}/10  |  "
                    f"Poly: {m.get('polymarket_prob',0)*100:.1f}%  |  "
                    f"Kalshi: {m.get('kalshi_prob',0)*100:.1f}%\n"
                    f"Spread: {abs(m.get('polymarket_prob',0)-m.get('kalshi_prob',0))*100:.1f}%\n"
                    f"_{now.strftime('%H:%M UTC')}_"
                )
                res = await send_message(chat_id, text)
                if res.get("ok"):
                    _record_send(db, m["market_id"], chat_id)
        db.commit()
    finally:
        db.close()


async def send_free_digest(top_market: Optional[dict]):
    if not top_market:
        return
    db = SessionLocal()
    try:
        free_wallets = db.query(models.Wallet).filter(
            models.Wallet.tier == "free",
            models.Wallet.telegram_chat_id.isnot(None),
        ).all()
        if not free_wallets:
            return

        text = (
            f"📬 *PolyQuant Daily Digest (Free)*\n"
            f"Top mover: *{top_market.get('question','')}*\n"
            f"Edge: {top_market.get('edge_score',0):.1f}/10  |  "
            f"Poly: {top_market.get('polymarket_prob',0)*100:.1f}%  |  "
            f"Kalshi: {top_market.get('kalshi_prob',0)*100:.1f}%\n\n"
            f"Upgrade to Pro (15 USDC/mo) for real-time alerts & arbitrage cards."
        )
        for wallet in free_wallets:
            chat_id = wallet.telegram_chat_id
            if not _can_send(db, "daily", chat_id, FREE_DIGEST_HOURS):
                continue
            res = await send_message(chat_id, text)
            if res.get("ok"):
                _record_send(db, "daily", chat_id)
        db.commit()
    finally:
        db.close()
