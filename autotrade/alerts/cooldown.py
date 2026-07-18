from __future__ import annotations

"""Per-(ticker, class, action) cooldown: same URGENT action on same ticker
suppressed for COOLDOWN_SECONDS unless conviction increased >= 0.2.

Uses SQLite's `datetime('now', '-N seconds')` directly to avoid timezone-format
mismatch between Python ISO strings and SQLite's CURRENT_TIMESTAMP format.
"""

from autotrade.portfolio.db import connect

COOLDOWN_SECONDS = {
    "URGENT": 4 * 3600,
    "HEADS_UP": 24 * 3600,
    "OPPORTUNITY": 48 * 3600,
    "DIGEST": 0,
}


def recently_seen(ticker: str, alert_class: str, action: str, conviction: float | None) -> bool:
    cd = COOLDOWN_SECONDS.get(alert_class, 3600)
    if cd <= 0:
        return False
    with connect() as conn:
        row = conn.execute(
            "SELECT conviction FROM alerts WHERE ticker=? AND class=? AND action=? "
            f" AND created_at >= datetime('now', '-{int(cd)} seconds') "
            " ORDER BY id DESC LIMIT 1",
            (ticker, alert_class, action),
        ).fetchone()
    if not row:
        return False
    prev_conv = row["conviction"] or 0.0
    if conviction is not None and (conviction - prev_conv) >= 0.2:
        return False
    return True
