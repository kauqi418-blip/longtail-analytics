# Free public hosting — evaluation & steps

The Desk is a single Python process (`stdlib` + `requests`) that serves both the
JSON API and the static frontend, so it can be hosted anywhere that runs a
container or a Python web process. Below is a short evaluation of the free
options and the recommended deployment.

## Does it require the API key in the browser? No.

The CoinGecko key is only read **server-side** (`backend/longtail_desk/config.py`)
and used in the backend's outbound calls. The browser only talks to
`/api/*` on the same origin, so **the key is never sent to the client and never
appears in the page**. On a host it lives in the platform's secret/env store,
not in the repo.

## Free options

| Host | Free? | Fits this app? | Notes |
| --- | --- | --- | --- |
| **Vercel (Python Functions + static)** | Free, no card | **Yes — used** | `vercel.json` serves `frontend/` statically and builds `api/*.py` as serverless functions; env vars (secret) live in the dashboard. See below. |
| **Hugging Face Spaces (Docker)** | Paid plan only | Yes (needs PRO) | Runs the `Dockerfile` as-is and supports **Secrets**, but HF now requires a PRO plan to create Docker/Gradio compute Spaces. |
| **Render (Web Service)** | Free tier | Yes | Use `render.yaml`; the free instance **sleeps after ~15 min idle** (first load slow). Set env vars in the dashboard. |
| **Koyeb** | Free tier | Yes | One free service; container deploy. |
| **Fly.io / Railway** | Card / credits | Possible | Not truly free ongoing. |
| **Vercel / Netlify / Cloudflare** | Free | **No (without a rewrite)** | They expect serverless functions in JS; this is a long-running Python server. |

## Recommended: Hugging Face Spaces (Docker)

1. Create a new Space → **SDK: Docker** → visibility **Public**.
2. Push this repo into the Space (or connect the GitHub repo). HF reads the root
   `Dockerfile`; the container listens on `PORT=7860` (already set).
3. Space `README.md` front matter:
   ```yaml
   ---
   title: xStocks Long-Tail Desk
   emoji: 📈
   colorFrom: green
   colorTo: gray
   sdk: docker
   app_port: 7860
   pinned: false
   ---
   ```
4. Choose the data mode:
   - **Public, zero-key (default):** leave `LONGTAIL_USE_MOCK=1`. The board runs
     on deterministic fixtures — perfectly safe for an open showcase, no quota.
   - **Live:** add a **Secret** `COINGECKO_API_KEY` and set
     `LONGTAIL_USE_MOCK=0`. The key stays server-side. Be aware it spends your
     Analyst quota on public traffic.

Public URL shape: `https://<user>-<space>.hf.space`.

## Vercel (free) — the deployed option

1. Import this repo at <https://vercel.com/new> and keep the **Other** framework preset.
2. The committed `vercel.json` already: serves `frontend/` as the static output
   (`outputDirectory`) and builds each file in `api/` as a Python serverless
   function (`functions`), with `backend/**` bundled into each function.
3. Add the Environment Variables in the dashboard:
   - `COINGECKO_API_KEY` — the Analyst/Pro key (mark as **Secret**; server-side only).
   - `LONGTAIL_USE_MOCK` — `0` for live data.
   - `COINGECKO_BASE_URL` — `https://pro-api.coingecko.com/api/v3` for a Pro key.
4. Deploy. Verify: `curl https://<your-url>/api/health` →
   `{"status":"ok","mode":"live","has_key":true}`.

The Python entrypoints live in `api/*.py`; they re-export the shared
`BaseHTTPRequestHandler` from `backend/longtail_desk/vercel.py`, so the deployed
API is the exact same router as the local server and the key is read from the
environment only (`Config.from_env(dotenv_path=None)`).

## Alternative: Render (free)

1. New → **Web Service** → connect the GitHub repo (it auto-detects
   `render.yaml`), or set manually:
   - Build: `pip install -r requirements.txt`
   - Start: `PYTHONPATH=backend python -m longtail_desk.app`
2. Add env vars `LONGTAIL_USE_MOCK=1` (or `0` + `COINGECKO_API_KEY`).

## Verify a deployment

```bash
curl https://<your-url>/api/health     # {"status":"ok","mode":"live|mock","has_key":...}
```

`has_key` reflects the server, never the value. Open the site and confirm the
topbar shows **Powered by CoinGecko**.
