"""Horizon modes + the 1W TradingView interval regression."""

import pytest

from autotrade.config import HORIZONS, DEFAULT_HORIZON, normalise_horizon
from autotrade.agents.debate import DebateResult
from autotrade.data.providers.tradingview_p import _INTERVAL_MAP


def test_horizons_wellformed():
    assert set(HORIZONS) == {"short", "medium", "long"}
    for name, h in HORIZONS.items():
        assert len(h["tv_intervals"]) == 2
        assert h["lookback_days"] > 0
        assert h["holding_days"] > 0
        # RiskManager veto is never diluted by a horizon multiplier.
        assert h["weight_multipliers"]["RiskManager"] == 1.0
    # holding window grows with horizon
    assert HORIZONS["short"]["holding_days"] < HORIZONS["medium"]["holding_days"] < HORIZONS["long"]["holding_days"]


def test_normalise_horizon():
    assert normalise_horizon(None) == DEFAULT_HORIZON
    assert normalise_horizon("SHORT") == "short"
    assert normalise_horizon(" Long ") == "long"
    with pytest.raises(ValueError):
        normalise_horizon("scalp")


def test_weight_multiplier_math():
    base = {"Fundamental": 1.0, "Technical": 1.0, "Sentiment": 0.7, "RiskManager": 1.5}
    m = HORIZONS["long"]["weight_multipliers"]
    applied = {k: v * m.get(k, 1.0) for k, v in base.items()}
    # long tilts toward fundamentals, away from technicals; risk weight unchanged.
    assert applied["Fundamental"] > base["Fundamental"]
    assert applied["Technical"] < base["Technical"]
    assert applied["RiskManager"] == base["RiskManager"]


def test_debate_result_serialises_horizon():
    r = DebateResult(decision_id="d1", ticker="AAA", market="US", as_of="2026-01-01",
                     regime={}, hard_gate={}, horizon="short", holding_period_days=10)
    d = r.to_dict()
    assert d["horizon"] == "short"
    assert d["holding_period_days"] == 10


def test_1W_interval_resolves_weekly():
    # Regression: "1W" (uppercase) used to fall back to daily silently, so the
    # daily/weekly confluence compared daily vs daily.
    assert _INTERVAL_MAP["1W"] == "INTERVAL_1_WEEK"
    assert _INTERVAL_MAP["1M"] == "INTERVAL_1_MONTH"  # month, not minute
    assert _INTERVAL_MAP["1m"] == "INTERVAL_1_MINUTE"
