from __future__ import annotations

"""News watcher: sanitised news + high-impact keyword hits on held tickers."""

from autotrade.alerts.engine import emit
from autotrade.data.news_sanitiser import sanitise
from autotrade.mcp_tools.data_tools import news_search
from autotrade.portfolio.lots import open_positions


_HIGH_IMPACT_KEYWORDS = [
    "downgrade", "cut rating",
    "restatement", "restate",
    "resign", "step down", "departure",
    "lawsuit", "investigation", "sec inquiry",
    "guidance cut", "lower guidance", "miss",
    "bankruptcy", "chapter 11", "going concern",
    "fraud", "accounting irregularit", "material weakness",
    "probe", "regulatory action",
]


def _hits(headline: str) -> list[str]:
    h = headline.lower()
    return [k for k in _HIGH_IMPACT_KEYWORDS if k in h]


def sweep() -> dict:
    pos = open_positions()
    emitted = []
    for _, r in pos.iterrows():
        ticker = r["ticker"]
        items = news_search(ticker, lookback_days=3, limit=15).get("items", [])
        # items from news_search already sanitised, but use raw headline fields safely.
        for it in items:
            hits = _hits(it.get("headline", ""))
            if hits:
                emitted.append(emit(
                    "URGENT", "SELL", ticker,
                    {"action": "SELL",
                     "ticker": ticker,
                     "reason": f"thesis-break news: {', '.join(hits)}",
                     "why": [it.get("headline", ""),
                             f"source: {it.get('source')} (whitelisted={it.get('source_whitelisted')})"],
                     "conviction": 0.75,
                     "headline": it.get("headline"),
                     "url": it.get("url"),
                     "source": it.get("source")},
                    conviction=0.75,
                ))
                break  # one alert per ticker per sweep
    return {"ok": True, "checked": len(pos), "emitted": len(emitted)}
