from __future__ import annotations

"""Replay-run analyser — post-hoc diagnostics that go beyond the HTML report.

Answers questions like:
  - which regime did the system handle worst?
  - for BUY decisions, what's the hit rate by conviction bucket?
  - which specialist's sign is best correlated with forward return?
  - does the relative-weakness flag actually predict underperformance?
  - how many HOLDs were "correct" (within +/- 2% of index)?

These are the numbers that tell you WHERE to improve next, not just
"is the flow alive".
"""

import json
from collections import defaultdict
from pathlib import Path

import pandas as pd

from autotrade.config import REPLAY_DIR


def load_run(run_id: str) -> pd.DataFrame:
    path = REPLAY_DIR / run_id / "decisions.json"
    if not path.exists():
        raise FileNotFoundError(path)
    rows = json.loads(path.read_text(encoding="utf-8"))
    return pd.DataFrame(rows)


def by_conviction_bucket(df: pd.DataFrame) -> pd.DataFrame:
    """Hit rate + mean forward return per conviction decile."""
    a = df.dropna(subset=["forward_return"]).copy()
    if a.empty:
        return pd.DataFrame()
    a["bucket"] = pd.cut(a["conviction"].fillna(0),
                         bins=[-0.01, 0.1, 0.2, 0.3, 0.4, 0.6, 1.01],
                         labels=["0-0.1", "0.1-0.2", "0.2-0.3", "0.3-0.4", "0.4-0.6", "0.6+"])
    # "correct" = BUY/ADD with positive forward return, SELL/TRIM with negative.
    def _correct(row):
        fr = row["forward_return"]
        act = row["action"]
        if act in ("BUY", "ADD"):
            return fr > 0
        if act in ("SELL", "TRIM"):
            return fr < 0
        return None
    a["correct"] = a.apply(_correct, axis=1)
    grp = a.groupby("bucket", observed=True).agg(
        n=("action", "size"),
        hit_rate=("correct", lambda s: s.dropna().mean() if s.dropna().size else None),
        mean_fwd_return=("forward_return", "mean"),
    )
    return grp


def by_regime(df: pd.DataFrame) -> pd.DataFrame:
    a = df.dropna(subset=["forward_return"]).copy()
    if a.empty or "regime" not in a.columns:
        return pd.DataFrame()
    return a.groupby("regime").agg(
        n=("action", "size"),
        mean_fwd_return=("forward_return", "mean"),
        action_mix=("action", lambda s: dict(s.value_counts())),
    )


def by_action(df: pd.DataFrame) -> pd.DataFrame:
    a = df.dropna(subset=["forward_return"]).copy()
    if a.empty:
        return pd.DataFrame()
    return a.groupby("action").agg(
        n=("action", "size"),
        mean_fwd_return=("forward_return", "mean"),
        median_fwd_return=("forward_return", "median"),
        min_fwd=("forward_return", "min"),
        max_fwd=("forward_return", "max"),
    )


def specialist_sign_accuracy(df: pd.DataFrame) -> pd.DataFrame:
    """For each specialist, what fraction of actionable forecasts matched realised sign?"""
    rows = []
    for _, row in df.iterrows():
        fr = row.get("forward_return")
        if fr is None or pd.isna(fr):
            continue
        if abs(fr) < 0.005:  # flat
            continue
        direction = 1 if fr > 0 else -1
        for s in row.get("specialists", []):
            sig = s.get("signal", 0)
            sig_dir = 1 if sig > 0.15 else -1 if sig < -0.15 else 0
            if sig_dir == 0:
                continue
            rows.append({
                "specialist": s["name"],
                "confidence": s.get("confidence"),
                "correct": sig_dir == direction,
                "sign_conviction": sig,
                "forward_return": fr,
            })
    if not rows:
        return pd.DataFrame()
    specs = pd.DataFrame(rows)
    agg = specs.groupby("specialist").agg(
        n=("correct", "size"),
        hit_rate=("correct", "mean"),
        avg_confidence=("confidence", "mean"),
    )
    return agg


def relative_weakness_validity(df: pd.DataFrame) -> dict:
    """Does the tc_relative_strength flag actually predict underperformance?"""
    # This requires the flag to be preserved in each row. It currently isn't;
    # we'd need to expose it. For now, return a stub the user can wire up.
    return {
        "note": "Expose relative_weakness_flag into decisions row in replay.py "
                "to enable this analysis.",
        "n_flagged": None,
    }


def summarise(run_id: str) -> dict:
    df = load_run(run_id)
    out = {
        "run_id": run_id,
        "n_decisions": len(df),
        "action_counts": df["action"].value_counts().to_dict() if "action" in df else {},
    }
    out["by_conviction_bucket"] = by_conviction_bucket(df).to_dict(orient="index")
    out["by_regime"] = by_regime(df).to_dict(orient="index")
    out["by_action"] = by_action(df).to_dict(orient="index")
    out["specialist_accuracy"] = specialist_sign_accuracy(df).to_dict(orient="index")
    return out


if __name__ == "__main__":
    import sys
    run_id = sys.argv[1] if len(sys.argv) > 1 else ""
    if not run_id:
        print("Usage: python -m autotrade.simulation.analyze <run_id>")
        sys.exit(1)
    import json as _j
    print(_j.dumps(summarise(run_id), indent=2, default=str))
