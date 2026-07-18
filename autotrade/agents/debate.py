from __future__ import annotations

"""Debate loop — the heart of the recommendation system.

Order of operations (matches plan's Architecture ยง Debate loop):

  1. Regime detect -> choose persona character
  2. Data fetch (parallel via ThreadPoolExecutor)
  3. Forensic hard-gates (auto REJECT if any fail)
  4. Four specialists in parallel; each produces a SpecialistVerdict
  5. Risk Manager aggregate
  6. Three-source confluence check
  7. Ensemble disagreement check (if conviction high)
  8. PortfolioManager synthesises final decision
  9. Journal entry written
  10. (Alert dispatch is handled by caller in live mode)
"""

import json
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path

import yaml

# Persona classes (and their LLM client) are imported LAZILY inside the
# functions that run the automated debate — so `import autotrade.agents.debate`
# (and therefore gather_evidence + the whole MCP server) needs NO external LLM
# key. The plugin path is LLM-free; only the opt-in run_debate engine touches
# these. SpecialistVerdict is used only in type hints (`from __future__` makes
# them lazy strings), so it does not need a runtime import here.
from autotrade.analysis.forensic import (
    altman_z,
    beneish_m,
    hard_gate_verdict,
    piotroski_f,
)
from autotrade.analysis.regime import classify as classify_regime
from autotrade.config import (
    CONFIG_DIR,
    DEEPSEEK_MODEL_CHAT,
    DEEPSEEK_MODEL_REASONER,
    HORIZONS,
    normalise_horizon,
)
from autotrade.data.news_sanitiser import sanitise
from autotrade.data.universal import fetch_snapshot
from autotrade.portfolio.db import connect
from autotrade.portfolio.heat import portfolio_heat as _heat_snapshot

_INDEX_BY_MARKET = {
    "US": "^GSPC",
    "TH": "^SET.BK",
    "HK": "^HSI",
    "CN": "000300.SS",
    "JP": "^N225",
}

_DEFAULT_WEIGHTS = {
    "Fundamental": 1.0,
    "Technical": 1.0,
    "Sentiment": 0.7,
    "RiskManager": 1.5,  # veto power is leveraged
}


def load_weights() -> dict[str, float]:
    p = CONFIG_DIR / "specialist_weights.yaml"
    if not p.exists():
        return _DEFAULT_WEIGHTS.copy()
    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data:
            return {str(k): float(v) for k, v in data.items()}
    except Exception:
        pass
    return _DEFAULT_WEIGHTS.copy()


