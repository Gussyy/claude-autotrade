from __future__ import annotations

"""Forensic accounting screens: Piotroski F, Beneish M, Altman Z.

These are *hard gates*. If Beneish M > -2.22, Altman Z < 1.8, or Piotroski F < 5,
the stock is auto-excluded from long recommendations regardless of what the LLM wants.

Each function is defensive — missing fields degrade the score gracefully rather
than crashing, and return a `missing` list so callers can report data gaps.
"""

from dataclasses import dataclass, field
from typing import Any

import pandas as pd


@dataclass
class ForensicResult:
    score: float | None
    label: str                                 # "PASS" / "WARN" / "FAIL" / "UNKNOWN"
    components: dict[str, Any] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)
    period_end: str | None = None

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "label": self.label,
            "components": self.components,
            "missing": self.missing,
            "period_end": self.period_end,
        }


def _annual_rows(fund: pd.DataFrame) -> pd.DataFrame:
    if fund is None or fund.empty:
        return fund
    if "period_kind" in fund.columns:
        df = fund[fund["period_kind"] == "annual"].copy()
        if df.empty:
            df = fund.copy()
    else:
        df = fund.copy()
    return df.sort_values("period_end").reset_index(drop=True)


def _last_two(df: pd.DataFrame) -> tuple[pd.Series, pd.Series] | None:
    if len(df) < 2:
        return None
    return df.iloc[-2], df.iloc[-1]


def _safe(row: pd.Series, name: str) -> float | None:
    if name not in row.index:
        return None
    v = row[name]
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    try:
        return float(v)
    except Exception:
        return None


def _div(a: float | None, b: float | None) -> float | None:
    if a is None or b is None or b == 0:
        return None
    return a / b


# ---------- Piotroski F-Score (0-9) ----------

def piotroski_f(fund: pd.DataFrame) -> ForensicResult:
    df = _annual_rows(fund)
    pair = _last_two(df)
    if pair is None:
        return ForensicResult(score=None, label="UNKNOWN",
                              missing=["need >=2 annual fundamentals rows"])
    prev, curr = pair
    missing: list[str] = []
    comp: dict[str, int | None] = {}

    ni = _safe(curr, "net_income")
    cfo = _safe(curr, "cfo")
    ta_curr = _safe(curr, "total_assets")
    ta_prev = _safe(prev, "total_assets")
    ni_prev = _safe(prev, "net_income")

    def score(key: str, val: bool | None) -> None:
        if val is None:
            missing.append(key)
            comp[key] = None
        else:
            comp[key] = int(bool(val))

    # Profitability
    score("NI_positive", ni > 0 if ni is not None else None)
    score("CFO_positive", cfo > 0 if cfo is not None else None)
    roa_curr = _div(ni, ta_curr)
    roa_prev = _div(ni_prev, ta_prev)
    score("ROA_improving", (roa_curr > roa_prev) if roa_curr is not None and roa_prev is not None else None)
    accruals = _div(cfo, ta_curr)
    score("CFO_over_NI_good_accruals",
          (accruals is not None and roa_curr is not None and accruals > roa_curr) if accruals is not None else None)

    # Leverage / Liquidity
    ltd_curr = _safe(curr, "long_term_debt")
    ltd_prev = _safe(prev, "long_term_debt")
    lev_curr = _div(ltd_curr, ta_curr)
    lev_prev = _div(ltd_prev, ta_prev)
    score("leverage_down", (lev_curr < lev_prev) if lev_curr is not None and lev_prev is not None else None)

    cr_curr = _div(_safe(curr, "current_assets"), _safe(curr, "current_liabilities"))
    cr_prev = _div(_safe(prev, "current_assets"), _safe(prev, "current_liabilities"))
    score("current_ratio_up", (cr_curr > cr_prev) if cr_curr is not None and cr_prev is not None else None)

    sh_curr = _safe(curr, "shares_outstanding")
    sh_prev = _safe(prev, "shares_outstanding")
    score("no_dilution", (sh_curr <= sh_prev) if sh_curr is not None and sh_prev is not None else None)

    # Operating efficiency
    gm_curr = _safe(curr, "gross_margin")
    gm_prev = _safe(prev, "gross_margin")
    score("gross_margin_up", (gm_curr >= gm_prev) if gm_curr is not None and gm_prev is not None else None)

    rev_curr = _safe(curr, "revenue")
    rev_prev = _safe(prev, "revenue")
    at_curr = _div(rev_curr, ta_curr)
    at_prev = _div(rev_prev, ta_prev)
    score("asset_turnover_up", (at_curr > at_prev) if at_curr is not None and at_prev is not None else None)

    # Sum known components (missing = 0, documented separately).
    pts = sum(v for v in comp.values() if v is not None)

    if pts >= 7:
        label = "PASS"
    elif pts >= 5:
        label = "WARN"
    else:
        label = "FAIL"

    return ForensicResult(
        score=float(pts),
        label=label,
        components=comp,
        missing=missing,
        period_end=str(curr.get("period_end", "")),
    )


