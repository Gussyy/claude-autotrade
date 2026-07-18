# Macro & Factor Investing

A single-stock thesis lives inside a macro environment. And the academic literature has shown that systematic exposures (factors) explain most of the return variance across diversified portfolios. This file covers both layers.

## Table of contents
1. The business cycle
2. Sector rotation
3. Interest rates as the master variable
4. Inflation and pricing power
5. Currency considerations
6. The Fama-French factor model
7. Momentum, quality, low-vol, and the factor zoo
8. Why "value" had a tough run
9. How to use factors in portfolio design
10. Macro red flags to monitor

---

## 1. The business cycle

Economies move through reasonably identifiable stages. The implications for assets are well-documented.

### The four stages

| Stage | Macro signs | Equities | Bonds | Best sectors |
|---|---|---|---|---|
| **Early cycle / recovery** | GDP recovering, unemployment falling, rates low and falling, credit re-opening | Strong | OK | Consumer Discretionary, Financials, Industrials, Small-cap, Tech |
| **Mid cycle / expansion** | Steady growth, full employment, rates rising, inflation modest | Best total returns; growth and quality lead | Headwind as rates rise | Tech, Communications, Industrials |
| **Late cycle** | Inflation rising, central banks tightening, yield curve flattening | Defensive bias | Volatile | Energy, Materials, Healthcare, Consumer Staples |
| **Recession / contraction** | GDP falling, unemployment rising, rates being cut, credit stressed | Weak; quality and defensives outperform | Long-duration helps as rates fall | Consumer Staples, Healthcare, Utilities, Treasuries |

### How to roughly identify the stage

- **Yield curve** (10y minus 2y or 10y minus 3-month). Steep = early cycle. Inverted = often precedes recession by 6–24 months.
- **PMI / ISM** indices. >50 = expansion; trending up = early/mid; <50 = contraction.
- **Unemployment rate trend.** Bottoming = late cycle.
- **Credit spreads** (HY vs Treasuries). Tight = complacency, late cycle. Widening = stress.
- **Earnings revision breadth.** Positive revisions outnumbering negative = expansion. Reverse = contraction.

### Caveats

- The cycle is not clean. Many false signals (the famous "the yield curve has predicted 12 of the last 8 recessions").
- Cycles vary in length and depth. The post-GFC cycle (2009–2020) was the longest in modern US history.
- Don't trade *only* on the cycle. Use it as context, not as a single trigger.

---

## 2. Sector rotation

Different sectors lead and lag in different cycle stages.

### The cyclical–defensive spectrum

- **Highly cyclical** (sensitive to economic activity): Consumer Discretionary, Financials, Industrials, Materials, Energy.
- **Defensive** (relatively stable demand): Consumer Staples, Healthcare, Utilities, Telecom.
- **Mixed**: Tech (some defensive subsectors, some growth-cyclical), Real Estate (rate-sensitive).

### Classic rotation map (Stovall / Sam Stovall)

```
Bottom (recession trough) → Early expansion → Mid expansion → Late expansion → Slowdown → Recession
   Financials                 Technology         Industrials      Energy       Staples     Utilities
   Cons. Discretionary       Cons. Disc.        Materials        Materials    Healthcare   Healthcare
   Transports                Industrials         Energy           Staples       Telecom    Staples
```

This is a rough template; real sector behavior varies cycle to cycle.

### Practical use

- For top-down investors: tilt exposure toward the sectors favored by the current stage; underweight those facing headwinds.
- For bottom-up investors: be aware that even a great single stock can lag for years if its sector is in disfavor.

---

## 3. Interest rates as the master variable

If you only watch one macro variable, watch real interest rates. Almost everything that matters to equity valuation derives from them.

### Why rates matter

The DCF formula has the discount rate in the denominator. A 1% rise in the discount rate cuts the present value of distant cash flows substantially. The longer-duration the cash flows, the more rate-sensitive the asset.

- **Long-duration equities** (high-growth tech, biotech, anything without near-term FCF): most rate-sensitive. Rate cuts boost them; rate hikes punish.
- **Short-duration equities** (banks, energy, value, dividend stocks): less rate-sensitive in valuation, but earnings can benefit directly (banks earn more on assets when rates rise).

### Real vs nominal rates

Real rate = nominal − inflation. The real rate is what matters economically.

