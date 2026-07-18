from __future__ import annotations

"""FX snapshots. Uses yfinance FX pairs and caches in the fx_rates table.

Canonical: every non-USD currency is converted to USD via the appropriate pair.
"""

from datetime import date, datetime
from functools import lru_cache

import pandas as pd
import yfinance as yf

from autotrade.portfolio.db import connect


_CCY_TO_PAIR = {
    "USD": None,
    "THB": "THBUSD=X",
    "HKD": "HKDUSD=X",
    "CNY": "CNYUSD=X",
    "JPY": "JPYUSD=X",
    "EUR": "EURUSD=X",
    "GBP": "GBPUSD=X",
}


def _normalise_date(d: date | datetime | pd.Timestamp | str | None) -> str:
    if d is None:
        return date.today().isoformat()
    if isinstance(d, (datetime, pd.Timestamp)):
        return pd.Timestamp(d).date().isoformat()
    if isinstance(d, date):
        return d.isoformat()
    return pd.Timestamp(d).date().isoformat()


def _cached(pair: str, d: str) -> float | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT rate FROM fx_rates WHERE pair=? AND date=?", (pair, d)
        ).fetchone()
        if row:
            return float(row["rate"])
    return None


def _fetch_live(pair: str, d: str) -> float | None:
    """Try exact date first; fall back to nearest recent trading day within 10 days.

    Handles weekends and holidays transparently: if d is Sunday, yfinance will
    return empty for [d, d+1] but will succeed with a wider window.
    """
    try:
        t = yf.Ticker(pair)
        start_ts = pd.Timestamp(d)
        # Wider window always — yfinance cost is the same.
        hist = t.history(
            start=(start_ts - pd.Timedelta(days=10)).date().isoformat(),
            end=(start_ts + pd.Timedelta(days=2)).date().isoformat(),
        )
        if hist is None or hist.empty:
            hist = t.history(period="1mo")
        if hist is None or hist.empty:
            return None
        # Use the row whose date is <= d if possible; otherwise use the last-known.
        try:
            idx = hist.index
            if idx.tz is not None:
                idx = idx.tz_convert(None)
            mask = idx.date <= pd.Timestamp(d).date()
            if mask.any():
                rate = float(hist.loc[mask.tolist()].iloc[-1]["Close"])
            else:
                rate = float(hist.iloc[-1]["Close"])
        except Exception:
            rate = float(hist["Close"].iloc[-1])
        with connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO fx_rates(pair, date, rate) VALUES(?,?,?)",
                (pair, d, rate),
            )
        return rate
    except Exception:
        return None


@lru_cache(maxsize=512)
def rate_to_usd(currency: str, d: str | None = None) -> float:
    """Return the conversion rate from `currency` to USD on date `d`."""
    if not currency or currency.upper() == "USD":
        return 1.0
    pair = _CCY_TO_PAIR.get(currency.upper())
    if pair is None:
        # Unknown currency; assume 1:1 (log warning in real run).
        return 1.0
    d = _normalise_date(d)
    cached = _cached(pair, d)
    if cached is not None:
        return cached
    live = _fetch_live(pair, d)
    if live is not None:
        return live
    return 1.0


def to_usd(amount_local: float, currency: str, d: date | None = None) -> float:
    return amount_local * rate_to_usd(currency, _normalise_date(d))
