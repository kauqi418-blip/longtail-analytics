"""Vercel serverless adapter (file-based Python functions in ``/api``).

Vercel's Python runtime serves a function file that exposes a top-level
``handler`` which is a :class:`http.server.BaseHTTPRequestHandler` subclass.
Every file in ``api/`` re-exports the class below, so the deployed functions use
exactly the same :func:`longtail_desk.api.route` router (and the same provider)
as the local stdlib server -- no duplicated logic.

Configuration is read from the environment **only** (``Config.from_env`` with
``dotenv_path=None``): on Vercel the values come from the project's Environment
Variables (``COINGECKO_API_KEY`` as a secret and ``LONGTAIL_USE_MOCK=0``). The
key is never bundled into the repo or sent to the browser.
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

from .api import route
from .config import Config
from .provider import DashboardProvider

# One provider per warm function instance; env-only, no .env file on the host.
_provider = DashboardProvider(Config.from_env(dotenv_path=None))


class handler(BaseHTTPRequestHandler):
    """Minimal GET handler that answers every ``/api/*`` endpoint as JSON."""

    server_version = "LongTailDesk-Vercel/0.1"

    def do_GET(self) -> None:  # noqa: N802 (stdlib naming)
        parsed = urlparse(self.path)
        status, payload = route(_provider, parsed.path, parse_qs(parsed.query))
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:  # keep Vercel logs clean
        return
