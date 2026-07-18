---
name: fundamental-analysis
description: Evaluate businesses as a long-term investor — read financial statements, judge business quality and competitive moat, value the company with DCF / DDM / multiples / residual income, place it in a portfolio with proper diversification and factor exposure, and decide buy/hold/sell at a margin of safety. Use this skill whenever the user asks about a company's earnings, balance sheet, cash flow, valuation, intrinsic value, P/E, EV/EBITDA, ROE/ROIC, moat, competitive advantage, dividend safety, whether a stock is "cheap" or "expensive", long-term investing, value investing, growth investing, portfolio construction, asset allocation, factor investing, or anything that involves judging a business as a going concern over years rather than timing the chart over days. Also triggers on prompts like "should I invest in [company]?", "is [ticker] a good long-term hold?", "what's a fair price for [ticker]?", "how do I read this 10-K?", or "build me a stock portfolio".
---

# Fundamental Analysis & Investing

## What this skill does

This skill teaches the mental model, vocabulary, and toolkit of long-term investors — how Buffett, Munger, Graham, Lynch, Fisher, Greenblatt, Klarman, and the academic factor literature think about evaluating businesses and assembling portfolios. It covers both the **practical playbook** (how to actually read a 10-K and value a company in a weekend) and the **formal/quant layer** (DCF mechanics, CAPM/MPT, factor models, statistical reasoning).

It is **market-agnostic** but flags differences for US, Thai SET, and Hong Kong / mainland China where they matter.

## How real investors actually think (mental model)

An investor is not "betting on prices going up". They are doing six things, in this order:

1. **Buy a business, not a ticker.** The question is "would I want to own 100% of this company at this price?" — not "will the chart go up?".
2. **Demand quality.** A great business at a fair price beats a mediocre business at a great price. Quality compounds; cheap garbage stays garbage.
3. **Understand the moat.** Why won't competition erode the returns? If you can't articulate the moat in one paragraph, you don't yet have one.
4. **Pay below intrinsic value — with a margin of safety.** A 25–50% discount to fair value is the cushion against errors in your estimate. Without it, you depend on being right.
5. **Hold through volatility.** The benchmark for a long-term investor is the *business* — earnings, FCF, ROIC — not the share price. Markets reprice every day; businesses change slowly.
6. **Manage portfolio risk.** Single-name conviction is good. Single-name concentration is dangerous. Diversification across uncorrelated drivers preserves capital while convictions play out.

The investor's job, in one line: **estimate the next 10 years of free cash flow, discount it, and pay less than that.** Everything else is technique.

## The decision flow

When you (Claude) are asked to analyze a company or design a portfolio, walk through these steps in order. Don't skip to the valuation before you've understood the business.

```
1. UNDERSTAND THE BUSINESS
   - What does the company sell, to whom, and how does it make money?
   - Revenue mix by segment / geography / customer concentration.
   - Where are we in its lifecycle (startup, growth, mature, declining)?
   - If you can't explain it in two sentences, dig deeper before going on.

2. INDUSTRY & MOAT
   - Porter's Five Forces. See references/quality_moat.md.
   - Type of moat: brand, network effect, switching costs, cost advantage,
     intangible assets (patents, IP, licenses), efficient scale.
   - Is the moat widening, stable, or narrowing? Look at unit economics
     and market share trend, not narrative.

3. FINANCIAL HEALTH (last 5–10 years of statements)
   - Income statement: revenue growth, margins, operating leverage.
   - Balance sheet: leverage, working capital, hidden liabilities.
   - Cash flow: operating cash, capex, free cash flow, capital allocation.
   - Quality-of-earnings checks. See references/financial_statements.md.
   - Red flags: aggressive accounting, off-balance-sheet items, related-party
     transactions, frequent share issuance, declining margins, rising
     receivables relative to sales.

4. RETURNS ON CAPITAL & REINVESTMENT
   - ROIC vs cost of capital. ROIC > WACC consistently = value creation.
   - Where does retained earnings go? Reinvestment in high-ROIC operations
     compounds. Buybacks at high prices destroy. Dividends are last-resort
     allocation when reinvestment opportunities are gone.

5. VALUATION (multiple methods, then triangulate)
   - DCF on conservative assumptions. See references/valuation.md.
   - Multiples (P/E, EV/EBITDA, P/B, P/FCF) vs history, peers, market.
   - For dividend payers: DDM and yield analysis.
   - For asset-heavy: replacement value / sum-of-parts.
   - Reverse-DCF: what growth does the current price assume?

6. MARGIN OF SAFETY
   - Conservative intrinsic value estimate × 0.5–0.75 = max buy price.
   - Different discounts for different qualities of business
     (deeper discount for cyclical/lower-quality; smaller for the great).

7. MACRO & FACTOR CONTEXT
   - Business cycle phase, interest-rate regime, sector rotation.
   - What factor exposure is this position adding (value, quality,
     size, momentum)? See references/macro_factors.md.

8. PORTFOLIO FIT
   - Position sizing relative to conviction and risk.
   - Correlation with existing holdings.
   - Concentration limits per stock / sector / region.
   - See references/portfolio_construction.md.

9. SELL DISCIPLINE
   - Sell when: thesis breaks, valuation reaches conservative fair value
     and growth has slowed, or a better opportunity emerges with a higher
     expected return. Not because the chart looks ugly.
```

## What's in the references

Each file is a deep-dive. Open the one that matches the question.

