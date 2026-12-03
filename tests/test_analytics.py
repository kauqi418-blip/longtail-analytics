from longtail_desk import analytics as A


def _pool(reserve=200_000, volume=400_000, price=1.0, age=30):
    return {"reserve_usd": reserve, "volume_24h_usd": volume,
            "onchain_price_usd": price, "created_days_ago": age, "holder_pct": 30}


def test_spread_pct():
    assert A.spread_pct(100, 102) == 2.0
    assert A.spread_pct(100, 97) == -3.0
    assert A.spread_pct(None, 10) is None
    assert A.spread_pct(0, 10) is None


def test_depth_tiers():
    d = A.depth_tiers(1_000_000)
    assert d["slip_1_usd"] == 10_000
    assert d["slip_0_5_usd"] < d["slip_1_usd"] < d["slip_2_usd"]


def test_turnover():
    assert A.turnover({"reserve_usd": 100, "volume_24h_usd": 250}) == 2.5
    assert A.turnover({"reserve_usd": 0, "volume_24h_usd": 250}) == 0.0


def test_arb_label():
    assert A.arb_label(1.0) == "premium on DEX"
    assert A.arb_label(-1.0) == "discount on DEX"
    assert A.arb_label(0.1) == "aligned"


def test_niche_score_rewards_turnover_and_scatter():
    good = A.niche_score(_pool(reserve=200_000, volume=600_000, age=20), holder_pct=20)
    bad = A.niche_score(_pool(reserve=8_000_000, volume=100, age=900), holder_pct=95)
    assert good > bad
    assert 0 <= good <= 100


def test_reference_price_median():
    pools = [{"onchain_price_usd": 1.0}, {"onchain_price_usd": 3.0}, {"onchain_price_usd": 2.0}]
    assert A.reference_price(pools) == 2.0
    assert A.reference_price([]) is None


def test_enrich_asset_picks_deepest_pool():
    asset = {
        "symbol": "TSLAx", "issuer": "xStocks", "reference_price_usd": 100.0,
        "pools": [
            {"dex": "Raydium", "pool_address": "p1", "reserve_usd": 50_000,
             "volume_24h_usd": 10_000, "onchain_price_usd": 103.0, "created_days_ago": 10},
            {"dex": "Orca", "pool_address": "p2", "reserve_usd": 500_000,
             "volume_24h_usd": 100_000, "onchain_price_usd": 99.0, "created_days_ago": 20},
        ],
    }
    out = A.enrich_asset(asset)
    assert out["best_pool"]["pool_address"] == "p2"
    assert out["spread_pct"] == -1.0
    assert out["arb_label"] == "discount on DEX"
    assert out["depth"]["slip_1_usd"] == 5000


def test_spread_board_sorted_by_abs_spread():
    assets = [
        A.enrich_asset({"symbol": "A", "reference_price_usd": 100, "pools": [
            {"pool_address": "a", "reserve_usd": 1000, "onchain_price_usd": 100.1}]}),
        A.enrich_asset({"symbol": "B", "reference_price_usd": 100, "pools": [
            {"pool_address": "b", "reserve_usd": 1000, "onchain_price_usd": 110}]}),
    ]
    board = A.spread_board(assets)
    assert board[0]["symbol"] == "B"


def test_liquidity_board_flattens_pools():
    assets = [A.enrich_asset({"symbol": "A", "reference_price_usd": 1, "pools": [
        {"pool_address": "a", "reserve_usd": 100, "onchain_price_usd": 1},
        {"pool_address": "b", "reserve_usd": 900, "onchain_price_usd": 1}]})]
    board = A.liquidity_board(assets)
    assert len(board) == 2
    assert board[0]["pool_address"] == "b"


def test_niche_board_sorted():
    pools = [
        {"symbol": "X", "reserve_usd": 200_000, "volume_24h_usd": 600_000, "holder_pct": 20, "created_days_ago": 10},
        {"symbol": "Y", "reserve_usd": 5_000_000, "volume_24h_usd": 1_000, "holder_pct": 90, "created_days_ago": 900},
    ]
    board = A.niche_board(pools)
    assert board[0]["symbol"] == "X"
