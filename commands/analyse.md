---
description: Full multi-agent analysis of a stock (macro → evidence → 4-specialist debate → verdict) at a chosen horizon. LLM-free — you run the debate via subagents.
argument-hint: TICKER [short|medium|long]
---

Analyse **$1** at horizon **${2:-medium}** using the AutoTrade plugin. You (Claude) ARE the analysis engine — the MCP server only supplies deterministic data. Follow the `autotrade` skill's "One-shot analysis" workflow exactly. Do not call the optional `analyse_ticker` engine.

Steps:

1. **Macro.** Call `mcp__autotrade__world_brief`. If `synthesis == "host"`, read `market_snapshot` + headlines and state the regime (risk_on / neutral / risk_off / crisis) yourself.

2. **Evidence.** Call `mcp__autotrade__gather_evidence` with `ticker=$1`, `horizon=${2:-medium}`. This returns the deterministic bundle (price, fundamentals, technicals, news, insider, forensic hard-gate, relative-strength, TradingView multi-timeframe, regime, horizon) with NO external model call.

3. **Hard gate.** If `hard_gate == "FAIL"`, present the reasons and STOP — do not argue past a forensic reject. (For a Thai DR the gate ran on the underlying; say so.)

4. **Thai extras.** If `$1` ends in `.BK`, also fetch recent Form 59 insider filings from `market.sec.or.th/en/r59` and SET company news from `set.or.th/en/market/news-and-alert/news` using your browser/WebFetch tools, and fold them into the sentiment + risk reasoning. (The plugin does not scrape these — you do.)

5. **Debate (subagents).** Spawn the specialists per the skill: Fundamental + Technical + Sentiment + Risk, then a Bull and a Bear, then synthesise as Portfolio Manager. Apply the bundled **fundamental-analysis** skill (weight it for medium/long) and **technical-analysis** skill (weight it for short). Respect the horizon's weighting (short → technicals lead; long → fundamentals dominate; RiskManager veto always counts).

6. **Verdict.** Present using the skill's verdict template: action + conviction + horizon/holding window → entry / stop / target (label them *model-derived from the data, NOT broker/analyst consensus*) → per-specialist one-liners → bull vs bear + which won and why → confluence + regime → does macro reinforce or contradict → market caveats (for `.BK`: USDTHB + the InnovestX $5.35 round-trip cost hurdle; for DR: FX + NAV tracking) → **monitor-only, you execute** reminder.