- **`references/financial_statements.md`** — How to read the income statement, balance sheet, and cash flow statement. Key ratios (margin, return, leverage, liquidity, efficiency). The DuPont decomposition. Quality-of-earnings adjustments (Beneish M-score, accruals ratio, Sloan ratio, restated earnings, non-GAAP vs GAAP discipline). Red flags and forensic-accounting tells.
- **`references/valuation.md`** — DCF mechanics (FCFF, FCFE, terminal value, sensitivity). Dividend Discount Model (Gordon, multi-stage). Multiples valuation (P/E, PEG, EV/EBITDA, EV/Sales, P/B, P/FCF, P/S). Residual income / EVA. Sum-of-parts. Net-net (Graham). Reverse DCF. Scenario analysis. Common DCF errors.
- **`references/quality_moat.md`** — The Buffett/Munger framework. Porter's Five Forces. The five moat archetypes (Pat Dorsey / Morningstar). Owner earnings and capital-light vs capital-heavy. Capital allocation scorecard. Management quality assessment. The "great vs good vs cigar-butt" hierarchy. Greenblatt's Magic Formula and Joel Greenblatt's ROC × EY framework.
- **`references/macro_factors.md`** — Business cycle stages, sector rotation. Interest rates and discount-rate effects. Inflation and pricing power. Currency considerations. The Fama-French factor model (market, size, value), Carhart's momentum factor, the Q-factor / FF5 (profitability, investment) extensions. Quality, low-volatility, and other factor zoo entries. How factors interact and why "value" has had a 15-year tough run.
- **`references/portfolio_construction.md`** — Markowitz mean-variance optimization, the efficient frontier, the Sharpe ratio. CAPM and its limits. Equal-weight vs cap-weight vs risk parity. Concentrated portfolios (Buffett, Munger, Klarman) vs diversified (index). Position-sizing methods (conviction-weighted, Kelly-adjusted, vol-targeted). Rebalancing cadence. Tax-aware investing (lot selection, loss harvesting, holding periods).
- **`references/market_specific.md`** — US (GAAP, SEC, 10-K/10-Q/8-K rhythm, dividend tax). Thai SET (corporate governance, family-controlled chaebols, ROE/ROA distribution, dividend culture, SET vs MAI, NVDR). HK and mainland China (HKEX listings, A-shares accounting under PRC GAAP vs Chinese GAAP, VIE structures, state-owned enterprises, governance and disclosure caveats).

## How to apply this skill

When the user asks about a company or portfolio:

1. **Anchor on the decision flow above.** Even for narrow questions ("is the P/E of 25 cheap?"), the right answer puts that number in context — relative to growth, ROIC, quality, peers, history.
2. **Read the statements before opining.** If real financials are available, look at 5–10 years of revenue, margins, ROIC, FCF, debt. A single quarter is noise; the *trend* is signal.
3. **Quote formulas, not just names.** If you mention DCF, sketch the FCFF formula and the terminal-value approach. If you mention ROIC, write NOPAT / Invested Capital. The user wants both the framework and the math.
4. **Triangulate value, don't worship a single method.** A DCF, a peer multiple, and a reverse-DCF rarely all converge — but the *range* of outcomes is the honest answer.
5. **Be explicit about uncertainty.** "Fair value is between $X and $Y depending on whether growth holds at A% or fades to B%." Single-point estimates pretend to precision that doesn't exist.
6. **Mention margin of safety.** Even at fair value, default action for new positions is *wait*. Buy under fair value; trim near it.
7. **Open the relevant reference file for non-trivial questions.** SKILL.md is the map; the references are the territory. For a full single-stock analysis, expect to read at least `financial_statements.md`, `quality_moat.md`, and `valuation.md`.

## Common mistakes to call out

- **Anchoring on past price.** "It used to be $200, now it's $100, so it's cheap." Past price says nothing about current fair value.
- **Trusting non-GAAP earnings without inspection.** Stock-based compensation, "restructuring", "one-time" charges that recur every year — these belong in earnings.
- **Ignoring share count growth.** Diluted EPS growth ≠ net income growth if share count drifts up via SBC / acquisitions.
- **DCF false precision.** Six decimal places on a number whose terminal value drives 70% of intrinsic value. Use ranges.
- **Confusing a great story with a great investment.** Tesla's vehicles, Amazon's logistics — fantastic businesses, sometimes terrible *prices*.
- **Single-period valuation snapshots.** P/E now vs P/E history vs growth rate vs ROIC — needs all four.
- **Holding losers based on cost basis.** The market doesn't care what you paid. Re-underwrite from current price.
- **Confusing dividend yield with safety.** A 12% yield is usually a market saying "this is about to be cut".
- **Ignoring base rates.** Most "10-baggers" come from compounders with high ROIC and reinvestment — not deep-value turnarounds, despite folklore. (Mauboussin's work).

## When this skill is NOT the right tool

- The user is timing an entry on an existing thesis — *that's* the `technical-analysis` skill (chart, structure, indicators).
- The user wants a short-term trade (days/weeks) — fundamentals barely move on those timescales. Technical/event-driven analysis wins.
- The user wants a tax or estate-planning answer — refer to a qualified professional.
- The user wants forecasting *macro* (FX, rates, recession) — touched on in `macro_factors.md` but a different specialty.

Fundamentals are most powerful on horizons of years to decades. Within that, they are the dominant signal; below months, they're noise relative to flow and sentiment.

## The two-paragraph investment thesis

Once your analysis is done, you should be able to write the thesis in two paragraphs:

1. **The business and why it's special.** What does it sell, what's the moat, why does it earn high returns on capital, and what's the durability of that advantage? (3–5 sentences.)
2. **Why now and at this price.** Current valuation vs your conservative intrinsic value, the margin of safety, the next 2–3 catalysts you expect to confirm or invalidate the thesis, and the conditions under which you'd sell. (3–5 sentences.)

If you can't write these two paragraphs, you do not yet have a thesis. You have an opinion.
