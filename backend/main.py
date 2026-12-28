"""PolyQuant backend — FastAPI entry point for Render."""
import asyncio
from dotenv import load_dotenv
load_dotenv()
import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("polyquant")

app = FastAPI(title="PolyQuant API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

# Background scanner loop (5 minutes) + daily digest + chart card watcher
SCAN_INTERVAL = int(os.getenv("SCAN_INTERVAL_MINUTES", "5"))
EDGE_THRESHOLD = float(os.getenv("EDGE_THRESHOLD_X_CARD", "8.2"))
OWNER_CHAT_ID = os.getenv("OWNER_TELEGRAM_CHAT_ID", "")


async def _scanner_loop():
    from app.services.scanner import scan_once
    from app.services.telegram import send_pro_alerts, send_free_digest
    from app.services.cards import send_chart_card
    from app.database import SessionLocal
    from app import models
    from datetime import datetime, timezone

    last_digest = None
    while True:
        try:
            data = await scan_once()
            if data:
                db = SessionLocal()
                try:
                    pro_threshold = float(os.getenv("PRO_ALERT_MIN_EDGE", "8.0"))
                    await send_pro_alerts(data, min_edge=pro_threshold)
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
            logger.exception(f"Scanner loop error: {e}")
        await asyncio.sleep(SCAN_INTERVAL * 60)


@app.on_event("startup")
async def _startup():
    asyncio.create_task(_scanner_loop())
    logger.info("PolyQuant scanner loop started")


@app.get("/")
def root():
    return {"service": "polyquant", "status": "ok", "docs": "/docs"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("API_PORT", "8000")))
