from __future__ import annotations

"""Lightweight DeepSeek cost tracker. Every chat() call logs its tokens and
estimated $ spend to a JSONL file. Lets us show exactly what each experiment
cost — critical for the report.

Pricing table (DeepSeek 2026, USD per 1M tokens):
  deepseek-chat:     input cache miss  $0.28, cache hit $0.028, output $0.42
  deepseek-reasoner: input cache miss  $0.55, cache hit $0.14,  output $2.19

A call is counted as cache-hit if `cached=True` on the LLMResponse (our local
disk cache, zero spend). Otherwise we charge the miss rate. (DeepSeek's server-
side prompt caching gives hits a 10% rate on their side, but we don't have
per-call visibility into server-cache hits — conservative assumption: miss.)
"""

import json
import threading
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from autotrade.config import DATA_DIR

_LOG_PATH = DATA_DIR / "llm_spend.jsonl"
_LOCK = threading.Lock()


_PRICING = {
    "deepseek-chat": {
        "input_miss_per_m": 0.28,
        "input_hit_per_m":  0.028,
        "output_per_m":     0.42,
    },
    "deepseek-reasoner": {
        "input_miss_per_m": 0.55,
        "input_hit_per_m":  0.14,
        "output_per_m":     2.19,
    },
    # GPT-5.4-mini (OpenAI 2026) approximate pricing — update when official numbers confirmed.
    # thinking-low typically adds ~30-40% extra output tokens on top of the below rates.
    "gpt-5.4-mini": {
        "input_miss_per_m": 0.15,
        "input_hit_per_m":  0.075,   # 50% cache discount on OpenAI
        "output_per_m":     0.60,
    },
    "gpt-4o-mini": {                  # fallback if the above name isn't accepted
        "input_miss_per_m": 0.15,
        "input_hit_per_m":  0.075,
        "output_per_m":     0.60,
    },
}


def _resolve_pricing(model: str) -> dict:
    if model in _PRICING:
        return _PRICING[model]
    ml = (model or "").lower()
    # Best-match heuristic
    if ml.startswith("gpt-5.4") or ml.startswith("gpt-4.1") or "mini" in ml:
        return _PRICING["gpt-5.4-mini"]
    if ml.startswith("deepseek-reason"):
        return _PRICING["deepseek-reasoner"]
    return _PRICING["deepseek-chat"]


@dataclass
class CallLog:
    ts: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    cached: bool       # our local disk cache
    cost_usd: float
    tag: str | None = None   # optional label e.g. "fundamental", "sentiment_article"


def _price(model: str, prompt_tokens: int, completion_tokens: int, cached: bool) -> float:
    p = _resolve_pricing(model)
    if cached:
        # Local cache hit = $0 spend (response was on disk).
        return 0.0
    return (
        prompt_tokens * p["input_miss_per_m"] / 1_000_000
        + completion_tokens * p["output_per_m"] / 1_000_000
    )


def log(model: str, prompt_tokens: int, completion_tokens: int,
        cached: bool, tag: str | None = None) -> None:
    cost = _price(model, prompt_tokens, completion_tokens, cached)
    entry = CallLog(
        ts=datetime.now(timezone.utc).isoformat(),
        model=model,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        cached=cached,
        cost_usd=cost,
        tag=tag,
    )
    with _LOCK:
        with open(_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(entry)) + "\n")


def totals(since_iso: str | None = None) -> dict[str, Any]:
    if not _LOG_PATH.exists():
        return {"calls": 0, "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0}
    calls = tokens_in = tokens_out = 0
    cost = 0.0
    by_model: dict[str, dict] = {}
    by_tag: dict[str, dict] = {}
    with open(_LOG_PATH, "r", encoding="utf-8") as f:
        for line in f:
            try:
                e = json.loads(line)
            except Exception:
                continue
            # Skip checkpoint marker lines (no prompt_tokens field)
            if "prompt_tokens" not in e:
                continue
            if since_iso and e["ts"] < since_iso:
                continue
            calls += 1
            tokens_in += e["prompt_tokens"]
            tokens_out += e["completion_tokens"]
            cost += e["cost_usd"]
            m = by_model.setdefault(e["model"], {"calls": 0, "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0})
            m["calls"] += 1
            m["tokens_in"] += e["prompt_tokens"]
            m["tokens_out"] += e["completion_tokens"]
            m["cost_usd"] += e["cost_usd"]
            if e.get("tag"):
                t = by_tag.setdefault(e["tag"], {"calls": 0, "cost_usd": 0.0})
                t["calls"] += 1
                t["cost_usd"] += e["cost_usd"]
    return {
        "calls": calls,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "cost_usd": round(cost, 4),
        "by_model": {k: {**v, "cost_usd": round(v["cost_usd"], 4)} for k, v in by_model.items()},
        "by_tag": {k: {**v, "cost_usd": round(v["cost_usd"], 4)} for k, v in by_tag.items()},
    }


def mark_checkpoint(name: str) -> str:
    """Write a marker line so we can compute cost between checkpoints."""
    now = datetime.now(timezone.utc).isoformat()
    with _LOCK:
        with open(_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps({"checkpoint": name, "ts": now}) + "\n")
    return now
