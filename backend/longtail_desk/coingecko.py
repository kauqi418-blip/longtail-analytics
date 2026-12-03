"""CoinGecko API client (market + onchain), with keyless GeckoTerminal fallback."""
from __future__ import annotations

from .config import Config
from .http import HttpClient


class CoinGeckoClient:
    def __init__(self, config: Config, http: HttpClient | None = None) -> None:
        self.config = config
        self.http = http or HttpClient(config.timeout, config.max_retries)

    @property
    def has_key(self) -> bool:
        return bool(self.config.coingecko_api_key)

    @property
    def is_pro(self) -> bool:
        """Analyst/Pro plans are served from the Pro host and need x-cg-pro-api-key."""
        return "pro-api.coingecko.com" in self.config.coingecko_base_url

    def _headers(self) -> dict:
        headers = {"Accept": "application/json"}
        if self.has_key:
            header = "x-cg-pro-api-key" if self.is_pro else "x-cg-demo-api-key"
            headers[header] = self.config.coingecko_api_key  # type: ignore[assignment]
        return headers

    def _base(self, path: str) -> str:
        return f"{self.config.coingecko_base_url}{path}"

    def _onchain(self, path: str) -> str:
        if self.has_key:
            return f"{self.config.coingecko_base_url}{path}"
        return f"{self.config.geckoterminal_base_url}{path.replace('/onchain', '', 1)}"

    def _get(self, url: str, params: dict | None = None):
        return self.http.get_json(url, params=params, headers=self._headers())

    @staticmethod
    def _join(ids) -> str:
        return ids if isinstance(ids, str) else ",".join(ids)

    # market
    def ping(self) -> dict:
        return self._get(self._base("/ping"))

    def simple_price(self, ids, vs_currency: str = "usd", include_24hr_change: bool = True) -> dict:
        return self._get(self._base("/simple/price"), {
            "ids": self._join(ids),
            "vs_currencies": vs_currency,
            "include_24hr_change": str(include_24hr_change).lower(),
        })

    def coin_markets(self, ids, vs_currency: str = "usd") -> list:
        return self._get(self._base("/coins/markets"),
                         {"vs_currency": vs_currency, "ids": self._join(ids)})

    # onchain
    def onchain_tokens(self, addresses, network: str = "solana") -> dict:
        return self._get(self._onchain(f"/onchain/networks/{network}/tokens/multi/{self._join(addresses)}"))

    def onchain_token_pools(self, address: str, network: str = "solana") -> dict:
        return self._get(self._onchain(f"/onchain/networks/{network}/tokens/{address}/pools"))

    def onchain_pools(self, addresses, network: str = "solana") -> dict:
        return self._get(self._onchain(f"/onchain/networks/{network}/pools/multi/{self._join(addresses)}"))

    def onchain_pool(self, pool_address: str, network: str = "solana") -> dict:
        return self._get(self._onchain(f"/onchain/networks/{network}/pools/{pool_address}"))

    def onchain_pool_ohlcv(self, pool_address: str, timeframe: str = "day", aggregate: int = 1,
                           limit: int = 60, network: str = "solana") -> dict:
        return self._get(
            self._onchain(f"/onchain/networks/{network}/pools/{pool_address}/ohlcv/{timeframe}"),
            {"aggregate": aggregate, "limit": limit})

    def onchain_trending_pools(self, network: str = "solana", duration: str = "24h") -> dict:
        return self._get(self._onchain(f"/onchain/networks/{network}/trending_pools"), {"duration": duration})

    def onchain_new_pools(self, network: str = "solana") -> dict:
        return self._get(self._onchain(f"/onchain/networks/{network}/new_pools"))