# ---------- Beneish M-Score ----------
# M > -2.22 → likely earnings manipulator

_B_COEFS = {
    "dsri": 0.920, "gmi": 0.528, "aqi": 0.404, "sgi": 0.892,
    "depi": 0.115, "sgai": -0.172, "tata": 4.679, "lvgi": -0.327,
}


def beneish_m(fund: pd.DataFrame) -> ForensicResult:
    df = _annual_rows(fund)
    pair = _last_two(df)
    if pair is None:
        return ForensicResult(score=None, label="UNKNOWN",
                              missing=["need >=2 annual fundamentals rows"])
    prev, curr = pair
    missing: list[str] = []

    def need(row, name):
        v = _safe(row, name)
        if v is None:
            missing.append(f"{name}@{row.get('period_end','?')}")
        return v

    ar_t, sales_t = need(curr, "receivables"), need(curr, "revenue")
    ar_p, sales_p = need(prev, "receivables"), need(prev, "revenue")
    gp_t, gp_p = need(curr, "gross_profit"), need(prev, "gross_profit")
    ca_t, ca_p = need(curr, "current_assets"), need(prev, "current_assets")
    ppe_t, ppe_p = need(curr, "ppe"), need(prev, "ppe")
    ta_t, ta_p = need(curr, "total_assets"), need(prev, "total_assets")
    depr_t, depr_p = need(curr, "depreciation"), need(prev, "depreciation")
    sga_t, sga_p = need(curr, "sga"), need(prev, "sga")
    cl_t, cl_p = need(curr, "current_liabilities"), need(prev, "current_liabilities")
    ltd_t, ltd_p = need(curr, "long_term_debt"), need(prev, "long_term_debt")
    ni_t = need(curr, "net_income")
    cfo_t = need(curr, "cfo")

    def _try(fn):
        try:
            return fn()
        except Exception:
            return None

    dsri = _try(lambda: (ar_t / sales_t) / (ar_p / sales_p)) if all(v is not None and v != 0 for v in [ar_t, sales_t, ar_p, sales_p]) else None
    gm_t = _try(lambda: gp_t / sales_t) if gp_t is not None and sales_t else None
    gm_p = _try(lambda: gp_p / sales_p) if gp_p is not None and sales_p else None
    gmi = _try(lambda: gm_p / gm_t) if gm_p is not None and gm_t and gm_t != 0 else None
    aqi_t = _try(lambda: 1 - (ca_t + ppe_t) / ta_t) if None not in (ca_t, ppe_t, ta_t) and ta_t else None
    aqi_p = _try(lambda: 1 - (ca_p + ppe_p) / ta_p) if None not in (ca_p, ppe_p, ta_p) and ta_p else None
    aqi = _try(lambda: aqi_t / aqi_p) if aqi_p and aqi_p != 0 else None
    sgi = _try(lambda: sales_t / sales_p) if sales_p else None
    depi = _try(lambda: (depr_p / (depr_p + ppe_p)) / (depr_t / (depr_t + ppe_t))) if None not in (depr_t, depr_p, ppe_t, ppe_p) else None
    sgai = _try(lambda: (sga_t / sales_t) / (sga_p / sales_p)) if None not in (sga_t, sales_t, sga_p, sales_p) else None
    lvgi = _try(lambda: ((cl_t + ltd_t) / ta_t) / ((cl_p + ltd_p) / ta_p)) if None not in (cl_t, ltd_t, ta_t, cl_p, ltd_p, ta_p) else None
    tata = _try(lambda: (ni_t - cfo_t) / ta_t) if None not in (ni_t, cfo_t, ta_t) and ta_t else None

    comps = {"dsri": dsri, "gmi": gmi, "aqi": aqi, "sgi": sgi,
             "depi": depi, "sgai": sgai, "tata": tata, "lvgi": lvgi}

    if any(v is None for v in comps.values()):
        return ForensicResult(
            score=None, label="UNKNOWN",
            components=comps, missing=missing,
            period_end=str(curr.get("period_end", "")),
        )

    m = -4.84
    for name, val in comps.items():
        m += _B_COEFS[name] * val

    label = "FAIL" if m > -2.22 else ("WARN" if m > -2.5 else "PASS")

    return ForensicResult(
        score=float(m), label=label,
        components=comps, missing=missing,
        period_end=str(curr.get("period_end", "")),
    )


