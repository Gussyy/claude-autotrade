---
name: technical-analysis
description: Analyze price action, chart patterns, and indicators to time entries and exits in equities, FX, crypto, futures, or any market with a tradable price series. Use this skill whenever the user asks about chart reading, candlestick patterns, support/resistance, trend, momentum, RSI/MACD/Bollinger/moving averages, breakouts, trade setups, stop placement, position sizing, swing trading, day trading, scalping, backtesting, algorithmic/quant trading, or any question that involves reading a chart or designing a trading system — even if they don't use the words "technical analysis" explicitly. Also triggers on phrases like "should I buy/sell [ticker] now?", "is this stock overbought?", "what's the trend on X?", or "how do I time this trade?".
---

# Technical Analysis & Trading

## What this skill does

This skill teaches the mental model, vocabulary, and toolkit traders use to analyze price and volume — and converts that into a repeatable workflow for sizing, entering, managing, and exiting trades. It works on any liquid market: US equities, Thai SET, Hong Kong / mainland China, FX, crypto, futures.

It covers both the **practical playbook** (what to look at, in what order, with what rules) and the **formal/quant** layer (formulas, statistical reasoning, algorithmic methods).

## How traders actually think (mental model)

A real trader is not "predicting" prices. They are doing four things, in this order:

1. **Identify the regime.** Is the market trending, ranging, or volatile/chaotic? Different strategies work in different regimes — trend-following loses in a chop; mean-reversion blows up in a strong trend.
2. **Find an edge with positive expectancy.** Expectancy = (Win% × AvgWin) − (Loss% × AvgLoss). Without a measurable edge, sizing and stops cannot save you.
3. **Size the bet so the worst plausible outcome is survivable.** Most retail blowups come from oversizing, not bad signals.
4. **Manage the trade by rules, not emotions.** Predefined stop, target, scale-in/out, and time-stop.

Everything else — patterns, indicators, fancy math — is *evidence* fed into this loop. The loop itself is the discipline.

## The decision flow

When you (Claude) are asked to analyze a chart or design a trade, walk through these steps in order. Don't skip ahead to the indicator before you've established the regime.

```
1. CONTEXT      → What instrument, what timeframe, what session/market?
                  What is the higher-timeframe trend? (Always check at least one
                  timeframe above the one you're trading.)
2. REGIME       → Trending, ranging, or volatile? Use ADX, slope of MAs,
                  ATR-relative-to-history. See references/market_structure.md.
3. STRUCTURE    → Mark swing highs/lows, key support/resistance, prior value
                  areas, prior session highs/lows. The chart should be readable
                  with these alone before any indicator is added.
4. SETUP        → Pattern, indicator confluence, or systematic signal that
                  matches the regime. See references/chart_patterns.md and
                  references/indicators.md.
5. ENTRY        → Trigger (break of level, candle close, indicator cross).
                  Define it BEFORE the trade.
6. RISK         → Where is the stop, and what does that imply for size?
                  Size from risk-per-trade backwards, never from "how much I
                  want to make". See references/risk_management.md.
7. EXIT         → Profit target(s), trailing stop, or time-stop. Decide in
                  advance — exits made in real time are 90% emotion.
8. JOURNAL      → After the trade, record what you saw, what you did, why,
                  and the outcome. The journal is the only edge that compounds.
```

If any step is unclear, the trade does not exist yet. Walk away or wait.

## Three families of edge — pick the right one for the regime

Most strategies reduce to one of these. The first job is matching the strategy to the market state.

| Family | When it works | Typical tools | Failure mode |
|---|---|---|---|
| **Trend following / momentum** | Strong trend, expanding volatility | Moving averages, breakouts, Donchian channels, MACD, ADX>25 | Choppy ranges, mean-reverting markets |
| **Mean reversion** | Range-bound, contracting volatility, news-free | Bollinger Bands, RSI extremes, Z-score, Keltner, pair trades | Strong trends, regime shift, fat tails |
| **Breakout / volatility expansion** | Coiled price, low ATR, news catalyst | Volatility squeeze, ATR expansion, range breakouts, opening-range break | False breakouts in low-conviction tape |

A fourth family — **statistical arbitrage / market-making** — exists but is largely the domain of professionals with low-latency infrastructure. See `references/trading_systems.md`.

## What's in the references

Each file is a deep-dive. Open the one that matches the question.

