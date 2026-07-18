from __future__ import annotations

"""`/portfolio_review` — the missing piece of portfolio management.

Given the current portfolio (loaded from SQLite), this tool:
  1. Runs the full debate on every held position (parallel)
  2. Consults the heat + concentration + FX exposure from RiskManager
  3. Runs the hidden-gem screener for candidate buys
  4. Returns a prioritized action plan: what to SELL / TRIM / HOLD / ADD, plus top NEW buys
  5. Estimates $ impact + suggested sizing using Kelly-quarter

Output is structured JSON so Claude (or any MCP host) can present it cleanly.
"""

from concurrent.futures import ThreadPoolExecutor
from typing import Any

from autotrade.agents.debate import run_debate
from autotrade.analysis.screener import run_screener
from autotrade.portfolio.heat import portfolio_heat
from autotrade.portfolio.pnl import snapshot as _snapshot
from autotrade.portfolio.sizing import fixed_fractional, kelly
from autotrade import config as _cfg


_ACTION_PRIORITY = {"SELL": 0, "TRIM": 1, "HOLD": 2, "WATCH": 3, "BUY": 4, "ADD": 5, "REJECT": 6}


def _review_holding(ticker: str, horizon: str | None = None) -> dict:
    try:
        res = run_debate(ticker, horizon=horizon)
        return {
            "ticker": ticker,
            "action": res.action,
            "conviction": res.conviction,
            "gate": res.hard_gate.get("verdict"),
            "rationale": (res.pm or {}).get("rationale", "") if res.pm else "",
            "stop_price": (res.pm or {}).get("stop_price") if res.pm else None,
            "target_price": (res.pm or {}).get("target_price") if res.pm else None,
            "decision_id": res.decision_id,
        }
    except Exception as e:
        return {"ticker": ticker, "action": "ERROR", "error": str(e)}


