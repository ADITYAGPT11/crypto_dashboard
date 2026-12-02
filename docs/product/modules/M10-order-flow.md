# M10 · Order flow & volume (ATAS-grade, crypto)

**Status:** ✅ built 2026-11-29, all five phases (rule set r14). Page `/orderflow/:symbol`;
engine `backend/src/greenmtm/{orderflow,analysis/profile.py,analysis/orderflow.py,analysis/confirmation.py}`
through `engine.analyze_orderflow`; API `/api/v1/orderflow/{symbol}`. Not built: true icebergs,
sweeps and stop runs by order id (no MBO data on crypto public feeds), TPO letters on the chart
(single prints are computed), alerts.

**Goal:** the order-flow and volume toolset of ATAS, rebuilt free for crypto, with the detectors
in the GreenMTM engine (Python, no look-ahead, mirrored twins, measured), so every signal can
show its record (n, Wilson 95% range, break-even) instead of only a picture.

## Sources (read 2026-11-29)

| Source                    | What we took                                                                                                                                                                | Link                                                        |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| poxisFX blog (Amir Nazar) | the method: context → arrival → reaction → invalidation; absorption, exhaustion, stacked imbalances; balance vs imbalance; POC/VAH/VAL, HVN/LVN, composite; his ATAS layout | [poxisfx.com/blog](https://poxisfx.com/blog/index.html)     |
| poxisFX Instagram         | not readable without login; the blog is the same author and material                                                                                                        | [instagram.com/poxisfx](https://www.instagram.com/poxisfx/) |
| ATAS help centre          | exact settings: footprint modes and colour schemes, imbalance rule and filters, Big Trades, Volume Profile & TPO, Peaks & Valleys, chart types                              | [help.atas.net](https://help.atas.net/en/support/home)      |
| ATAS product pages        | tool catalogue: Cluster Search, Cluster Statistic, CVD Pro, Tape Patterns, DOM Levels, Dynamic Levels, Stacked Imbalance, MBO tools                                         | [atas.net/features](https://atas.net/features/)             |
| Binance archive           | tick data for history: `futures/um/daily/aggTrades` (BTC ≈ 25 MB zip/day, SOL ≈ 4 MB, ~270k rows/day)                                                                       | [data.binance.vision](https://data.binance.vision/)         |

Not copied: names of proprietary models, course content, ATAS's closed algorithms (RangeX etc.).

## 1 · The method (poxisFX), as rules we can compute

Context first, footprint second. "A perfect absorption print at a meaningless price is a perfect
signal to do nothing."

**Confirmation model: four checks in order, any failure = no trade**

| Step           | Question                                                          | Pass                                                                                                                           | Computable as                                                                                      |
| -------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------- |
| 1 Context      | is the level real, and does the market state allow the direction? | VAH/VAL/POC (current or previous session), HVN, LVN edge, prior extreme with volume; balance ⇒ fade edges, imbalance ⇒ go with | session profiles + state classifier (below)                                                        |
| 2 Arrival      | how did price get here?                                           | slow, grinding, losing momentum                                                                                                | speed (ATR-normalised move per bar), volume vs average, stacked imbalances _into_ the level = fail |
| 3 Reaction     | is anyone defending it?                                           | absorption, exhaustion, or a CVD turn at the level; a bounce alone is not evidence                                             | detectors below                                                                                    |
| 4 Invalidation | where is the idea wrong?                                          | a price beyond the level (never at it), affordable for the size                                                                | level ± buffer; the existing risk rules                                                            |

**Patterns** (illustrative thresholds from the source; ours in ATR / percentiles):

- **Absorption:** volume well above surrounding bars, concentrated at 1–2 prices; price fails to
  progress; bar delta strongly one way while the bar closes against it; holds on a retest on
  lighter volume (the retest is the confirmation). Failure: the level breaks hard ⇒ stop beyond.
- **Exhaustion:** volume spike at a new session extreme; delta strongly with the move at the
  extreme; bar closes well away from the extreme; next bar fails to extend on lighter volume.
  Confirmed afterwards, never anticipated. Absorption = heavy selling _stays_ at the low;
  exhaustion = selling _shrinks_ row by row to nothing at the low.
- **Stacked imbalance:** ≥ 3 consecutive prices each imbalanced the same way at ≥ 3 : 1 against
  the diagonal, with a minimum-volume floor on the bigger side (course example: 20 contracts).
  Uses: a level that tends to be defended on return; breakout confirmation (a breakout without
  imbalances "drifts through an empty area").
- **Delta divergence:** price makes a new extreme, CVD does not. A question, not a signal; only at
  a context level. CVD reset at session start, drawn as candles.
- **Delta vs close:** positive delta with a close near the low (or the mirror) is "the most
  reliably interesting thing a footprint shows".

**Market state (balance vs imbalance)**

|                 | Balance                        | Imbalance                    |
| --------------- | ------------------------------ | ---------------------------- |
| Profile         | fat, symmetrical               | thin, elongated              |
| POC             | stable                         | migrating session to session |
| Value edges     | rejected, price returns inside | broken and held (acceptance) |
| CVD             | oscillates                     | trends one way               |
| Pullback volume | like the pushes                | lighter than the pushes      |
| Works           | fade edges, target POC         | buy pullbacks, trail         |

**Acceptance vs touch:** judged by time and volume beyond the edge, not distance.

**Profile setups:** (1) value-area rotation in balance (fade VAH/VAL → POC); (2) **failed auction**:
open outside yesterday's value, trade back in and hold ⇒ target the far edge (his favourite);
(3) HVN defence with absorption ⇒ target the nearest LVN. LVNs are targets and failure warnings
(stalling inside an LVN = the breakout is failing). Composite profile 2–3 weeks; naked POCs
attract price.

**His ATAS layout:** volume bars (bar ≈ 1–3 min of normal activity), footprint Bid × Ask at one
tick with cluster delta, imbalance 3 : 1 + min volume + stacked ≥ 3, profiles = developing
session + previous session (levels extended) + composite POC only, value area 70%, CVD pane
(session reset, candles), small DOM for thin areas, replay for practice.

## 2 · ATAS tool catalogue (what "same quality" means)

| Tool                                   | What it does                                                                    | Key settings / defaults                                                                                                                                                                                                                                                                                                                                                                              |
| -------------------------------------- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Footprint (cluster chart)              | per bar × price: bid, ask, volume, trades, delta                                | content: Volume · Trades · Volume+Delta · Delta · Bid×Ask (+centred) · Bid/Ask; mode: full row, bid/ask / volume / trades / delta profile, bid/ask ladder; colour: delta, solid, volume / trades / bid-ask proportion, heatmap by volume / trades / delta with upper cut-off %; max level per bar (volume, trades, bid, ask, ±delta); value area per bar; values divider; text only when wide enough |
| Bid/Ask imbalance                      | ask at price P vs bid at P − 1 tick (and the mirror)                            | rate 150% default (traders use 300%), volume filter, minimum difference, ignore zero values                                                                                                                                                                                                                                                                                                          |
| Footprint filters                      | highlight cells                                                                 | by bid, ask, volume, trades, relative volume (% of max), relative trades                                                                                                                                                                                                                                                                                                                             |
| Stacked Imbalance                      | zones from consecutive imbalances, extended as S/R                              | ratio, number of adjacent levels                                                                                                                                                                                                                                                                                                                                                                     |
| Cluster Search                         | scanner for abnormal cells                                                      | bid, ask, volume, delta, trades, time; candle direction; distance from extremes; time window                                                                                                                                                                                                                                                                                                         |
| Cluster Statistic                      | table under the chart, 16 metrics per bar                                       | volume, session volume, volume/sec, bid, ask, trades, delta, max/min delta, delta change, session delta, delta/volume, session delta/volume, time, duration, height                                                                                                                                                                                                                                  |
| Big Trades                             | reassembled large aggressive orders, sized markers                              | cumulative vs separate trades; auto filter (strong/medium/weak) or min/max volume; execution price last/start/VWAP; price location any / high / low / body / upper or lower wick; zones (biggest only, shadow/body mode, extend N bars, session reset)                                                                                                                                               |
| Delta / CVD / CVD Pro                  | bar delta, session CVD, CVD by trade size                                       | reset period, candles, size buckets (large vs retail)                                                                                                                                                                                                                                                                                                                                                |
| Volume Profile & TPO                   | per period profile + TPO                                                        | period M1 … monthly / custom session; POC by volume / trades / delta / bid / ask; VA 70% line/area, extend; peaks & valleys (sensitivity 10 levels, HVN/LVN labels, alert on touch); TPO letters/blocks, single prints, buying/selling tails, initial balance; split / merge profiles                                                                                                                |
| Maximum / Dynamic Levels               | period POC/VAH/VAL, and how they migrated                                       | alerts on test / shift                                                                                                                                                                                                                                                                                                                                                                               |
| VWAP                                   | session / week / month VWAP                                                     | σ bands; anchored VWAP drawing                                                                                                                                                                                                                                                                                                                                                                       |
| DOM Levels                             | resting-liquidity heatmap on chart                                              | hold dynamics, mirror zones (resistance → support)                                                                                                                                                                                                                                                                                                                                                   |
| Smart DOM / DOM                        | ladder with traded bid/ask, profile, rolling footprint                          | —                                                                                                                                                                                                                                                                                                                                                                                                    |
| Smart Tape / Order Flow ind.           | prints reassembled, filtered, on chart as bubbles                               | min size, aggregation                                                                                                                                                                                                                                                                                                                                                                                |
| Tape Patterns / Speed of Tape          | tape speed anomalies                                                            | —                                                                                                                                                                                                                                                                                                                                                                                                    |
| Chart types                            | time, seconds, tick, **volume**, **delta**, range, Renko (with wicks), reversal | volume bars recommended for footprints                                                                                                                                                                                                                                                                                                                                                               |
| Replay                                 | step through a past session tick by tick                                        | —                                                                                                                                                                                                                                                                                                                                                                                                    |
| MBO tools (Iceberg, Stop Runs, Sweeps) | need order ids (Rithmic)                                                        | **not available on crypto public feeds**: we approximate (below)                                                                                                                                                                                                                                                                                                                                     |

## 3 · Crypto data: what is possible free

| Need         | Source                                                                   | Note                                                                                                       |
| ------------ | ------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------- |
| Live prints  | Binance `aggTrade` (`m` = buyer is maker ⇒ sell aggressor), OKX `trades` | aggTrade merges fills of one taker at one price; same time + side across prices ≈ ATAS "cumulative trades" |
| Tick history | `data.binance.vision` aggTrades (daily zips)                             | backfill footprints and detectors for any day                                                              |
| Book         | Binance depth 1000 + diff, OKX 400 / 5000 REST, Delta L2                 | already recorded for the heatmap                                                                           |
| Stop runs    | liquidations `!forceOrder@arr`, OKX `liquidation-orders`                 | the crypto stand-in for ATAS's MBO stop-run tracker                                                        |
| Sweeps       | one taker order crossing several prices within a few ms                  | approximate from aggTrade timing                                                                           |
| Icebergs     | traded at a price > visible size there, refills                          | heuristic only (no order ids)                                                                              |
| Sessions     | 24/7                                                                     | default session = UTC day; optional Asia / London / New York windows                                       |

Rules carried over from the source: footprints mean little on thin markets, so a coin needs a
minimum traded volume before detectors run; footprints are per exchange (Binance perp by
default), never mixed across venues.

**Multi-venue feeds (2026-11-30, shipped):** `backend/src/greenmtm/feeds/` collects Binance
(spot + perp), OKX, Bybit (spot + perp each), Coinbase (spot) and Delta (perp) into one generic
structure (trades, liquidations, OI, funding; base units, USD notional, ms) and pushes it to the
page over `/api/v1/flow/{symbol}/stream`. What sums across venues: taker delta (perp and spot
separately), OI, liquidations, funding (mean), and resting books (Binance, OKX, Bybit 1 000
levels, Coinbase spot full book, Delta; `depth/recorder.py`, pushed once a second as a `book`
frame). What never does: the footprint.

**Options walls (2026-12-02, shipped):** `backend/src/greenmtm/options/` polls options open
interest by strike once a minute from Deribit, OKX, Bybit and Delta; `analysis/options.py`
picks the call wall (most call OI at or above spot) and put wall (most put OI at or below) per
expiry window; snapshots kept in `option_walls`. Page: **⊤⊥ Walls** chip (step lines, edge tag
when off screen) and an **Options** tab (walls, P/C, OI by strike, venue shares). Not yet:
gamma-weighted walls, max pain, Binance options. **Wall record (r16):** `analysis/wall_record.py`,
`/api/v1/options/{symbol}/record`, shown in the Options tab; n 0 so far (history starts when the
engine runs). Not yet: a "wall fate" read (held / eaten / pulled), and
any measured record for the all-venue reads.

## 4 · Gap: what we have vs ATAS

| Area       | Have                                                                | Missing                                                                                                                                                            |
| ---------- | ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Footprint  | live since page open, sells × buys, 3× diagonal, bar POC, bar delta | **history** (server collector), modes (delta, volume, profile, heatmap colour), min-volume filter, **stacked imbalance zones**, cluster statistics, cluster search |
| Delta      | bar delta, CVD line                                                 | session reset, CVD candles, CVD by trade size                                                                                                                      |
| Profile    | visible-range VP, POC/VAH/VAL                                       | **session / previous / composite profiles**, naked POC, HVN/LVN peaks & valleys, TPO, single prints, initial balance, dynamic POC                                  |
| Detectors  | sweeps (`sweeps.py`)                                                | **absorption, exhaustion, divergence, failed auction, acceptance, state (balance/imbalance)**, big-trade zones                                                     |
| Method     | six-item checklist                                                  | **4-step confirmation model** per level, measured                                                                                                                  |
| Live tools | heatmap, big trades bubbles                                         | smart tape, DOM ladder, speed of tape, liquidation cascades                                                                                                        |
| Bars       | time                                                                | volume bars, range bars                                                                                                                                            |
| Practice   | —                                                                   | replay                                                                                                                                                             |

## 5 · Build plan (each phase shippable on its own)

| Phase                          | What                                                                                                                                                                                                                                                                                                                                          | Where                                                   | Done when                                                                                   |
| ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| **1 Footprint engine**         | aggTrades collector (live WS + daily archive backfill) → per-bar × per-tick bid/ask volume, trades, max print; API `/api/v1/footprint/{symbol}`; chart renders history; modes Bid×Ask / Delta / Volume / heatmap colours; imbalance (ratio, min volume, ignore zero); stacked zones; cluster statistics table; CVD candles with session reset | `backend/src/greenmtm/orderflow/`, `store`, chart layer | a past day's footprint matches a recount of the archive file; tests on synthetic prints     |
| **2 Session profiles & state** | session (UTC day + optional sessions), previous, composite (2–3 weeks) profiles; POC/VAH/VAL 70% extended; naked POCs; HVN/LVN (sensitivity N levels); initial balance; TPO + single prints; balance/imbalance classifier; acceptance vs touch                                                                                                | `analysis/profile.py`, chart overlay                    | invariants: no look-ahead (developing profile only uses closed trades), scale invariance    |
| **3 Detectors**                | absorption, exhaustion, stacked-imbalance level, delta divergence, delta-vs-close, failed auction, big-trade zones (wick/body), liquidation cascade                                                                                                                                                                                           | `analysis/orderflow.py`, through `engine.analyze`       | bullish rule + mirrored twin; `test_invariants.py`; golden snapshot; `RULESET_VERSION` bump |
| **4 Confirmation model**       | per context level: Context ✓ · Arrival ✓ · Reaction ✓ · Invalidation price; shown like the checklist ("3/4"); measured over history                                                                                                                                                                                                           | engine + Patterns sheet                                 | every figure shows n, Wilson 95% and break-even; observation wording only                   |
| **5 Live tools**               | smart tape (reassembled prints, size filter), DOM ladder with traded volume, speed of tape, CVD by size, DOM-levels hold / pull, volume bars, replay                                                                                                                                                                                          | browser + engine                                        | —                                                                                           |

Order of value: 1 → 2 → 3 → 4 deliver the poxisFX workflow end to end; 5 is ATAS polish.

**Layout (2026-11-30, shipped):** the page is organised by the seven standard tools (toolbar
chips), plus crypto positioning (open interest pane, liquidation markers, funding; Binance,
else OKX), a Reads tab (one observation per standard use) and a "What is order flow" guide.
Simple / Pro and Learn were removed (Learn taught the 4/4 model, which measured below random
touches); the model stays as the 4/4 tab. Kept from 2026-11-29: always-visible legend and hover
tips, display-only candles for tick-less hours.

## Acceptance (module)

- Footprint and profile numbers reproduce from raw aggTrades exactly (tests).
- No detector uses a trade after the candle it reports on.
- Every detector has a measured record before it is shown as more than "observed".
- Thin coins (below the volume floor) show footprints labelled "thin: unreliable" and run no
  detectors.
