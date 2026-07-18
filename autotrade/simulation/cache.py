from __future__ import annotations

"""Simulation-mode cache — NOT the LLM cache.

The LLM cache (autotrade.llm.client) already memoises by prompt hash, which
covers most replay re-runs. This module adds a ticker/as_of-level snapshot
cache so we only fetch data once per (ticker, date) across a replay run.
"""

from functools import lru_cache
from pathlib import Path

import pandas as pd

from autotrade.data.universal import Snapshot, fetch_snapshot


@lru_cache(maxsize=4096)
def cached_snapshot(ticker: str, as_of_iso: str, lookback_days: int = 400) -> Snapshot:
    return fetch_snapshot(ticker, as_of=as_of_iso, lookback_days=lookback_days)


def clear():
    cached_snapshot.cache_clear()
