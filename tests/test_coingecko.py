import pytest

from longtail_desk.coingecko import CoinGeckoClient
from longtail_desk.config import Config
from longtail_desk.http import HttpClient


def _client(key="", responder=None):
    cfg = Config(coingecko_api_key=key or None)
    responder = responder or (lambda url, data: {"ok": True})
    calls = []

    def transport(method, url, data, headers, timeout):
        calls.append({"url": url, "data": data, "headers": headers})
        return 200, responder(url, data)

    return CoinGeckoClient(cfg, HttpClient(transport=transport, sleep=lambda _: None)), calls


def test_key_header_present():
    client, calls = _client(key="k")
    client.ping()
    assert calls[0]["headers"]["x-cg-demo-api-key"] == "k"


def test_onchain_fallback_without_key():
    client, calls = _client(key="")
    client.onchain_tokens(["m"])
    assert calls[0]["url"].startswith("https://api.geckoterminal.com/api/v2")
    assert "/onchain" not in calls[0]["url"]


def test_onchain_uses_coingecko_with_key():
    client, calls = _client(key="k")
    client.onchain_token_pools("m")
    assert calls[0]["url"].startswith("https://api.coingecko.com")
    assert "/onchain/networks/solana/tokens/m/pools" in calls[0]["url"]


def test_pool_ohlcv_params():
    client, calls = _client()
    client.onchain_pool_ohlcv("pool", timeframe="hour", limit=24)
    assert "/pools/pool/ohlcv/hour" in calls[0]["url"]
    assert calls[0]["data"]["limit"] == 24


def test_retry_then_success():
    attempts = {"n": 0}

    def transport(method, url, data, headers, timeout):
        attempts["n"] += 1
        return (503, {}) if attempts["n"] == 1 else (200, {"ok": 1})

    http = HttpClient(transport=transport, max_retries=2, sleep=lambda _: None)
    assert CoinGeckoClient(Config(), http).ping() == {"ok": 1}
    assert attempts["n"] == 2


def test_raises_after_retries():
    from longtail_desk.http import HttpError

    http = HttpClient(transport=lambda *a: (429, {}), max_retries=1, sleep=lambda _: None)
    with pytest.raises(HttpError):
        CoinGeckoClient(Config(), http).ping()
