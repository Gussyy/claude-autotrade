from __future__ import annotations

"""Forensic-drift watcher: compare latest forensic scores against the last
snapshot for each held ticker; emit URGENT on material deterioration.

Deltas that trigger:
  - Piotroski F drops by ≥ 2
  - Beneish M rises past −2.22 (becomes manipulator-risk)
  - Altman Z drops by ≥ 0.5
"""

import json

from autotrade.alerts.engine import emit
from autotrade.mcp_tools.analysis_tools import altman_z, beneish_m, piotroski_f
from autotrade.portfolio.db import connect
from autotrade.portfolio.lots import open_positions


def _prior_snapshot(ticker: str) -> dict | None:
    """Pull the most-recent prior forensic snapshot from `decisions`.
    We store a snapshot of the forensic tc in the decision payload; if not
    available, we return None (first-run behaviour).
    """
    with connect() as conn:
        row = conn.execute(
            "SELECT payload_json FROM decisions WHERE ticker=? ORDER BY created_at DESC LIMIT 1",
            (ticker,),
        ).fetchone()
    if not row:
        return None
    try:
        p = json.loads(row["payload_json"])
        return p.get("hard_gate")
    except Exception:
        return None


def sweep() -> dict:
    pos = open_positions()
    emitted = []
    for _, r in pos.iterrows():
        ticker = r["ticker"]
        prior = _prior_snapshot(ticker)
        curr_pf = piotroski_f(ticker)
        curr_bm = beneish_m(ticker)
        curr_az = altman_z(ticker)

        why: list[str] = []
        if prior:
            p_pf = (prior.get("piotroski") or {}).get("score")
            p_bm = (prior.get("beneish") or {}).get("score")
            p_az = (prior.get("altman") or {}).get("score")

            if p_pf is not None and curr_pf.get("score") is not None and (p_pf - curr_pf["score"]) >= 2:
                why.append(f"Piotroski F dropped {p_pf:.0f}->{curr_pf['score']:.0f}")
            if p_bm is not None and curr_bm.get("score") is not None and p_bm <= -2.22 and curr_bm["score"] > -2.22:
                why.append(f"Beneish M crossed into manipulator zone {p_bm:.2f}->{curr_bm['score']:.2f}")
            if p_az is not None and curr_az.get("score") is not None and (p_az - curr_az["score"]) >= 0.5:
                why.append(f"Altman Z dropped {p_az:.2f}->{curr_az['score']:.2f}")

        # Also check absolute hard-gate levels (first-run path or ever-been-bad).
        if curr_pf.get("score") is not None and curr_pf["score"] < 5:
            why.append(f"Piotroski F {curr_pf['score']:.0f} below 5 gate")
        if curr_bm.get("score") is not None and curr_bm["score"] > -2.22:
            why.append(f"Beneish M {curr_bm['score']:.2f} above -2.22 manipulation threshold")
        if curr_az.get("score") is not None and curr_az["score"] < 1.8:
            why.append(f"Altman Z {curr_az['score']:.2f} below 1.8 distress threshold")

        if why:
            emitted.append(emit(
                "URGENT", "SELL", ticker,
                {"action": "SELL",
                 "ticker": ticker,
                 "reason": "forensic deterioration",
                 "why": why,
                 "conviction": 0.85},
                conviction=0.85,
            ))
    return {"ok": True, "checked": len(pos), "emitted": len(emitted)}
