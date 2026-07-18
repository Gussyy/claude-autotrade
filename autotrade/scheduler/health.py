from __future__ import annotations

"""Daemon heartbeat — writes a timestamp file every N seconds so an external
monitor can detect if the alert daemon has silently died.

Usage in scheduler/jobs.py: called periodically by APScheduler.
Usage for monitoring: another process calls `is_alive()` — if stale > 300s
the daemon is dead and a recovery alert should fire.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from autotrade.config import DATA_DIR

HEARTBEAT_PATH = DATA_DIR / "daemon_heartbeat.json"
STALENESS_THRESHOLD_S = 300  # 5 minutes


def write_heartbeat(extra: dict | None = None) -> None:
    payload = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "pid": os.getpid(),
        "host": os.environ.get("COMPUTERNAME") or os.environ.get("HOSTNAME") or "unknown",
        "extra": extra or {},
    }
    HEARTBEAT_PATH.write_text(json.dumps(payload), encoding="utf-8")


def last_heartbeat() -> dict | None:
    if not HEARTBEAT_PATH.exists():
        return None
    try:
        return json.loads(HEARTBEAT_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def is_alive() -> tuple[bool, float | None]:
    """Return (healthy, age_seconds)."""
    hb = last_heartbeat()
    if not hb:
        return False, None
    try:
        ts = datetime.fromisoformat(hb["ts"])
        age = (datetime.now(timezone.utc) - ts).total_seconds()
        return age <= STALENESS_THRESHOLD_S, age
    except Exception:
        return False, None
