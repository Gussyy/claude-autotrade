from __future__ import annotations

"""Render a self-contained HTML detail page per alert, used by toast click-through."""

import json
from datetime import datetime, timezone
from pathlib import Path

from jinja2 import Template

from autotrade.config import DATA_DIR


_DETAIL_DIR = DATA_DIR / "alerts_detail"
_DETAIL_DIR.mkdir(parents=True, exist_ok=True)


_TMPL = Template(r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/>
<title>Alert {{ alert_id }} — {{ ticker }}</title>
<style>
  body { font-family: -apple-system, Segoe UI, Roboto, sans-serif; max-width: 780px;
         margin: 2em auto; padding: 0 1em; color: #222; line-height: 1.55; }
  h1 { margin: 0; font-size: 1.4em; }
  .tag { display: inline-block; padding: 2px 8px; border-radius: 4px;
         font-size: 0.8em; font-weight: 700; color: #fff; margin-right: 4px; }
  .t-URGENT      { background: #c0392b; }
  .t-OPPORTUNITY { background: #27ae60; }
  .t-HEADS_UP    { background: #f39c12; }
  .t-DIGEST      { background: #7f8c8d; }
  .meta { color: #666; font-size: 0.9em; margin-top: 0.5em; }
  .section { margin-top: 1.5em; }
  .section h2 { font-size: 1.05em; border-bottom: 1px solid #eee; padding-bottom: 4px; }
  .why li { margin-bottom: 6px; }
  .key { font-family: Consolas, Menlo, monospace; background: #f5f5f5; padding: 2px 4px; border-radius: 3px; }
  pre { background: #f7f7f7; padding: 10px; overflow-x: auto; font-size: 0.85em; }
  table { border-collapse: collapse; }
  td, th { padding: 4px 10px; text-align: left; border-bottom: 1px solid #eee; }
</style></head><body>
<h1><span class="tag t-{{ alert_class }}">{{ alert_class }}</span>
<span>{{ action }}</span> — {{ ticker }}</h1>
<div class="meta">Alert #{{ alert_id }} · generated {{ now }} · decision {{ decision_id or "n/a" }}</div>

<div class="section">
  <strong>{{ header }}</strong>
  {% if conviction is not none %}<br/>Conviction: <span class="key">{{ "%.2f"|format(conviction) }}</span>{% endif %}
</div>

{% if why %}
<div class="section"><h2>Why</h2><ul class="why">
{% for w in why %}<li>{{ w }}</li>{% endfor %}
</ul></div>{% endif %}

{% if stop_price or target_price or entry_price %}
<div class="section"><h2>Levels</h2>
<table>
  {% if entry_price %}<tr><td>Entry</td><td>{{ entry_price }}</td></tr>{% endif %}
  {% if stop_price  %}<tr><td>Stop</td><td>{{ stop_price }}</td></tr>{% endif %}
  {% if target_price %}<tr><td>Target</td><td>{{ target_price }}</td></tr>{% endif %}
</table></div>{% endif %}

{% if evidence %}
<div class="section"><h2>Evidence</h2>
<ul>{% for cid in evidence %}<li><span class="key">{{ cid }}</span></li>{% endfor %}</ul>
</div>{% endif %}

<div class="section"><h2>Raw payload</h2>
<pre>{{ raw_json }}</pre></div>

<div class="section meta">
  <strong>Ack:</strong>
  To mark this as executed, run: <span class="key">autotrade ack executed {{ alert_id }}</span><br/>
  Or call the MCP tool: <span class="key">alert_executed(alert_id={{ alert_id }})</span>
</div>
</body></html>""")


def render(alert_id: int, header: str, payload: dict) -> Path:
    html = _TMPL.render(
        alert_id=alert_id,
        alert_class=payload.get("class") or payload.get("alert_class") or "URGENT",
        action=payload.get("action", ""),
        ticker=payload.get("ticker", ""),
        decision_id=payload.get("decision_id"),
        conviction=payload.get("conviction"),
        header=header,
        why=payload.get("why") or payload.get("reasons") or [],
        evidence=payload.get("evidence_citations") or payload.get("evidence") or [],
        entry_price=payload.get("entry_price"),
        stop_price=payload.get("stop_price"),
        target_price=payload.get("target_price"),
        raw_json=json.dumps(payload, indent=2, default=str),
        now=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    )
    path = _DETAIL_DIR / f"alert_{alert_id}.html"
    path.write_text(html, encoding="utf-8")
    return path
