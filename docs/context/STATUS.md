# Project status

_Last verified: 2026-12-19 · Phase 4 + M11 optimizer + M12 Strategy Lab · rule set r18 · strategy ema-cross-1 · lab-1_

## Phase

**Phase 4 · forward record (2026-12-03, owner).** Every double confirmation is now logged as it
happens (never edited), resolved by the verification rule and compared with the pooled backtest;
Telegram alerts are ready (off until a token is set); `docker compose up -d` runs the engine 24/7.
**It needs weeks of running to say anything** (4h: about 3 weeks to n 30). Phase 3 found no edge
(no group passes FDR after costs on any timeframe). The **Chart** is the
tool: one pattern drawn, the **🧭 Setup Desk** beside it. Also **Dashboard** and **Order Flow**
(deep dive). Crypto only. The **GreenMTM engine** (`backend/src/greenmtm/`, Python) owns every
rule: patterns, zones, order blocks, the "4/6" checklist, the follow-through (2×) and the
verification record. No trade plan, no execution. Plan: `ROADMAP.md`.

**M11 · Strategy optimizer (2026-12-16, owner).** `/optimize`: exhaustive grid over an EMA-cross
strategy (EMA pair, timeframe, angle + lookback, R:R, ATR period / multiplier / stop type), a
$1,000 multi-coin portfolio with limits, fees, slippage and funding, robustness per config
(neighbours, sensitivity, IS / OOS, regimes, deflated Sharpe), walk-forward matrix, Monte Carlo
tests, 3D explorer, 2D heatmaps and a full config report. Spec: `docs/product/modules/M11-optimizer.md`.

**M12 · Strategy Lab (2026-12-19, owner).** `/lab`: any rule-based strategy as a JSON spec
(features, conditions, exits, parameter grid) run on M11's simulator; every try goes into an
append-only trial ledger; a robustness suite (luck line / deflated Sharpe with raw, ledger and
effective N, PBO, Hansen SPA vs cash and buy-and-hold, walk-forward, plateau, doubled costs)
writes plain-language verdicts. The EMA-cross template reproduces all 4,608 optimizer
configurations exactly. Spec: `docs/product/modules/M12-strategy-lab.md`.

## Next up (details in `ROADMAP.md`)

0. Owner: run the engine 24/7 where Binance REST is reachable (`docker compose up -d`, README),
   and set up Telegram in `.env` (`greenmtm forward --test-alert`). Here (sandbox) Binance REST
   is refused, so candles end a day behind and the log can't record anything new.
1. Owner: new rules to test (pre-registered, new rule set) while the forward log runs.
2. Desk under 1000 px (phones) and on the Order Flow page.
3. Owner: try the rebuilt **Order Flow** page (`/orderflow/BTC-USDT`) where Binance is
   reachable: OI should say "Binance" and Binance liquidations should be live. The first open of a
   coin downloads 12 days of Binance ticks (BTC ≈ 25 MB a day) in the background.
4. The wall record fills only while the engine runs (weeks for n 30), or pick a source of
   historical OI by strike.
5. Verify Delta funding-rate units.
6. Owner: review the optimizer (`/optimize`); run it on 2+ years and decide which robust region,
   if any, earns a forward log (Phase 4) before anything is called an edge.
7. Owner: try the **Strategy Lab** (`/lab`): pick a template or write a rule; the meter shows the
   luck line before running. Next: a rotation / selector stage and Optuna search (ROADMAP).

## Health (2026-12-19)

