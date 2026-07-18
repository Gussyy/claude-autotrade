---
description: Macro / world market brief — regime, themes, cross-asset snapshot, FX.
argument-hint: ""
---

Call `mcp__autotrade__world_brief`. It returns a cross-asset snapshot (VIX, SPX, NASDAQ, DXY, US 10y, oil, gold, BTC, USDTHB/CNY/HKD/JPY, SET, CSI300, Hang Seng, Nikkei) plus headlines.

If `synthesis == "host"` (LLM-free default), read `market_snapshot` + headlines and produce the read yourself: **regime first** (risk_on / neutral / risk_off / crisis with the indicators that justify it), then top 3 themes, then cautions filtered to the user's markets (USDTHB for Thai/DR holders, USDJPY for Japan, USDCNY for China). If `synthesis == "engine"`, present the provided fields but sanity-check them against the snapshot.
