"""Forensic-score unit tests against hand-computed fixtures.

We use synthetic DataFrames so the tests are hermetic (no yfinance dependency).
Two fixtures:
  - `healthy`: strong F, clean M, safe Z
  - `distressed`: weak F, manipulation-flag M, distress-zone Z
"""

from __future__ import annotations

import pandas as pd
import pytest

from autotrade.analysis.forensic import (
    altman_z,
    beneish_m,
    hard_gate_verdict,
    piotroski_f,
)


def _healthy() -> pd.DataFrame:
    return pd.DataFrame([
        {
            "period_end": pd.Timestamp("2024-12-31", tz="UTC"),
            "as_of": pd.Timestamp("2025-03-15", tz="UTC"),
            "period_kind": "annual",
            "revenue": 1000.0, "gross_profit": 450.0, "ebit": 250.0, "net_income": 200.0,
            "total_assets": 2000.0, "total_liabilities": 800.0, "equity": 1200.0,
            "current_assets": 500.0, "current_liabilities": 300.0,
            "long_term_debt": 300.0, "receivables": 120.0, "inventory": 80.0,
            "depreciation": 50.0, "sga": 180.0, "ppe": 700.0,
            "cfo": 250.0, "capex": -60.0,
            "shares_outstanding": 100.0,
            "gross_margin": 0.45,
        },
        {
            "period_end": pd.Timestamp("2025-12-31", tz="UTC"),
            "as_of": pd.Timestamp("2026-03-15", tz="UTC"),
            "period_kind": "annual",
            "revenue": 1100.0, "gross_profit": 520.0, "ebit": 290.0, "net_income": 240.0,
            "total_assets": 2150.0, "total_liabilities": 750.0, "equity": 1400.0,
            "current_assets": 560.0, "current_liabilities": 290.0,
            "long_term_debt": 260.0, "receivables": 125.0, "inventory": 85.0,
            "depreciation": 55.0, "sga": 190.0, "ppe": 760.0,
            "cfo": 310.0, "capex": -65.0,
            "shares_outstanding": 100.0,
            "gross_margin": 0.4727,
        },
    ])


def _distressed() -> pd.DataFrame:
    # Sales surging ~80% but earnings driven by AR expansion (DSRI ~1.6 > 1.465),
    # shares diluted, leverage up, accruals heavy → high M, low F, low Z.
    return pd.DataFrame([
        {
            "period_end": pd.Timestamp("2024-12-31", tz="UTC"),
            "as_of": pd.Timestamp("2025-03-15", tz="UTC"),
            "period_kind": "annual",
            "revenue": 1000.0, "gross_profit": 250.0, "ebit": 30.0, "net_income": 30.0,
            "total_assets": 1500.0, "total_liabilities": 1250.0, "equity": 250.0,
            "current_assets": 400.0, "current_liabilities": 500.0,
            "long_term_debt": 600.0, "receivables": 100.0, "inventory": 150.0,
            "depreciation": 40.0, "sga": 200.0, "ppe": 500.0,
            "cfo": -10.0, "capex": -80.0,
            "shares_outstanding": 100.0,
            "gross_margin": 0.25,
        },
        {
            "period_end": pd.Timestamp("2025-12-31", tz="UTC"),
            "as_of": pd.Timestamp("2026-03-15", tz="UTC"),
            "period_kind": "annual",
            "revenue": 1800.0, "gross_profit": 300.0, "ebit": 20.0, "net_income": 120.0,
            "total_assets": 1700.0, "total_liabilities": 1550.0, "equity": 150.0,
            "current_assets": 450.0, "current_liabilities": 600.0,
            "long_term_debt": 800.0, "receivables": 300.0, "inventory": 200.0,
            "depreciation": 30.0, "sga": 280.0, "ppe": 550.0,
            "cfo": -60.0, "capex": -100.0,
            "shares_outstanding": 140.0,
            "gross_margin": 0.1667,
        },
    ])


def test_piotroski_healthy_passes():
    r = piotroski_f(_healthy())
    assert r.score is not None
    assert r.score >= 7
    assert r.label == "PASS"


def test_piotroski_distressed_fails():
    r = piotroski_f(_distressed())
    assert r.score is not None
    assert r.score <= 3
    assert r.label == "FAIL"


def test_beneish_healthy_clean():
    r = beneish_m(_healthy())
    assert r.score is not None
    # Stable AR/sales, stable margins -> M should be well below -2.22
    assert r.score < -2.22, f"healthy M={r.score} should be < -2.22"


def test_beneish_distressed_flagged():
    r = beneish_m(_distressed())
    assert r.score is not None
    # Spike in receivables, margin collapse, accruals heavy -> M > -2.22
    assert r.score > -2.22, f"distressed M={r.score} should be > -2.22"
    assert r.label == "FAIL"


def test_altman_safe_vs_distress():
    healthy_z = altman_z(_healthy(), market_cap_usd=10000).score
    distressed_z = altman_z(_distressed(), market_cap_usd=500).score
    assert healthy_z is not None and distressed_z is not None
    assert healthy_z > distressed_z
    assert healthy_z > 2.6    # safe zone
    assert distressed_z < 1.8 # hard-gate fail


def test_hard_gate():
    pf_h = piotroski_f(_healthy())
    bm_h = beneish_m(_healthy())
    az_h = altman_z(_healthy(), market_cap_usd=10000)
    passed, reasons = hard_gate_verdict(pf_h, bm_h, az_h)
    assert passed, f"healthy failed gates: {reasons}"

    pf_d = piotroski_f(_distressed())
    bm_d = beneish_m(_distressed())
    az_d = altman_z(_distressed(), market_cap_usd=500)
    passed_d, reasons_d = hard_gate_verdict(pf_d, bm_d, az_d)
    assert not passed_d
    assert len(reasons_d) >= 1
