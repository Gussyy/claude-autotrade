from __future__ import annotations

"""Virtual paper-portfolio used by the replay engine.

Not persistent — each replay_run owns one in-memory `VirtualPortfolio`. Trades
execute at next-day open price with market-specific slippage applied. Cost and
P&L are tracked in USD for comparability across markets.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date

import pandas as pd

from autotrade.config import slippage_bps, market_of
from autotrade.portfolio.fx import rate_to_usd


@dataclass
class VirtualLot:
    ticker: str
    qty: float
    cost_local: float
    currency: str
    fx_at_open: float
    open_date: pd.Timestamp


@dataclass
class VirtualPortfolio:
    cash_usd: float = 100_000.0
    realised_usd: float = 0.0
    lots: dict[str, list[VirtualLot]] = field(default_factory=lambda: defaultdict(list))
    equity_curve: list[tuple[pd.Timestamp, float]] = field(default_factory=list)

    def _slippage_factor(self, market: str, side: str) -> float:
        bps = slippage_bps(market)
        factor = bps / 10_000
        # buy: pay up; sell: receive less
        return (1 + factor) if side == "BUY" else (1 - factor)

    def apply_decision(
        self,
        *,
        ticker: str,
        action: str,
        price_local: float,
        currency: str,
        date_ts: pd.Timestamp,
        notional_usd: float,
    ) -> dict:
        if action not in {"BUY", "ADD", "SELL", "TRIM"}:
            return {"action": action, "skipped": True}

        market = market_of(ticker)
        fx = rate_to_usd(currency, date_ts.date().isoformat())
        slip = self._slippage_factor(market, "BUY" if action in {"BUY", "ADD"} else "SELL")
        exec_price_local = price_local * slip

        if action in {"BUY", "ADD"}:
            usd_cost = notional_usd
            qty = (usd_cost / fx) / exec_price_local if fx and exec_price_local else 0
            if qty <= 0 or usd_cost > self.cash_usd:
                return {"action": action, "skipped": True, "reason": "insufficient_cash"}
            self.cash_usd -= usd_cost
            self.lots[ticker].append(VirtualLot(
                ticker=ticker, qty=qty,
                cost_local=exec_price_local,
                currency=currency, fx_at_open=fx,
                open_date=date_ts,
            ))
            return {"action": action, "qty": qty, "price_local": exec_price_local, "usd_cost": usd_cost}

        # SELL / TRIM
        open_lots = self.lots.get(ticker, [])
        if not open_lots:
            return {"action": action, "skipped": True, "reason": "no_position"}
        total_qty = sum(l.qty for l in open_lots)
        sell_qty = total_qty if action == "SELL" else total_qty * 0.5  # TRIM = half
        remaining = sell_qty
        pnl_usd = 0.0
        new_lots: list[VirtualLot] = []
        for lot in open_lots:
            if remaining <= 0:
                new_lots.append(lot)
                continue
            take = min(lot.qty, remaining)
            proceeds_local = take * exec_price_local
            cost_local = take * lot.cost_local
            pnl_usd += (proceeds_local * fx) - (cost_local * lot.fx_at_open)
            new_lots.append(VirtualLot(
                ticker=lot.ticker, qty=lot.qty - take,
                cost_local=lot.cost_local, currency=lot.currency,
                fx_at_open=lot.fx_at_open, open_date=lot.open_date,
            ) if lot.qty - take > 1e-9 else None)
            remaining -= take
        self.lots[ticker] = [l for l in new_lots if l is not None and l.qty > 1e-9]
        self.realised_usd += pnl_usd
        self.cash_usd += (sell_qty * exec_price_local * fx)
        return {"action": action, "qty": sell_qty, "price_local": exec_price_local,
                "pnl_usd": pnl_usd}

    def mark_to_market_usd(self, prices_local: dict[str, float], fx_rates: dict[str, float]) -> float:
        """Compute total NAV in USD given a spot price per ticker and FX table."""
        mkt = 0.0
        for ticker, lots in self.lots.items():
            price = prices_local.get(ticker)
            if price is None or not lots:
                continue
            currency = lots[0].currency
            fx = fx_rates.get(currency) or rate_to_usd(currency)
            qty = sum(l.qty for l in lots)
            mkt += qty * price * fx
        return self.cash_usd + mkt

    def record_equity(self, ts: pd.Timestamp, equity_usd: float) -> None:
        self.equity_curve.append((ts, equity_usd))

    def equity_series(self) -> pd.Series:
        if not self.equity_curve:
            return pd.Series(dtype=float)
        s = pd.Series({ts: v for ts, v in self.equity_curve}).sort_index()
        return s
