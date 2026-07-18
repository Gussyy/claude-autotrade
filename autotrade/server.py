from __future__ import annotations

"""FastMCP server entrypoint.

Registers all atomic tools as MCP endpoints. Claude Code / Claude Desktop
invoke these via stdio JSON-RPC after wiring the server in claude_desktop_config.

Tools are intentionally thin wrappers around pure-Python modules so they are
also callable from scripts, tests, and the replay engine.
"""

from fastmcp import FastMCP

from autotrade.mcp_tools import (
    alert_tools,
    analysis_tools,
    data_tools,
    portfolio_tools,
    replay_tools,
    strategy_tools,
    tradingview_tools,
)

mcp = FastMCP("autotrade")


# ---------- Infra ----------

@mcp.tool()
def ping() -> dict:
    """Confirm the server is alive. LLM-free — the plugin makes no external
    model calls; Claude Code runs the analysis via subagents."""
    return {"ok": True, "server": "autotrade", "llm_free": True}


# ---------- Data ----------

@mcp.tool()
def price_query(ticker: str, lookback_days: int = 120, as_of: str | None = None) -> dict:
    return data_tools.price_query(ticker, lookback_days, as_of)


@mcp.tool()
def fundamental_query(ticker: str, as_of: str | None = None) -> dict:
    return data_tools.fundamental_query(ticker, as_of)


@mcp.tool()
def technical_indicators(ticker: str, lookback_days: int = 400, as_of: str | None = None) -> dict:
    return data_tools.technical_indicators(ticker, lookback_days, as_of)


@mcp.tool()
def news_search(ticker: str, lookback_days: int = 30, as_of: str | None = None, limit: int = 20) -> dict:
    return data_tools.news_search(ticker, lookback_days, as_of, limit)


@mcp.tool()
def insider_filings(ticker: str, lookback_days: int = 180, as_of: str | None = None) -> dict:
    return data_tools.insider_filings(ticker, lookback_days, as_of)


@mcp.tool()
def tradingview_summary(ticker: str, interval: str = "1d") -> dict:
    """TradingView's aggregated recommendation (STRONG_BUY..STRONG_SELL) + counts."""
    return tradingview_tools.tradingview_summary(ticker, interval)


@mcp.tool()
def tradingview_multi(ticker: str, intervals: list[str] | None = None) -> dict:
    """Multi-timeframe TradingView recommendation (daily + weekly by default)
    with an alignment verdict. daily+weekly confluence is the horizon where the
    system has edge — use it to gate momentum entries / confirm trims."""
    return tradingview_tools.tradingview_multi(ticker, intervals)


# ---------- Analysis ----------

@mcp.tool()
def piotroski_f(ticker: str, as_of: str | None = None) -> dict:
    return analysis_tools.piotroski_f(ticker, as_of)


@mcp.tool()
def beneish_m(ticker: str, as_of: str | None = None) -> dict:
    return analysis_tools.beneish_m(ticker, as_of)


@mcp.tool()
def altman_z(ticker: str, market_cap_usd: float | None = None, as_of: str | None = None) -> dict:
    return analysis_tools.altman_z(ticker, market_cap_usd, as_of)


@mcp.tool()
def forensic_gate(ticker: str, market_cap_usd: float | None = None, as_of: str | None = None) -> dict:
    return analysis_tools.forensic_gate(ticker, market_cap_usd, as_of)


@mcp.tool()
def regime_detect(market_index: str = "^GSPC", lookback_days: int = 500, as_of: str | None = None) -> dict:
    return analysis_tools.regime_detect(market_index, lookback_days, as_of)


@mcp.tool()
def world_brief(force_refresh: bool = False) -> dict:
    """Current macro / cross-asset / news brief.

    Returns regime classification (risk_on / risk_off / crisis), key themes
    from top news, sector tilts (bullish/bearish), cautions, FX notes, and
    a snapshot of VIX / SPX / NASDAQ / DXY / US 10y yield / oil / gold / BTC
    / USDTHB / USDCNY / USDHKD / SET / CSI300 / Hang Seng.

    Cached for 4 hours. Auto-included in every debate as `tc_world_context`."""
    from autotrade.data.world_brief import get_world_brief
    return get_world_brief(force_refresh=force_refresh)


# ---------- Portfolio ----------

@mcp.tool()
def record_trade(
    ticker: str,
    side: str,
    qty: float,
    price_local: float,
    currency: str,
    trade_date: str,
    fees_local: float = 0.0,
    note: str | None = None,
) -> dict:
    return portfolio_tools.record_trade(
        ticker, side, qty, price_local, currency,
        trade_date, fees_local, note,
    )


@mcp.tool()
def portfolio_snapshot() -> dict:
    return portfolio_tools.portfolio_snapshot()


@mcp.tool()
def portfolio_heat() -> dict:
    return portfolio_tools.portfolio_heat()


@mcp.tool()
def portfolio_review(include_screener: bool = True, screener_top_n: int = 5,
                     horizon: str | None = None) -> dict:
    """Full portfolio review + prioritized action plan.

    Runs the debate on every held position in parallel, checks portfolio-wide
    heat / concentration / FX risk, optionally runs hidden-gem screener, and
    returns a sorted action list (SELL first, then TRIM, HOLD, BUY, ADD) plus
    new BUY candidates and sizing guidance.

    horizon: "short" / "medium" (default) / "long" — see analyse_ticker.
    This is the "what should I do with my money right now" MCP tool.
    """
    from autotrade.mcp_tools.portfolio_review import portfolio_review as _pr
    return _pr(include_screener=include_screener, screener_top_n=screener_top_n,
               horizon=horizon)


