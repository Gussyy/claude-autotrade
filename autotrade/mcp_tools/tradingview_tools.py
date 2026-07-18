from __future__ import annotations

"""MCP tools exposing TradingView's aggregated recommendation(s)."""

from autotrade.data.providers.tradingview_p import (
    summary as _summary,
    multi_timeframe as _multi,
)


def tradingview_summary(ticker: str, interval: str = "1d") -> dict:
    """TradingView's aggregated BUY/SELL/NEUTRAL counts + RECOMMENDATION.

    Independent of our locally-computed indicators — use for confluence or as
    a sanity check against the Technical Analyst's signal.
    """
    return _summary(ticker, interval=interval)


def tradingview_multi(ticker: str, intervals: list[str] | None = None) -> dict:
    """Multi-timeframe TradingView read (default daily + weekly) + alignment.

    daily+weekly agreement is the horizon where the system has edge — use this
    to gate momentum entries and to confirm trims when timeframes diverge.
    """
    ivs = tuple(intervals) if intervals else ("1d", "1W")
    return _multi(ticker, intervals=ivs)
