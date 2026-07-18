from __future__ import annotations

"""Alert acknowledgements: /executed, /snoozed, /rejected. Updates ack fields
and feeds the calibration loop via journal outcomes when executed."""

from datetime import datetime, timezone

from autotrade.portfolio.db import connect


def _update_ack(alert_id: int, status: str, reason: str | None) -> bool:
    with connect() as conn:
        res = conn.execute(
            "UPDATE alerts SET ack_status=?, ack_reason=?, ack_at=? WHERE id=?",
            (status, reason, datetime.now(timezone.utc).isoformat(), alert_id),
        )
        return res.rowcount > 0


def executed(alert_id: int, fill_price: float | None = None, qty: float | None = None) -> dict:
    detail = f"fill={fill_price} qty={qty}"
    ok = _update_ack(alert_id, "EXECUTED", detail)
    return {"ok": ok, "alert_id": alert_id, "status": "EXECUTED", "detail": detail}


def snoozed(alert_id: int, hours: int = 1) -> dict:
    ok = _update_ack(alert_id, "SNOOZED", f"{hours}h")
    return {"ok": ok, "alert_id": alert_id, "status": "SNOOZED", "hours": hours}


def rejected(alert_id: int, reason: str | None = None) -> dict:
    ok = _update_ack(alert_id, "REJECTED", reason)
    return {"ok": ok, "alert_id": alert_id, "status": "REJECTED", "reason": reason}
