from __future__ import annotations

"""Historical replay engine.

Given a date range and a universe of tickers, replay the full debate loop
date-by-date using only information that was public at each simulated date.
Output:
  data/replays/<run_id>/decisions.parquet  — each decision with outcome
  data/replays/<run_id>/pnl.parquet        — equity curve
  data/replays/<run_id>/report.html        — summary report
"""

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

from autotrade.agents.debate import dispatch_alert, run_debate
from autotrade.config import REPLAY_DIR
from autotrade.data.providers import yfinance_p
from autotrade.data.universal import fetch_snapshot
from autotrade.portfolio.fx import rate_to_usd
from autotrade.simulation.virtual_portfolio import VirtualPortfolio


CCY_BY_MARKET = {"US": "USD", "TH": "THB", "HK": "HKD", "CN": "CNY"}


def _business_dates(start: date, end: date, cadence: str) -> list[pd.Timestamp]:
    rng = pd.bdate_range(start=start, end=end, tz="UTC")
    if cadence == "weekly":
        rng = rng[rng.weekday == 0]  # Mondays
    elif cadence == "monthly":
        rng = rng[rng.is_month_start]
    return list(rng)


def _next_day_open(ticker: str, decision_date: pd.Timestamp, lookback: int = 5) -> tuple[pd.Timestamp, float] | None:
    """Return (T+1 open timestamp, price_local) for next business day after decision_date."""
    end = (decision_date + pd.Timedelta(days=lookback)).date()
    df = yfinance_p.ohlcv(ticker, decision_date.date(), end)
    if df is None or df.empty:
        return None
    mask = df.index > decision_date
    if not mask.any():
        return None
    row = df.loc[mask].iloc[0]
    return (df.loc[mask].index[0], float(row["open"]))


@dataclass
class ReplayConfig:
    start: str            # ISO date
    end: str              # ISO date
    universe: list[str]
    cadence: str = "weekly"
    notional_per_trade_usd: float = 10_000.0
    leakage_shift_days: int = 0


@dataclass
class ReplayResult:
    run_id: str
    config: dict
    decisions: list[dict] = field(default_factory=list)
    equity_curve: list[dict] = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
    paths: dict = field(default_factory=dict)


_CADENCE_TO_HORIZON = {"daily": 5, "weekly": 7, "monthly": 30}


def _evaluate_outcome(ticker: str, decision_ts: pd.Timestamp, horizon_days: int) -> dict:
    """Realised forward return `horizon_days` after the decision.

    Horizon must match or be less than the replay cadence gap, otherwise
    adjacent decisions evaluate on overlapping forward windows and hit-rate is
    artificially correlated.
    """
    start = decision_ts.date()
    end = (decision_ts + pd.Timedelta(days=horizon_days + 5)).date()
    df = yfinance_p.ohlcv(ticker, start, end)
    if df is None or len(df) < 2:
        return {"outcome_ok": False}
    entry = float(df.iloc[0]["close"])
    horizon_ts = decision_ts + pd.Timedelta(days=horizon_days)
    later = df[df.index >= horizon_ts]
    if later.empty:
        later = df.tail(1)
    exit_ = float(later.iloc[0]["close"])
    return {
        "outcome_ok": True,
        "entry_price": entry,
        "exit_price": exit_,
        "forward_return": (exit_ / entry - 1.0) if entry > 0 else 0.0,
        "horizon_days": horizon_days,
    }


