from __future__ import annotations

"""MCP tools for replay + tuning."""

from autotrade.simulation.leakage_probe import probe as _probe
from autotrade.simulation.replay import ReplayConfig, run
from autotrade.simulation.tuner import commit as _commit, tune as _tune


def replay_run(
    start: str,
    end: str,
    universe: list[str],
    cadence: str = "weekly",
    notional_per_trade_usd: float = 10_000.0,
) -> dict:
    """Run a historical replay over the supplied date range + universe.

    Returns run_id + metrics + paths to generated artifacts.
    """
    cfg = ReplayConfig(
        start=start, end=end, universe=universe,
        cadence=cadence, notional_per_trade_usd=notional_per_trade_usd,
    )
    res = run(cfg)
    return {
        "ok": True,
        "run_id": res.run_id,
        "metrics": res.metrics,
        "paths": res.paths,
        "n_decisions": len(res.decisions),
    }


def replay_leakage_probe(
    start: str,
    end: str,
    universe: list[str],
    cadence: str = "weekly",
    leakage_days: int = 60,
) -> dict:
    cfg = ReplayConfig(start=start, end=end, universe=universe, cadence=cadence)
    return _probe(cfg, leakage_days=leakage_days)


def tune_weights(run_ids: list[str], alpha: float = 0.5) -> dict:
    return _tune(run_ids, alpha=alpha)


def commit_weights(proposed: dict, source: str | None = None) -> dict:
    return _commit({str(k): float(v) for k, v in proposed.items()}, source=source)
