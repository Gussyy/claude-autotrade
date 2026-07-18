# Indicators — the zoo, with formulas

For each indicator: **what it measures**, **formula**, **default parameters**, **signals**, and **failure mode**. The failure mode is the most important part — every indicator works in some regime and lies in others.

## Table of contents
1. Trend & moving averages (SMA, EMA, WMA, HMA)
2. Momentum oscillators (RSI, Stochastic, Williams %R, CCI, ROC, MACD)
3. Volatility (ATR, Bollinger Bands, Keltner Channels, Donchian)
4. Volume-based (OBV, CMF, MFI, VWAP, Anchored VWAP)
5. Composite / trend strength (ADX/DMI, Ichimoku, Supertrend, Parabolic SAR)
6. The "use uncorrelated signals" rule

---

## 1. Trend & moving averages

### Simple Moving Average (SMA)
- **Formula:** SMA(n) = (P₁ + P₂ + ... + Pₙ) / n
- **Default:** 20, 50, 100, 200.
- **Use:** trend filter (price above/below), S/R, slope direction.
- **Failure:** lags by ~n/2 bars; whipsaws in chop.

### Exponential Moving Average (EMA)
- **Formula:** EMA_today = α × Price_today + (1 − α) × EMA_yesterday, where α = 2 / (n + 1).
- **Default:** 9, 12, 21, 26, 50, 200.
- **Use:** faster trend response than SMA; basis for MACD.
- **Failure:** more whipsaws in chop than SMA (responsiveness cuts both ways).

### Weighted Moving Average (WMA)
- **Formula:** weights linearly increase toward most recent (n, n−1, ..., 1).
- **Use:** intermediate between SMA and EMA.

### Hull Moving Average (HMA)
- **Formula:** HMA(n) = WMA(2 × WMA(n/2) − WMA(n)) over √n bars.
- **Use:** very low lag, smoother than EMA.
- **Failure:** Hull is responsive but tends to overshoot at turning points.

### MA cross signals
- **Golden cross:** 50-day SMA crosses above 200-day SMA. Long-term bullish.
- **Death cross:** 50-day SMA crosses below 200-day SMA. Long-term bearish.
- These are *lagging*. They confirm trends already underway, not predict them.

---

## 2. Momentum oscillators

### Relative Strength Index (RSI) — Wilder, 14-period default

- **Formula:**
  - RS = (avg gain over n) / (avg loss over n), using Wilder's smoothing
  - RSI = 100 − 100 / (1 + RS)
- **Signals:**
  - Overbought > 70, oversold < 30 (in ranges only).
  - **In strong trends, overbought stays overbought** — RSI 70+ in an uptrend is a continuation signal, not a sell.
  - **Divergence:** price makes a new high but RSI doesn't (bearish divergence), or price makes a new low but RSI doesn't (bullish divergence). Reliable at the end of moves with multiple confirmations.
- **Failure:** mean-reversion signals fail catastrophically in trending markets. Always check trend regime first.

**RSI(2) variant** (Connors) — extreme parameter, used for short-term mean reversion in trends. Buy pullbacks when RSI(2) < 10 in an uptrend.

### Stochastic oscillator

- **Formula:** %K = 100 × (Close − Low_n) / (High_n − Low_n); %D = SMA(%K, 3).
- **Default:** 14, 3, 3.
- **Use:** range trading, divergences. Buy %K cross above %D from <20, sell %K cross below %D from >80.
- **Failure:** same as RSI — useless in strong trends.

### Williams %R
- **Formula:** %R = −100 × (High_n − Close) / (High_n − Low_n).
- Essentially Stochastic inverted. <−80 oversold, >−20 overbought.

### CCI (Commodity Channel Index)
- **Formula:** CCI = (Typical Price − SMA of TP) / (0.015 × Mean Deviation), where TP = (H+L+C)/3.
- Above +100 = strong upward momentum; below −100 = strong downward. Used for breakout entries.