def run(config: ReplayConfig) -> ReplayResult:
    run_id = "run_" + uuid.uuid4().hex[:10]
    out_dir = REPLAY_DIR / run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    start = date.fromisoformat(config.start)
    end = date.fromisoformat(config.end)
    dates = _business_dates(start, end, config.cadence)

    vp = VirtualPortfolio(cash_usd=100_000.0)
    rows: list[dict] = []
    pnl_rows: list[dict] = []

    # Pre-warm per-ticker caches (OHLCV 5y + fundamentals) before iterating dates.
    # Turns 130+ yfinance round-trips per replay into ~6 (universe + indices).
    from concurrent.futures import ThreadPoolExecutor
    from autotrade.agents.debate import _INDEX_BY_MARKET
    from autotrade.data.providers import yfinance_p
    warmup_tickers = set(config.universe) | set(_INDEX_BY_MARKET.values())
    print(f"[replay] warming yfinance cache for {len(warmup_tickers)} symbols...")
    def _warm(t):
        yfinance_p._raw_history_cached(t)
        yfinance_p._raw_fundamentals_cached(t)
    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(_warm, warmup_tickers))
    print(f"[replay] cache warmed. Iterating {len(dates)} dates x {len(config.universe)} tickers = {len(dates)*len(config.universe)} decisions.")

    for T in dates:
        # Phase 1: run all tickers' debates for date T IN PARALLEL.
        # Each debate internally runs 4 specialists in parallel; nesting is safe
        # because Python ThreadPoolExecutor is OS threads. DeepSeek API handles
        # concurrent calls fine (we stay well under its rate limits at 5 tickers).
        def _one_debate(ticker):
            try:
                eff_as_of = (T + pd.Timedelta(days=config.leakage_shift_days)).isoformat()
                res = run_debate(ticker, as_of=eff_as_of)
                try:
                    dispatch_alert(res, replay_run_id=run_id)
                except Exception:
                    pass
                return (ticker, res, None)
            except Exception as e:
                return (ticker, None, str(e))

        parallel = min(len(config.universe), 8)
        with ThreadPoolExecutor(max_workers=parallel) as ex:
            ticker_results = list(ex.map(_one_debate, config.universe))

        # Phase 2: serially apply virtual trades + evaluate outcomes.
        # Serial here so VirtualPortfolio mutations are deterministic.
        for ticker, res, err in ticker_results:
            if err is not None or res is None:
                rows.append({
                    "date": T.isoformat(), "ticker": ticker,
                    "error": f"debate failed: {err}",
                })
                continue

            exec_info = {}
            if res.action in {"BUY", "ADD", "SELL", "TRIM"}:
                nxt = _next_day_open(ticker, T)
                if nxt is not None:
                    open_ts, open_price = nxt
                    exec_info = vp.apply_decision(
                        ticker=ticker, action=res.action,
                        price_local=open_price,
                        currency=CCY_BY_MARKET.get(res.market, "USD"),
                        date_ts=open_ts,
                        notional_usd=config.notional_per_trade_usd,
                    )

            horizon = _CADENCE_TO_HORIZON.get(config.cadence, 7)
            outcome = _evaluate_outcome(ticker, T, horizon_days=horizon)

            rows.append({
                "date": T.isoformat(),
                "ticker": ticker,
                "market": res.market,
                "action": res.action,
                "conviction": res.conviction,
                "regime": res.regime.get("regime"),
                "relative_weakness_flag": res.regime.get("relative_weakness_flag"),
                "hard_gate": res.hard_gate.get("verdict"),
                "rejected": res.rejected,
                "specialists": [
                    {"name": s["name"], "signal": s["signal"], "conf": s["confidence"]}
                    for s in res.specialists
                ],
                "confluence_met": (res.confluence or {}).get("confluence_met"),
                "exec": exec_info,
                **outcome,
                "decision_id": res.decision_id,
            })

        # Mark-to-market at end of T
        prices_local: dict[str, float] = {}
        fx_rates: dict[str, float] = {}
        for ticker in list(vp.lots.keys()):
            snap = fetch_snapshot(ticker, as_of=T.isoformat(), lookback_days=5)
            if snap.ohlcv is not None and not snap.ohlcv.empty:
                prices_local[ticker] = float(snap.ohlcv["close"].iloc[-1])
            ccy = vp.lots[ticker][0].currency if vp.lots[ticker] else None
            if ccy and ccy not in fx_rates:
                fx_rates[ccy] = rate_to_usd(ccy, T.date().isoformat())
        nav = vp.mark_to_market_usd(prices_local, fx_rates)
        vp.record_equity(T, nav)
        pnl_rows.append({"date": T.isoformat(), "nav_usd": nav, "cash_usd": vp.cash_usd,
                         "realised_usd": vp.realised_usd})

    dec_df = pd.DataFrame(rows)
    pnl_df = pd.DataFrame(pnl_rows)
    dec_path = out_dir / "decisions.parquet"
    pnl_path = out_dir / "pnl.parquet"
    # Always write JSON as the definitive structured form (nested lists of dicts
    # survive JSON but not parquet/CSV cleanly). Parquet is convenience for
    # pandas tools; CSV is a last-resort fallback.
    (out_dir / "decisions.json").write_text(
        json.dumps(rows, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "pnl.json").write_text(
        json.dumps(pnl_rows, indent=2, default=str), encoding="utf-8"
    )
    try:
        # Drop the nested `specialists` column for parquet — it contains list[dict].
        dec_flat = dec_df.drop(columns=["specialists"], errors="ignore")
        dec_flat.to_parquet(dec_path)
        pnl_df.to_parquet(pnl_path)
    except Exception:
        dec_df.to_csv(out_dir / "decisions.csv", index=False)
        pnl_df.to_csv(out_dir / "pnl.csv", index=False)

    # Metrics
    from autotrade.simulation import metrics as _m
    m = _m.summarise(equity_usd=pnl_df["nav_usd"], decisions=dec_df)

    # HTML report
    from autotrade.simulation import report as _r
    report_path = _r.render(run_id, config, dec_df, pnl_df, m, out_dir)

    return ReplayResult(
        run_id=run_id,
        config=asdict(config),
        decisions=rows,
        equity_curve=pnl_rows,
        metrics=m,
        paths={"decisions": str(dec_path), "pnl": str(pnl_path), "report": str(report_path)},
    )