- **`references/market_structure.md`** — Dow Theory, trend identification, support/resistance, swing structure, Wyckoff accumulation/distribution, Elliott Wave, market profile / volume profile, order flow basics.
- **`references/chart_patterns.md`** — Classical patterns (head-and-shoulders, double top/bottom, triangles, flags, pennants, cup-and-handle, wedges) with measured-move targets, and the major Japanese candlestick patterns (doji, hammer, engulfing, harami, three-soldiers, etc.) with confirmation rules.
- **`references/indicators.md`** — The indicator zoo with formulas, default parameters, what each one is *actually* measuring, common signals, and the failure mode of each: SMA/EMA/WMA, MACD, RSI, Stochastic, Bollinger Bands, Keltner, ATR, ADX/DMI, OBV, VWAP/Anchored VWAP, Ichimoku, Supertrend, Williams %R, CCI, ROC, Chaikin Money Flow.
- **`references/trading_systems.md`** — Full strategy families with rules: trend following (turtle / Donchian), momentum (cross-sectional + time-series), mean reversion (Bollinger fade, RSI(2), pairs), breakout (NR7, opening range, Volatility Contraction Pattern), event-driven (earnings, gap-and-go), and the algorithmic layer: backtesting, walk-forward, out-of-sample validation, look-ahead bias, survivorship bias, transaction-cost modeling, and a survey of quant methods (z-score / cointegration, Kalman filters, HMM regime detection, ML for feature engineering).
- **`references/risk_management.md`** — Position sizing (fixed fractional, fixed dollar, volatility-targeted, full and fractional Kelly), stop methods (structural, ATR-based, chandelier, time-stop), expectancy math, R-multiple framework, max-drawdown control, correlation-aware portfolio sizing, and trading psychology (tilt, revenge trading, journaling).
- **`references/market_specific.md`** — Microstructure differences and practical caveats for US equities (RTH vs ETH, PDT rule, halts), Thai SET (lot sizes, board lots, ceiling/floor, big-lot board, NVDR), and Hong Kong / mainland China (HKEX, A-shares via Stock Connect, T+1 settlement, daily price limits, suspension behavior).

## How to apply this skill

When the user asks about a chart, ticker, indicator, or trade idea:

1. **Anchor on the decision flow above.** Even if they only ask "what does RSI mean", the right answer is "here's the formula, here's what it measures, here's when it's reliable, here's when it lies". Resist isolated indicator answers — they're how people lose money.
2. **State the regime first.** If you don't have data, ask: trending or ranging? Higher-timeframe direction? Recent volatility?
3. **Quote the formula or rule, not just the name.** If you mention ATR, give the calculation. If you mention Kelly, give the formula. The user said they want "both practical AND quant" — honor that.
4. **Give the failure mode.** Every tool fails in some regime. Telling the user *when not to use it* is more valuable than the signal itself.
5. **Size before entering.** If a setup looks good, the next sentence is almost always "with a stop at X, that's Y per share of risk, which at 1% of account = Z position size".
6. **Read the reference file if the question is non-trivial.** SKILL.md is the map; the references are the territory. For a real trade analysis, open at least `market_structure.md`, `risk_management.md`, and whichever pattern/indicator file applies.

## Common mistakes to call out

- **Indicator stacking.** Five overlapping oscillators measuring the same momentum is not "confirmation"; it's the same signal four times. Use *uncorrelated* signals (e.g., trend + volatility + volume).
- **Trading against the higher timeframe.** The dominant timeframe wins. A 5-minute pullback inside a daily downtrend is not a buy.
- **Moving the stop wider.** Stops can be moved *toward* price (trailing in profit), never *away* from price (hope).
- **Risking more than 1–2% per trade.** Math: at 2% risk and 10 losses in a row (a realistic streak), drawdown is ~18%. At 5% risk, ~40%. At 10%, ~65%. Recovery from 65% requires +186%.
- **Backtesting on the same data you designed the rule on.** Always reserve out-of-sample data. See `references/trading_systems.md`.
- **Confusing a chart pattern with a guarantee.** Patterns have base rates (e.g., a confirmed head-and-shoulders fails ~30–40% of the time). They tilt odds; they do not deliver outcomes.

## When this skill is NOT the right tool

- The user wants to evaluate the *business* — earnings quality, moat, valuation, long-term holding. That's the `fundamental-analysis` skill.
- The user wants a buy-and-hold portfolio recommendation across decades. Fundamentals dominate; technicals are at best a tactical overlay for entry timing.
- The user is asking about a specific tax, regulatory, or legal question. Refer them to a professional.

Technicals are most powerful on horizons of minutes to months. Beyond that, fundamentals and macro carry the signal.