| Check               | State                                                                                          |
| ------------------- | ---------------------------------------------------------------------------------------------- |
| `npm run check`     | ✅                                                                                             |
| `npm test`          | ✅ 368 tests, 44 files                                                                         |
| `npm run build`     | ✅                                                                                             |
| `npm run api:check` | ✅ 387 tests                                                                                   |
| App in Chromium     | ✅ 🧭 Desk + Pooled table live (BTC 4h, 1440 px); 400 px no sideways scroll (Desk hidden)      |
| Order flow          | ✅ SOL 13 days in Chromium: 7 tools, Reads, Book, guide; 1440 px + 400 px; OI via OKX          |
| Double-confirm      | ✅ rule in the engine (r17); `confirm.py` reads `/analysis` (BTC 4h)                           |
| Docker              | ✅ image builds, runs healthy as non-root, forward passes on 4 tf; state survives a restart    |
| Optimizer           | ✅ 3 experiments in Chromium (4,608 configs in 24 s); pause / resume; 3D, heatmap, detail      |
| Strategy Lab        | ✅ 2 real runs in Chromium (Binance archive): SSE progress, verdicts, map, ranked, detail      |
| Lab parity / speed  | ✅ 4,608 / 4,608 cells = M11 (synthetic 6 coins × 2 y, 4 workers): 5.8 s incl. curves vs 4.9 s |
| Graphify            | ✅ `npm run graph` builds `graphify-out/graph.json`; hooks in `.claude/settings`               |

## What exists

- **🧭 Setup Desk** (Chart, right column tab; tabs 🧭 Desk · ⚡ Flow · ☰ Watchlist, toolbar
  buttons too): the selected pattern with its checks and **double confirmation** (1st 4+ checks,
  2nd follow-through close on 1.5× volume within 10 candles; waiting / lapsed / invalid),
  "afterwards" (1 ATR its way or against first), **Verified on this chart** (this pattern, this
  score, 4+ checks, double confirmed, any candle: hit %, Wilson 95%, n, verdict vs break-even 50%
  and vs the control), **Levels now** (nearest intact zone / order block, last BOS / CHoCH),
  **Order flow · last hour** (perp and spot Δ over every venue, OI change, mean funding,
  liquidations), **Options walls**, **Data check** (candles, engine coverage, live price, flow
  venues, options: source + age, ✓ / ! / ✗). Pattern rows show **2×** and ✓ / ✗ / ·; the
  Dashboard scanner shows 2×. Engine: `analysis/follow_through.py`, `analysis/verify.py` (r17),
  in every `/analysis` response (`occurrence.follow`, `occurrence.result`, `verification`).
- **Pooled study** (Phase 3, r18, `research/`): the same verification over the 10 research coins ×
  730 days per timeframe (4h, 1d, 1h, 15m), year 1 / year 2, exact binomial + Benjamini–Hochberg
  (q 0.05), verdict edge / in-sample only / below / too few / no edge, break-even after 0.15%
  round-trip costs. Background job in the engine (child process, daily or on a new rule set),
  `/api/v1/research?tf=`, CLI `greenmtm research`. Desk section **Pooled · every coin · 2 years**:
  this pattern, this score, 4+, double confirmed, any candle: Y1, Y2, break-even, verdict, and
  the sample line (coins, dates, split, costs, FDR count). Per-chart rows now use the after-cost
  break-even too.
- **Forward log** (Phase 4, `forward/`): every double confirmation on the 10 coins × 15m, 1h, 4h,
  1d, logged ~20 s after its follow-through candle closes (append-only: the database refuses
  edits), resolved by the verification rule after up to 20 candles, compared per timeframe with
  the pooled backtest (consistent / worse / better / too few). **Telegram alerts** (server-side;
  each with the backtest and forward record; `late` cases not sent). `/api/v1/forward`,
  `greenmtm forward [--check] [--test-alert]`, Desk section **Forward log** + a data-check row
  (last pass, candles behind, coins failing). Started 2026-12-03; n 0 so far.
