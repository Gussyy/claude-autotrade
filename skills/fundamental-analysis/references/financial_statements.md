# Financial Statements — how to actually read them

Most retail investors look only at headline EPS. Real analysis reads the three statements together and reconciles them. Inconsistencies are where the truth lives.

## Table of contents
1. Income statement (P&L)
2. Balance sheet
3. Cash flow statement
4. Ratios — DuPont and the key ratio families
5. Quality of earnings — accruals, Beneish M-score, red flags
6. Owner earnings vs reported earnings (Buffett)
7. GAAP vs non-GAAP discipline
8. The 30-minute statement scan

---

## 1. Income statement (P&L)

The income statement reports performance over a period.

**Structure (top to bottom):**

```
Revenue (Sales)
- Cost of Goods Sold (COGS)
= Gross Profit                            → Gross margin = GP / Revenue
- Operating Expenses (SG&A, R&D, D&A)
= Operating Income (EBIT)                 → Operating margin = EBIT / Revenue
- Interest expense, + interest income
+/- Non-operating items
= Pre-tax Income
- Taxes
= Net Income                              → Net margin = NI / Revenue
- Preferred dividends
= Net Income available to common
÷ Diluted shares outstanding
= Diluted EPS
```

**What to look for:**

- **Revenue trend** (5–10 years). Is it growing? At what rate? Organic vs acquired?
- **Gross margin trend.** Expanding margin = pricing power or scale; falling margin = competitive pressure or input cost pain.
- **Operating leverage.** When revenue grows faster than operating expenses, operating margin expands. The hallmark of a scaling business.
- **Recurring vs one-time.** "Restructuring", "impairment", "litigation" — if these appear every year, they're not one-time. Add them back to earnings only if they're truly non-recurring.
- **Stock-based compensation (SBC).** Companies often exclude SBC from "adjusted" earnings. SBC is a real expense (dilution). For tech especially, look at the SBC ratio (SBC / Revenue or SBC / Operating cash flow).
- **Tax rate.** Sudden drops to single digits may indicate one-time benefits, not future run-rate.
- **Diluted share count.** Net income up 10% while shares are up 5% means EPS up only ~5%. Watch the share count chart.

---

## 2. Balance sheet

Snapshot at a point in time. The accounting identity:

> **Assets = Liabilities + Shareholders' Equity**

### Assets (in order of liquidity)

- **Current assets** (turn to cash within a year): cash & equivalents, marketable securities, accounts receivable, inventory, prepaid expenses.
- **Non-current assets:** PP&E, intangibles (patents, software, brands), goodwill, long-term investments, deferred tax assets.

### Liabilities (in order of urgency)

- **Current liabilities:** accounts payable, short-term debt, current portion of long-term debt, accrued expenses, deferred revenue.
- **Non-current liabilities:** long-term debt, pension obligations, deferred tax liabilities, lease liabilities (post ASC 842).

### Shareholders' equity

- Common stock + Paid-in capital (from issuance)
- Retained earnings (cumulative net income − cumulative dividends)
- Treasury stock (buybacks; reduces equity)
- Accumulated other comprehensive income (AOCI; FX, unrealized investment gains/losses)

### Key items to scan

- **Cash position** vs total debt. Net cash = Cash − Total debt. Positive = fortress balance sheet.
- **Goodwill / total assets ratio.** High goodwill = many past acquisitions. Watch for impairments.
- **Receivables growing faster than revenue.** Could indicate channel stuffing, weakening collections, or revenue recognition stretching.
- **Inventory growing faster than revenue (for product companies).** Building up unsold goods → future markdowns.
- **Off-balance-sheet items.** Operating lease liabilities are on the balance sheet now (since ASC 842, 2019). But guarantees, contingent liabilities, special-purpose entities are often only in the notes.
- **Goodwill = price paid above book value in acquisitions.** Subjective. Impairments are admissions of overpayment.
- **Working capital = Current assets − Current liabilities.** Trend matters more than absolute level.

---

## 3. Cash flow statement

The most truthful of the three. Earnings can be manipulated within GAAP rules; cash is harder to fake.

### Three sections

