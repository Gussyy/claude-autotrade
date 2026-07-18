"""PiT (point-in-time) filter correctness + lookahead-bias property tests."""

from __future__ import annotations

import pandas as pd
import pytest

from autotrade.data.pit_filter import (
    assert_no_lookahead,
    pit_fundamentals,
    pit_insider,
    pit_news,
    pit_ohlcv,
)


def _ohlcv():
    idx = pd.date_range("2025-01-01", periods=20, freq="D", tz="UTC")
    return pd.DataFrame({
        "open": range(20), "high": range(20), "low": range(20),
        "close": range(20), "volume": range(20),
    }, index=idx)


def test_pit_ohlcv_truncates():
    df = _ohlcv()
    cut = pd.Timestamp("2025-01-10", tz="UTC")
    out = pit_ohlcv(df, cut)
    assert out.index.max() <= cut
    assert len(out) == 10


def test_pit_ohlcv_localises_naive_index():
    df = _ohlcv()
    df.index = df.index.tz_localize(None)  # make naive
    cut = pd.Timestamp("2025-01-05", tz="UTC")
    out = pit_ohlcv(df, cut)
    assert out.index.tz is not None
    assert out.index.max() <= cut


def test_pit_fundamentals_uses_as_of_not_period_end():
    # Filing dated 2025-06-15 about period 2025-03-31 must NOT be visible on 2025-05-01
    df = pd.DataFrame([
        {"period_end": "2025-03-31", "as_of": "2025-06-15", "revenue": 100},
        {"period_end": "2024-12-31", "as_of": "2025-03-10", "revenue": 80},
    ])
    out = pit_fundamentals(df, pd.Timestamp("2025-05-01", tz="UTC"))
    assert len(out) == 1
    assert out.iloc[0]["period_end"] == "2024-12-31"


def test_pit_fundamentals_missing_as_of_returns_empty():
    df = pd.DataFrame([{"period_end": "2025-03-31", "revenue": 100}])
    out = pit_fundamentals(df, pd.Timestamp("2025-05-01", tz="UTC"))
    assert out.empty  # fail-safe: no filing_date = cannot trust


def test_pit_news_filters_future():
    items = [
        {"headline": "old", "published_at": pd.Timestamp("2025-01-01", tz="UTC")},
        {"headline": "future", "published_at": pd.Timestamp("2026-01-01", tz="UTC")},
    ]
    out = pit_news(items, pd.Timestamp("2025-06-01", tz="UTC"))
    assert [n["headline"] for n in out] == ["old"]


def test_pit_insider_filters_future():
    items = [
        {"filing_date": pd.Timestamp("2025-01-15", tz="UTC"), "transaction_type": "BUY"},
        {"filing_date": pd.Timestamp("2026-01-15", tz="UTC"), "transaction_type": "SELL"},
    ]
    out = pit_insider(items, pd.Timestamp("2025-06-01", tz="UTC"))
    assert len(out) == 1
    assert out[0]["transaction_type"] == "BUY"


def test_assert_no_lookahead_raises_on_leak():
    class S:
        ohlcv = _ohlcv()
        fundamentals = pd.DataFrame()
        news = []
        insider = []

    # OHLCV extends through 2025-01-20; request as_of 2025-01-10 should raise.
    with pytest.raises(AssertionError):
        assert_no_lookahead(S(), pd.Timestamp("2025-01-10", tz="UTC"))


def test_assert_no_lookahead_passes_when_clean():
    df = _ohlcv().iloc[:5]  # only through 2025-01-05

    class S:
        ohlcv = df
        fundamentals = pd.DataFrame()
        news = []
        insider = []

    # Should not raise.
    assert_no_lookahead(S(), pd.Timestamp("2025-01-10", tz="UTC"))
