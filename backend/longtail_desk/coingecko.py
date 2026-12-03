"""CoinGecko API client (market + onchain), with keyless GeckoTerminal fallback."""
from __future__ import annotations

from .config import Config
from .http import HttpClient, HttpError

# CoinGecko serves Demo keys from the public host and Analyst/Pro keys from the
# Pro host. A Pro key sent to the public host answers HTTP 400 with error_code
# 10010 ("please change your root URL ... to pro-api.coingecko.com"). We detect
# that and retry once against the Pro host so a deployment that only set
# COINGECKO_API_KEY still works instead of returning empty data.
PUBLIC_BASE_URL = "https://api.coingecko.com/api/v3"
PRO_BASE_URL = "https://pro-api.coingecko.com/api/v3"


def _is_pro_host_required(exc: Exception) -> bool:
    msg = str(exc)
    return "pro-api.coingecko.com" in msg or "10010" in msg


class CoinGeckoClient:
    def __init__(self, config: Config, http: HttpClient | None = None) -> None:
        self.config = config
        self.http = http or HttpClient(config.timeout, config.max_retries)
        self._base_url = config.coingecko_base_url

    @property
    def has_key(self) -> bool:
        return bool(self.config.coingecko_api_key)

    @property
    def is_pro(self) -> bool:
        """Analyst/Pro plans are served from the Pro host and need x-cg-pro-api-key."""
        return "pro-api.coingecko.com" in self._base_url

    def _headers(self) -> dict:
        headers = {"Accept": "application/json"}
        if self.has_key:
            header = "x-cg-pro-api-key" if self.is_pro else "x-cg-demo-api-key"
            headers[header] = self.config.coingecko_api_key  # type: ignore[assignment]
        return headers

    def _base(self, path: str) -> str:
        return f"{self._base_url}{path}"

    def _onchain(self, path: str) -> str:
        if self.has_key:
            return f"{self._base_url}{path}"
        return f"{self.config.geckoterminal_base_url}{path.replace('/onchain', '', 1)}"

    def _get(self, url: str, params: dict | None = None):
        try:
            return self.http.get_json(url, params=params, headers=self._headers())
        except HttpError as exc:
            # A Pro/Analyst key configured against the public host: switch once.
            if self.has_key and not self.is_pro and _is_pro_host_required(exc):
                self._base_url = PRO_BASE_URL
                url = url.replace(PUBLIC_BASE_URL, PRO_BASE_URL)
                return self.http.get_json(url, params=params, headers=self._headers())
            raise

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
