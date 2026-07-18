# Market-Specific Notes

Technical methods are universal but microstructure isn't. This file covers practical execution and behavioral differences for US, Thai (SET), and Hong Kong / mainland China equities. Apply your TA toolkit on top of these rules.

## Table of contents
1. US equities
2. Thai stock exchange (SET / MAI)
3. Hong Kong (HKEX) and mainland China (A-shares)
4. Quick comparison table

---

## 1. US equities (NYSE, Nasdaq, OTC)

### Sessions
- **Pre-market:** 04:00–09:30 ET (thin, wide spreads, news-driven gaps).
- **Regular trading hours (RTH):** 09:30–16:00 ET.
- **After-hours:** 16:00–20:00 ET (low liquidity; earnings reactions live here).
- The first 30 minutes and last 30 minutes are highest-volume.

### Microstructure
- Decimal pricing to $0.01 (sub-penny pricing only for sub-$1 stocks).
- Tight spreads on liquid large caps (1–2 cents); wide spreads on small/micro caps.
- Heavy HFT participation — assume any obvious chart-pattern entry has algo competition.
- T+1 settlement (since May 2024).

### Rules and quirks
- **Pattern Day Trader (PDT) rule:** accounts below $25,000 are limited to 3 round-trip day trades per 5 business days. Use cash accounts (T+1 settled funds) if under PDT, or use prop / overseas brokers if appropriate.
- **Short-sale uptick rule (Rule 201):** if a stock drops ≥10% intraday from prior close, shorts on the next day can only execute on an uptick. Affects fade strategies.
- **Halts:** Limit Up / Limit Down (LULD) bands halt trading on extreme moves. Tier 1 (S&P 500, Russell 1000): 5% bands; Tier 2: 10%. Reopens after 5 minutes.
- **Earnings dates published.** Most large caps report after market close (Tue–Thu the busy days).
- **Dividend taxation:** qualified dividends 0–20% federal; ordinary 10–37%. Non-US residents withheld 30% (15% under tax treaty).

### TA caveats
- Big-cap US equities track the S&P 500 closely — correlation effect dominates intraday for AAPL, MSFT, etc. Always check SPX / QQQ context before a single-name intraday trade.
- Mean reversion at the open is a documented intraday edge. Trend continuation tends to dominate the last hour.
- Gaps fill more often than they extend on Mondays; less often on Fridays (overnight news risk into the weekend).

---

## 2. Thai stock exchange (SET) / MAI

### Sessions
- **Pre-open:** 09:30–10:00 (random open between 09:55–10:00 to deter gaming).
- **Morning session:** 10:00–12:30.
- **Pre-open afternoon:** 14:00–14:30 (random open).
- **Afternoon session:** 14:30–16:30 (random close 16:35–16:40).
- **Off-hour trading:** 16:40–17:00.

