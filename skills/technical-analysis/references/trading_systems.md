# Trading Systems & Algorithmic Methods

A "system" is a complete set of rules covering entry, exit, sizing, and risk. This file surveys the major systematic strategy families with concrete rules, then covers the quant/algorithmic layer (backtesting, statistical methods, ML).

## Table of contents
1. Trend following
2. Cross-sectional and time-series momentum
3. Mean reversion
4. Breakout / volatility expansion
5. Event-driven & news-trading
6. Statistical arbitrage
7. Market making
8. Backtesting discipline
9. Algorithmic/quant methods
10. Walk-forward and out-of-sample validation
11. Survey of bias traps

---

## 1. Trend following

The oldest systematic edge. Works because of behavioral underreaction to news and institutional reluctance to chase.

### Classical Turtle (Donchian) system

Developed by Richard Dennis & William Eckhardt, 1983. Two systems:

- **System 1 (short-term):** buy 20-day Donchian breakout; exit on 10-day opposite Donchian.
- **System 2 (long-term):** buy 55-day breakout; exit on 20-day opposite.
- **Filter:** only take a breakout if the previous breakout would have *lost* money (to avoid trends already extended).
- **Size:** 1 unit = (1% of account) / (2 × ATR(N), where N=20).
- **Stop:** 2N (≈2 × ATR) from entry.
- **Pyramid:** add 1 unit every 0.5N favorable move, up to 4 units.

The Turtle system worked across futures and currencies; in equities the long-only variant is the surviving useful piece.

### Dual-MA / triple-MA systems

- Buy when fast MA > slow MA; exit when fast MA < slow MA.
- Common: EMA(8/21), EMA(20/50), EMA(50/200).
- Triple-MA adds a long-term filter (e.g., only buy 8/21 crosses if price is above 200 SMA).
- Expect ~30–40% win rate, with winners 3–4× the size of losers. Drawdowns of 25–35% are typical.

### Common trend-following traits
- Most signals lose; a few large winners pay for everything.
- Low Sharpe (often 0.5–0.8) but strong long-term equity curves.
- High emotional difficulty — you must take every signal in a long losing streak.

---

## 2. Momentum

### Time-series momentum (TSMOM)

Moskowitz, Ooi & Pedersen (2012) — buy assets with positive 12-month past return, sell those with negative. Persists across 58 markets. Annualized excess returns ~7% with low correlation to equities.

### Cross-sectional momentum (Jegadeesh & Titman 1993)

Rank a universe (e.g., S&P 500) by 12-1 month past return (12 months excluding the most recent). Buy top decile, sell bottom decile, rebalance monthly. The most famous equity anomaly; works in essentially every market studied.

- **Why skip the most recent month?** Short-term reversal effect contaminates 1-month returns.
- **Decay:** raw momentum has historically returned 8–12% annual; recent decades closer to 6–8% with periods of severe drawdown ("momentum crashes" of 2009).

### Dual momentum (Antonacci)

Combine absolute (TSMOM > 0?) and relative (which asset is strongest?) momentum to switch between assets, falling back to bonds when no asset has positive momentum.

---

## 3. Mean reversion

Works in equity indices on intraday/short-swing timeframes, in low-vol stocks, and in spreads (pairs).

### RSI(2) (Connors)

- Universe: stocks > 200-day SMA (uptrend filter).
- Entry: RSI(2) < 5 (or 10).
- Exit: RSI(2) > 70, *or* close above 5-day SMA, *or* 5 bars max.
- Stop: optional — Connors argued against tight stops for this system because the edge requires holding through noise. (Use a wide structural stop or a max-loss-per-trade size cap instead.)
- Empirically among the most robust short-term equity edges; modest per-trade gains, high frequency.

### Bollinger fade

- Entry long: price closes below lower Bollinger Band AND RSI < 30 AND trend filter (e.g., price > 200 SMA).
- Exit: price closes above middle band.
- Stop: structural (below recent swing low).

### Pairs trading (statistical arbitrage on two assets)

- Pick two cointegrated stocks (same sector, same factor exposure).
- Compute the spread = A − β × B (β from regression).
- Compute z-score of the spread.
- Entry: z > 2 (short A, long B) or z < −2 (long A, short B).
- Exit: |z| < 0.5.
- Edge: if cointegration holds, the spread *must* mean-revert. The risk is regime change (cointegration breaks).

