from __future__ import annotations

import os
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

DATA_DIR = PROJECT_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
REPLAY_DIR = DATA_DIR / "replays"
DIGEST_DIR = DATA_DIR / "digests"
CONFIG_DIR = PROJECT_ROOT / "config"
DB_PATH = DATA_DIR / "portfolio.db"

for d in (
    DATA_DIR, CACHE_DIR, REPLAY_DIR, DIGEST_DIR, CONFIG_DIR,
    CACHE_DIR / "ohlcv", CACHE_DIR / "fundamentals",
    CACHE_DIR / "news", CACHE_DIR / "llm",
):
    d.mkdir(parents=True, exist_ok=True)

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_KEY") or os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
DEEPSEEK_MODEL_CHAT = "deepseek-chat"
DEEPSEEK_MODEL_REASONER = "deepseek-reasoner"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL_CHAT = os.getenv("OPENAI_MODEL_CHAT", "gpt-5.4-mini")

FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")
HF_TOKEN = os.getenv("huggingface_hub_token")

LOCAL_TZ = ZoneInfo("Asia/Bangkok")

MARKET_HOURS = {
    "US": {"tz": "America/New_York", "sessions": [(9, 30, 16, 0)]},
    "TH": {"tz": "Asia/Bangkok",     "sessions": [(10, 0, 12, 30), (14, 30, 16, 30)]},
    "HK": {"tz": "Asia/Hong_Kong",   "sessions": [(9, 30, 12, 0), (13, 0, 16, 0)]},
    "CN": {"tz": "Asia/Shanghai",    "sessions": [(9, 30, 11, 30), (13, 0, 15, 0)]},
}

SLIPPAGE_BPS = {
    ("US", "large"): 3,  ("US", "mid"): 8,   ("US", "small"): 25,
    ("TH", "large"): 15, ("TH", "mid"): 40,  ("TH", "small"): 150,
    ("HK", "large"): 8,  ("HK", "mid"): 20,  ("HK", "small"): 60,
    ("CN", "large"): 10, ("CN", "mid"): 25,  ("CN", "small"): 60,
}

MARKET_SUFFIX = {
    ".BK": "TH",
    ".HK": "HK",
    ".SS": "CN",
    ".SZ": "CN",
}


# ---------------------------------------------------------------------------
# Time-horizon modes. Historical replay showed NO intraday edge (Sortino 0.24
# at daily cadence) — "short" is a days-to-weeks swing mode, never day-trading.
# Modes differ in specialist weighting, TradingView timeframes, lookback and
# holding window; bar size stays daily+ in every mode. A 4h confirmation
# interval is deliberately excluded until a replay validates it.
# ---------------------------------------------------------------------------

DEFAULT_HORIZON = "medium"

HORIZONS = {
    "short": {
        "tv_intervals": ("1d", "1W"),
        "lookback_days": 250,
        "holding_days": 10,
        # RiskManager multiplier stays 1.0 in every mode — veto power is never diluted.
        "weight_multipliers": {"Technical": 1.3, "Fundamental": 0.7, "Sentiment": 0.9, "RiskManager": 1.0},
        "label": "SHORT swing (~5-15 trading days): technicals lead, fundamentals act as a filter only",
    },
    "medium": {
        "tv_intervals": ("1d", "1W"),
        "lookback_days": 400,
        "holding_days": 30,
        "weight_multipliers": {"Technical": 1.0, "Fundamental": 1.0, "Sentiment": 1.0, "RiskManager": 1.0},
        "label": "MEDIUM swing (~20-60 trading days): balanced technical + fundamental weighting",
    },
    "long": {
        "tv_intervals": ("1w", "1M"),
        "lookback_days": 750,
        "holding_days": 120,
        "weight_multipliers": {"Technical": 0.7, "Fundamental": 1.4, "Sentiment": 0.6, "RiskManager": 1.0},
        "label": "LONG position (~60-250 trading days): fundamentals dominate; weekly/monthly structure for timing",
    },
}


