"""Post-hoc re-scoring of an existing hybrid replay with a regime filter.

Loads decisions.json, converts BUYs in `high_vol_trending` regime to WATCH
(unless conviction >= 0.8), recomputes the virtual portfolio equity curve and
metrics. Writes a new run_id alongside the original.
"""

from __future__ import annotations

import json
import uuid
from collections import Counter
from pathlib import Path

import pandas as pd

from autotrade.config import REPLAY_DIR
from autotrade.data.providers import yfinance_p
from autotrade.portfolio.fx import rate_to_usd
from autotrade.simulation import metrics as _m
from autotrade.simulation.replay import CCY_BY_MARKET, _next_day_open
from autotrade.simulation.virtual_portfolio import VirtualPortfolio
from autotrade.simulation.report import render


SRC_RUN_ID = "run_d81b1ffa57"
NEW_RUN_ID = "run_" + uuid.uuid4().hex[:10] + "_regimefiltered"

NOTIONAL_USD = 10_000.0

src_dir = REPLAY_DIR / SRC_RUN_ID
dst_dir = REPLAY_DIR / NEW_RUN_ID
dst_dir.mkdir(parents=True, exist_ok=True)

decisions = json.loads((src_dir / "decisions.json").read_text(encoding="utf-8"))
print(f"Loaded {len(decisions)} decisions from {SRC_RUN_ID}")

# Apply regime filter
changed = 0
for r in decisions:
    if r.get("regime") == "high_vol_trending" and r.get("action") in ("BUY", "ADD"):
        if (r.get("conviction") or 0) < 0.8:
            r["action"] = "WATCH"
            r["exec"] = {}
            changed += 1
print(f"Downgraded {changed} high_vol_trending BUYs to WATCH")

# Replay virtual portfolio with modified decisions
vp = VirtualPortfolio(cash_usd=100_000.0)
pnl_rows = []
# Group decisions by date
dates_sorted = sorted(set(r["date"] for r in decisions))
for d in dates_sorted:
    rows_for_date = [r for r in decisions if r["date"] == d]
    T = pd.to_datetime(d, utc=True)
    for r in rows_for_date:
        if r["action"] in ("BUY", "ADD", "SELL", "TRIM"):
            nxt = _next_day_open(r["ticker"], T)
            if nxt is not None:
                open_ts, open_price = nxt
                vp.apply_decision(
                    ticker=r["ticker"], action=r["action"],
                    price_local=open_price,
                    currency=CCY_BY_MARKET.get(r.get("market"), "USD"),
                    date_ts=open_ts,
                    notional_usd=NOTIONAL_USD,
                )
    # Mark-to-market at end of T
    prices_local = {}
    fx_rates = {}
    for ticker in list(vp.lots.keys()):
        df = yfinance_p.ohlcv(ticker, T.date(), (T + pd.Timedelta(days=3)).date())
        if df is not None and not df.empty:
            prices_local[ticker] = float(df["close"].iloc[-1])
        ccy = vp.lots[ticker][0].currency if vp.lots[ticker] else None
        if ccy and ccy not in fx_rates:
            fx_rates[ccy] = rate_to_usd(ccy, T.date().isoformat())
    nav = vp.mark_to_market_usd(prices_local, fx_rates)
    vp.record_equity(T, nav)
    pnl_rows.append({"date": d, "nav_usd": nav, "cash_usd": vp.cash_usd,
                     "realised_usd": vp.realised_usd})

# Write artifacts
(dst_dir / "decisions.json").write_text(
    json.dumps(decisions, indent=2, default=str), encoding="utf-8"
)
pnl_df = pd.DataFrame(pnl_rows)
(dst_dir / "pnl.json").write_text(
    json.dumps(pnl_rows, indent=2, default=str), encoding="utf-8"
)

dec_df = pd.DataFrame(decisions)
summary = _m.summarise(equity_usd=pnl_df["nav_usd"], decisions=dec_df)
print("\n=== REGIME-FILTERED METRICS ===")
print(json.dumps(summary, indent=2, default=str))

# Action distribution
print(f"\nActions after filter: {Counter(r['action'] for r in decisions)}")
print(f"\nrun_id: {NEW_RUN_ID}")

# Render report
class _CfgProxy:
    def __init__(self):
        self.start = "2022-01-03"
        self.end = "2023-12-29"
        self.cadence = "weekly"
        self.universe = ["AAPL","MSFT","NVDA","JPM","WMT"]
        self.leakage_shift_days = 0
        self.notional_per_trade_usd = NOTIONAL_USD
render(NEW_RUN_ID, _CfgProxy(), dec_df, pnl_df, summary, dst_dir)
print(f"Report: {dst_dir / 'report.html'}")
