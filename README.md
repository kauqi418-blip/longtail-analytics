# xStocks Long-Tail Desk

A dashboard that compares **Solana tokenized stocks (xStocks / Ondo)** against
**niche high-potential Solana pools**, showing **live arbitrage spreads**,
**liquidity depth**, **historical price**, and a **Phantom-wallet portfolio PnL**.

Built for the **Superteam × CoinGecko "Long Tail" hackathon — Analytics, Data &
Media track**.

> **Powered by CoinGecko** — market & on-chain data via the CoinGecko API.

---

## What it shows

- **Arbitrage spread** — CoinGecko's aggregate price vs each on-chain pool price,
  per tokenized stock, widest spread first (`discount on DEX` / `premium on DEX`).
- **Liquidity depth** — reserve, turnover and the trade size that fits inside a 1%
  AMM price impact (constant-product estimate).
- **Niche pool scout** — a 0–100 screen over long-tail Solana pools (turnover,
  liquidity sweet-spot, holder scatter, freshness).
- **Historical chart** — CoinGecko pool OHLCV for the selected pool.
- **Wallet portfolio** — connect **Phantom**, read SPL balances + SOL over the
  Solana RPC, price them via CoinGecko and show value plus a 24h PnL proxy.

## Architecture

```
frontend/ (static: index.html, app.js, styles.css, Chart.js, Phantom)
        │  fetch /api/*
        ▼
backend/longtail_desk/
  app.py        stdlib ThreadingHTTPServer (serves API + static)
  api.py        path -> handler routing
  provider.py   live (CoinGecko + Solana RPC) or mock
  analytics.py  pure: spread, depth, turnover, niche score
  portfolio.py  pure: SPL balances -> holdings -> PnL summary
  coingecko.py  market + onchain client (keyless GeckoTerminal fallback)
  solana.py     read-only JSON-RPC (balances, mint authorities)
```

No build step, no framework: the backend is stdlib + `requests`, the frontend is
plain HTML/JS. This keeps it easy for a judge to run from this README.

## Setup

```bash
python -m venv .venv && . .venv/Scripts/activate   # Windows
pip install -r requirements-dev.txt

copy .env.example .env      # optionally fill COINGECKO_API_KEY
```

Run it:

```bash
# PowerShell
$env:PYTHONPATH="backend"; python -m longtail_desk.app
# then open http://127.0.0.1:8787
```

`COINGECKO_API_KEY` is read from the environment only (never hard-coded); `.env`
is git-ignored. With no key the app runs on keyless CoinGecko + GeckoTerminal.

> Free hackathon Analyst key form (deadline 12 Dec, 23:59 UTC):
> **https://tally.so/r/4arjxO**

`LONGTAIL_USE_MOCK=1` runs the whole dashboard from deterministic fixtures with no
network — handy for the demo and for tests. Set it to `0` for live data.

## How CoinGecko API is used

CoinGecko drives the whole analysis:

- `GET /onchain/networks/solana/tokens/multi/{addresses}` → reference price,
  liquidity (total reserve), 24h volume & change, FDV for each tokenized stock.
- `GET /onchain/networks/solana/tokens/{address}/pools` → every pool for a token,
  including `base_token_price_usd`, `reserve_in_usd`, `volume_usd.h24` and
  `dex_id`. The spread = pool price vs the aggregate reference price.
- `GET /onchain/networks/solana/pools/{pool}/ohlcv/{timeframe}` → the chart.
- `GET /onchain/networks/solana/trending_pools` & `new_pools` → niche scout.
- `GET /simple/price` → SOL price for the portfolio, plus any coin ids.
- Keyless fallback to **GeckoTerminal v2** (`/networks/solana/...`) when no key is set.

## How Solana is used

- The user connects a real **Phantom** wallet (`window.solana.connect()`), then the
  backend reads that address over the Solana JSON-RPC:
  - `getTokenAccountsByOwner` for the Token **and** Token-2022 programs (xStocks are
    Token-2022), parsed to mint/amount/decimals;
  - `getBalance` for native SOL.
