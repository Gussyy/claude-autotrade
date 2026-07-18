from __future__ import annotations

"""Tuner: read replay outputs → compute specialist hit rates → propose new
voting weights → blend with current weights to avoid overfitting a single
replay period.
"""

from pathlib import Path

import pandas as pd
import yaml

from autotrade.agents.debate import load_weights
from autotrade.config import CONFIG_DIR, REPLAY_DIR
from autotrade.simulation.metrics import specialist_hit_rates


def _load_decisions(run_id: str) -> pd.DataFrame:
    """Prefer the JSON serialisation — it preserves nested specialists list."""
    import json
    json_path = REPLAY_DIR / run_id / "decisions.json"
    if json_path.exists():
        rows = json.loads(json_path.read_text(encoding="utf-8"))
        return pd.DataFrame(rows)
    parquet_path = REPLAY_DIR / run_id / "decisions.parquet"
    if parquet_path.exists():
        return pd.read_parquet(parquet_path)
    csv_path = REPLAY_DIR / run_id / "decisions.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path)
    return pd.DataFrame()


def tune(run_ids: list[str], *, alpha: float = 0.5) -> dict:
    """Compute proposed weights blended with the current production weights.

    new_weight = (1 - alpha) * old_weight + alpha * observed_hit_rate_factor
    where observed_hit_rate_factor is 2 * hit_rate (so 0.5 hit rate → 1.0 weight).
    """
    current = load_weights()
    if not run_ids:
        return {"ok": False, "error": "no run_ids supplied"}

    merged = pd.DataFrame()
    for run_id in run_ids:
        df = _load_decisions(run_id)
        if df is not None and not df.empty:
            merged = pd.concat([merged, df], ignore_index=True)

    if merged.empty:
        return {"ok": False, "error": "no decisions loaded"}

    hit_rates = specialist_hit_rates(merged)
    new_weights: dict[str, float] = {}
    for name, base_w in current.items():
        hr = hit_rates.get(name, 0.5)
        observed_factor = 2 * hr    # 0 => 0, 0.5 => 1.0, 1.0 => 2.0
        new_w = (1 - alpha) * base_w + alpha * observed_factor
        new_weights[name] = round(max(0.1, new_w), 3)

    return {
        "ok": True,
        "current": current,
        "hit_rates": hit_rates,
        "proposed": new_weights,
        "alpha": alpha,
    }


def commit(proposed: dict[str, float], source: str | None = None) -> dict:
    """Write weights to config/specialist_weights.yaml AND append to weights_history."""
    import json
    from datetime import datetime, timezone
    from autotrade.portfolio.db import connect

    path = CONFIG_DIR / "specialist_weights.yaml"
    path.write_text(yaml.safe_dump(proposed), encoding="utf-8")

    version = f"v_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO weights_history(version, weights_json, source) VALUES(?,?,?)",
            (version, json.dumps(proposed), source or "manual"),
        )
    return {"ok": True, "version": version, "path": str(path), "weights": proposed}
