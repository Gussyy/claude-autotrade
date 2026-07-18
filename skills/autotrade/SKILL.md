---
name: autotrade
description: "Multi-agent equity analysis for Thai (SET + DR), US, Japan, Hong Kong and China A-share stocks. Use when the user asks to analyse a stock, get a BUY/SELL/HOLD recommendation, review a portfolio, find hidden-gem investments, check macro/world context, or record a trade. LLM-free MCP: Claude runs the 4-specialist debate itself via subagents over deterministic data/forensic tools. Monitor + recommend only — never places orders. Trigger words: analyse, should I buy, portfolio review, hidden gems, world brief, macro, record trade, portfolio heat, any ticker with trading context, .BK / .T / .HK / .SS / .SZ tickers."
---

# AutoTrade — Claude-native multi-agent stock analysis

AutoTrade is **monitor + recommend only** — it NEVER places orders. It covers **Thai (.BK) incl. depositary receipts, US, Japan (.T), Hong Kong (.HK), and China A-shares (.SS/.SZ)**.

**You are the analysis engine.** The MCP server (`mcp__autotrade__*`) is 100% LLM-free — it only supplies deterministic data, forensic scores, regime, and portfolio math. The multi-agent "debate" is **you spawning subagents**, one per specialist role, reasoning over that data using the bundled `fundamental-analysis` and `technical-analysis` skills. No DeepSeek/OpenAI key is needed or used.

> There is an optional `analyse_ticker` server engine that runs the debate through an external model IF the user configured a key. Ignore it by default — the plugin path is `gather_evidence` + your own subagents.

## Own-analysis guarantee (non-negotiable)

Every recommendation, price target, stop, and conviction you produce must be **derived from the evidence bundle** — never copied from analyst ratings, broker price targets, or consensus recommendations. If a news item reports "Analyst X upgrades to Buy, target Y", treat it only as a *sentiment event about market reaction* — never adopt its target as your own. The TradingView `recommendation` in the bundle is an aggregate of ~26 **technical indicators**, not analyst consensus; use it as one technical cross-check, not as a verdict.

## The professional analysis sequence

Follow this order (it mirrors an institutional top-down process). `/autotrade:analyse` automates it:

1. **Macro regime** — `world_brief`; are we risk_on / neutral / risk_off / crisis?
2. **Market** — is the ticker's market index above/below trend? (regime in the bundle)
3. **Sector / relative strength** — is the name leading or lagging its market? (`tc_relative_strength`)
4. **Forensic gate** — Piotroski F / Beneish M / Altman Z. A FAIL auto-REJECTs; do not argue past it.
5. **Fundamentals** — business quality, moat, returns on capital, valuation (apply the `fundamental-analysis` skill).
6. **Technicals** — regime → structure → setup → entry/stop, before signal (apply the `technical-analysis` skill).
7. **Variant perception** — what does consensus believe, and why might it be wrong here?
8. **Catalyst + earnings date** — is there a reason for a move soon, and is earnings imminent (event risk)?
9. **Position sizing** — size from stop distance and account risk (`position_size`), not from conviction.
10. **Pre-mortem** — "it's 3 months later and this lost money — why, and is any cause visible today?"
11. **Written sell rules** — stop, target, time-stop, and thesis-invalidation trigger, all set at entry.
12. **Journal** — the decision is persisted; review outcomes vs. base rates over time.

## One-shot analysis (what `/autotrade:analyse TICKER [horizon]` does)

1. `mcp__autotrade__world_brief` → state the regime.
2. `mcp__autotrade__gather_evidence(ticker, horizon)` → the deterministic bundle:
   `tc_price, tc_fundamentals, tc_technicals, tc_news, tc_insider, tc_forensic,
   tc_relative_strength, tc_tradingview (multi-timeframe), tc_regime, tc_horizon`,
   plus `tc_dr` for Thai DRs. Returns `hard_gate` = PASS/FAIL.
3. If `hard_gate == FAIL` → present reasons, stop.
4. **Thai extras** (`.BK`): browse `market.sec.or.th/en/r59` for recent Form 59 director/executive trades and `set.or.th/en/market/news-and-alert/news` for company announcements (use your browser / WebFetch tools — the server does not scrape these), and fold them into sentiment + risk.
5. **Spawn the debate as subagents**, each reading the bundle:
   - **Fundamental** (apply `fundamental-analysis` skill) — quality, moat, valuation, margin of safety.
   - **Technical** (apply `technical-analysis` skill) — trend, structure, setup, entry/stop.
   - **Sentiment** — news tone + insider activity, corrected for the analyst-rating rule above.
   - **Risk Manager** — heat, concentration, regime, FX, event risk; holds a veto; runs the pre-mortem.
   - **Bull** and **Bear** — each argues the strongest case; the PM must address the loser's best point.
   - **Portfolio Manager** — synthesise: action, conviction, stop, target, time-stop, invalidation.
