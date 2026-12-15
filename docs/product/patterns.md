# Pattern, zone and order-block rules (rule set `2026.12-r17`)

The written rules behind `backend/src/greenmtm/analysis/`. Code and this page must agree; when they
don't, the code wins and this page is fixed in the same change. Any change to a threshold or rule
is a **new rule-set version** (`RULESET_VERSION`), measured from scratch.

## Rules every detector follows

| Rule                                                                                                 | How it is enforced                                                                                            |
| ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| Closed candles only; a hit confirms on candle _i_ using only candles ≤ _i_                           | `tests/test_invariants.py::test_no_look_ahead` (each hit must reappear, identical, on the history cut at _i_) |
| Thresholds in ATR(14), never in price units                                                          | `test_scale_invariant_and_deterministic` (prices × 1000 → same hits)                                          |
| Swings are used only once confirmed (3 candles each side, known 3 candles later)                     | `swings.py::Swing.known_at`; prefix test                                                                      |
| Bearish patterns (chart and candlestick) are the bullish rule upside down                            | `common/series.py::mirror`; `test_bearish_patterns_are_mirrored_bullish_ones`, `test_candlesticks.py`         |
| Every detection's invalidation price is behind and its measured move ahead of the confirmation close | `test_plan_is_ordered_stop_entry_target` (internal: not shown in the app since r10)                           |
| Zones, order blocks and gaps exist from the close of the candle that formed them                     | `test_levels_known_when_formed`                                                                               |
| Every pattern in the catalogue can fire on real data                                                 | `test_every_pattern_in_the_catalogue_can_fire`                                                                |
| Any rule change shows up as a reviewed diff                                                          | `tests/test_golden.py` on a year of real ETH 4h candles                                                       |

## Setup checklist (`analysis/checklist.py`, since r10)

Every pattern gets six yes/no checks read at its **confirmation candle** (only candles up to it),
shown as "4/6 checks" in the pattern rows under the chart (chart labels carry the name only), the Dashboard scanner and alerts. It
describes the context the pattern formed in. It is **not** a probability and has not been
measured against outcomes (the owner removed the trade plan and all win-rate statistics on
2026-11-22, `DECISIONS.md`). Bullish form; bearish setups use the mirror.

| Check      | Passes when                                                                                             |
| ---------- | ------------------------------------------------------------------------------------------------------- |
| Location   | the pattern formed at an intact bullish order block or demand zone (`location.py`, below)               |
| RSI        | RSI(14) between 50 and 70 (shorts 30–50); above 70 (below 30) fails and is marked overbought (oversold) |
| Volume     | the confirmation candle traded ≥ 1.5× the mean volume of the 20 candles before it                       |
| VWAP       | the confirmation close is above the rolling VWAP(20) (below for shorts)                                 |
| ATR        | ATR(14) is at or above its own 50-candle mean (volatility expanding)                                    |
| Supertrend | Supertrend(10, 3) points up (down for shorts)                                                           |

VWAP is rolling over 20 candles (typical price × volume) rather than session-anchored, so it means
the same on every timeframe. Supertrend: bands at hl2 ± 3 × ATR(10) that only tighten while price
stays on their side; the trend flips when a close crosses the opposite band.

## Location

A level counts when it was **known before the pattern's first candle** and **still intact at
confirmation**, its side matches the trade (demand / bullish block for longs; supply / bearish
block for shorts), and the pattern's extreme (low for longs, high for shorts) is inside it ±0.25 ATR.
Levels can come from a higher timeframe; matching is by time.

| Location     | Meaning                                            |
| ------------ | -------------------------------------------------- |
| `confluence` | at a zone and an order block                       |
| `zone`       | at a demand (long) or supply (short) zone          |
| `orderBlock` | at a bullish (long) or bearish (short) order block |
| `openSpace`  | neither                                            |

## Chart patterns (in-house)

The "Plan" columns below are each detector's internal invalidation price and measured move. They
keep the detectors honest in the invariant tests and are not shown in the app (no trade plan since
r10).

