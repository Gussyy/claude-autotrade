# Valuation — what is the business actually worth?

There is no single "correct" intrinsic value, only a range of plausible values under defensible assumptions. The job is triangulation: run multiple methods, see where they converge, demand a margin of safety on the conservative end.

## Table of contents
1. The conceptual definition of intrinsic value
2. Discounted Cash Flow (DCF)
3. Dividend Discount Model (DDM)
4. Multiples valuation
5. Residual income / EVA
6. Sum-of-the-parts (SOTP)
7. Asset-based / replacement value / net-net (Graham)
8. Reverse DCF
9. Scenario analysis & sensitivity
10. Common DCF errors

---

## 1. The conceptual definition

> **Intrinsic Value = present value of all future cash flows the owner will receive, discounted at an appropriate rate for risk.**

That's it. Every valuation technique is a method to estimate this number under different assumptions about *what* the cash flows look like and *what* the discount rate should be.

This means:
- A growing business is worth more if cash flow growth lasts longer.
- A higher-quality business is worth a higher multiple because its discount rate is lower (less uncertainty about future cash).
- A capital-light business is worth more per dollar of revenue because more revenue converts to free cash.

---

## 2. Discounted Cash Flow (DCF)

The most rigorous method, and the most easily abused.

### FCFF (free cash flow to the firm) DCF

The standard. Independent of capital structure:

> **FCFF = EBIT × (1 − tax rate) + D&A − CapEx − ΔWorking Capital**
>
> **EV = Σ FCFF_t / (1 + WACC)^t  +  Terminal Value / (1 + WACC)^N**
>
> **Equity Value = EV − Net Debt − Minority Interests + Investments in associates**

Where:
- WACC = weighted average cost of capital (see below).
- N = explicit forecast horizon (commonly 5 or 10 years).
- Terminal value = value of cash flows beyond N.

### FCFE (free cash flow to equity) DCF

Used when capital structure changes meaningfully or for financials:

> **FCFE = NI + D&A − CapEx − ΔWC − Net debt repayment**
>
> **Equity Value = Σ FCFE_t / (1 + Cost of Equity)^t  +  TV / (1 + Ke)^N**

For banks/insurers, dividend discount or residual income work better than FCFE because of regulatory-capital constraints.

### WACC formula

> **WACC = (E/V) × Ke + (D/V) × Kd × (1 − tax rate)**

Where:
- E, D = market value of equity, debt; V = E + D.
- Ke = cost of equity (CAPM: Rf + β × ERP).
- Kd = cost of debt (use after-tax: Kd × (1 − t)).

### Cost of equity (CAPM)

> **Ke = Rf + β × ERP**

- **Rf** = risk-free rate (10-year Treasury for USD investments; equivalent local sovereign).
- **β** = beta vs the market index, typically estimated by regression of 2–5 years of weekly returns.
- **ERP** = equity risk premium. Typical estimates: 4–6% (developed markets); 6–10% (emerging markets, country-risk-adjusted).

For Thailand: typical Ke = 8–12%. For US: 8–11%. For HK/CN A-shares: 9–13% (higher country risk premium).

### Terminal value methods

Two common approaches:

**1. Perpetuity growth (Gordon):**

> **TV_N = FCFF_{N+1} / (WACC − g)**

Where g = perpetual growth rate. Constrain: g ≤ long-run nominal GDP growth (2–4% for developed markets; never above WACC).

**2. Exit multiple:**

> **TV_N = EBITDA_N × exit EV/EBITDA multiple**

Use peer-trading or long-run sector average. Sanity-check this against the implied perpetuity growth.

### The DCF assumption set

A complete DCF has these inputs. Be transparent about each.

1. **Revenue growth rates** (year by year, fading over horizon).
2. **Operating margin path** (current, peak, terminal).
3. **CapEx as % of revenue** (current, terminal).
4. **Working capital as % of revenue.**
5. **Tax rate** (effective vs statutory).
6. **Terminal growth rate.**
7. **WACC** (and its sub-components).

### Terminal value dominance

In most DCFs, terminal value is **60–80%** of total intrinsic value. This means your TV assumptions matter more than your near-term forecasts. The honest implication: DCFs are most useful for **mature, predictable businesses**. For early-stage / high-growth, DCFs are educated guesses dressed up in math.

---

## 3. Dividend Discount Model (DDM)

For mature, dividend-paying companies (REITs, utilities, telcos, big banks).

### Gordon Growth (1-stage)

> **P = D_1 / (Ke − g)**

