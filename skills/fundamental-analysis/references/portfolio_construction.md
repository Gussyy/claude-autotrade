# Portfolio Construction

A great single-stock idea poorly sized in a poorly built portfolio still produces mediocre outcomes. Portfolio construction is what converts individual edges into long-term wealth.

## Table of contents
1. Why diversification matters (and what it actually does)
2. Modern Portfolio Theory & the efficient frontier
3. CAPM and its limits
4. Concentration vs diversification — the philosophical debate
5. Position-sizing methods
6. Equal weight vs cap weight vs risk parity
7. Rebalancing
8. Tax-aware investing
9. The core-satellite framework
10. A practical portfolio template

---

## 1. Why diversification matters (and what it actually does)

The mathematical insight (Markowitz 1952): combining uncorrelated assets reduces portfolio volatility *without* sacrificing expected return. This is the *only* free lunch in finance.

> **Portfolio variance with N equally-weighted assets:**
> σ²_p = (1/N) × σ̄² + (1 − 1/N) × cov̄
>
> As N → ∞, portfolio variance → average covariance.

Two implications:

- **Diversification reduces idiosyncratic risk** (single-name disasters). After ~20–30 uncorrelated stocks, you've captured most of the diversification benefit.
- **Diversification does not reduce systematic risk** (market crashes, rate shocks). The market beta remains.

### When diversification fails

- **In crises, correlations rise toward 1.** "Stocks-bonds-commodities all down together" happens in extreme stress (2008, March 2020). The diversification you counted on disappears just when you need it.
- **Hidden correlations.** Owning 20 different tech stocks with different tickers is owning *one* exposure five different ways.

The cure for both: diversify across *factors* (size, value, quality, momentum), *sectors*, and *asset classes* (equity, bonds, real assets, possibly some alternatives). True orthogonal exposures, not 20 versions of the same trade.

---

## 2. Modern Portfolio Theory & the efficient frontier

### Mean-variance optimization (Markowitz)

Given:
- Expected returns for each asset: μ_i
- Variance and covariances: σ²_i, σ_ij
- Constraint: weights sum to 1, optionally no shorting

You can compute the portfolio with maximum expected return for any given level of variance, or equivalently, minimum variance for any given expected return. The locus of these optimal portfolios is the **efficient frontier**.

### The Sharpe ratio

> **Sharpe = (R_p − R_f) / σ_p**

Risk-adjusted return. The **tangency portfolio** is the point on the efficient frontier with the highest Sharpe ratio.

With a risk-free asset, the entire efficient frontier becomes the straight line from R_f through the tangency portfolio — the **Capital Allocation Line** (CAL).

### The CAL and personal risk preference

You don't pick a portfolio on the efficient frontier per se; you pick how much risk-free vs tangency portfolio you hold. A risk-averse investor: more bonds. Risk-tolerant: more tangency portfolio. Even more aggressive: leveraged tangency portfolio.

### What MPT actually delivers — and doesn't