```
1. Cash from Operating Activities (CFO)
   Net Income
   + Depreciation & Amortization                  (non-cash)
   + Stock-based compensation                     (non-cash but real)
   - Increase in Receivables                      (revenue not collected yet)
   - Increase in Inventory                        (cash tied up)
   + Increase in Payables / Accrued expenses
   + Other working-capital adjustments
   = CFO

2. Cash from Investing Activities (CFI)
   - Capital expenditures (CapEx)
   - Acquisitions
   + Sales of assets
   +/- Purchases/sales of securities
   = CFI

3. Cash from Financing Activities (CFF)
   + Debt issued, - Debt repaid
   + Stock issued, - Stock repurchased
   - Dividends paid
   = CFF

Net change in cash = CFO + CFI + CFF
```

### Free cash flow definitions

- **FCF (simplest)** = CFO − CapEx
- **FCF to Firm (FCFF)** = EBIT × (1 − tax rate) + D&A − CapEx − ΔWorking Capital
- **FCF to Equity (FCFE)** = FCFF − Interest × (1 − tax rate) − Net debt repayment

For valuation, FCFF is most common because it's pre-financing — independent of capital structure. See `valuation.md`.

### The CFO / Net Income ratio

A reliable quality check. Healthy businesses have **CFO ≥ Net Income** consistently. If CFO < NI for multiple years, earnings are being held up by accruals — receivables piling up, inventory building, payables stretching. That's a red flag.

### Capital allocation read

The cash flow statement tells you how management *actually* allocates capital — the most important judgement call for any business:

- High CapEx relative to D&A → reinvesting heavily.
- Buybacks at high P/B/E → likely value-destroying.
- Buybacks at low P/B/E → value-accretive (if business is healthy).
- High dividends, low CapEx → mature business in distribution mode.
- High debt-funded buybacks + acquisitions → leverage-stacking; works in good times, ruinous in bad.

---

## 4. Ratios — DuPont and the key ratio families

### The DuPont decomposition (5-step)

ROE is the single best summary metric for shareholders. DuPont decomposes it into drivers:

> **ROE = (NI / Revenue) × (Revenue / Avg Assets) × (Avg Assets / Avg Equity)**
> = Net Margin × Asset Turnover × Equity Multiplier (leverage)

The expanded 5-step:

> **ROE = (NI / EBT) × (EBT / EBIT) × (EBIT / Revenue) × (Revenue / Avg Assets) × (Avg Assets / Avg Equity)**

Decoded: tax burden × interest burden × operating margin × asset turnover × leverage.

When ROE rises, ask: from what? Margins improving (good)? Asset turnover up (good)? Or just more leverage (dangerous)?

### Profitability

| Ratio | Formula | What it tells you |
|---|---|---|
| Gross margin | GP / Revenue | Pricing power, cost structure |
| Operating margin | EBIT / Revenue | Core profitability |
| Net margin | NI / Revenue | Bottom-line profitability |
| ROE | NI / Avg Equity | Return to shareholders (book) |
| ROA | NI / Avg Assets | Return on all capital deployed |
| ROIC | NOPAT / Invested Capital | The cleanest return metric |

**ROIC formula:**
- NOPAT = EBIT × (1 − tax rate)
- Invested Capital = Total Assets − Non-interest-bearing current liabilities − Cash above operating need
  - (or, equivalently: Equity + Interest-bearing Debt − Cash)

**ROIC vs WACC** is the value-creation test. Sustainably above WACC = compounder; at or below = not creating value.

### Leverage / solvency

| Ratio | Formula | Healthy range (varies) |
|---|---|---|
| Debt / Equity | Total Debt / Equity | <1 for most industries; <0.5 for cyclicals |
| Debt / EBITDA | Total Debt / EBITDA | <3× usually fine; >5× concerning |
| Interest coverage | EBIT / Interest expense | >5× safe; <2× distressed |
| Net Debt / EBITDA | (Debt − Cash) / EBITDA | Negative = net cash |

### Liquidity

| Ratio | Formula | Healthy |
|---|---|---|
| Current ratio | Current Assets / Current Liabilities | >1.5 |
| Quick ratio | (Cash + Receivables) / Current Liab | >1 |
| Cash ratio | Cash / Current Liabilities | >0.3 |

### Efficiency

| Ratio | Formula | Use |
|---|---|---|
| Asset turnover | Revenue / Avg Assets | Sales per dollar of assets |
| Inventory turnover | COGS / Avg Inventory | Days = 365 / turnover |
| Receivables turnover | Revenue / Avg AR | Days Sales Outstanding (DSO) |
| Payables turnover | COGS / Avg AP | Days Payable Outstanding (DPO) |
| Cash conversion cycle | DSO + DIO − DPO | How long cash is tied up |

---

## 5. Quality of earnings — accruals, Beneish, red flags

### Accruals ratio

