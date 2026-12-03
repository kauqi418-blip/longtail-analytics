from longtail_desk.config import Config
from longtail_desk.provider import DashboardProvider


def _mock():
    return DashboardProvider(Config(use_mock=True))


def test_health_reports_mock():
    h = _mock().health()
    assert h["mode"] == "mock"
    assert h["status"] == "ok"


def test_assets_enriched():
    assets = _mock().assets()
    assert assets
    a = assets[0]
    assert "best_pool" in a
    assert a["depth"]["slip_1_usd"] >= 0
    assert a["pools"][0]["spread_pct"] is not None


def test_spreads_board():
    rows = _mock().spreads()
    assert rows
    spreads = [abs(r["spread_pct"] or 0) for r in rows]
    assert spreads == sorted(spreads, reverse=True)


def test_liquidity_board():
    rows = _mock().liquidity()
    assert rows
    assert rows[0]["reserve_usd"] >= rows[-1]["reserve_usd"]


def test_niche_board():
    rows = _mock().niche()
    assert rows
    scores = [r["niche_score"] for r in rows]
    assert scores == sorted(scores, reverse=True)


def test_ohlcv_candles():
    pool = _mock().assets()[0]["pools"][0]["pool_address"]
    candles = _mock().ohlcv(pool, limit=30)
    assert len(candles) == 30
    assert {"t", "o", "h", "l", "c", "v"} <= set(candles[0])


def test_portfolio_mock():
    pf = _mock().portfolio("DemoWallet1111111111111111111111111111111111")
    assert pf["summary"]["total_value_usd"] > 0
    assert any(h["symbol"] == "SOL" for h in pf["holdings"])
    assert any(h["symbol"] == "TSLAx" for h in pf["holdings"])


def test_catalog_has_mints():
    tokens = _mock().catalog()
    assert any(t["symbol"] == "TSLAx" and t["mint"] for t in tokens)
