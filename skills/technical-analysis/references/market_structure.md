# Market Structure

The foundation of price analysis. Before any pattern or indicator is overlaid, you should be able to look at a chart and answer: *what is the market doing right now?*

## Table of contents
1. Dow Theory (the original framework)
2. Trend identification
3. Support and resistance
4. Swing structure (HH/HL vs LH/LL)
5. Wyckoff: accumulation and distribution
6. Elliott Wave (and a critical view)
7. Market profile / volume profile
8. Order flow basics

---

## 1. Dow Theory

Charles Dow's six tenets — still the bedrock of trend analysis:

1. **The averages discount everything.** Price reflects all known information.
2. **The market has three trends.** Primary (months–years), secondary (weeks–months, counter-trend retracements of 33–66%), minor (days–weeks, noise).
3. **Primary trends have three phases.** Accumulation → public participation → distribution (uptrend), and the reverse for downtrends.
4. **Averages must confirm each other.** A breakout in one index without confirmation by a related index is suspect (originally Industrials + Transports).
5. **Volume confirms trend.** Volume expands in the direction of the primary trend, contracts on counter-trend moves.
6. **A trend is in effect until a clear reversal signals otherwise.** Don't anticipate; require evidence.

**Modern use:** treat Dow Theory as the "always-on" filter. Define the primary trend on a higher timeframe (weekly/daily) and trade only setups in its direction unless you have a specific contrarian thesis.

---

## 2. Trend identification

A trend is operationally defined three ways. The strongest signals show all three:

| Method | Uptrend criterion | Downtrend criterion |
|---|---|---|
| **Price structure** | Sequence of higher highs (HH) and higher lows (HL) | Lower highs (LH) and lower lows (LL) |
| **Moving averages** | Price > 50 EMA > 200 EMA, both sloping up | Price < 50 EMA < 200 EMA, both sloping down |
| **ADX / DMI** | ADX > 25 with +DI > −DI | ADX > 25 with −DI > +DI |

**Range / no-trend:** ADX < 20, MAs flat and tangled, price oscillating around a midline. Stop trying to ride a trend; switch to mean-reversion tools.

**Slope and angle.** A trend that is too steep (>60° on linear-price chart) tends to mean-revert; a 30–45° trend has the longest mean duration. Use log-scale for assets that compound (stocks held >6 months, crypto).

---

## 3. Support and resistance (S/R)

**What S/R actually is:** a price zone where prior order flow concentrated — buys (support) or sells (resistance) that the market remembers because participants have unfilled orders or memory of pain at that level.

How to draw it:

- Connect at least **two** prior swing points. Three is better.
- Prefer **zones** (a band of a few ticks/percent) over precise lines. Markets don't respect single-tick precision.
- **Round numbers** (1000, 10,000, 100, 50) act as S/R because humans cluster orders there.
- **Prior all-time highs / lows** are the strongest S/R levels in their respective directions.
- **Polarity flip:** broken resistance becomes support, broken support becomes resistance. This is the single most useful S/R principle.

**Anchored VWAP** (volume-weighted average price anchored to a key event — earnings, IPO, swing high) gives a dynamic S/R level used by institutions. See `indicators.md`.

**Pivot points** (classical, Fibonacci, Camarilla) provide pre-computed daily S/R levels widely used by day traders. Formula:
- Pivot P = (H + L + C) / 3 (prior session)
- R1 = 2P − L, S1 = 2P − H
- R2 = P + (H − L), S2 = P − (H − L)

---

## 4. Swing structure

Mark every meaningful swing high and swing low on the chart. The sequence tells you the trend:

- **Uptrend:** HH-HL-HH-HL...
- **Downtrend:** LH-LL-LH-LL...
- **Trend reversal candidate:** uptrend that prints a lower low, or downtrend that prints a higher high. This is the *change of character* (CHoCH).
- **Trend confirmation reversal:** the new direction prints its first opposite-direction structure (e.g., after CHoCH down, a clear LH-LL pair).

Swing-based stops should sit *just beyond* the most recent counter-trend swing point — never on it (stop hunts target round levels and obvious swing points).

---

## 5. Wyckoff: accumulation and distribution

Richard Wyckoff's framework explains how large operators ("composite man") accumulate before markups and distribute before markdowns. The four phases:

1. **Accumulation** — sideways range after a downtrend. Selling exhausts; smart money absorbs supply. Look for **Spring** (false breakdown that fails) and **Sign of Strength** (high-volume rally back into the range).
2. **Markup** — trending advance with healthy pullbacks (Last Point of Support).
3. **Distribution** — sideways range after an uptrend. Buying exhausts. Look for **Upthrust** (false breakout that fails) and **Sign of Weakness** (high-volume decline).
4. **Markdown** — trending decline with bearish rallies (Last Point of Supply).

**The actionable Wyckoff signal:** a Spring or Upthrust on heavy volume that immediately reverses back into the range — these are high-conviction reversal triggers.

---

## 6. Elliott Wave — and a critical view

Elliott Wave Theory holds that markets move in 5-wave impulses (in the direction of the trend) followed by 3-wave corrections (A-B-C). Sub-waves repeat the pattern fractally.

Useful aspects:
- The idea that corrections are *3-wave* and impulses are *5-wave* is genuinely informative.
- Fibonacci retracements (38.2%, 50%, 61.8%) often correspond to wave 2 and 4 endpoints.

Honest caveats:
- Wave counts are notoriously subjective — different analysts produce different counts on the same chart.
- Predictions made on Elliott alone have poor base rates outside very clean trends.
- Treat it as a **narrative scaffold** not a precision tool. Combine with structure and volume.

---

## 7. Market profile / volume profile

**Volume profile** plots traded volume on the vertical (price) axis rather than horizontal (time). Output:

- **POC (Point of Control)** — price with the most volume traded; strong magnet and S/R.
- **Value Area (VA)** — typically 70% of volume around the POC.
- **Value Area High (VAH) / Low (VAL)** — boundaries.
- **High-Volume Nodes (HVN)** — sticky zones (consolidation likely).
- **Low-Volume Nodes (LVN)** — price tends to move *through* these quickly (acceptance is poor).

Profiles can be built per session, per week, per visible range, or anchored to an event.

**Market profile** (Peter Steidlmayer's TPO chart) is similar but uses time-price-opportunities rather than volume. The vocabulary (initial balance, single prints, poor highs/lows) is widely used by professional intraday traders.

---

## 8. Order flow basics

For intraday traders. Pure technicals abstract over the order book; order flow looks inside it.

- **Bid/ask imbalance:** more aggressive buyers (lifting offers) vs sellers (hitting bids).
- **Footprint chart:** shows bid-traded vs ask-traded volume *within each candle*.
- **Delta:** ask-volume minus bid-volume per bar. Persistent positive delta in a falling market = absorption (often precedes reversal).
- **Iceberg orders:** hidden size that refills at the same price; visible as repeated prints at one level with no level break.

Order flow is a specialty discipline — most retail traders should master structure, S/R, and indicators before going here.

---

## The "fast read" checklist

Before any trade, in 30 seconds:

1. Higher-timeframe trend: up, down, or sideways?
2. Lower-timeframe trend: same or opposite?
3. Where is current price relative to the nearest major S/R?
4. Is price coming *into* support, *out of* resistance, or in the middle of nowhere?
5. Is volatility expanding or contracting (ATR rising or falling)?
6. Is volume confirming the recent move or fading?

If the answers don't compose into a clear story, the setup isn't there yet.
