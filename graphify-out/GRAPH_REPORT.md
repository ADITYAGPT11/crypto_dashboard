# Graph Report - crypto_dashboard  (2026-11-29)

## Corpus Check
- 254 files · ~150,433 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: .scss 12, (none) 3, .nix 1)

## Summary
- 2522 nodes · 6466 edges · 122 communities (105 shown, 17 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 423 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f3031dc5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- app.py
- MarketDataService.ts
- test_candlesticks.py
- Files
- Series
- OkxAdapter
- MarketType
- PatternHit
- PriceChart.tsx
- Candle
- Candle
- config.py
- detectionConfig.ts
- drawPattern.ts
- DepthRecorder
- PriceCell.tsx
- overlaySettings.ts
- DayData
- Store
- marketData.ts
- ChartPage.tsx
- indicatorRegistry.ts
- MarketOverviewService.ts
- engine.py
- candles
- steps
- devDependencies
- profile.py
- footprint.ts
- CandleService
- orderFlow.ts
- history.py
- math
- DashboardPage
- OkxAdapter.ts
- compilerOptions
- depth/recorder.py
- atr
- MarketOverview.tsx
- types.py
- ChartToolbar.tsx
- LiquidityService.ts
- liquidityHeatmap.ts
- confirmation.py
- books.py
- BinanceAdapter
- LiquidityService
- OkxBookSync
- compilerOptions
- start.mjs
- PatternRows.tsx
- Phase 1 UX: setup scanner and chart workspace
- candlesticks.py
- useDepthHistory.ts
- test_api.py
- numpy
- LiquidityService.ts
- heatmapRender.ts
- schema.ts
- LiquidityPanel.tsx
- orderflow_service.py
- Trades
- BaseWebSocketClient
- scripts
- marketStats.ts
- MarketOverviewService
- LocalBook
- product/README.md
- Sentiment.tsx
- test_orderflow.py
- CLAUDE.md: start here
- Roadmap: from live dashboard to trade confirmations
- 1. Who sells what
- analyze
- dependencies
- react
- useUniverseCandles.ts
- timeframeMapping.ts
- BinanceAdapter.ts
- indicators.ts
- Project status
- M1 · Market data
- M2 · Data store & history
- M3 · Research & backtest engine
- M8 · Confirmation composer
- Product overview
- test_sweeps.py
- Tooling: what to use and when
- M4 · Signal engine
- M5 · Forward test (paper ledger)
- M6 · News impact
- M7 · Risk manager
- TradeRecorder
- allowScripts
- parse_delta_l2
- package.json
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- LocalBook
- LiquidityHistoryService
- M10 · Order flow & volume (ATAS-grade, crypto)
- DashboardPage.tsx
- @vitejs/plugin-react
- Project map
- BinanceBookSync
- DeltaExchangeAdapter
- BubbleMap.tsx
- useMarketOverview.ts
- utils/format.ts
- Props

## God Nodes (most connected - your core abstractions)
1. `Series` - 97 edges
2. `Decision log` - 68 edges
3. `ChartPage()` - 56 edges
4. `CandleInterval` - 45 edges
5. `react` - 43 edges
6. `BaseWebSocketClient` - 41 edges
7. `PatternHit` - 41 edges
8. `Candle` - 40 edges
9. `MarketType` - 40 edges
10. `path()` - 38 edges

## Surprising Connections (you probably didn't know these)
- `4. Rebuild order (free, crypto, measured)` --references--> `analyze()`  [INFERRED]
  docs/product/COMPETITORS.md → backend/src/greenmtm/analysis/engine.py
- `5 · Build plan (each phase shippable on its own)` --references--> `analyze()`  [INFERRED]
  docs/product/modules/M10-order-flow.md → backend/src/greenmtm/analysis/engine.py
- `2026-11-29 · Order flow (M10): own page, engine-side ticks, measured model` --references--> `analyze_orderflow()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts` --references--> `OrderBookService`  [INFERRED]
  docs/context/DECISIONS.md → src/services/OrderBookService.ts
- `2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST` --references--> `farBook()`  [INFERRED]
  docs/context/DECISIONS.md → src/utils/depthBook.ts

## Import Cycles
- None detected.

## Communities (122 total, 17 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (63): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+55 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (28): mirror(), path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom (+20 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (35): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+27 more)

### Community 3 - "app.py"
Cohesion: 0.08
Nodes (28): PatternSpec, create_app(), analysis(), candles(), depth_history(), health(), orderflow_route(), scanner() (+20 more)

### Community 4 - "MarketDataService.ts"
Cohesion: 0.11
Nodes (14): DeltaFundingRateMessage, DeltaSubscribeMsg, DeltaTradeMessage, ConnectionStatusProps, LABELS, DOT, EXCHANGES, ConnectionStatus (+6 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "Files"
Cohesion: 0.12
Nodes (24): Files, AnalysisOut, ScannerOut, IDLE, orderflowKey(), useAnalysis(), useCatalog(), useOrderflow() (+16 more)

### Community 7 - "Series"
Cohesion: 0.09
Nodes (16): detect_patterns(), Series, random_walk(), real_eth_4h(), test_bearish_hits_are_the_bullish_rule_on_the_mirrored_series(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones() (+8 more)

### Community 9 - "MarketType"
Cohesion: 0.13
Nodes (15): OrderBookService, Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol(), MAX_TRADES_PER_KEY (+7 more)

### Community 10 - "PatternHit"
Cohesion: 0.09
Nodes (30): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+22 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.10
Nodes (27): clearHeatmap(), drawDepthProfile(), drawHeatmap(), labelLayer(), C, fixed(), histColor(), Layers (+19 more)

### Community 12 - "Candle"
Cohesion: 0.10
Nodes (9): Candle, to_exchange_symbol(), BinanceKlines, _client(), _row(), SourceUnavailable, _ms(), BinanceTickArchive (+1 more)

### Community 13 - "Candle"
Cohesion: 0.12
Nodes (13): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, CandlesOut, BACKEND_TFS, BinanceKlineRow, DEFAULT_FALLBACKS, Fallback, Fetcher, HistoryService (+5 more)

### Community 14 - "config.py"
Cohesion: 0.14
Nodes (9): generate(), _literal(), _one_tuple(), _ts(), _wrap(), is_canonical(), _depth_symbols(), _universe() (+1 more)

### Community 15 - "detectionConfig.ts"
Cohesion: 0.12
Nodes (29): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+21 more)

### Community 16 - "drawPattern.ts"
Cohesion: 0.10
Nodes (26): CheckOut, Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn (+18 more)

### Community 17 - "DepthRecorder"
Cohesion: 0.24
Nodes (3): DepthRecorder, Feed, SymbolBooks

### Community 18 - "PriceCell.tsx"
Cohesion: 0.05
Nodes (42): 1 · System at a glance, 2 · Inside the backend, 3 · Folder structure (target), 4 · Packages, 5 · Tools, 6 · Migration path from today, 7 · Scaling path (only when measured), Architecture (+34 more)

### Community 19 - "overlaySettings.ts"
Cohesion: 0.09
Nodes (29): FvgOut, OrderBlockOut, ZoneOut, FILTERS, Flag, SHOW, FairValueGap, OrderBlock (+21 more)

### Community 20 - "DayData"
Cohesion: 0.11
Nodes (9): build_day(), DayCache, DayData, load_day(), save_day(), TickSource, ddays(), fp5() (+1 more)

### Community 21 - "Store"
Cohesion: 0.12
Nodes (8): Column, _migrate(), Store, test_store_keeps_only_the_retention_window(), test_old_store_gains_the_column_and_refetches_candles(), test_rest_and_archive_rows_parse_taker_buy(), test_short_row_has_unknown_taker_buy(), test_store_round_trips_known_and_unknown_taker_buy()

### Community 22 - "marketData.ts"
Cohesion: 0.14
Nodes (18): EMPTY, LOADING, TfHistory, LiveCandle, NONE, CandleListener, History, HistorySource (+10 more)

### Community 23 - "ChartPage.tsx"
Cohesion: 0.11
Nodes (16): ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays(), setViewTf() (+8 more)

### Community 24 - "indicatorRegistry.ts"
Cohesion: 0.10
Nodes (22): DrawingToolbar(), TOOLS, Icon(), P, CATEGORIES, IndicatorsDialog(), IndicatorSettings(), reset() (+14 more)

### Community 25 - "MarketOverviewService.ts"
Cohesion: 0.19
Nodes (21): EVERY, Fetcher, MarketOverview, Source, SourceKey, SourceState, FearGreed, FuturesTicker (+13 more)

### Community 26 - "engine.py"
Cohesion: 0.14
Nodes (19): analyze_orderflow(), OrderflowAnalysis, big_trades(), BigTrade, _bull(), cell_floors(), describe(), detect() (+11 more)

### Community 27 - "candles"
Cohesion: 0.09
Nodes (22): detect_levels(), detect_fvgs(), detect_structure(), _order_block(), _track_block(), FairValueGap, Levels, OrderBlock (+14 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "devDependencies"
Cohesion: 0.17
Nodes (12): devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, vite-plus@1.3.0, sass-embedded (+4 more)

### Community 30 - "profile.py"
Cohesion: 0.11
Nodes (14): accepted_beyond(), classify(), composite(), developing_state(), nodes(), Profile, profile_of(), session_infos() (+6 more)

### Community 31 - "footprint.ts"
Cohesion: 0.17
Nodes (15): drawFootprint(), Footprint, NONE, raw, useFootprint(), autoStep(), barOpen(), compactVolume() (+7 more)

### Community 32 - "CandleService"
Cohesion: 0.31
Nodes (3): CandleService, CandleInterval, candleKey()

### Community 33 - "orderFlow.ts"
Cohesion: 0.14
Nodes (14): drawBigTrades(), BigTrades, NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions (+6 more)

### Community 34 - "history.py"
Cohesion: 0.13
Nodes (6): coverage(), main(), Settings, Coverage, History, _month_starts()

### Community 35 - "math"
Cohesion: 0.20
Nodes (8): _add(), bucket_for_books(), mid_of(), MinuteSampler, nice_step(), stable_bucket(), test_nice_step_and_stable_bucket(), test_no_column_without_books()

### Community 36 - "DashboardPage"
Cohesion: 0.29
Nodes (5): react-router-dom, App(), ChartPage, OrderFlowPage, container

### Community 37 - "OkxAdapter.ts"
Cohesion: 0.11
Nodes (12): fetchOkxCandlePage(), fetchOkxHistory(), OkxAdapter, OkxMessage, OkxTickerRow, toOkxBar(), normalizeHistory(), toCandle() (+4 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "depth/recorder.py"
Cohesion: 0.06
Nodes (13): _default_connect(), _Resync, Socket, _default_connect(), Socket, fake_connect(), fake_fetch(), FakeSocket (+5 more)

### Community 40 - "atr"
Cohesion: 0.11
Nodes (24): Check, checker(), check(), Checklist, _Side, atr(), ema(), rolling_vwap() (+16 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.16
Nodes (24): CoinSearch(), Connections(), Correlation(), DataHealth(), DOT, ago(), clock(), signed() (+16 more)

### Community 42 - "types.py"
Cohesion: 0.19
Nodes (12): _intact(), locate(), Zone, block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time() (+4 more)

### Community 43 - "ChartToolbar.tsx"
Cohesion: 0.13
Nodes (25): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Props, RangeBar() (+17 more)

### Community 44 - "LiquidityService.ts"
Cohesion: 0.20
Nodes (12): pollDeep(), BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels() (+4 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.21
Nodes (16): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, liquidityPools(), mergeSamples() (+8 more)

### Community 46 - "confirmation.py"
Cohesion: 0.14
Nodes (16): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), Record (+8 more)

### Community 47 - "books.py"
Cohesion: 0.30
Nodes (9): BinanceDiff, _num(), OkxBookMsg, parse_binance_diff(), parse_levels(), parse_okx_book(), parse_okx_full_book(), resnapshot() (+1 more)

### Community 48 - "BinanceAdapter"
Cohesion: 0.23
Nodes (6): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), nextRequestId(), toWireSymbol(), CandleSources

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "PatternRows.tsx"
Cohesion: 0.17
Nodes (15): OccurrenceOut, CheckTags(), Found, PatternRows(), Props, TAG, whenText(), ChartHandle (+7 more)

### Community 54 - "Phase 1 UX: setup scanner and chart workspace"
Cohesion: 0.12
Nodes (13): Acceptance criteria, M9 · Dashboard UI, Phase 1 UX, Rules, Screens, Acceptance criteria (real implementation), Detection scope for Phase 1, Honesty rules for pattern statistics (+5 more)

### Community 55 - "candlesticks.py"
Cohesion: 0.16
Nodes (9): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+1 more)

### Community 56 - "useDepthHistory.ts"
Cohesion: 0.15
Nodes (13): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query, DepthOut (+5 more)

### Community 57 - "test_api.py"
Cohesion: 0.12
Nodes (9): client(), FakeSource, settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input() (+1 more)

### Community 58 - "numpy"
Cohesion: 0.11
Nodes (11): auto_bar_volume(), auto_mult(), build(), nice_step(), group_trades(), infer_tick(), test_bars_keep_volume_and_rows_inside_the_range(), test_model_checks_run_in_order_and_record_is_honest() (+3 more)

### Community 59 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 60 - "heatmapRender.ts"
Cohesion: 0.18
Nodes (11): DepthHistory, CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap() (+3 more)

### Community 61 - "schema.ts"
Cohesion: 0.06
Nodes (75): BigTradeOut, ConfirmationOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowSignalOut, FpBarOut, HealthOut (+67 more)

### Community 62 - "LiquidityPanel.tsx"
Cohesion: 0.27
Nodes (9): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+1 more)

### Community 63 - "orderflow_service.py"
Cohesion: 0.11
Nodes (27): Occurrence, levels(), occurrence(), _point(), _t(), OrderflowService, _r(), _rec() (+19 more)

### Community 64 - "Trades"
Cohesion: 0.16
Nodes (5): DayBuffer, Trades, FakeTicks, test_orderflow_endpoint(), test_orderflow_rejects_bad_bars()

### Community 65 - "BaseWebSocketClient"
Cohesion: 0.16
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 66 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 67 - "marketStats.ts"
Cohesion: 0.15
Nodes (22): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+14 more)

### Community 68 - "MarketOverviewService"
Cohesion: 0.17
Nodes (4): MarketOverviewService, setState(), per(), source()

### Community 69 - "LocalBook"
Cohesion: 0.20
Nodes (5): Feed, BinanceBookSync, LocalBook, OkxBookSync, book()

### Community 70 - "product/README.md"
Cohesion: 0.22
Nodes (5): Mind map, Attribution, GreenMTM, Project context, Quick start

### Community 71 - "Sentiment.tsx"
Cohesion: 0.48
Nodes (6): ARC, fgTone(), Gauge(), point(), Sentiment(), meanOf()

### Community 72 - "test_orderflow.py"
Cohesion: 0.14
Nodes (12): imbalances(), _bar(), _key(), synthetic_trades(), test_absorption_on_a_crafted_low(), test_day_keeps_every_unit_of_volume(), test_deterministic(), test_diagonal_imbalance_and_stacks() (+4 more)

### Community 73 - "CLAUDE.md: start here"
Cohesion: 0.20
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 74 - "Roadmap: from live dashboard to trade confirmations"
Cohesion: 0.20
Nodes (10): Parking lot (ideas, not scheduled), Phase 0 · Stabilise the browser app (current), Phase 1 · Backend + history (M1, M2), Phase 1a · Dashboard + Chart workspace in the browser ✅ (2026-11-01), Phase 2 · Research + backtest (M3), Phase 3 · Signal engine (M4) + UI, Phase 4 · Forward test (M5), Phase 5 · News impact (M6), can run in parallel after P1 (+2 more)

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "analyze"
Cohesion: 0.11
Nodes (15): formation_volume(), Analysis, analyze(), TestFormationVolume, 2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted, Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden) (+7 more)

