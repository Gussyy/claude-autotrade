"""A/B: same Q4 2023 US weekly replay, once on DeepSeek, once on GPT-5.4-mini.

Prints per-specialist hit rate, action distribution, metrics, and TOTAL cost per provider.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from autotrade.config import REPLAY_DIR
from autotrade.llm.cost_tracker import mark_checkpoint, totals


def run_one(label: str, default_model: str | None) -> dict:
    # Set env override BEFORE importing replay so all personas pick it up.
    if default_model:
        os.environ["AUTOTRADE_DEFAULT_MODEL"] = default_model
    else:
        os.environ.pop("AUTOTRADE_DEFAULT_MODEL", None)
    # Also override sentiment scorer to the same provider so we compare apples-to-apples.
    # (score_article uses DEEPSEEK_MODEL_CHAT by default; we can't override without code
    # changes, so leave that on DeepSeek for both A/B runs — isolates the specialist
    # comparison from sentiment-scoring provider noise.)

    from autotrade.simulation.replay import ReplayConfig, run

    cfg = ReplayConfig(
        start="2023-10-02", end="2023-12-29",
        universe=["AAPL", "MSFT", "NVDA", "JPM", "WMT"],
        cadence="weekly",
    )
    ckpt = mark_checkpoint(f"ab_{label}_start")
    t0 = time.time()
    res = run(cfg)
    dt_min = (time.time() - t0) / 60

    # Cost tracking since checkpoint
    after = totals(since_iso=ckpt)

    from collections import Counter
    summary = {
        "label": label,
        "default_model": default_model or "deepseek-chat (default)",
        "run_id": res.run_id,
        "n_decisions": len(res.decisions),
        "elapsed_min": round(dt_min, 1),
        "actions": dict(Counter(r["action"] for r in res.decisions)),
        "metrics": res.metrics,
        "cost": {
            "calls": after["calls"],
            "tokens_in": after["tokens_in"],
            "tokens_out": after["tokens_out"],
            "cost_usd": after["cost_usd"],
            "by_model": after.get("by_model"),
        },
    }
    return summary


def main():
    print("=" * 60, "\nA/B: DeepSeek vs GPT-5.4-mini on Q4 2023 US weekly\n", "=" * 60, sep="")
    results = []
    for label, model in [("deepseek", None), ("gpt", "gpt-5.4-mini")]:
        print(f"\n--- Running {label.upper()} ---")
        r = run_one(label, model)
        print(f"  run_id={r['run_id']}  n={r['n_decisions']}  elapsed={r['elapsed_min']}min")
        print(f"  actions={r['actions']}")
        m = r["metrics"] or {}
        print(f"  sharpe={m.get('sharpe')}  sortino={m.get('sortino')}  calmar={m.get('calmar')}")
        print(f"  specialist_hit_rates={m.get('specialist_hit_rates')}")
        print(f"  cost=${r['cost']['cost_usd']:.4f} ({r['cost']['calls']} calls)")
        results.append(r)

    out = REPLAY_DIR / "_ab_comparison.json"
    out.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    print(f"\n==== A/B saved to {out} ====")


if __name__ == "__main__":
    main()
