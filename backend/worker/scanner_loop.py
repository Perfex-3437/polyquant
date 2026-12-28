"""Standalone worker entrypoint (optional, for Render worker service)."""
import asyncio
import os
import logging
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("polyquant.worker")

from app.services.scanner import scan_once
from app.services.telegram import send_pro_alerts, send_free_digest
from app.services.cards import send_chart_card
from app.database import SessionLocal

SCAN_INTERVAL = int(os.getenv("SCAN_INTERVAL_MINUTES", "5"))
EDGE_THRESHOLD = float(os.getenv("EDGE_THRESHOLD_X_CARD", "8.2"))
OWNER_CHAT_ID = os.getenv("OWNER_TELEGRAM_CHAT_ID", "")


async def main():
    last_digest = None
    while True:
        try:
            data = await scan_once()
            if data:
                db = SessionLocal()
                try:
                    await send_pro_alerts(data, min_edge=float(os.getenv("PRO_ALERT_MIN_EDGE", "8.0")))
                finally:
                    db.close()

                top = max(data, key=lambda m: m.get("edge_score", 0))
                if top.get("edge_score", 0) >= EDGE_THRESHOLD and OWNER_CHAT_ID:
                    await send_chart_card(top)

                now = datetime.now(timezone.utc)
                if last_digest is None or (now - last_digest).total_seconds() >= 24 * 3600:
                    await send_free_digest(top)
                    last_digest = now
        except Exception as e:
            logger.exception(f"Worker error: {e}")
        await asyncio.sleep(SCAN_INTERVAL * 60)


if __name__ == "__main__":
    asyncio.run(main())