- Holdings are valued with CoinGecko prices and shown with a 24h PnL proxy.
- Tokenized-stock mints in the catalogue are the real Backed/xStocks Solana mints
  (verify on Solscan): AAPLx, MSFTx, GOOGLx, AMZNx, METAx, NVDAx, TSLAx, SPYx,
  QQQx, GLDx, CRCLx, MCDx.

## API

| Endpoint | Returns |
| --- | --- |
| `GET /api/health` | mode, key presence, upstream health |
| `GET /api/assets` | enriched tokenized-stock rows (pools, spread, depth) |
| `GET /api/spreads` | arbitrage board, widest spread first |
| `GET /api/liquidity` | pool depth board |
| `GET /api/niche` | niche pool scout |
| `GET /api/ohlcv?pool=..&limit=..` | OHLCV candles |
| `GET /api/portfolio?wallet=..` | holdings + PnL summary |
| `GET /api/catalog` | known xStock/Ondo mints |

## Tests

```bash
python -m pytest -q      # 39 tests, no network required
```

Coverage: spread/depth/turnover/niche math, holdings & PnL, CoinGecko URL/auth +
retry, the provider in mock mode, the API router and a full server
end-to-end test (API + static files).

## Demo video

An ~90s auto-recorded walkthrough with English voiceover (live dashboard):

[`docs/demo/longtail-analytics-demo.mp4`](docs/demo/longtail-analytics-demo.mp4)

▶ **Watch on YouTube:** https://youtu.be/Z_g3FtEjFPY

## Screenshots

Captured live at `http://127.0.0.1:8787` with `LONGTAIL_USE_MOCK=0` against the
**CoinGecko Analyst API** and the Solana mainnet RPC.

**Dashboard** — mode badge, summary cards and the arbitrage spread board:

![Dashboard](docs/screenshots/01-dashboard.png)

**Liquidity depth & niche pool scout** — reserve, turnover and the 1% depth tiers:

![Depth and niche](docs/screenshots/02-depth-niche.png)

**Historical price** — CoinGecko pool OHLCV for the selected pool:

![Historical chart](docs/screenshots/03-chart.png)

**Wallet portfolio** — a real Solana address read over the RPC, priced via CoinGecko,
shown with the 24h PnL summary and tokenized-stock value:

![Wallet portfolio](docs/screenshots/04-wallet.png)

## Hosting

Free public hosting is evaluated in [`docs/DEPLOY.md`](docs/DEPLOY.md). The key
is server-side only, so it can be hosted publicly without ever exposing it.

**Deployed on Vercel (free tier).** The repo ships a Vercel-ready layout:

- `vercel.json` — serves the static frontend from `frontend/` (via
  `outputDirectory`) and builds each file in `api/` as a Python serverless
  function. Framework preset: **Other**.
- `api/*.py` — one thin function per endpoint, all backed by
  `backend/longtail_desk` and the same `route()` router the local server uses
  (see `backend/longtail_desk/vercel.py`).
- Environment Variables set in the Vercel dashboard:
  `COINGECKO_API_KEY` (secret) and `LONGTAIL_USE_MOCK=0`. The key is read
  server-side only and never reaches the browser.

To deploy: import this repo at [vercel.com/new](https://vercel.com/new), keep
the **Other** framework preset, then add the two environment variables above.

**Live demo:** <https://longtail-analytics-kauqi.vercel.app>

The production URL must be publicly reachable: in **Settings → Deployment
Protection**, turn **Vercel Authentication** off (or set the scope to
**Standard Protection**) so judges do not hit a Vercel login wall.

## Attribution

**Powered by CoinGecko.** Market & onchain data by **CoinGecko API**, per the
[attribution guide](https://brand.coingecko.com/resources/attribution-guide).
Not financial advice.