Accruals = Net Income − Operating Cash Flow.

> **Accruals ratio = (NI − CFO) / Avg Total Assets**

Sloan (1996) showed that companies with **high accruals** persistently underperform — their earnings are being held up by non-cash adjustments that revert. Useful screen: avoid stocks in the top decile of accruals.

### Beneish M-score (earnings manipulation detector)

Beneish (1999) built an 8-variable model that estimated probability of earnings manipulation. Companies with M-score > −1.78 are flagged.

The 8 variables (intuitively):
1. Days Sales in Receivables Index (DSRI)
2. Gross Margin Index (GMI)
3. Asset Quality Index (AQI)
4. Sales Growth Index (SGI)
5. Depreciation Index (DEPI)
6. SG&A Index (SGAI)
7. Total Accruals to Total Assets (TATA)
8. Leverage Index (LVGI)

**Notable:** Beneish flagged Enron before its collapse. Not a guarantee — false positives are common — but a useful screening tool.

### Forensic red flags (Schilit, *Financial Shenanigans*)

Watch for, especially in combination:

- Revenue growth heavily front-loaded into late quarters (channel stuffing).
- Receivables growing faster than revenue.
- Inventory growing faster than revenue (product companies).
- Frequent "one-time" charges and restructurings.
- Large gap between GAAP and "adjusted" earnings, widening over time.
- Acquired growth masking organic decline.
- Capitalizing what should be expensed (R&D, software).
- Cookie-jar reserves (over-reserving in good years to release in bad).
- Aggressive revenue recognition (booking long-term contracts upfront).
- Going-concern language in auditor's opinion.
- Frequent auditor changes.
- Related-party transactions.
- Material weaknesses in internal controls disclosed.
- Surprise CFO departures.
- Insider selling clusters without buying.
- Heavy use of off-balance-sheet vehicles (less common post-Enron but not gone).

### Restated financials

Past restatements — especially of revenue or cash flow — predict future restatements. Check the 10-K's "Restatement" notes or footnote H/I.

---

## 6. Owner earnings (Buffett's metric)

Reported NI overstates true cash returns when CapEx > D&A (growing companies invest more than they depreciate) — and *understates* it when D&A > CapEx (capital-light businesses).

Buffett's **Owner Earnings**:

> **Owner Earnings = Net Income + D&A + Non-cash charges − maintenance CapEx − ΔWorking Capital**

The trick is **maintenance** CapEx — the spending needed to keep current capacity, *excluding* growth CapEx. Companies rarely disclose this split.

Estimation methods:
1. Use D&A as a rough maintenance proxy (works when business is stable).
2. Plot CapEx vs revenue over time; the intercept of a regression approximates maintenance.
3. Bruce Greenwald's method: maintenance CapEx ≈ (PP&E / Revenue) × ΔRevenue, subtracted from total CapEx.

For mature companies, Owner Earnings ≈ FCF. For growth companies, FCF understates true earning power because growth CapEx is depressing it.

---

## 7. GAAP vs non-GAAP discipline

Companies report "adjusted" or "non-GAAP" earnings to remove items they claim are non-recurring. Discipline:

- **Always start from GAAP.** Look at the reconciliation.
- **Question every add-back.** SBC, "restructuring", acquisition costs, integration costs — many "one-time" charges recur. Add them back to non-GAAP only if you'd add them back honestly.
- **Stock-based comp is real.** Diluting your ownership is an economic cost. Most non-GAAP adjustments add SBC back; it should *not* be added back. Use SBC-included earnings.
- **Cash taxes vs book taxes.** Reported tax expense may differ from cash taxes paid; for valuation, cash taxes matter.

---

## 8. The 30-minute statement scan

For a quick assessment before deep work:

1. **Revenue trend** (5–10 years). Growing, flat, declining? At what rate?
2. **Gross margin trend.** Stable or moving?
3. **Operating margin trend.**
4. **ROIC** (last 3 years average). Above or below ~10%?
5. **Free cash flow** as % of net income (last 3 years). >100%? <100%?
6. **Net debt / EBITDA** (last year). Below 3×? Above?
7. **Diluted share count** (5 years). Up, flat, or down?
8. **Capital allocation** (5 years): how much CapEx, acquisitions, buybacks, dividends?
9. **Insider ownership and recent transactions.**
10. **Auditor's opinion** (unqualified? any going-concern language?).

Ten minutes per company, 30 companies a week — that's the screening discipline of the best fundamental investors. Most companies fail steps 1, 4, or 6 and you move on.
