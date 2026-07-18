from __future__ import annotations

"""Portfolio mark-to-market and snapshot."""

from datetime import date, timedelta

import pandas as pd

from autotrade.data.providers import akshare_p, yfinance_p
from autotrade.portfolio.fx import rate_to_usd
from autotrade.portfolio.lots import open_positions, total_realised_usd


def _spot_price(ticker: str, market: str) -> float | None:
    today = date.today()
    start = today - timedelta(days=30)  # covers weekends + holidays
    try:
        # yfinance primary for all markets (supports .BK / .HK / .SS / .SZ);
        # AkShare fallback for CN if yfinance returns empty.
        df = yfinance_p.ohlcv(ticker, start, today)
        if (df is None or df.empty) and market == "CN":
            df = akshare_p.ohlcv(ticker, start, today)
        if df is None or df.empty:
            return None
        return float(df["close"].iloc[-1])
    except Exception:
        return None


def snapshot() -> dict:
    """Mark-to-market the entire book; return a structured snapshot dict.

    Shape:
      {
        "positions": [ {ticker, market, currency, qty, avg_cost_local,
                        last_price_local, mkt_value_local, mkt_value_usd,
                        unrealised_local, unrealised_usd, unrealised_pct}, ... ],
        "totals": {cost_usd, mkt_value_usd, unrealised_usd, realised_usd, total_pl_usd},
        "as_of": iso-date
      }
    """
    df = open_positions()
    rows: list[dict] = []
    for _, r in df.iterrows():
        price = _spot_price(r["ticker"], r["market"])
        qty = r["qty"]
        avg_cost = r["avg_cost_local"]
        currency = r["currency"]
        fx = rate_to_usd(currency)
        mkt_local = price * qty if price is not None else None
        mkt_usd = mkt_local * fx if mkt_local is not None else None
        cost_local = avg_cost * qty
        unreal_local = (price - avg_cost) * qty if price is not None else None
        unreal_usd = unreal_local * fx if unreal_local is not None else None
        unreal_pct = (price / avg_cost - 1) if price is not None and avg_cost else None
        rows.append({
            "ticker": r["ticker"],
            "market": r["market"],
            "currency": currency,
            "qty": qty,
            "avg_cost_local": avg_cost,
            "last_price_local": price,
            "mkt_value_local": mkt_local,
            "mkt_value_usd": mkt_usd,
            "cost_usd": r["cost_usd"],
            "unrealised_local": unreal_local,
            "unrealised_usd": unreal_usd,
            "unrealised_pct": unreal_pct,
            "first_open_date": r["first_open_date"],
        })

    cost_usd = sum(r["cost_usd"] or 0 for r in rows)
    mkt_usd = sum((r["mkt_value_usd"] or 0) for r in rows)
    unreal_usd = sum((r["unrealised_usd"] or 0) for r in rows)
    realised_usd = total_realised_usd()

    return {
        "as_of": date.today().isoformat(),
        "positions": rows,
        "totals": {
            "cost_usd": cost_usd,
            "mkt_value_usd": mkt_usd,
            "unrealised_usd": unreal_usd,
            "realised_usd": realised_usd,
            "total_pl_usd": unreal_usd + realised_usd,
        },
    }
