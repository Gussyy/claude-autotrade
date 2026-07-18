from __future__ import annotations

"""Hidden-gem screener.

Filters a candidate universe through:
  1. Data availability (must have OHLCV + fundamentals)
  2. Forensic hard gates (Piotroski F >= 7, Beneish M <= -2.22, Altman Z >= 2)
  3. Magic Formula: EV/EBIT inverse (earnings yield) + ROIC
  4. Liquidity floor (per market)
  5. Not-in-freefall (price > 52w_low * 1.20)
  6. Bonus points: insider buying in last 90d

Returns a DataFrame ranked by composite_score descending.
"""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import yaml

from autotrade.analysis.forensic import altman_z, beneish_m, piotroski_f
from autotrade.analysis.technical import compute as tech_compute
from autotrade.config import CONFIG_DIR
from autotrade.data.universal import fetch_snapshot


_LIQUIDITY_FLOORS_USD_PER_DAY = {
    "US": 5_000_000,
    "TH": 500_000,
    "HK": 2_000_000,
    "CN": 5_000_000,
}


def load_universe(path: str | Path | None = None) -> dict[str, list[str]]:
    p = Path(path) if path else CONFIG_DIR / "screener_universe.yaml"
    if not p.exists():
        return {}
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return {k: list(v or []) for k, v in data.items()}


@dataclass
class ScreenResult:
    ticker: str
    market: str
    passed: bool
    reasons: list[str]
    components: dict


def _magic_formula(fund_row: pd.Series | None, market_cap_usd: float | None) -> dict:
    """Earnings yield (EBIT/EV) + ROIC proxy (EBIT/total_assets).

    If market_cap is missing we fall back to (EBIT / (total_assets - cash)) for EY.
    Both values are unit-free (0..1-ish); composite = EY + ROIC.
    """
    if fund_row is None:
        return {"earnings_yield": None, "roic_proxy": None, "magic_score": None}
    ebit = fund_row.get("ebit")
    ta = fund_row.get("total_assets")
    cash = fund_row.get("cash") or 0
    total_liab = fund_row.get("total_liabilities") or 0
    if ebit is None or ta is None or ta == 0:
        return {"earnings_yield": None, "roic_proxy": None, "magic_score": None}
    ev = (market_cap_usd or ta - cash) + total_liab - cash
    ey = ebit / ev if ev and ev != 0 else None
    roic = ebit / (ta - cash) if (ta - cash) > 0 else None
    score = None
    if ey is not None and roic is not None:
        score = ey + roic
    return {"earnings_yield": ey, "roic_proxy": roic, "magic_score": score}


def _insider_buys_net(items: list[dict]) -> int:
    net = 0
    for i in items or []:
        if i.get("transaction_type") == "BUY":
            net += abs(i.get("shares") or 0)
        elif i.get("transaction_type") == "SELL":
            net -= abs(i.get("shares") or 0)
    return net


def _avg_dollar_volume(ohlcv: pd.DataFrame, ccy_to_usd: float) -> float | None:
    if ohlcv is None or ohlcv.empty:
        return None
    recent = ohlcv.tail(30)
    if "volume" not in recent.columns or recent["volume"].sum() == 0:
        return None
    dv = (recent["close"] * recent["volume"]).mean()
    return float(dv * ccy_to_usd)


def screen_one(ticker: str, *, as_of: str | None = None) -> ScreenResult:
    from autotrade.portfolio.fx import rate_to_usd

    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=365 * 3)
    if snap.ohlcv is None or snap.ohlcv.empty:
        return ScreenResult(ticker, snap.market, False, ["no_ohlcv"], {})

    # Forensic
    pf = piotroski_f(snap.fundamentals)
    bm = beneish_m(snap.fundamentals)
    az = altman_z(snap.fundamentals)

    reasons: list[str] = []
    if pf.score is None or pf.score < 7:
        reasons.append(f"piotroski={pf.score}")
    if bm.score is not None and bm.score > -2.22:
        reasons.append(f"beneish={bm.score:.2f}")
    if az.score is not None and az.score < 2.0:
        reasons.append(f"altman={az.score:.2f}")

    # Liquidity floor
    # Guess currency from market mapping
    ccy_map = {"US": "USD", "TH": "THB", "HK": "HKD", "CN": "CNY"}
    ccy = ccy_map.get(snap.market, "USD")
    fx = rate_to_usd(ccy)
    dv_usd = _avg_dollar_volume(snap.ohlcv, fx)
    floor = _LIQUIDITY_FLOORS_USD_PER_DAY.get(snap.market, 2_000_000)
    if dv_usd is None or dv_usd < floor:
        reasons.append(f"liquidity_below_floor={dv_usd}")

    # Technical: not in freefall
    t = tech_compute(snap.ohlcv)
    pct_off_low = t.pct_off_low if t else None
    if pct_off_low is None or pct_off_low < 0.20:
        reasons.append(f"near_52w_low={pct_off_low}")

    # Magic Formula
    latest = snap.fundamentals.sort_values("period_end").iloc[-1] if not snap.fundamentals.empty else None
    mf = _magic_formula(latest, market_cap_usd=None)

    # Insider buys (US only in v1)
    ins_net = _insider_buys_net(snap.insider)

    components = {
        "piotroski": pf.score,
        "beneish": bm.score,
        "altman": az.score,
        "dollar_volume_usd": dv_usd,
        "pct_off_52w_low": pct_off_low,
        "earnings_yield": mf["earnings_yield"],
        "roic_proxy": mf["roic_proxy"],
        "magic_score": mf["magic_score"],
        "insider_net_shares_90d": ins_net,
        "last_close": float(snap.ohlcv["close"].iloc[-1]),
    }
    return ScreenResult(ticker, snap.market, len(reasons) == 0, reasons, components)


def run_screener(
    markets: list[str] | None = None,
    universe_path: str | None = None,
    max_workers: int = 5,
    top_n: int = 10,
) -> pd.DataFrame:
    universe = load_universe(universe_path)
    if markets:
        universe = {m: t for m, t in universe.items() if m in markets}
    all_tickers: list[tuple[str, str]] = []
    for m, tickers in universe.items():
        for t in tickers:
            all_tickers.append((m, t))

    if not all_tickers:
        return pd.DataFrame()

    results: list[ScreenResult] = []
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        for r in ex.map(lambda p: screen_one(p[1]), all_tickers):
            results.append(r)

    rows = []
    for r in results:
        row = {
            "ticker": r.ticker,
            "market": r.market,
            "passed": r.passed,
            "reasons": ";".join(r.reasons),
            **r.components,
        }
        # Composite score for ranking: magic_score + piotroski/9 + insider nudge.
        composite = 0.0
        if r.components.get("magic_score") is not None:
            composite += r.components["magic_score"]
        if r.components.get("piotroski") is not None:
            composite += r.components["piotroski"] / 9
        if r.components.get("insider_net_shares_90d"):
            composite += 0.1 if r.components["insider_net_shares_90d"] > 0 else -0.05
        row["composite_score"] = composite
        rows.append(row)

    df = pd.DataFrame(rows)
    if df.empty:
        return df
    # Passing tickers first, ranked by composite; failed after.
    df = df.sort_values(["passed", "composite_score"], ascending=[False, False])
    if top_n:
        return df.head(top_n)
    return df