@mcp.tool()
def position_size(
    account_value_usd: float,
    entry_price: float,
    stop_price: float,
    method: str = "fixed",
    account_risk_pct: float = 0.01,
    win_rate: float | None = None,
    win_loss_ratio: float | None = None,
    kelly_fraction: float = 0.25,
) -> dict:
    return portfolio_tools.position_size(
        account_value_usd=account_value_usd,
        entry_price=entry_price, stop_price=stop_price,
        method=method, account_risk_pct=account_risk_pct,
        win_rate=win_rate, win_loss_ratio=win_loss_ratio,
        kelly_fraction=kelly_fraction,
    )


# ---------- Strategy ----------

@mcp.tool()
def hidden_gems_screener(markets: list[str] | None = None, top_n: int = 10) -> dict:
    # No horizon param: a forensic/value screen is inherently medium/long.
    return strategy_tools.hidden_gems_screener(markets=markets, top_n=top_n)


@mcp.tool()
def gather_evidence(ticker: str, horizon: str | None = None,
                    as_of: str | None = None) -> dict:
    """Deterministic evidence bundle for a ticker — NO external LLM key needed.

    Returns every tool payload (price, fundamentals, technicals, news, insider,
    forensic hard-gate, relative-strength, TradingView multi-timeframe, world
    context, horizon) plus market regime. This is the Claude-native path: the
    host reasons over this bundle as the 4 specialists + PM itself, following
    the autotrade / fundamental-analysis / technical-analysis skills.

    horizon: "short" (~5-15 trading days swing), "medium" (~20-60d, default),
    or "long" (~60-250d).
    """
    from autotrade.agents.debate import gather_evidence as _gather
    return _gather(ticker, as_of=as_of, horizon=horizon)


@mcp.tool()
def analyse_ticker(ticker: str, as_of: str | None = None,
                   horizon: str | None = None) -> dict:
    """Optional server-side debate engine (needs DEEPSEEK_KEY).

    Runs the full 4-specialist debate + PM automatically via an external LLM.
    If you have no external-model key, use `gather_evidence` instead and let
    Claude Code run the debate. horizon: "short" / "medium" (default) / "long".
    """
    return strategy_tools.analyse_ticker(ticker, as_of, horizon=horizon)


# ---------- Alerts ----------

@mcp.tool()
def whats_new(since_minutes: int = 1440) -> dict:
    """Inbox of alerts emitted since last check (default last 24h)."""
    return alert_tools.whats_new(since_minutes=since_minutes)


@mcp.tool()
def render_digest() -> dict:
    """Render today's digest HTML and return its path."""
    return alert_tools.render_digest()


@mcp.tool()
def alert_executed(alert_id: int, fill_price: float | None = None, qty: float | None = None) -> dict:
    """Mark an alert as acted on — feeds the calibration loop."""
    return alert_tools.alert_executed(alert_id, fill_price, qty)


@mcp.tool()
def alert_snoozed(alert_id: int, hours: int = 1) -> dict:
    return alert_tools.alert_snoozed(alert_id, hours)


@mcp.tool()
def alert_rejected(alert_id: int, reason: str | None = None) -> dict:
    return alert_tools.alert_rejected(alert_id, reason)


@mcp.tool()
def sweep_watchers() -> dict:
    """Run all alert watchers once (price, heat, forensic, news)."""
    return alert_tools.sweep_watchers()


# ---------- Diagnostics ----------

@mcp.tool()
def doctor() -> dict:
    """Run the full pre-flight: env vars, LLM providers, market data, EDGAR,
    DB, configs, cost-tracker. Returns a dict with per-check status + spend."""
    import io
    import contextlib
    from autotrade import doctor as _doctor
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = _doctor.main()
    from autotrade.llm.cost_tracker import totals as _totals
    t = _totals()
    ds = (t["by_model"].get("deepseek-chat", {}).get("cost_usd", 0)
          + t["by_model"].get("deepseek-reasoner", {}).get("cost_usd", 0))
    gpt = t["by_model"].get("gpt-5.4-mini", {}).get("cost_usd", 0)
    return {
        "ok": rc == 0,
        "output": buf.getvalue(),
        "spend_usd": {"deepseek": round(ds, 4), "gpt": round(gpt, 4),
                       "total": round(t["cost_usd"], 4), "calls": t["calls"]},
    }


# ---------- Replay / simulation ----------

@mcp.tool()
def replay_run(
    start: str,
    end: str,
    universe: list[str],
    cadence: str = "weekly",
    notional_per_trade_usd: float = 10_000.0,
) -> dict:
    """Historical replay — run the debate loop at each simulated date using only
    PiT data. Produces decisions.parquet + pnl.parquet + report.html artifacts.
    """
    return replay_tools.replay_run(start, end, universe, cadence, notional_per_trade_usd)


@mcp.tool()
def replay_leakage_probe(
    start: str,
    end: str,
    universe: list[str],
    cadence: str = "weekly",
    leakage_days: int = 60,
) -> dict:
    """CI negative control — run a clean replay + a leaky replay; verify Sharpe delta."""
    return replay_tools.replay_leakage_probe(start, end, universe, cadence, leakage_days)


@mcp.tool()
def tune_weights(run_ids: list[str], alpha: float = 0.5) -> dict:
    """Compute proposed specialist voting weights from observed hit rates."""
    return replay_tools.tune_weights(run_ids, alpha)


@mcp.tool()
def commit_weights(proposed: dict, source: str | None = None) -> dict:
    """Promote a proposed weights set to production (config/specialist_weights.yaml)."""
    return replay_tools.commit_weights(proposed, source)


if __name__ == "__main__":
    mcp.run()
