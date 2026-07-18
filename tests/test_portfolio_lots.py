"""FIFO lot-accounting unit tests. Uses a throwaway SQLite file."""

from __future__ import annotations

import os
from pathlib import Path


def _rebuild_db(tmp_path) -> Path:
    """Point config.DB_PATH at a tmp file by monkeypatching env BEFORE import."""
    db = tmp_path / "test_portfolio.db"
    # Force a fresh module-load by tweaking DB_PATH directly.
    from autotrade import config as cfg
    cfg.DB_PATH = db
    # Also clear any existing connection cache
    return db


def test_buy_then_partial_sell_fifo(tmp_path, monkeypatch):
    db = _rebuild_db(tmp_path)

    # Stub FX to USD=1 for deterministic math
    from autotrade.portfolio import fx
    monkeypatch.setattr(fx, "rate_to_usd", lambda ccy, d=None: 1.0)

    # Clear FX cache in lots module since it imports rate_to_usd directly
    from autotrade.portfolio import lots as lots_mod
    monkeypatch.setattr(lots_mod, "rate_to_usd", lambda ccy, d=None: 1.0)

    from autotrade.portfolio.lots import TradeInput, record, open_positions, total_realised_usd

    # Buy 100 @ 10, then 50 @ 14 (different lots)
    record(TradeInput("TEST", "BUY", 100, 10.0, "USD", "2025-01-15"))
    record(TradeInput("TEST", "BUY", 50,  14.0, "USD", "2025-02-20"))
    pos = open_positions()
    row = pos[pos["ticker"] == "TEST"].iloc[0]
    assert row["qty"] == 150
    # Weighted avg = (100*10 + 50*14) / 150 = 1700/150 = 11.333...
    assert abs(row["avg_cost_local"] - 11.3333) < 1e-3

    # Sell 120 @ 20 -> FIFO: drain 100 from lot1, 20 from lot2.
    # Realised PnL: 100*(20-10) + 20*(20-14) = 1000 + 120 = 1120
    record(TradeInput("TEST", "SELL", 120, 20.0, "USD", "2025-03-10"))
    assert abs(total_realised_usd() - 1120) < 1e-6

    pos = open_positions()
    row = pos[pos["ticker"] == "TEST"].iloc[0]
    assert row["qty"] == 30  # 50 - 20 leftover from lot2
    assert abs(row["avg_cost_local"] - 14.0) < 1e-6


def test_oversell_raises(tmp_path, monkeypatch):
    _rebuild_db(tmp_path)
    from autotrade.portfolio import fx
    monkeypatch.setattr(fx, "rate_to_usd", lambda ccy, d=None: 1.0)
    from autotrade.portfolio import lots as lots_mod
    monkeypatch.setattr(lots_mod, "rate_to_usd", lambda ccy, d=None: 1.0)

    from autotrade.portfolio.lots import TradeInput, record
    import pytest

    record(TradeInput("TEST", "BUY", 10, 10.0, "USD", "2025-01-15"))
    with pytest.raises(ValueError):
        record(TradeInput("TEST", "SELL", 11, 15.0, "USD", "2025-02-01"))


def test_multi_currency_cost_basis(tmp_path, monkeypatch):
    _rebuild_db(tmp_path)
    fx_table = {"USD": 1.0, "THB": 0.028, "HKD": 0.128, "CNY": 0.14}
    from autotrade.portfolio import fx
    monkeypatch.setattr(fx, "rate_to_usd", lambda ccy, d=None: fx_table.get(ccy.upper(), 1.0))
    from autotrade.portfolio import lots as lots_mod
    monkeypatch.setattr(lots_mod, "rate_to_usd", lambda ccy, d=None: fx_table.get(ccy.upper(), 1.0))

    from autotrade.portfolio.lots import TradeInput, record, open_positions

    record(TradeInput("AAPL",   "BUY", 10, 180.0,   "USD", "2025-01-15"))
    record(TradeInput("PTT.BK", "BUY", 1000, 35.0,  "THB", "2025-01-15"))
    record(TradeInput("0700.HK","BUY", 100, 500.0,  "HKD", "2025-01-15"))

    pos = open_positions()
    aapl = pos[pos["ticker"] == "AAPL"].iloc[0]
    ptt = pos[pos["ticker"] == "PTT.BK"].iloc[0]
    tcnt = pos[pos["ticker"] == "0700.HK"].iloc[0]

    assert abs(aapl["cost_usd"] - 1800.0) < 1e-6
    assert abs(ptt["cost_usd"] - 35.0 * 1000 * 0.028) < 1e-6    # 980 USD
    assert abs(tcnt["cost_usd"] - 500.0 * 100 * 0.128) < 1e-6   # 6400 USD
