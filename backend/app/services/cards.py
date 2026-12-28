import os
import io
import logging

from PIL import Image, ImageDraw, ImageFont
import httpx

logger = logging.getLogger("polyquant.cards")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
OWNER_TELEGRAM_CHAT_ID = os.getenv("OWNER_TELEGRAM_CHAT_ID", "")
TELEGRAM_SEND_PHOTO = (
    f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    if TELEGRAM_BOT_TOKEN else ""
)

W, H = 1200, 675
BG = "#0f0f14"
CARD = "#1a1a26"
ACCENT = "#6366f1"
ACCENT2 = "#a855f7"
TEXT = "#e2e8f0"
MUTED = "#94a3b8"


def _font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf" if bold else "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_chart_card(market: dict) -> bytes:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle([40, 40, W - 40, H - 40], radius=32, fill=CARD, outline="#334155", width=2)

    draw.text((70, 60), "POLYQUANT AI", fill=ACCENT, font=_font(24, bold=True))
    draw.text((70, 92), "Cross-Platform Arbitrage Signal", fill=MUTED, font=_font(16))

    edge = market.get("edge_score", 0)
    badge_text = f"EDGE SCORE {edge:.1f}/10"
    badge_w = draw.textlength(badge_text, font=_font(20, bold=True)) + 32
    draw.rounded_rectangle([W - 40 - badge_w, 56, W - 40, 104], radius=16, fill=(16, 185, 129), outline=(16, 185, 129), width=2)
    draw.text((W - 40 - badge_w + 16, 70), badge_text, fill="#10b981", font=_font(20, bold=True))

    question = market.get("question", "Untitled Market")
    q_font = _font(30, bold=True)
    max_w = W - 140
    lines = []
    cur = ""
    for word in question.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=q_font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    lines = lines[:2]
    y = 150
    for line in lines:
        draw.text((70, y), line, fill=TEXT, font=q_font)
        y += 42

    p_prob = market.get("polymarket_prob", 0) * 100
    k_prob = market.get("kalshi_prob", 0) * 100
    bar_y = 300
    bar_h = 44
    bar_max_w = 560
    gap = 30

    def draw_bar(x, label, color, pct):
        draw.text((x, bar_y - 34), label, fill=MUTED, font=_font(18, bold=True))
        draw.rounded_rectangle([x, bar_y, x + bar_max_w, bar_y + bar_h], radius=8, fill="#242430")
        fill_w = int((pct / 100) * bar_max_w)
        if fill_w > 0:
            draw.rounded_rectangle([x, bar_y, x + fill_w, bar_y + bar_h], radius=8, fill=color)
        draw.text((x + bar_max_w + 12, bar_y + 6), f"{pct:.1f}%", fill=TEXT, font=_font(18, bold=True))

    draw_bar(70, "Polymarket", ACCENT, p_prob)
    draw_bar(70 + bar_max_w + gap, "Kalshi", ACCENT2, k_prob)

    spread = abs(p_prob - k_prob)
    spread_text = f"SPREAD {spread:.1f}%"
    sw = draw.textlength(spread_text, font=_font(18, bold=True)) + 24
    draw.rounded_rectangle([70, bar_y + 70, 70 + sw, bar_y + 112], radius=10, fill=(99, 102, 241), outline=(99, 102, 241), width=1)
    draw.text((70 + 12, bar_y + 80), spread_text, fill=(165, 180, 255), font=_font(18, bold=True))

    vol = market.get("volume_24h", 0)
    liq = market.get("liquidity", 0)
    stats_text = f"Vol 24h: ${vol:,.0f}   Liquidity: ${liq:,.0f}"
    draw.text((70, bar_y + 130), stats_text, fill=MUTED, font=_font(16))

    draw.line([70, H - 80, W - 40, H - 80], fill="#334155", width=1)
    draw.text((70, H - 64), "PolyQuant AI  •  Free tier forever  •  Pro 15 USDC/mo on Polygon", fill=MUTED, font=_font(14))
    wm = "POLYQUANT.AI"
    draw.text((W - 40 - draw.textlength(wm, font=_font(14, bold=True)), H - 64), wm, fill=ACCENT, font=_font(14, bold=True))

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    buf.seek(0)
    return buf.read()


async def send_chart_card(market: dict) -> dict:
    if not TELEGRAM_BOT_TOKEN or not OWNER_TELEGRAM_CHAT_ID:
        logger.warning("Telegram not configured; skipping chart card")
        return {"ok": False, "detail": "Telegram not configured"}

    png_bytes = render_chart_card(market)

    caption = (
        "🚨 PolyQuant Alpha Signal\n\n"
        f"{market.get('question','')}\n\n"
        f"Polymarket: {market.get('polymarket_prob',0)*100:.1f}%  |  "
        f"Kalshi: {market.get('kalshi_prob',0)*100:.1f}%\n"
        f"Edge Score: {market.get('edge_score',0):.1f}/10\n"
        f"Spread: {abs(market.get('polymarket_prob',0)-market.get('kalshi_prob',0))*100:.1f}%\n\n"
        "#PolyQuant #PredictionMarkets #Arbitrage #Polymarket #Kalshi\n"
        "Copy this to X in 1 click."
    )

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            files = {"photo": ("chart.png", png_bytes, "image/png")}
            data = {"chat_id": OWNER_TELEGRAM_CHAT_ID, "caption": caption}
            resp = await client.post(TELEGRAM_SEND_PHOTO, data=data, files=files)
            if resp.status_code == 200:
                logger.info("Chart card sent to owner Telegram")
                return {"ok": True, "detail": "Chart card sent"}
            logger.warning(f"Telegram sendPhoto failed: {resp.status_code} {resp.text}")
            return {"ok": False, "detail": f"Telegram error {resp.status_code}"}
    except Exception as e:
        logger.exception(f"Failed to send chart card: {e}")
        return {"ok": False, "detail": str(e)}
