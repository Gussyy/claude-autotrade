from __future__ import annotations

"""Data-retrieval MCP tools.

Every tool is PiT-aware: the caller passes an `as_of` date; the filter strips
anything more recent. Without `as_of`, "now" is used.
"""

from datetime import date

from autotrade.analysis.technical import compute as tech_compute
from autotrade.data.news_sanitiser import sanitise
from autotrade.data.universal import fetch_snapshot


def price_query(ticker: str, lookback_days: int = 120, as_of: str | None = None) -> dict:
    """Return last OHLCV rows up to `as_of` (inclusive).

    Args:
        ticker: e.g. "AAPL", "PTT.BK", "0700.HK", "600519.SS".
        lookback_days: number of calendar days of history.
        as_of: ISO date (YYYY-MM-DD); None = now.
    """
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=lookback_days)
    df = snap.ohlcv
    last_n = df.tail(60) if len(df) > 60 else df
    return {
        "ok": not df.empty,
        "ticker": snap.ticker,
        "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "rows": len(df),
        "last_close": snap.last_price(),
        "recent": [
            {
                "date": idx.date().isoformat(),
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": float(row["volume"]) if "volume" in row else None,
            }
            for idx, row in last_n.iterrows()
        ],
    }


def fundamental_query(ticker: str, as_of: str | None = None) -> dict:
    """Return the most-recent PiT fundamentals available for `ticker`."""
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=365 * 3)
    df = snap.fundamentals
    if df is None or df.empty:
        return {
            "ok": False,
            "ticker": snap.ticker,
            "market": snap.market,
            "as_of": snap.as_of.isoformat(),
            "error": "no fundamentals available",
        }
    out_rows = []
    for _, r in df.sort_values("as_of").iterrows():
        row = {k: (v if v is None or isinstance(v, (int, float, bool, str)) else str(v))
               for k, v in r.items()}
        # Coerce Timestamp-like keys to iso strings
        for key in ("period_end", "as_of"):
            if key in row and row[key] is not None and not isinstance(row[key], str):
                try:
                    row[key] = str(row[key])
                except Exception:
                    pass
        out_rows.append(row)
    return {
        "ok": True,
        "ticker": snap.ticker,
        "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "rows": out_rows[-6:],  # last 6 periods is enough for forensic + valuation
        "total_periods": len(out_rows),
    }


def technical_indicators(ticker: str, lookback_days: int = 400, as_of: str | None = None) -> dict:
    """Compute RSI/MACD/ADX/ATR/BB/VWAP + 6m momentum + 52w highs/lows."""
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=lookback_days)
    t = tech_compute(snap.ohlcv)
    if t is None:
        return {
            "ok": False,
            "ticker": snap.ticker,
            "as_of": snap.as_of.isoformat(),
            "error": "insufficient OHLCV history",
        }
    return {
        "ok": True,
        "ticker": snap.ticker,
        "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "indicators": t.to_dict(),
    }


def news_search(ticker: str, lookback_days: int = 30, as_of: str | None = None,
                limit: int = 20) -> dict:
    """Sanitised news list. Prompt-injection patterns are neutralised before return."""
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=lookback_days)
    sanitised = sanitise(snap.news)[:limit]
    return {
        "ok": True,
        "ticker": snap.ticker,
        "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "count": len(sanitised),
        "items": [
            {
                "headline": s.headline,
                "source": s.source,
                "url": s.url,
                "published_at": (s.published_at.isoformat() if hasattr(s.published_at, "isoformat") else str(s.published_at)),
                "source_whitelisted": s.source_whitelisted,
                "neutralised_tokens": s.neutralised_tokens,
                "summary": s.summary,
            }
            for s in sanitised
        ],
    }


def insider_filings(ticker: str, lookback_days: int = 180, as_of: str | None = None) -> dict:
    """Recent insider transactions (Form 4 via Finnhub for US; empty for non-US unless data source supports it)."""
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=lookback_days)
    return {
        "ok": True,
        "ticker": snap.ticker,
        "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "count": len(snap.insider),
        "items": [
            {
                "filer_name": i.get("filer_name"),
                "filer_role": i.get("filer_role"),
                "transaction_type": i.get("transaction_type"),
                "shares": i.get("shares"),
                "price": i.get("price"),
                "filing_date": i["filing_date"].isoformat() if hasattr(i.get("filing_date"), "isoformat") else str(i.get("filing_date")),
                "transaction_date": i["transaction_date"].isoformat() if hasattr(i.get("transaction_date"), "isoformat") else str(i.get("transaction_date")),
            }
            for i in snap.insider
        ],
    }
