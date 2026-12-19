# Project map

What exists in code **today**. Health is in `STATUS.md`. For "where does X live / what calls
Y", query the code graph first: `graphify query "<question>"` (rebuild: `npm run graph`).

Stack: React 19 · TypeScript (strict) · Vite+ (`vp`: Vite, Vitest, oxlint, oxfmt) · SCSS ·
react-router 7 · eventemitter3 · lightweight-charts 5. **GreenMTM engine: Python 3.12 + uv,
FastAPI, numpy, TA-Lib, httpx, SQLite** (`backend/src/greenmtm/`).

## Pages

| Route                | Component        | What it shows                                                                                |
| -------------------- | ---------------- | -------------------------------------------------------------------------------------------- |
| `/`                  | `DashboardPage/` | Market overview, market table, scanner, watchlist cards                                      |
| `/orderflow/:symbol` | `OrderFlowPage/` | ATAS-style footprint, profiles, signals, Confirm / Signals / Tape / DOM, replay              |
| `/chart/:symbol`     | `ChartPage/`     | Chart + **one** pattern drawn, zones, heatmap; right column 🧭 Desk · ⚡ Flow · ☰ Watchlist |
| `/optimize/:id?`     | `OptimizePage/`  | M11 optimizer: setup form, experiments, 3D explorer, heatmap, rankings, config report        |
| `/lab/:id?`          | `LabPage/`       | M12 Strategy Lab: rule builder, search-cost meter, verdicts, parameter map, ranked, detail   |
| anything else        | redirect to `/`  |                                                                                              |

Both pages share the **symbol search** (`common-components/SymbolSearch/`).

## GreenMTM engine (`backend/src/greenmtm/`, Python)

One rule set; the chart calls `analysis/engine.py::analyze` through the API.

- `common/`: `series.py` (column arrays, `head`/`scaled`/`mirror`), `timeframes.py`, `universe.py`
- `analysis/`: `catalog.py` (pattern ids, labels, `RULESET_VERSION`), `indicators.py` (TA-Lib
  ATR/EMA/SMA/RSI, VWAP, Supertrend), `swings.py` (pivots + `known_at`), `candlesticks.py`,
  `chart_patterns.py`, `mirroring.py` (bearish twins), `trendlines.py` (triangles, wedges,
  rectangles, channels), `sweeps.py`, `zones.py`, `smc.py` (BOS/CHoCH, order blocks, FVG),
  `location.py`, `checklist.py` (six checks → "4/6"), `follow_through.py` (double confirmation's
  2nd step), `verify.py` (every shown pattern vs every candle: 1 ATR first, n, Wilson, after-cost
  break-even, year split via `tally`),
  `engine.py`, `types.py`.
  Rules in words: `docs/product/patterns.md`.
- `research/` (Phase 3): `pooled.py` (the pooled study: every coin × 730 days, year 1 / year 2,
  verdicts), `stats.py` (exact binomial tail, Benjamini–Hochberg), `store.py` (`research_studies`
  table, one row per timeframe), `job.py` (background job: child process, one timeframe at a
  time, daily or on a new rule set; `GREENMTM_RESEARCH`, `GREENMTM_RESEARCH_DAYS`); API
  `api/research_service.py`: `/api/v1/research?tf=`; CLI `greenmtm research [tf…]`
- `forward/` (Phase 4): `store.py` (`forward_cases`, `forward_outcomes`: append-only by SQLite
  trigger; `forward_alerts`, `forward_meta`), `watch.py` (`detect`, `resolve`, `compare`),
  `alerts.py` (Telegram via httpx, token redacted from logs), `job.py` (daemon thread, each
  candle close; `GREENMTM_FORWARD`, `GREENMTM_FORWARD_TFS`, `GREENMTM_TELEGRAM_TOKEN`,
  `GREENMTM_TELEGRAM_CHAT`); API `api/forward_service.py`: `/api/v1/forward?symbol=`; CLI
  `greenmtm forward [--check] [--test-alert]`
- `optimize/` (M11): `space.py` (8 axes, mixed-radix index, effective-config dedupe, neighbours,
  groups / chunks), `data.py` (archive candles, 30m / 2h resampled, Binance funding archive →
  `opt_funding`, fingerprint), `portfolio.py` (`Account`, event sim, limits, costs, funding),
  `metrics.py` (summary, detail, regimes, IS / OOS), `backtest.py` (`Market` cache, `Lab`),
  `robustness.py` (neighbours, sensitivity, score, deflated Sharpe), `walkforward.py` (daily
  curves, rolling windows, fitness, matrix + pass rule), `montecarlo.py` (per-trade returns,
  5 seeded tests, fan), `store.py` (`opt_experiments`, `opt_results`, `opt_curves`,
  `opt_analyses`), `experiment.py` (`Spec`, `STRATEGY_VERSION`), `runner.py`
  (thread + process pool, pause / resume / cancel, resume on start; `GREENMTM_OPTIMIZE`,
  `GREENMTM_OPTIMIZE_WORKERS`); rule in `analysis/ema_cross.py`; API `api/optimize_service.py`:
  `/api/v1/optimize[/count|/experiments[/{id}[/results|/config/{i}|/walkforward|/montecarlo/{i}|/export|/pause|…]]]`; CLI
  `greenmtm optimize`