---

## 4. Breakout / volatility expansion

### NR7 (Narrow Range 7)

Today's range (High − Low) is the smallest of the last 7 days. Often precedes an expansion-day move. Entry: break of NR7 high (long) or low (short) the next day.

### Opening Range Breakout (ORB)

- Define opening range = high/low of first N minutes (commonly 15, 30, or 60).
- Entry: break of opening range high (long) or low (short).
- Stop: opposite side of opening range.
- Target: 1× or 2× opening range.
- Filter: take only the side aligned with higher-timeframe trend.

### Volatility Contraction Pattern (Mark Minervini)

A series of progressively tighter pullbacks (each shallower than the last) inside an uptrend, climaxing in a tight base. Entry on the breakout. Used heavily in CANSLIM/IBD-style growth-stock trading.

### Squeeze (TTM / Bollinger inside Keltner)

When Bollinger Bands contract inside the Keltner Channel, volatility is unusually low → expansion coming. Entry: take the breakout direction the moment Bollinger exits Keltner. The signal is *that* it's about to expand, not *which way*.

---

## 5. Event-driven & news-trading

### Earnings reactions

- Pre-earnings drift: stocks that have run up *into* earnings often gap higher (overnight risk; can also gap down). Risky.
- Post-earnings announcement drift (PEAD): stocks that surprise to the upside continue to outperform for several weeks; same in reverse for negative surprises. A well-documented anomaly.

### Gap-and-go (intraday)

- Stock gaps up >2% on news + above-average premarket volume.
- Entry: break of first 5-minute high.
- Stop: low of first 5-minute candle.
- Target: scale out at 1R, 2R, trail rest.

### Index inclusion / exclusion

- Stocks added to major indices (S&P, MSCI, FTSE) gain a "demand bump" from passive funds. Effect has shrunk but still measurable. Mostly a few-day to few-week trade.

---

## 6. Statistical arbitrage (pro-grade)

Beyond pairs:

- **Cointegration baskets** — find a linear combination of N stocks that is stationary; trade z-score of the basket.
- **Kalman filter pairs** — instead of a fixed β, use a Kalman filter to update β dynamically.
- **PCA residuals** — strip out the first k principal components (market, sector factors), trade residual mean-reversion.

Requires good data infrastructure, low-cost execution, and tight risk control. Not realistic for most retail traders.

---

## 7. Market making

Quoting both sides and capturing the spread. In modern markets, dominated by HFT firms with co-located servers and microsecond latency. Retail "market making" via limit orders inside the spread can work in illiquid stocks but the edge is small and adverse-selection risk is high (you fill on the wrong side when news hits).

---

## 8. Backtesting discipline

A backtest is a *hypothesis test*, not a prediction. Without discipline, it lies.

### Minimum requirements

- **Survivorship-free data.** Use a universe that includes delisted/bankrupt stocks. Otherwise your "great" backtest implicitly assumes you'd have known to avoid the losers.
- **Point-in-time fundamentals.** A backtest using current revenue to "predict" past returns is meaningless. Use data as it was *reported on that date*.
- **Realistic execution model.** Assume you trade at the *next bar's* open (not the signal bar's close).
- **Transaction costs.** Include commissions (often $0 now), exchange/SEC fees, AND slippage (0.05–0.20% per side for small caps; 0.01–0.05% for large-cap US equities; higher for emerging markets).
- **Borrow costs.** For shorts, model borrow fees (can be 1–50%+ annualized for hard-to-borrow names).
- **Position sizing as in production.** Don't backtest at 100% conviction sizing and then run live at 1%.

### Performance metrics to report

- **CAGR** (compound annual growth rate).
- **Sharpe ratio:** (mean excess return) / (stddev of returns), annualized. Above 1 is decent, above 2 excellent.
- **Sortino ratio:** like Sharpe but uses downside deviation only.
- **Calmar ratio:** CAGR / max drawdown. Above 0.5 acceptable, above 1 strong.
- **Maximum drawdown** and **duration of drawdown**.
- **Win rate, profit factor** (gross profit / gross loss), **expectancy** per trade.
- **Trade count** — fewer than ~30 trades is statistically meaningless.
- **Exposure** — % of time in market.

---

## 9. Algorithmic / quant methods

### Z-score and standardization

