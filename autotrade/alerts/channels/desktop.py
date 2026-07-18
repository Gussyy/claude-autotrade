from __future__ import annotations

"""Windows desktop toast channel. Clicking the toast opens a detail HTML."""

import json
from datetime import datetime, timezone
from pathlib import Path

from autotrade.config import DATA_DIR

try:
    from windows_toasts import Toast, WindowsToaster
    _AVAILABLE = True
except Exception:
    _AVAILABLE = False


_DETAIL_DIR = DATA_DIR / "alerts_detail"
_DETAIL_DIR.mkdir(parents=True, exist_ok=True)


def _write_detail_html(alert_id: int, header: str, payload: dict) -> Path:
    # Delegate body render to the detail_viewer module.
    from autotrade.alerts.channels import detail_viewer
    return detail_viewer.render(alert_id, header, payload)


def push(header: str, payload: dict, *, alert_id: int | None = None) -> bool:
    """Emit a toast; attach a click-through URL to the detail HTML."""
    detail_path = _write_detail_html(alert_id or 0, header, payload)
    if not _AVAILABLE:
        # Windows-toasts not installed (non-Windows or missing package).
        # Degrade gracefully: write a marker file the user can click.
        marker = DATA_DIR / "alerts_detail" / "LAST.txt"
        marker.write_text(f"{header}\n{detail_path}", encoding="utf-8")
        return False

    try:
        toaster = WindowsToaster("AutoTrade")
        toast = Toast()
        # Body: first line is header, 2nd line is reason + conviction.
        action = payload.get("action", "")
        conviction = payload.get("conviction", None)
        reason = payload.get("reason", "")
        lines = [header]
        if conviction is not None:
            lines.append(f"Conviction: {conviction:.2f}  Action: {action}")
        if reason:
            lines.append(reason[:200])
        toast.text_fields = lines
        toast.launch_action = str(detail_path.resolve().as_uri())
        toaster.show_toast(toast)
        return True
    except Exception:
        return False
