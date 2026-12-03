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
| **Hugging Face Spaces (Docker)** | Free, no card | **Yes — recommended** | Runs the `Dockerfile` as-is, supports **Secrets**, gives a public `*.hf.space` URL, sleeps only when idle is not enforced. |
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
