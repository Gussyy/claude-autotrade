---
description: Review the whole portfolio and produce a prioritized action plan (SELL-first) at a chosen horizon.
argument-hint: "[short|medium|long]"
---

Review the current portfolio at horizon **${1:-medium}**.

1. Call `mcp__autotrade__portfolio_snapshot` and `mcp__autotrade__portfolio_heat` for holdings, NAV, unrealised P&L, heat %, and concentration.
2. For each holding, call `mcp__autotrade__gather_evidence` (horizon `${1:-medium}`) and reason a per-position action yourself (the debate) — do not rely on the optional server engine. For `.BK` holdings, check Form 59 insider + SET news as in the `autotrade` skill.
3. Present a plan ordered **SELL → TRIM → HOLD → WATCH → BUY → ADD**, each with a one-line reason, stop, and conviction. Lead with heat % and the dominant concentration; flag anything over the glide-path (single name >12% NAV, sector >40%).
4. For SELL/TRIM, check the trade clears the InnovestX $5.35 round-trip cost hurdle before recommending it.
5. Optionally call `mcp__autotrade__hidden_gems_screener` for new BUY candidates. End with sizing guidance and the monitor-only reminder.