Convert raw indicator values to (X − μ) / σ over a rolling window. Makes thresholds comparable across assets and over time.

### Cointegration (Engle-Granger, Johansen)

Two non-stationary series whose linear combination is stationary. The statistical basis for pairs trading. Test with Augmented Dickey-Fuller on the residual.

### Kalman filter

Recursive state-space estimator. Used to dynamically estimate a time-varying parameter (e.g., hedge ratio between two assets) under noise. Widely used in dynamic pairs and beta-neutral overlays.

### Hidden Markov Models (regime detection)

Model the market as switching between hidden states (e.g., "bull-trend", "bear-trend", "high-vol-range"). Fit on returns or volatility. Useful for switching between trend/mean-reversion strategies.

### Garch / E-Garch volatility models

Forecast next-period volatility from past returns and past volatility shocks. Used for option pricing, dynamic position sizing, VaR.

### Machine learning — what works and what doesn't

Honest summary:

- **Feature engineering with ML** (gradient boosting, random forests over hand-crafted features like RSI, momentum, vol-of-vol) — modest but real edge, well-documented in papers.
- **Deep learning on raw price** — heavily over-fit in academic papers; live performance generally disappointing. Markets are extremely low signal-to-noise.
- **Reinforcement learning on trading** — academically interesting; in practice fragile and very sensitive to reward design and slippage assumptions.
- **NLP on news / earnings calls / social media** — has worked but the alpha decays fast as more firms do it.

If you use ML: extremely small features-to-data ratio, cross-validation by time (not random), out-of-sample test on a final unseen period, and *only* if a simple linear model performs well — don't reach for XGBoost before you've understood why a vanilla logit doesn't work.

---

## 10. Walk-forward and out-of-sample validation

Naïve backtest: fit parameters on all data, "test" on all data. Garbage.

### Train/test split

- Reserve the most recent ~25–30% of data as *untouched* out-of-sample.
- Optimize parameters on the training set only.
- Run the chosen parameters once on the test set and accept the result.
- If you go back and re-tune after seeing test performance, the test set is burned.

### Walk-forward analysis (more rigorous)

- Split data into rolling windows (e.g., 3-year train + 1-year test).
- Optimize on each train window, evaluate on the subsequent test window.
- Roll forward; concatenate the test-window results into an out-of-sample equity curve.
- This simulates how you'd actually update parameters in production.

### Combinatorial purged cross-validation (López de Prado)

For ML-style strategies. Uses purging (remove training samples that overlap with test horizon) and embargo (skip samples just after the test period) to prevent leakage. Essential for ML-on-financial-data.

---

## 11. Survey of bias traps

A live trader's #1 job is to avoid the lies a backtest can tell.

- **Look-ahead bias.** Using information not available at decision time. Classic: using the *closing price* as the price you can trade at, when the close is also your signal.
- **Survivorship bias.** Universe contains only surviving stocks → backtest implicitly avoids bankruptcies.
- **Data snooping / p-hacking.** Test 200 strategies, find the one with the best Sharpe, declare victory. Use multiple-testing corrections or pre-register the hypothesis.
- **Overfitting.** Too many parameters relative to data. Rule of thumb: each free parameter eats 10–50 trades' worth of statistical power.
- **Selection bias.** Backtest only on the last 5 years because that's when your data is clean. Different regime than the next 5.
- **Restated fundamentals.** Using restated numbers as if they were available at the time of original release.
- **Liquidity assumption.** Backtest assumes you could buy 1% of daily volume without moving the price. At small caps, this is false.
- **Backtest period coincides with the strategy's natural good period.** A trend system tested on 2020–2021 will look amazing but says nothing about 2015–2018.

The *honest* test of a system: did it survive a regime it wasn't designed for? A momentum system that worked through 2020 should be tested in 2008, 1973–74, and any other regime change you can find.

---

## Bottom line for system design

1. Pick *one* edge and articulate why it should exist (behavioral, structural, informational).
2. Write the rules in code, not in your head.
3. Test on survivorship-free, point-in-time data with realistic costs.
4. Walk-forward or hold-out test.
5. Run live at 1/10 size for 3–6 months before scaling. Live performance ≈ 50–70% of clean backtest performance is normal.
6. Keep a journal of *every* deviation from system rules. Eliminate them. The system either has an edge or doesn't — your overrides do not improve a real edge and they obscure measurement of a fake one.
