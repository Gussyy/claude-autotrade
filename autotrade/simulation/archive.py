from __future__ import annotations

"""Experiment archival + graph generation.

Writes permanent artifacts to `data/reports/` so no subsequent run can overwrite:
  data/reports/
    archive/          - raw logs + summaries copied from data/replays/
    plots/            - matplotlib PNGs per run + cross-run comparisons
    experiments.md    - master index of every replay ever run

Usage:
    from autotrade.simulation.archive import build_all
    build_all()   # scans data/replays/, regenerates everything
"""

import json
import shutil
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd

from autotrade.config import DATA_DIR, REPLAY_DIR

REPORTS_DIR = DATA_DIR / "reports"
PLOTS_DIR = REPORTS_DIR / "plots"
ARCHIVE_DIR = REPORTS_DIR / "archive"

for d in (REPORTS_DIR, PLOTS_DIR, ARCHIVE_DIR):
    d.mkdir(parents=True, exist_ok=True)


def _mpl():
    import matplotlib
    matplotlib.use("Agg")  # non-interactive backend for Windows server runs
    import matplotlib.pyplot as plt
    return plt


def _load_run(run_id: str) -> tuple[pd.DataFrame, pd.DataFrame, dict | None]:
    run_dir = REPLAY_DIR / run_id
    decisions = pd.DataFrame()
    pnl = pd.DataFrame()
    meta = None
    if (run_dir / "decisions.json").exists():
        decisions = pd.DataFrame(json.loads((run_dir / "decisions.json").read_text(encoding="utf-8")))
    elif (run_dir / "decisions.parquet").exists():
        decisions = pd.read_parquet(run_dir / "decisions.parquet")
    elif (run_dir / "decisions.csv").exists():
        decisions = pd.read_csv(run_dir / "decisions.csv")
    if (run_dir / "pnl.json").exists():
        pnl = pd.DataFrame(json.loads((run_dir / "pnl.json").read_text(encoding="utf-8")))
    elif (run_dir / "pnl.parquet").exists():
        pnl = pd.read_parquet(run_dir / "pnl.parquet")
    elif (run_dir / "pnl.csv").exists():
        pnl = pd.read_csv(run_dir / "pnl.csv")
    if (run_dir / "report.html").exists():
        # Just grab size as indicator
        meta = {"report_size": (run_dir / "report.html").stat().st_size}
    return decisions, pnl, meta


def _batch_summary() -> list[dict]:
    p = REPLAY_DIR / "_batch_summary.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def plot_equity_curve(run_id: str, label: str | None = None) -> Path | None:
    _, pnl, _ = _load_run(run_id)
    if pnl.empty:
        return None
    plt = _mpl()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    pnl["date"] = pd.to_datetime(pnl["date"])
    ax.plot(pnl["date"], pnl["nav_usd"], linewidth=1.5)
    ax.axhline(y=pnl["nav_usd"].iloc[0], color="grey", linestyle="--", linewidth=0.8, label="start")
    ax.set_title(f"Equity curve — {label or run_id}")
    ax.set_xlabel("date")
    ax.set_ylabel("NAV (USD)")
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    out = PLOTS_DIR / f"{run_id}_equity.png"
    fig.savefig(out, bbox_inches="tight", dpi=120)
    plt.close(fig)
    return out


def plot_action_mix(run_id: str, label: str | None = None) -> Path | None:
    dec, _, _ = _load_run(run_id)
    if dec.empty or "action" not in dec.columns:
        return None
    counts = dec["action"].value_counts()
    plt = _mpl()
    fig, ax = plt.subplots(figsize=(7, 4))
    colors = {"BUY": "#27ae60", "SELL": "#c0392b", "TRIM": "#e67e22", "ADD": "#2ecc71",
              "WATCH": "#f39c12", "HOLD": "#95a5a6", "REJECT": "#7f8c8d"}
    ax.bar(counts.index, counts.values, color=[colors.get(a, "#3498db") for a in counts.index])
    ax.set_title(f"Action distribution — {label or run_id}")
    ax.set_ylabel("# decisions")
    for i, v in enumerate(counts.values):
        ax.text(i, v, str(v), ha="center", va="bottom", fontsize=9)
    out = PLOTS_DIR / f"{run_id}_actions.png"
    fig.savefig(out, bbox_inches="tight", dpi=120)
    plt.close(fig)
    return out


