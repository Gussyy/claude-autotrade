from __future__ import annotations

"""Market regime classifier — used to select the agents' persona at run time.

Regime is derived from a market-index OHLCV (SPX / SET / CSI300) and classifies
into one of:
  bull_trending     — price > 200-EMA, ADX > 25, positive slope
  bear_trending     — price < 200-EMA, ADX > 25, negative slope
  high_vol_trending — ADX > 40 (strong trend, either direction), BB width elevated
  low_vol_choppy    — ADX < 20, BB width compressed
  choppy            — everything else

Each regime maps to a recommended persona in agents.base.
"""

from dataclasses import dataclass

import pandas as pd

from autotrade.analysis.technical import compute as compute_tech


@dataclass
class RegimeResult:
    regime: str
    persona: str
    adx: float | None
    bb_width: float | None
    trend: str         # "up" / "down" / "flat"
    price_vs_200ema: float | None
    description: str

    def to_dict(self) -> dict:
        return self.__dict__.copy()


_REGIME_TO_PERSONA = {
    "bull_trending":      "growth_momentum",
    "bear_trending":      "defensive_quality",
    "high_vol_trending":  "momentum_with_trailing_stops",
    "low_vol_choppy":     "mean_reversion",
    "choppy":             "balanced",
}


def classify(ohlcv: pd.DataFrame) -> RegimeResult:
    if ohlcv is None or ohlcv.empty:
        return RegimeResult(
            regime="unknown", persona="balanced",
            adx=None, bb_width=None, trend="flat",
            price_vs_200ema=None,
            description="No data; default to balanced persona.",
        )
    t = compute_tech(ohlcv)
    if t is None:
        return RegimeResult(
            regime="unknown", persona="balanced",
            adx=None, bb_width=None, trend="flat",
            price_vs_200ema=None,
            description="Unable to compute technicals; default to balanced.",
        )

    adx = t.adx14
    bbw = t.bb_width
    p_vs_200 = None
    trend = "flat"
    if t.sma200:
        p_vs_200 = t.last_close / t.sma200 - 1
        if p_vs_200 > 0.02:
            trend = "up"
        elif p_vs_200 < -0.02:
            trend = "down"

    high_vol = (bbw or 0) >= 0.12
    low_vol = (bbw or 0) <= 0.05

    if adx is not None and adx >= 40:
        regime = "high_vol_trending"
    elif adx is not None and adx >= 25 and trend == "up":
        regime = "bull_trending"
    elif adx is not None and adx >= 25 and trend == "down":
        regime = "bear_trending"
    elif (adx is None or adx < 20) and low_vol:
        regime = "low_vol_choppy"
    elif (adx or 0) < 20 and high_vol:
        regime = "high_vol_trending"
    else:
        regime = "choppy"

    return RegimeResult(
        regime=regime,
        persona=_REGIME_TO_PERSONA[regime],
        adx=adx,
        bb_width=bbw,
        trend=trend,
        price_vs_200ema=p_vs_200,
        description=(
            f"ADX={adx:.1f} " if adx is not None else "ADX=? "
        ) + (
            f"BBwidth={bbw:.3f} " if bbw is not None else "BBwidth=? "
        ) + (
            f"price {trend} vs 200EMA "
        ) + f"-> regime={regime}, persona={_REGIME_TO_PERSONA[regime]}",
    )