@dataclass
class DebateResult:
    decision_id: str
    ticker: str
    market: str
    as_of: str
    regime: dict
    hard_gate: dict
    specialists: list[dict] = field(default_factory=list)
    confluence: dict = field(default_factory=dict)
    ensemble_check: dict | None = None
    pm: dict | None = None
    action: str = "HOLD"
    conviction: float = 0.0
    weights_version: str = "v0_default"
    rejected: bool = False
    reject_reasons: list[str] = field(default_factory=list)
    horizon: str = "medium"
    holding_period_days: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def _build_tool_bundle(ticker: str, as_of: str | None,
                       hcfg: dict | None = None) -> tuple[dict, object, dict]:
    """Fetch a single Snapshot (lookback per horizon; 400d default) and derive
    all tool payloads from it in-memory.

    Previously this called 6 MCP-tool wrappers, each of which did its own
    fetch_snapshot — 6-9 network round-trips per decision. A replay of 130
    decisions was therefore 800-1200 round-trips. One call per decision now.
    """
    from autotrade.analysis.forensic import (
        altman_z,
        beneish_m,
        hard_gate_verdict,
        piotroski_f,
    )
    from autotrade.analysis.technical import compute as tech_compute
    from autotrade.data.news_sanitiser import sanitise

    from autotrade.config import is_thai_dr, dr_underlying

    if hcfg is None:
        hcfg = HORIZONS["medium"]
    snap = fetch_snapshot(ticker, as_of=as_of, lookback_days=hcfg["lookback_days"])

    # Thai DR: price/technicals stay on the DR (traded in THB), but a DR has no
    # financials of its own — pull fundamentals/news/insider (and therefore the
    # forensic hard-gate) from the UNDERLYING so the DR does not false-REJECT.
    dr_info = dr_underlying(ticker) if is_thai_dr(ticker) else None
    if dr_info:
        try:
            u = fetch_snapshot(dr_info["underlying"], as_of=as_of,
                               lookback_days=hcfg["lookback_days"])
            snap.fundamentals = u.fundamentals
            snap.news = u.news
            snap.insider = u.insider
        except Exception:
            dr_info = {**dr_info, "underlying_fetch_error": True}

    # --- tc_price: slice last 60 bars ---
    price_rows = []
    if snap.ohlcv is not None and not snap.ohlcv.empty:
        tail = snap.ohlcv.tail(60)
        for idx, row in tail.iterrows():
            price_rows.append({
                "date": idx.date().isoformat(),
                "open": float(row["open"]), "high": float(row["high"]),
                "low": float(row["low"]), "close": float(row["close"]),
                "volume": float(row.get("volume", 0)),
            })
    tc_price = {
        "ok": not snap.ohlcv.empty if snap.ohlcv is not None else False,
        "ticker": ticker, "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "rows": len(snap.ohlcv) if snap.ohlcv is not None else 0,
        "last_close": snap.last_price(),
        "recent": price_rows,
    }

    # --- tc_fundamentals: last 6 periods ---
    fund_rows = []
    if snap.fundamentals is not None and not snap.fundamentals.empty:
        for _, r in snap.fundamentals.sort_values("as_of").tail(6).iterrows():
            row = {}
            for k, v in r.items():
                if v is None or isinstance(v, (int, float, bool, str)):
                    row[k] = v
                else:
                    row[k] = str(v)
            fund_rows.append(row)
    tc_fundamentals = {
        "ok": bool(fund_rows),
        "ticker": ticker, "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "rows": fund_rows,
        "total_periods": len(snap.fundamentals) if snap.fundamentals is not None else 0,
    }

    # --- tc_technicals ---
    t = tech_compute(snap.ohlcv)
    tc_technicals = {
        "ok": t is not None,
        "ticker": ticker, "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "indicators": t.to_dict() if t is not None else {},
    }

    # --- tc_news: sanitise; sentiment scoring deferred to after forensic check ---
    sanitised_news = sanitise(snap.news)[:8]  # 15 -> 8 to reduce sentiment cost
    news_items_for_prompt = [
        {
            "headline": s.headline,
            "source": s.source,
            "url": s.url,
            "published_at": s.published_at.isoformat() if hasattr(s.published_at, "isoformat") else str(s.published_at),
            "source_whitelisted": s.source_whitelisted,
            "neutralised_tokens": s.neutralised_tokens,
            "summary": s.summary,
        } for s in sanitised_news
    ]
    tc_news = {
        "ok": True,
        "ticker": ticker, "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "count": len(sanitised_news),
        "items": news_items_for_prompt,
        # aggregate_sentiment is populated LATER, only if forensic passes.
        "aggregate_sentiment": None,
    }

    # --- tc_insider ---
    tc_insider = {
        "ok": True,
        "ticker": ticker, "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "count": len(snap.insider),
        "items": [
            {
                "filer_name": i.get("filer_name"),
                "filer_role": i.get("filer_role"),
                "transaction_type": i.get("transaction_type"),
                "shares": i.get("shares"),
                "price": i.get("price"),
                "filing_date": str(i.get("filing_date")),
                "transaction_date": str(i.get("transaction_date")),
            } for i in snap.insider
        ],
    }

    # --- tc_forensic ---
    pf = piotroski_f(snap.fundamentals)
    bm = beneish_m(snap.fundamentals)
    az = altman_z(snap.fundamentals)
    passed, reasons = hard_gate_verdict(pf, bm, az)
    tc_forensic = {
        "ok": True,
        "ticker": ticker,
        "as_of": snap.as_of.isoformat(),
        "verdict": "PASS" if passed else "FAIL",
        "reasons": reasons,
        "piotroski": pf.to_dict(),
        "beneish": bm.to_dict(),
        "altman": az.to_dict(),
    }
    if dr_info:
        # Forensic ran on the underlying, not the DR wrapper — label it so.
        tc_forensic["via_underlying"] = dr_info["underlying"]

    # --- tc_relative_strength: ticker return vs market index return ---
    tc_relative = _relative_strength(ticker, snap, as_of)

    # --- tc_tradingview: TradingView's own aggregated recommendation (independent
    # of our local pandas-ta indicators). If available, lets Technical Analyst
    # flag true confluence when TV agrees with local indicators. Degrades to
    # ok=False cleanly when TV rejects the symbol. ---
    from autotrade.data.providers import tradingview_p
    _tv_primary, _tv_higher_iv = hcfg["tv_intervals"]
    tc_tradingview = tradingview_p.summary(ticker, interval=_tv_primary)
    # Multi-timeframe enrichment: add the higher-timeframe recommendation + an
    # alignment verdict (intervals come from the horizon mode; e.g. daily+weekly
    # for short/medium, weekly+monthly for long). Aligned timeframes are where
    # this system has measured edge, so the Technical Analyst should weight
    # aligned setups higher. Any failure is swallowed so a TV higher-timeframe
    # miss never breaks a debate.
    try:
        _tv_higher = tradingview_p.summary(ticker, interval=_tv_higher_iv)
        _higher_rec = _tv_higher.get("recommendation") if _tv_higher.get("ok") else None
        tc_tradingview["intervals"] = [_tv_primary, _tv_higher_iv]
        tc_tradingview["higher_tf_recommendation"] = _higher_rec
        tc_tradingview["multi_timeframe"] = tradingview_p.blend_recommendations(
            [tc_tradingview.get("recommendation"), _higher_rec]
        )
    except Exception:
        pass

    # --- tc_world_context: macro / cross-asset / news brief. Cached 4h so this
    # is near-free for all debates in a session. Gives every persona awareness
    # of regime (risk_on / risk_off / crisis), key themes, sector tilts, FX. ---
    from autotrade.data.world_brief import get_world_brief
    try:
        tc_world = get_world_brief()
    except Exception as e:
        tc_world = {"ok": False, "error": str(e)}

    bundle = {
        "tc_price": tc_price,
        "tc_fundamentals": tc_fundamentals,
        "tc_technicals": tc_technicals,
        "tc_news": tc_news,
        "tc_insider": tc_insider,
        "tc_forensic": tc_forensic,
        "tc_relative_strength": tc_relative,
        "tc_tradingview": tc_tradingview,
        "tc_world_context": tc_world,
        "tc_horizon": {
            "ok": True,
            "horizon": hcfg.get("name", "medium"),
            "holding_days": hcfg["holding_days"],
            "label": hcfg["label"],
        },
    }
    if dr_info:
        bundle["tc_dr"] = {
            "ok": True,
            "is_dr": True,
            "underlying": dr_info["underlying"],
            "underlying_currency": dr_info.get("underlying_currency"),
            "note": ("Thai DR: price/technicals are the DR (THB); fundamentals + "
                     "forensic are the underlying. Carries FX (vs THB) and "
                     "premium/discount-to-NAV tracking risk on top of the underlying."),
        }
    return bundle, snap, tc_forensic