# ---------- Altman Z-Score (non-manufacturer Z') ----------
# Z' = 6.56*X1 + 3.26*X2 + 6.72*X3 + 1.05*X4
# Z' > 2.6 safe; 1.1 < Z' < 2.6 grey; < 1.1 distress.
# Retained earnings often unavailable; approximate X2 as (equity / total_assets) as a
# conservative proxy; flag in `missing` if used.

def altman_z(fund: pd.DataFrame, market_cap_usd: float | None = None) -> ForensicResult:
    df = _annual_rows(fund)
    if df is None or df.empty:
        return ForensicResult(score=None, label="UNKNOWN", missing=["no fundamentals"])
    curr = df.iloc[-1]
    missing: list[str] = []

    wc = None
    ca = _safe(curr, "current_assets"); cl = _safe(curr, "current_liabilities")
    if ca is not None and cl is not None:
        wc = ca - cl
    ta = _safe(curr, "total_assets")
    ebit = _safe(curr, "ebit")
    equity = _safe(curr, "equity")
    tot_liab = _safe(curr, "total_liabilities")

    if ta is None or ta == 0:
        return ForensicResult(score=None, label="UNKNOWN", missing=["total_assets"])

    x1 = wc / ta if wc is not None else None
    x2 = (equity / ta) if equity is not None else None
    if x2 is not None:
        missing.append("retained_earnings_proxied_by_equity")
    x3 = ebit / ta if ebit is not None else None
    mve = market_cap_usd
    x4 = (mve / tot_liab) if mve is not None and tot_liab else None

    comps = {"X1": x1, "X2": x2, "X3": x3, "X4": x4}
    have = {k: v for k, v in comps.items() if v is not None}
    if len(have) < 3:
        return ForensicResult(score=None, label="UNKNOWN",
                              components=comps, missing=missing + ["insufficient_x_variables"],
                              period_end=str(curr.get("period_end", "")))

    coefs = {"X1": 6.56, "X2": 3.26, "X3": 6.72, "X4": 1.05}
    z = sum(coefs[k] * v for k, v in have.items())

    label = "PASS" if z > 2.6 else ("WARN" if z > 1.1 else "FAIL")
    return ForensicResult(
        score=float(z), label=label,
        components=comps, missing=missing,
        period_end=str(curr.get("period_end", "")),
    )


def hard_gate_verdict(
    piotroski: ForensicResult,
    beneish: ForensicResult,
    altman: ForensicResult,
) -> tuple[bool, list[str]]:
    """Return (passed, reasons_if_failed).

    Fails if:
      - Piotroski F < 5 (score known)
      - Beneish M > -2.22 (score known)
      - Altman Z < 1.8 (score known)
    Missing scores do NOT fail; they're downgraded to WARN by the agent layer.
    """
    reasons = []
    if piotroski.score is not None and piotroski.score < 5:
        reasons.append(f"Piotroski F={piotroski.score:.0f} < 5")
    if beneish.score is not None and beneish.score > -2.22:
        reasons.append(f"Beneish M={beneish.score:.2f} > -2.22 (manipulation risk)")
    if altman.score is not None and altman.score < 1.8:
        reasons.append(f"Altman Z={altman.score:.2f} < 1.8 (distress)")
    return (len(reasons) == 0, reasons)
