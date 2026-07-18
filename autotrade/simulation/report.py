from __future__ import annotations

"""Generate a self-contained HTML summary report for a replay run."""

import json
from datetime import datetime, timezone
from pathlib import Path

from jinja2 import Template

_TMPL = Template(r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/>
<title>Replay {{ run_id }}</title>
<style>
  body { font-family: -apple-system, Segoe UI, Roboto, sans-serif; max-width: 1020px;
         margin: 2em auto; padding: 0 1em; color: #222; line-height: 1.5; }
  h1 { margin: 0; }
  .subtitle { color: #666; margin-bottom: 1em; }
  .cards { display: flex; gap: 12px; flex-wrap: wrap; margin: 1em 0; }
  .card { padding: 10px 14px; border: 1px solid #ddd; border-radius: 6px; min-width: 140px; }
  .card .val { font-size: 1.35em; font-weight: 700; }
  .card .label { font-size: 0.85em; color: #777; }
  table { width: 100%; border-collapse: collapse; margin: 1em 0; }
  td, th { padding: 6px 10px; border-bottom: 1px solid #eee; text-align: left; }
  th { background: #fafafa; }
  pre { background: #f7f7f7; padding: 10px; overflow-x: auto; font-size: 0.85em; }
  .ok { color: #27ae60; }
  .neg { color: #c0392b; }
</style></head><body>

<h1>Replay {{ run_id }}</h1>
<div class="subtitle">
  {{ cfg.start }} → {{ cfg.end }} · {{ cfg.cadence }} cadence ·
  universe: {{ cfg.universe|join(", ") }}
  {% if cfg.leakage_shift_days %}· <strong class="neg">LEAKAGE PROBE +{{ cfg.leakage_shift_days }}d</strong>{% endif %}
  · generated {{ now }}
</div>

<div class="cards">
  <div class="card"><div class="label">Sharpe</div><div class="val">{{ fmt(metrics.sharpe) }}</div></div>
  <div class="card"><div class="label">Sortino</div><div class="val">{{ fmt(metrics.sortino) }}</div></div>
  <div class="card"><div class="label">Calmar</div><div class="val">{{ fmt(metrics.calmar) }}</div></div>
  <div class="card"><div class="label">Max DD</div><div class="val {{ 'neg' if metrics.max_drawdown else '' }}">{{ pct(metrics.max_drawdown) }}</div></div>
  <div class="card"><div class="label">Deflated Sharpe</div><div class="val">{{ fmt(metrics.deflated_sharpe) }}</div></div>
  <div class="card"><div class="label">Hit rate</div><div class="val">{{ pct(metrics.hit_stats.hit_rate) }}</div></div>
  <div class="card"><div class="label">Payoff</div><div class="val">{{ fmt(metrics.hit_stats.payoff_ratio) }}</div></div>
  <div class="card"><div class="label">Decisions</div><div class="val">{{ metrics.hit_stats.n }}</div></div>
</div>

<h2>Equity curve</h2>
<table>
  <tr><th>date</th><th>NAV (USD)</th><th>cash</th><th>realised</th></tr>
  {% for row in pnl_rows %}
  <tr><td>{{ row.date }}</td><td>{{ '%.2f' % row.nav_usd }}</td>
      <td>{{ '%.2f' % row.cash_usd }}</td><td>{{ '%.2f' % row.realised_usd }}</td></tr>
  {% endfor %}
</table>

<h2>Per-specialist hit rate</h2>
<table>
  <tr><th>specialist</th><th>accuracy</th></tr>
  {% for name, rate in metrics.specialist_hit_rates.items() %}
  <tr><td>{{ name }}</td><td>{{ pct(rate) }}</td></tr>
  {% endfor %}
</table>

<h2>Worst 10 decisions</h2>
<table>
  <tr><th>date</th><th>ticker</th><th>action</th><th>conv</th><th>forward_return</th></tr>
  {% for d in worst %}
  <tr><td>{{ d.date }}</td><td>{{ d.ticker }}</td><td>{{ d.action }}</td>
      <td>{{ '%.2f' % d.conviction if d.conviction is not none else '' }}</td>
      <td class="neg">{{ pct(d.forward_return) }}</td></tr>
  {% endfor %}
</table>

<h2>Best 10 decisions</h2>
<table>
  <tr><th>date</th><th>ticker</th><th>action</th><th>conv</th><th>forward_return</th></tr>
  {% for d in best %}
  <tr><td>{{ d.date }}</td><td>{{ d.ticker }}</td><td>{{ d.action }}</td>
      <td>{{ '%.2f' % d.conviction if d.conviction is not none else '' }}</td>
      <td class="ok">{{ pct(d.forward_return) }}</td></tr>
  {% endfor %}
</table>

<h2>Raw metrics</h2>
<pre>{{ metrics_json }}</pre>
</body></html>""")


def _fmt(x):
    if x is None:
        return "-"
    try:
        return f"{x:.3f}"
    except Exception:
        return str(x)


def _pct(x):
    if x is None:
        return "-"
    try:
        return f"{x:.2%}"
    except Exception:
        return str(x)


def render(run_id: str, config, decisions_df, pnl_df, metrics: dict, out_dir: Path) -> Path:
    worst = []
    best = []
    if decisions_df is not None and not decisions_df.empty and "forward_return" in decisions_df.columns:
        actionable = decisions_df.dropna(subset=["forward_return"])
        worst = actionable.nsmallest(10, "forward_return").to_dict(orient="records")
        best = actionable.nlargest(10, "forward_return").to_dict(orient="records")

    html = _TMPL.render(
        run_id=run_id,
        cfg=config.__dict__ if hasattr(config, "__dict__") else dict(config),
        pnl_rows=pnl_df.tail(50).to_dict(orient="records") if pnl_df is not None else [],
        metrics=metrics,
        metrics_json=json.dumps(metrics, indent=2, default=str),
        worst=worst, best=best,
        fmt=_fmt, pct=_pct,
        now=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    )
    path = out_dir / "report.html"
    path.write_text(html, encoding="utf-8")
    return path