### Community 77 - "dependencies"
Cohesion: 0.15
Nodes (13): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, lightweight-charts-drawing@0.6.3, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.12.0 (+5 more)

### Community 78 - "react"
Cohesion: 0.11
Nodes (12): react, ConnectionStatus(), PriceRow(), Props, PriceTable(), PriceTableProps, EXCHANGES, MarketTable() (+4 more)

### Community 79 - "useUniverseCandles.ts"
Cohesion: 0.22
Nodes (10): NO_CANDLES, researchUniverse(), UniverseCandles, makeStorage(), DEFAULT_WATCHLIST, loadWatchlist(), parseWatchlist(), readStoredWatchlist() (+2 more)

### Community 80 - "timeframeMapping.ts"
Cohesion: 0.18
Nodes (14): INTERVAL_TO_MS, barAt(), LevelLayer, logicalAt(), Span, spanOf(), TF_MS, toViewLevels() (+6 more)

### Community 81 - "BinanceAdapter.ts"
Cohesion: 0.13
Nodes (13): BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, buildSnapshot(), CombinedStreamMsg, fromWireSymbol() (+5 more)

### Community 82 - "indicators.ts"
Cohesion: 0.20
Nodes (18): vite-plus, aligned(), atr(), bollingerBands(), BollingerPoint, CandleLike, ema(), emaSeries() (+10 more)

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-11-29), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