def normalise_horizon(value: str | None) -> str:
    if not value:
        return DEFAULT_HORIZON
    v = str(value).strip().lower()
    if v not in HORIZONS:
        raise ValueError(f"Unknown horizon {value!r}; expected one of {sorted(HORIZONS)}")
    return v


def market_of(ticker: str) -> str:
    t = ticker.upper()
    for suf, mkt in MARKET_SUFFIX.items():
        if t.endswith(suf):
            return mkt
    return "US"


def size_tier(market_cap_usd: float | None) -> str:
    if market_cap_usd is None:
        return "mid"
    if market_cap_usd >= 10_000_000_000:
        return "large"
    if market_cap_usd >= 1_000_000_000:
        return "mid"
    return "small"


def slippage_bps(market: str, market_cap_usd: float | None = None) -> int:
    return SLIPPAGE_BPS.get((market, size_tier(market_cap_usd)), 30)


def ensure_api_key(name: str) -> str:
    val = os.getenv(name)
    if not val:
        raise RuntimeError(f"Missing required env var: {name}")
    return val


# ---------------------------------------------------------------------------
# Broker cost discipline + concentration glide-path (added 2026-05-29).
# Consumed by portfolio_review; pure helpers, safe to import anywhere.
# ---------------------------------------------------------------------------

# InnovestX US: flat commission per side; Thai VAT (7%) applies on the fee.
INNOVESTX_COMMISSION_USD = 5.0
VAT_RATE = 0.07
COMMISSION_WITH_VAT_USD = round(INNOVESTX_COMMISSION_USD * (1 + VAT_RATE), 2)  # 5.35
MIN_NET_PROFIT_TARGET_USD = 11.0


def sell_clears_hurdle(unrealised_gain_usd: float, *, sides: int = 1,
                       target_usd: float | None = None) -> dict:
    """Whether realising a gain clears commission+VAT (and the $11 net target).

    sides=1 -> selling an already-held position (one commission+VAT).
    sides=2 -> a full round-trip (buy + sell), e.g. a brand-new idea.
    """
    if target_usd is None:
        target_usd = MIN_NET_PROFIT_TARGET_USD
    cost = COMMISSION_WITH_VAT_USD * max(1, sides)
    net = unrealised_gain_usd - cost
    return {
        "gain_usd": round(unrealised_gain_usd, 2),
        "cost_usd": round(cost, 2),
        "net_usd": round(net, 2),
        "clears_breakeven": net > 0,
        "clears_target": net >= target_usd,
        "min_gain_for_target_usd": round(target_usd + cost, 2),
    }


# Concentration glide-path targets (fractions of NAV) — soft warnings, not vetoes.
MAX_SINGLE_NAME_PCT = 0.12
MAX_SECTOR_PCT = 0.40

# Lightweight sector map (data layer has no sector field); unmapped -> "other".
SECTOR_MAP = {
    "NVDA": "semiconductors", "TSM": "semiconductors", "ASML": "semiconductors",
    "AMAT": "semiconductors", "MU": "semiconductors", "TER": "semiconductors",
    "AVGO": "semiconductors", "INTC": "semiconductors", "MICRON01": "semiconductors",
    "NVDA80": "semiconductors",
    "CSCO": "it_hardware",
    "GOOGL": "communication_services", "GOOG": "communication_services",
    "GOOG80": "communication_services", "META": "communication_services",
    "VOOG": "broad_equity_etf",
    "IAU": "gold", "GLD": "gold", "KGC": "gold_miner",
    "KO": "consumer_staples", "STZ": "consumer_staples",
    "SCB.BK": "financials", "SCB": "financials",
    "CATL01": "ev_battery", "300750.SS": "ev_battery",
    "MP": "rare_earth", "UUUU": "rare_earth", "USAR": "rare_earth",
}


def sector_of(ticker: str) -> str:
    t = ticker.upper()
    if t in SECTOR_MAP:
        return SECTOR_MAP[t]
    return SECTOR_MAP.get(t.split(".")[0], "other")
