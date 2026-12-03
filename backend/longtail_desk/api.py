"""HTTP JSON API routing (framework-free, easy to unit test)."""
from __future__ import annotations

from .provider import DashboardProvider


def _first(value):
    if isinstance(value, (list, tuple)):
        return value[0] if value else None
    return value


def route(provider: DashboardProvider, path: str, query: dict | None = None) -> tuple[int, dict]:
    """Map a request path + parsed query to (status, json_payload)."""
    query = query or {}
    p = path.rstrip("/") or "/"

    if p in ("/api/health",):
        return 200, provider.health()
    if p == "/api/assets":
        return 200, {"assets": provider.assets()}
    if p == "/api/spreads":
        return 200, {"spreads": provider.spreads()}
    if p == "/api/liquidity":
        return 200, {"pools": provider.liquidity()}
    if p == "/api/niche":
        return 200, {"pools": provider.niche()}
    if p == "/api/catalog":
        return 200, {"tokens": provider.catalog()}
    if p == "/api/ohlcv":
        pool = _first(query.get("pool"))
        if not pool:
            return 400, {"error": "pool query param required"}
        timeframe = _first(query.get("timeframe")) or "day"
        try:
            limit = int(_first(query.get("limit")) or 60)
        except (TypeError, ValueError):
            limit = 60
        return 200, {"pool": pool, "timeframe": timeframe,
                     "candles": provider.ohlcv(pool, timeframe, limit)}
    if p == "/api/portfolio":
        wallet = _first(query.get("wallet"))
        if not wallet:
            return 400, {"error": "wallet query param required"}
        return 200, provider.portfolio(wallet)
    return 404, {"error": "not found", "path": path}
