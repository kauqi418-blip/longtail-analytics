"""Vercel function: GET /api/health (re-exports the shared handler)."""
import os
import sys

_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_backend = os.path.join(_root, "backend")
if not os.path.isdir(_backend):
    _backend = os.path.join(os.getcwd(), "backend")
sys.path.insert(0, _backend)

from longtail_desk.vercel import handler as _VercelHandler  # noqa: E402


class handler(_VercelHandler):  # noqa: N801 - Vercel requires this top-level name
    """Route entrypoint: inherits the shared JSON router from the backend."""
