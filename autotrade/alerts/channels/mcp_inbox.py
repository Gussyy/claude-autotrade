from __future__ import annotations

"""MCP inbox channel: /whats_new returns the list of recent alerts for Claude."""

from autotrade.alerts.engine import pending_inbox


def whats_new(since_minutes: int = 1440) -> dict:
    items = pending_inbox(since_minutes=since_minutes)
    return {"ok": True, "since_minutes": since_minutes, "count": len(items), "items": items}
