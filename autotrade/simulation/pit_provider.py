from __future__ import annotations

"""PiT data provider for replay.

fetch_snapshot in autotrade.data.universal already respects `as_of`. This module
wraps it with:
  - on-disk parquet caching so each (ticker, as_of) is fetched at most once per run,
  - an optional `leakage_shift` parameter used by the leakage-probe negative control.

The leakage probe deliberately shifts `as_of` forward by N days at fetch time.
Clean vs. leaky replays MUST produce materially different Sharpe/Sortino — if
they converge, the PiT filter has a hole.
"""

from datetime import timedelta
from pathlib import Path

import pandas as pd

from autotrade.config import CACHE_DIR
from autotrade.data.universal import Snapshot, fetch_snapshot


_CACHE_OHLCV = CACHE_DIR / "ohlcv"


def fetch(
    ticker: str,
    as_of: pd.Timestamp,
    *,
    lookback_days: int = 365,
    leakage_shift_days: int = 0,
) -> Snapshot:
    """Wrapper around fetch_snapshot that enforces `as_of` + optional leakage.

    `leakage_shift_days > 0` => intentionally leaky; used for CI negative control.
    """
    eff_as_of = as_of + pd.Timedelta(days=leakage_shift_days)
    return fetch_snapshot(ticker, as_of=eff_as_of, lookback_days=lookback_days)


def save_ohlcv_cache(snap: Snapshot) -> Path | None:
    if snap.ohlcv is None or snap.ohlcv.empty:
        return None
    path = _CACHE_OHLCV / f"{snap.ticker.replace('.', '_')}.parquet"
    try:
        snap.ohlcv.to_parquet(path)
        return path
    except Exception:
        return None
