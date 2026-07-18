# Market-Specific Fundamental Notes

Accounting standards, governance, ownership structures, and disclosure differ by market. Apply the same fundamental framework, but adjust for these realities.

## Table of contents
1. US (GAAP, SEC, 10-K rhythm)
2. Thailand (SET, MAI, family conglomerates, NVDR)
3. Hong Kong (HKEX) and mainland China (A-shares, VIEs, SOEs)
4. Cross-market valuation caveats
5. A market-specific due diligence checklist

---

## 1. US equities

### Accounting

- **GAAP (US Generally Accepted Accounting Principles)** is the standard. FASB sets rules.
- Public companies file with the SEC.
- Generally high-quality disclosure compared to most markets; auditing by Big Four / second tier; SOX requires internal-control attestation.

### Filings rhythm

- **10-K** annual report. The most detailed disclosure document — read this first.
- **10-Q** quarterly. Less detail than 10-K.
- **8-K** material event (acquisition, leadership change, restatement, dividend change). Filed within 4 business days.
- **DEF 14A** proxy statement. Executive compensation, board, related-party transactions. Often overlooked but extremely informative.
- **S-1** IPO prospectus. Detail of business and risks at the point of public offering.
- **Form 4** insider transactions (within 2 business days). Track on SEC EDGAR.

### Specific things to read carefully in a 10-K

- **Risk Factors** section — read it. Many real risks are disclosed here, in legal-protective language.
- **Management's Discussion & Analysis (MD&A)** — narrative explanation of results.
- **Notes to Financial Statements** — where the actual content lives. Especially:
  - Revenue recognition policy
  - Segment information
  - Off-balance-sheet items
  - Stock-based compensation
  - Income taxes (effective rate reconciliation)
  - Commitments and contingencies (litigation, environmental)
  - Related-party transactions
  - Subsequent events

### Taxation (relevant for valuation)

- Federal corporate rate: 21% (post-TCJA). Effective rates vary — state taxes, deferred items.
- Investor dividend tax: qualified dividends 0–20%; ordinary 10–37%.
- Long-term capital gains: 0/15/20% based on income bracket.
- Foreign investors: 30% dividend withholding (15% under most treaties; 0% on US-source interest with proper documentation).

### Quirks

- **R&D expensed immediately** (since 2022 must be capitalized for tax but still expensed for GAAP). This makes US tech look less profitable on GAAP than they actually are; tax cash-flow models must reflect the change.
- **Operating leases** on balance sheet since ASC 842 (2019). Older comparisons need adjustment.
- **SBC** universally treated as compensation expense in GAAP but routinely "added back" in non-GAAP. Don't.
- **Buybacks** widespread; ~2% of S&P 500 market cap returned via buybacks in normal years.

### Good resources

- SEC EDGAR for primary filings.
- Aswath Damodaran's website (NYU Stern) for industry data, betas, ERPs.
- Investor Day decks and earnings transcripts for management voice.

---

## 2. Thailand (SET / MAI)

### Accounting

- **TFRS (Thai Financial Reporting Standards)**, substantially aligned with **IFRS** as of recent years.
- Audits by Thai branches of Big Four (PwC, EY, Deloitte, KPMG) and local firms (Banchong Aksornchaipanich, Karin Audit, etc.).
- Disclosure quality varies by company size. SET100 names generally good; smaller caps weaker. MAI (Market for Alternative Investment) standards lower.

### Filings rhythm

- **Form 56-1** annual disclosure document — Thai equivalent of 10-K; comprehensive.
- **Quarterly financial statements** filed with SET.
- **Material event disclosures** (Thai language and English for most large caps).
- Filings on **set.or.th** investor portal.

### Ownership structure realities

- **Family-controlled conglomerates dominate** — CP Group, Central Group, Siam Cement, SCG, Bangkok Bank, Kasikornbank, etc. Founding families often retain controlling stakes through pyramid structures, holding companies, and friendly cross-shareholdings.
- **NVDRs** (Non-Voting Depositary Receipts) — instruments allowing foreign investors past the foreign-ownership ceiling. They receive economic rights but not voting. NVDR flows are a key institutional / foreign-investor signal.
- **Foreign ownership caps** — most stocks 49%, some sectors lower (banks 25%, telecoms 25–49%). The cap fills create a price premium for the "foreign board".

