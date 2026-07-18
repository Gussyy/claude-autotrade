---
description: Record an executed trade into the portfolio (FIFO multi-currency P&L).
argument-hint: TICKER BUY|SELL QTY PRICE CURRENCY [YYYY-MM-DD]
---

Record a trade with `mcp__autotrade__record_trade`: ticker=**$1**, side=**$2**, qty=**$3**, price_local=**$4**, currency=**$5**, trade_date=**${6:-today}** (ISO).

Confirm the side is BUY or SELL, then call the tool and read back the resulting cost basis / realised P&L so the user can verify it. This only logs a trade the user already executed — the plugin never places orders.