- **Strategy optimizer** (M11, `/optimize`, engine `optimize/`): EMA-cross rule
  (`analysis/ema_cross.py`: cross → angle ≥ threshold within 10 candles → next open; exits
  close beyond the cross price, R:R target, ATR stop or ATR trail), 8-axis grid (count shown
  before running, identical tests de-duplicated), portfolio sim ($1,000, risk % / fraction /
  notional sizing, max positions, exposure, open risk, leverage, compounding, fees 0.05% +
  slippage 0.02% per side, Binance archive funding), metrics with IS / OOS (70/30) and
  bull / bear / range, robustness score + deflated Sharpe, background runner (process pool,
  pause / resume / cancel / re-run, resumes after restart, data fingerprint), CSV / JSON export.
  UI: setup form, experiment list, **Cube · every config** (every configuration as one small
  cube inside a big one: each side carries nested parameters, peel / hide-below / neighbour
  focus), **3D explorer** (3 axes, rest fixed; canvas, no new dependency), **heatmap** of any two
  axes, rankings, config report with **Monte Carlo** (shuffle / bootstrap / skip / 2× costs /
  combined: percentiles, loss and ruin odds, equity fan), **walk-forward matrix** card (runs ×
  OOS share; choose by Sharpe, net or plateau; pass rule; stitched OOS equity; chosen config
  per run). `/api/v1/optimize/…`, `greenmtm optimize`.
- **Strategy Lab** (M12, `/lab`, engine `strategy/`): a strategy is a spec (`strategy/spec.py`:
  params with values / ranges / linked pairs and constraints, features, entry trigger → confirm
  within a window → cancel, entry level, exits: ref / ATR / trail / no stop, R target,
  invalidation, time stop, exit rule; long rule + mirrored short). 12 feature types
  (`features.py`: EMA, SMA, ATR, RSI, Bollinger, Donchian, z-score, slope angle, ROC, relative
  volume, percentile rank, VWAP; any on a higher timeframe, read only after its candle closes),
  cached by arguments. 6 templates (EMA cross + angle = M11, Donchian breakout, RSI reversion,
  Bollinger reversion, regime-filtered trend, multi-timeframe trend). Runner: identical tests
  once, grouped by signal, daily curves kept as it runs, every test into the **trial ledger**
  (`lab_ledger`, append-only, per question), then the **robustness suite** by itself
  (`robustness.py`). UI: template picker, rule builder (rows or JSON) with the spec read as a
  sentence, coins / history / grid or random search, **search-cost meter** (tests, tries on the
  question, luck-line Sharpe), experiment list with SSE progress, **Verdict** card, parameter
  map (any two parameters, the rest median / best / mean), ranked tests, test detail (equity,
  drawdown, 2× costs, Monte Carlo). `/api/v1/lab/…`.
- **24/7**: `docker-compose.yml` + `backend/Dockerfile` (engine only, restarts by itself, data
  in a volume); `.env.example` for Telegram.
- **Dashboard** (`/`), top to bottom: market overview for the 10 research coins (search ⌘K
  opens the symbol search, sentiment, movers, correlation, liquidations, regime, data health);
  **market table** (your coins × Binance / Delta / OKX, spot + perp, live price, 24 h change,
  funding; **+ Add coin**, ✕ removes); scanner band + "setups detected now" (engine `/scanner`,
  last 3 closed 4h candles); watchlist cards. Table and cards share one watchlist.
- **Chart** (`/chart/:symbol`): a **TradingView-style workspace** filling the screen: top
  toolbar (search, intervals, chart type incl. **3D candles**: glossy candles with depth and a
  soft shadow, flat again when zoomed out; indicators, overlays, patterns), drawing tools on the
  left, **watchlist panel** on the right (last, 24 h change; + adds, ✕ removes), bottom bar
  (date ranges 1D … All that switch interval like TradingView, UTC clock, `%` / `log` / `auto`,
  Watchlist button), TradingView dark colours. Switching coin keeps the layout still (spinner on
  the chart), auto-scales and shows the latest 150 bars; prices use the coin's own decimals
  (BTC 1, PEPE 10); interval and panels are remembered; `»` scrolls back to the latest bar;
  Alt+R resets. Candles: Binance perp, else the engine's archive, else **OKX perp, else OKX
  spot** (the legend names the source; PEPE is `1000PEPE` on Binance). Your features stay:
  zones, order blocks, FVG, volume profile, heatmap, and **exactly one pattern drawn** (by
  default the newest). The chart always fits the window (no page scroll). One **Patterns**
  button in the toolbar (badge = patterns listed) opens a sheet over the chart with tabs
  **Last 10** (click one: it closes and draws it), **Settings** (timeframes and which patterns
  are detected) and, with the heatmap on, **Liquidity**.