### Community 84 - "M1 · Market data"
Cohesion: 0.29
Nodes (6): Acceptance criteria, Flow, M1 · Market data, Normalised events, Open questions, Responsibilities

### Community 85 - "M2 · Data store & history"
Cohesion: 0.29
Nodes (6): Acceptance criteria, Core tables (all QuestDB), Flow, M2 · Data store & history, Responsibilities, Storage choice

### Community 86 - "M3 · Research & backtest engine"
Cohesion: 0.29
Nodes (6): Acceptance criteria, M3 · Research & backtest engine, Research pipeline, Responsibilities, Strategy report contents, The gate (initial thresholds, tune later)

### Community 87 - "M8 · Confirmation composer"
Cohesion: 0.29
Nodes (6): Acceptance criteria, Calibrated confidence, Confirmation card, Flow, M8 · Confirmation composer, Responsibilities

### Community 88 - "Product overview"
Cohesion: 0.29
Nodes (7): Glossary, Life of a confirmation, Modules, Product overview, Product principles, Target architecture, What we're building

### Community 89 - "test_sweeps.py"
Cohesion: 0.27
Nodes (10): detect_sweeps(), rows_of(), sweeps(), test_a_low_already_taken_cannot_be_swept_again(), test_a_one_tick_poke_is_not_enough(), test_a_wick_through_the_low_closing_back_above_is_a_sweep(), test_bearish_sweep_is_the_mirror(), test_closing_below_the_low_is_a_break_not_a_sweep() (+2 more)

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.33
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 91 - "M4 · Signal engine"
Cohesion: 0.33
Nodes (5): Acceptance criteria, Flow, M4 · Signal engine, Responsibilities, Starter strategy candidates (each must pass M3 first)

