# Decision log

Append-only. One entry per non-obvious choice: date · decision · why · consequence.

### 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`

Why: AI sessions start cold; a small, curated map beats re-reading the repo each time.
Consequence: every behaviour change updates `STATUS.md`; structure changes update `PROJECT_MAP.md`.

### 2026-11-01 · Mind map as Mermaid in Markdown

Why: GitHub renders Mermaid natively — free, no tool to install, diffable, lives next to the code.
Consequence: `docs/context/MINDMAP.md` is the mind map; edit it like any other doc.

### 2026-11-01 · Removed the Arbitrage panel until a real spread engine exists

Why: nothing produced arbitrage events, so the UI showed a false "no opportunities" result. A
trading system must not display confidence it doesn't have.
Consequence: re-add in ROADMAP Phase 3, fed by fee- and USD/USDT-aware spread logic.

### (earlier) · Each exchange connects independently, subscriptions queued until open

Why: Delta's flaky handshake was blocking data from the other exchanges (commit `a605ed9`).

### (earlier) · Per-cell pub/sub store instead of React state for prices

Why (inferred from the code): tick-rate updates re-rendering the whole table would be too slow; `LiveMarketDataService` +
hooks re-render only the affected `PriceCell`.

### 2026-11-01 · Product docs: one spec per module in `docs/product/modules/`

Why: lets a session load only the module it's working on; flowcharts in Mermaid render on GitHub.

### 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved)

Why: research/backtest/statistics libraries (vectorbt, NautilusTrader, statsmodels, arch,
QuantStats) are Python-first; one server-side language for collector, research, signals and risk
keeps the M3↔M4 code-parity requirement achievable.
Not HFT: the product is research-driven with human execution (minutes-to-days holding), so the
latency budget is seconds. Escape hatch: modules talk via language-neutral messages/schemas, so a
latency-critical hot path (market data, execution) can be rewritten in Rust later if forward
tests prove latency costs money.

### 2026-11-01 · QuestDB for market data + PostgreSQL for app data (approved)

Why: the backend has several processes reading and writing at once (collector, signals, API), so an
embedded single-writer store (DuckDB) doesn't fit as the system of record. QuestDB is columnar,
built for market data, ingests very fast, and has trading-friendly SQL (`SAMPLE BY`, `LATEST ON`,
`ASOF JOIN` for spot/perp and cross-exchange alignment). Its weak spot is mutable relational data,
so signals, paper trades, risk state and config live in PostgreSQL. Both are free to self-host
(QuestDB OSS is Apache 2.0).
Rejected: TimescaleDB alone (simpler, one DB, but clunkier market-data queries); QuestDB alone
with app data as append-only events (viable, more design discipline).
Consequence: DuckDB + Polars stay as a _local research_ tool over Parquet exports. Revisit with
ClickHouse only if we store full tick/trade history at billions of rows.

### 2026-11-01 · QuestDB only; PostgreSQL deferred (supersedes the entry above)

Why: fewer moving parts. Phases 1–2 are pure market data. Signals and paper trades are stored as
append-only events in QuestDB (current state via `LATEST ON`), which also gives an audit trail.
Revisit: add PostgreSQL only if append-only app data proves painful in Phase 3.

### 2026-11-01 · One backend process with an in-process event bus; monorepo layout

Why: seconds-level latency budget; one process is simplest to run and debug. Modules communicate
only through Pydantic event models, so the bus can become NATS/Redis (or a module can move to
Rust) without rewriting module logic. Layout: `apps/web`, `backend/src/greenmtm`, `research/`,
`infra/`. See `ARCHITECTURE.md`.

### 2026-11-01 · TanStack Query deferred to Phase 3

Why: it pays off for request/response data on several screens (reports, history, charts). Phase 1's
UI only reads `/health`, where plain `fetch` is enough. Live ticks never use it.

### 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts

Why: master gained ~12.8k lines (charts, order book, alerts, backend prototype, tests) while this
PR was open. Owner chose to keep master's code; this PR now only adds docs + the `index.html` fix.
Consequence: the 2026-11-01 removals of the Arbitrage panel, Binance depth stream and small
helpers are **reverted**. Those features are now real (`ArbitrageService`, `OrderBookService`).
The arbitrage panel is an observation (no fees, mixes USD/USDT) until Phase 3 upgrades it.

### 2026-11-01 · One context system: `CLAUDE.md` + `docs/`; `agent-docs/` folded in and deleted

Why: two sets of agent instructions would contradict each other. Kept from `agent-docs/`:
guardrails (no execution, free-first, honest numbers, secrets server-side), the reuse-audit rule
and its table (now in `TOOLING.md`), Vite+ commands, coding conventions, the module roadmap
(mapped into `ROADMAP.md`). Superseded: "TypeScript end-to-end / Node backend" (see next entry).

### 2026-11-01 · TypeScript backend in `src/backend/` is a prototype; Python remains the target

Why: owner confirmed Python + FastAPI + QuestDB after master added an Express + `node:sqlite`
backend. Research and backtesting need Python's libraries.
Consequence: the TS backend is frozen (fix only to keep the build green); its Telegram client and
replay ideas get ported to Python in Phase 1/6, then `src/backend/` is deleted.

### 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission

The old notes said "never claim the tool predicts price or guarantees an edge". The mission is
measured edge with confirmations. Rule now: never _guarantee_; only show edge/confidence that is
measured out-of-sample and forward-tested, with uncertainty, and a human makes every trade.

### 2026-11-01 · Phase 1 UX: confirmation desk, evidence-first, "research instrument" look

Why: a first draft (friendly market watcher, aurora hero) did not match the mission. The owner
chose a redesign organised around the confirmation pipeline even before confirmations exist, where
every probability shows n and a 95% range, styled like the first UX canvas (flat dark terminal:
Inter + JetBrains Mono, blue accent, solid bordered cards, top nav) so all phases share one look.
Glass only on the sticky top bar and overlays; parallax only as a faint Desk header, off under
reduced motion.
Consequence: `docs/product/ux/PHASE1_UX.md` + prototype are the reference for Phase 1 UI. Phase 1
gains a base-rate study engine (pure statistics on stored data) and a risk calculator. Later
phases light up pipeline stages in the same shell.

### 2026-11-01 · Phase 1 priority: setup-scanner dashboard and chart workspace first

