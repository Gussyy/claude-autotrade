from __future__ import annotations

"""Price breach watcher: held tickers crossing stop or target from the journal."""

from autotrade.alerts.engine import emit
from autotrade.data.providers import yfinance_p
from autotrade.portfolio.db import connect
from datetime import date, timedelta


def _open_journal_levels() -> list[dict]:
    """Return OPEN journal entries with ticker + stop + target."""
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT d.ticker, d.market, j.decision_id, j.stop_price, j.target_price
            FROM journal j JOIN decisions d ON d.id = j.decision_id
            WHERE j.status='OPEN'
            """
        ).fetchall()
    return [dict(r) for r in rows]


def _latest_close(ticker: str) -> float | None:
    end = date.today()
    start = end - timedelta(days=10)
    df = yfinance_p.ohlcv(ticker, start, end)
    if df is None or df.empty:
        return None
    return float(df["close"].iloc[-1])


def sweep() -> dict:
    """Check each open journal position against latest close. Emit URGENT on breach."""
    emitted = []
    for lv in _open_journal_levels():
        price = _latest_close(lv["ticker"])
        if price is None:
            continue
        stop = lv["stop_price"]
        target = lv["target_price"]
        payload_base = {
            "ticker": lv["ticker"],
            "decision_id": lv["decision_id"],
            "current_price": price,
            "stop_price": stop,
            "target_price": target,
        }
        if stop is not None and price <= stop:
            r = emit(
                "URGENT", "SELL", lv["ticker"],
                {**payload_base, "action": "SELL",
                 "reason": f"price {price:.2f} breached stop {stop:.2f}",
                 "why": [f"close {price:.2f} <= stop {stop:.2f}"],
                 "conviction": 1.0},
                conviction=1.0,
                decision_id=lv["decision_id"],
            )
            emitted.append(r)
        elif target is not None and price >= target:
            r = emit(
                "URGENT", "TRIM", lv["ticker"],
                {**payload_base, "action": "TRIM",
                 "reason": f"price {price:.2f} hit target {target:.2f}; lock 50%",
                 "why": [f"close {price:.2f} >= target {target:.2f}"],
                 "conviction": 0.9},
                conviction=0.9,
                decision_id=lv["decision_id"],
            )
            emitted.append(r)
    return {"ok": True, "checked": len(_open_journal_levels()), "emitted": len(emitted)}
