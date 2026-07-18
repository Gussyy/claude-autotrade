from __future__ import annotations

"""FIFO lot accounting.

On BUY:  create one lot row with qty, cost_per_share, currency, fx.
On SELL: drain lots oldest-first until sell qty satisfied; record realisations.

All local-currency amounts are stored as-is; USD conversion is applied at the
*time of the trade* using yfinance FX so realised PnL has stable FX attribution.
Unrealised PnL uses *current* FX, because the position is still open.
"""

from dataclasses import dataclass
from datetime import date, datetime

import pandas as pd

from autotrade.config import market_of
from autotrade.portfolio.db import connect
from autotrade.portfolio.fx import rate_to_usd, to_usd


@dataclass
class TradeInput:
    ticker: str
    side: str              # "BUY" or "SELL"
    qty: float
    price_local: float
    currency: str
    trade_date: date | datetime | str
    fees_local: float = 0.0
    note: str | None = None

    def market(self) -> str:
        return market_of(self.ticker)


def _iso(d) -> str:
    if isinstance(d, str):
        return pd.Timestamp(d).date().isoformat()
    if isinstance(d, datetime):
        return d.date().isoformat()
    if isinstance(d, date):
        return d.isoformat()
    return pd.Timestamp(d).date().isoformat()


def record(trade: TradeInput) -> dict:
    """Record a trade, update lots (BUY creates / SELL drains), return a summary dict."""
    side = trade.side.upper()
    if side not in {"BUY", "SELL"}:
        raise ValueError(f"Invalid side: {trade.side}")

    d_iso = _iso(trade.trade_date)
    market = trade.market()
    fx = rate_to_usd(trade.currency, d_iso)

    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO trades(ticker, market, side, qty, price_local, fees_local, "
            " currency, fx_to_usd, trade_date, note) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (trade.ticker, market, side, trade.qty, trade.price_local,
             trade.fees_local, trade.currency, fx, d_iso, trade.note),
        )
        trade_id = cur.lastrowid

        summary = {
            "trade_id": trade_id,
            "ticker": trade.ticker,
            "market": market,
            "side": side,
            "qty": trade.qty,
            "price_local": trade.price_local,
            "currency": trade.currency,
            "fx_to_usd": fx,
        }

        if side == "BUY":
            cost_per_share = trade.price_local + (trade.fees_local / trade.qty if trade.qty else 0)
            conn.execute(
                "INSERT INTO lots(trade_id, ticker, market, qty_remaining, "
                " cost_per_share_local, currency, fx_to_usd, open_date) "
                " VALUES(?,?,?,?,?,?,?,?)",
                (trade_id, trade.ticker, market, trade.qty, cost_per_share,
                 trade.currency, fx, d_iso),
            )
            summary["lot_opened"] = True
            return summary

        # SELL: drain lots FIFO
        remaining_to_sell = trade.qty
        realisations: list[dict] = []
        open_lots = conn.execute(
            "SELECT * FROM lots WHERE ticker=? AND status='OPEN' ORDER BY open_date ASC, id ASC",
            (trade.ticker,),
        ).fetchall()

        total_open_qty = sum(float(r["qty_remaining"]) for r in open_lots)
        if total_open_qty < remaining_to_sell - 1e-9:
            raise ValueError(
                f"SELL qty {trade.qty} > open qty {total_open_qty} for {trade.ticker}"
            )

        for lot in open_lots:
            if remaining_to_sell <= 0:
                break
            take = min(float(lot["qty_remaining"]), remaining_to_sell)
            proceeds = take * trade.price_local
            cost = take * float(lot["cost_per_share_local"])
            pnl_local = proceeds - cost
            # Use today's FX for proceeds side; lot FX for cost side.
            pnl_usd = proceeds * fx - cost * float(lot["fx_to_usd"])

            conn.execute(
                "INSERT INTO realisations(sell_trade_id, lot_id, qty, proceeds_local, "
                " cost_local, pnl_local, pnl_usd, currency) VALUES(?,?,?,?,?,?,?,?)",
                (trade_id, lot["id"], take, proceeds, cost, pnl_local, pnl_usd,
                 trade.currency),
            )

            new_qty = float(lot["qty_remaining"]) - take
            if new_qty <= 1e-9:
                conn.execute("UPDATE lots SET qty_remaining=0, status='CLOSED' WHERE id=?", (lot["id"],))
            else:
                conn.execute("UPDATE lots SET qty_remaining=? WHERE id=?", (new_qty, lot["id"]))
            realisations.append({
                "lot_id": lot["id"], "qty": take, "pnl_local": pnl_local, "pnl_usd": pnl_usd,
            })
            remaining_to_sell -= take

        summary["realisations"] = realisations
        return summary


def open_positions() -> pd.DataFrame:
    """Aggregate open lots by ticker → qty + weighted avg cost."""
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT ticker, market, currency,
                   SUM(qty_remaining)                                      AS qty,
                   SUM(qty_remaining * cost_per_share_local)               AS cost_local_total,
                   SUM(qty_remaining * cost_per_share_local * fx_to_usd)   AS cost_usd_total,
                   MIN(open_date)                                          AS first_open_date
            FROM lots WHERE status='OPEN' GROUP BY ticker, market, currency
            """
        ).fetchall()
    if not rows:
        return pd.DataFrame(columns=[
            "ticker", "market", "currency", "qty", "avg_cost_local", "cost_usd", "first_open_date",
        ])
    data = []
    for r in rows:
        qty = float(r["qty"]) if r["qty"] else 0.0
        if qty <= 0:
            continue
        avg_cost_local = (float(r["cost_local_total"]) / qty) if qty else None
        data.append({
            "ticker": r["ticker"],
            "market": r["market"],
            "currency": r["currency"],
            "qty": qty,
            "avg_cost_local": avg_cost_local,
            "cost_usd": float(r["cost_usd_total"]),
            "first_open_date": r["first_open_date"],
        })
    return pd.DataFrame(data)


def total_realised_usd() -> float:
    with connect() as conn:
        row = conn.execute("SELECT COALESCE(SUM(pnl_usd), 0.0) AS total FROM realisations").fetchone()
        return float(row["total"])
