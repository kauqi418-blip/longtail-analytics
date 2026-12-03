"""Deterministic offline fixtures so the dashboard runs with no network or key."""
from __future__ import annotations

import hashlib

from .tokens import NICHE_ASSETS, XSTOCKS

DEXES = ["Raydium", "Orca", "Meteora", "Phoenix"]


def _seed(text: str) -> int:
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)


def _pool_id(seed: int) -> str:
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    out = []
    x = seed
    for _ in range(44):
        out.append(alphabet[x % len(alphabet)])
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
    return "".join(out)


def make_pool(asset_symbol: str, index: int) -> dict:
    s = _seed(f"{asset_symbol}-{index}")
    base = _seed(asset_symbol)
    reserve = float((s % 900_000) + 25_000)
    volume = reserve * (((s >> 4) % 200) / 100.0)
    spread = (((s >> 8) % 800) - 300) / 100.0  # -3.0% .. +5.0%
    return {
        "dex": DEXES[s % len(DEXES)],
        "pool_address": _pool_id(s),
        "reserve_usd": round(reserve, 2),
        "volume_24h_usd": round(volume, 2),
        "onchain_price_usd": None,  # filled by provider/analytics from reference
        "price_change_24h": round((((s >> 12) % 2000) - 1000) / 100.0, 2),
        "spread_hint": spread,
        "created_days_ago": (s % 400) + 1,
        "base_seed": base,
    }


def mock_assets() -> list[dict]:
    rows = []
    for t in XSTOCKS:
        if not t["mint"]:
            continue
        s = _seed(t["symbol"])
        ref = t["ref_price"]
        pools = []
        n = 1 + (s % 3)
        for i in range(n):
            p = make_pool(t["symbol"], i)
            p["onchain_price_usd"] = round(ref * (1 + p.pop("spread_hint") / 100.0), 4)
            pools.append(p)
        liquidity = round(sum(p["reserve_usd"] for p in pools), 2)
        volume = round(sum(p["volume_24h_usd"] for p in pools), 2)
        rows.append({
            "symbol": t["symbol"],
            "name": t["name"],
            "issuer": t.get("issuer", "xStocks"),
            "mint": t["mint"],
            "reference_price_usd": ref,
            "price_change_24h": round((((s >> 6) % 800) - 400) / 100.0, 2),
            "liquidity_usd": liquidity,
            "volume_24h_usd": volume,
            "fdv_usd": ref * ((s % 400_000) + 50_000),
            "pools": pools,
        })
    return rows


def mock_niche_pools() -> list[dict]:
    rows = []
    for a in NICHE_ASSETS:
        s = _seed(a["symbol"])
        n = 1 + (s % 3)
        for i in range(n):
            p = make_pool(a["symbol"], i + 10)
            p["onchain_price_usd"] = round(a["ref_price"] * (1 + p.pop("spread_hint") / 100.0), 8)
            p["symbol"] = a["symbol"]
            p["name"] = a["name"]
            p["holder_pct"] = round(((s >> 3) % 70) + 15, 1)
            rows.append(p)
    return rows


def mock_ohlcv(pool_address: str, days: int = 60, base_price: float = 1.0) -> list[dict]:
    s = _seed(pool_address)
    candles = []
    price = base_price or 1.0
    for i in range(days):
        drift = ((((s >> (i % 20)) % 200) - 100) / 10_000.0)
        price = max(0.0000001, price * (1 + drift))
        candles.append({
            "t": f"day-{days - i:03d}",
            "o": round(price * 0.995, 6),
            "h": round(price * 1.01, 6),
            "l": round(price * 0.99, 6),
            "c": round(price, 6),
            "v": float((s % 90_000) + 5_000),
        })
    return candles


def mock_wallet_tokens() -> list[dict]:
    """Parsed SPL token accounts, shaped like getTokenAccountsByOwner output."""
    out = []
    for sym, amount in [("TSLAx", 12.5), ("NVDAx", 8.0), ("AAPLx", 20.0)]:
        t = next((x for x in XSTOCKS if x["symbol"] == sym), None)
        if not t:
            continue
        out.append({"mint": t["mint"], "amount": amount, "decimals": 6})
    return out


MOCK_SOL_BALANCE_LAMPORTS = int(3.42 * 1_000_000_000)
MOCK_SOL_PRICE = 198.75
