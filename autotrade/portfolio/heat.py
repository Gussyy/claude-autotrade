from __future__ import annotations

"""Portfolio heat calculator.

Heat = sum of (open-position risk, USD) / portfolio total value.
Risk per position = qty * (avg_cost - stop_price) in USD.

Hard rule: total heat must stay under 5% of portfolio NAV. Above 4% we emit a
HEADS_UP; above 5% we emit an URGENT.
"""

import json

from autotrade.portfolio.db import connect
from autotrade.portfolio.fx import rate_to_usd
from autotrade.portfolio.pnl import snapshot


def _journal_stops() -> dict[str, float]:
    """Latest OPEN journal entry per ticker -> stop_price_local."""
    out: dict[str, float] = {}
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT d.ticker, j.stop_price
            FROM journal j JOIN decisions d ON d.id = j.decision_id
            WHERE j.status='OPEN' AND j.stop_price IS NOT NULL
            ORDER BY j.updated_at DESC
            """
        ).fetchall()
    for r in rows:
        tk = r["ticker"]
        if tk not in out:
            out[tk] = float(r["stop_price"])
    return out


def portfolio_heat() -> dict:
    snap = snapshot()
    stops = _journal_stops()
    nav = (snap["totals"]["mkt_value_usd"] or 0.0) + (snap["totals"]["realised_usd"] or 0.0)
    positions = snap["positions"]

    per_pos_risk_usd: list[dict] = []
    total_risk_usd = 0.0
    for p in positions:
        stop_local = stops.get(p["ticker"])
        if stop_local is None or p["avg_cost_local"] is None or p["qty"] <= 0:
            continue
        risk_local = p["qty"] * max(p["avg_cost_local"] - stop_local, 0.0)
        fx = rate_to_usd(p["currency"])
        risk_usd = risk_local * fx
        per_pos_risk_usd.append({
            "ticker": p["ticker"],
            "qty": p["qty"],
            "avg_cost_local": p["avg_cost_local"],
            "stop_local": stop_local,
            "risk_usd": risk_usd,
            "risk_pct_of_nav": (risk_usd / nav) if nav else None,
        })
        total_risk_usd += risk_usd

    heat_pct = (total_risk_usd / nav) if nav else None

    if heat_pct is None:
        label = "UNKNOWN"
    elif heat_pct >= 0.05:
        label = "BREACH"
    elif heat_pct >= 0.04:
        label = "WARN"
    else:
        label = "OK"

    # Sector/country concentration (by market, as a proxy).
    by_market: dict[str, float] = {}
    for p in positions:
        m = p["market"]
        by_market[m] = by_market.get(m, 0.0) + (p["mkt_value_usd"] or 0.0)
    concentration = {
        m: (v / nav) if nav else None for m, v in by_market.items()
    }

    # Single-name + sector concentration. The by-market proxy above misses the
    # real risk for a book like NVDA-held-in-3-accounts or a semiconductor
    # cluster, so compute both explicitly. sector_of() falls back to "other".
    from autotrade.config import sector_of
    by_name: dict[str, float] = {}
    by_sector: dict[str, float] = {}
    for p in positions:
        mv = p.get("mkt_value_usd") or 0.0
        by_name[p["ticker"]] = by_name.get(p["ticker"], 0.0) + mv
        sec = sector_of(p["ticker"])
        by_sector[sec] = by_sector.get(sec, 0.0) + mv
    concentration_by_name = {k: (v / nav) if nav else None for k, v in by_name.items()}
    concentration_by_sector = {k: (v / nav) if nav else None for k, v in by_sector.items()}
    if concentration_by_name:
        _top_tk, _top_frac = max(concentration_by_name.items(), key=lambda kv: kv[1] or 0.0)
    else:
        _top_tk, _top_frac = None, None

    return {
        "heat_pct": heat_pct,
        "total_risk_usd": total_risk_usd,
        "nav_usd": nav,
        "label": label,
        "per_position": per_pos_risk_usd,
        "concentration_by_market": concentration,
        "concentration_by_name": concentration_by_name,
        "concentration_by_sector": concentration_by_sector,
        "top_single_name": {"ticker": _top_tk, "pct": _top_frac},
    }
