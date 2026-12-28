import os
import logging
import math
from datetime import datetime, timezone
from typing import List, Dict, Optional, Tuple

import httpx
from fuzzywuzzy import fuzz
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app import models


logger = logging.getLogger("polyquant.scanner")

POLYMARKET_URL = os.getenv("POLYMARKET_GAMMA_URL", "https://gamma-api.polymarket.com")
KALSHI_URL = os.getenv("KALSHI_API_URL", "https://api.elections.kalshi.com/trade-api/v2")
ARB_THRESHOLD = float(os.getenv("ARBITRAGE_SPREAD_THRESHOLD", "0.06"))
EDGE_THRESHOLD = float(os.getenv("EDGE_THRESHOLD_X_CARD", "8.2"))
CATEGORIES = ["tech", "ai", "crypto"]


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


async def fetch_polymarket_markets(client: httpx.AsyncClient) -> List[Dict]:
    markets = []
    for cat in CATEGORIES:
        try:
            resp = await client.get(
                f"{POLYMARKET_URL}/markets",
                params={"category": cat, "active": "true", "limit": 100},
                timeout=20,
            )
            if resp.status_code == 200:
                for m in resp.json():
                    markets.append(_normalize_polymarket(m))
        except Exception as e:
            logger.warning(f"Polymarket fetch failed for {cat}: {e}")
    return markets


def _normalize_polymarket(m: Dict) -> Dict:
    try:
        prob = float(m.get("lastTradePrice") or m.get("probability") or 0)
    except Exception:
        prob = 0.0
    try:
        vol = float(m.get("volume24h") or m.get("volume") or 0)
    except Exception:
        vol = 0.0
    try:
        liq = float(m.get("liquidity") or 0)
    except Exception:
        liq = 0.0
    return {
        "market_id": str(m.get("id") or m.get("conditionId") or ""),
        "platform": "polymarket",
        "question": m.get("question") or m.get("title") or "",
        "probability": max(0.0, min(1.0, prob)),
        "volume_24h": vol,
        "liquidity": liq,
        "tags": m.get("tags") or [],
    }


async def fetch_kalshi_markets(client: httpx.AsyncClient) -> List[Dict]:
    markets = []
    try:
        resp = await client.get(f"{KALSHI_URL}/markets", params={"limit": 200}, timeout=20)
        if resp.status_code == 200:
            for m in resp.json().get("markets", []):
                markets.append(_normalize_kalshi(m))
    except Exception as e:
        logger.warning(f"Kalshi fetch failed: {e}")
    return markets


def _normalize_kalshi(m: Dict) -> Dict:
    try:
        yes_bid = float(m.get("yes_bid") or 0)
        yes_ask = float(m.get("yes_ask") or 0)
        prob = ((yes_bid + yes_ask) / 2) / 100.0 if (yes_bid or yes_ask) else 0.0
    except Exception:
        prob = 0.0
    try:
        vol = float(m.get("volume") or 0)
    except Exception:
        vol = 0.0
    return {
        "market_id": str(m.get("ticker") or m.get("id") or ""),
        "platform": "kalshi",
        "question": m.get("title") or m.get("subtitle") or "",
        "probability": max(0.0, min(1.0, prob)),
        "volume_24h": vol,
        "liquidity": float(m.get("open_interest") or 0),
    }


def fuzzy_match(poly: List[Dict], kalshi: List[Dict]) -> List[Tuple[Dict, Dict, float]]:
    matches = []
    for p in poly:
        for k in kalshi:
            score = fuzz.token_set_ratio(p["question"], k["question"]) / 100.0
            if score >= 0.75:
                matches.append((p, k, score))
    best = {}
    for p, k, score in matches:
        if p["market_id"] not in best or score > best[p["market_id"]][2]:
            best[p["market_id"]] = (p, k, score)
    return list(best.values())


def compute_edge_score(poly_prob, kalshi_prob, volume_24h, liquidity):
    spread = abs(poly_prob - kalshi_prob)
    if liquidity and liquidity > 0:
        ratio = volume_24h / liquidity
    else:
        ratio = volume_24h / 1.0
    vol_liq = min(1.0, math.log1p(ratio) / math.log1p(100))
    edge = spread * 5.0 + vol_liq * 3.0 + min(spread, 0.5) * 2.0
    edge = max(0.0, min(10.0, edge))
    return spread, vol_liq, edge


async def scan_once() -> List[Dict]:
    results: List[Dict] = []
    db = SessionLocal()
    try:
        async with httpx.AsyncClient() as client:
            poly, kalshi = await _gather(client)

        matches = fuzzy_match(poly, kalshi)
        for p, k, score in matches:
            spread, vol_liq, edge = compute_edge_score(
                p["probability"], k["probability"], p["volume_24h"], p["liquidity"]
            )
            combined = {
                "market_id": p["market_id"],
                "question": p["question"],
                "polymarket_prob": p["probability"],
                "kalshi_prob": k["probability"],
                "spread": spread,
                "volume_24h": p["volume_24h"],
                "liquidity": p["liquidity"],
                "edge_score": edge,
                "fuzzy_score": score,
                "is_pro_card": edge >= EDGE_THRESHOLD or spread > ARB_THRESHOLD,
                "updated_at": _now_iso(),
                "source": "poly+kalshi",
            }
            results.append(combined)

            db.add(models.MarketSnapshot(
                market_id=p["market_id"], platform="polymarket",
                probability=p["probability"], volume_24h=p["volume_24h"],
                liquidity=p["liquidity"], edge_score=edge,
            ))
            db.add(models.MarketSnapshot(
                market_id=k["market_id"], platform="kalshi",
                probability=k["probability"], volume_24h=k["volume_24h"],
                liquidity=k["liquidity"], edge_score=edge,
            ))

        db.commit()
        logger.info(f"Scan complete: {len(results)} matched markets")
    except Exception as e:
        logger.exception(f"Scan failed: {e}")
        db.rollback()
    finally:
        db.close()
    return results


async def _gather(client: httpx.AsyncClient) -> Tuple[List[Dict], List[Dict]]:
    import asyncio
    poly_task = asyncio.create_task(fetch_polymarket_markets(client))
    kalshi_task = asyncio.create_task(fetch_kalshi_markets(client))
    poly, kalshi = await asyncio.gather(poly_task, kalshi_task, return_exceptions=True)
    if isinstance(poly, Exception):
        poly = []
    if isinstance(kalshi, Exception):
        kalshi = []
    return poly, kalshi