### Governance considerations

- Related-party transactions are common — buying from or selling to entities controlled by the same family. Scrutinize the notes.
- Minority shareholder rights weaker than US/UK but stronger than China A-shares.
- Audit quality and disclosure tend to be better at SET50 / SET100 names; small-cap and MAI can have material disclosure gaps.
- **Dividends are culturally important** — Thai investors expect regular dividends. Most large profitable companies pay 40–60% of earnings.

### Tax

- Corporate income tax: 20%.
- Withholding tax on dividends to investors: 10% (residents and non-residents).
- Some BOI-promoted projects have tax holidays — disclosed in notes.
- Capital gains for Thai residents on SET-listed shares: tax-exempt (a significant local advantage).

### Quirks specific to fundamental analysis

- **Ceiling/floor (±30%)** can interact with corporate events (large dividend ex-dates, capital actions) and disclosure timing.
- **Big-lot board** for institutional block trades — large prints may not move regular tape.
- **Property and finance conglomerates** dominate market cap. Their balance sheets carry investment property at fair value (gains run through P&L) — distinguish operational from valuation gains.
- **State-owned PTT, PTTEP, Airports of Thailand (AOT), Krungthai, etc.** carry state-shareholder dynamics; dividend policy can be politically driven.
- **REITs and infrastructure funds (TFFIF, BTSGIF, etc.)** are a meaningful slice of yield-oriented portfolios.

### Practical analytic adjustments

- Re-read the related-party note carefully. Margins of family conglomerates are often shaped by inter-company pricing.
- Look at consolidated *and* parent-only statements where available — the difference reveals how much value sits in subsidiaries you may not have voting control over.
- Discount-rate adjustment: add a country risk premium of ~2–3% above developed-market CAPM-derived Ke.

---

## 3. Hong Kong (HKEX) and mainland China (A-shares)

### HKEX

#### Accounting
- **HKFRS** is essentially identical to **IFRS** (with HK-specific minor amendments).
- High-quality audit standards for blue chips. Mid-caps and below: vary.

#### Filings rhythm
- **Annual report** comprehensive, in line with IFRS standards.
- **Interim report** (semi-annual; HK requires only semi-annual full reporting, though many companies provide quarterly).
- **Material disclosure** announcements through HKEXnews.

#### Specific concerns
- **H-shares vs A-shares.** Many large Chinese companies have:
  - **A-shares** listed in Shanghai/Shenzhen (PRC GAAP, retail-dominated, capital controls)
  - **H-shares** listed in HK (HKFRS/IFRS, more foreign-investor accessible)
  - Often the same company; sometimes priced differently (AH premium index).
- **Red chips** — companies incorporated outside China but with primary mainland business; e.g., CNOOC, China Mobile.
- **VIE structures** (Variable Interest Entity) — common for Chinese tech/internet listings (Alibaba, Tencent (Hong Kong-incorporated via Cayman/BVI), etc.). The foreign shareholder owns a contract-based claim, not equity in the operating Chinese company. This is a legal/regulatory risk if Chinese authorities crack down on the structure. (Heightened risk since 2021 regulatory tightening.)
- **SOEs (State-Owned Enterprises).** Government as ultimate controlling shareholder. Dividend policy can serve state objectives. Major banks (ICBC, CCB), telecoms (China Mobile), oil majors (Sinopec, PetroChina) all SOEs.

#### Tax
- Corporate income tax: HK 16.5%, mainland 25% (15% for high-tech enterprises).
- HK has **no capital gains tax** for investors.
- HK dividend tax: none on HK-source dividends; mainland Chinese H-share dividends withheld at 10%.
- HK stamp duty: 0.13% per side on equity transactions.

### Mainland China A-shares (SSE, SZSE)

#### Accounting
- **PRC GAAP** (Chinese Accounting Standards for Business Enterprises). Officially "substantially converged" with IFRS but with practical differences — fair-value gains, government grants, related-party disclosure, intangible asset treatment.
- **Audit quality** is variable. There have been notable historical accounting scandals (Sino-Forest, Luckin Coffee, etc.) — even for HK-listed Chinese names. Apply extra skepticism, prefer Big Four audits, watch for warning signs.

#### Filings rhythm
- Annual, semi-annual, and quarterly reports required.
- Disclosure on **CSRC** (China Securities Regulatory Commission) portals — mainly in Chinese.

