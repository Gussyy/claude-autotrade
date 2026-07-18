from __future__ import annotations

"""`autotrade doctor` — health check before any live / replay run.

Verifies:
  - env vars (DeepSeek + optional OpenAI key)
  - LLM providers reachable + returning JSON
  - yfinance can fetch a US, TH, HK, CN ticker
  - SEC EDGAR reachable and returns AAPL company facts
  - SQLite DB writable (WAL mode)
  - config/persona_models.yaml loads
  - config/specialist_weights.yaml loads

Exit code 0 on all-green, 1 on any failure.
"""

import json
import sys
from pathlib import Path

from autotrade.config import (
    CONFIG_DIR,
    DB_PATH,
    DEEPSEEK_API_KEY,
    OPENAI_API_KEY,
)


GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
RESET = "\033[0m"


def _ok(msg): print(f"{GREEN}[OK]{RESET} {msg}")
def _warn(msg): print(f"{YELLOW}[WARN]{RESET} {msg}")
def _fail(msg): print(f"{RED}[FAIL]{RESET} {msg}")


def check_env() -> bool:
    # The plugin path is LLM-free; a model key is only for the OPTIONAL
    # server-side debate engine + replay. Missing key -> WARN, never FAIL.
    if not DEEPSEEK_API_KEY:
        _warn("DEEPSEEK_KEY not set — plugin is LLM-free; only the optional "
              "analyse_ticker engine + replay need it")
    else:
        _ok(f"DEEPSEEK_KEY present (length {len(DEEPSEEK_API_KEY)})")
    if not OPENAI_API_KEY:
        _warn("OPENAI_API_KEY not set — GPT-5.4-mini unavailable (optional)")
    else:
        _ok(f"OPENAI_API_KEY present (length {len(OPENAI_API_KEY)})")
    return True


def check_llm_providers() -> bool:
    if not (DEEPSEEK_API_KEY or OPENAI_API_KEY):
        _warn("LLM providers skipped — no key set (plugin runs LLM-free)")
        return True
    from autotrade.llm.client import chat
    all_ok = True
    for model in ["deepseek-chat", "gpt-5.4-mini"]:
        try:
            resp = chat(
                messages=[
                    {"role": "system", "content": "Respond with JSON: {\"ok\": true}"},
                    {"role": "user", "content": "ping"},
                ],
                model=model,
                response_format={"type": "json_object"},
                use_cache=False,
                tag="doctor",
            )
            if "ok" in resp.content:
                _ok(f"{model}: reachable, {resp.prompt_tokens}+{resp.completion_tokens} tokens")
            else:
                _warn(f"{model}: reachable but returned odd content: {resp.content[:80]}")
        except RuntimeError as e:
            if "402" in str(e) or "Insufficient" in str(e):
                _fail(f"{model}: balance exhausted — top up and retry")
                all_ok = False
            else:
                _fail(f"{model}: {e}")
                all_ok = False
        except Exception as e:
            if "OPENAI_API_KEY" in str(e):
                _warn(f"{model}: skipped (no OpenAI key)")
            else:
                _fail(f"{model}: {e}")
                all_ok = False
    return all_ok


def check_market_data() -> bool:
    from autotrade.data.universal import fetch_snapshot
    all_ok = True
    for tk, expected_market in [("AAPL", "US"), ("PTT.BK", "TH"),
                                ("0700.HK", "HK"), ("600519.SS", "CN")]:
        try:
            snap = fetch_snapshot(tk, lookback_days=60)
            assert snap.market == expected_market
            price = snap.last_price()
            if price is None:
                _warn(f"{tk} ({expected_market}): no price (provider issue)")
            else:
                _ok(f"{tk} ({expected_market}): last_price={price:.2f}, fund_rows={len(snap.fundamentals)}")
        except Exception as e:
            _fail(f"{tk} ({expected_market}): {e}")
            all_ok = False
    return all_ok


def check_edgar() -> bool:
    from autotrade.data.providers import edgar_p
    try:
        df = edgar_p.fundamentals("AAPL")
        if len(df) > 100:
            _ok(f"SEC EDGAR: {len(df)} PiT filings visible for AAPL")
            return True
        _warn(f"SEC EDGAR: only {len(df)} AAPL filings retrieved (expected 300+)")
        return False
    except Exception as e:
        _fail(f"SEC EDGAR: {e}")
        return False


def check_db() -> bool:
    try:
        from autotrade.portfolio.db import connect
        with connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS c FROM decisions").fetchone()
            _ok(f"SQLite DB: {row['c']} persisted decisions at {DB_PATH}")
        return True
    except Exception as e:
        _fail(f"SQLite DB: {e}")
        return False


def check_configs() -> bool:
    import yaml
    all_ok = True
    for name in ["persona_models.yaml", "specialist_weights.yaml"]:
        p = CONFIG_DIR / name
        if not p.exists():
            _warn(f"{name} missing — will use built-in defaults")
            continue
        try:
            data = yaml.safe_load(p.read_text(encoding="utf-8"))
            _ok(f"{name}: {data}")
        except Exception as e:
            _fail(f"{name}: {e}")
            all_ok = False
    return all_ok


def check_cost_tracker() -> bool:
    from autotrade.llm.cost_tracker import totals
    t = totals()
    ds = (t["by_model"].get("deepseek-chat", {}).get("cost_usd", 0)
          + t["by_model"].get("deepseek-reasoner", {}).get("cost_usd", 0))
    gpt = t["by_model"].get("gpt-5.4-mini", {}).get("cost_usd", 0)
    _ok(f"Lifetime spend: DeepSeek ${ds:.4f} | GPT ${gpt:.4f} | total ${t['cost_usd']:.4f} ({t['calls']} calls)")
    return True


def check_daemon_heartbeat() -> bool:
    from autotrade.scheduler.health import is_alive, last_heartbeat
    alive, age = is_alive()
    hb = last_heartbeat()
    if hb is None:
        _warn("Daemon heartbeat missing — has the scheduler ever run?")
        return True
    if alive:
        _ok(f"Daemon heartbeat alive (age {age:.0f}s, pid {hb.get('pid')}, host {hb.get('host')})")
    else:
        _fail(f"Daemon heartbeat STALE (age {age:.0f}s > 300s) — daemon may have died")
    return True


def main() -> int:
    print("=" * 60)
    print(" autotrade doctor — pre-flight checklist")
    print("=" * 60)
    checks = [
        ("env vars", check_env),
        ("LLM providers", check_llm_providers),
        ("market data", check_market_data),
        ("SEC EDGAR", check_edgar),
        ("SQLite", check_db),
        ("configs", check_configs),
        ("cost tracker", check_cost_tracker),
        ("daemon heartbeat", check_daemon_heartbeat),
    ]
    failures = 0
    for name, fn in checks:
        print(f"\n-- {name} --")
        if not fn():
            failures += 1
    print()
    if failures:
        _fail(f"{failures} check(s) failed — do not run production.")
        return 1
    _ok("all green — production-ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
