from __future__ import annotations

"""Alert engine: structured payload + dedupe + persist + dispatch to channels.

Public API:
    emit(alert_class, action, ticker, payload, *, conviction=None, decision_id=None, replay_run_id=None)

If `replay_run_id` is supplied, the alert is written to `alerts_replay` instead
of the live `alerts` table and NO channel delivery happens. This is the
replay-mode path.
"""

import json
from datetime import datetime, timezone
from typing import Iterable

from autotrade.alerts.cooldown import recently_seen
from autotrade.portfolio.db import connect


VALID_CLASSES = {"URGENT", "HEADS_UP", "OPPORTUNITY", "DIGEST"}


def _format_header(alert_class: str, action: str, ticker: str, reason: str) -> str:
    return f"[{alert_class} · {action}] {ticker} — {reason}"[:120]


def emit(
    alert_class: str,
    action: str,
    ticker: str,
    payload: dict,
    *,
    conviction: float | None = None,
    decision_id: str | None = None,
    replay_run_id: str | None = None,
    force: bool = False,
) -> dict:
    """Emit an alert. Return {ok, alert_id, delivered, suppressed_reason}."""
    if alert_class not in VALID_CLASSES:
        return {"ok": False, "error": f"invalid class: {alert_class}"}

    # Replay mode: write to replay table, never deliver.
    if replay_run_id is not None:
        with connect() as conn:
            cur = conn.execute(
                "INSERT INTO alerts_replay(run_id, class, action, ticker, conviction, "
                " as_of, payload_json) VALUES(?,?,?,?,?,?,?)",
                (replay_run_id, alert_class, action, ticker, conviction,
                 payload.get("as_of", datetime.now(timezone.utc).isoformat()),
                 json.dumps(payload, default=str)),
            )
            return {"ok": True, "alert_id": cur.lastrowid, "mode": "replay"}

    # Cooldown check
    if not force and recently_seen(ticker, alert_class, action, conviction):
        return {"ok": True, "alert_id": None, "delivered": False,
                "suppressed_reason": "cooldown"}

    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO alerts(class, action, ticker, conviction, decision_id, payload_json) "
            " VALUES(?,?,?,?,?,?)",
            (alert_class, action, ticker, conviction, decision_id,
             json.dumps(payload, default=str)),
        )
        alert_id = cur.lastrowid

    # Dispatch to channels
    header = _format_header(alert_class, action, ticker, payload.get("reason", ""))
    delivered_to: list[str] = []

    try:
        from autotrade.alerts.channels import desktop
        if alert_class == "URGENT":
            desktop.push(header, payload, alert_id=alert_id)
            delivered_to.append("desktop_toast")
    except Exception as e:
        payload.setdefault("channel_errors", []).append(f"desktop: {e}")

    try:
        from autotrade.alerts.channels import digest
        digest.queue(alert_id, header, payload, alert_class=alert_class)
        delivered_to.append("digest_queue")
    except Exception as e:
        payload.setdefault("channel_errors", []).append(f"digest: {e}")

    return {"ok": True, "alert_id": alert_id, "delivered_to": delivered_to,
            "header": header}


def pending_inbox(since_minutes: int = 1440) -> list[dict]:
    """Return alerts emitted in the last N minutes (default 24h)."""
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, class, action, ticker, conviction, decision_id, "
            "       payload_json, ack_status, created_at "
            "FROM alerts WHERE created_at >= datetime('now', ?) "
            "ORDER BY created_at DESC",
            (f"-{since_minutes} minutes",),
        ).fetchall()
    out = []
    for r in rows:
        out.append({
            "alert_id": r["id"],
            "class": r["class"],
            "action": r["action"],
            "ticker": r["ticker"],
            "conviction": r["conviction"],
            "decision_id": r["decision_id"],
            "ack_status": r["ack_status"],
            "created_at": r["created_at"],
            "payload": json.loads(r["payload_json"]),
        })
    return out
