from __future__ import annotations

"""Leakage probe: run a "leaky" replay with as_of shifted +N days ahead.

If the clean replay and the leaky replay produce comparable Sharpe/Sortino,
our PiT filter has a hole somewhere. In CI we require:
  leaky_sharpe - clean_sharpe >= 0.5  (at least half a Sharpe unit better)
Otherwise, the filter is suspect.
"""

from dataclasses import asdict

from autotrade.simulation.replay import ReplayConfig, run


def probe(config: ReplayConfig, leakage_days: int = 60) -> dict:
    clean = run(config)
    leaky_config = ReplayConfig(**{**asdict(config), "leakage_shift_days": leakage_days})
    leaky = run(leaky_config)
    clean_sh = clean.metrics.get("sharpe")
    leaky_sh = leaky.metrics.get("sharpe")
    ok = None
    if clean_sh is not None and leaky_sh is not None:
        ok = (leaky_sh - clean_sh) >= 0.5
    return {
        "ok": ok,
        "clean_run_id": clean.run_id,
        "leaky_run_id": leaky.run_id,
        "clean_sharpe": clean_sh,
        "leaky_sharpe": leaky_sh,
        "delta": (leaky_sh - clean_sh) if (clean_sh is not None and leaky_sh is not None) else None,
    }