def plot_regime_breakdown(run_id: str, label: str | None = None) -> Path | None:
    dec, _, _ = _load_run(run_id)
    if dec.empty or "regime" not in dec.columns or "forward_return" not in dec.columns:
        return None
    actionable = dec.dropna(subset=["forward_return"])
    if actionable.empty:
        return None
    grp = actionable.groupby("regime")["forward_return"].agg(["count", "mean"])
    grp = grp.sort_values("mean")
    plt = _mpl()
    fig, ax = plt.subplots(figsize=(8, 4))
    colors = ["#c0392b" if m < 0 else "#27ae60" for m in grp["mean"]]
    ax.barh(grp.index, grp["mean"] * 100, color=colors)
    ax.axvline(x=0, color="black", linewidth=0.5)
    ax.set_title(f"Mean forward return by regime — {label or run_id}")
    ax.set_xlabel("mean fwd return (%)")
    for i, (n, m) in enumerate(zip(grp["count"], grp["mean"])):
        ax.text(m * 100, i, f"  n={n} ({m:+.2%})", va="center", fontsize=9)
    out = PLOTS_DIR / f"{run_id}_regime.png"
    fig.savefig(out, bbox_inches="tight", dpi=120)
    plt.close(fig)
    return out


def plot_specialist_accuracy(run_id: str, label: str | None = None) -> Path | None:
    dec, _, _ = _load_run(run_id)
    if dec.empty or "specialists" not in dec.columns:
        return None
    # Compute conditional hit rate per specialist (|signal|>0.15, |fwd|>0.5%)
    from autotrade.simulation.metrics import specialist_hit_rates
    hr = specialist_hit_rates(dec)
    if not hr:
        return None
    plt = _mpl()
    fig, ax = plt.subplots(figsize=(7, 4))
    names = list(hr.keys())
    values = [hr[n] for n in names]
    colors = ["#27ae60" if v > 0.52 else ("#95a5a6" if v > 0.48 else "#c0392b") for v in values]
    ax.bar(names, values, color=colors)
    ax.axhline(y=0.5, color="black", linestyle="--", linewidth=0.8, label="50% (noise)")
    ax.set_ylim(0.3, 0.7)
    ax.set_ylabel("directional hit rate (committed signals)")
    ax.set_title(f"Specialist conditional accuracy — {label or run_id}")
    for i, v in enumerate(values):
        ax.text(i, v + 0.005, f"{v:.1%}", ha="center", fontsize=9)
    ax.legend()
    out = PLOTS_DIR / f"{run_id}_specialists.png"
    fig.savefig(out, bbox_inches="tight", dpi=120)
    plt.close(fig)
    return out


def compare_equity_curves(runs: list[tuple[str, str]], filename: str = "comparison.png") -> Path | None:
    """runs: list of (run_id, label). Overlays equity curves on one chart."""
    plt = _mpl()
    fig, ax = plt.subplots(figsize=(10, 5))
    any_data = False
    for run_id, label in runs:
        _, pnl, _ = _load_run(run_id)
        if pnl.empty:
            continue
        pnl["date"] = pd.to_datetime(pnl["date"])
        # Normalise to 100 at start
        nav = pnl["nav_usd"]
        normalised = nav / nav.iloc[0] * 100
        ax.plot(pnl["date"], normalised, label=label, linewidth=1.5)
        any_data = True
    if not any_data:
        plt.close(fig)
        return None
    ax.axhline(y=100, color="grey", linestyle="--", linewidth=0.8)
    ax.set_title("Equity curves (normalised to 100)")
    ax.set_ylabel("NAV (start=100)")
    ax.set_xlabel("date")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    out = PLOTS_DIR / filename
    fig.savefig(out, bbox_inches="tight", dpi=120)
    plt.close(fig)
    return out


def compare_metrics_bars(runs: list[tuple[str, str, dict]], filename: str = "metrics_bars.png") -> Path | None:
    """runs: list of (run_id, label, metrics_dict)."""
    if not runs:
        return None
    plt = _mpl()
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    for ax, metric, title in zip(axes,
                                  ["sharpe", "sortino", "calmar"],
                                  ["Sharpe", "Sortino", "Calmar"]):
        labels = [r[1] for r in runs]
        values = [(r[2] or {}).get(metric) or 0 for r in runs]
        colors = ["#27ae60" if v > 1 else ("#f39c12" if v > 0 else "#c0392b") for v in values]
        ax.bar(labels, values, color=colors)
        ax.axhline(y=0, color="black", linewidth=0.5)
        ax.set_title(title)
        ax.tick_params(axis='x', rotation=30)
        for i, v in enumerate(values):
            ax.text(i, v, f"{v:.2f}", ha="center", va="bottom", fontsize=8)
    fig.suptitle("Cross-run risk-adjusted returns")
    out = PLOTS_DIR / filename
    fig.savefig(out, bbox_inches="tight", dpi=120)
    plt.close(fig)
    return out