def _relative_strength(ticker: str, snap, as_of: str | None) -> dict:
    """Compare ticker's recent return to its market index. Added in response to
    the Jan-Feb 2024 AAPL backtest where specialists kept recommending BUY as
    AAPL rolled over within a broadly bullish SPX — no ticker-vs-market lens.
    """
    import pandas as pd

    idx_ticker = _INDEX_BY_MARKET.get(snap.market, "^GSPC")
    try:
        idx_snap = fetch_snapshot(idx_ticker, as_of=as_of, lookback_days=60)
    except Exception:
        return {"ok": False, "error": "index fetch failed"}

    def _return(df, n_days: int):
        if df is None or df.empty or len(df) < 2:
            return None
        tail = df.tail(min(n_days, len(df)))
        if len(tail) < 2:
            return None
        return float(tail["close"].iloc[-1] / tail["close"].iloc[0] - 1)

    ticker_30d = _return(snap.ohlcv, 30)
    index_30d = _return(idx_snap.ohlcv, 30)
    ticker_60d = _return(snap.ohlcv, 60)
    index_60d = _return(idx_snap.ohlcv, 60)

    rs_30d = (ticker_30d - index_30d) if (ticker_30d is not None and index_30d is not None) else None
    rs_60d = (ticker_60d - index_60d) if (ticker_60d is not None and index_60d is not None) else None

    # Flag if ticker is underperforming its market by >=5% in either window.
    weak = (rs_30d is not None and rs_30d <= -0.05) or (rs_60d is not None and rs_60d <= -0.05)

    return {
        "ok": True,
        "ticker": ticker,
        "index": idx_ticker,
        "ticker_return_30d": ticker_30d,
        "index_return_30d": index_30d,
        "ticker_return_60d": ticker_60d,
        "index_return_60d": index_60d,
        "relative_strength_30d": rs_30d,
        "relative_strength_60d": rs_60d,
        "relative_weakness_flag": weak,
    }