Why: owner wants a dashboard followed by TradingView-style charts with indicators, pattern
detection, demand/supply zones, key volume levels and the history of each setup ("occurred N
times, moved X%, won Y%"), on the thesis that bullish patterns in demand zones win more often.
Consequence: Phase 1 gains detectors and a setup-history engine. A setup is pattern + location;
every win rate is shown with n and a Wilson range, per coin and pooled across 20 coins, because
small per-coin samples (e.g. 4 of 5) cannot support confidence alone. Phase 1 numbers are gross;
Phase 2 re-tests edge candidates with costs out-of-sample. Charts use Lightweight Charts, not the
paid TradingView Charting Library. The visual language keeps the first canvas's style with modern
detailing (gradient-edged feature cards, frosted chart toolbar, hover lift).

### 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history

Why: the owner wants the Dashboard and Chart workspace now; the Python backend and QuestDB are
not built yet. Detectors and statistics are pure TypeScript in `src/utils/` (unit-tested), fed by
`HistoryService` (Binance USDⓈ-M REST, ~3,000 closed candles per coin, 10–12 coins).
Consequence: limited history means many setups show "too few cases". In Phase 1b the same logic
is ported to Python and runs on stored history; the TS versions remain the reference and tests.

### 2026-11-01 · Verdict compares the win rate with break-even, not 50%

Why: setups have different reward-to-risk. A 1.5R target breaks even at 40%, a measured-move
target may need 65%. "Edge candidate" = n ≥ 30 and the Wilson 95% lower bound above the setup's
break-even win rate (from its average win in R).

### 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint

Why: it is Node code with its own unresolved errors and is replaced in Phase 1b; type-checking it
with the browser app blocked `npm run build`.

### 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above)

Why: the owner asked for every type and lint issue fixed. `tsconfig.backend.json` (Node types) is
part of `tsc -b`, and lint covers `src/backend`. Node can't run the extensionless imports the
backend shares with the app, so `npm run backend` bundles it with `vp build --ssr` into
`dist-backend/` (express stays external) and runs that. No new dependencies.

### 2026-11-02 · Setup alerts run in the browser until Phase 1b

Why: the owner wanted the Alerts screen now and the Python backend isn't built. Rules and firings
live in localStorage; `SetupAlertService` checks every minute while a tab is open and fires only
on candles closing after a rule was saved, once per occurrence, carrying the pooled record.
Telegram goes through the existing Node prototype via a dev-only Vite `/api` proxy (no CORS, no
secrets in the browser). Consequence: no alerts with the browser closed; Phase 1b moves rules and
checking server-side.

### 2026-11-02 · Delta prices stay on the asset's row, tagged USD, and are left out of spreads

Why: Delta India perpetuals are USD-quoted (BTCUSD). Splitting them into BTC-USD rows would hide
them from the watchlist rows people use; comparing them with USDT prices would mix in the
USDT/USD rate. `GenericMarketData.quote` carries the quote; the price cell shows "USD" and
`ArbitrageService` compares USDT prices only.

### 2026-11-02 · Risk calculator sizes on the stop before fees, then states fees

Why: traders size positions on the distance to the stop; fees are shown on top ("loss at stop incl.
fees") and in the break-even win rate rather than silently shrinking the size.

### 2026-11-02 · Dashboard sentiment shows separate gauges, never one combined score

Why: honest numbers. A blended "sentiment 72/100" would imply predictive value nobody has measured.
Each gauge (Fear & Greed, funding, long/short, OI change, breadth, BTC dominance) is shown with
its source and time. A combined score can come later only with a backtest behind it.

### 2026-11-02 · Dashboard overview limited to the 10 research coins

Why: the owner asked for 10 coins. It keeps REST usage small (2 bulk calls every 30 s, 20
per-coin calls every 5 min) and matches the coins the setup statistics pool across.

### 2026-11-03 · Detection timeframes are separate from the chart's view timeframe

Why: the owner asked for it, and a pattern is defined by the candles it is found on, not by what
is on screen. Each (pattern timeframe, zone timeframe) pair is its own setup with its own
statistics, so choosing them never tunes a rule; the rules stay preset v1. Higher-timeframe zones
count only if their impulse candle had closed before the pattern began and their break (if any)
closed after the pattern confirmed. On a lower view the signal is drawn at the higher candle's
close, never earlier. Editable rule versions (v2) come later, labelled exploratory.

### 2026-11-03 · Candlestick patterns: TA-Lib in the backend, not talib-web in the browser

Why: the owner approved `talib-web`, but the audit found it unusable: its wrapper misreads integer
outputs and its wasm never runs `TA_Initialize`, so most candlestick functions can't fire. It was
uninstalled before any code shipped. Our two browser detectors stay until Phase 1b, when the
official TA-Lib (`ta-lib-python`) and `smart-money-concepts` run server-side. Chart patterns
(double bottom, H&S, flags) stay in-house: no maintained permissive library exists; GPL code is
reference only.

### 2026-11-03 · TradingView-style chart: Lightweight Charts + free packages, not a chart rewrite

Why: the owner wants TradingView's features and usability with free tools only. Lightweight
Charts (TradingView's open-source library) stays, so our multi-timeframe pattern and zone overlay
keeps working; indicators come from `indicatorts` (MIT), drawings from
`lightweight-charts-drawing` (MIT), both audited and pinned. KLineChart was the alternative but
meant rewriting the chart and overlay. Indicator values use closed candles only.

### 2026-11-03 · Candlestick shapes from the `candlestick` package, context and plan stay ours

Why: reuse over maintenance. The package (MIT) checks each shape; we add what it leaves out and
what makes a setup measurable: the signal on the pattern's last candle (no look-ahead; tested by
prefix invariance), a minimum size in ATR, a prior decline for reversal patterns, and the
stop/target. Piercing line and morning star are left out: both need price gaps, which 24/7 crypto
rarely has.

### 2026-11-03 · Bull flag and inverse head and shoulders are written in-house

Why: no maintained, permissively licensed library detects them with defined entry, stop and
target (GPL scanners are reference only). Rules are ATR-scaled like the double bottom, use swing
points only once confirmed, and set measured-move targets: inverse H&S stop below the right
shoulder, target neckline + head depth (sloped neckline allowed); bull flag stop below the flag,
target breakout + pole. A wick above the flag doesn't cancel it; a close above the pole top before
the flag forms means the pole is still running.

### 2026-11-04 · Pattern library: ta_patterns in the Python backend, judged by one ATR bracket

Why: the owner wants accurate detection plus the past performance of the same pattern, from free
tools, with the backend in Python. `ta_patterns` (MIT) is the widest free detector set and passed
our look-ahead test at every candle; no free tool measures pattern performance on crypto, so we
do. It returns only +1/-1/0, so every pattern is judged by the same rule (entry at the completing
close, stop 1 ATR, target 2 ATR, 30 candles; break-even 33%), adjustable per request. Its "chart"
list mixes formations with ~80 short-term/volume event patterns that fire on most candles; those
are a separate kind (`short`) so the Chart shows formations by default. The verdict uses a
Bonferroni-corrected Wilson low end over every pattern x direction tested: on a pure random walk
the uncorrected 95% rule flagged 2 of 146 patterns as edges, the corrected one none. The backend
starts in `backend/` without QuestDB (history cached in memory) and the frontend stays at the
repo root; both moves are separate steps of Phase 1. The in-house browser detectors stay until a
library pattern measures at least as well.

### 2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted

Why: the owner asked for one rule set behind both the chart (recent candles) and the background
statistics (1–2 years). `greenmtm.analysis.engine.analyze` is called by both, so a pattern on the chart
is measured by exactly the rules that drew it. The browser keeps display-only computations
(indicators, visible-range volume profile, order-book heatmap) that never feed a statistic.
Supersedes "Phase 1a: analysis runs in the browser" and the `candlestick` package decision.

### 2026-11-11 · SQLite store now, QuestDB with the collector

Why: the statistics job needs stored history today and the owner runs everything with two npm
commands. SQLite (stdlib, one file, WAL) needs no install; `store/sqlite.py` is the only place
that knows it. Revisit: the live collector (klines, funding, OI) lands with QuestDB + Docker
Compose as in ARCHITECTURE; the store interface stays.

### 2026-11-11 · History from Binance's public archive, the tail from REST

Why: `data.binance.vision` serves the same USDⓈ-M klines as monthly/daily zips, free and
unthrottled, so 2 years × 10 coins × 3 timeframes is ~1000 small files instead of thousands of
weighted REST calls; REST only fills the last hours. Where REST is geo-blocked (seen from the dev
sandbox: HTTP 451) the data ends at the last archived day and every response says how many
candles it is behind.

### 2026-11-11 · Frontend stays at the repo root for now

Why: moving `src/` to `apps/web/` touches every path, the CI and the tooling for no behaviour
change. `backend/` sits beside it; the move happens when a second app or the Compose setup needs it.

### 2026-11-11 · Bearish chart patterns are the bullish rule on the mirrored series

Why: one implementation per pattern keeps the two directions identical by construction (a double
top is a double bottom upside down: prices negated, highs and lows swapped; ATR unchanged). A
test asserts the symmetry on random walks and real data.

### 2026-11-11 · Locations: confluence / zone / order block / open space, matched by time

Why: the owner wants zones and order blocks to add confidence; measuring them separately (and the
pattern at any location as a baseline) shows whether a location adds anything instead of
assuming it. Levels must predate the pattern and be intact at confirmation; higher-timeframe
levels are matched by close time, so there is no look-ahead across timeframes.

### 2026-11-11 · TS types generated by our own small script, not openapi-typescript

Why: `openapi-typescript` needs TypeScript 5's compiler API; this repo's TypeScript 7 (native)
ships none (verified: it crashes). `greenmtm ts-types` (60 lines) covers the JSON-schema features our
Pydantic models use; a pytest fails when `src/api/schema.ts` is stale.

### 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth

Why: it is live visualisation, not a statistic, and the order book already lives in the browser.
Each exchange has its own socket through `BaseWebSocketClient`; Binance uses its documented
snapshot + diff sync, OKX its sequence ids. Buckets are ~50 round steps across the range the books
cover (OKX's 400 levels span only ~$40 either side of BTC: a price-based 5 bps bucket gave two
buckets per side). Liquidity is never used in statistics: visible orders can be spoofed.
Revisit: server-side depth recording when the collector exists, so history survives a reload.

### 2026-11-11 · The single rule set replaces the ta_patterns Pattern library (owner decision)

Why: PR #6 (ta_patterns, 2026-11-04) and PR #7 (this rule set) were built in parallel and both
own `backend/`. The owner chose one rule set: the chart and the statistics must run the same
rules, each pattern keeps its textbook stop and target, and locations (zones, order blocks) are
measured. ta_patterns' uniform 1-ATR/2-ATR bracket and its separate panel next to the browser
detectors were two rule sets at once. Kept from #6: the Bonferroni idea for the verdict is noted
for Phase 2 (ROADMAP), the uv version pin in CI and the JS lint ignoring `backend/`. Its code
stays in git history (`cfb4719`).

### 2026-11-11 · The chart draws key levels only; the filter never touches statistics

Why: owner feedback, too many zones, order blocks and labels. A year of 1d history leaves dozens
of intact levels; drawing them all hides the few price is near. Default: intact, the nearest 2 of
each kind, zones with a departure of at least 2 ATR, overlapping levels merged (stronger kept),
the selected pattern plus 3 recent tags. All adjustable and saved per browser
(`src/utils/overlaySettings.ts`). It is a display filter in TypeScript on purpose: setups are
still located against every level by the Python rules, so the numbers do not depend on it.

### 2026-11-11 · Product name GreenMTM

Owner decision: the product is **GreenMTM** (MTM = mark-to-market), no tagline. Logo: an emerald
tile with an M drawn as a price line whose last leg breaks out upward (`public/greenmtm.svg`,
also the favicon). Code names stayed at first; the Python package was renamed to `greenmtm` on
2026-11-29 and the logo removed (see that entry).

### 2026-11-17 · Delta, CVD and big trades are display data; candles carry taker buy volume

Why: step 1 of the order-flow rebuild (`docs/product/COMPETITORS.md` §4). Binance klines report
the taker buy volume, so delta per candle is exact without downloading every trade; candles now
keep it (`Candle.takerBuyVolume`, `Series.taker_buy`, `/candles` 7th column, mirrored as taker
sell). Delta and CVD are chart indicators in TypeScript and big-trade bubbles a live chart layer:
nothing reads them for a statistic yet. Once an order-flow rule is measured (CVD divergence,
"delta confirms"), it goes into `backend/src/greenmtm/analysis/` like every rule, with a new
`RULESET_VERSION`. Stores made before this drop their cached candles once (public archive data,
downloaded again with taker volume on the next request); statistics are kept.

### 2026-11-17 · Order flow is measured as context of a setup, not as a setup of its own

Why: the competitor research found no published evidence that order-flow signals predict
anything on their own; the question worth answering is whether they change a setup's record.
So `analysis/flow.py` tags every occurrence (delta with / against / neutral, CVD divergence
yes / no) and the stats job splits pooled records by tag (rule set r2). Per-coin records are not
split: buckets would be too small. The ±2% delta cut was set from the feature's spread on real
ETH 4h (median |ratio| 0.023), not from outcomes. The UI calls a bucket better or worse only when
its whole Wilson range is on one side of the setup's rate, and warns that many buckets are
compared at once (multiple-testing correction is still Phase 2).

### 2026-11-17 · Order-book depth is recorded in the API process, one column per minute

Why: the heatmap lost its history on every reload (step 3 of the order-flow rebuild). The
recorder (`backend/src/greenmtm/depth/`) runs as asyncio tasks inside the API process rather than a
separate collector: no new process to start, and the QuestDB collector (Phase 1) can absorb it
later. It ports the browser's tested book sync and bucketing, samples every 2 s and stores the
per-minute average (about 1.5 KB per coin per minute, 7 days kept), not every sample, which
would be ~250 MB a day for 10 coins. BTC and ETH are recorded from the start
(`GREENMTM_DEPTH_SYMBOLS`); opening the heatmap on another coin starts recording it too, up to 6
coins (two sockets each), until the process restarts. The browser puts the recorded minutes in
front of its own 2 s samples and adopts the recorded bucket size so both share columns. New
dependency: `websockets` (BSD-3, TOOLING).

### 2026-11-17 · Exchange sockets on port 443, Binance futures split by path

Why: a live run found Binance's futures WebSocket split (March 2026: order-book streams on
`/public`, market streams on `/market`; the old path accepts subscriptions and sends nothing) and
proxies dropping OKX's 8443 and Binance spot's 9443. Both exchanges serve the same streams on
443, so we use 443 everywhere. `BinanceAdapter` keeps its public API (spot / futures) and routes
each stream to its socket internally (`binanceSocketFor`); futures connection state follows the
`/market` socket. Exchanges now connect independently, as the guardrail always required.

### 2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST

Why: owner feedback that the heatmap was not industry standard. Bookmap / TradingLite draw one
column per book snapshot behind the price with a thermal palette, auto contrast and a wide price
range; ours averaged per candle, drew over the candles and saw ±$40 of BTC. Now
`utils/heatmapRender.ts` rasterises snapshots into an ImageData buffer (cheap per scroll) on a
canvas under the chart; bids and asks share one colour scale (size is what the colour says; the
depth profile shows the sides). The live sockets stay the source near the price (fresh, exact);
OKX's `books-full` REST (5 000 levels a side) is polled every 5 s for the levels beyond them
(`farBook`), well inside OKX's public rate limit. Binance's REST depth is capped at 1 000 levels,
so it adds nothing beyond its socket.

### 2026-11-17 · Heatmap = the three exchanges added up, within ±2% of the mid

Why: owner asked for aggregate liquidity across the exchanges we support. Binance, OKX and Delta
are summed per price bucket. A shared window of ±2% around the average mid keeps the scale
meaningful: Delta streams its whole book (stray orders at $0.50 and $12M) and each exchange
reaches differently; ±2% covers what a trader reads on a BTC chart and what the deep books fill.
Delta's public socket (`public-socket.…`) refuses order-book channels, so its book comes from
`socket.india.delta.exchange`. Delta is USD-quoted; USD vs USDT differs far less than one bucket,
so its levels are added at face value. The panel shows each exchange's share so a missing
exchange is visible, not silent.

### 2026-11-18 · Patterns drawn after the industry convention; labels flipped for bearish twins

Why: owner review: the selected pattern was a thin blue path among zones, blocks and full-width
price lines, not the clear figure charting tools show. Now the formation is shaded in the
direction's colour with labelled key points, a breakout ring, the measured move and a
TradingView-style position box over the outcome window (the window, not the exit, so the box is
readable when a trade resolves in 1–3 candles; the exit gets its own dot). Other overlays fade
while a pattern is selected. Bearish patterns are found on the mirrored series, so they used to
keep the bullish names ("Low 1" on a double top's highs, "Upper" on the lower line);
`mirroring.py` now flips them. Labels feed no statistic and are not in the golden snapshot, so
this is not a new rule-set version. The box also shows reward / risk at entry, which makes setups
whose target was already passed at entry visible ("Target behind entry"); whether to drop them is
a rule decision left to the owner (ROADMAP parking lot).

### 2026-11-18 · A trailing take-profit is measured next to the fixed target (r3)

Why: owner asked to maximise profit with a trailing TP. Eleven standard exits (fixed 30 / 120
candles, ATR chandelier 2-4, breakeven + trail, trailing TP 0.5-2 ATR, half at target + trail,
swing trail) were compared on the same setups with costs, a random-entry control with the same
exit, and a year-1 pick checked on year 2. "Trailing TP 0.5 ATR" won on daily chart patterns in
both years; it was the best on year 1 and stayed ahead on year 2. It is added as a second outcome
rather than replacing the fixed target, so the existing record stays comparable and the card shows
both. A new exit is a statistics change, so the rule set is r3 and everything is re-measured. The
trail parameter was chosen on year 1 only; the reported year-2 numbers are the honest ones.

### 2026-11-18 · Statistics are measured after costs, funding from Binance's own history (r4)

Why: gross numbers flattered short timeframes (a 1h trade costs about 0.14 R). Fees and slippage
are fixed allowances (taker both ways, conservative: target exits could be maker orders);
funding is the real history from data.binance.vision (whole months) plus REST for the current
month, because funding over a multi-day hold is not negligible (about 42 events in 14 days). Costs
are in R per case, so a tight stop pays more, as it does in practice. The verdict, break-even and
expectancy shown everywhere are after costs; gross stays in the API and on the setup card so the
effect is visible. Older runs (gross only) still render: the UI falls back to their gross fields.

### 2026-11-21 · Rule review: candlesticks in-house, reversals need a trend, expiries count (r5)

Why: the owner asked for every rule to match the industry standard and for any package below it to
be replaced. A review against TA-Lib's C source, StockCharts ChartSchool (Nison) and the textbooks,
plus a year of real BTC/ETH/SOL candles, found ten gaps. TA-Lib's candlestick functions fail on
24/7 markets (gap requirements met only by one-tick open/close differences; hammer shadow 1× not
2× the body), so the five bullish shapes are written in-house and mirrored for the bearish twins;
TA-Lib stays for ATR/EMA/SMA, which are correct. Every single- and two-candle pattern now waits
for a confirmation close beyond its range (Nison, Bulkowski), which also ended the 0.15 ATR stops
of hanging man / inverted hammer that costs ate. Double bottoms/tops and head-and-shoulders need
a prior trend (they reverse one) and are skipped when the breakout is already past the target
(those counted as wins at negative R). Flags must drift sideways or against the pole. The holding
limit grows with the formation, and expiries close at the market and count, so the expectancy is
per trade taken, not per trade that happened to finish. Effect: far fewer candlestick setups
(1h bullish engulfing 1,062 → 240 a year on 3 coins), so more buckets show "too few". Trend
thresholds (EMA(20), 0.5 ATR in 5 candles; 2 ATR in 20 for chart reversals) are common
guidelines, not fitted to outcomes.

### 2026-11-21 · The app shows chart patterns only, without location or order-flow splits

Why: the owner found the module too complicated to read (a dropdown per pattern, a level source,
candlesticks, location and order-flow buckets on every screen). The UI now has one setting (the
timeframes chart patterns are looked for on) and one record per pattern and direction at any
location. The backend is unchanged on purpose: it still detects candlesticks and measures every
split, so bringing any of it back is a UI change, not a re-measurement. Removing candlesticks from
the rule set itself would be a new rule-set version; not done until the owner asks.
Same day, second pass: candlesticks came back as an opt-in choice in a pattern dropdown (per
pattern and direction, off by default), so the owner picks what to watch without a per-pattern
timeframe matrix.

### 2026-11-22 · Engulfing: no "big body" rule; the downtrend filter is not earning its place

Why: the owner asked why a sliver-bodied engulfing was tagged while a large one right after was
not (the second failed the downtrend filter: price had bounced in the 5 candles before it). A
throwaway A/B on 2 years × 10 coins (Binance archive, same `outcomes.evaluate`, gross of costs)
answered both questions. **Requiring a big green body (above the 10-candle mean) did not help**
(4h long 27.4% → 26.3% wins, n 416 → 323; 1h 29.2% → 28.5%), so it was not adopted.
**Dropping the downtrend filter** gave about 3× the cases at a similar or slightly higher win
rate on most candlestick patterns (4h bullish engulfing 27.4% → 31.8%, n 416 → 1,273; 1h 29.2% →
32.0%); it helped a few (4h bearish engulfing 36.8% vs 33.8%), so it is mixed, mostly inside the
Wilson ranges. No variant made a bullish candlestick setup profitable. Same day the owner chose
to drop the filter for the ten candlestick patterns (r6); chart reversals keep theirs. Display fix shipped with this: the
candlestick box no longer includes the confirmation candle.

### 2026-11-22 · Confidence = measured win rate of the same score, not a weighted score (r7)

Why: the owner asked for one confidence % on the chart from volume, momentum, zones and similar.
A weighted 0-100 score would need invented weights (guardrail 3), so the score is a count of
yes/no checks and the % is the measured win rate of past setups with the same pattern, direction,
timeframe and count. Six candidate checks were tested on 2 years × 10 coins, year 1 vs year 2
(pooled over patterns): with the trend (EMA200) +2 to +7 points, order flow confirms +2 to +4,
**no** volume spike +7 to +8, RSI **not** below 35 +6 to +8; at a zone −1 to +4 (dropped), strong
zone ≈ 0 (dropped). The textbook signs (volume spike, oversold) hurt. Score 0 → 4 on 4h: about 15%
→ 38% wins in both years; 1d is too small to tell. Shown in the box (or above it when the box is
too narrow) with ± half the Wilson range, on the chart only (owner: no extra panel).

### 2026-11-22 · Trade plan B with strict 5-minute fills (r8): target, then trail 2 ATR

Why: the owner asked how trades are planned vs how experts trade, chose "plan B" from the
trade-plan research (`reports/Pattern trade entry exit planning.pdf`: TP1 then trail, wider stop on
1h, cost filter) and asked for entries and exits to be checked strictly on 5-minute candles.
That check found the research simulation (and the r3 "Trailing TP" record) filled a trailed stop
at the stop price when the next candle already opened beyond it; filling at the open instead
erased most of the trailing exit's advantage. Strict results, same setups, after 0.15% costs, R
per trade (today's stops / plan stops + cost filter):
fixed target -0.091/-0.057 (1h),
-0.070/-0.058 (4h), -0.070/-0.067 (1d);
trail 0.5 ATR -0.078/-0.054, -0.068/-0.057, -0.086/-0.083;
trail 2 ATR -0.065/-0.044, -0.050/-0.036, -0.027/-0.024.
So the plan keeps B's shape (entry at close, TP1 then trail, 1h stop 0.5 ATR beyond the
invalidation price, skip setups costing over 0.1R) with the trail at 2 ATR, the best of 0.5 / 1 /
2 on every timeframe (picked on both years: optimistic). Moving the stop every 5 minutes was not
better. Every plan is still negative after costs; random entries were not re-run under strict
fills. The stop moves only at candle closes (a resting order), so fills do not depend on prices'
order inside a candle; 5-minute candles add gap fills (≈0.01% of trades changed).

### 2026-11-22 · Confidence becomes a filter on order flow (r9); setups without an edge drawn grey

Why: the owner kept the trade plan fixed and asked for a confidence layer as a filter, greying
out filtered setups. The r7 checks raised win rates, not profit, so the checks were re-picked on
the r8 plan with strict fills: year-1 selection (net R, |t| ≥ 2), year-2 confirmation. Order flow
and CVD divergence held on 1h/4h; Bitcoin trend (flipped), daily trend (year 2 only) and the r7
checks did not. Score = flow (0 against / 1 neutral / 2 agrees) + CVD divergence (1). Pass =
the record at that score (or the pattern's when under 30 cases) has verdict "edge" (Wilson low
above the after-cost break-even). On the preview run (10 coins, 2 years) only a handful of
groups pass, all shorts (1h rising wedge / symmetrical triangle / double top at score 3; 4h
bearish harami, double top, hanging man, symmetrical and descending triangles, bearish engulfing
at score 3; 1d bear flag). With ~330 groups tested and a falling market, chance and regime can
explain them; the forward record decides.

### 2026-11-22 · Trade plan and win-rate statistics removed; a setup checklist instead (r10)

Why: the owner asked to remove the trade plan (entry, stop, take-profit, trailing exit) and all of
its statistics, and to score each pattern by where it formed instead: at a bullish order block or
demand zone, RSI 50–70 ("healthy", above 70 stretched), a volume spike, close above VWAP,
expanding ATR, Supertrend agreeing (mirrored for shorts). It is shown as "4/6 checks". Chosen over a
percentage so it never reads as a win probability: guardrail 3 requires measured figures, and
this checklist is an observation of context, not measured against outcomes. Earlier research in
this conversation found several of these checks (zones, volume spikes, oversold RSI) did not
improve results under the old plan; the owner chose the checklist knowing that. The research and
its code are in the history (r5–r9 entries above) if measurement returns. Removed with it: order-
flow context and funding history (only the statistics used them) and the Pattern stats page.

### 2026-11-26 · Double-bottom peak between the lows; five touches for triangles and wedges (r11)

Why: the owner reviewed every rule against Bulkowski, Edwards & Magee and Nison and asked for the
two gaps with no reason behind them to be fixed. (1) The double bottom / top's peak was the
highest high from the first low's candle to the second's, so a low's own wick could be the whole
"rally" (4 of 17 on the ETH 4h year); it is now the highest high strictly between the two lows'
candles. (2) Triangles and wedges fell back to 2 swing highs + 2 swing lows; Bulkowski asks for at
least five touches (3 on one line, 2 on the other), so the 2 + 2 fallback is gone. Effect on the
golden year (ETH 4h, 2,190 candles): 273 → 253 detections. Triangles and wedges 45 → 26
(symmetrical 20 → 12, falling wedge 13 → 9, rising wedge 11 → 5, descending triangle 1 → 0; 21
four-touch formations dropped, 4 five-touch ones newly found because the earlier one no longer
blocks them). Double bottoms / tops 17 → 16: two one-candle W's dropped, 28–31 May 2026 newly
found (its old "peak" was the second low's own wick, never broken), and the 11 and 18 Feb ones keep
their signal with the real rally as the neckline. Not measured against outcomes (no statistics
since r10). Left for later (owner): breakouts near the apex, against-bias breakouts, H&S width
symmetry, volume inside the formation, hammer / hanging-man naming.

### 2026-11-26 · Textbook review, the rest (r12): apex, both breakouts, H&S width, hammer trend, volume, one row per breakout

Why: after r11 the owner asked for every remaining proposal of the rule review. Choices the owner
made: the hammer family is named by the trend before it (textbook) rather than by shape, and
volume inside the formation is an information tag ("VOL↓"), not a seventh check nor a rule. Rule
changes, each measured alone on the ETH 4h golden year (r11 → r12, 253 → 225 detections):
**apex**: triangle and wedge breakouts at most 75% of the way to the apex (Edwards & Magee),
253 → 242; most of our symmetrical triangles broke 76–100% of the way (12 → 2).
**Both breakouts**: an ascending triangle or falling wedge breaking down (and their mirrors) is a
signal that way, as Bulkowski counts them; catalogue bias "either"; 242 → 251 (+10 such).
**H&S width**: neither side more than twice the other; inverse H&S 9 → 4, the 31 Jul 2026 top
kept with better-balanced shoulders (28 vs 15 candles instead of 35 vs 10); 251 → 246.
**Hammer family trend**: the r5 trend definition (EMA(20), 0.5 ATR in 5 candles) back for hammer
and inverted hammer only, so hanging man and shooting star need a rise; 246 → 225 (hammer family
38 → 17, hanging man 6 → 0 on this year). Reverses part of r6 for these four patterns: naming,
not a measured gain. Display: volume fell in 22 of 41 flag / triangle / wedge formations;
detections confirmed on the same candle, timeframe and side share one row in the chart's list
(15 such breakouts among 157 listed 4h detections). Nothing here is measured against outcomes.

### 2026-11-26 · Six patterns added (r13): rectangle, channels, triple bottom, pennant, cup with handle, liquidity sweep

Why: the owner asked which important patterns were missing and to add the worthwhile ones. Picked
by Bulkowski's rankings (rectangle bottom 8th of 39 and cup with handle 3rd for upward breakouts;
triple bottom 12th), crypto usage (channels, liquidity sweeps) and fit with the existing
detectors. Rectangles and channels are the triangle detector with parallel lines (until now
rejected); triple bottoms extend the double bottom and take over its row when both confirm on
one candle (they were mislabelled as double bottoms); pennants are flags whose pause converges
(they were named flags); cup with handle is new (U-shape test: ≥ 60% of the cup's closes in its
lower half; a V has 50%); liquidity sweeps are a new module, limited to obvious lows (the
lowest of the 20 candles before) after the first version fired 103 times a year. Left out:
harmonic patterns (no independent evidence), three-line strike (rare), three inside / outside
(our engulfing and harami already wait for a confirmation close), broadening, diamonds,
rounding bottoms. Effect on the ETH 4h golden year: 225 → 289 detections (sweeps 43, falling
channel 12, rising channel 4, cup 5 + inverted 1, rectangle 1, triple bottom 1 replacing a double
bottom, pennants 0: no flag pause converged this year; two falling wedges became channels).
Sweeps have no textbook statistic; nothing here is measured against outcomes.

### 2026-11-29 · Simplify: two pages, one pattern, engine named GreenMTM

Owner: "we made this project way too complicated". Kept what serves a confirmation: the
**Chart** (engine patterns + checklist) and a **Dashboard** that is only the market table.
Removed Risk, Alerts (+ toast, browser alert engine, Telegram Node prototype on :3001, its
SQLite and Express), Markets (layout editor, arbitrage, order-book panel), Tech overview (a
2 400-line hand-kept map; Graphify now answers "where is X" from the code itself), About, the
market overview and the scanner UI. All in git history if wanted back. The engine package,
CLI and env vars are `greenmtm` / `GREENMTM_*` (the word TCS is gone); the old local SQLite file
is not migrated because candles re-download on demand. The chart draws exactly **one** pattern
(the "other patterns, faint" option and merged "A + B" rows are gone). The symbol search
replaced a dropdown of 10 coins: every USDT instrument on Binance / OKX / Delta, ranked like
TradingView, with exchange and Perp / Spot badges; candles stay Binance perp. Double
confirmation (`double-confirm` skill) is an unmeasured observation until a backtest says
otherwise.

### 2026-11-29 · Dashboard restored, day-trader skills removed

Owner, same day: the Dashboard's sections (market overview, scanner, watchlist) were wanted; the
market table is added to them rather than replacing them. Its coin search now opens the shared
symbol search; the data-health card lost its Alerts/Telegram row (alerts stay removed). The
day-trader skills were removed: they cover US stocks only and the project is crypto only.

### 2026-11-29 · Chart as a TradingView-style workspace

Owner: the chart "does not feel like TradingView", especially when loading a new coin. Causes
found: a page header and banners that pushed the chart around while loading, no per-coin price
precision (tiny coins showed `0.00`), the interval reset on every visit, and coins without a
Binance perp failing outright. Now: a full-screen workspace (toolbar, drawing bar, watchlist
panel, range bar, collapsible patterns panel), TradingView's dark palette scoped to the page,
precision read from the exchange's own prices (the most decimals seen = the tick), the view
fitted once per coin × interval × range (refreshes never jump it), and history falling back
to OKX perp then spot with the source shown in the legend. Patterns still come from the engine
(Binance data), so an OKX-only coin charts but has no patterns.

### 2026-11-29 · Patterns as a sheet, chart always full window

Owner: two scrollbars (page + bottom panel) felt wrong. The chart workspace now fits the window
exactly (the top bar's height is measured, so no page scroll), and the last 10 patterns open as
a sheet over the chart from the bottom bar's **Patterns** button, like the symbol search;
picking a row closes it and draws that pattern. The bottom panel and its saved setting are gone.
Same day: the toolbar's pattern-settings dropdown and the bottom bar's list button were both
called "Patterns"; they are now one toolbar button opening that sheet with a Last 10 / Settings
(/ Liquidity) tab row.

### 2026-11-29 · Order flow (M10): own page, engine-side ticks, measured model

Owner: build the whole order-flow module, ATAS as the tool and poxisFX as the method. Choices:
(1) its own **Order Flow page** rather than more layers on the pattern chart, so the footprint
can own the screen (cells, CVD pane, statistics pane, side panel) as in ATAS; (2) ticks come
from the **Binance aggTrades archive** reduced once per day to a 1-minute × one-tick footprint
(`.npz`, ~200 KB/day for SOL), plus a **live recorder** for today; no REST tick paging (a BTC
day is millions of trades); (3) every rule in Python behind `engine.analyze_orderflow`, long
side written once and mirrored, no look-ahead (tested; a touch whose reaction window is still
open says "waiting"); (4) the four-step model carries a record against every touch, shown with
n and Wilson range, because a confirmation that does worse than random touches must say so;
(5) MBO-only ATAS tools (icebergs, sweeps by order id) are not faked; (6) the DOM ladder uses the
heatmap's combined Binance + OKX + Delta books (one exchange failing never empties it).

### 2026-11-29 · Order Flow: Simple by default, Learn on real examples, candles for tick gaps

Owner: the page was not user friendly (too many lines, letters, chips; a 700-point "jump").
Chosen: (1) a **Simple / Pro** switch, Simple by default, rather than tooltips alone: a beginner
needs fewer things drawn, not more explanations of them; Pro keeps the full ATAS set. (2) **Learn**
replays a real touch from the loaded days (no invented examples) through the existing replay, so
each step shows only what was known then; the outcome is worded with the record next to it.
(3) Tick gaps (today before the recorder started) are filled with **1m candles for display
only**: Binance klines first (taker buy volume gives the exact taker delta), else OKX swap candles
(price and volume; the sandbox's Binance REST is geo-blocked). Not paginated aggTrades: a BTC day
is millions of prints, far beyond polite REST use. The candles never reach a detector, so the
rule set is unchanged. All wording lives in `src/utils/orderflowGuide.ts`; no rule moved to TS.

Same day (owner, via the planning session): also **backfill the real ticks** for those hours by
paging `fapi/v1/aggTrades` by id (1000 per call, weight 20, one call a second = half the IP
budget; SOL ≈ 2 min, BTC ≈ 20 min) into the recorder's day, so footprint and analysis fill in as
it runs. These are the same ticks the archive publishes, so the analysis may use them. The
candles stay as the instant view until then. Running the engine 24/7 avoids the gap entirely.

### 2026-11-29 · Order Flow: live ticks on the engine's bars, recorder on disk

The engine sends the forming bar, so the browser's own live bar was always dropped and price
moved only every 20 s. Now the engine reports `as_of` (its newest trade) and the page adds only
the trades it saw after that (no double count). The overlay is painted from a chart primitive's
`updateAllViews`, so it is always in step with the chart's scale. Today's trades were memory
only, so every engine restart lost today: they are now appended to small `.npz` chunks every
minute (two days kept) and reloaded at start, and the backfill fills any hole of 5+ minutes
(restart, outage), one at a time, never asking for a span twice.

### 2026-11-29 · Order flow on the pattern chart as a side panel

Owner: order flow should work in Chart itself. Chosen: a ⚡ Flow side panel (the Order Flow
page's Simple cards) in the watchlist's slot, the dense tools (Tape, DOM, Signals, Confirm) in a
modal, and the Order Flow page kept as the full workspace (replay, Learn, Pro). The chart's
existing Footprint layer switches to the engine's footprint (tick history) on 1m–1h instead of
adding a second footprint drawing; the one-pattern rule is unchanged (flow lines are levels, not
patterns).

### 2026-11-30 · Order Flow organised by the seven standard tools; Learn removed

Owner: reimagine the module from what order flow is in the industry, not from our own model.
Chosen: (1) the page is laid out by the standard tools (tape, book, heatmap, footprint, delta /
CVD, volume profile, crypto positioning), each a toolbar chip naming the question it answers,
instead of Simple / Pro; (2) crypto positioning added in the browser (`DerivativesService`):
open interest, funding and liquidations from Binance (same venue as the footprint), OKX as the
fallback. OKX's OI history endpoint sends no CORS header, so the OKX fallback collects
snapshots while the page is open rather than adding an engine proxy; (3) a **Reads** tab words
each standard use as one observation (`utils/orderflowReads.ts`); it only quotes engine output
and raw numbers (sums, shares, the textbook price × OI case), never detects a pattern; (4)
**Learn removed**: it taught the four-step model, which measured below random touches (SOL 38%
vs 51%, ETH 46% vs 50%, 13 days, 5m); the model stays as the 4/4 tab with its record, and its
chart markers are off by default. The engine and rule set are unchanged.

### 2026-11-30 · Multi-venue feeds: native adapters in the engine, push to the page

Owner: collect every public feed from several exchanges into one generic structure, in the
engine, with low latency; free open-source tools allowed. Chosen: (1) **native adapters**
(`feeds/venues.py`) over `cryptofeed` (3.x is AGPL and needs Python 3.13; 2.4.1 is permissive
but frozen and misses current Binance stream paths) and over `ccxt` (MIT, but a heavy unified
layer on the hot path); each parser is pure and tested against captured messages. (2) The hot
path does no I/O: read frame → `orjson` → parse → `Hub.publish`, sockets with compression off;
browsers get a WebSocket push, never polling; a slow browser loses its own oldest events, never
slowing the feeds. Measured: 7.4 µs per message in the engine; the rest of the delay is network
to the exchanges, shown on the page rather than claimed. (3) Venues are compared in **USD
notional**, so contract sizes and `1000PEPE`-style listings sum correctly. (4) **Stored per
minute** (`flow_minutes`, `flow_liqs`, 30 days), not per tick: exchanges publish no history for
liquidations or per-venue flow, and minute rows are what the page and a future record need. (5)
Exchange ids grow to `BINANCE | OKX | BYBIT | COINBASE | DELTA` in the engine's feeds and the flow
API; adapters in `src/adapters/` are unchanged. The browser-side `DerivativesService` is removed.

### 2026-11-30 · Bybit and Coinbase books in the engine; the page reads the engine's book

Owner: add Bybit and Coinbase order books. Chosen: (1) in the existing `depth/recorder.py` next to
Binance / OKX / Delta, so the heatmap history, the live book and the Book tab share one synced
copy per exchange; (2) Bybit perpetual `orderbook.1000` (500 is not offered for linear) with an
update-id + 1 check and resubscribe on a gap; Coinbase spot `level2_batch`, which has no sequence
numbers, so the book is rebuilt on every connect and when a sample finds it crossed (checked per
sample, not per update: ~38 000 levels); (3) the engine pushes the books added up once a second on
the flow stream (computed on the event loop, cached per second, ~5 ms for BTC), and the Order
Flow page stops opening its own exchange book sockets. The Chart page's ⚡ Flow panel keeps the
browser books for now. Coinbase is spot and USD-quoted: added to the same price buckets, labelled.

### 2026-12-02 · Options call / put walls by open interest, in the engine

Owner: add call and put walls to Order Flow. Chosen: (1) walls by **open interest** per strike,
not gamma exposure: OI is published by every venue (observed), while GEX needs a sign for dealer
positioning that nobody can see; GEX is in the parking lot. (2) Call wall only at or above spot,
put wall only at or below, so a deep in-the-money strike is never called a wall. (3) In the engine
(`analysis/options.py`, rule set r15) like every other level, polled once a minute from Deribit,
OKX, Bybit and Delta (free public REST, no keys); one venue failing never blocks the others.
(4) Snapshots are stored (`option_walls`) because venues publish no history of OI by strike; the
chart draws a wall only where it was recorded (no look-ahead). Deribit added to the environment's
allowed hosts (www.deribit.com). Bybit options refuse the dev sandbox (CloudFront geo rule):
parser tested on its documented format only. Binance options left out (per-expiry calls, small).

### 2026-12-02 · How the wall record is measured

Owner: measure how price behaves at the walls. Chosen, before any result: (1) held vs broke by
the same 1 ATR either way, so break-even is a plain 50% and matches the 4/4 record's style;
(2) the control is every other round level, not random prices, because walls are always round
strikes: the question is whether open interest adds anything over roundness; (3) OKX 1m candles
(reachable everywhere the engine runs; Binance REST refuses the sandbox), 5m bars; (4) no
backfill: venues publish no history of OI by strike, so the record starts at n 0 and grows
while the engine runs. Historical OI from a third party (e.g. Tardis.dev) is an owner decision
(guardrail 2) and not used.

### 2026-12-03 · Phase 2: one tool (Setup Desk), verification on screen, plans trimmed

Owner: everything built so far is Phase 1; combine the mini-modules into one advanced tool, with
the focus on verifying what the UI shows; clean extra code, assets and planning first. Chosen:
(1) **the Chart page is the tool** and its right column becomes tabs (🧭 Desk · ⚡ Flow · ☰
Watchlist), rather than a fourth page: the chart already draws the pattern, so the Desk only has
to explain it; the Order Flow page stays as the deep dive. (2) **The double confirmation moved
into the engine** (`follow_through.py`, r17); it lived in a skill script, against the rule that
the engine owns every rule. The script had no time limit; the engine gives it 10 candles and an
invalidation (close through the pattern extreme), fixed before measuring. (3) **Verification =
the wall-record style**: 1 ATR its way first vs against, break-even 50%, against the same rule
from every candle. This is not the trade plan removed on 2026-11-22 (no entry, stop or target is
shown or suggested); it is the measurement guardrail 3 asks for, and the 4/4 and wall records
already use it. Per chart only for now (pooled and out-of-sample are Phase 3), so verdicts say
"too few" or "no edge shown" far more than anything else; first read BTC 4h double confirmed
55% (46–64%, n 113) vs any candle 48%. (4) **A data check** lists each source with its freshness,
so a stale feed is visible next to the numbers it feeds. (5) **Removed:** the M1–M9 specs,
the mind map, Phase 1 UX doc with its two mock-up PNGs, `.idx/` (Firebase Studio config) and the
QuestDB / monorepo target architecture: none matched the code and they described a different
plan. `ROADMAP.md` now holds the plan in five short phases; `ARCHITECTURE.md` describes what
runs. Dead code: `bollingerBands`, `shortDate`, `SetupLocation` (TS); `next_close`, `SPECS`,
`LOCATIONS`, `CACHE_S` (Python; the documented 15 s order-flow cache never existed).

### 2026-12-03 · Phase 3: pooled study, year split, FDR, costs (r18)

Owner: "start phase 3". Chosen, all fixed before the first real run: (1) **Costs 0.15% round
trip** (`verify.COST_PCT`: taker fee ~0.05% a side on the main perps plus ~0.025% slippage a
side), turned into ATR per case, so break-even = 0.5 + mean(cost in ATR) / 2; it rises on low
timeframes where the ATR is small (1h ≈ 58.7% vs 1d ≈ 51.5%). Funding is not included (said on
screen). (2) **Year 1 / year 2 at the window's midpoint**: a replication test, not a
train / test fit, because no parameter is tuned. (3) **Exact one-sided binomial** on year 1 vs
each group's own after-cost break-even (no normal approximation, n can be 30). (4)
**Benjamini–Hochberg q 0.05** across every tested group of a timeframe (about 12–45), the usual
choice when many correlated groups are screened; Bonferroni would be harsher. (5) A group is
**edge** only if it passes FDR in year 1 AND year 2's Wilson low clears its break-even; n ≥ 30 in
both years to be tested. (6) **Runs in a child process**, one timeframe at a time, from the API's
lifespan (daily, or when the rule set changes); the API serves the last stored study, so a
request never waits on it. CLI `greenmtm research` does the same by hand. (7) A trending random
walk in the tests showed "edge" for double confirmation: that is real (momentum is what the rule
measures), so the test asserts it, and a pure i.i.d. walk asserts no edge. First real run (10
coins, 2 years): **0 groups pass** on any timeframe. Nothing is promoted; the Desk now shows that.

### 2026-12-03 · Phase 4: forward log, Telegram alerts, Docker for 24/7

Owner: "start phase 4" (after Phase 3 found no edge). Chosen: (1) **Log every double
confirmation**, not only promoted setups: none was promoted, and a forward record of the
unpromoted rule is still the test the backtest can't give (it shows whether the backtest's rate
holds on data that did not exist when the rule was fixed). (2) **Start line per rule set**:
cases whose follow-through candle closed before the log started are history, never logged, so
nothing in the log could have been seen while choosing the rule. (3) **Never edited** is enforced
by the database (triggers abort UPDATE / DELETE on cases and outcomes), not by convention; the
case freezes close, ATR and level at logging, and the outcome uses those frozen values with the
same rule as `verify.py` (`first_move`, tested equal to `first_moves`). (4) **Compare** = is the
backtest's rate inside the forward Wilson 95% range (consistent / worse / better), because the
pooled backtest band (n ≈ 1 000) is far narrower than any forward range at n 30; "the forward
point inside the backtest band" would fail by noise alone. (5) **Alerts only when on time** (within
one candle of the close): a case found later, after the engine was down or the source lagged, is
logged but marked `late`, not sent. Each message carries the backtest and forward records and
says it is an observation. Telegram over plain httpx (no library); the token sits in the
environment only, out of `repr`, out of errors, and redacted from httpx's request log (its URL
contains the token). Up to 3 delivery attempts. (6) **In the API process** (a thread, about 0.15 s
of analysis per coin and timeframe each close), the same pattern as the other collectors; a
separate process only if it ever slows the API. (7) **24/7 = Docker Compose**, engine only
(`restart: unless-stopped`, named volume, non-root, healthcheck): the "grow only when measured"
step for "engine must run unattended". uv is installed from PyPI so the build needs only Docker
Hub + PyPI. Verified in the sandbox: image builds, runs healthy, forward passes on all four
timeframes, the log's start survives a container replacement. Not verified: a real Telegram
delivery (no token here) and logging a real case (Binance REST is refused here, so candles end a
day behind and nothing new closes after the start).

### 2026-12-16 · M11 optimizer: its own strategy version, robustness over the best cell

**Context:** owner asked for a strategy optimizer (EMA cross, 5 dimensions, 3D heatmap) that
prefers stable regions. **Decision:** (1) the rule lives in `analysis/ema_cross.py` (engine owns
every rule) but is versioned by `optimize/experiment.py::STRATEGY_VERSION` (`ema-cross-1`), not
`RULESET_VERSION`: it shows no pattern on the chart. (2) The 5 dimensions become 8 axes (angle
threshold + lookback; ATR period, multiplier, stop type) so every one is gridded; identical tests
(stop = ref ignores the multiplier) are run once. (3) Angle in ATR units (1 ATR per candle =
45°) so a threshold means the same on every coin and timeframe. (4) Conservative fills: next open
entry, stop before target in one candle, gaps fill at the open. (5) Ranking favours the robust
score (neighbours 30, OOS 20, stability 15, regimes 15, itself 10, sample 10) scaled by
trades / 30, and "best" needs 30+ trades: without that, 6-trade flukes topped every list. (6)
Deflated Sharpe counts every distinct test as a trial: conservative (tests correlate) but honest
(guardrail 3). (7) Runner = thread + spawned process pool in the API process, results in SQLite
per chunk, so pause / cancel / restart lose at most one chunk; a data fingerprint stops a resume
on changed candles. (8) 3D is a hand-written canvas projection, no three.js (no new dependency).

### 2026-12-17 · Optimizer windows start at the first candle; limit ~10 years

**Context:** owner asked for 10 years; Binance's USDⓈ-M archive starts 2020-01 (REST is refused
in the sandbox, and the perps listed in 2019-09 at the earliest). **Decision:** `MAX_DAYS` 3,700;
on an experiment's first run the runner moves `since` to the first UTC midnight with candles
(`OptData.first_day`) and stores that spec, so CAGR, Sharpe and the IS / OOS split are not
diluted by empty years. Coins listed later join when their candles start. Spot history (2017+)
was not substituted: a different market, no funding, shorts not realistic.

### 2026-12-18 · All-configurations cube = dimensional stacking, not more fixed layers

**Context:** owner wants one big cube whose small cubes carry every configuration. 8 axes don't
fit 3 directions, so each side of the big cube carries several axes nested outer → inner (a
known technique: dimensional stacking), with wider gaps between outer groups. Sides are
auto-balanced (fewest cells first, default 16 × 18 × 12) and reassignable. Only faces a viewer can
see are drawn (toward the camera, not flush with a shown neighbour), so ~3,500 cubes stay a
2D-canvas job (no WebGL dependency). Neighbours in the cube are not always adjacent cells: a step
on an outer axis jumps a group, so "only selected + neighbours" shows the true 8-D neighbours.

### 2026-12-18 · Walk-forward on daily curves; Monte Carlo on trades in sequence

**Context:** owner asked for a walk-forward matrix and Monte Carlo tests. **Decision:** (1) the
walk-forward uses each distinct config's daily equity over the whole window (computed once, kept
in `opt_curves`), not a fresh backtest per segment: thousands of configs × 16 cells × up to 20
runs would be ~10⁶ backtests. Cost: an OOS part includes positions opened just before it; the
choice only ever uses earlier data, and the UI labels the approximation. (2) Pass rule: stitched
OOS net > 0, WFE ≥ 50%, ≥ 50% of runs profitable (common practice; not tuned to our results).
(3) Default fitness in the UI is plateau (it matches the page's "regions, not peaks" idea), Sharpe
and net stay available. (4) Monte Carlo compounds trade returns on entry equity one after another
(overlap ignored), seeded (7) so the same config gives the same figures. (5) Default experiment
window now ends at yesterday 00:00 UTC: today's archive file appears a day late, and a window
that includes it changes the data fingerprint after the run (walk-forward then refuses).

### 2026-12-19 · Strategy Lab: specs compile onto M11's simulator; M11 stays the golden master

**Context:** owner asked to build the design report "From EMA-Cross Optimizer to a Reusable
Rule-Based Strategy Engine" in one go. **Decision:** (1) A strategy is data (a pydantic spec with a
discriminated union of conditions), not code: the engine validates it, the UI edits it, and the
spec hash + data fingerprint identify a trial. Specs are long rules; shorts run on the mirrored
market, as `ema_cross.View` does, so no rule is written twice. (2) Everything after the entry
(the portfolio sim, metrics, walk-forward curves, Monte Carlo, the store, the runner's queue)
is M11's code, reused: `OptStore` got a table prefix (`opt` / `lab`), `simulate` learned two
exit reasons that fill at the open (`exit`, `time`). (3) M11 is the golden master: the
`ema_cross_angle` template must reproduce every one of its 4,608 configurations exactly; the
parity run found two M11 bugs (exit cache keyed without the EMA pair; a worker chunk could start
with another group's exits) that are fixed in M11 itself. (4) No Numba / JIT: feature arrays
are cached by canonical arguments, entries are shared by every exit-only parameter and exits
by every entry-only one, which already puts the Lab within ~20% of M11 while it also keeps
every daily curve. (5) The trial ledger is per question (default: the strategy id) and survives
deleting experiments: a try that was made stays counted. DSR is shown three ways (this run,
ledger, effective N from mean pairwise correlation) because each answers a different question.
(6) PBO (CSCV, 16 blocks), Hansen SPA (stationary bootstrap, 1,000 reps, block 10) and the
effective-N estimate are written in numpy here rather than adding `arch` (one function each,
tested on noise and planted winners). (7) Outputs carry the spec as a plain dict: FastAPI would
otherwise split `StrategySpec` into input / output schemas with two TypeScript names.
(8) Parameter order defines the grid index, so stored specs keep key order (never sort-keys).

### 2026-12-19 · Free hosting: one Oracle Always Free VM, Caddy in front of the engine

Why: the engine must run 24/7 (forward log, collectors) with a disk that survives restarts
(SQLite) and room for two years of candles and tick caches. Free PaaS tiers fail one of these:
Render's free web services sleep after 15 minutes, lose their disk and allow no workers;
Hugging Face Spaces and Koyeb sleep or have no free disk. Oracle's Always Free A1 VM (2 OCPU,
12 GB, 200 GB) keeps everything as it runs on a PC today. Binance refuses US IPs, so the region
must be outside the US. Caddy serves the built page and proxies `/api/v1`, keeping the browser
same-origin as in dev, and adds HTTPS and a password because the app has no login.
Consequence: `deploy/` (web image, Caddyfile, prod compose override, VM setup, guide); the
engine image is unchanged. Fallback: the owner's own PC with a free Cloudflare Tunnel.
