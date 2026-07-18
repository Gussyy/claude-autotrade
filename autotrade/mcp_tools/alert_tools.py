from __future__ import annotations

"""Alert MCP tools: inbox, ack, digest render, manual sweep."""

from autotrade.alerts import ack as _ack
from autotrade.alerts.channels import digest as _digest
from autotrade.alerts.channels import mcp_inbox as _inbox
from autotrade.alerts.watchers import (
    forensic_watcher,
    heat_watcher,
    news_watcher,
    price_watcher,
)


def whats_new(since_minutes: int = 1440) -> dict:
    return _inbox.whats_new(since_minutes=since_minutes)


def render_digest() -> dict:
    p = _digest.render_today()
    return {"ok": True, "path": str(p)}


def alert_executed(alert_id: int, fill_price: float | None = None, qty: float | None = None) -> dict:
    return _ack.executed(alert_id, fill_price, qty)


def alert_snoozed(alert_id: int, hours: int = 1) -> dict:
    return _ack.snoozed(alert_id, hours)


def alert_rejected(alert_id: int, reason: str | None = None) -> dict:
    return _ack.rejected(alert_id, reason)


def sweep_watchers() -> dict:
    """Run all watchers once. Useful for cron triggers or manual invocation."""
    return {
        "ok": True,
        "price": price_watcher.sweep(),
        "heat": heat_watcher.sweep(),
        "forensic": forensic_watcher.sweep(),
        "news": news_watcher.sweep(),
    }
