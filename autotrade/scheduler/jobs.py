from __future__ import annotations

"""APScheduler daemon.

Run as:
    uv run python -m autotrade.scheduler.jobs

Schedule:
  5 min (market hours only, per-market): price_watcher.sweep
  15 min:                                news_watcher.sweep
  daily 08:00 Asia/Bangkok:              digest render + morning toast
  daily 08:30 Asia/Bangkok:              portfolio_snapshot + forensic + heat sweep
  daily 21:00 Asia/Bangkok:              end-of-day digest refresh
  weekly Sun 20:00:                      hidden-gem screener + OPPORTUNITY alerts

The process exits cleanly on Ctrl+C.
"""

import signal
import sys
from datetime import datetime, timezone

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from autotrade.alerts.channels import desktop, digest
from autotrade.alerts.engine import emit
from autotrade.alerts.watchers import (
    forensic_watcher,
    heat_watcher,
    news_watcher,
    price_watcher,
)
from autotrade.analysis.screener import run_screener
from autotrade.config import LOCAL_TZ


def _price_sweep():
    print(f"[{datetime.now(timezone.utc).isoformat()}] price_watcher sweep")
    r = price_watcher.sweep()
    print(f"  -> emitted {r.get('emitted', 0)}")


def _news_sweep():
    print(f"[{datetime.now(timezone.utc).isoformat()}] news_watcher sweep")
    r = news_watcher.sweep()
    print(f"  -> emitted {r.get('emitted', 0)}")


def _heat_sweep():
    print(f"[{datetime.now(timezone.utc).isoformat()}] heat_watcher sweep")
    r = heat_watcher.sweep()
    print(f"  -> heat={r.get('heat_pct')} emitted={r.get('emitted', 0)}")


def _forensic_sweep():
    print(f"[{datetime.now(timezone.utc).isoformat()}] forensic_watcher sweep")
    r = forensic_watcher.sweep()
    print(f"  -> emitted {r.get('emitted', 0)}")


def _morning_digest():
    print(f"[{datetime.now(timezone.utc).isoformat()}] render morning digest")
    path = digest.render_today()
    # A headlines-only toast linking to the digest file.
    header = "AutoTrade morning digest ready"
    payload = {
        "action": "REVIEW",
        "ticker": "DIGEST",
        "reason": "morning digest refreshed",
        "conviction": 0.0,
    }
    desktop.push(header, payload, alert_id=0)
    print(f"  -> digest written to {path}")


def _evening_digest():
    print(f"[{datetime.now(timezone.utc).isoformat()}] evening digest refresh")
    digest.render_today()


def _weekly_screener():
    print(f"[{datetime.now(timezone.utc).isoformat()}] weekly hidden-gem screener")
    df = run_screener(top_n=25)
    if df is None or df.empty:
        return
    passing = df[df["passed"]]
    for _, row in passing.iterrows():
        emit(
            "OPPORTUNITY", "BUY", row["ticker"],
            {"action": "BUY",
             "ticker": row["ticker"],
             "reason": "hidden-gem screener hit",
             "why": [
                 f"Piotroski F={row.get('piotroski')}",
                 f"Beneish M={row.get('beneish')}",
                 f"Altman Z={row.get('altman')}",
                 f"composite={row.get('composite_score'):.2f}",
             ],
             "conviction": min(0.3 + (row.get("composite_score") or 0) * 0.4, 0.8)},
            conviction=min(0.3 + (row.get("composite_score") or 0) * 0.4, 0.8),
        )


def _heartbeat():
    from autotrade.scheduler.health import write_heartbeat
    write_heartbeat({"last_price_sweep": "see recent logs"})


def build_scheduler() -> BlockingScheduler:
    scheduler = BlockingScheduler(timezone=LOCAL_TZ)
    # Heartbeat: every minute (so external monitor sees us alive).
    scheduler.add_job(_heartbeat, IntervalTrigger(minutes=1), id="heartbeat",
                      max_instances=1, coalesce=True)
    # Short-interval sweeps. (Not restricted to market hours in v1 to keep simple.)
    scheduler.add_job(_price_sweep, IntervalTrigger(minutes=5), id="price_sweep",
                      max_instances=1, coalesce=True)
    scheduler.add_job(_news_sweep, IntervalTrigger(minutes=15), id="news_sweep",
                      max_instances=1, coalesce=True)
    # Daily cadence.
    scheduler.add_job(_morning_digest, CronTrigger(hour=8, minute=30, timezone=LOCAL_TZ),
                      id="morning_digest")
    scheduler.add_job(_heat_sweep,     CronTrigger(hour=8, minute=35, timezone=LOCAL_TZ),
                      id="heat_daily")
    scheduler.add_job(_forensic_sweep, CronTrigger(hour=8, minute=40, timezone=LOCAL_TZ),
                      id="forensic_daily")
    scheduler.add_job(_evening_digest, CronTrigger(hour=21, minute=0, timezone=LOCAL_TZ),
                      id="evening_digest")
    # Weekly screener (Sunday 20:00 local).
    scheduler.add_job(_weekly_screener, CronTrigger(day_of_week="sun", hour=20, minute=0,
                                                    timezone=LOCAL_TZ),
                      id="weekly_screener")
    return scheduler


def main():
    scheduler = build_scheduler()

    def shutdown(*_):
        print("Shutting down scheduler...")
        scheduler.shutdown(wait=False)
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    print("AutoTrade alert daemon started.")
    for j in scheduler.get_jobs():
        print(f"  job: {j.id}  next_run={j.next_run_time}")
    scheduler.start()


if __name__ == "__main__":
    main()