(SET runs on Bangkok time, ICT, UTC+7. Verify current schedule against [set.or.th](https://www.set.or.th) — they have adjusted hours periodically.)

### Microstructure
- **Board lot:** 100 shares for most stocks. Odd-lot trading exists but is illiquid.
- **Tick sizes by price band:** finer ticks at lower prices, e.g., ฿0.01 below ฿2, ฿0.02 from ฿2 to ฿5, scaling up to ฿2 above ฿400. Check current table at SET website.
- **Ceiling and floor:** stocks are capped at ±30% from prior close (some stocks ±60% on first day post-listing). Hitting the ceiling/floor halts further movement that direction, not the trading itself.
- **Settlement:** T+2.
- **Currency:** all trading in THB.
- T**+0 (intraday) short-selling:** allowed only on SET100 stocks via Securities Borrowing and Lending (SBL); uptick rule applies. Most retail accounts don't have SBL.

### Quirks
- **NVDR (Non-Voting Depositary Receipt):** instrument foreigners use to invest beyond the foreign-ownership limit. NVDR volume is published and watched as a foreign-flow proxy. Often plotted as a separate signal — heavy NVDR buying is a bullish institutional hint.
- **Foreign ownership caps:** most stocks have a 49% foreign-investor cap; some sectors (banking, telecom) much lower. Causes the "foreign board" premium when caps fill.
- **Big-lot board** for block trades — large prints don't always appear in the regular tape.
- **Buy-in market** for failed settlement.
- **Dividend withholding:** 10% on most dividends paid to residents/non-residents. Some BOI-promoted companies have exemptions.

### TA caveats
- **Lower liquidity outside SET50/SET100** — beware of spread costs and slippage on small caps.
- **Foreign flow correlation:** SET often moves with EM flows. Watch the THB/USD, MSCI EM, and KOSPI/TWSE for context.
- **Ceiling/floor distortion:** indicators behave weirdly when a stock locks at the ceiling (no price discovery, volume collapses). Reset your stops after limit-up/limit-down days.
- **Lower average daily range than US large caps.** Adjust ATR-based stops accordingly — using US large-cap ATR rules of thumb will under-size stops in SET names.
- **Holidays:** SET observes Thai holidays (Songkran, Buddhist holidays) which create different gap behavior than US.

---

## 3. Hong Kong (HKEX) and mainland China A-shares

### HKEX (Hong Kong)

#### Sessions
- **Pre-open auction:** 09:00–09:30.
- **Morning session:** 09:30–12:00.
- **Lunch break:** 12:00–13:00 (yes, an actual lunch break — many Asian exchanges have one).
- **Afternoon session:** 13:00–16:00.
- **Closing auction:** 16:00–16:10.
- Time zone: HKT (UTC+8).

#### Microstructure
- **Board lot varies by stock** (often 100, 500, 1000, 2000, or 10000 shares). Always check before sizing.
- **Spread/tick table** scales by price (smaller ticks for cheaper stocks; HK$0.001 to HK$5).
- **Settlement:** T+2.
- **Currency:** mostly HKD; some dual-class structures with shares in HKD, USD, or RMB ("dual-counter").

#### Quirks
- **Stock Connect** (Northbound and Southbound): allows cross-trading between HK and Shanghai/Shenzhen. Northbound flow (foreign $ → A-shares) and Southbound (mainland $ → HK) are watched as flow signals.
- **H-shares and A-shares of dual-listed Chinese companies often trade at a premium/discount.** The **AH premium index** tracks this. Persistent dislocations exist due to capital controls.
- **Suspensions:** HKEX listings can be suspended for long periods on news, restructurings, or violations. Some have been suspended for years. Don't average into a long suspension.
- **Dividend tax:** no withholding on HKD dividends to foreign investors; 10% on mainland Chinese H-shares' dividends.

### Mainland China A-shares (Shanghai SSE, Shenzhen SZSE)

#### Sessions
- **Pre-open call auction:** 09:15–09:25.
- **Morning session:** 09:30–11:30.
- **Lunch break:** 11:30–13:00.
- **Afternoon session:** 13:00–15:00.
- Time zone: CST (UTC+8).

#### Microstructure
- **Board lot:** 100 shares for A-shares.
- **Settlement:** T+1.
- **T+1 trading rule:** on most A-shares, shares bought today cannot be sold until tomorrow. This restricts intraday traders to selling existing positions and buying new ones (one-way per day in a given name).
- **Daily price limits:**
  - Standard main board: ±10%.
  - **STAR board (Shanghai 688xxx) and ChiNext (Shenzhen 30xxxx):** ±20%.
  - **ST stocks (special treatment, financial distress):** ±5%.
  - **First 5 days of an IPO on STAR/ChiNext:** no price limit (huge moves).
- **Short selling:** restricted; most retail accounts cannot short.

#### Quirks
- **Capital controls:** access for foreigners primarily via Stock Connect, QFII, RQFII.
- **Heavy retail participation** (~60% of turnover historically) → high momentum behavior, faster fads, more news-driven moves.
- **Policy sensitivity:** state guidance moves whole sectors. Watch PBoC, CSRC, and major policy speeches.
- **Suspension culture:** voluntary trading halts are common during corporate events. Frozen positions can last days or longer.
- **Reporting quality:** weaker than US. Apply fundamental skepticism — see also the `fundamental-analysis` skill's `market_specific.md`.

### TA caveats (both HK and CN)
- **Limit-up/limit-down days break technical signals.** Volume zeroes, indicators stop responding, no S/R info from a locked tape. Reset your read after a limit day.
- **Heavy index-rebalance effects** during MSCI and FTSE inclusions/exclusions.
- **Trading-hour gap with US/Europe** means overnight news (Fed, US earnings, geopolitics) hits HK/CN as opening gaps. Index futures (Hang Seng, A50) trade longer hours and serve as a lead indicator.
- **Mean reversion is stronger in HK; momentum stronger in mainland CN** — partly a function of retail vs institutional mix.

---

## 4. Quick comparison table

| Feature | US | Thai SET | HKEX | China A |
|---|---|---|---|---|
| Standard board lot | 1 share | 100 | varies (often 100–1000) | 100 |
| Daily price limit | ±5%/10% (LULD halts) | ±30% | none (suspensions) | ±10% / ±20% / ±5% (ST) |
| Settlement | T+1 | T+2 | T+2 | T+1 |
| Lunch break | no | no | yes (12:00–13:00) | yes (11:30–13:00) |
| Short selling (retail) | yes | restricted (SBL list) | yes (designated list) | very restricted |
| Same-day round trip | yes (PDT limits) | yes | yes | no (T+1 lockup) |
| Foreign ownership limit | none | 49% (with NVDR workaround) | none (HK), restricted (CN via Connect) | Connect/QFII |
| Major flow signal | none specific | NVDR data | Stock Connect Northbound/Southbound | Stock Connect Northbound |
| Volatility profile | moderate, deep liquidity | lower vol, less liquid | moderate; gappy on news | higher vol, retail-driven |

---

## Operational reminders

- **Always check current rules.** Exchanges adjust tick tables, sessions, and limits periodically. Use the official exchange website for current parameters.
- **Currency risk** if you trade non-home-currency markets. A 10% stock gain in THB can be wiped by a 10% THB depreciation in USD terms. Many cross-border traders FX-hedge longer-term positions.
- **Cross-listing arbitrage** (e.g., ADR vs ordinary, H vs A) requires careful attention to settlement and FX, plus dividend timing differences.
- **Tax treatment varies widely.** Consult a local advisor. Capital gains, dividend withholding, and stamp duty (HK charges 0.13% per side) all affect after-tax returns.