def _specialists_parallel(ticker: str, bundle: dict, extras: dict) -> list:
    from autotrade.agents.fundamental import FundamentalAnalyst
    from autotrade.agents.risk_manager import RiskManager
    from autotrade.agents.sentiment import SentimentAnalyst
    from autotrade.agents.technical import TechnicalAnalyst
    roles = [
        (FundamentalAnalyst, {}),
        (TechnicalAnalyst, {"regime": extras.get("regime")}),
        (SentimentAnalyst, {}),
        (RiskManager, {
            "portfolio_heat": extras.get("portfolio_heat"),
            "regime": extras.get("regime"),
        }),
    ]
    verdicts: list = []

    def call_one(pair):
        PersonaCls, role_extras = pair
        p = PersonaCls(ticker=ticker, tool_bundle=bundle, extras=role_extras)
        return p.run()

    with ThreadPoolExecutor(max_workers=len(roles)) as ex:
        for v in ex.map(call_one, roles):
            verdicts.append(v)
    return verdicts


def _confluence(verdicts: list[SpecialistVerdict]) -> dict:
    """Confluence rule, v2:
       confluence_met = (agree_count >= 2) AND (against_count == 0)

    Where agree_count = max(n_bull, n_bear) and against_count = min(n_bull, n_bear).
    Neutrals (|signal| <= 0.15) don't count for OR against.

    This replaces the old 3/4 strict rule which froze Thai flow because Sentiment
    (thin news pipeline) and Risk Manager (often neutral-on-clean-portfolio)
    both emit neutral, making 3/4 directional agreement unreachable.

    Now: 2 committed agreements with zero dissent = confluence.
    """
    signs = [1 if v.signal > 0.15 else -1 if v.signal < -0.15 else 0 for v in verdicts]
    per_sign = {v.name: s for v, s in zip(verdicts, signs)}
    n_bull = sum(1 for s in signs if s == 1)
    n_bear = sum(1 for s in signs if s == -1)
    n_neutral = sum(1 for s in signs if s == 0)
    if n_bull > n_bear:
        dom_sign = 1
    elif n_bear > n_bull:
        dom_sign = -1
    else:
        dom_sign = 0
    agree_count = max(n_bull, n_bear)
    against_count = min(n_bull, n_bear)
    return {
        "per_specialist_sign": per_sign,
        "dominant_sign": dom_sign,
        "agree_count": agree_count,
        "against_count": against_count,
        "neutral_count": n_neutral,
        "confluence_met": agree_count >= 2 and against_count == 0 and dom_sign != 0,
    }


