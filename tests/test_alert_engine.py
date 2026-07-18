"""Alert engine: dedupe, replay routing, ack."""

from __future__ import annotations

import pytest


def _rebuild_db(tmp_path):
    from autotrade import config as cfg
    cfg.DB_PATH = tmp_path / "test_alerts.db"


def test_emit_and_inbox(tmp_path, monkeypatch):
    _rebuild_db(tmp_path)
    # Silence desktop/digest channels in unit tests
    import autotrade.alerts.engine as engine
    monkeypatch.setattr("autotrade.alerts.channels.desktop.push", lambda *a, **k: True)
    monkeypatch.setattr("autotrade.alerts.channels.digest.queue", lambda *a, **k: None)

    r = engine.emit(
        "URGENT", "SELL", "AAPL",
        {"action": "SELL", "ticker": "AAPL", "reason": "stop breach",
         "why": ["close < stop"]},
        conviction=0.9,
    )
    assert r["ok"]
    assert r["alert_id"] is not None

    items = engine.pending_inbox(since_minutes=60)
    assert any(i["ticker"] == "AAPL" for i in items)


def test_cooldown_suppresses_duplicates(tmp_path, monkeypatch):
    _rebuild_db(tmp_path)
    monkeypatch.setattr("autotrade.alerts.channels.desktop.push", lambda *a, **k: True)
    monkeypatch.setattr("autotrade.alerts.channels.digest.queue", lambda *a, **k: None)
    import autotrade.alerts.engine as engine

    r1 = engine.emit("URGENT", "SELL", "AAPL", {"reason": "a"}, conviction=0.5)
    r2 = engine.emit("URGENT", "SELL", "AAPL", {"reason": "a"}, conviction=0.5)
    assert r1["alert_id"] is not None
    assert r2["alert_id"] is None  # suppressed
    assert r2.get("suppressed_reason") == "cooldown"

    # Conviction bump > 0.2 breaks through
    r3 = engine.emit("URGENT", "SELL", "AAPL", {"reason": "a"}, conviction=0.8)
    assert r3["alert_id"] is not None


def test_replay_mode_writes_to_replay_table(tmp_path, monkeypatch):
    _rebuild_db(tmp_path)
    # Force-reload to rebind _cfg path in db module (which uses _cfg lazily)
    import autotrade.alerts.engine as engine
    r = engine.emit(
        "OPPORTUNITY", "BUY", "AAPL",
        {"reason": "screener hit", "as_of": "2024-01-15"},
        conviction=0.6,
        replay_run_id="run_test_123",
    )
    assert r["ok"]
    assert r.get("mode") == "replay"

    from autotrade.portfolio.db import connect
    with connect() as conn:
        row = conn.execute(
            "SELECT run_id, class, action, ticker FROM alerts_replay WHERE run_id=?",
            ("run_test_123",),
        ).fetchone()
    assert row is not None
    assert row["run_id"] == "run_test_123"
    # Nothing in live table
    with connect() as conn:
        row = conn.execute("SELECT COUNT(*) AS c FROM alerts").fetchone()
    assert row["c"] == 0


def test_ack_status_round_trip(tmp_path, monkeypatch):
    _rebuild_db(tmp_path)
    monkeypatch.setattr("autotrade.alerts.channels.desktop.push", lambda *a, **k: True)
    monkeypatch.setattr("autotrade.alerts.channels.digest.queue", lambda *a, **k: None)
    import autotrade.alerts.engine as engine
    import autotrade.alerts.ack as ack_mod
    r = engine.emit("URGENT", "SELL", "AAPL", {"reason": "x"}, conviction=0.9)
    assert ack_mod.executed(r["alert_id"])["ok"]
    from autotrade.portfolio.db import connect
    with connect() as conn:
        row = conn.execute(
            "SELECT ack_status FROM alerts WHERE id=?",
            (r["alert_id"],),
        ).fetchone()
    assert row["ack_status"] == "EXECUTED"
