# PolyQuant — Prediction Market Intelligence

PolyQuant is a free-tier, full-stack prediction-market intelligence platform that scans
Polymarket + Kalshi every 5 minutes, computes cross-platform arbitrage spreads and an
AI Edge Score (0–10), logs historical ticks, and delivers alerts + X-ready chart cards
via Telegram — all at $0 infrastructure cost.

## Folder Structure

```
polyquant/
├── frontend/                      # React + Vite + Tailwind (deploy to Vercel)
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── index.css
│   │   ├── components/
│   │   │   ├── PricingBanner.jsx     # Free ($0) vs Pro (15 USDC/mo) side-by-side
│   │   │   ├── PricingModal.jsx      # USDC payment + verify flow
│   │   │   ├── WalletConnect.jsx
│   │   │   ├── MarketsFeed.jsx
│   │   │   ├── MarketCard.jsx
│   │   │   └── TelegramLink.jsx
│   │   ├── hooks/
│   │   │   ├── useWallet.js
│   │   │   └── useMarkets.js
│   │   └── lib/
│   │       └── api.js
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   ├── vercel.json
│   └── .env.example
├── backend/                       # FastAPI + Python 3.11 (deploy to Render)
│   ├── main.py                    # FastAPI app + background scanner loop
│   ├── worker/
│   │   └── scanner_loop.py        # Optional standalone worker
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py          # /health, /api/markets, /api/status,
│   │   │                         # /api/verify-payment, /api/admin/whitelist
│   │   ├── services/
│   │   │   ├── payment.py         # Polygon USDC tx verification
│   │   │   ├── scanner.py         # Polymarket + Kalshi fetch + edge scoring
│   │   │   ├── telegram.py        # Pro alerts + free daily digest
│   │   │   └── cards.py           # Pillow 1200x675 chart cards + sendPhoto
│   │   ├── database.py            # SQLAlchemy (Postgres/Supabase + SQLite fallback)
│   │   └── models.py              # Wallet, Payment, MarketSnapshot, AlertCooldown
│   ├── Dockerfile
│   ├── render.yaml
│   ├── Procfile
│   ├── requirements.txt
│   └── .env.example
└── README.md
```

---

## 1. Frontend (Vercel — Free Tier)

### Prerequisites
- Node.js 18+
- A Vercel account (free)

### Local development
```bash
cd frontend
cp .env.example .env.local
# edit VITE_API_URL to point at your Render backend (or http://localhost:8000)
npm install
npm run dev
# open http://localhost:5173
```

### Deploy to Vercel
1. Push the `frontend/` folder to a GitHub repo.
2. In Vercel: **Add New Project** → import the repo → set root directory to `frontend`.
3. Add Environment Variable:
   - `VITE_API_URL` = `https://your-backend.onrender.com`
4. Click **Deploy**.
5. Vercel auto-builds on every push. `vercel.json` handles SPA fallback routing.

### Pricing Banner / Modal
The `PricingBanner` component renders a clean side-by-side comparison:

| Free Tier ($0) | Pro Tier (15 USDC/mo) |
|---|---|
| Standard market feed | Everything in Free, plus |
| 5-minute scans & snapshots | Top 3 Pro Alpha cards (unredacted) |
| Daily Telegram digest | Cross-platform arbitrage spreads (>6%) |
| Wallet-linked Telegram | Real-time Telegram threshold alerts |
| Pro cards redacted | X-ready chart cards (edge ≥ 8.2) |
| | Trustless USDC payment on Polygon |

Clicking "Upgrade to Pro" opens the modal where the user pastes a Polygon USDC tx hash. The backend verifies it trustlessly and activates 30 days of Pro.

---

## 2. Backend (Render — Free Tier)

### Prerequisites
- Python 3.11 (`/home/perfect/ai_red_team/.venv/bin/python3`)
- A Render account (free)
- A Supabase account (free) for Postgres — or use SQLite locally

### Local development
```bash
cd backend
cp .env.example .env
# edit .env with your values (see below)
/home/perfect/ai_red_team/.venv/bin/python3 -m pip install -r requirements.txt
/home/perfect/ai_red_team/.venv/bin/python3 main.py
# open http://localhost:8000/docs
```

### Required `.env` values
```env
DATABASE_URL=sqlite:///./polyquant.db          # local fallback
# For Supabase: postgresql://postgres:<pw>@db.<ref>.supabase.co:5432/postgres

POLYGON_RPC_URL=https://polygon-rpc.com
OWNER_WALLET=0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359
USDC_CONTRACT=0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359
PRO_PRICE_USDC=15000000
PRO_DAYS=30

ADMIN_SECRET=your-admin-secret

TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
OWNER_TELEGRAM_CHAT_ID=123456789

SCAN_INTERVAL_MINUTES=5
EDGE_THRESHOLD_X_CARD=8.2
ARBITRAGE_SPREAD_THRESHOLD=0.06
```

### Deploy to Render
1. Push the `backend/` folder to GitHub.
2. In Render: **New → Web Service** → import repo.
3. Runtime: `Python 3`, Build Command: `pip install -r requirements.txt`, Start Command: `python main.py`.
4. Add all environment variables from `.env.example` (the ones marked `sync: false`).
5. Set **Health Check Path** to `/health`.
6. Render free tier spins down after inactivity — the `/health` endpoint is designed to be pinged every 5 minutes.

### Keep-Alive (Cron-job.org / UptimeRobot)
Render's free tier sleeps after ~15 min of inactivity. To keep it awake 24/7:

**Cron-job.org:**
1. Create a new job pointing to `https://your-backend.onrender.com/health`
2. Schedule: `*/5 * * * *` (every 5 minutes)
3. Method: `GET`

**UptimeRobot:**
1. Add monitor → HTTP(s) → `https://your-backend.onrender.com/health`
2. Alert interval: 5 minutes

---

## 3. Database (Supabase — Free Tier)

1. Create a free project at [supabase.com](https://supabase.com).
2. Go to **Settings → Database** and copy the connection string (URI).
3. Set `DATABASE_URL` in your Render backend env to that Postgres URI.
4. On first startup, SQLAlchemy `create_all()` creates the tables:
   - `wallets` — tier, expires_at, telegram_chat_id, alert_settings
   - `payments` — verified USDC tx hashes (idempotent)
   - `market_snapshots` — every 5-minute tick (timestamp, market_id, probs, volume, liquidity, edge_score)
   - `alert_cooldowns` — per-market/per-chat cooldown tracking

**SQLite fallback:** If `DATABASE_URL` is not set or points to sqlite, the app uses a local `polyquant.db` file — ideal for local testing without Supabase.

---

## 4. Backend API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `GET /health` | GET | `{"status": "ok"}` — keep-alive ping target |
| `GET /api/markets` | GET | Free markets + top 3 Pro cards (redacted unless Pro header) |
| `GET /api/status/{wallet_address}` | GET | tier, expires_at, alert settings |
| `POST /api/verify-payment` | POST | Verify Polygon USDC tx → activate 30-day Pro |
| `POST /api/admin/whitelist` | POST | Admin-whitelist a wallet (X-Admin-Secret header) |
| `POST /api/alerts/{wallet_address}` | POST | Save alert settings (min_edge_score) |
| `POST /api/telegram/link` | POST | Link a Telegram chat ID to a wallet |
| `POST /api/scan` | POST | Trigger a manual market scan |
| `POST /api/send-chart-card` | POST | Send owner X-ready chart card |
| `POST /api/send-pro-alerts` | POST | Send Pro alerts for given markets |
| `POST /api/send-free-digest` | POST | Send free daily digest |

### Payment Verification (`POST /api/verify-payment`)
Body: `{ "tx_hash": "0x...", "wallet_address": "0x..." }`

The backend verifies via public Polygon RPC that the tx:
1. Succeeded (`status == 1`)
2. Has never been redeemed before
3. Emitted an ERC-20 `Transfer` from `0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359` to `OWNER_WALLET` for ≥ `15 * 10^6` (15 USDC, 6 decimals)

On success, it upserts the wallet with `tier = "pro"` and `expires_at = now + 30 days`.

### Pro-Gated Markets (`GET /api/markets`)
- Free-tier markets are returned in full.
- The top 3 Pro Alpha / Arbitrage cards are returned redacted unless the request includes a header `X-Wallet-Address` belonging to an active Pro wallet.

---

## 5. Background Scanner (every 5 minutes)

The FastAPI `main.py` launches an async loop on startup that:

1. Fetches active Tech / AI / Crypto markets from Polymarket's Gamma API.
2. Fetches public market odds from Kalshi's unauthenticated API.
3. Fuzzy-matches titles (≥75% similarity) to find cross-platform pairs.
4. Computes Odds Velocity, Volume-to-Liquidity Anomaly Score, and Composite Edge Score (0–10).
5. Appends a snapshot to `market_snapshots` for each market.
6. Sends Pro Telegram alerts (2h per-market cooldown) to subscribers.
7. When edge ≥ 8.2, renders a 1200×675 dark-mode PNG chart card (Pillow) and sends it to `OWNER_TELEGRAM_CHAT_ID` via `sendPhoto` with an X-ready caption (3h per-market cooldown).
8. Once every 24h, sends the top-mover digest to Free-tier wallets with linked Telegram chat IDs.

Optionally run `worker/scanner_loop.py` as a separate Render worker service via the `Procfile`.

---

## 6. Telegram Bot Setup (100% Free)

1. Message [@BotFather](https://t.me/botfather) on Telegram → `/newbot` → get `TELEGRAM_BOT_TOKEN`.
2. Get your chat ID: message [@userinfobot](https://t.me/userinfobot) → set `OWNER_TELEGRAM_CHAT_ID`.
3. Add both to backend `.env`.
4. Users link their own chat ID via the frontend (`/api/telegram/link`) to receive alerts/digests.

---

## 7. Deployment Checklist

- [ ] Frontend on Vercel with `VITE_API_URL` set
- [ ] Backend on Render with all `.env` variables
- [ ] Supabase Postgres connected (or SQLite for local)
- [ ] Cron-job.org / UptimeRobot pinging `/health` every 5 minutes
- [ ] Telegram bot token + owner chat ID configured
- [ ] Admin secret set for whitelisting X beta testers
- [ ] Owner wallet is the USDC recipient on Polygon

---

## 8. Tech Stack

**Frontend:** React 18, Vite, Tailwind CSS, Lucide React, Axios, date-fns, Ethers  
**Backend:** Python 3.11, FastAPI, Uvicorn, httpx, web3.py, Pillow, SQLAlchemy, fuzzywuzzy, APScheduler  
**Database:** Supabase Postgres (production) / SQLite (local fallback)  
**Deploy:** Vercel (frontend), Render (backend), Cron-job.org (keep-alive)  
**Payments:** USDC on Polygon (6 decimals), verified trustlessly via public RPC

---

## License

MIT — Build, deploy, and extend freely.

