from __future__ import annotations

"""Portfolio MCP tools: record trades, snapshot, heat, position sizing."""

from autotrade.portfolio.heat import portfolio_heat as _portfolio_heat
from autotrade.portfolio.lots import TradeInput, record as _record
from autotrade.portfolio.pnl import snapshot as _snapshot
from autotrade.portfolio.sizing import fixed_fractional as _ff, kelly as _kelly


def record_trade(
    ticker: str,
    side: str,
    qty: float,
    price_local: float,
    currency: str,
    trade_date: str,
    fees_local: float = 0.0,
    note: str | None = None,
) -> dict:
    """Record a BUY or SELL. FIFO lot accounting; returns realisations on SELL.

    Args:
        ticker: e.g. "AAPL", "PTT.BK", "0700.HK", "600519.SS".
        side: "BUY" or "SELL".
        qty: shares (positive).
        price_local: fill price in the stock's local currency.
        currency: "USD", "THB", "HKD", or "CNY".
        trade_date: ISO date (YYYY-MM-DD).
        fees_local: commission + SEC fees etc., in local currency.
    """
    t = TradeInput(
        ticker=ticker, side=side, qty=qty, price_local=price_local,
        currency=currency.upper(), trade_date=trade_date,
        fees_local=fees_local, note=note,
    )
    return {"ok": True, **_record(t)}


def portfolio_snapshot() -> dict:
    """Full book mark-to-market with multi-currency P&L."""
    return {"ok": True, **_snapshot()}


def portfolio_heat() -> dict:
    """Portfolio heat + concentration. Fails CI if heat > 5%."""
    return {"ok": True, **_portfolio_heat()}


def position_size(
    *,
    account_value_usd: float,
    entry_price: float,
    stop_price: float,
    method: str = "fixed",
    account_risk_pct: float = 0.01,
    win_rate: float | None = None,
    win_loss_ratio: float | None = None,
    kelly_fraction: float = 0.25,
) -> dict:
    """Compute suggested position size.

    method:
        "fixed": account_risk_pct of NAV divided by (entry - stop).
        "kelly": needs win_rate + win_loss_ratio; uses QUARTER Kelly by default.
    """
    m = method.lower()
    if m == "fixed":
        r = _ff(
            account_value_usd=account_value_usd,
            entry_price=entry_price, stop_price=stop_price,
            account_risk_pct=account_risk_pct,
        )
    elif m == "kelly":
        if win_rate is None or win_loss_ratio is None:
            return {"ok": False, "error": "kelly requires win_rate and win_loss_ratio"}
        r = _kelly(
            account_value_usd=account_value_usd,
            entry_price=entry_price, stop_price=stop_price,
            win_rate=win_rate, win_loss_ratio=win_loss_ratio,
            kelly_fraction=kelly_fraction,
        )
    else:
        return {"ok": False, "error": f"unknown method '{method}' (fixed|kelly)"}
    return {"ok": True, "qty": r.qty, "dollar_risk": r.dollar_risk,
            "kelly_pct": r.kelly_pct, "fractional_kelly_pct": r.fractional_kelly_pct,
            "method": r.method, "notes": r.notes}