#### Specific concerns
- **State ownership** — many large A-shares are SOEs. Capital allocation and dividend policy serve state interests.
- **Policy risk** — sector-wide regulatory actions can crater an industry (tech 2020–2022 antitrust + data crackdowns; education 2021 effective ban; gaming 2021–2023; property 2021– ongoing).
- **Trading suspensions** of unlimited duration for "major events" — your capital can be locked.
- **Auditor independence concerns** — historically PCAOB (US oversight body) could not inspect Chinese audit working papers, raising audit-quality questions. Some progress 2022 onward but the issue is real.
- **Disclosure quality:** main board generally OK; ChiNext / STAR board variable; ST stocks (special treatment, financial distress) are heightened-risk.

#### Tax
- Corporate income tax: 25% standard; 15% for high-tech.
- Dividend tax for foreign investors: 10% (treaty-adjusted).
- Capital gains: complex — generally exempt for most cross-border transactions but verify.

### Practical analytic adjustments for HK/CN

- **Discount-rate add-on:** +3–5% country/policy risk premium above developed-market Ke for Chinese-operations-heavy names. Higher for sectors prone to regulatory action.
- **Skepticism on accounting:** prefer Big Four audits, verify from independent sources (industry reports, news, channel checks where possible), pay close attention to receivables / inventory / intangibles.
- **Read the auditor's opinion carefully.** Modified opinions, going-concern language, frequent auditor changes — all red flags.
- **Pay attention to the chairman/founder.** In Chinese tech companies, the founder's relationship with state policy is often the dominant variable.
- **VIE risk for foreign holders:** acknowledge the legal-economic disconnect; size positions accordingly.
- **AH share premium:** if A-shares trade at large premium to H-shares of the same company, there is no inherent arbitrage (capital controls block it). It tells you about the marginal mainland investor's animal spirits.

### Examples of policy-driven valuation shocks in recent memory

- **Tencent** ~-50% in 2021 on gaming approval freeze + antitrust.
- **Alibaba** ~-75% peak-to-trough 2020–2022 (Ant Financial IPO halt, antitrust, education-spillover).
- **Chinese for-profit education sector** effectively zeroed (TAL, EDU) in 2021.
- **China property developers** (Evergrande, Country Garden) defaulted post-2021 policy shift.

These are not rare. They should be priced into the discount rate or position size for any China-exposed thesis.

---

## 4. Cross-market valuation caveats

When comparing P/E or EV/EBITDA across markets, adjust for:

- **Different accounting conventions.** A 25× P/E in PRC GAAP may not be comparable to 25× in US GAAP.
- **Different growth rates.** Emerging market average growth historically higher → higher P/E warranted.
- **Different cost of equity.** Emerging market Ke 10–14% vs US Ke 8–10% → lower fair-value multiples in EM all else equal.
- **Different dividend / buyback culture.** US returns much more via buybacks; Thai and HK more via dividends. Adjust shareholder yield.
- **Currency risk and inflation.** Real-yield comparisons require local-currency adjustment.

A general rule of thumb: US multiples > Developed Europe > Hong Kong > Thailand > A-shares, for the same business quality, due to a combination of governance, currency risk, and risk premium. Do not blindly compare headline numbers.

---

## 5. A market-specific due-diligence checklist

For non-home-market investments, add to your standard fundamental analysis:

- [ ] Who controls the company? Family, state, founder, dispersed?
- [ ] What's the ownership/voting structure? Are minority rights protected?
- [ ] What is the auditor — Big Four or local? Any audit modifications, restatements?
- [ ] Are there related-party transactions? Scrutinize the notes.
- [ ] What's the regulatory/policy risk for this sector in this country?
- [ ] What currency risk does this introduce?
- [ ] What tax does the income flow have for me as a foreign investor (withholding, capital gains)?
- [ ] What's the share-class structure (A vs H, NVDRs, ADRs, dual-class voting)?
- [ ] What's the political/macro stability outlook?
- [ ] Is there a history of trading suspensions, capital controls, or expropriation?
- [ ] What discount rate add-on does this justify above developed-market Ke?

A good thesis in an emerging market is still subject to country-level outcomes that have nothing to do with the company's fundamentals. Size accordingly.