- **Symbol search** (chart toolbar button, or just start typing on the chart): ranks exact
  ticker → prefix → coin name → contains; understands `btc`, `BTCUSDT.P`, `btc/usdt`,
  `okx:sol`, `bitcoin`; filters by exchange (Binance / OKX / Delta) and market (Perp / Spot);
  shows where each coin trades; arrow keys + Enter; recent picks remembered. Chart candles are
  Binance perpetual whatever the pick.
- **Order Flow** (`/orderflow/:symbol`, M10), organised by the **seven standard tools**, each a
  toolbar chip (hover = the question it answers): **Footprint** (Bid × Ask / Delta / Volume /
  Profile cells, 1m–1h or volume bars), **▦ Heatmap** (Binance, OKX, Bybit, Coinbase and Delta books added up by the engine), **▤ Profile**,
  **Δ CVD** pane (Binance perp, session reset + big-order CVD), **Δ Venues** pane (perp and spot
  CVD summed over every venue, USD), **OI** pane (sum of every venue that reports it), **✕ Liqs**
  (Binance, OKX, Bybit; sized ✕ markers), **● Big** trades. **Overlays ▾**: yesterday's / today's
  levels, HVN / LVN, stacked zones, engine signals (A R E T D F), 4/4 setups (off by default),
  cluster statistics. **⚙ ▾** settings: imbalance ratio, stack, big filter, days. Side tabs:
  **Reads** (one observation per standard use: value, aggression incl. all venues and spot vs
  perps, absorption, imbalance, liquidity, big players, positioning incl. average funding and the
  price × OI textbook case; "Show ↗" jumps to the bar), **Venues** (every exchange side by side:
  last hour's flow, OI, funding, liquidations, feed health, latency), **Book** (DOM), **Tape**,
  **Signals**, **Options** (call / put walls, P/C, open interest by strike ±20%, venue shares;
  expiry window All / Next / 7 d / 30 d), **4/4** (the model, with its record vs every touch).
  **⊤⊥ Walls** chip: call wall (green) and put wall (red) as step lines where the engine
  recorded them, a tag on the chart edge when off screen. Status bar **⚡ n/5 venues ·
  ms** (median exchange → page delay). **? Guide** = what order flow is, the tools, the uses, the
  limits. Replay keeps OI and liquidations at the replayed bar.
- **Multi-venue feeds** (engine `feeds/`, 24/7 in the API process): Binance (spot + perp),
  OKX, Bybit (spot + perp each), Coinbase (spot), Delta (perp) → one generic structure (trades,
  liquidations, open interest, funding); pushed to the page over a WebSocket (no polling) and kept
  per minute in SQLite (`flow_minutes`, `flow_liqs`, 30 days). Engine work per message 7.4 µs;
  exchange → engine median 30–150 ms by venue (network, from the sandbox).
  History: Binance aggTrades archive (12 days); today from the live recorder; hours with no
  ticks show **candles only** (Binance 1m klines, else OKX), hatched, never analysed.
- **Options walls** (engine `options/`, once a minute per coin): Deribit (BTC / ETH inverse +
  USDC alts), OKX, Bybit, Delta open interest by strike → `analysis/options.py` (call wall = most
  call OI at / above spot, put wall = most put OI at / below) → `option_walls` (30 days).
  Live (BTC, all expiries): call wall 70 000 ($1.0B), put wall 50 000 ($0.98B), P/C 0.84.
  **Wall record** (`analysis/wall_record.py`, r16, Options tab): held 1 ATR vs broke 1 ATR at
  walls against every other round level, n + Wilson 95%, break-even 50%. **n 0 so far.**
- **Engine API**: `/api/v1/{health,patterns,candles,analysis,scanner,depth,orderflow,flow,options,research,forward}` on
  :8000, plus the WebSocket `/api/v1/flow/{symbol}/stream`.
- **Claude Code skills** (`.claude/skills/`): `visual-brief` (replies: visual + ≤ 5 bullets),
  `double-confirm` (crypto: pattern 4+/6, then a later close beyond the signal candle on 1.5×
  volume). Crypto only.

## Known issues

1. **Binance REST and spot WebSocket refuse the dev sandbox** (HTTP 451, Binance's geo rule).
   In the sandbox: candles from the archive (up to a day behind), search lists only OKX + Delta,
   Binance spot prices show "–". Not an issue where Binance is reachable.
2. **No measured edge.** Pooled study (10 coins, 2024-12-03 → 2026-12-03, after costs):
   0 / 30 groups pass on 4h, 0 / 12 on 1d, 0 / 45 on 1h, 0 / 48 on 15m (break-even 69%: costs dominate small ATRs). 4h double confirmed: 55%
   (n 593) year 1, 48% (n 580) year 2, break-even 54%. Costs exclude funding. The Desk hides
   under 1000 px. The first engine start runs the study (about 2 min for 4 timeframes, downloads
   2 years of candles per coin first).
3. Order-book heatmap, Book tab and liquidity Read add Binance + OKX + Bybit + Coinbase (spot,
   USD) + Delta within ±2% of mid, all from the engine; Delta is USD-quoted and its shown book is
   deep for its size (BTC ~$100M+ within 1% vs ~$50M open interest): quotes, not positions.
4. Delta funding-rate units unverified (treated as percent; its values sit with the other
   venues' at that reading).
5. **Options walls are not measured yet**: the record exists (r16) but has n 0, because venues
   keep no history of OI by strike; it fills only while the engine runs. Bybit options refuse the dev sandbox (geo): parser tested on its documented
   format only. Binance options not included. Wall history starts when the engine starts.
6. Multi-venue flow starts when the engine starts: no history before that (exchanges publish
   none for liquidations or per-venue flow). Binance open interest is a 10 s REST poll; Binance
   liquidations are at most one per second (its rule), so a floor. Binance spot + OI not
   verified live (sandbox 451).
7. **Forward log is empty and Telegram is untested**: no real message was sent (no token in the
   sandbox) and no case could be logged here (candles end a day behind: Binance REST 451). The
   loop, store, alerts and API are tested with synthetic candles and a fake Telegram.

8. **Optimizer: no measured edge.** Longest run (2020-01 → 2026-12, 1h / 4h / 1d, the
   archive's whole history; 10 years isn't available): best Sharpe 1.35 vs a luck bar of 1.77,
   deflated Sharpe ≤ 17%; steadiest region EMA 12/26 · 4h · 15° · 2R · ATR stop (+208–281%, DD
   21–26%, OOS +33–47%). Default grid, 10 coins, 365 days: 15m / 30m lose after
   costs; the best robust region (EMA 12/26 · 4h · 15° · 2–3R · ATR stop: +73.5%, DD 22.5%,
   n 121, OOS +42.5%) has a deflated Sharpe ≈ 0% (3,584 tries; conservative, tests correlate).
   Liquidation is not modelled; 30m / 2h are resampled; the current month's funding is not yet
   in the archive (treated as 0). **Walk-forward** on the 7-year run: 0 / 16 cells pass choosing
   by Sharpe, 0 / 16 by net, 2 / 16 by plateau. Walk-forward and Monte Carlo are approximations
   (daily curves; trades compounded in sequence), labelled in the UI.

9. **Strategy Lab: no measured edge yet.** Donchian breakout (BTC, ETH, SOL, XRP · 365 d · 48
   tries): best Sharpe 1.55 vs luck line 2.07, deflated Sharpe 28%, PBO 7%, SPA p 0.34 vs cash,
   walk-forward 2 / 10. RSI reversion (6 coins · 72 tries): best 0.58 vs 1.63, PBO 53%, SPA p 0.80.
   The luck line assumes independent tries (the effective-N line is shown beside it); PBO and SPA
   use daily returns; survivorship is not handled (coins picked today).

## History

- 2026-12-19 · **Deploy draft** (owner asked for free hosting): `deploy/` runs the engine plus
  the built page behind Caddy (HTTPS, password, `/api/v1` proxy) on an Oracle Always Free VM
  (`deploy/README.md`). Caddyfile checked locally (auth, SPA routes, API proxy); not yet run on Oracle.
- 2026-12-19 · **M12 Strategy Lab** (owner, from the design report): `strategy/` (spec, features,
  rules, exits, engine, experiment, ledger, robustness, runner, templates), `api/lab_service.py`,
  11 routes incl. SSE, `LabPage` + `LabApi` + `useLab` + `utils/strategySpec.ts`. M11 fixes found
  by the parity run: the exit cache now keys on the EMA pair (two pairs could share an exit on
  rare bars: 6 / 4,608 cells moved, ≤ 0.3% relative) and each worker chunk starts clean.

- 2026-12-18 · **Walk-forward matrix + Monte Carlo** (owner): `optimize/walkforward.py` (runs ×
  OOS share, fitness Sharpe / net / plateau, pass rule, stitched OOS equity, chosen config per
  run), `optimize/montecarlo.py` (shuffle, bootstrap, skip 10%, 2× costs, combined; fan);
  tables `opt_curves`, `opt_analyses`; 3 routes; `WalkForward` card + `MonteCarlo` in the config
  report; `utils/robustTests.ts`. 7-year run: 2 / 16 cells pass at best (plateau). Default
  window ends yesterday 00:00 UTC.

- 2026-12-18 · **Optimizer cube of every configuration** (owner): new first tab; dimensional
  stacking (`utils/cubeStack.ts`) puts all 3,456 configs in a 16 × 18 × 12 cube; sides
  reassignable; peel, hide below, gaps, only selected + neighbours.

- 2026-12-17 · **Optimizer on the longest history** (owner asked for 10 years): window limit
  3,700 days; a window starting before the archive is cut to the first candle (Binance perps:
  2020-01). Ran 1h / 4h / 1d over 2020-01 → 2026-12: no config clears the luck check.

- 2026-12-16 · **M11 strategy optimizer** (owner): `analysis/ema_cross.py`, `optimize/` (space,
  data, portfolio, metrics, backtest, robustness, store, experiment, runner),
  `api/optimize_service.py` + 10 routes, `greenmtm optimize`; page `OptimizePage/` (form, list,
  3D, heatmap, rankings, report), `OptimizerApi`, `useOptimizer`, `utils/optimizer.ts`. 39 engine
  tests, 12 UI tests. First runs: no edge after the luck check.

- 2026-12-03 · **Phase 4: forward record + alerts** (owner): `forward/` (append-only log,
  outcomes, comparison with the backtest, job), Telegram alerts (`alerts.py`, token env-only and
  redacted), `/api/v1/forward`, `greenmtm forward`, Desk **Forward log** + data-check row,
  `verify.first_move`; Docker Compose for 24/7. Live here: job runs, n 0 (sandbox candles behind).

- 2026-12-03 · **Phase 3: measure for real** (owner): costs in every break-even (r18,
  `verify.py`), `research/` (pooled study, exact binomial, Benjamini–Hochberg, store, background
  job), `/api/v1/research`, `greenmtm research`, Desk **Pooled** section. First run: 0 groups pass
  on any timeframe over 10 coins × 2 years.

- 2026-12-03 · **Phase 2: one tool** (owner): cleanup first (M1–M9 specs, mind map, Phase 1 UX
  doc + 2 PNGs, `.idx/`, QuestDB / monorepo target removed; 7 dead functions / constants;
  ROADMAP and ARCHITECTURE rewritten). Then: double confirmation moved into the engine
  (`follow_through.py`), every shown pattern measured (`verify.py`), r17; 🧭 Setup Desk on the
  Chart; 2× and ✓ / ✗ on pattern rows and the scanner; `double-confirm` skill reads the engine.

- 2026-12-02 · **Wall record** (owner: measure price at the walls): `analysis/wall_record.py`
  (r16), `options/record.py` (OKX 1m → 5m), `/api/v1/options/{symbol}/record`, Options tab
  section. Live: works end to end, n 0 (2 bars with a recorded wall).

- 2026-12-02 · **Options call / put walls** (owner): engine `options/` polls Deribit, OKX, Bybit and
  Delta options open interest once a minute; rule in `analysis/options.py` (r15); snapshots in
  `option_walls`; `/api/v1/options/{symbol}`. Order Flow: **⊤⊥ Walls** chip + **Options** tab.
  Live: Deribit, OKX, Delta OK; Bybit refused here. www.deribit.com added to the environment.

- 2026-12-02 · **react-router-dom 7.18.4 → 7.18.6** (owner): clears two high-severity advisories
  (SSR route-manifest DoS, turbo-stream prototype pollution; client-only app, so low exposure).
  `npm audit --omit=dev` clean; check, 312 tests, build green; `/`, `/chart`, `/orderflow` load.

- 2026-11-30 · **Bybit and Coinbase order books** (owner): the engine's book recorder adds
  Bybit perpetual (1 000 levels, update-id checked, resubscribe on a gap) and Coinbase spot (full
  book; no sequence in the public feed, so rebuilt on connect and when found crossed). The engine
  pushes all five books added up once a second; the Order Flow page's heatmap, Book tab and
  liquidity Read now use it and open no exchange sockets of their own (the Chart page's panel
  still does). New: "resting within ±1% by exchange" bars in the Book tab, five book dots in the
  status bar. Live (BTC): OKX, Bybit, Coinbase (~38 000 levels), Delta live; Binance refused here.

- 2026-11-30 · **Multi-venue feeds in the engine** (owner: all public feeds, one generic
  structure, collected in the engine, low latency): `feeds/` adapters for Binance, OKX, Bybit,
  Coinbase and Delta, hub with push stream and minute buckets, SQLite store, `/flow` API; the
  page's browser-side derivatives polling is gone (`FlowService` reads the engine). New: Δ Venues
  pane, Venues tab, latency chip; OI and liquidations now sum every venue. Live run (SOL, BTC):
  5/5 venues live, exchange → page median ~150 ms, engine 7.4 µs per message. `cryptofeed`
  rejected (AGPL 3.x), see TOOLING.

- 2026-11-30 · **Order Flow rebuilt around the seven standard tools** (owner: reimagine the
  module from what order flow is in the industry): tool chips replace Simple / Pro; new **open
  interest** pane, **liquidation** markers and **funding** (`DerivativesService`: Binance, else
  OKX); new **Reads** tab (`utils/orderflowReads.ts`, wording only, every pattern still from the
  engine); new **What is order flow** guide. Removed: Simple / Pro switch and 🎓 Learn (it taught
  the 4/4 model, which measured below random touches: SOL 38% (31–45%, n 176) vs 51%, ETH 46%
  (39–54%, n 158) vs 50%, 13 days, 5m). 4/4 stays as a tab with its record. Engine and rule set
  unchanged. Sandbox: Binance REST refused (451) so OI ran on OKX snapshots; OKX's OI history
  endpoint has no CORS header, so the browser can't use it.

- 2026-11-29 · **Order Flow inside Chart** (owner): **⚡ Flow** toolbar button opens a right panel
  (takes the watchlist's place; Watchlist button swaps back): what's happening now, latest level
  test, 4/4 setups (click one: its level, entry and stop are drawn), record; **Tools** opens Tape /
  DOM / Signals / Confirm in a modal; ↗ opens the full workspace. Yesterday's POC / value high /
  low are drawn on the chart. The **Footprint** layer now uses the engine's tick history on 1m–1h
  (plus live trades); other intervals keep the live-only footprint.

- 2026-11-29 · **Order Flow live fixes** (owner): price now moves **tick by tick** (the page adds
  its own Binance trades after the engine's `asOf`; before, the engine's forming bar blocked the
  live bar); the overlay paints inside the chart's own update cycle and ticks update only the
  last bars (no reset on refresh); **▦ Heat** button: resting-order heatmap (Binance + OKX + Delta
  books) behind the bars + depth profile; status bar shows each exchange's book feed (hover =
  error); today's recorded trades are **saved to disk every minute** (`data/trades/`) and reload
  on restart; the REST backfill now fills **every hole** in today (restarts, outages), not only
  the morning. Sandbox: Binance REST / spot WS / depth refused (451), OKX + Delta live.

- 2026-11-29 · **Order Flow made beginner-friendly** (owner: "not user friendly"): **Simple / Pro**
  switch (Simple = yesterday's value area, 4/4 setups, "What's happening now", latest level test,
  record; Pro = everything), **🎓 Learn** (replays a real past test step by step: Context →
  Arrival → Reaction → Invalidation → outcome, as known then), picture guide in **? How to use**,
  always-visible legend + hover tips on lines / letters / 4/4 tags, Confirm tab shows 4/4 only by
  default. **Gap fill:** hours with no ticks yet show 1m candles (Binance klines with exact taker
  delta, else OKX price + volume), hatched and labelled "candles only, no footprint"; display only.
  Meanwhile the engine downloads the real ticks for those hours (`fapi/v1/aggTrades`, 1 call/s,
  progress shown) into today's recorder. Tip in the UI: run the engine 24/7 and there are no gaps.
  ⚠️ Live Binance REST not verified in the sandbox (HTTP 451); tested with a fake source.

- 2026-11-29 · **Order Flow module (M10)** built in one go: engine tick archive + live recorder,
  footprints, profiles and state, detectors, the confirmation model with its record, API, and
  the ATAS-style page (rule set r14). First measurement (SOL 5m, 13 days): 4/4 setups reached +1R
  first 38% (31–46%, n 165) vs 50% for every touch: the model has not shown an edge yet.

- 2026-11-29 · Chart rebuilt as a TradingView-style workspace (owner): full-screen layout,
  watchlist panel, range bar, TradingView palette, per-coin precision, clean coin switching,
  OKX fallback for coins Binance has no perp for.

- 2026-11-29 · **Simplified** (owner): engine renamed `tcs` → `greenmtm` (package, CLI, env vars
  `GREENMTM_*`, DB `data/greenmtm.sqlite3`; old local DB is not migrated, candles re-download);
  logo removed; Risk, Alerts, Markets, Tech overview, About pages removed, with the Node
  Telegram prototype, alerts and arbitrage; chart draws one pattern, rows no longer merge;
  smart symbol search; Graphify, `visual-brief`, `double-confirm` added. Same day, owner: the
  old Dashboard restored with the market table added; day-trader skills removed (stocks only).
- 2026-11-26 · Pattern rules r13 (rectangle, channels, triple bottom, pennant, cup with handle,
  liquidity sweep).
- 2026-11-22 · Trade plan and win-rate statistics removed (owner); checklist "4/6" only.
- Older: see `git log`.
