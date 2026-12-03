"""Portfolio: turn wallet SPL + SOL balances into holdings with a 24h PnL proxy."""
from __future__ import annotations

SOL_MINT = "So11111111111111111111111111111111111111112"


def parse_token_accounts(accounts: list[dict]) -> list[dict]:
    """Flatten getTokenAccountsByOwner(jsonParsed) output to mint/amount/decimals."""
    out = []
    for acc in accounts or []:
        info = (((acc.get("account") or {}).get("data") or {}).get("parsed") or {}).get("info") or {}
        ta = info.get("tokenAmount") or {}
        mint = info.get("mint")
        amount = ta.get("uiAmount")
        if mint and amount:
            out.append({"mint": mint, "amount": float(amount),
                        "decimals": ta.get("decimals", 0)})
    return out


def _pnl_24h(value: float, change_pct: float | None) -> float | None:
    if change_pct is None:
        return None
    prev = value / (1 + change_pct / 100.0) if (1 + change_pct / 100.0) != 0 else value
    return round(value - prev, 2)


def build_holdings(
    tokens: list[dict],
    price_by_mint: dict,
    change_by_mint: dict | None = None,
    sol_lamports: int = 0,
    sol_price: float | None = None,
    sol_change: float | None = None,
    symbol_by_mint: dict | None = None,
) -> list[dict]:
    change_by_mint = change_by_mint or {}
    symbol_by_mint = symbol_by_mint or {}
    holdings = []
    for t in tokens:
        mint = t["mint"]
        price = price_by_mint.get(mint)
        if price is None:
            continue
        value = float(t["amount"]) * float(price)
        chg = change_by_mint.get(mint)
        holdings.append({
            "mint": mint,
            "symbol": symbol_by_mint.get(mint, mint[:4] + ".." + mint[-4:]),
            "amount": round(float(t["amount"]), 6),
            "price_usd": float(price),
            "value_usd": round(value, 2),
            "change_24h": chg,
            "pnl_24h_usd": _pnl_24h(value, chg),
        })
    if sol_lamports and sol_price:
        amount = sol_lamports / 1_000_000_000
        value = amount * sol_price
        holdings.append({
            "mint": SOL_MINT,
            "symbol": "SOL",
            "amount": round(amount, 6),
            "price_usd": float(sol_price),
            "value_usd": round(value, 2),
            "change_24h": sol_change,
            "pnl_24h_usd": _pnl_24h(value, sol_change),
        })
    holdings.sort(key=lambda h: h["value_usd"], reverse=True)
    return holdings


def summarize(holdings: list[dict]) -> dict:
    total = sum(h["value_usd"] for h in holdings)
    pnl = sum(h["pnl_24h_usd"] for h in holdings if h["pnl_24h_usd"] is not None)
    top = holdings[0] if holdings else None
    return {
        "total_value_usd": round(total, 2),
        "pnl_24h_usd": round(pnl, 2),
        "pnl_24h_pct": round(pnl / total * 100.0, 2) if total else 0.0,
        "positions": len(holdings),
        "top_position": top["symbol"] if top else None,
        "top_position_pct": round(top["value_usd"] / total * 100.0, 2) if (top and total) else 0.0,
        "tokenized_stock_value_usd": round(
            sum(h["value_usd"] for h in holdings
                if h["symbol"].endswith("x") or h["symbol"].endswith("on")),
            2),
    }
