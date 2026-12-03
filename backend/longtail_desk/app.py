"""Dashboard web server: serves the JSON API and the static frontend.

Run:  python -m longtail_desk.app      (needs PYTHONPATH=backend)
 or:  longtail-desk                    (after pip install .)
"""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .api import route
from .config import Config
from .provider import DashboardProvider

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".ico": "image/x-icon",
}


def make_handler(provider: DashboardProvider):
    frontend_root = FRONTEND_DIR.resolve()

    class Handler(BaseHTTPRequestHandler):
        server_version = "LongTailDesk/0.1"

        def log_message(self, *args):  # keep the console clean
            return

        def _send_json(self, status: int, payload: dict) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path.startswith("/api/"):
                status, payload = route(provider, parsed.path, parse_qs(parsed.query))
                self._send_json(status, payload)
                return
            self._serve_static(parsed.path)

        def _serve_static(self, path: str) -> None:
            rel = path.lstrip("/") or "index.html"
            target = (frontend_root / rel).resolve()
            if frontend_root not in target.parents and target != frontend_root:
                self.send_error(404, "not found")
                return
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                self.send_error(404, "not found")
                return
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type",
                             CONTENT_TYPES.get(target.suffix.lower(), "application/octet-stream"))
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    return Handler


def create_server(host: str, port: int, provider: DashboardProvider) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(provider))


def main() -> int:
    cfg = Config.from_env()
    provider = DashboardProvider(cfg)
    httpd = create_server(cfg.host, cfg.port, provider)
    url = f"http://{cfg.host}:{cfg.port}"
    print(f"xStocks Long-Tail Desk running at {url}  (mode={provider.mode})")
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nshutting down")
        httpd.shutdown()
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