def _weighted(verdicts: list[SpecialistVerdict], weights: dict) -> float:
    num, den = 0.0, 0.0
    for v in verdicts:
        w = weights.get(v.name, 1.0) * v.confidence
        num += v.signal * w
        den += w
    return num / den if den > 0 else 0.0


def _reasoner_check(ticker: str, bundle: dict) -> tuple[float, dict]:
    """Call deepseek-reasoner as a tie-breaker. Returns (signal, raw_response_dict)."""
    from autotrade.agents.portfolio_manager import PortfolioManager
    pm = PortfolioManager(ticker=ticker, tool_bundle=bundle, model=DEEPSEEK_MODEL_REASONER,
                          temperature=0.0)
    v = pm.run()
    return v.signal, v.to_dict()


def gather_evidence(ticker: str, *, as_of: str | None = None,
                    horizon: str | None = None) -> dict:
    """Deterministic evidence bundle — NO external LLM call.

    This is the Claude-native path: the MCP host (Claude Code) calls this to get
    every tool payload (price / fundamentals / technicals / news / insider /
    forensic hard-gate / relative-strength / TradingView multi-timeframe /
    world-context / horizon) plus the market regime, then runs the specialist
    debate + verdict ITSELF using the bundled skills. No DeepSeek/OpenAI key
    required. (The server-side `run_debate` remains as an optional automated
    engine for hosts that have those keys configured.)
    """
    h = normalise_horizon(horizon)
    hcfg = {**HORIZONS[h], "name": h}
    bundle, snap, forensic = _build_tool_bundle(ticker, as_of, hcfg)
    idx = _INDEX_BY_MARKET.get(snap.market, "^GSPC")
    try:
        idx_snap = fetch_snapshot(idx, as_of=as_of, lookback_days=500)
        regime = classify_regime(idx_snap.ohlcv).to_dict()
    except Exception as e:
        regime = {"ok": False, "error": str(e)}
    bundle["tc_regime"] = {"ok": True, **regime}
    return {
        "ok": True,
        "ticker": ticker,
        "market": snap.market,
        "as_of": snap.as_of.isoformat(),
        "horizon": h,
        "regime": regime,
        "hard_gate": forensic["verdict"],
        "hard_gate_reasons": forensic.get("reasons", []),
        "evidence": bundle,
    }


