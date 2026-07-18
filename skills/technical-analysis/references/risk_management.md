# Risk Management — the part that actually decides your survival

Most retail traders die not from bad signals but from oversized bets. This file is the math and discipline that determines whether you're still trading next year.

## Table of contents
1. The expectancy equation
2. R-multiples (think in risk units, not dollars)
3. Position sizing methods
4. The Kelly criterion
5. Stop-loss placement
6. Drawdown math (the killer)
7. Correlation-aware sizing
8. Trading psychology
9. The pre-trade checklist

---

## 1. The expectancy equation

The single most important number in trading:

> **Expectancy = (Win% × Avg Win) − (Loss% × Avg Loss)**

If expectancy ≤ 0, *no amount of money management saves you* — you're paying to play. If expectancy > 0, position sizing and psychology determine how fast you compound.

**Example:**
- Win 40% of trades, average win $300, average loss $150.
- Expectancy = (0.40 × $300) − (0.60 × $150) = $120 − $90 = **$30 per trade**.
- 200 trades/year → expected ~$6,000 (before costs, before sizing variance).

You must know your expectancy from a journal of at least ~30–50 trades before scaling up.

---

## 2. R-multiples — the right unit of thought

**R** = the amount you risk on a trade (entry − stop) × position size.

Every outcome is then expressed in R:

- Win of 2.4R = you made 2.4 × your risk.
- Loss of 1R = your full risk; this is the "default" loss.
- Loss of 1.5R = you violated your stop or got slipped (a problem to diagnose).

Why R-multiples matter:
- They make trades **comparable across instruments and account sizes**.
- A trader with 1R = $100 and one with 1R = $10,000 have the same metrics if their R-distribution is the same.
- Expectancy in R is the cleanest performance number: e.g., "+0.4R per trade".

A serious system journal logs every trade in R, with entry, stop, target, actual exit, time in trade, setup name, regime tag.

---

## 3. Position sizing methods

### Fixed dollar (the wrong default)
- "I'll trade $10,000 per trade regardless of stop distance."
- **Problem:** identical dollar bets have wildly different *risks* depending on stop distance. A 1% stop loses $100; a 10% stop loses $1,000.

### Fixed fractional (the correct retail default)

Risk a constant fraction of equity per trade — typically **0.5–2%**.

> **Position size = (Account Equity × Risk%) / (Entry − Stop)**

**Example:**
- $50,000 account, 1% risk = $500 risk per trade.
- Trade XYZ: entry $80, stop $77 → risk/share = $3.
- Position size = $500 / $3 = **166 shares** ($13,280 of capital).

This automatically scales bets down in volatile names (wider stops → smaller position) and up in tight, low-vol setups.

### Volatility-based (ATR-targeted)

Risk per trade is held constant, but stop distance is set by ATR.

> **Position size = (Account × Risk%) / (k × ATR(n))**

Where k is your ATR multiplier for the stop (commonly 1.5–3).

This produces smaller positions in high-vol regimes (which historically have worse risk-adjusted returns) and larger positions in low-vol regimes. It's the foundation of professional CTAs.

### Risk parity (portfolio-level)

Allocate so each position contributes the same volatility to the portfolio.

> **Weight_i ∝ 1 / σ_i** (then normalize).

A position 2× more volatile gets half the dollar allocation.

---

## 4. The Kelly criterion

The mathematically optimal fraction of capital to bet, given known edge and odds. Maximizes long-term log wealth.

> **f* = (p × b − q) / b**

Where:
- p = probability of win
- q = 1 − p
- b = win/loss ratio (avg win / avg loss)
- f* = optimal fraction of capital to risk

**Example:** 55% wins, average win = average loss (b=1):
- f* = (0.55 × 1 − 0.45) / 1 = 0.10 → bet 10% per trade.

**Why almost nobody bets full Kelly:**
- Real edge estimates are noisy. Overestimating the edge by even a little turns Kelly into ruin.
- Full Kelly drawdowns are *brutal* — 50–60% drawdowns are normal.
- Practical use: **half-Kelly or quarter-Kelly**. Cuts long-run growth ~25% but slashes drawdown variance.

**Discrete version (for trading with stop/target):**

> **f* ≈ Edge / Variance** — for small edges, Kelly fraction ≈ expectancy in R divided by variance of R-outcomes.

For most retail traders with imperfect edge estimates, 0.5–2% per trade is well below quarter-Kelly and the right default. Kelly tells you the *ceiling*, not the *recommended*.

---

## 5. Stop-loss placement

A stop is where you've been *proven wrong*, not where you start to feel bad.

### Stop methods

| Method | How | When to use |
|---|---|---|
| **Structural** | Below recent swing low (long) / above swing high (short), with a small buffer | Always preferred — respects how the market actually moves |
| **ATR-based** | Entry − k × ATR(n) | When no clear structure; also for systematic systems |
| **Percentage** | Entry × (1 − x%) | Crude; only as a last resort or for very long-term positions |
| **Volatility chandelier** | Highest high (in long) − k × ATR — a trailing version of ATR stop | Trend-following exits |
| **Time stop** | Exit after N bars regardless of price | When the thesis is time-bounded (e.g., earnings play) |
| **Indicator-based** | Cross of MA, Parabolic SAR flip, ADX drop | Combine with structural — never as sole stop |

