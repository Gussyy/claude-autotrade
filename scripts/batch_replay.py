"""Multi-frequency replay batch driver.

Runs three replays sequentially and writes a combined summary at the end:
  1. Monthly 2022-2023 (long forward windows, 30-day horizon)
  2. Weekly  2022-2023 (primary dataset for specialist weight tuning)
  3. Daily   2023-H2   (high-frequency test — does it survive intraday noise?)

Budgeted to complete within ~3 hours on current DeepSeek throughput.
Prints progress between runs so we can watch via tail -f.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from autotrade.config import REPLAY_DIR
from autotrade.simulation.replay import ReplayConfig, run


US_UNIV = ["AAPL", "MSFT", "NVDA", "JPM", "WMT"]
TH_UNIV = ["PTT.BK", "SCC.BK", "CPALL.BK", "AOT.BK", "KBANK.BK"]  # energy, cement, retail, airport, bank

# Ordered shortest → longest so we can fail-fast on quick runs and get signal
# from easy wins before committing hours to the weekly 2y runs.
BATCHES = [
    {
        "name": "us_monthly_2y",
        "cfg": ReplayConfig(
            start="2022-01-03", end="2023-12-29",
            universe=US_UNIV, cadence="monthly",
        ),
    },
    {
        "name": "th_monthly_2y",
        "cfg": ReplayConfig(
            start="2022-01-03", end="2023-12-29",
            universe=TH_UNIV, cadence="monthly",
        ),
    },
    {
        "name": "us_daily_3mo",
        "cfg": ReplayConfig(
            start="2023-07-03", end="2023-09-29",
            universe=["AAPL", "JPM"],
            cadence="daily",
        ),
    },
    {
        "name": "th_weekly_1y",
        "cfg": ReplayConfig(
            start="2023-01-02", end="2023-12-29",
            universe=TH_UNIV, cadence="weekly",
        ),
    },
    {
        "name": "us_weekly_2y",
        "cfg": ReplayConfig(
            start="2022-01-03", end="2023-12-29",
            universe=US_UNIV, cadence="weekly",
        ),
    },
]


def main():
    results = []
    t_total = time.time()
    for i, batch in enumerate(BATCHES, 1):
        name, cfg = batch["name"], batch["cfg"]
        print(f"\n===== [{i}/{len(BATCHES)}] {name} "
              f"{cfg.start} -> {cfg.end} {cfg.cadence} "
              f"universe={cfg.universe} =====", flush=True)
        t0 = time.time()
        res = run(cfg)
        dt = time.time() - t0
        print(f"--- {name} done in {dt/60:.1f}min | {len(res.decisions)} decisions | "
              f"sharpe={res.metrics.get('sharpe')} sortino={res.metrics.get('sortino')} "
              f"calmar={res.metrics.get('calmar')} ---", flush=True)
        results.append({
            "name": name,
            "run_id": res.run_id,
            "cadence": cfg.cadence,
            "start": cfg.start, "end": cfg.end,
            "universe": cfg.universe,
            "elapsed_min": round(dt / 60, 1),
            "n_decisions": len(res.decisions),
            "metrics": res.metrics,
            "paths": res.paths,
        })

    # Combined summary
    summary_path = REPLAY_DIR / "_batch_summary.json"
    summary_path.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    total_dt = (time.time() - t_total) / 60
    print(f"\n===== ALL DONE in {total_dt:.1f}min ({total_dt/60:.2f}h). "
          f"Summary: {summary_path} =====", flush=True)


if __name__ == "__main__":
    main()
