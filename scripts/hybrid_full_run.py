"""Single-shot: us_weekly_2y with hybrid model config (config/persona_models.yaml)."""

from __future__ import annotations

import json
import os
import time

from autotrade.llm.cost_tracker import mark_checkpoint, totals
from autotrade.simulation.replay import ReplayConfig, run

# Clear any env overrides — config/persona_models.yaml drives routing.
for k in [
    "AUTOTRADE_DEFAULT_MODEL",
    "AUTOTRADE_PERSONA_MODEL_FUNDAMENTAL",
    "AUTOTRADE_PERSONA_MODEL_TECHNICAL",
    "AUTOTRADE_PERSONA_MODEL_SENTIMENT",
    "AUTOTRADE_PERSONA_MODEL_RISKMANAGER",
    "AUTOTRADE_PERSONA_MODEL_PORTFOLIOMANAGER",
]:
    os.environ.pop(k, None)

cfg = ReplayConfig(
    start="2022-01-03", end="2023-12-29",
    universe=["AAPL", "MSFT", "NVDA", "JPM", "WMT"],
    cadence="weekly",
)
print("HYBRID us_weekly_2y  (Fundamental+Risk+PM=DeepSeek, Technical+Sentiment=GPT)", flush=True)
ckpt = mark_checkpoint("hybrid_full_retry_start")
t0 = time.time()
res = run(cfg)
elapsed = (time.time() - t0) / 60
print(f"--- DONE in {elapsed:.1f}min  run_id={res.run_id}  n={len(res.decisions)} ---", flush=True)
print(json.dumps(res.metrics, indent=2, default=str), flush=True)

after = totals(since_iso=ckpt)
print(f"\nRun cost: ${after['cost_usd']:.4f}  ({after['calls']} calls)", flush=True)
print(f"By model: {after.get('by_model')}", flush=True)