def run_debate(ticker: str, *, as_of: str | None = None,
               horizon: str | None = None) -> DebateResult:
    decision_id = "dec_" + uuid.uuid4().hex[:12]
    h = normalise_horizon(horizon)
    hcfg = {**HORIZONS[h], "name": h}
    bundle, snap, forensic = _build_tool_bundle(ticker, as_of, hcfg)
    market = snap.market

    # Regime (from market index)
    idx = _INDEX_BY_MARKET.get(market, "^GSPC")
    idx_snap = fetch_snapshot(idx, as_of=as_of, lookback_days=500)
    regime = classify_regime(idx_snap.ohlcv).to_dict()

    hard_gate_ok = forensic["verdict"] == "PASS"
    if not hard_gate_ok:
        return DebateResult(
            decision_id=decision_id,
            ticker=ticker, market=market,
            as_of=snap.as_of.isoformat(),
            regime=regime, hard_gate=forensic,
            action="REJECT", conviction=0.0,
            rejected=True, reject_reasons=forensic.get("reasons", []),
            horizon=h,
        )

    # Cost optimization: score sentiment ONLY if forensic passed.
    # This saves ~40% of sentiment LLM calls (forensic REJECTs are ~40% of decisions).
    from autotrade.data.sentiment_scorer import score_batch as _score_batch
    if bundle["tc_news"].get("aggregate_sentiment") is None and bundle["tc_news"].get("items"):
        bundle["tc_news"]["aggregate_sentiment"] = _score_batch(
            ticker, bundle["tc_news"]["items"]
        )

    # Risk context — exposed as proper tool_call_ids so Risk Manager can cite them
    try:
        heat = _heat_snapshot()
    except Exception:
        heat = {"heat_pct": None, "label": "UNKNOWN"}

    bundle["tc_heat"] = {"ok": True, "ticker": ticker, **heat}
    bundle["tc_regime"] = {"ok": True, **regime}

    # NEW: bear override — if relative_weakness flag is set, inject a hint visible
    # to all specialists so they reason about ticker-specific weakness even in a
    # bullish market. This fixes the Jan/Feb 2024 AAPL issue.
    rs = bundle.get("tc_relative_strength", {})
    if rs.get("relative_weakness_flag"):
        bundle["tc_relative_strength"]["WARNING"] = (
            "This ticker is underperforming its market index by >= 5% in a "
            "recent 30-or-60-day window. Treat BUY signals skeptically and "
            "require strong confluence across fundamentals + technicals to override."
        )

    extras = {"regime_persona": regime.get("persona"),
              "portfolio_heat_label": heat.get("label")}
    verdicts = _specialists_parallel(ticker, bundle, extras)

    conf = _confluence(verdicts)
    # Horizon multipliers apply ON TOP of the tuned weights, so tune_weights/
    # commit_weights output still carries through underneath every mode.
    weights = {k: v * hcfg["weight_multipliers"].get(k, 1.0)
               for k, v in load_weights().items()}
    weighted_signal = _weighted(verdicts, weights)

    # Conviction: weights-aware confidence (not a naive mean that gets tanked
    # when a single agent emits conf=0 due to an evidence-gate flag).
    # conv = |weighted_signal| * weighted_avg(confidence, by weights × |signal|)
    # Floor at 0.3 if 3+ specialists agree on sign so a unanimous-but-cautious
    # debate can still reach OPPORTUNITY threshold.
    total_w = 0.0
    weighted_conf = 0.0
    for v in verdicts:
        w = weights.get(v.name, 1.0) * (abs(v.signal) + 0.1)  # +0.1 so conf still counts when signal=0
        weighted_conf += v.confidence * w
        total_w += w
    base_conf = weighted_conf / total_w if total_w > 0 else 0.0
    conviction = abs(weighted_signal) * base_conf
    if conf["agree_count"] >= 3 and conf["dominant_sign"] != 0:
        conviction = max(conviction, 0.30 * abs(weighted_signal))

    # NEW: apply relative-weakness penalty to BUY conviction if flag is set
    if rs.get("relative_weakness_flag") and weighted_signal > 0:
        conviction *= 0.5  # halve BUY conviction when the ticker is weak vs market

    ensemble = None
    if conviction >= 0.6:
        try:
            r_signal, r_raw = _reasoner_check(ticker, bundle)
            flip = (r_signal > 0 and weighted_signal < 0) or (r_signal < 0 and weighted_signal > 0)
            ensemble = {
                "reasoner_signal": r_signal,
                "weighted_signal": weighted_signal,
                "sign_flip": flip,
                "raw": r_raw,
            }
            if flip:
                conviction = min(conviction, 0.4)
        except Exception as e:
            ensemble = {"error": str(e)}

    # PM synthesises final decision
    from autotrade.agents.portfolio_manager import PortfolioManager
    pm_bundle = dict(bundle)
    pm_bundle["tc_specialists"] = [v.to_dict() for v in verdicts]
    pm_bundle["tc_confluence"] = conf
    pm_bundle["tc_regime"] = regime
    pm_bundle["tc_heat"] = heat
    pm = PortfolioManager(ticker=ticker, tool_bundle=pm_bundle,
                          extras={"weighted_signal": weighted_signal,
                                  "conviction_hint": conviction}).run()

    action = pm.raw.get("action", "HOLD")
    # If confluence not met, downgrade
    if not conf["confluence_met"] and action not in ("HOLD", "WATCH", "REJECT"):
        action = "WATCH"

    # Regime guard: BUYs in `high_vol_trending` hit 27% / mean -1.7% in the
    # 520-decision 2y backtest. Hard-gate those — downgrade to WATCH unless
    # conviction is exceptional (>= 0.8). Trailing-stop logic isn't reliable
    # enough yet in that regime to justify the expected-value hit.
    if regime.get("regime") == "high_vol_trending" and action in ("BUY", "ADD"):
        if conviction < 0.8:
            action = "WATCH"

    result = DebateResult(
        decision_id=decision_id,
        ticker=ticker, market=market,
        as_of=snap.as_of.isoformat(),
        regime=regime, hard_gate=forensic,
        specialists=[v.to_dict() for v in verdicts],
        confluence=conf,
        ensemble_check=ensemble,
        pm=pm.to_dict(),
        action=action,
        conviction=round(conviction, 3),
        weights_version="v0_default",
        horizon=h,
        holding_period_days=pm.raw.get("holding_period_days") or hcfg["holding_days"],
    )
    # Attach the relative-strength fields directly for post-hoc analysis —
    # without this the analyzer can't evaluate whether the flag predicts well.
    result.regime["relative_weakness_flag"] = rs.get("relative_weakness_flag")
    result.regime["relative_strength_30d"] = rs.get("relative_strength_30d")
    result.regime["relative_strength_60d"] = rs.get("relative_strength_60d")

    _persist_decision(result)
    return result


