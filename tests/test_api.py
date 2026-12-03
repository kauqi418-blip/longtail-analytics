import json
import threading
import urllib.request

from longtail_desk.api import route
from longtail_desk.app import create_server
from longtail_desk.config import Config
from longtail_desk.provider import DashboardProvider


def _provider():
    return DashboardProvider(Config(use_mock=True))


def test_route_health():
    status, payload = route(_provider(), "/api/health")
    assert status == 200 and payload["mode"] == "mock"


def test_route_assets():
    status, payload = route(_provider(), "/api/assets")
    assert status == 200 and payload["assets"]


def test_route_spreads_and_liquidity_and_niche():
    p = _provider()
    for path in ("/api/spreads", "/api/liquidity", "/api/niche"):
        status, payload = route(p, path)
        assert status == 200
        assert payload


def test_route_ohlcv_requires_pool():
    assert route(_provider(), "/api/ohlcv")[0] == 400


def test_route_ohlcv_ok():
    pool = _provider().assets()[0]["pools"][0]["pool_address"]
    status, payload = route(_provider(), "/api/ohlcv", {"pool": [pool], "limit": ["10"]})
    assert status == 200
    assert len(payload["candles"]) == 10


def test_route_portfolio_requires_wallet():
    assert route(_provider(), "/api/portfolio")[0] == 400


def test_route_portfolio_ok():
    status, payload = route(_provider(), "/api/portfolio", {"wallet": ["abc123"]})
    assert status == 200
    assert payload["holdings"]


def test_route_unknown_is_404():
    assert route(_provider(), "/api/nope")[0] == 404


def test_trailing_slash_tolerated():
    assert route(_provider(), "/api/health/")[0] == 200


def test_server_end_to_end_serves_api_and_static():
    httpd = create_server("127.0.0.1", 0, _provider())
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    try:
        with urllib.request.urlopen(f"{base}/api/health") as r:
            assert json.loads(r.read())["mode"] == "mock"
        with urllib.request.urlopen(f"{base}/api/spreads") as r:
            assert json.loads(r.read())["spreads"]
        with urllib.request.urlopen(f"{base}/") as r:
            assert "Long-Tail Desk" in r.read().decode("utf-8")
        with urllib.request.urlopen(f"{base}/app.js") as r:
            assert r.status == 200
    finally:
        httpd.shutdown()
        thread.join(timeout=2)
