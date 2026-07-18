from __future__ import annotations

"""Strategy MCP tools: hidden-gem screener + debate runner."""

from autotrade.agents.debate import run_debate as _run_debate
from autotrade.analysis.screener import run_screener as _run_screener


def hidden_gems_screener(markets: list[str] | None = None, top_n: int = 10) -> dict:
    """Scan the configured universe and surface hidden-gem candidates.

    Filters: forensic hard gates + liquidity floor + not-in-freefall.
    Ranks survivors by Magic Formula (EY + ROIC) + Piotroski F + insider nudge.
    """
    df = _run_screener(markets=markets, top_n=top_n)
    return {
        "ok": True,
        "markets": markets or ["US", "TH", "HK", "CN"],
        "total_returned": len(df),
        "passing": int(df["passed"].sum()) if not df.empty else 0,
        "results": df.to_dict(orient="records") if not df.empty else [],
    }


def analyse_ticker(ticker: str, as_of: str | None = None, auto_alert: bool = True,
                   horizon: str | None = None) -> dict:
    """Run the full 4-specialist debate and optionally fire an alert if actionable.

    horizon: "short" (~5-15 trading days swing), "medium" (~20-60d, default),
    or "long" (~60-250d position). Adjusts specialist weighting, timeframes,
    lookback and the PM's stop/target/holding-window guidance.
    """
    from autotrade.agents.debate import dispatch_alert
    result = _run_debate(ticker, as_of=as_of, horizon=horizon)
    alert = None
    if auto_alert:
        alert = dispatch_alert(result)
    out = {"ok": True, **result.to_dict()}
    if alert:
        out["alert"] = alert
    return out
