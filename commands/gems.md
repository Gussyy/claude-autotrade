---
description: Screen the universe for hidden-gem candidates (Magic Formula × forensic gates × insider × liquidity).
argument-hint: "[markets e.g. TH US JP HK CN]"
---

Run `mcp__autotrade__hidden_gems_screener`${1:+ for markets: $1}. The screen is deterministic (Magic Formula × Piotroski F ≥ 7 × Beneish M < -2.22 × Altman Z ≥ 2 × insider buying × liquidity floor × not-in-freefall) — no forensic/value screen has a short horizon, so this is inherently medium/long.

Present only candidates where `passed == True` as actionable, ranked by `composite_score`. Near-misses are watchlist-only. For any name the user wants to act on, tell them to run `/autotrade:analyse <TICKER>` for the full debate first. Remind: monitor-only.