### ROC (Rate of Change) / Momentum
- **Formula:** ROC = (Close − Close_n_ago) / Close_n_ago × 100.
- The simplest momentum indicator. Positive = uptrend, negative = downtrend.

### MACD (Moving Average Convergence Divergence)

- **Formula:**
  - MACD line = EMA(12) − EMA(26)
  - Signal line = EMA(9) of MACD line
  - Histogram = MACD line − Signal line
- **Signals:**
  - MACD/Signal crossover above zero = bullish; below zero = bearish.
  - Histogram expansion = strengthening momentum; contraction = weakening.
  - **Divergence** at extremes is the most useful MACD signal.
  - Zero-line crosses = longer-term trend changes.
- **Failure:** lagging. Crosses generate many false signals in ranges.

---

## 3. Volatility

### ATR (Average True Range) — Wilder

- **True Range:** max of {H−L, |H−prevC|, |L−prevC|}.
- **ATR:** Wilder-smoothed average of TR over n (default 14).
- **Use:** position sizing, stop-loss distance, regime detection.
  - **Stop = entry ± k × ATR** (k usually 1.5–3). Adapts to current volatility.
  - **Sizing:** position size = (Risk per trade) / (k × ATR).
  - **Volatility regime:** compare current ATR to its 50-day average. Rising ATR ≈ expansion; falling ≈ contraction.

### Bollinger Bands

- **Formula:**
  - Middle = SMA(20)
  - Upper = SMA(20) + 2 × StdDev(20)
  - Lower = SMA(20) − 2 × StdDev(20)
- **Signals:**
  - Range trade: fade touches of the upper/lower band back to the middle.
  - **Squeeze:** bands tightening = volatility contraction, often precedes a breakout.
  - **Walking the band:** price riding the upper (or lower) band in a strong trend — *do not fade*.
  - %B = (Price − Lower) / (Upper − Lower). Above 1 = above upper band; below 0 = below lower.
  - Bandwidth = (Upper − Lower) / Middle. Low bandwidth = squeeze.

### Keltner Channels

- **Formula:**
  - Middle = EMA(20)
  - Upper = Middle + (k × ATR(10)), k usually 2
  - Lower = Middle − (k × ATR(10))
- **Use:** like Bollinger but ATR-based, smoother. Used in TTM Squeeze (Bollinger inside Keltner = squeeze).

### Donchian Channels

- **Formula:** Upper = Max(High, n); Lower = Min(Low, n).
- **Default:** 20 (Turtle Trading), 55.
- **Use:** breakout trading. Buy break above upper, sell break below lower. The original Turtle system.

---

## 4. Volume-based

### OBV (On-Balance Volume)
- **Formula:** if close > prev close, add today's volume; if close < prev close, subtract; if equal, no change. Cumulative.
- **Use:** divergence with price. If price makes a new high but OBV doesn't, demand is weakening.

### CMF (Chaikin Money Flow)
- **Formula:** money flow multiplier × volume, summed over n / sum of volume over n.
- Multiplier = ((C − L) − (H − C)) / (H − L).
- Positive = accumulation; negative = distribution. Use 21-period default.

### MFI (Money Flow Index)
- **Formula:** RSI applied to (Typical Price × Volume) instead of price.
- "Volume-weighted RSI". Same signals as RSI but reflects volume conviction.

### VWAP (Volume-Weighted Average Price)
- **Formula:** Σ(Typical Price × Volume) / Σ(Volume), typically reset daily.
- **Use:** institutional benchmark and dynamic intraday S/R. Trades above VWAP = bias buyers; below = bias sellers. Mean-revert touches to VWAP in choppy markets, ride VWAP-supported trends otherwise.

### Anchored VWAP
- VWAP anchored to a specific event (earnings date, prior swing high, IPO). Powerful S/R level — many algos trade off it.

---

## 5. Composite / trend strength