- **Real rates low / negative** (post-GFC, post-COVID): risk assets boom, "growth at any cost", high multiples.
- **Real rates high** (1980s, 2022–2024): risk assets compress, value outperforms growth, multiples compress.

### Yield curve interpretation

- **Steep curve:** market expects growth/inflation ahead. Banks earn more (borrow short, lend long). Risk-on.
- **Flat curve:** late cycle, growth slowing.
- **Inverted curve:** market expects rate cuts ahead, often because growth is rolling over. Historical pre-recession signal.

---

## 4. Inflation and pricing power

Inflation revalues every cash flow. Businesses with **pricing power** (ability to raise prices in line with or above inflation) preserve real value. Businesses without it see real margins compress.

### Indicators of pricing power

- **Gross margins stable or rising in inflationary periods.** The acid test.
- **Brand strength** with inelastic demand (tobacco, luxury, certain CPG).
- **Mission-critical, low-cost-of-product products** (a $50/month subscription baked into a $50M IT budget barely matters; raising it 10% is invisible).
- **Regulated returns** (utilities can pass through costs to a degree, but with lag).
- **Variable cost structure** that scales with selling prices (commodity producers, somewhat).

### Inflation winners and losers

- **Winners** in moderate inflation: pricing-power businesses, real-asset owners (real estate, infrastructure), commodity producers, banks (depending on yield curve shape).
- **Losers**: long-duration unprofitable growth, fixed-rate lenders, capital-intensive businesses without pricing power.

### Hyperinflation: a different game

In severe inflation (>20%/year), the playbook changes — equities outperform cash but underperform real assets and hard currencies. Most modern portfolios haven't been tested in hyperinflation; emerging-market history (Turkey, Argentina, Venezuela) is the reference set.

---

## 5. Currency considerations

For investors with mixed-currency portfolios (US investor buying Thai or HK stocks; Thai investor buying US):

- **Local returns ≠ home-currency returns.** A 20% gain in THB on a SET position is wiped out by a 20% THB depreciation vs USD if measured in USD.
- **Hedging:** institutional investors often hedge currency risk via forwards or futures. Costs ~ interest rate differential.
- **Natural hedges:** companies with revenue and costs in the same currency are naturally hedged. A Thai exporter selling in USD with THB cost base benefits from THB weakness.
- **Carry trades:** borrowing in low-rate currencies to invest in high-rate is profitable in calm periods, ruinous in crises (2008 yen unwinds).
- **EM currency dynamics:** sensitive to commodity prices, USD strength, and capital flows. THB, MYR, IDR all behave roughly as "risk-on" currencies.

---

## 6. The Fama-French factor model

Beyond CAPM (which uses only market beta), Fama & French (1992, 1993) found two more systematic return drivers.

### Fama-French 3-factor model

> **R_i − R_f = α_i + β_i (R_m − R_f) + s_i × SMB + h_i × HML + ε**

Where:
- **MKT = R_m − R_f**: market excess return.
- **SMB (Small Minus Big):** return of small caps minus large caps. Small-cap premium.
- **HML (High Minus Low):** return of high book-to-market (value) minus low book-to-market (growth). Value premium.

### Fama-French 5-factor model (2015)

Added:
- **RMW (Robust Minus Weak):** profitability factor — high-profitability stocks vs low.
- **CMA (Conservative Minus Aggressive):** investment factor — conservative investors (low CapEx growth) vs aggressive.

### Carhart 4-factor (1997)

FF3 + **MOM (momentum):** past-winners minus past-losers (12-month, skip last month).

### What does this mean practically?

Most of the cross-sectional return variation among diversified portfolios is explained by exposure to these factors — not by stock-picking skill. A long-only "value" fund mostly captures the HML factor exposure; an "alpha" beyond that is rare.

The implication for investors:

- Be honest about whether your "edge" is just factor exposure.
- Tilt the portfolio toward factors with historical premiums (value, profitability, momentum, size, quality).
- Diversify across factors — they have different drawdown cycles.

---

## 7. The factor zoo

Academic literature has identified hundreds of "anomalies"; many are likely data-mined. The robust factors (replicated, tested out-of-sample, theory-supported) are:

