from longtail_desk import portfolio as P


def _account(mint, amount, decimals=6):
    return {"account": {"data": {"parsed": {"info": {
        "mint": mint,
        "tokenAmount": {"uiAmount": amount, "decimals": decimals},
    }}}}}


def test_parse_token_accounts():
    accounts = [_account("mintA", 12.5), _account("mintB", 0)]
    parsed = P.parse_token_accounts(accounts)
    assert parsed == [{"mint": "mintA", "amount": 12.5, "decimals": 6}]


def test_build_holdings_and_values():
    tokens = [{"mint": "mintA", "amount": 10, "decimals": 6}]
    holdings = P.build_holdings(tokens, {"mintA": 100.0}, {"mintA": 10.0},
                                sol_lamports=2_000_000_000, sol_price=200.0, sol_change=0.0,
                                symbol_by_mint={"mintA": "AAPLx"})
    assert holdings[0]["symbol"] == "AAPLx"  # sorted by value: 1000 > 400
    aapl = next(h for h in holdings if h["symbol"] == "AAPLx")
    assert aapl["value_usd"] == 1000.0
    assert aapl["pnl_24h_usd"] == round(1000 - 1000 / 1.1, 2)


def test_build_holdings_skips_unknown_price():
    tokens = [{"mint": "unknown", "amount": 5, "decimals": 6}]
    assert P.build_holdings(tokens, {}) == []


def test_summarize():
    holdings = [
        {"symbol": "AAPLx", "value_usd": 1000.0, "pnl_24h_usd": 50.0},
        {"symbol": "SOL", "value_usd": 400.0, "pnl_24h_usd": -10.0},
    ]
    s = P.summarize(holdings)
    assert s["total_value_usd"] == 1400.0
    assert s["pnl_24h_usd"] == 40.0
    assert s["positions"] == 2
    assert s["top_position"] == "AAPLx"
    assert s["tokenized_stock_value_usd"] == 1000.0


def test_summarize_empty():
    s = P.summarize([])
    assert s["total_value_usd"] == 0
    assert s["positions"] == 0