def _copy_run_artifacts(run_id: str) -> None:
    """Copy a run's files into archive/<run_id>/ so replay dir can be cleaned later."""
    src = REPLAY_DIR / run_id
    if not src.exists():
        return
    dst = ARCHIVE_DIR / run_id
    dst.mkdir(parents=True, exist_ok=True)
    for name in ["decisions.json", "pnl.json", "report.html", "decisions.parquet", "pnl.parquet"]:
        s = src / name
        if s.exists() and not (dst / name).exists():
            shutil.copy2(s, dst / name)


def build_index() -> Path:
    """Regenerate experiments.md with every run in data/replays/."""
    entries = []

    # Pull batch summary for known runs
    batch = _batch_summary()
    batch_by_id = {r["run_id"]: r for r in batch}

    for run_dir in sorted(REPLAY_DIR.iterdir(), key=lambda p: p.stat().st_mtime if p.is_dir() else 0):
        if not run_dir.is_dir():
            continue
        run_id = run_dir.name
        dec, pnl, _ = _load_run(run_id)
        if dec.empty:
            continue
        mtime = datetime.fromtimestamp(run_dir.stat().st_mtime)
        info = batch_by_id.get(run_id, {})
        actions = Counter(dec["action"]) if "action" in dec else {}
        n = len(dec)
        metrics = info.get("metrics") or {}
        entry = {
            "run_id": run_id,
            "date": mtime.strftime("%Y-%m-%d %H:%M"),
            "name": info.get("name", "(ad-hoc)"),
            "start": info.get("start"),
            "end": info.get("end"),
            "cadence": info.get("cadence"),
            "universe": info.get("universe"),
            "n": n,
            "actions": dict(actions),
            "sharpe": metrics.get("sharpe"),
            "sortino": metrics.get("sortino"),
            "calmar": metrics.get("calmar"),
            "max_dd": metrics.get("max_drawdown"),
        }
        entries.append(entry)

    # Emit markdown
    lines = [
        "# AutoTrade — experiment log",
        "",
        f"Auto-generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.",
        "Preserves every replay run with its metrics, config, and artifact paths.",
        "",
        "## Runs",
        "",
        "| run_id | date | name | cadence | universe | n | sharpe | sortino | calmar | max_dd | actions |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for e in entries:
        def fmt(x, f="{:.2f}"):
            return f.format(x) if x is not None else "—"
        uni = ",".join((e["universe"] or [])[:3]) + (",…" if len(e["universe"] or []) > 3 else "")
        actions_s = ", ".join(f"{k}:{v}" for k, v in (e["actions"] or {}).items())
        lines.append(
            f"| `{e['run_id']}` | {e['date']} | {e['name']} | {e['cadence'] or '—'} | "
            f"{uni or '—'} | {e['n']} | {fmt(e['sharpe'])} | {fmt(e['sortino'])} | "
            f"{fmt(e['calmar'])} | {fmt(e['max_dd'], '{:.1%}')} | {actions_s} |"
        )

    lines.extend([
        "",
        "## Artifacts per run",
        "",
        "Each run has these files at `data/replays/<run_id>/`:",
        "- `decisions.json` — every decision row with full specialist verdicts",
        "- `pnl.json` — virtual equity curve",
        "- `report.html` — standalone HTML summary",
        "",
        "Permanent copies at `data/reports/archive/<run_id>/`.",
        "",
        "## Plots",
        "",
        "Generated PNGs at `data/reports/plots/`:",
    ])
    for plot in sorted(PLOTS_DIR.glob("*.png")):
        lines.append(f"- `{plot.name}`")

    lines.extend([
        "",
        "## Logs archived",
        "",
    ])
    for log in sorted(ARCHIVE_DIR.glob("*.log")) + sorted(ARCHIVE_DIR.glob("*.json")):
        if log.is_file():
            lines.append(f"- `archive/{log.name}`")

    out = REPORTS_DIR / "experiments.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def build_all(run_labels: dict[str, str] | None = None) -> dict:
    """End-to-end: archive artifacts, render plots, regenerate index.

    `run_labels`: optional {run_id: human_label} map for nicer plot titles.
    """
    run_labels = run_labels or {}
    out_paths = {"plots": [], "index": None}

    for run_dir in REPLAY_DIR.iterdir():
        if not run_dir.is_dir():
            continue
        run_id = run_dir.name
        dec, pnl, _ = _load_run(run_id)
        if dec.empty:
            continue
        label = run_labels.get(run_id) or run_id
        _copy_run_artifacts(run_id)
        for fn in (plot_equity_curve, plot_action_mix, plot_regime_breakdown, plot_specialist_accuracy):
            p = fn(run_id, label=label)
            if p:
                out_paths["plots"].append(str(p))

    out_paths["index"] = str(build_index())
    return out_paths