| Pattern                                   | Rule (bullish form; bearish twin by mirroring)                                                                                                                                                                                                                                                                                                                                                                                                                                                                    | Plan                                                                          | Source                                      |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- | ------------------------------------------- |
| Double bottom / top                       | **Prior downtrend**: the first low ≥ 2 ATR below the close 20 candles before it. Two swing lows 6–60 candles apart within 0.6 ATR, no lower low between, peak (highest high strictly between the two lows' candles, never a low's own wick; r11) ≥ 1.5 ATR above them; first close above that peak within 20 candles of the second low, once the low is confirmed; no signal when that close is already past the target                                                                                           | stop = lower low − 0.2 ATR; target = neckline + height                        | Bulkowski, _Encyclopedia of Chart Patterns_ |
| Triple bottom / top (r13)                 | As the double bottom with a third low: three swing lows within 0.6 ATR of each other, each gap 6–60 candles, no lower low, both peaks (strictly between the lows' candles) ≥ 1.5 ATR above them, prior downtrend; first close above the higher peak within 20 candles of the third low. Its breakout is not also listed as a double bottom                                                                                                                                                                        | stop = lowest low − 0.2 ATR; target = neckline + height                       | Bulkowski                                   |
| Inverse H&S / H&S                         | **Prior downtrend** into the left shoulder (as double bottom). Three swing lows 3–40 candles apart, neither side (shoulder to head) more than twice as long as the other (r12); head ≥ 0.5 ATR below both shoulders; shoulders within 1 ATR; neckline through the two peaks (may slope) ≥ 1.5 ATR above the head and 0.5 ATR above each shoulder; first close above the neckline within 25 candles of the right shoulder; a close below the right shoulder first fails it; no signal when already past the target | stop = right shoulder − 0.2 ATR; target = neckline + head depth               | Edwards & Magee ch. 6                       |
| Bull / bear flag                          | Pole ≥ 3 ATR in 3–15 candles ending at a 15-candle high; pause of ≥ 3 candles giving back ≤ half the pole and drifting **sideways or against the pole** (least-squares slope of its closes ≤ 0); first close above the pause's high within 20 candles                                                                                                                                                                                                                                                             | stop = pause low − 0.2 ATR; target = breakout + pole                          | Edwards & Magee ch. 11                      |
| Bull / bear pennant (r13)                 | The flag rule; named a pennant when the least-squares line of the pause's highs falls and that of its lows rises, each by ≥ 0.25 ATR (converging); drawn with those lines                                                                                                                                                                                                                                                                                                                                         | as flags                                                                      | Edwards & Magee ch. 11; Bulkowski           |
| Ascending / descending triangle           | Lines through the last 2–3 swing highs and lows, at least 5 in all (3 + 2 or 3 + 3, Bulkowski's minimum touches; r11) (least squares, every swing within 0.4 ATR); upper line flat (moves ≤ 0.6 ATR over the formation), lower rising; 10–100 candles; height at start ≥ 2 ATR; end ≥ 25% narrower; breakout at most 75% of the way from the start to the apex (r12); closes inside (±0.25 ATR); first close beyond either line                                                                                   | stop = last swing low − 0.2 ATR; target = breakout + height at start          | Edwards & Magee ch. 8                       |
| Symmetrical triangle (up / down)          | As above with a falling upper and rising lower line; either breakout                                                                                                                                                                                                                                                                                                                                                                                                                                              | as triangles                                                                  | Edwards & Magee ch. 8                       |
| Falling / rising wedge                    | Both lines falling, the upper steeper (converging); apex rule as triangles; breakout above the upper line (or below the lower: against the bias)                                                                                                                                                                                                                                                                                                                                                                  | stop as triangles; target = the wedge's start (highest high of the formation) | Edwards & Magee ch. 10; Bulkowski           |
| Rectangle; rising / falling channel (r13) | The triangle detector with parallel lines: the width at the breakout within 25% of the start's (no apex rule). Both lines flat (≤ 0.6 ATR over the formation) = rectangle; both rising / falling = channel. Breakout either way                                                                                                                                                                                                                                                                                   | stop as triangles; target = breakout + height at the breakout                 | Edwards & Magee ch. 9; Bulkowski            |
| Cup with handle / inverted (r13)          | Two confirmed swing-high rims 20–150 candles apart, within 15% of the cup's depth of each other, nothing between them above the lower rim; depth ≥ 3 ATR; U-shaped: ≥ 60% of the cup's closes in its lower half (a V has 50%); handle from the right rim of ≥ 3 candles and ≤ half the cup's length, dipping ≥ 0.5 ATR, never closing in the lower half; first close above the right rim                                                                                                                          | stop = handle low − 0.2 ATR; target = breakout + depth                        | Bulkowski; O'Neil                           |

A breakout against a pattern's usual direction (an ascending triangle or falling wedge breaking
down, a descending triangle or rising wedge breaking up) is a signal in the breakout's direction,
as Bulkowski counts it (r12; a failed pattern with no signal until r11). The wedge's measured move
then is the height at the start, like a triangle's. Triangles and wedges need no prior trend
(they continue or reverse); flags have their pole.

**Volume while it formed** (r12, information only): for flags (the pause) and triangles, wedges,
rectangles and channels (start to breakout) the app shows "VOL↓" when the least-squares slope of volume over the
formation is negative (`checklist.formation_volume`). Textbooks expect falling volume (Bulkowski:
about three times in four); it is not one of the six checks and never changes the score.

## Liquidity sweeps (`analysis/sweeps.py`, r13)

The smart-money (ICT) swing failure, bullish form; the bearish twin by mirroring. A confirmed
swing low that is also the lowest low of the 20 candles before it (an obvious low, where stops
gather), 5–60 candles old and intact (no low below it since); one candle trades ≥ 0.1 ATR below
it and closes back above it, confirming on that close. When a candle sweeps several lows, the
lowest it closes back above is named. Plan (internal): stop = the wick − 0.2 ATR, target 1.5 R.
Not in Bulkowski or Edwards & Magee: no textbook statistic exists for it.

## Candlestick patterns (in-house since r5)

Written in `analysis/candlesticks.py` to Nison (_Japanese Candlestick Charting Techniques_) and
StockCharts ChartSchool; the bullish rule once, the bearish twin on the mirrored series (upside
down a hammer is a shooting star and an inverted hammer a hanging man). TA-Lib's `CDL*` functions
were used until r4 and dropped (`DECISIONS.md` 2026-11-21): four of them demand a gap between
candle bodies that a 24/7 market never has (on a year of BTC, ETH and SOL every hit had a "gap" of
under 0.05 ATR, a one-tick difference), and their hammer family accepts a shadow just longer than
the body.

| Pattern (bullish / bearish twin) | Shape                                                                                                                                                                                         |
| -------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Bullish / bearish engulfing      | A down candle that is not a doji, then an up candle whose body covers its body (one end may be equal)                                                                                         |
| Hammer / shooting star           | Lower shadow ≥ 2 × the body; upper shadow ≤ 10% of the range                                                                                                                                  |
| Inverted hammer / hanging man    | Upper shadow ≥ 2 × the body; lower shadow ≤ 10% of the range; no gap required (StockCharts: "the essence of the reversal should not be lost without the gap")                                 |
| Morning / evening star           | A long down candle; a short-bodied star whose body lies wholly below the first body (touching allowed: the 24/7 form of the gap); a long up candle closing above the middle of the first body |
| Bullish / bearish harami         | A long down candle, then a short body inside its body                                                                                                                                         |

"Long" / "short" body = above / at most the mean body of the 10 candles before (TA-Lib's default
candle settings, the common quantification); doji = body ≤ 10% of the range.

The same for every pattern:

- **Trend**: the hammer family only (r12). A hammer and a hanging man are the same candle (as are
  an inverted hammer and a shooting star), named by the trend before it, so a hammer or inverted
  hammer needs the close before it below EMA(20) and ≥ 0.5 ATR below the close 5 candles earlier;
  the mirror gives the hanging man and shooting star the same rise. Engulfing, stars and harami
  have no trend filter (since r6: it did not raise the then-measured win rate on 2 years × 10
  coins and kept only a third of the cases; `DECISIONS.md`, 2026-11-22).
- **Size**: the pattern's range ≥ 0.8 ATR ("large relative to the last 10–20 days").
- **Confirmation** (Nison; Bulkowski's breakout): within 3 candles a close above the pattern's
  high; a close below its low first cancels it. The morning / evening star confirms itself on
  its third candle (StockCharts: no further confirmation needed).
- **Plan** (internal, not shown since r10): entry at the confirmation close; stop 0.1 ATR beyond the pattern's extreme; target
  1.5 R.

**Left out on purpose**: piercing line, dark cloud cover, kicking, abandoned baby (their gaps are
the pattern), three white soldiers / black crows (about once a year), doji (indecision, not a
direction).

## Demand and supply zones (base and departure, after Seiden)

- **Base**: 1–4 consecutive candles with body ≤ 50% of their range.
- **Departure**: the next candle's range ≥ 1.5 ATR, body ≥ 60% of range, closing beyond the base.
- **Demand**: proximal = highest body top of the base; distal = lowest low of base and departure.
  Supply mirrors it. Minimum height 0.25 ATR.
- Known when the departure closes. **Test** = price trades back in; **held** = closes back out on
  the original side; **broken** = close through the distal edge. "Fresh" = never tested.

## Market structure, order blocks, fair value gaps (ICT / SMC)

- **Break of structure**: first close beyond the latest known, unbroken swing high (low). In the
  trend's direction = **BOS**; first against it = **CHoCH**.
- **Order block**: the last opposite candle at or up to 5 candles before the lowest low (highest
  high) between the broken swing and the break: the displacement's origin. Full candle range.
  Known at the break's close; mitigated on the first trade back in; ends on a close through it.
- **Fair value gap**: candle 1's high below candle 3's low (bullish), at least 0.1 ATR; known when
  candle 3 closes; filled when price trades through it. Shown on the chart; not a location.

## Order-book liquidity (browser, observation only)

Full books of Binance USDⓈ-M (REST snapshot + diff stream, Binance's documented sync) and OKX
perpetuals (`books` channel, sequence-checked) are summed and bucketed into about 120 round price
steps across the range the books cover, sampled every 2 s since the page opened. The heatmap shows
the average resting size per chart bar; the pools table lists the largest buckets per side, a
**wall** being ≥ 3× the side's median bucket. Visible orders can be pulled or spoofed and their
owners are unknown, so liquidity is **not** used in any statistic.

## Order flow (M10, r14: `analysis/orderflow.py`, `profile.py`, `confirmation.py`)

Source of the method: poxisFX (context → arrival → reaction → invalidation); of the tool: ATAS.
Data: Binance perpetual aggTrades (archive by day + live recorder); `bid` = sold by takers,
`ask` = bought. Rows are `step = tick × n` (auto ≈ 14 rows per median bar). Each rule is
written for the long side; the short side is the same rule on the mirrored footprint.

- **Imbalance:** ask(r) ≥ ratio × bid(r − 1) (sell side: bid(r) ≥ ratio × ask(r + 1)); ratio 300%
  by default (ATAS 150%); the bigger side ≥ the 70th percentile of cell sizes over the last 30
  bars; a zero opposite side counts. **Stacked:** ≥ 3 consecutive rows in one bar; the zone holds
  until a later bar trades through it.
- **Absorption:** bar volume ≥ 1.5 × median of the previous 20 bars; sellers in the bar's low 35%
  ≥ 25% of its volume and ≥ 1.5 × the buyers there; close in the upper half. **Retest held:**
  within 24 bars, back in the zone on less volume, close above it, no close below first.
- **Exhaustion:** new 20-bar low, volume spike (1.5×), delta ≤ −10% of volume, close ≥ 40% up the
  range; next bar does not go lower, on less volume (known at that bar).
- **Trapped:** delta ≤ −25% of volume, close in the top 30% of the range, volume ≥ median.
- **Delta divergence:** pivot low (3 bars each side) below the previous one in the same UTC
  session within 40 bars, while session CVD at the low is higher. Known 3 bars later.
- **Failed auction:** open outside yesterday's value area, then two closes back inside.
- **Profiles:** session = UTC day; value area 70% grown from the POC (larger neighbour first);
  HVN / LVN = above / below every row within 10 rows; initial balance = first hour; single prints
  = runs of ≥ 3 rows touched by one 30-minute bracket; composite = last 10 complete sessions;
  naked POC = not traded through since. **State:** value areas overlapping ≥ 50% and POC moving
  ≤ 0.5 value areas = balance, else imbalance its way; in the session, acceptance beyond
  yesterday's value (≥ 30 min and ≥ 20% of the volume since) = imbalance.
- **Confirmation model:** at a level touch (prev POC/VAH/VAL, composite POC, HVN, LVN, naked POC,
  IB, unbroken stack). 1 context: state allows the side; 2 arrival: ≤ 0.6 ATR per bar over 6 bars,
  volume ≤ 1.5× normal, no stack pushing in; 3 reaction within 3 bars: a same-side absorption /
  exhaustion / trapped / divergence within 0.5 ATR, or two bars of delta the trade's way while
  the level holds (window still open = "waiting"); 4 invalidation: stop 0.25 ATR beyond the
  extreme, ≤ 1.5 ATR from the entry (reaction close). Record: +1R before the stop within 48 bars
  (both in one bar = loss), against every touch; n, Wilson 95%, break-even 50%.

## Options call / put walls (M10, r15: `analysis/options.py`)

Data: every listed option's open interest, Deribit (BTC / ETH inverse + USDC book), OKX, Bybit,
Delta, in base units, polled once a minute (`options/`). Merged by strike over venues and the
chosen expiries. An observation of positioning, not a detector: no candles, no ATR.

- **Window:** `all` listed expiries, `next` (nearest still open), `7d`, `30d`; expired dropped.
- **Spot:** median underlying price of the nearest expiry across venues.
- **Call wall:** the strike ≥ spot with the most call open interest. **Put wall:** the strike
  ≤ spot with the most put open interest. Ties → nearest spot. No open interest → no wall.
- **Mirror:** strikes reflected around spot with calls ↔ puts swap the walls (tested).
- **No look-ahead:** venues publish OI by strike only as it is now, so the chart draws a wall
  only where a snapshot recorded it (`option_walls`); none before the engine first ran.
- Reading a wall as resistance / support assumes dealers hedge those options; who is long or
  short can't be seen. Estimate, never shown as a probability.

### Wall record (r16: `analysis/wall_record.py`)

Fixed before any result was seen. 5m bars (OKX perp 1m candles), ATR = Wilder 14 of the bar
before. Known wall = newest snapshot at or before the bar's open, ≤ 5 min old (else the bar is
skipped for walls and controls alike). **Touch** (call wall): previous close below
`wall − 0.1 ATR`, the bar's high reaches it; put wall = the mirror. **Held** = 1 ATR back away
first; **broke** = 1 ATR through first; touch bar counts only the break; a later bar doing both =
broke; neither in 48 bars = unresolved. **Control:** the same rule at every other round level
(nice step ≥ 1% of price). One touch at a time per level and side. Break-even 50% (1 ATR either
way, before costs). Shown with n and Wilson 95%; "too early to read" under n 30.

## Double confirmation (r17: `analysis/follow_through.py`)

Was a skill script; the engine owns it since r17. **1st:** the pattern meets 4+ of the 6 checks.
**2nd:** one of the next 10 candles **closes** beyond the signal candle's high (long) / low
(short) on ≥ 1.5× the mean volume of the 20 candles before it (a wick is not enough). A close
through the pattern's extreme first = **invalid**; 10 candles with neither = **lapsed**; fewer
than 10 candles so far = **waiting**. Shorts = the mirror (tested). Shown as **2×**.

## Verification (r17, costs r18: `analysis/verify.py`)

What the chart shows, measured on the same candles, fixed before any result was seen. Start =
the close where the thing is known (pattern confirmation candle; for a double confirmation the
follow-through candle). **Reached** = price moves 1 × ATR(14) of that candle its way first;
**failed** = 1 ATR against first; a candle doing both = failed; neither in 20 candles = open,
not counted. Groups: each pattern + direction, each checklist score, 4+ checks, double
confirmed, and the **control**: the same rule from every candle's close (long and short). n +
Wilson 95%; under 30 = too few. **Break-even after costs (r18):** each case's round-trip cost
in ATR, `cost_r = 0.15% × close / ATR` (fees + slippage, `COST_PCT`), and break-even
`= 0.5 + mean(cost_r) / 2` (win 1 ATR − cost, lose 1 ATR + cost). ETH 4h: 54.4%. Shown in the 🧭 Desk and as ✓ / ✗
on each pattern row. First live read (BTC 4h, 2 996 candles): double confirmed 55% (46–64%,
n 113) vs any candle long 48%: no edge shown.

## Pooled study (r18: `research/pooled.py`, Phase 3)

The same verification over every research coin (`common/universe.py`, 10 coins), the last
730 days, per pattern timeframe (4h, 1d, 1h, 15m), fixed before any result was seen. **Split:**
cases that start before the window's midpoint are **year 1**, the rest **year 2**; nothing is
tuned on either. **Test:** year 1, one-sided exact binomial vs that group's after-cost
break-even, only groups with n ≥ 30 in both years; **Benjamini–Hochberg** at q 0.05 over every
tested group of the timeframe. **Verdict:** `edge` = passes FDR in year 1 AND year 2's Wilson low
is above its break-even; `inSampleOnly` = passes year 1 only; `below` = the whole sample's Wilson
high is under break-even; `tooFew` = n < 30 in either year; `noEdge` = the rest; controls (every
candle long / short) get none. Run in the background by the engine (refreshed daily or on a new
rule set), or `greenmtm research [tf…]`. First run (2026-12-03, 10 coins): **0 groups pass** on
any timeframe (4h 0 / 30, 1d 0 / 12, 1h 0 / 45, 15m 0 / 48); 4h double confirmed 55% (n 593) in year 1, 48%
(n 580) in year 2, break-even 54%; 15m 0 / 48 (break-even 69%: the 0.15% cost is large next to a
15m ATR). Gross of funding.

## Forward log (Phase 4: `forward/`)

Fixed before the first forward case (2026-12-03, r18). **Logged:** every double confirmation on
the 10 research coins × 15m, 1h, 4h, 1d whose follow-through candle closed after the log started
for the rule set (earlier ones are history: the pooled study covers them). The engine looks 20 s
after each candle close (and at least every 10 min), runs the chart's `analyze` on the last 1 500
candles and freezes the follow-through candle's close, ATR(14) and level. **Never edited:**
`forward_cases` and `forward_outcomes` refuse UPDATE and DELETE (SQLite triggers). **Outcome:**
the verification rule (`verify.first_move`, same as `first_moves`, tested to agree): 1 ATR its
way before 1 ATR against within 20 candles; open (neither) is final and not counted. **Compared
with the backtest:** the pooled study's double-confirmed record on the same timeframe (both
years): **consistent** = the backtest's rate lies inside the forward Wilson 95% range; **worse**
/ **better** = outside; under 30 resolved = too few. **Alerts:** a Telegram message per case,
only when found within one candle of its close (else logged as `late`), with the backtest and
forward records and "observation, not a trade signal". Tested: detection candle by candle equals
detection on the whole series afterwards (no look-ahead).

## Paper test: 4h trend rule (`analysis/trend_rule.py`, `forward/paper.py`)

Fixed before the first paper trade (2026-12-15, rule `trend4h-v1`, test
`trend4h-v1/every-signal`; any change = a new id and a new test). Long side; the short side is the mirror (tested). **Cross:** EMA 7 closes above EMA 34
after closing below it; the **line** is that close, ATR(14) is noted. **Angle:** within 10
closes, EMA 7 − line ≥ tan 20° × ATR × candles since the cross; cancelled if the EMAs cross back
first. **Entry:** market at that close (+0.02% slippage). **Stop:** line − 0.1 ATR; skipped if
under 0.5 ATR away. **Target:** 3R; a candle reaching both = the stop; gaps fill at the open.
**Time limit:** out at the close of the 120th candle. **Account:** $1,000, every signal on 20
coins with one open trade per coin (entries in time order, ties by coin order), risk 2% of the
closed equity at the entry candle, one trade's notional ≤ equity (the open trades together may
exceed it), 0.05% fee a side, funding not counted; **no new trade after the 100th**. **Judged:** mean R a trade with a 95% range; above 0 = edge shown, else no edge shown;
under 30 = too few. Backtest it is compared with: +0.41R [+0.26, +0.57] (n 468, 2017–2026) and
+0.33R [+0.15, +0.51] (n 334, 2022–2026), same mode, 20 coins, Binance spot 4h. Tested: same 468
trades as the research kernel; the ledger is each coin's own trades after the start; no
look-ahead; live passes equal one late pass.