def portfolio_review(
    *,
    include_screener: bool = True,
    screener_top_n: int = 5,
    account_risk_pct: float = 0.01,
) -> dict:
    """Full portfolio review + action plan.

    Args:
        include_screener: if True, run hidden-gem screener for BUY candidates.
        screener_top_n: number of new BUY ideas to return.
        account_risk_pct: for position-sizing suggestions (1% default).
    """
    snap = _snapshot()
    heat = portfolio_heat()
    positions = snap["positions"]

    if not positions:
        return {
            "ok": True,
            "nav_usd": 0,
            "n_positions": 0,
            "summary": "Portfolio is empty. Use `record_trade` to add positions, or check `/find_hidden_gems` for new ideas.",
            "actions": [],
        }

    # Debate each position in parallel (up to 5 tickers at once).
    tickers = [p["ticker"] for p in positions]
    with ThreadPoolExecutor(max_workers=5) as ex:
        reviews = list(ex.map(_review_holding, tickers))

    # Merge holdings with debate output
    by_ticker = {r["ticker"]: r for r in reviews}
    actions: list[dict] = []
    for p in positions:
        r = by_ticker.get(p["ticker"], {"action": "UNKNOWN"})
        unreal_pct = p.get("unrealised_pct")
        action = r.get("action", "UNKNOWN")
        # Dollar impact of the recommended action
        impact_usd = None
        if action == "SELL":
            impact_usd = p.get("mkt_value_usd")
        elif action == "TRIM":
            impact_usd = (p.get("mkt_value_usd") or 0) * 0.5
        # Commission+VAT discipline: for SELL/TRIM, does the realised gain clear
        # the cost hurdle (and the $11 net target)? Surfaced to curb fee churn.
        net_after_cost = None
        if action in ("SELL", "TRIM"):
            _g = p.get("unrealised_usd")
            if _g is not None:
                _realise = _g if action == "SELL" else _g * 0.5
                net_after_cost = _cfg.sell_clears_hurdle(_realise, sides=1)
        actions.append({
            "ticker": p["ticker"],
            "market": p["market"],
            "qty": p["qty"],
            "cost_usd": p.get("cost_usd"),
            "mkt_value_usd": p.get("mkt_value_usd"),
            "unrealised_usd": p.get("unrealised_usd"),
            "unrealised_pct": unreal_pct,
            "action": action,
            "conviction": r.get("conviction"),
            "gate": r.get("gate"),
            "rationale": r.get("rationale", "")[:200],
            "stop_price": r.get("stop_price"),
            "target_price": r.get("target_price"),
            "impact_usd": impact_usd,
            "net_after_cost": net_after_cost,
            "priority": _ACTION_PRIORITY.get(action, 9),
        })
    # Sort by action priority: SELL first, then TRIM, etc.
    actions.sort(key=lambda a: (a["priority"], -(a.get("conviction") or 0)))

    # Portfolio-wide recommendations
    rec_notes: list[str] = []
    heat_pct = heat.get("heat_pct")
    if heat_pct is not None:
        if heat_pct >= 0.05:
            rec_notes.append(
                f"URGENT: portfolio heat {heat_pct:.1%} >= 5%. "
                "Reduce position sizes or close high-risk positions before adding anything."
            )
        elif heat_pct >= 0.04:
            rec_notes.append(
                f"WARN: heat {heat_pct:.1%} approaching 5% cap. Avoid adding new positions until below 3%."
            )
    # Concentration warnings
    for m, frac in (heat.get("concentration_by_market") or {}).items():
        if frac is not None and frac >= 0.40:
            rec_notes.append(
                f"Concentration risk: {m} market is {frac:.1%} of NAV. "
                "Consider diversifying before adding more {m} exposure.".replace("{m}", m)
            )
    # Single-name concentration vs glide-path target.
    for tk, frac in (heat.get("concentration_by_name") or {}).items():
        if frac is not None and frac >= _cfg.MAX_SINGLE_NAME_PCT:
            rec_notes.append(
                f"Single-name concentration: {tk} is {frac:.1%} of NAV "
                f"(glide-path target <{_cfg.MAX_SINGLE_NAME_PCT:.0%}). Trim toward target on strength."
            )
    # Sector concentration vs glide-path target (ignore broad-market ETFs).
    for sec, frac in (heat.get("concentration_by_sector") or {}).items():
        if frac is not None and frac >= _cfg.MAX_SECTOR_PCT and sec not in ("broad_equity_etf", "other"):
            rec_notes.append(
                f"Sector concentration: {sec} is {frac:.1%} of NAV "
                f"(glide-path target <{_cfg.MAX_SECTOR_PCT:.0%}). Direct new cash to other sectors."
            )

    # New BUY candidates from screener
    new_buys: list[dict] = []
    if include_screener:
        try:
            df = run_screener(top_n=screener_top_n)
            if not df.empty:
                passing = df[df["passed"]].head(screener_top_n)
                for _, row in passing.iterrows():
                    new_buys.append({
                        "ticker": row["ticker"],
                        "market": row["market"],
                        "piotroski": row.get("piotroski"),
                        "altman": row.get("altman"),
                        "beneish": row.get("beneish"),
                        "composite_score": row.get("composite_score"),
                        "last_close": row.get("last_close"),
                    })
        except Exception as e:
            rec_notes.append(f"screener unavailable: {e}")

    return {
        "ok": True,
        "nav_usd": snap["totals"]["mkt_value_usd"],
        "total_pl_usd": snap["totals"]["total_pl_usd"],
        "realised_usd": snap["totals"]["realised_usd"],
        "unrealised_usd": snap["totals"]["unrealised_usd"],
        "heat_pct": heat_pct,
        "heat_label": heat.get("label"),
        "concentration_by_market": heat.get("concentration_by_market"),
        "concentration_by_name": heat.get("concentration_by_name"),
        "concentration_by_sector": heat.get("concentration_by_sector"),
        "top_single_name": heat.get("top_single_name"),
        "n_positions": len(positions),
        "portfolio_notes": rec_notes,
        "actions": actions,
        "new_buy_candidates": new_buys,
        "suggested_sizing_rule": f"Kelly-quarter or 1% fixed-fractional per trade (~${(snap['totals']['mkt_value_usd'] or 0) * account_risk_pct:.0f} max loss per position)",
    }
