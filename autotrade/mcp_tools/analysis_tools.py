from __future__ import annotations

"""Analysis MCP tools: forensic scores, regime detection, hard-gate verdict."""

from autotrade.analysis.forensic import (
    altman_z as _altman_z,
    beneish_m as _beneish_m,
    hard_gate_verdict as _hard_gate,
    piotroski_f as _piotroski_f,
)
from autotrade.analysis.regime import classify as _classify_regime
from autotrade.data.universal import fetch_snapshot


def piotroski_f(ticker: str, as_of: str | None = None) -> dict:
    """Piotroski F-Score (0-9). PASS ≥7, WARN 5-6, FAIL <5."""
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=365 * 3)
    r = _piotroski_f(snap.fundamentals)
    return {"ok": True, "ticker": ticker, "as_of": snap.as_of.isoformat(), **r.to_dict()}


def beneish_m(ticker: str, as_of: str | None = None) -> dict:
    """Beneish M-Score. FAIL (likely manipulator) if M > -2.22."""
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=365 * 3)
    r = _beneish_m(snap.fundamentals)
    return {"ok": True, "ticker": ticker, "as_of": snap.as_of.isoformat(), **r.to_dict()}


def altman_z(ticker: str, market_cap_usd: float | None = None, as_of: str | None = None) -> dict:
    """Altman Z' (non-manufacturer). PASS >2.6, WARN 1.1-2.6, FAIL <1.1.

    Forensic gate treats <1.8 as hard fail.
    """
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=365 * 3)
    r = _altman_z(snap.fundamentals, market_cap_usd=market_cap_usd)
    return {"ok": True, "ticker": ticker, "as_of": snap.as_of.isoformat(), **r.to_dict()}


def forensic_gate(ticker: str, market_cap_usd: float | None = None, as_of: str | None = None) -> dict:
    """Run all 3 forensic checks + return hard-gate verdict (PASS / FAIL with reasons)."""
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=365 * 3)
    pf = _piotroski_f(snap.fundamentals)
    bm = _beneish_m(snap.fundamentals)
    az = _altman_z(snap.fundamentals, market_cap_usd=market_cap_usd)
    passed, reasons = _hard_gate(pf, bm, az)
    return {
        "ok": True,
        "ticker": ticker,
        "as_of": snap.as_of.isoformat(),
        "verdict": "PASS" if passed else "FAIL",
        "reasons": reasons,
        "piotroski": pf.to_dict(),
        "beneish": bm.to_dict(),
        "altman": az.to_dict(),
    }


def regime_detect(market_index: str = "^GSPC", lookback_days: int = 500,
                  as_of: str | None = None) -> dict:
    """Classify market regime from an index OHLCV series.

    Default is ^GSPC (S&P 500). Use ^SET.BK for Thai, 000300.SS for CSI300, ^HSI for HK.
    """
    snap = fetch_snapshot(market_index, as_of=as_of, lookback_days=lookback_days)
    r = _classify_regime(snap.ohlcv)
    return {
        "ok": True,
        "market_index": market_index,
        "as_of": snap.as_of.isoformat(),
        **r.to_dict(),
    }