Where D_1 = next year's dividend, g = perpetual growth.

A 4% dividend growing at 3% with 9% cost of equity:
> P = 4 / (0.09 − 0.03) = 66.67

### Two-stage DDM

Higher growth for first N years, lower growth thereafter:

> **P = Σ D_t / (1+Ke)^t  +  [D_{N+1} / (Ke − g_terminal)] / (1+Ke)^N**

### Three-stage DDM

Adds a transitional fading-growth period.

### When DDM works

- Stable payout ratio (>50% of earnings paid as dividends).
- Predictable, growing dividend history.
- Mature industries.

### When it doesn't

- Companies that don't pay dividends (Berkshire, Amazon, most growth).
- High variability in payout.
- Heavy share buybacks (which are economically similar to dividends but not captured by DDM).

A general fix: **shareholder yield** = (dividends + buybacks − issuance) / market cap. Plug this into a modified DDM-style discounting.

---

## 4. Multiples valuation

Faster than DCF, embeds market consensus, useful for cross-checks.

### Equity multiples

| Multiple | Formula | Use case | Caveats |
|---|---|---|---|
| **P/E** | Price / EPS | Universal screening | Sensitive to one-time items, capital structure |
| **Forward P/E** | Price / next-year EPS | More relevant than trailing | Depends on consensus accuracy |
| **PEG** | P/E ÷ EPS growth rate | Growth-adjusted P/E | Breaks for very high or low growth |
| **P/B** | Price / Book Value | Financials, asset-heavy | Less useful for asset-light businesses |
| **P/FCF** | Price / FCF per share | Avoids accrual games | Lumpy CapEx distorts year-to-year |
| **P/S** | Price / Sales per share | Loss-making companies; pricing power | Margins matter — same P/S can be cheap or expensive |
| **Dividend yield** | Dividend / Price | Income securities | High yield often = market saying cut coming |

### Enterprise value multiples

EV-based multiples are capital-structure independent. EV = Market Cap + Debt − Cash + Minority Interest + Preferred.

| Multiple | Formula | Use case |
|---|---|---|
| **EV/EBITDA** | EV / EBITDA | Cross-capital-structure comparisons, M&A |
| **EV/EBIT** | EV / EBIT | Like EV/EBITDA but penalizes capital-heavy |
| **EV/Sales** | EV / Revenue | Pre-profit growth companies |
| **EV/FCF** | EV / FCFF | The cleanest multiple (no accrual or structure noise) |

### How to use multiples honestly