| Factor | Definition | Historical premium | Where it's strong |
|---|---|---|---|
| **Value** | Low P/B, low P/E, low P/CF | ~3–4%/yr long-run | Cheaper markets (EM), small caps |
| **Momentum** | Past 12-1 month winners | ~6–8%/yr long-run | All markets, ex-Japan |
| **Quality** | High ROE, low debt, stable earnings | ~3–4%/yr | All markets |
| **Size** | Small caps | ~2–3% (weakened post-1980) | Cleaner in emerging markets |
| **Low volatility** | Low past volatility / beta | ~2–3% Sharpe-adjusted | All markets (puzzle vs CAPM) |
| **Investment** | Conservative CapEx growth | ~2–3% | US and global |
| **Profitability** | High GP / Assets (Novy-Marx) | ~2–4% | US |

### Why factors exist

Two camps:
- **Risk-based:** factors compensate for some risk not captured by market beta (e.g., value stocks are more distress-prone).
- **Behavioral:** factors arise from systematic mispricing (e.g., investors over-extrapolate growth → growth becomes overpriced → value outperforms in the long run).

In practice both explanations have evidence; neither is fully satisfactory.

---

## 8. Why value had a tough run (2010–2020)

A decade in which a $1 in cheap stocks underperformed $1 in glamour stocks badly. Hypotheses:

- **Real rates collapsed**, making distant cash flows hugely valuable → growth/long-duration won.
- **Mega-cap tech achieved unprecedented moat economics** (network effects, software margins, distribution scale).
- **Buybacks at high multiples** flattered growth EPS.
- **Passive flows** disproportionately bid up large caps.
- **Value's classic metric (book value)** measures less of the modern economy (intangibles, brand, IP not on balance sheet).

The lesson is not "value is dead". It is:
- Single-factor exposure can have multi-year drawdowns even if the long-run premium is real.
- Updating the value definition (using FCF, EV/EBITDA, profitability-weighted value) often improves robustness.
- Combining factors (quality + value + momentum) is more durable than any single factor.

Value snapped back hard in 2022 with the rate-rise regime change — a reminder that factor cycles are real and you must hold through them.

---

## 9. How to use factors in portfolio design

### For active stock-pickers

- Be aware which factors your picks are tilted toward.
- Don't double-count: if your "deep value" picks all carry low book-to-market, you're long HML — not adding stock-specific alpha.
- Use factor-attribution analysis (regress portfolio returns on factor returns) to see what's actually driving performance.

### For passive / systematic investors

- Tilt the core portfolio toward proven factors (e.g., 40% market + 20% value + 20% quality + 20% momentum). This is the philosophy of "smart beta" / factor ETFs.
- Rebalance annually to maintain factor exposures.
- Accept that any single factor will have multi-year drawdowns.

### Practical product expressions

- **Value:** P/B, EV/EBITDA, dividend yield-tilted ETFs (US: IUSV, VTV, RPV; global: international value ETFs).
- **Quality:** QUAL, IUSQ, MSCI Quality factor.
- **Momentum:** MTUM, IUMO.
- **Multi-factor:** factor-blend ETFs (LRGF, ISCF) and many active mutual funds.

---

## 10. Macro red flags to monitor

A short list to watch for regime changes — not for timing the market but for adjusting risk:

- **Yield curve inversion** of the 10y-3m spread (the cleanest leading indicator; 6–24 month lead).
- **High-yield credit spreads widening** sharply.
- **Sharp dollar moves** (DXY trending up indicates EM and risk-asset pressure).
- **Earnings revision breadth turning negative.**
- **Layoffs accelerating** in tech, finance, real estate.
- **Bank lending standards tightening** (Fed Senior Loan Officer survey).
- **Commodity stress** (oil drop ≥30%, copper falling, gold rising on real-rate moves).
- **Volatility regime change** (VIX persistently above 25 = nervous market).
- **Politically-driven shocks**: tariff escalations, sanctions, regulatory crackdowns (tech 2018–2021, China property 2021–2023).

For long-term investors, none of these is an automatic sell signal. They are *raise-cash-and-list-watchlist* signals — the moment to slow new buying, rebalance, and have shopping lists ready for the next opportunity.

---

## A two-line macro summary every quarter

You should be able to write:
1. **Where are we in the cycle?** Early / mid / late / recession. Evidence?
2. **What's the rate / inflation / dollar regime?** Easing or tightening? Up or down?

That's enough macro to apply at the stock level. Anything more becomes forecasting, and forecasting macro is a separate discipline that experts also struggle with.
