from __future__ import annotations

"""SQLite schema + connection helpers.

One database file at `data/portfolio.db`. All tables created on first open;
migrations handled by the `_SCHEMA_STATEMENTS` list (idempotent DDL).
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from autotrade import config as _cfg


def _db_path():
    """Fetched lazily so tests can monkeypatch autotrade.config.DB_PATH."""
    return _cfg.DB_PATH

_SCHEMA_STATEMENTS = [
    # Raw trade log (append-only).
    """
    CREATE TABLE IF NOT EXISTS trades (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker          TEXT NOT NULL,
        market          TEXT NOT NULL,
        side            TEXT NOT NULL CHECK(side IN ('BUY','SELL')),
        qty             REAL NOT NULL,
        price_local     REAL NOT NULL,
        fees_local      REAL NOT NULL DEFAULT 0,
        currency        TEXT NOT NULL,
        fx_to_usd       REAL NOT NULL,
        trade_date      TEXT NOT NULL,
        note            TEXT,
        created_at      TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_trades_ticker ON trades(ticker);",
    "CREATE INDEX IF NOT EXISTS idx_trades_date   ON trades(trade_date);",

    # Open lots — each row = a BUY not yet fully consumed by SELLs.
    """
    CREATE TABLE IF NOT EXISTS lots (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        trade_id        INTEGER NOT NULL REFERENCES trades(id),
        ticker          TEXT NOT NULL,
        market          TEXT NOT NULL,
        qty_remaining   REAL NOT NULL,
        cost_per_share_local REAL NOT NULL,
        currency        TEXT NOT NULL,
        fx_to_usd       REAL NOT NULL,
        open_date       TEXT NOT NULL,
        status          TEXT NOT NULL DEFAULT 'OPEN'
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_lots_ticker ON lots(ticker, status);",

    # Realised PnL — one row per SELL matched to a lot drain.
    """
    CREATE TABLE IF NOT EXISTS realisations (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        sell_trade_id   INTEGER NOT NULL REFERENCES trades(id),
        lot_id          INTEGER NOT NULL REFERENCES lots(id),
        qty             REAL NOT NULL,
        proceeds_local  REAL NOT NULL,
        cost_local      REAL NOT NULL,
        pnl_local       REAL NOT NULL,
        pnl_usd         REAL NOT NULL,
        currency        TEXT NOT NULL,
        realised_at     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # Daily FX snapshots.
    """
    CREATE TABLE IF NOT EXISTS fx_rates (
        pair       TEXT NOT NULL,
        date       TEXT NOT NULL,
        rate       REAL NOT NULL,
        PRIMARY KEY(pair, date)
    );
    """,

    # Debate decisions.
    """
    CREATE TABLE IF NOT EXISTS decisions (
        id              TEXT PRIMARY KEY,
        ticker          TEXT NOT NULL,
        market          TEXT NOT NULL,
        as_of           TEXT NOT NULL,
        action          TEXT NOT NULL,
        conviction      REAL NOT NULL,
        regime          TEXT,
        weights_version TEXT,
        horizon         TEXT,
        payload_json    TEXT NOT NULL,
        created_at      TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_decisions_ticker ON decisions(ticker, as_of);",

    # Journal: thesis + pillars + stop + target per decision.
    """
    CREATE TABLE IF NOT EXISTS journal (
        decision_id     TEXT PRIMARY KEY REFERENCES decisions(id),
        thesis          TEXT,
        pillars_json    TEXT,
        stop_price      REAL,
        target_price    REAL,
        position_pct    REAL,
        status          TEXT NOT NULL DEFAULT 'OPEN',
        exit_price      REAL,
        exit_date       TEXT,
        pnl             REAL,
        updated_at      TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # Alerts live channel.
    """
    CREATE TABLE IF NOT EXISTS alerts (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        class           TEXT NOT NULL,
        action          TEXT NOT NULL,
        ticker          TEXT NOT NULL,
        conviction      REAL,
        decision_id     TEXT,
        payload_json    TEXT NOT NULL,
        ack_status      TEXT NOT NULL DEFAULT 'PENDING',
        ack_reason      TEXT,
        ack_at          TEXT,
        created_at      TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_alerts_ticker ON alerts(ticker, created_at);",

    # Alerts from replay runs (separate so they don't pollute the live inbox).
    """
    CREATE TABLE IF NOT EXISTS alerts_replay (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id          TEXT NOT NULL,
        class           TEXT NOT NULL,
        action          TEXT NOT NULL,
        ticker          TEXT NOT NULL,
        conviction      REAL,
        as_of           TEXT NOT NULL,
        payload_json    TEXT NOT NULL
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_alerts_replay_run ON alerts_replay(run_id);",

    # Specialist voting weights — every commit creates a new row.
    """
    CREATE TABLE IF NOT EXISTS weights_history (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        version         TEXT NOT NULL UNIQUE,
        weights_json    TEXT NOT NULL,
        source          TEXT,
        committed_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """,

    # Calibration buckets — confidence vs realised.
    """
    CREATE TABLE IF NOT EXISTS calibration (
        bucket          REAL PRIMARY KEY,
        hits            INTEGER NOT NULL DEFAULT 0,
        total           INTEGER NOT NULL DEFAULT 0,
        updated_at      TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """,
]


def _ensure_db() -> None:
    path = _db_path()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        for stmt in _SCHEMA_STATEMENTS:
            conn.execute(stmt)
        # Migration for DBs created before the horizon column existed
        # (ADD COLUMN is not idempotent, hence the guard).
        try:
            conn.execute("ALTER TABLE decisions ADD COLUMN horizon TEXT;")
        except sqlite3.OperationalError:
            pass
        conn.commit()


@contextmanager
def connect():
    _ensure_db()
    conn = sqlite3.connect(_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
