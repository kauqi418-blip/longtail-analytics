"""Pure analytics: arbitrage spreads, liquidity depth, niche-pool scoring.

Kept free of I/O so it is fully unit-testable.
"""
from __future__ import annotations

from statistics import median


def spread_pct(reference: float | None, onchain: float | None) -> float | None:
    """Percentage difference of an on-chain price vs a reference price."""
    if not reference or onchain is None:
        return None
    return (onchain - reference) / reference * 100.0


def depth_tiers(reserve_usd: float | None) -> dict:
    """Rough trade size that fits within a given AMM price impact (constant product)."""
    r = float(reserve_usd or 0.0)
    return {
        "slip_0_5_usd": round(r * 0.005, 2),
        "slip_1_usd": round(r * 0.01, 2),
        "slip_2_usd": round(r * 0.02, 2),
    }


def turnover(pool: dict) -> float:
    reserve = pool.get("reserve_usd") or 0.0
    volume = pool.get("volume_24h_usd") or 0.0
    return (volume / reserve) if reserve else 0.0


def arb_label(spread: float | None) -> str:
    if spread is None:
        return "n/a"
    if spread >= 0.5:
        return "premium on DEX"
    if spread <= -0.5:
        return "discount on DEX"
    return "aligned"


def niche_score(pool: dict, holder_pct: float | None = None) -> int:
    """0-100 score for a 'long-tail high-potential' pool.

    Rewards healthy turnover, real-but-not-huge liquidity, scattered holders and
    freshness. Not a price prediction, only a screen.
    """
    score = 0.0
    t = turnover(pool)
    score += min(t, 3.0) / 3.0 * 40.0  # up to 40

    reserve = pool.get("reserve_usd") or 0.0
    if 30_000 <= reserve <= 1_500_000:
        score += 25.0
    elif reserve > 0:
        score += max(0.0, 25.0 - abs(reserve - 500_000) / 500_000 * 25.0)

    hp = holder_pct if holder_pct is not None else pool.get("holder_pct")
    if hp is not None:
        score += max(0.0, (100.0 - hp) / 100.0 * 20.0)  # up to 20

    age = pool.get("created_days_ago")
    if age is not None:
        score += 15.0 if age <= 60 else (8.0 if age <= 180 else 0.0)

    return int(round(max(0.0, min(100.0, score))))


def reference_price(pools: list[dict]) -> float | None:
    """Median on-chain price across pools, used when no external reference exists."""
    prices = [p["onchain_price_usd"] for p in pools if p.get("onchain_price_usd")]
    return median(prices) if prices else None


def enrich_pool(pool: dict, reference: float | None) -> dict:
    out = dict(pool)
    sp = spread_pct(reference, pool.get("onchain_price_usd"))
    out["spread_pct"] = round(sp, 4) if sp is not None else None
    out["turnover"] = round(turnover(pool), 3)
    out["depth"] = depth_tiers(pool.get("reserve_usd"))
    out["arb_label"] = arb_label(out["spread_pct"])
    return out


def enrich_asset(asset: dict) -> dict:
    """Add spread / depth on every pool and pick the deepest pool as the venue."""
    out = dict(asset)
    ref = asset.get("reference_price_usd")
    pools = [enrich_pool(p, ref) for p in asset.get("pools", [])]
    if not pools:
        out["pools"] = []
        out["best_pool"] = None
        out["spread_pct"] = None
        out["depth"] = depth_tiers(0)
        out["arb_label"] = "n/a"
        return out
    out["pools"] = pools
    best = max(pools, key=lambda p: p.get("reserve_usd") or 0)
    out["best_pool"] = best
    out["spread_pct"] = best.get("spread_pct")
    out["depth"] = best.get("depth")
    out["arb_label"] = best.get("arb_label")
    return out


def spread_board(assets: list[dict]) -> list[dict]:
    """Per-asset arbitrage rows, widest absolute spread first."""
    rows = []
    for a in assets:
        rows.append({
            "symbol": a.get("symbol"),
            "name": a.get("name"),
            "issuer": a.get("issuer"),
            "reference_price_usd": a.get("reference_price_usd"),
            "best_dex": (a.get("best_pool") or {}).get("dex"),
            "best_pool": (a.get("best_pool") or {}).get("pool_address"),
            "onchain_price_usd": (a.get("best_pool") or {}).get("onchain_price_usd"),
            "spread_pct": a.get("spread_pct"),
            "arb_label": a.get("arb_label"),
            "depth": a.get("depth"),
        })
    return sorted(rows, key=lambda r: abs(r["spread_pct"] or 0), reverse=True)


def liquidity_board(assets: list[dict]) -> list[dict]:
    rows = []
    for a in assets:
        for p in a.get("pools", []):
            rows.append({
                "symbol": a.get("symbol"),
                "issuer": a.get("issuer"),
                "dex": p.get("dex"),
                "pool_address": p.get("pool_address"),
                "reserve_usd": p.get("reserve_usd"),
                "volume_24h_usd": p.get("volume_24h_usd"),
                "turnover": p.get("turnover"),
                "depth": p.get("depth"),
                "spread_pct": p.get("spread_pct"),
            })
    return sorted(rows, key=lambda r: r.get("reserve_usd") or 0, reverse=True)


def niche_board(pools: list[dict]) -> list[dict]:
    rows = []
    for p in pools:
        rows.append({
            "symbol": p.get("symbol"),
            "name": p.get("name"),
            "dex": p.get("dex"),
            "pool_address": p.get("pool_address"),
            "reserve_usd": p.get("reserve_usd"),
            "volume_24h_usd": p.get("volume_24h_usd"),
            "turnover": round(turnover(p), 3),
            "holder_pct": p.get("holder_pct"),
            "created_days_ago": p.get("created_days_ago"),
            "niche_score": niche_score(p),
        })
    return sorted(rows, key=lambda r: r["niche_score"], reverse=True)