### ADX / DMI (Wilder)

- **DMI calculation:**
  - +DM = today's high − yesterday's high (if positive and larger than down move; else 0)
  - −DM = yesterday's low − today's low (if positive and larger than up move; else 0)
  - +DI = 100 × Wilder smoothing(+DM) / ATR
  - −DI = 100 × Wilder smoothing(−DM) / ATR
- **ADX = 100 × Wilder smoothing(|+DI − −DI| / (+DI + −DI)).**
- **Default:** 14.
- **Use — the key reading:**
  - ADX < 20 → no trend; use range/mean-reversion strategies.
  - ADX 20–25 → emerging trend.
  - ADX > 25 → trending market; use trend strategies.
  - ADX > 40 → strong trend; expect continuation but watch for exhaustion.
- **+DI vs −DI** gives trend direction.
- **Failure:** ADX is itself lagging — by the time ADX is high, much of the move has happened.

### Ichimoku Kinko Hyo

Five lines forming a multi-indicator system:

- **Tenkan-sen (Conversion):** (9-period high + 9-period low) / 2.
- **Kijun-sen (Base):** (26-period high + 26-period low) / 2.
- **Senkou Span A (Leading Span A):** (Tenkan + Kijun) / 2, plotted 26 periods ahead.
- **Senkou Span B (Leading Span B):** (52-period high + 52-period low) / 2, plotted 26 periods ahead.
- **Chikou Span (Lagging Span):** today's close plotted 26 periods behind.

The space between Span A and B is the **Kumo (cloud)**.

**Signals:**
- Price above the cloud = bullish bias; below = bearish.
- Tenkan/Kijun cross above the cloud = strong bullish; below cloud = strong bearish.
- Cloud color (green Span A > Span B; red opposite) = forward trend bias.
- Chikou above price 26 bars ago = confirmation of bull bias.

Ichimoku gives a one-glance read of trend, momentum, and forward S/R. Popular in Asian markets (developed in Japan).

### Supertrend

- **Formula:**
  - Upper Band = (H+L)/2 + (multiplier × ATR(n))
  - Lower Band = (H+L)/2 − (multiplier × ATR(n))
  - Supertrend flips between bands based on close vs current line.
- **Default:** ATR 10, multiplier 3.
- **Use:** simple trend follower. Long when Supertrend is below price; short when above.
- **Failure:** whipsaws in ranges (raise multiplier to reduce, at the cost of lag).

### Parabolic SAR

- **Formula:** SAR_today = SAR_yesterday + α × (EP − SAR_yesterday), where EP is the extreme point in current trend and α (acceleration factor) starts at 0.02 and increases by 0.02 to a max of 0.20 each time a new EP is made.
- **Use:** trailing stop for trending positions. Flips give trend-reversal signal.
- **Failure:** terrible in ranges (constant flips). Use only with a trend filter.

---

## 6. The "use uncorrelated signals" rule

Stacking RSI, Stochastic, and Williams %R is *not* confirmation — they all measure the same momentum from the same data. They will agree by construction.

For real confluence, mix one from each family:

- **Trend** (MA, ADX, Supertrend)
- **Momentum** (RSI, MACD, ROC)
- **Volatility** (ATR, Bollinger width)
- **Volume** (OBV, CMF, VWAP)
- **Structure** (S/R, swing high/low, prior session levels)

When three of these *independently* point the same way, the probability of a clean trade is meaningfully higher. When they disagree, do nothing — that's the signal too.

---

## Default starter kit

If a user is overwhelmed, recommend just these and ignore everything else until they're fluent:

- 50 EMA and 200 EMA (trend)
- ADX(14) (regime filter)
- RSI(14) with divergence reading (momentum)
- ATR(14) (volatility / stops / sizing)
- Volume bars (confirmation)
- Anchored VWAP from last major swing or earnings (institutional S/R)

This is enough to build a complete, robust analysis on any timeframe.