6. Present the verdict (template below).

## Horizon modes

Pass `horizon` = `short` | `medium` (default) | `long`:

| Mode | Holding | Weighting | Timeframes |
|---|---|---|---|
| **short** | ~5–15 trading days | technicals lead, fundamentals filter | daily + weekly |
| **medium** | ~20–60 days | balanced | daily + weekly |
| **long** | ~60–250 days | fundamentals dominate | weekly + monthly |

**Short is a days-to-weeks swing, NOT day-trading.** Historical replay showed no intraday edge (Sortino 0.24 at daily cadence). Decline day-trading / scalping requests — the system has no measured edge there. RiskManager's veto weight is never reduced by horizon.

## Verdict template

- **Action** (BUY / ADD / HOLD / TRIM / SELL / WATCH / REJECT) + **conviction** 0–1 + **horizon / holding window**
- **Entry / stop / target** — *model-derived from the data, not broker/analyst consensus*; R:R ≥ 1.5; plus time-stop + thesis-invalidation trigger
- **Specialists** — one line each (signal + why)
- **Bull vs Bear** — the key point on each side and which prevailed
- **Confluence + regime** — how many agreed; does the regime support the action
- **Macro** — does `world_brief` reinforce or contradict this
- **Caveats** — for `.BK`: USDTHB FX + InnovestX ~$5.35 round-trip cost hurdle; for a **DR**: FX vs THB + premium/discount-to-NAV tracking; for banks: Piotroski often fails by design
- **Monitor-only reminder** — the user executes manually

## Other workflows

- **Portfolio review** → `/autotrade:portfolio [horizon]` — snapshot + heat + per-holding evidence → SELL-first plan.
- **Hidden gems** → `/autotrade:gems [markets]` — deterministic screen; only `passed=True` is actionable.
- **World brief** → `/autotrade:world` — regime first; if `synthesis=="host"` you write the read from `market_snapshot`.
- **Record a trade** → `/autotrade:record TICKER SIDE QTY PRICE CCY [date]` — logs an executed trade; confirm cost basis back.

### Thai depositary receipts (DR / DRx)

A DR (e.g. `NDX01.BK`) tracks a foreign underlying. `gather_evidence` keeps price/technicals on the DR (traded in THB) but pulls fundamentals + the forensic gate from the **underlying** (see `tc_dr.underlying`), so a DR never false-REJECTs on empty financials. Always mention the DR's extra FX (vs THB) and premium/discount-to-NAV tracking risk. Unmapped DRs analyse technical-only — add them to `config/thai_dr_map.yaml` to enable fundamentals.

## Deeper-diligence tools

`price_query`, `fundamental_query`, `technical_indicators`, `tradingview_summary` / `tradingview_multi`, `news_search`, `insider_filings`, `piotroski_f` / `beneish_m` / `altman_z` / `forensic_gate`, `regime_detect`, `portfolio_heat`, `position_size`. Historical validation: `replay_run`, and **`replay_leakage_probe` before trusting any backtest**.

## What NOT to do (research-backed)

- **No intraday / day-trading** — latency + replay evidence say no edge there.
- **Don't re-roll an analysis** hoping for a different answer — that's stochastic churn, not new information. Cache the verdict and act on schedule.
- **Never trust a replay inside the model's knowledge window** — run `replay_leakage_probe` first; leakage can flip a backtest's sign.
- **Don't override a forensic FAIL** because the story is exciting — that's the exact failure the gate catches.
- **Positions/orders come only from the portfolio tools**, never from your memory of what the user holds.
- **Don't place orders** — not wired up, by design. The user executes.
- **Treat this as decision-support, not an alpha machine** — most published LLM traders underperform buy-and-hold after costs.

## Why this beats a generic multi-agent trader

Forensic hard-gates that can veto the LLM, point-in-time data with a leakage probe, selectable horizons tied to measured edge, first-class Thai SET + DR and Japan coverage, an explicit own-analysis (no broker-copy) rule, and a fully LLM-free plugin where Claude's own subagents are the debate. It is a disciplined analyst, not a black box.

## Before committing real capital

1. `doctor` — data providers green.
2. Show the `world_brief` regime.
3. Confirm heat < 5% and sector concentration < 40%.
4. Remind: MONITOR ONLY — the user executes.