- **Delivers:** the math of diversification, the Sharpe ratio as a measure, the conceptual framework.
- **Doesn't deliver:** good portfolios in practice. The optimizer is very sensitive to inputs (μ, σ, ρ), all of which are estimated with huge error. "Optimal" portfolios from raw historical inputs are usually concentrated, leveraged messes that don't work out-of-sample. (See Michaud's "error maximization" critique.)

### Practical use of MPT

- As a conceptual frame, essential.
- As a literal optimizer, requires constraints (max position size, max sector weight, regularization) to be tolerable.
- Black-Litterman and other variants help by introducing prior beliefs.
- Many practitioners use mean-variance only as a sanity check, sizing on simpler rules.

---

## 3. CAPM and its limits

> **E(R_i) = R_f + β_i × (E(R_m) − R_f)**

The Capital Asset Pricing Model says: each asset's expected return is determined by its beta to the market. Higher beta = higher expected return.

### Where CAPM works

- As a rough benchmark for cost of equity in DCF valuation.
- For understanding directional risk relationships.

### Where CAPM fails empirically

- **Low-beta stocks earn higher returns than CAPM predicts.** (The low-vol anomaly.)
- **High-beta stocks earn lower returns than predicted.**
- **Value, momentum, quality, and other factors are not captured by beta alone.**

This is why multi-factor models (Fama-French, Carhart, FF5) supplanted CAPM in serious academic and practical work. See `macro_factors.md`.

### Beta estimation in practice

- Regress 2–5 years of weekly excess returns of the stock vs the market index.
- For smaller / less-liquid names, betas estimated this way are noisy. Sometimes "industry beta" (the median beta of comparable firms) is more stable.
- Damodaran's industry betas (online, free, updated quarterly) are a good reference set.

---

## 4. Concentration vs diversification

The most contested debate in portfolio construction.

### The case for concentration

- **Buffett, Munger, Klarman, Lynch:** "Diversification is protection against ignorance." If you really understand a few businesses, concentrate.
- **Empirical:** most of an investor's lifetime return comes from a handful of multi-baggers. Diversifying away from your best ideas dilutes returns.
- **Conviction-weighted:** position size should reflect conviction × edge × margin of safety.
- **Practical pattern:** 8–25 positions, top 5 holdings 40–60% of the book.

### The case for diversification

- **Most investors are wrong more often than they think.** Diversification protects against overconfidence.
- **Statistical:** with realistic edge (5–10% above market), N=30 positions is well-justified.
- **Tail risk:** a single fraud, accounting blowup, or regulatory hammer can destroy a concentrated position.
- **Behavioral:** concentration causes anxiety, anxiety causes errors.
- **Practical pattern:** 30–100 positions, no single position over ~5%.

### A middle-ground frame

Concentration when:
- You have real, durable edge (not just narrative).
- The business is high-quality and well-understood (you can hold through volatility).
- Position size has been earned by performance over time, not assigned at outset.

Diversification when:
- Edge is statistical (factor exposure, momentum, mean-reversion).
- You're early in your investing learning curve.
- You can't watch positions closely.
- You want lower drawdowns and steadier compounding.

A reasonable default for most retail investors: **15–30 positions, max ~5% in any single name, max ~25% in any sector**.

---

## 5. Position-sizing methods

### Conviction-weighted (top-down for stock pickers)

Assign each holding to a conviction tier:
- **Highest conviction (top 5):** 8–12% each.
- **Medium conviction (next 10):** 3–6% each.
- **Lower conviction / starter positions (rest):** 1–3% each.

Total ~25 positions, top-5 = ~50%.

### Kelly-adjusted

For an edge with probability p of winning b dollars and probability (1-p) of losing 1 dollar:

> **f* = (p × b − (1 − p)) / b**

For equity positions, this is usually 5–15% — well above the 1–3% retail risk-per-trade rule for traders, because the loss is bounded (downside isn't typically -100% on diversified equities). But:

- Estimate of edge is noisy. Use **half-Kelly** or **quarter-Kelly** to compensate.
- Even quarter-Kelly often gives concentrated portfolios. Cap by a max position rule.

### Volatility-targeted

Target a portfolio volatility (e.g., 15%/yr), then size each position so its contribution to portfolio vol is roughly equal:

> **Weight_i ∝ 1 / σ_i** (then normalize, then apply correlation adjustment)

This naturally underweights very volatile stocks (e.g., small-cap biotech, leveraged plays) and overweights stable ones.

### Equal-weight (the no-judgment default)

Pick N stocks, hold each at 1/N. Surprisingly hard to beat — for a long horizon, equal-weight S&P 500 has historically outperformed cap-weighted, despite higher turnover, due to mean-reversion and small-cap-tilt effects.

---

## 6. Equal weight vs cap weight vs risk parity

### Cap weight (the index default)

Hold each asset at its market-cap proportion. Pros: zero rebalancing, low cost, automatically follows market consensus. Cons: heavy concentration in mega-caps; biased toward whatever's currently expensive.

### Equal weight

As above — modest historical edge over cap weight, at the cost of higher turnover.

### Risk parity

Allocate so each asset contributes the same volatility:

> **Weight_i × σ_i = constant for all i**

Bridgewater's All Weather popularized this in multi-asset portfolios. The math says: heavy bonds (low vol) get high allocation, equities (high vol) get lower allocation. Usually levered up to target portfolio volatility.

Tradeoffs:
- Strong historical performance, especially through 2009–2020.
- Vulnerable to *correlated* equity-bond drawdowns (2022, when stocks and bonds fell together).
- Requires leverage for competitive returns vs all-equity, which adds tail risk.

### Implementation choice for most retail investors

- **Cap-weight broad indices** for the passive core (S&P 500, MSCI ACWI, total US bond).
- **Equal-weight or factor-tilted** for satellite positions.
- **Risk parity** only if you understand the leverage and rebalancing dynamics.

---

## 7. Rebalancing

Rebalancing — selling what's grown to over-allocation, buying what's lagged — is *another* free lunch. Empirically improves risk-adjusted returns ~0.2–0.5%/yr depending on method, because it forces "buy low, sell high" mechanically.

### Methods

- **Calendar-based:** rebalance every quarter, semi-annually, or annually. Simple. Tax-inefficient if very frequent in taxable accounts.
- **Tolerance-band:** rebalance when an asset drifts more than X% (absolute) or Y% relative from target. Less mechanical activity, captures big moves.
- **Tax-managed:** rebalance via new contributions / withdrawals where possible; harvest tax losses when rebalancing in taxable accounts.

### Best practice for most retail

- Annual rebalancing for taxable accounts (minimizes turnover, captures most benefit).
- Quarterly or upon drift in tax-advantaged accounts.
- Use cash flows (dividends, contributions) to rebalance preferentially before selling.

---

## 8. Tax-aware investing

For taxable investors, after-tax return is what matters.

### Asset location

Place tax-inefficient holdings in tax-advantaged accounts:
- **Tax-advantaged (IRA, 401k, Roth):** bonds, REITs, high-turnover strategies, high-dividend stocks.
- **Taxable:** broad-market equity ETFs (low turnover), individual stocks held >1 year, municipal bonds.

### Long-term vs short-term capital gains

In the US: long-term (>1 year holding) taxed 0–20%; short-term taxed as ordinary income (10–37%). The difference is enormous.

- A 1-year-and-1-day holding rule is one of the cheapest "alphas" available.
- Buy with intent to hold beyond 1 year; sell before only with strong reason.

### Tax-loss harvesting

Sell losers to realize losses, offset gains. Replace with similar-but-not-identical exposure to maintain market exposure (mind the wash-sale rule — 30 days before/after).

### Foreign tax credits

Dividends from foreign stocks may have withholding tax paid in the source country. US investors can typically claim a foreign tax credit. Mind the tax-treaty rates (Thailand US treaty: 15% on dividends; without treaty 30%).

### Cost basis & lot selection

Specify lots at sale to manage realized gains. Highest-cost lots first (HIFO) minimizes current taxes; specific identification gives flexibility.

---

## 9. The core-satellite framework

A widely-used structure:

- **Core (60–80%):** broad-market index funds for tax-efficient, low-cost, factor-exposed equity exposure. Typically MSCI ACWI or US Total Market + International + Bonds.
- **Satellite (20–40%):** active or factor-tilted positions where you believe you have edge.

This captures market returns reliably while allowing active bets without betting the whole portfolio on your stock-picking skill.

Common core/satellite splits:
- **Conservative retiree:** 30% bonds, 40% global equity index, 20% income/dividend, 10% alternatives.
- **Accumulation-phase young investor:** 80% global equity index (US + international), 10% factor tilts (small-cap value, quality), 10% individual stocks or thematic.
- **Active stock-picker who wants index ballast:** 50% index core, 50% 15–25 individual stocks.

---

## 10. A practical portfolio template

For an investor with $X to invest over a 20-year horizon, no special tax situation:

```
EQUITY (70-90% of portfolio):
  - Global equity index (cap-weighted ACWI or US+International):  50-70%
  - Quality / momentum / value factor tilts:                       0-15%
  - Individual stock convictions (high-quality compounders):       0-25%
    - 8-25 names; top 5 are biggest positions; no name >7%

FIXED INCOME (5-25%):
  - Investment-grade core bonds (1-10y maturity):                  5-15%
  - Short-duration / cash for opportunities:                       0-10%

REAL ASSETS / ALTERNATIVES (0-15%):
  - REITs (in tax-advantaged accounts):                            0-10%
  - Commodities or gold (inflation hedge):                         0-5%

Rebalance annually. Reinvest dividends. Add new money preferentially
to under-weighted buckets.
```

### Adjustments by life stage

- **20s–30s (long horizon, human capital is bond-like):** equity-heavy (85–90%), small bond allocation, accept volatility.
- **40s–50s:** start tapering equity exposure (75–85%), build cash for opportunities and emergencies.
- **60s+:** based on income needs, reduce equity exposure (50–70%) but don't go too defensive — 30-year retirements need real growth.

### Don't overthink

The biggest mistakes in portfolio construction are not "wrong allocation". They are:
- Panicking at the bottom and selling.
- Chasing the hot thing after it's run.
- Tinkering too often.
- Not saving enough.
- Holding too much in employer stock.
- Trying to be clever when boring would have worked.

A boring, low-cost, diversified portfolio that you actually stick with beats a "perfect" portfolio you abandon during the next bear market. *Consistency dominates optimization.*

---

## The two-line portfolio review

Every quarter:
1. **Am I within my target allocations?** If drift >5% on any major bucket, rebalance.
2. **Have any thesis breaks happened?** Re-underwrite individual positions. Sell if thesis is broken; trim if valuation is full; add if better discount appeared.

That's enough portfolio management to beat 90% of retail investors over decades.
