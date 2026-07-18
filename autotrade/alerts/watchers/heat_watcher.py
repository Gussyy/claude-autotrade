from __future__ import annotations

"""Portfolio heat watcher: emit URGENT when total heat >= 5% or sector >40%."""

from autotrade.alerts.engine import emit
from autotrade.portfolio.heat import portfolio_heat


def sweep() -> dict:
    h = portfolio_heat()
    emitted = []
    pct = h.get("heat_pct") or 0
    if pct >= 0.05:
        emitted.append(emit(
            "URGENT", "REBALANCE", "PORTFOLIO",
            {"action": "REBALANCE",
             "ticker": "PORTFOLIO",
             "reason": f"portfolio heat {pct:.1%} >= 5% threshold",
             "why": [f"heat {pct:.2%}", f"nav ${h['nav_usd']:.2f}",
                     f"risk ${h['total_risk_usd']:.2f}"],
             "conviction": 1.0,
             "heat": h},
            conviction=1.0,
        ))
    elif pct >= 0.04:
        emitted.append(emit(
            "HEADS_UP", "WATCH", "PORTFOLIO",
            {"action": "WATCH", "ticker": "PORTFOLIO",
             "reason": f"portfolio heat {pct:.1%} approaching 5% cap",
             "why": [f"heat {pct:.2%}"],
             "conviction": 0.6,
             "heat": h},
            conviction=0.6,
        ))
    # Market concentration
    for m, frac in (h.get("concentration_by_market") or {}).items():
        if frac is not None and frac >= 0.40:
            emitted.append(emit(
                "HEADS_UP", "WATCH", f"MARKET_{m}",
                {"action": "WATCH", "ticker": f"MARKET_{m}",
                 "reason": f"{m} concentration {frac:.1%} >= 40%",
                 "why": [f"concentration {frac:.2%}"],
                 "conviction": 0.5},
                conviction=0.5,
            ))
    return {"ok": True, "heat_pct": pct, "emitted": len(emitted)}