- `strategy/` (M12, on M11's `Dataset` / `simulate` / `metrics`): `spec.py` (pydantic
  `StrategySpec`, conditions, `ParamSpace`: values / ranges / `$p[k]` refs, safe constraints,
  effective-key dedupe, signal key, neighbours), `features.py` (12 types, `FeatureBook`: cache by
  canonical args, mirrored side, `on` higher timeframe mapped to closed candles), `rules.py`
  (`Evaluator`: trigger → confirm window → cancel, entry level), `exits.py` (`walk`: stop / trail
  / target / invalidation / exit rule / time stop), `engine.py` (`StrategyLab`: candidates →
  `simulate`, curves, 2× costs), `templates.py` (6 specs; `ema_cross_angle` = M11 grid),
  `experiment.py` (`Experiment`, `Search` grid / random, `check`, `plan`), `ledger.py`
  (`lab_ledger`, append-only by trigger, per question × data fingerprint), `robustness.py`
  (effective N, DSR, PBO / CSCV, Hansen SPA + stationary bootstrap, plateau, `suite`,
  `verdicts`), `runner.py` (`StrategyRunner` on `OptimizerRunner`; tables `lab_*` via
  `OptStore(prefix="lab")`); API `api/lab_service.py`:
  `/api/v1/lab[/count|/experiments[/{id}[/events|/results|/slice|/robustness|/config/{i}|/export|/pause|…]]]`
- `marketdata/`: `binance.py` (REST klines + `data.binance.vision` zips), `history.py`
- `depth/`: `books.py` (sequence-checked sync: Binance, OKX, Bybit, Coinbase; Delta snapshots),
  `sampler.py`, `recorder.py` (order-book recorder for the heatmap; `live()` = all books added
  up now, pushed on the flow stream as a `book` frame;
  `GREENMTM_DEPTH_RECORD`, `GREENMTM_DEPTH_SYMBOLS`, `GREENMTM_DEPTH_DAYS`)
- `store/sqlite.py`: candles and depth (WAL), default `data/greenmtm.sqlite3`
- `api/`: `app.py` (`/api/v1/{health,patterns,candles,analysis,scanner,depth,orderflow,flow,options,research,forward}`), `service.py`,
  `schemas.py`, `convert.py`, `ts_types.py` (generates `src/api/schema.ts`)
- `feeds/` (M10 multi-venue, collected 24/7 in the API process): `model.py` (one generic structure:
  `Trade`, `Liquidation`, `OpenInterest`, `Funding`; base units, USD notional, ms), `venues.py`
  (Binance spot + perp, OKX, Bybit, Coinbase, Delta: stream URLs, subscriptions, pure parsers),
  `collector.py` (reconnecting sockets, compression off, REST polls, store writer; `ensure(base)`),
  `hub.py` (fan-out to browsers with bounded queues, one-minute buckets, big orders, latency),
  `store.py` (`flow_minutes`, `flow_liqs`); API `api/flow_service.py`: `/api/v1/flow/{symbol}`
  (history) + WebSocket `/api/v1/flow/{symbol}/stream` (push). `GREENMTM_FLOW_RECORD`, `GREENMTM_FLOW_DAYS`
- `options/` (M10 options walls, polled once a minute in the API process): `venues.py` (Deribit
  inverse + USDC, OKX, Bybit, Delta: REST calls + pure parsers → `OptionOi`, base units),
  `collector.py` (all venues at once per coin, `ensure(base)`, stale rows dropped after 10 min),
  `store.py` (`option_walls`: one row per coin, expiry window and poll), `record.py` (OKX 1m →
  5m bars, cached, → `analysis/wall_record.py`); rule in `analysis/options.py`; API `api/options_service.py`: `/api/v1/options/{symbol}?expiry=` and `/options/{symbol}/record`.
  `GREENMTM_OPTIONS_RECORD`, `GREENMTM_OPTIONS_DAYS`