### Stop discipline rules

- **Place the stop the moment you enter.** Markets don't wait for you to set up the order.
- **Stops move only toward price** (trailing in profit). Never widen.
- **Honor it without thinking.** Hesitation on a single stop costs more than every "saved" stop combined.
- **Stop distance determines size, not the reverse.** If a setup requires a 12% stop, you do not enlarge the stop to fit a position — you shrink the position to fit the stop, or you skip the trade.

### Stop hunts

Round numbers, prior swing highs/lows, and obvious chart levels attract stops. Algorithms know this and probe them. Defenses:
- Place stops at a small offset from the obvious level (e.g., 0.3% beyond a swing low, not on it).
- Don't use mental stops in volatile markets.
- For longer-term positions, accept some intraday stop-hunt risk in exchange for not being whipsawed.

---

## 6. Drawdown math — the killer

The asymmetry of drawdowns is what destroys traders:

| Drawdown | Gain required to recover |
|---|---|
| 10% | 11.1% |
| 20% | 25.0% |
| 30% | 42.9% |
| 40% | 66.7% |
| 50% | 100.0% |
| 60% | 150.0% |
| 70% | 233.3% |
| 80% | 400.0% |

**This is why position sizing matters more than picking the next big winner.**

A trader risking 5% per trade who hits 10 losses in a row (entirely plausible in a 50% win-rate system over a few months) loses ~40% and needs to make 67% just to break even. A trader risking 1% per trade has a 9.6% drawdown — annoying, recoverable.

### Max acceptable drawdown

A common rule:
- Personal account: 20% max drawdown → stop, reassess.
- Funded account: usually 5–10% hard cap from prop firms.
- Risk-of-ruin formulas exist (Vince, Tharp) but the practical answer is: if you can't survive a 30% drawdown psychologically, you must size for ≤20%.

### Tail risk

Real return distributions have *fat tails* (extreme moves more frequent than a Gaussian predicts). Black swans (1987 crash, 2010 flash crash, 2020 COVID crash, 2022 LUNA, etc.) are not "100-year events" — markets see one every few years. Plan as if a 10× ATR overnight move is possible (because it is).

---

## 7. Correlation-aware sizing

Risking 1% on 5 highly correlated trades = ~5% portfolio risk on one bet.

Crude correction:

> **Effective risk = sum of position risks × √(1 + (n−1) × ρ)**

Where ρ is average pairwise correlation and n is number of positions. At ρ=1, n correlated 1% positions = n% risk; at ρ=0, ≈ √n %.

Practical rules:
- Cap total open risk at 5–6% of equity across all positions.
- Cap sector risk at 2× single-trade risk.
- Treat highly correlated longs (e.g., 5 semiconductor stocks) as effectively one trade for sizing.
- During market stress, all correlations move toward 1 — assume correlations will be higher when it matters most.

---

## 8. Trading psychology

The math above is necessary but not sufficient. Real money runs through real emotions.

### The named failure modes

- **Revenge trading.** Doubling up after a loss to "get it back". Always destroys.
- **FOMO.** Chasing a move because it's "already moving". Late, no edge, wrong R:R.
- **Tilt.** A series of losses produces irrational over-trading. Stop after N consecutive losses or X% daily drawdown — non-negotiable, written rule.
- **Hope.** Holding a loser past the stop because "it'll come back". The reason most accounts die.
- **Over-confidence after a win streak.** The market's gift to humility.
- **Sunk-cost / averaging down a loser.** Adding to losers without a planned, sized "add" thesis. The opposite of pyramiding winners.
- **Recency bias.** Letting the last 5 trades dominate your strategy belief. The last 5 trades are *noise*.

### Defenses

- **Predefine the rules and write them down.** A rule isn't a rule unless it survives stress.
- **Trade journal:** every trade, every screenshot, every emotion tagged. Read it monthly.
- **Daily loss limit and daily trade cap.** Hit it → done for the day.
- **Cool-off period after big wins/losses.** Walk away for an hour minimum.
- **Detach from per-trade P&L.** Identify with the *process*, not the *outcome*. A correctly-executed losing trade is a success; a sloppily-executed winning trade is a failure (it teaches the wrong lesson).

### The position-sizing emotional test

If you cannot watch your position size, breathe normally, and walk away from the screen for an hour — you're too big. Size down until you can. The right size feels boring.

---

## 9. The pre-trade checklist

Tape this to your monitor:

1. **What's the higher-timeframe trend?** Up / Down / Sideways
2. **What regime are we in?** Trending / Ranging / Volatile
3. **What's the setup?** (Name it. If you can't, there isn't one.)
4. **Where's the entry trigger?** Specific price / event / close.
5. **Where's the stop?** Specific price. Risk per share?
6. **Where's the first target?** R-multiple at first scale.
7. **Where's the invalidation level?** Beyond which the thesis is dead.
8. **Position size?** From (risk per trade) / (risk per share). Round down.
9. **Is current open risk + this trade ≤ portfolio risk cap?** If no, skip.
10. **What is my emotion right now?** If "I need this trade" or "I just lost on X", walk away.

Three minutes of checklist saves three months of recovery.
