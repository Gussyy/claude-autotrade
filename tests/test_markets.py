"""Market routing: Japan (.T) + Thai DR handling."""

from autotrade.config import market_of, is_thai_dr, dr_underlying
from autotrade.data.providers.tradingview_p import _symbol_and_exchange


def test_japan_routing():
    assert market_of("7203.T") == "JP"
    assert market_of("6758.T") == "JP"
    # non-JP unaffected
    assert market_of("CPALL.BK") == "TH"
    assert market_of("AAPL") == "US"


def test_tradingview_japan_mapping():
    sym, exch, screener = _symbol_and_exchange("7203.T")
    assert sym == "7203"
    assert exch == "TSE"
    assert screener == "japan"


def test_thai_dr_map():
    # NDX01.BK is a mapped DR; CPALL.BK is a normal Thai stock.
    assert is_thai_dr("NDX01.BK") is True
    assert is_thai_dr("ndx01.bk") is True  # case-insensitive
    assert is_thai_dr("CPALL.BK") is False
    u = dr_underlying("NDX01.BK")
    assert u["underlying"] == "QQQ"
    assert u["underlying_currency"] == "USD"
    assert dr_underlying("CPALL.BK") is None
