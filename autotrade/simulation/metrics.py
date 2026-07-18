from __future__ import annotations

"""Performance metrics — Sharpe / Sortino / Calmar / Deflated Sharpe / Max DD /
hit-rate / payoff, plus per-specialist hit rate needed by the tuner.
"""

import math
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd


def _returns(equity: pd.Series) -> pd.Series:
    if equity is None or len(equity) < 2:
        return pd.Series(dtype=float)
    r = equity.pct_change().dropna()
    return r


def sharpe(equity: pd.Series, periods_per_year: int = 52) -> float | None:
    r = _returns(equity)
    if r.std() == 0 or r.empty:
        return None
    return float(r.mean() / r.std() * math.sqrt(periods_per_year))


def sortino(equity: pd.Series, periods_per_year: int = 52) -> float | None:
    r = _returns(equity)
    downside = r[r < 0]
    if downside.empty or downside.std() == 0:
        return None
    return float(r.mean() / downside.std() * math.sqrt(periods_per_year))


def max_drawdown(equity: pd.Series) -> float | None:
    if equity is None or equity.empty:
        return None
    peak = equity.cummax()
    dd = (equity - peak) / peak
    return float(dd.min())


def calmar(equity: pd.Series, periods_per_year: int = 52) -> float | None:
    r = _returns(equity)
    if r.empty:
        return None
    ann_return = (1 + r.mean()) ** periods_per_year - 1
    mdd = max_drawdown(equity)
    if mdd is None or mdd == 0:
        return None
    return float(ann_return / abs(mdd))


def deflated_sharpe(
    equity: pd.Series,
    *,
    periods_per_year: int = 52,
    n_strategies_tried: int = 1,
) -> float | None:
    """Bailey & Lopez de Prado DSR — simple form that corrects for selection bias.

    DSR = sharpe * sqrt(1 - gamma) where gamma approximates skewness/kurtosis +
    selection-bias adjustment. For v1 we use the selection-bias piece only:
      expected_max_sharpe ~ sqrt(2 * log(N)) (for N independent strategies).
    DSR = (sharpe - expected_max) / 1.0  (normalised for z-interpretation).
    """
    s = sharpe(equity, periods_per_year)
    if s is None:
        return None
    if n_strategies_tried <= 1:
        return s  # no selection bias
    expected_max = math.sqrt(2 * math.log(n_strategies_tried))
    return float(s - expected_max)


def hit_rate(decisions: pd.DataFrame) -> dict:
    """Win rate + payoff ratio by action."""
    if decisions is None or decisions.empty:
        return {"n": 0}
    actionable = decisions[decisions["action"].isin(["BUY", "ADD", "SELL", "TRIM"])]
    if actionable.empty or "forward_return" not in actionable.columns:
        return {"n": 0}
    actionable = actionable.dropna(subset=["forward_return"])
    if actionable.empty:
        return {"n": 0}
    longs = actionable[actionable["action"].isin(["BUY", "ADD"])]
    shorts = actionable[actionable["action"].isin(["SELL", "TRIM"])]
    wins_long = (longs["forward_return"] > 0).sum()
    wins_short = (shorts["forward_return"] < 0).sum()
    total = len(actionable)
    wins = wins_long + wins_short
    avg_win = actionable["forward_return"].clip(lower=0).mean()
    avg_loss = actionable["forward_return"].clip(upper=0).abs().mean()
    return {
        "n": int(total),
        "hit_rate": float(wins / total) if total else None,
        "avg_win": float(avg_win) if avg_win else 0.0,
        "avg_loss": float(avg_loss) if avg_loss else 0.0,
        "payoff_ratio": (avg_win / avg_loss) if avg_loss and avg_loss > 0 else None,
    }


def specialist_hit_rates(decisions: pd.DataFrame) -> dict[str, float]:
    """Per-specialist CONDITIONAL directional accuracy — hit rate among
    decisions where the specialist committed to a direction (|signal| > 0.15)
    AND the forward return was non-trivial (|fwd_return| > 0.005).

    Correctly-neutral specialists are NOT penalised (abstention is valid).
    This is the metric that should drive the voting-weight tuner.
    """
    if decisions is None or decisions.empty or "specialists" not in decisions.columns:
        return {}
    tally: dict[str, list[int]] = {}
    for _, row in decisions.iterrows():
        r = row.get("forward_return")
        if r is None or (isinstance(r, float) and np.isnan(r)):
            continue
        if abs(r) < 0.005:  # forward return too flat to grade direction
            continue
        direction = 1 if r > 0 else -1
        specs = row["specialists"]
        # Tolerate parquet/CSV-stringified specialists lists from older runs
        if isinstance(specs, str):
            try:
                import ast
                specs = ast.literal_eval(specs)
            except Exception:
                continue
        if not isinstance(specs, (list, tuple)):
            continue
        for s in specs:
            if not isinstance(s, dict):
                continue
            name = s.get("name")
            sig = s.get("signal", 0)
            if name is None:
                continue
            sig_dir = 1 if sig > 0.15 else -1 if sig < -0.15 else 0
            if sig_dir == 0:
                continue  # specialist abstained — do not count
            tally.setdefault(name, []).append(1 if sig_dir == direction else 0)
    # Default 0.5 when specialist never committed (no evidence to tune)
    return {name: (sum(v) / len(v)) if v else 0.5 for name, v in tally.items()}


def summarise(equity_usd: pd.Series, decisions: pd.DataFrame) -> dict:
    return {
        "sharpe": sharpe(equity_usd),
        "sortino": sortino(equity_usd),
        "calmar": calmar(equity_usd),
        "max_drawdown": max_drawdown(equity_usd),
        "deflated_sharpe": deflated_sharpe(equity_usd, n_strategies_tried=1),
        "hit_stats": hit_rate(decisions),
        "specialist_hit_rates": specialist_hit_rates(decisions),
    }
