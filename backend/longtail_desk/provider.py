"""Data provider: one place that switches between live CoinGecko/Solana and mocks."""
from __future__ import annotations

from . import analytics as A
from .coingecko import CoinGeckoClient
from .config import Config
from .mock_data import (MOCK_SOL_BALANCE_LAMPORTS, MOCK_SOL_PRICE, mock_assets,
                        mock_niche_pools, mock_ohlcv, mock_wallet_tokens)
from .portfolio import build_holdings, parse_token_accounts, summarize
from .solana import TOKEN_2022_PROGRAM, TOKEN_PROGRAM, SolanaClient
from .tokens import XSTOCKS


def _f(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


# CoinGecko's multi-token endpoint takes a comma-separated address list; cap the
# batch so a whale wallet holding thousands of tokens cannot overflow the URL.
MAX_PRICE_BATCH = 100


class DashboardProvider:
    def __init__(self, config: Config, cg: CoinGeckoClient | None = None,
                 sol: SolanaClient | None = None) -> None:
        self.config = config
        self.cg = cg or CoinGeckoClient(config)
        self.sol = sol or SolanaClient(config)

    @property
    def mode(self) -> str:
        return "mock" if self.config.use_mock else "live"

    # -- health ----------------------------------------------------------
    def health(self) -> dict:
        info = {"status": "ok", "mode": self.mode, "has_key": self.cg.has_key}
        if not self.config.use_mock:
            try:
                info["coingecko"] = self.cg.ping().get("gecko_says")
                info["solana"] = self.sol.get_health()
            except Exception as exc:  # pragma: no cover - network dependent
                info["status"] = "degraded"
                info["error"] = str(exc)
        return info

    # -- assets ----------------------------------------------------------
    def assets(self) -> list[dict]:
        raw = mock_assets() if self.config.use_mock else self._live_assets()
        return [A.enrich_asset(r) for r in raw]

    def _live_assets(self) -> list[dict]:
        mints = [t["mint"] for t in XSTOCKS if t["mint"]]
        by_mint: dict[str, dict] = {}
        try:
            data = self.cg.onchain_tokens(mints).get("data") or []
            for row in data:
                a = row.get("attributes", {})
                by_mint[a.get("address") or row.get("id", "").split("_")[-1]] = a
        except Exception:
            pass

        rows = []
        for t in XSTOCKS:
            mint = t["mint"]
            if not mint:
                continue
            a = by_mint.get(mint, {})
            pools = []
            try:
                for p in self.cg.onchain_token_pools(mint).get("data") or []:
                    pa = p.get("attributes", {})
                    pools.append({
                        "dex": pa.get("dex_id") or pa.get("name"),
                        "pool_address": pa.get("address"),
                        "reserve_usd": _f(pa.get("reserve_in_usd")),
                        "volume_24h_usd": _f((pa.get("volume_usd") or {}).get("h24")),
                        "onchain_price_usd": _f(pa.get("base_token_price_usd")),
                        "price_change_24h": _f((pa.get("price_change_percentage") or {}).get("h24")),
                        "created_days_ago": None,
                    })
            except Exception:
                pass
            ref = _f(a.get("price_usd")) or A.reference_price(pools)
            rows.append({
                "symbol": t["symbol"],
                "name": t["name"],
                "issuer": t.get("issuer", "xStocks"),
                "mint": mint,
                "reference_price_usd": ref,
                "price_change_24h": _f((a.get("price_change_percentage") or {}).get("h24")),
                "liquidity_usd": _f(a.get("total_reserve_in_usd")),
                "volume_24h_usd": _f((a.get("volume_usd") or {}).get("h24")),
                "fdv_usd": _f(a.get("fdv_usd")),
                "pools": pools,
            })
        return rows

    # -- boards ----------------------------------------------------------
    def spreads(self) -> list[dict]:
        return A.spread_board(self.assets())

    def liquidity(self) -> list[dict]:
        return A.liquidity_board(self.assets())

    def niche(self) -> list[dict]:
        pools = mock_niche_pools() if self.config.use_mock else self._live_niche()
        return A.niche_board(pools)

    def _live_niche(self) -> list[dict]:
        pools: list[dict] = []
        for endpoint in ("onchain_trending_pools", "onchain_new_pools"):
            try:
                data = getattr(self.cg, endpoint)().get("data") or []
            except Exception:
                continue
            for p in data:
                pa = p.get("attributes", {})
                pools.append({
                    "symbol": pa.get("name"),
                    "name": pa.get("name"),
                    "dex": pa.get("dex_id"),
                    "pool_address": pa.get("address"),
                    "reserve_usd": _f(pa.get("reserve_in_usd")),
                    "volume_24h_usd": _f((pa.get("volume_usd") or {}).get("h24")),
                    "holder_pct": None,
                    "created_days_ago": None,
                })
        return pools

    # -- ohlcv -----------------------------------------------------------
    def ohlcv(self, pool_address: str, timeframe: str = "day", limit: int = 60) -> list[dict]:
        if self.config.use_mock or not pool_address:
            base = 1.0
            for a in self.assets():
                for p in a.get("pools", []):
                    if p.get("pool_address") == pool_address:
                        base = p.get("onchain_price_usd") or 1.0
            return mock_ohlcv(pool_address or "demo", days=min(limit, 120), base_price=base)
        data = self.cg.onchain_pool_ohlcv(pool_address, timeframe=timeframe, limit=limit)
        candles = (data.get("data", {}).get("attributes", {}) or {}).get("ohlcv_list") or []
        return [
            {"t": c[0], "o": c[1], "h": c[2], "l": c[3], "c": c[4], "v": c[5]}
            for c in candles
        ]

    # -- portfolio -------------------------------------------------------
    def portfolio(self, wallet: str) -> dict:
        if self.config.use_mock:
            return self._mock_portfolio(wallet)
        return self._live_portfolio(wallet)

    def _mock_portfolio(self, wallet: str) -> dict:
        by_mint = {t["mint"]: t for t in XSTOCKS if t["mint"]}
        tokens = mock_wallet_tokens()
        price_by_mint, change_by_mint, symbols = {}, {}, {}
        for tok in tokens:
            meta = by_mint.get(tok["mint"], {})
            price_by_mint[tok["mint"]] = meta.get("ref_price", 1.0)
            change_by_mint[tok["mint"]] = 0.8
            symbols[tok["mint"]] = meta.get("symbol", tok["mint"][:4])
        holdings = build_holdings(tokens, price_by_mint, change_by_mint,
                                  sol_lamports=MOCK_SOL_BALANCE_LAMPORTS,
                                  sol_price=MOCK_SOL_PRICE, sol_change=1.4,
                                  symbol_by_mint=symbols)
        return {"wallet": wallet, "mode": "mock", "source": "mock",
                "holdings": holdings, "summary": summarize(holdings)}

    def _live_portfolio(self, wallet: str) -> dict:
        accounts = []
        for program in (TOKEN_PROGRAM, TOKEN_2022_PROGRAM):
            try:
                accounts += self.sol.get_token_accounts_by_owner(wallet, program)
            except Exception:
                pass
        tokens = parse_token_accounts(accounts)
        price_by_mint, change_by_mint, symbols = {}, {}, {}
        if tokens:
            mints = [t["mint"] for t in tokens][:MAX_PRICE_BATCH]
            try:
                data = self.cg.onchain_tokens(mints).get("data") or []
            except Exception:
                data = []
            for row in data:
                a = row.get("attributes", {})
                addr = a.get("address") or row.get("id", "").split("_")[-1]
                price_by_mint[addr] = _f(a.get("price_usd"))
                change_by_mint[addr] = _f((a.get("price_change_percentage") or {}).get("h24"))
                symbols[addr] = a.get("symbol")
        sol_lamports = 0
        sol_price = sol_change = None
        try:
            sol_lamports = self.sol.get_balance(wallet)
            sp = self.cg.simple_price(["solana"]).get("solana", {})
            sol_price = _f(sp.get("usd"))
            sol_change = _f(sp.get("usd_24h_change"))
        except Exception:
            pass
        holdings = build_holdings(tokens, price_by_mint, change_by_mint, sol_lamports,
                                  sol_price, sol_change, symbol_by_mint=symbols)
        return {"wallet": wallet, "mode": "live", "source": "coingecko+solana-rpc",
                "holdings": holdings, "summary": summarize(holdings)}

    # -- catalogue -------------------------------------------------------
    def catalog(self) -> list[dict]:
        return [{"symbol": t["symbol"], "name": t["name"], "issuer": t["issuer"],
                 "mint": t["mint"]} for t in XSTOCKS]