def _persist_decision(result: DebateResult) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO decisions(id, ticker, market, as_of, action, "
            " conviction, regime, weights_version, horizon, payload_json) "
            " VALUES(?,?,?,?,?,?,?,?,?,?)",
            (
                result.decision_id, result.ticker, result.market, result.as_of,
                result.action, result.conviction, result.regime.get("regime"),
                result.weights_version, result.horizon,
                json.dumps(result.to_dict(), default=str),
            ),
        )


_ACTIONABLE = {"BUY", "ADD", "TRIM", "SELL"}


def dispatch_alert(result: DebateResult, *, replay_run_id: str | None = None) -> dict | None:
    """Forward a debate outcome to the alert engine when it is actionable.

    In replay mode the alert is tagged and routed to the alerts_replay table so
    desktop toasts do not fire during simulations.
    """
    from autotrade.alerts.engine import emit

    if result.rejected or result.action not in _ACTIONABLE:
        return None

    pm = result.pm or {}
    reason_line = (pm.get("rationale") or "").split(".")[0][:160]
    alert_class = "URGENT" if result.action in {"SELL", "TRIM"} else \
                  ("OPPORTUNITY" if result.action in {"BUY", "ADD"} else "HEADS_UP")
    payload = {
        "action": result.action,
        "ticker": result.ticker,
        "market": result.market,
        "conviction": result.conviction,
        "reason": reason_line or f"{result.action} from {len(result.specialists)}-agent debate",
        "why": [s["rationale"][:200] for s in result.specialists[:3]],
        "evidence_citations": list({
            c for s in result.specialists for c in (s.get("evidence_citations") or [])
        }),
        "entry_price": pm.get("entry_price"),
        "stop_price": pm.get("stop_price"),
        "target_price": pm.get("target_price"),
        "regime": result.regime.get("regime"),
        "as_of": result.as_of,
    }
    return emit(
        alert_class, result.action, result.ticker, payload,
        conviction=result.conviction,
        decision_id=result.decision_id,
        replay_run_id=replay_run_id,
    )