- **Compare to peers, history, and the market.** A P/E of 25 is cheap if the stock historically trades at 35 and the industry trades at 30. Expensive if history is 15 and industry is 18.
- **Adjust for differences.** Higher growth → higher multiple. Higher ROIC → higher multiple. Lower leverage → higher multiple. Better business → higher multiple.
- **PEG with caveats.** PEG < 1 is a common "cheap growth" rule but breaks: at 50% growth a PEG of 1 implies P/E of 50, which is absurd for any but the highest-quality businesses. At 5% growth, PEG of 1 implies P/E of 5, which is usually too cheap (it's a "value trap" zone).
- **Be wary of trailing multiples on cyclicals.** Peak earnings × peak multiple is the classic trap.

### The Shiller P/E (CAPE) for indices/markets

> **CAPE = Price / 10-year average inflation-adjusted EPS**

For aggregate market valuation. Smooths the cycle. Long-run mean ~16 for the S&P 500; readings above 30 historically preceded weaker decade-forward returns.

---

## 5. Residual income / EVA

Useful when assets matter more than cash flow (banks, insurers), and as a cross-check on DCF.

> **Residual Income_t = NI_t − (Ke × Book Equity_{t−1})**
>
> **Equity Value = Book Equity_0 + Σ RI_t / (1+Ke)^t**

EVA (Economic Value Added) is the firm-level analog:

> **EVA = NOPAT − (WACC × Invested Capital)**

A company creates value only when it earns more than its cost of capital. EVA growth = value creation. Persistently negative EVA = value destruction.

---

## 6. Sum-of-the-parts (SOTP)

For conglomerates and diversified businesses, value each segment separately.

- Estimate revenue, margin, growth, and appropriate multiple for each segment.
- Apply segment-specific multiples (e.g., a software business gets EV/Sales of 5, a hardware business gets EV/EBITDA of 8).
- Sum, subtract net debt + corporate costs, adjust for cross-holdings, get equity value.

SOTP often reveals conglomerate discounts — the whole trades cheaper than the parts. Sometimes a thesis is "spin off X, multiple re-rates".

---

## 7. Asset-based & net-net (Graham)

Graham's deep-value approach for distressed/cyclical names.

### Book value

The accounting equity value. Useful for financials, less for IP/brand-heavy firms.

### Tangible book

Book value minus goodwill and intangibles. The downside floor under most circumstances.

### Net-net / Net Current Asset Value (NCAV)

Graham's "cigar-butt" approach:

> **NCAV = Current Assets − Total Liabilities**

Buy when **Price < 2/3 × NCAV per share**. The company is worth more dead than alive.

Net-nets are rare in developed markets today (mostly find them in Japan, Korea, Thailand small caps, and the occasional washed-out small cap elsewhere). They are a *very* different style from quality-compounding investing.

### Replacement value

What it would cost to rebuild the business from scratch. Useful for asset-heavy industries (steel, cement, telcos). Compare market cap to replacement value — significantly below = potential value.

### Liquidation value

If sold piece-by-piece in an orderly liquidation. A pessimistic floor.

---

## 8. Reverse DCF

Instead of estimating intrinsic value, ask: **what growth must the market be expecting to justify the current price?**

Method:
1. Take current stock price → market cap → enterprise value.
2. Plug in WACC, current FCF, terminal growth.
3. Solve for the FCF growth rate that makes the DCF equal current EV.

If that implied growth is plausible (e.g., 6% for a stable consumer business), the stock is fairly priced. If it requires 25%/year for 10 years for a mature business, the market is exuberant.

This is the *single best sanity check* against expensive narratives. Aswath Damodaran writes extensively on this.

---

## 9. Scenario analysis & sensitivity

Never quote a single number. The honest valuation report:

**Three-scenario approach:**
- **Bear case** (~30% probability): pessimistic assumptions on growth, margin, multiple → intrinsic value X.
- **Base case** (~50% probability): central assumptions → value Y.
- **Bull case** (~20%): optimistic but plausible → value Z.

Probability-weighted intrinsic value = 0.3·X + 0.5·Y + 0.2·Z.

**Sensitivity tables** for the most-uncertain variables:
- Growth × terminal margin
- WACC × terminal growth
- Exit multiple × forecast period

A 2D table reveals how sensitive value is to each driver. If 80% of the variation is from WACC and terminal growth, those are the two assumptions you must defend most carefully.

---

## 10. Common DCF errors

1. **Using management's hockey-stick projections.** Always cross-check against the company's own past performance, industry growth, and macro plausibility.
2. **Terminal growth > WACC.** Mathematically explodes the model. Use g ≤ long-run nominal GDP.
3. **Not normalizing margins.** Using peak-cycle margin as the terminal state in cyclical industries.
4. **Ignoring SBC.** Treating SBC as non-cash and adding back to FCF — but SBC dilutes per-share value. Either expense SBC in NOPAT or subtract dilution in the share count.
5. **Wrong discount rate.** Using cost of equity to discount FCFF (use WACC). Using nominal rate for real cash flows (or vice versa). Failing to add country risk premium for emerging markets.
6. **Forgetting working capital.** Growing companies tie up cash in receivables and inventory. Failing to subtract ΔWC overstates free cash flow.
7. **Mixing nominal and real.** All cash flows and discount rates must be in the same units (nominal/real, local/USD).
8. **Implicit assumption that the business will exist forever.** Some businesses have shorter lives. Add a probability of disruption or use a finite horizon.
9. **Cross-currency mismatches.** For non-USD businesses, model in local currency with local discount rate, then convert at spot for equity-value comparison.
10. **Anchoring on the answer.** Tweaking inputs until the model agrees with what you wanted to conclude. The cure: write your inputs *before* running the model.

---

## A practical valuation workflow

1. **Quick check** (5 min): trailing and forward multiples vs history and peers. If wildly out-of-range either way, dig deeper.
2. **Reverse DCF** (15 min): what growth is implied? Is it plausible?
3. **Base-case DCF** (45 min): build the model on conservative assumptions.
4. **Scenario analysis** (15 min): bear, base, bull values; sensitivity to top 2–3 drivers.
5. **Triangulate** with multiples and (if appropriate) DDM or SOTP. They should agree directionally even if not in number.
6. **Apply margin of safety** (5 min): max buy price = conservative intrinsic value × 0.5–0.75 depending on business quality.
7. **Re-read the bear case** before pulling the trigger. Imagine it happens.

The output is *not* a number — it's a range and a buy-price rule.
