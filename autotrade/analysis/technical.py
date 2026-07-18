from __future__ import annotations

"""Technical indicator wrappers. Uses pandas-ta. Keep dependencies thin and
make the same function work for any normalised OHLCV DataFrame.
"""

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

try:
    import pandas_ta as ta
    _PTA_AVAILABLE = True
except Exception:
    ta = None  # type: ignore[assignment]
    _PTA_AVAILABLE = False


@dataclass
class TechSnapshot:
    last_close: float
    sma20: float | None
    sma50: float | None
    sma200: float | None
    ema12: float | None
    ema26: float | None
    rsi14: float | None
    macd: float | None
    macd_signal: float | None
    macd_hist: float | None
    adx14: float | None
    atr14: float | None
    bb_upper: float | None
    bb_lower: float | None
    bb_width: float | None
    vwap: float | None
    momentum_6m: float | None
    high_52w: float | None
    low_52w: float | None
    pct_off_high: float | None
    pct_off_low: float | None

    def to_dict(self) -> dict[str, Any]:
        return self.__dict__.copy()


def _last(s: pd.Series | None) -> float | None:
    if s is None or len(s) == 0:
        return None
    v = s.iloc[-1]
    if pd.isna(v):
        return None
    return float(v)


def _sma(close: pd.Series, n: int) -> pd.Series | None:
    if len(close) < n:
        return None
    return close.rolling(n).mean()


def _ema(close: pd.Series, n: int) -> pd.Series | None:
    if len(close) < n:
        return None
    return close.ewm(span=n, adjust=False).mean()


def _rsi(close: pd.Series, n: int = 14) -> pd.Series | None:
    if len(close) < n + 1:
        return None
    delta = close.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    ag = gain.ewm(alpha=1 / n, adjust=False).mean()
    al = loss.ewm(alpha=1 / n, adjust=False).mean()
    rs = ag / al.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def _macd(close: pd.Series) -> tuple[pd.Series | None, pd.Series | None, pd.Series | None]:
    if len(close) < 26:
        return None, None, None
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd_line = ema12 - ema26
    signal = macd_line.ewm(span=9, adjust=False).mean()
    hist = macd_line - signal
    return macd_line, signal, hist


def _atr(high: pd.Series, low: pd.Series, close: pd.Series, n: int = 14) -> pd.Series | None:
    if len(close) < n + 1:
        return None
    prev_close = close.shift(1)
    tr = pd.concat([
        (high - low).abs(),
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def _adx(high: pd.Series, low: pd.Series, close: pd.Series, n: int = 14) -> pd.Series | None:
    if len(close) < 2 * n:
        return None
    up = high.diff()
    dn = -low.diff()
    plus_dm = np.where((up > dn) & (up > 0), up, 0.0)
    minus_dm = np.where((dn > up) & (dn > 0), dn, 0.0)
    atr = _atr(high, low, close, n)
    if atr is None:
        return None
    plus_di = 100 * pd.Series(plus_dm, index=close.index).ewm(alpha=1 / n, adjust=False).mean() / atr
    minus_di = 100 * pd.Series(minus_dm, index=close.index).ewm(alpha=1 / n, adjust=False).mean() / atr
    dx = (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan) * 100
    return dx.ewm(alpha=1 / n, adjust=False).mean()


def _bollinger(close: pd.Series, n: int = 20, k: float = 2.0):
    if len(close) < n:
        return None, None, None
    mid = close.rolling(n).mean()
    sd = close.rolling(n).std()
    upper = mid + k * sd
    lower = mid - k * sd
    width = (upper - lower) / mid
    return upper, lower, width


def _vwap(ohlcv: pd.DataFrame) -> pd.Series | None:
    if "volume" not in ohlcv.columns or ohlcv["volume"].sum() == 0:
        return None
    typical = (ohlcv["high"] + ohlcv["low"] + ohlcv["close"]) / 3
    cum_tpv = (typical * ohlcv["volume"]).cumsum()
    cum_v = ohlcv["volume"].cumsum()
    return cum_tpv / cum_v.replace(0, np.nan)


def compute(ohlcv: pd.DataFrame) -> TechSnapshot | None:
    if ohlcv is None or ohlcv.empty:
        return None
    required = {"open", "high", "low", "close", "volume"}
    if not required.issubset(ohlcv.columns):
        return None

    close = ohlcv["close"].astype(float)
    high = ohlcv["high"].astype(float)
    low = ohlcv["low"].astype(float)

    macd_line, macd_sig, macd_hist = _macd(close)
    bb_up, bb_lo, bb_w = _bollinger(close)
    adx = _adx(high, low, close)
    atr = _atr(high, low, close)
    vwap = _vwap(ohlcv)

    # Momentum / 52-week features
    recent = close.tail(252) if len(close) >= 252 else close
    high_52w = float(recent.max())
    low_52w = float(recent.min())
    last_close = float(close.iloc[-1])
    mom_6m = None
    if len(close) >= 126:
        mom_6m = float(close.iloc[-1] / close.iloc[-126] - 1)

    return TechSnapshot(
        last_close=last_close,
        sma20=_last(_sma(close, 20)),
        sma50=_last(_sma(close, 50)),
        sma200=_last(_sma(close, 200)),
        ema12=_last(_ema(close, 12)),
        ema26=_last(_ema(close, 26)),
        rsi14=_last(_rsi(close, 14)),
        macd=_last(macd_line),
        macd_signal=_last(macd_sig),
        macd_hist=_last(macd_hist),
        adx14=_last(adx),
        atr14=_last(atr),
        bb_upper=_last(bb_up),
        bb_lower=_last(bb_lo),
        bb_width=_last(bb_w),
        vwap=_last(vwap),
        momentum_6m=mom_6m,
        high_52w=high_52w,
        low_52w=low_52w,
        pct_off_high=(last_close / high_52w - 1) if high_52w else None,
        pct_off_low=(last_close / low_52w - 1) if low_52w else None,
    )
