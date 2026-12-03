"""Vercel function: GET /api/health (re-exports the shared handler)."""
import os
import sys

_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_backend = os.path.join(_root, "backend")
if not os.path.isdir(_backend):
    _backend = os.path.join(os.getcwd(), "backend")
sys.path.insert(0, _backend)

from longtail_desk.vercel import handler  # noqa: E402,F401