- `orderflow/` (M10): `ticks.py` (aggTrades archive → `DayData`: 1-minute × tick footprint, minute
  OHLC, big-order groups; `.npz` cache in `data/orderflow/`), `footprint.py` (roll-up to time or
  volume bars at any row size; `mirror`), `recorder.py` (live aggTrade recorder for today; minute chunks in `data/trades/`, `holes()`),
  `backfill.py` (today's missing ticks from `fapi/v1/aggTrades`, 1 call/s, into the recorder),
  `gapfill.py` (display-only 1m candles for tick-less hours: Binance klines, else OKX; never analysed)
- `analysis/profile.py` (sessions, value area, nodes, IB, singles, state), `analysis/orderflow.py`
  (imbalances, stacks, absorption, exhaustion, trapped, divergence, failed auction, big trades),
  `analysis/confirmation.py` (four-step model + record); entry `engine.analyze_orderflow`;
  `api/orderflow_service.py` (background day downloads, `pending`, `gap_candles`)
- `cli.py`: `greenmtm serve | backfill | openapi | ts-types | research | forward | optimize`
- `tests/`: invariants (no look-ahead, scale, determinism, mirror), per-clause rules, golden
  snapshot, API

## Browser data flow

```mermaid
flowchart LR
  WS["WebSockets<br/>Binance · OKX · Delta"] --> AD["Adapters"] --> MDS["MarketDataService"]
  MDS --> LIVE["LiveMarketDataService"] --> PT["Dashboard PriceTable"]
  MDS --> OB["OrderBookService"] --> LH["LiquidityHistoryService"]
  MDS --> TR["TradeService"]
  AD --> CS["CandleService"] --> CH["Chart"]
  REST["REST lists"] --> SS["SymbolService"] --> SRCH["SymbolSearch"]
  API["GreenMTM engine :8000"] --> AA["AnalysisApi"] --> CH
```

## Files

**Shell**: `index.html` → `src/main.tsx` → `src/App.tsx` (`TopNav` + routes);
`scripts/start.mjs` (`npm start`: engine + web); `src/styles/tokens.css`, `_page.scss`.
**24/7**: `docker-compose.yml` (engine only, `restart: unless-stopped`, volume `greenmtm-data`) →
`backend/Dockerfile` (non-root, healthcheck); `.env.example` (Telegram settings; `.env` is git-ignored).
**Server**: `deploy/` → `docker-compose.prod.yml` (adds `web`), `web.Dockerfile` (build + Caddy),
`Caddyfile` (HTTPS, password, `/api/v1` proxy, SPA fallback), `oracle-setup.sh`, `env.prod.example`,
`README.md` (Oracle Always Free steps); root `.dockerignore` is for the web image.

**Exchange connectivity**: `websocket/BaseWebSocketClient.ts`; `adapters/{Binance,Okx,DeltaExchange}Adapter.ts`.

**Services** (singletons, `getInstance()` / `resetInstance()`): `MarketDataService` (wires
adapters → stores), `LiveMarketDataService`, `CandleService`, `OrderBookService`,
`LiquidityHistoryService`, `TradeService`, `TickerStatsService`, `LiquidityService` (heatmap
books), `HistoryService` (closed candles: Binance perp → engine archive → OKX perp → OKX spot, with `source`), `AnalysisApi` + `ApiResource` (engine resources),
`MarketOverviewService` (Dashboard market data: tickers, funding, OI, long/short, Fear &
Greed, dominance, liquidations; polls only while subscribed), `FlowService` (Order Flow: every venue's flow for one coin from
the engine: REST history, then its push stream; reloads history on reconnect; hook `useFlow`),
`OptimizerApi` (optimizer resources + actions; hook `useOptimizer`), `LabApi` (Strategy Lab
resources + actions + `watchLab` SSE; hook `useLab`), `SymbolService` (every USDT instrument: Binance spot + perp, OKX spot + swap, Delta perps; each
source fails on its own).

**Hooks** (`custom-hooks/`): `useAnalysisApi` (`useCatalog`, `useAnalysis`, `useScanner`, `useOptions`, `useResearch`, `useForward`), `useMarketOverview`, `useSymbolListings`, `useUniverseCandles`,
`useHistories`, `useLiveCandle`, `useLivePrice`, `useLiveFundingRate`, `useDataFreshness`,
`useTickerStats`, `useConnectionSummary`, `useLiquidity`, `useDepthHistory`, `useFlow`, `useFootprint`,
`useBigTrades`, `useNow`, `useOptimizer`, `useLab` (incl. `useLabStream`).

**Pure utils** (tests in `utils/__tests__/`): `strategySpec` (spec as a sentence, parameter value text, grid size, used params, operands), `optimizer` (axis parsing, grid count / index, neighbours, heatmap slices, colour scales, 3D projection), `robustTests` (walk-forward default cell + verdict, fan bands), `cubeStack` (all-configs cube: sides, nested offsets, grid ↔ config index, shared cube geometry), `setupDesk` (Desk wording: verdicts, evidence rows, pooled rows / sample / state, forward rows / cases / check, levels, flow, walls, data check), `orderflowView` (CVD candles, cluster stats, live bar, replay slice, tape), `orderflowGuide` (plain-English wording, Now summary, gap-candle merge), `orderflowReads` (the seven standard uses as one observation each; wording only), `derivatives` (OI / liquidation per-bar alignment, totals), `optionWalls` (wall snapshots → chart segments, strike ladder), `flowFeed` (engine flow frames → state; all-venue perp / spot CVD per bar, total OI, per-venue last hour), `marketStats`, `marketOverview`, `marketRows`,
`indicators`, `symbolSearch` (query parsing, ranking, filters),
`patternList` (10 newest patterns with 3+ checks, one per row), `patternGeometry`,
`timeframeMapping`, `overlaySettings`, `detectionConfig`, `labelPlacement`, `volumeProfile`,
`depthBook`, `liquidityHeatmap`, `heatmapRender`, `orderFlow`, `footprint`, `indicatorRegistry`,
`chartDisplay`, `softCandles` (3D candle geometry), `candleUtils`, `liveCandle`, `symbolUtils`, `connectionState`, `tickerStats`,
`priceUtils`, `format`, `patternLabels`, `watchlistStorage`.

**UI**: `LabPage/` (`Builder` (rows or JSON, recursive condition editor), `RunPanel` (search-cost meter), `Experiments`, `Verdicts`, `Results` (`Slice` map, `Ranked`), `ConfigPanel` (reuses `OptimizePage/LineChart`)), `OptimizePage/` (`SetupForm`, `Experiments`, `Explorer` → `CubeStack` (every config, canvas) / `Explorer3D` (canvas) / `Heatmap` / rankings, `ConfigDetail` → `MonteCarlo`, `WalkForward`, `LineChart`), `SetupDesk/` (🧭 the one tool: setup, double confirmation, verified record, levels,
flow, options, data check; wording in `utils/setupDesk.ts`), `FlowPanel/` (⚡ Order Flow panel on the Chart page: engine order flow, Tools modal), `OrderFlowPage/` (tool chips + side tabs; `FootprintChart` (price, CVD, all-venue CVD, OI and stats panes), `VenuesPanel/` (every exchange side by side, latency), `OptionsPanel/` (call / put walls, OI by strike, venues), `drawOrderflow` (cells, levels, options walls, signals, big trades, liquidations), `SidePanel` (Book / Tape / Signals / 4/4 tabs, also used by `FlowPanel`; `DomLadder` draws any combined book), `BookShares/` (resting within 1% per exchange), `ReadsPanel/`, `OrderFlowGuide/` ("What is order flow" + pictures), `Guide` (Flow panel cards), `ChartLegend`), `TopNav/`, `DashboardPage/` (+ `MarketOverview/`: strip, `CoinSearch` (opens the
symbol search), `Connections`, `BubbleMap`, `Sentiment`, `MarketMonitor`, `Correlation`,
`Liquidations`, `Regime`, `Movers`, `DataHealth`; `MarketTable/`), `dashboard/` (`PriceTable` → `PriceRow` → `PriceCell`,
`ConnectionStatus`), `ChartPage/` (`PriceChart`, `ChartToolbar`, `DrawingToolbar`,
`DetectionSettings`, `PatternRows`, `WatchlistPanel` (right sidebar), `RangeBar` (date ranges, scale, panels), `LiquidityPanel`, `draw*`, `softCandleSeries` (3D candles custom series), dialogs),
`common-components/` (`SymbolSearch`, `Evidence`, `RealTimeClock`).

**Claude Code** (`.claude/`): `skills/visual-brief` (reply style), `skills/double-confirm`
(reads the engine's `follow` and `verification`), `settings.json` (Graphify hooks).

## Endpoints used

- Binance WS spot `stream.binance.com`, futures `fstream.binance.com/{public,market}/stream`;
  REST `api.binance.com/api/v3/{exchangeInfo,klines,ticker/24hr}`,
  `fapi.binance.com/fapi/v1/{exchangeInfo,klines,ticker/24hr,depth}`
- OKX WS `ws.okx.com/ws/v5/public`; REST `www.okx.com/api/v5/{public/instruments,market/*}`
- Delta India WS `public-socket.india.delta.exchange`, `socket.india.delta.exchange`; REST
  `api.india.delta.exchange/v2/products`
- Engine (Python): Binance `fapi…/klines`, `data.binance.vision`
- Browser → engine SSE: `/api/v1/lab/experiments/{id}/events` (`progress`, `done`)
- Browser → engine: dev proxy `/api/v1/*` → `http://localhost:8000` (`vite.config.ts`)
