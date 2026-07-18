from __future__ import annotations

"""Daily HTML digest — rolls up HEADS_UP / OPPORTUNITY / DIGEST alerts into a
single HTML file at data/digests/YYYY-MM-DD.html. Refreshed at 08:30 + 21:00.
"""

import json
from datetime import date, datetime, timezone
from pathlib import Path

from jinja2 import Template

from autotrade.config import DIGEST_DIR
from autotrade.portfolio.db import connect


_TMPL = Template(r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/>
<title>AutoTrade Daily Digest — {{ day }}</title>
<style>
  body { font-family: -apple-system, Segoe UI, Roboto, sans-serif; max-width: 900px;
         margin: 2em auto; padding: 0 1em; color: #222; line-height: 1.55; }
  h1 { margin: 0; }
  .subtitle { color: #666; margin-bottom: 1.5em; }
  .section { margin-top: 2em; }
  .alert { padding: 8px 12px; margin-bottom: 8px; border-left: 4px solid #ddd; }
  .alert.URGENT { border-color: #c0392b; background: #fdeaea; }
  .alert.OPPORTUNITY { border-color: #27ae60; background: #eafbf0; }
  .alert.HEADS_UP { border-color: #f39c12; background: #fdf3e0; }
  .alert.DIGEST { border-color: #7f8c8d; background: #f7f7f7; }
  .ticker { font-weight: 700; font-size: 1.05em; }
  .meta { color: #666; font-size: 0.85em; }
  .action { font-weight: 700; }
  .why { margin: 4px 0 0; color: #444; font-size: 0.95em; }
  .empty { color: #999; font-style: italic; }
</style></head><body>
<h1>AutoTrade Daily Digest</h1>
<div class="subtitle">{{ day }} — {{ total }} alert(s), generated {{ now }}</div>

{% for kind in ["URGENT", "OPPORTUNITY", "HEADS_UP", "DIGEST"] %}
<div class="section">
  <h2>{{ kind }} ({{ groups[kind]|length }})</h2>
  {% if groups[kind] %}
    {% for a in groups[kind] %}
    <div class="alert {{ kind }}">
      <span class="ticker">{{ a.ticker }}</span>
      · <span class="action">{{ a.action }}</span>
      {% if a.conviction is not none %}· conviction {{ "%.2f"|format(a.conviction) }}{% endif %}
      <div class="meta">{{ a.created_at }} · alert #{{ a.id }}{% if a.ack_status and a.ack_status != "PENDING" %} · {{ a.ack_status }}{% endif %}</div>
      {% if a.reason %}<p class="why">{{ a.reason }}</p>{% endif %}
    </div>
    {% endfor %}
  {% else %}
    <p class="empty">nothing of note.</p>
  {% endif %}
</div>
{% endfor %}

</body></html>""")


def _today_path(d: date | None = None) -> Path:
    d = d or date.today()
    return DIGEST_DIR / f"{d.isoformat()}.html"


def queue(alert_id: int, header: str, payload: dict, alert_class: str) -> None:
    """No-op for now — the digest is (re)rendered on a schedule via `render_today`.
    Kept for API compatibility; future: incremental append."""
    _ = (alert_id, header, payload, alert_class)  # reserved


def render_today(d: date | None = None) -> Path:
    d = d or date.today()
    day_iso = d.isoformat()
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, class, action, ticker, conviction, ack_status, created_at, payload_json "
            "FROM alerts WHERE date(created_at) = ? ORDER BY created_at DESC",
            (day_iso,),
        ).fetchall()
    groups = {"URGENT": [], "OPPORTUNITY": [], "HEADS_UP": [], "DIGEST": []}
    for r in rows:
        payload = {}
        try:
            payload = json.loads(r["payload_json"]) if r["payload_json"] else {}
        except Exception:
            pass
        item = {
            "id": r["id"],
            "class": r["class"],
            "action": r["action"],
            "ticker": r["ticker"],
            "conviction": r["conviction"],
            "ack_status": r["ack_status"],
            "created_at": r["created_at"],
            "reason": payload.get("reason", ""),
        }
        groups.setdefault(r["class"], []).append(item)

    total = sum(len(v) for v in groups.values())
    html = _TMPL.render(
        day=day_iso,
        total=total,
        groups=groups,
        now=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    )
    path = _today_path(d)
    path.write_text(html, encoding="utf-8")
    return path