### Community 92 - "M5 · Forward test (paper ledger)"
Cohesion: 0.33
Nodes (5): Acceptance criteria, Flow, M5 · Forward test (paper ledger), Promotion rule, Responsibilities

### Community 93 - "M6 · News impact"
Cohesion: 0.33
Nodes (5): Acceptance criteria, Flow, M6 · News impact, Open questions, Responsibilities

### Community 94 - "M7 · Risk manager"
Cohesion: 0.33
Nodes (5): Acceptance criteria, Default limits (configurable), Flow, M7 · Risk manager, Responsibilities

### Community 96 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 97 - "parse_delta_l2"
Cohesion: 0.18
Nodes (5): parse_delta_l2(), session(), session(), _json(), test_delta_snapshot_in_base_units()

### Community 98 - "package.json"
Cohesion: 0.22
Nodes (8): @types/react@^19.1.10, name, overrides, vite, private, type, version, @types/react

### Community 109 - "LocalBook"
Cohesion: 0.33
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 110 - "LiquidityHistoryService"
Cohesion: 0.11
Nodes (12): LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityHistoryService, LiquidityLevel, MAX_LIQUIDITY_FRAMES, Bbo, BboListener, Bucket (+4 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.22
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "DashboardPage.tsx"
Cohesion: 0.13
Nodes (14): dayChange(), Row(), WatchlistPanel(), Band(), CHECK_SHORT, DashboardPage(), INTERVAL, Spark() (+6 more)

### Community 114 - "Project map"
Cohesion: 0.33
Nodes (5): Browser data flow, Endpoints used, GreenMTM engine (`backend/src/greenmtm/`, Python), Pages, Project map

### Community 115 - "BinanceBookSync"
Cohesion: 0.33
Nodes (4): BinanceBookSync, diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure()

### Community 117 - "BubbleMap.tsx"
Cohesion: 0.40
Nodes (4): BubbleMap(), Period, CoinRow, layoutBubbles()

### Community 118 - "useMarketOverview.ts"
Cohesion: 0.70
Nodes (3): getSnapshot(), subscribe(), useMarketOverview()

### Community 119 - "utils/format.ts"
Cohesion: 0.60
Nodes (3): monthDay(), MONTHS, shortDate()

### Community 120 - "Props"
Cohesion: 0.50
Nodes (4): IndicatorSeries, Props, IndicatorInstance, ViewLevel

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 858 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `analyze` to `path`, `app.py`, `Series`, `atr`, `depth/recorder.py`, `types.py`, `PatternHit`, `CLAUDE.md: start here`, `1. Who sells what`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `Project map`, `engine.py`, `candles`, `orderflow_service.py`?**
  _High betweenness centrality (0.327) - this node is a cross-community bridge._
- **Are the 64 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 64 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.031746031746031744 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `MarketDataService.ts`, `OkxAdapter.ts`, `MarketOverviewService`, `OkxAdapter`, `CLAUDE.md: start here`, `BinanceAdapter`, `BinanceAdapter.ts`, `LiquidityService`, `DeltaExchangeAdapter`, `MarketOverviewService.ts`, `LiquidityService.ts`?**
  _High betweenness centrality (0.259) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.06680080482897384 - nodes in this community are weakly interconnected._