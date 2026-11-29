# Graph Report - crypto_dashboard  (2026-11-29)

## Corpus Check
- 209 files · ~111,001 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: .scss 9, (none) 3, .nix 1)

## Summary
- 2004 nodes · 4911 edges · 109 communities (93 shown, 16 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 328 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c6c1f924`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- service.py
- marketData.ts
- test_candlesticks.py
- AnalysisApi.ts
- Series
- series.py
- MarketType
- PatternHit
- PriceChart.tsx
- Candle
- Candle
- app.py
- detectionConfig.ts
- drawPattern.ts
- DepthRecorder
- react
- overlaySettings.ts
- MarketDataService
- Store
- OkxAdapter.ts
- ChartPage.tsx
- indicatorRegistry.ts
- BaseWebSocketClient
- engine.py
- candles
- steps
- package.json
- TickerStatsService.ts
- footprint.ts
- timeframeMapping.ts
- orderFlow.ts
- history.py
- math
- DashboardPage
- schema.ts
- compilerOptions
- test_depth.py
- candlesticks.py
- numpy
- locate
- ChartToolbar.tsx
- LiquidityService.ts
- liquidityHeatmap.ts
- mirror
- recorder.py
- BinanceAdapter
- LiquidityService
- BinanceBookSync
- compilerOptions
- start.mjs
- PatternRows.tsx
- Phase 1 UX: setup scanner and chart workspace
- WatchlistStrip.tsx
- vite-plus
- test_api.py
- CandleInterval
- useDepthHistory.ts
- heatmapRender.ts
- sqlite.py
- LiquidityPanel.tsx
- timeframes.py
- test_sweeps.py
- Architecture
- scripts
- .okx
- LiveMarketDataService
- LocalBook
- product/README.md
- useLiveCandle.ts
- TradeEvent
- CLAUDE.md: start here
- Roadmap: from live dashboard to trade confirmations
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.11-r13`)
- dependencies
- DashboardPage.tsx
- watchlistStorage.ts
- formation_volume
- ts_types.py
- LocalBook
- Project status
- M1 · Market data
- M2 · Data store & history
- M3 · Research & backtest engine
- M8 · Confirmation composer
- Product overview
- Socket
- Tooling: what to use and when
- M4 · Signal engine
- M5 · Forward test (paper ledger)
- M6 · News impact
- M7 · Risk manager
- Project map
- allowScripts
- LiveMarketDataService.ts
- makeStorage
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm

## God Nodes (most connected - your core abstractions)
1. `Series` - 98 edges
2. `Decision log` - 64 edges
3. `ChartPage()` - 52 edges
4. `CandleInterval` - 43 edges
5. `PatternHit` - 42 edges
6. `MarketType` - 40 edges
7. `path()` - 38 edges
8. `BaseWebSocketClient` - 38 edges
9. `ExchangeName` - 36 edges
10. `of()` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Chart patterns (in-house)` --references--> `formation_volume()`  [INFERRED]
  docs/product/patterns.md → backend/src/greenmtm/analysis/checklist.py
- `2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted` --references--> `analyze()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `4. Rebuild order (free, crypto, measured)` --references--> `analyze()`  [INFERRED]
  docs/product/COMPETITORS.md → backend/src/greenmtm/analysis/engine.py
- `2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history` --references--> `HistoryService`  [INFERRED]
  docs/context/DECISIONS.md → src/services/HistoryService.ts
- `Phase 1a · Dashboard + Chart workspace in the browser ✅ (2026-11-01)` --references--> `HistoryService`  [INFERRED]
  docs/context/ROADMAP.md → src/services/HistoryService.ts

## Import Cycles
- None detected.

## Communities (109 total, 16 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (61): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+53 more)

### Community 1 - "path"
Cohesion: 0.08
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (36): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+28 more)

### Community 3 - "service.py"
Cohesion: 0.09
Nodes (26): levels(), occurrence(), _point(), _t(), AnalysisOut, CandlesOut, CatalogOut, CheckOut (+18 more)

### Community 4 - "marketData.ts"
Cohesion: 0.08
Nodes (34): eventemitter3, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg, fromWireSymbol() (+26 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "AnalysisApi.ts"
Cohesion: 0.09
Nodes (26): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query, AnalysisOut (+18 more)

### Community 7 - "Series"
Cohesion: 0.09
Nodes (15): Series, random_walk(), real_eth_4h(), test_bearish_hits_are_the_bullish_rule_on_the_mirrored_series(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire() (+7 more)

### Community 8 - "series.py"
Cohesion: 0.09
Nodes (13): detect_structure(), _order_block(), _track_block(), _is_pivot(), swing_highs(), swing_lows(), _classify(), _classify_parallel() (+5 more)

### Community 9 - "MarketType"
Cohesion: 0.14
Nodes (7): CandleService, LiquidityHistoryService, OrderBookService, candleKey(), ExchangeName, MarketType, tickerStatsKey()

### Community 10 - "PatternHit"
Cohesion: 0.14
Nodes (20): bull_flags(), _bullish(), cups_with_handle(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders(), _not_rising() (+12 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.10
Nodes (28): Props, clearHeatmap(), drawDepthProfile(), drawHeatmap(), C, ChartHandle, histColor(), IndicatorAction (+20 more)

### Community 12 - "Candle"
Cohesion: 0.10
Nodes (9): Candle, to_exchange_symbol(), BinanceKlines, _client(), _row(), SourceUnavailable, FakeSource, test_rest_and_archive_rows_parse_taker_buy() (+1 more)

### Community 13 - "Candle"
Cohesion: 0.11
Nodes (22): EMPTY, LOADING, TfHistory, useHistories(), NO_CANDLES, UniverseCandles, useUniverseCandles(), BACKEND_TFS (+14 more)

### Community 14 - "app.py"
Cohesion: 0.12
Nodes (16): create_app(), analysis(), candles(), depth_history(), health(), scanner(), _symbol(), _tf() (+8 more)

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (26): PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS, PatternList() (+18 more)

### Community 16 - "drawPattern.ts"
Cohesion: 0.11
Nodes (24): Align, drawPattern(), label(), LabelLayer, labelLayer(), pillRect(), softPill(), XFn (+16 more)

### Community 17 - "DepthRecorder"
Cohesion: 0.14
Nodes (9): DepthRecorder, resnapshot(), session(), session(), session(), Feed, _json(), SymbolBooks (+1 more)

### Community 18 - "react"
Cohesion: 0.13
Nodes (19): Files, react, formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, PriceRow() (+11 more)

### Community 19 - "overlaySettings.ts"
Cohesion: 0.12
Nodes (23): FILTERS, Flag, SHOW, FairValueGap, OrderBlock, Zone, Band, dedupe() (+15 more)

### Community 20 - "MarketDataService"
Cohesion: 0.10
Nodes (4): DeltaExchangeAdapter, normalizeDeltaSymbol(), MarketDataService, onStatus()

### Community 21 - "Store"
Cohesion: 0.13
Nodes (5): _migrate(), Store, test_store_keeps_only_the_retention_window(), test_old_store_gains_the_column_and_refetches_candles(), test_store_round_trips_known_and_unknown_taker_buy()

### Community 22 - "OkxAdapter.ts"
Cohesion: 0.15
Nodes (16): OkxMessage, OkxTickerRow, CandleListener, CANDLE_INTERVALS, CandleData, CanonicalSymbol, MAX_CANDLE_BUFFER, mergeCandle() (+8 more)

### Community 23 - "ChartPage.tsx"
Cohesion: 0.13
Nodes (18): ChartPage(), addIndicator(), onIndicator(), setConfig(), setIndicators(), setOverlays(), setPrefs(), foundId() (+10 more)

### Community 24 - "indicatorRegistry.ts"
Cohesion: 0.12
Nodes (17): CATEGORIES, IndicatorsDialog(), IndicatorSettings(), reset(), Modal(), clampInput(), computeInstance(), DEFAULT_INDICATORS (+9 more)

### Community 25 - "BaseWebSocketClient"
Cohesion: 0.15
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 26 - "engine.py"
Cohesion: 0.17
Nodes (15): detect_chart_patterns(), checker(), check(), Checklist, Analysis, analyze(), detect_levels(), detect_patterns() (+7 more)

### Community 27 - "candles"
Cohesion: 0.15
Nodes (14): Zone, _body(), detect_zones(), _is_base(), _range(), _track(), candles(), chop() (+6 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.11
Nodes (22): devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, vite-plus@1.3.0 (+14 more)

### Community 30 - "TickerStatsService.ts"
Cohesion: 0.15
Nodes (18): drawBigTrades(), Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, toWireSymbol(), TickerStats, bubbleRadius() (+10 more)

### Community 31 - "footprint.ts"
Cohesion: 0.16
Nodes (16): drawFootprint(), Footprint, NONE, raw, useFootprint(), autoStep(), barOpen(), compactVolume() (+8 more)

### Community 32 - "timeframeMapping.ts"
Cohesion: 0.15
Nodes (17): CheckOut, Direction, PatternId, barAt(), LevelLayer, logicalAt(), Span, spanOf() (+9 more)

### Community 33 - "orderFlow.ts"
Cohesion: 0.15
Nodes (11): BigTrades, NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions, candleDelta() (+3 more)

### Community 34 - "history.py"
Cohesion: 0.14
Nodes (5): coverage(), Coverage, History, _month_starts(), _ms()

### Community 35 - "math"
Cohesion: 0.20
Nodes (10): _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket(), book() (+2 more)

### Community 36 - "DashboardPage"
Cohesion: 0.16
Nodes (9): react-router-dom, App(), ChartPage, RealTimeClock(), DashboardPage(), LINKS, TopNav(), useConnectionSummary() (+1 more)

### Community 37 - "schema.ts"
Cohesion: 0.12
Nodes (18): CandlesOut, CoverageOut, DepthColumnOut, DepthFeedOut, FvgOut, HealthOut, LineOut, OccurrenceOut (+10 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "test_depth.py"
Cohesion: 0.16
Nodes (9): diff(), fake_connect(), fake_fetch(), FakeSocket, test_delta_snapshot_in_base_units(), test_nice_step_and_stable_bucket(), test_okx_sync_checks_sequence_and_multiplies_contracts(), test_recorder_adds_up_all_three_exchanges() (+1 more)

### Community 40 - "candlesticks.py"
Cohesion: 0.15
Nodes (9): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+1 more)

### Community 41 - "numpy"
Cohesion: 0.22
Nodes (8): Check, _Side, ema(), rolling_vwap(), rsi(), sma(), supertrend(), test_supertrend_flips_with_the_trend_and_vwap_weights_volume()

### Community 42 - "locate"
Cohesion: 0.21
Nodes (11): _intact(), locate(), block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time(), test_zone_broken_before_confirmation_does_not_count() (+3 more)

### Community 43 - "ChartToolbar.tsx"
Cohesion: 0.18
Nodes (15): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), usePopover(), useNow(), CHART_PREFS_STORAGE_KEY, CHART_TYPES (+7 more)

### Community 44 - "LiquidityService.ts"
Cohesion: 0.16
Nodes (15): DepthExchange, FeedState, FetchJson, SAMPLE_MS, BinanceDiff, Level, OkxBookMsg, parseBinanceDiff() (+7 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.21
Nodes (17): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), columnsToSamples(), HEAT_WINDOW, liquidityPools() (+9 more)

### Community 46 - "mirror"
Cohesion: 0.29
Nodes (14): mirror(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror(), test_expanding_atr_passes_and_quiet_atr_fails(), test_no_look_ahead() (+6 more)

### Community 47 - "recorder.py"
Cohesion: 0.20
Nodes (9): BinanceDiff, _num(), OkxBookMsg, parse_binance_diff(), parse_delta_l2(), parse_levels(), parse_okx_book(), parse_okx_full_book() (+1 more)

### Community 48 - "BinanceAdapter"
Cohesion: 0.21
Nodes (6): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), buildSnapshot(), nextRequestId(), toWireSymbol()

### Community 50 - "BinanceBookSync"
Cohesion: 0.20
Nodes (4): BinanceBookSync, OkxBookSync, test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure()

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "PatternRows.tsx"
Cohesion: 0.18
Nodes (13): CheckTags(), PatternRows(), Props, TAG, whenText(), TF_COLOR, TfBadge(), SetupCheck (+5 more)

### Community 54 - "Phase 1 UX: setup scanner and chart workspace"
Cohesion: 0.12
Nodes (13): Acceptance criteria, M9 · Dashboard UI, Phase 1 UX, Rules, Screens, Acceptance criteria (real implementation), Detection scope for Phase 1, Honesty rules for pattern statistics (+5 more)

### Community 55 - "WatchlistStrip.tsx"
Cohesion: 0.20
Nodes (12): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, DrawingToolbar(), TOOLS, Icon(), P, Chip(), dayChange() (+4 more)

### Community 56 - "vite-plus"
Cohesion: 0.12
Nodes (4): vite-plus, candles, BaseWSOptions, Listener

### Community 57 - "test_api.py"
Cohesion: 0.21
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 58 - "CandleInterval"
Cohesion: 0.23
Nodes (5): fetchOkxCandlePage(), OkxAdapter, toOkxBar(), CandleSources, CandleInterval

### Community 59 - "useDepthHistory.ts"
Cohesion: 0.15
Nodes (12): DepthOut, DEPTH_HISTORY_MINUTES, DepthHistory, IDLE, LOADING, useDepthHistory(), IDLE, useLiquidity() (+4 more)

### Community 60 - "heatmapRender.ts"
Cohesion: 0.21
Nodes (8): CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, rasterizeHeatmap(), sampleEnd(), STOPS

### Community 61 - "sqlite.py"
Cohesion: 0.18
Nodes (3): PatternSpec, snapshot(), test_matches_golden_snapshot()

### Community 62 - "LiquidityPanel.tsx"
Cohesion: 0.25
Nodes (10): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+2 more)

### Community 63 - "timeframes.py"
Cohesion: 0.23
Nodes (4): main(), next_close(), parse_timeframe(), Settings

### Community 64 - "test_sweeps.py"
Cohesion: 0.32
Nodes (9): rows_of(), sweeps(), test_a_low_already_taken_cannot_be_swept_again(), test_a_one_tick_poke_is_not_enough(), test_a_wick_through_the_low_closing_back_above_is_a_sweep(), test_bearish_sweep_is_the_mirror(), test_closing_below_the_low_is_a_break_not_a_sweep(), test_only_an_obvious_low_counts() (+1 more)

### Community 65 - "Architecture"
Cohesion: 0.15
Nodes (12): 1 · System at a glance, 2 · Inside the backend, 3 · Folder structure (target), 4 · Packages, 5 · Tools, 6 · Migration path from today, 7 · Scaling path (only when measured), Architecture (+4 more)

### Community 66 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 69 - "LocalBook"
Cohesion: 0.29
Nodes (4): Feed, BinanceBookSync, LocalBook, book()

### Community 70 - "product/README.md"
Cohesion: 0.22
Nodes (5): Mind map, Attribution, GreenMTM, Project context, Quick start

### Community 71 - "useLiveCandle.ts"
Cohesion: 0.29
Nodes (6): LiveCandle, NONE, useLiveCandle(), LIVE_STALE_MS, LiveSource, pickLive()

### Community 72 - "TradeEvent"
Cohesion: 0.33
Nodes (4): MAX_TRADES_PER_KEY, TradeBucket, TradeService, TradeEvent

### Community 73 - "CLAUDE.md: start here"
Cohesion: 0.20
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 74 - "Roadmap: from live dashboard to trade confirmations"
Cohesion: 0.20
Nodes (10): Parking lot (ideas, not scheduled), Phase 0 · Stabilise the browser app (current), Phase 1 · Backend + history (M1, M2), Phase 1a · Dashboard + Chart workspace in the browser ✅ (2026-11-01), Phase 2 · Research + backtest (M3), Phase 3 · Signal engine (M4) + UI, Phase 4 · Forward test (M5), Phase 5 · News impact (M6), can run in parallel after P1 (+2 more)

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.11-r13`)"
Cohesion: 0.20
Nodes (9): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Order-book liquidity (browser, observation only), Pattern, zone and order-block rules (rule set `2026.11-r13`) (+1 more)

### Community 77 - "dependencies"
Cohesion: 0.20
Nodes (10): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.12.0, indicatorts (+2 more)

### Community 78 - "DashboardPage.tsx"
Cohesion: 0.22
Nodes (5): ConnectionStatus(), ConnectionStatusProps, LABELS, EXCHANGES, TYPES

### Community 79 - "watchlistStorage.ts"
Cohesion: 0.40
Nodes (8): toggleWatch(), researchUniverse(), DEFAULT_WATCHLIST, loadWatchlist(), parseWatchlist(), readStoredWatchlist(), saveWatchlist(), WATCHLIST_STORAGE_KEY

### Community 81 - "ts_types.py"
Cohesion: 0.36
Nodes (5): generate(), _literal(), _one_tuple(), _ts(), _wrap()

### Community 82 - "LocalBook"
Cohesion: 0.36
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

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

### Community 95 - "Project map"
Cohesion: 0.40
Nodes (4): Browser data flow, Endpoints used, Pages, Project map

### Community 96 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 97 - "LiveMarketDataService.ts"
Cohesion: 0.50
Nodes (3): FundingRateSnapshot, Listener, PriceKey

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 709 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `engine.py` to `Decision log`, `service.py`, `Series`, `CLAUDE.md: start here`, `locate`, `PatternHit`, `1. Who sells what`, `mirror`, `formation_volume`, `sqlite.py`?**
  _High betweenness centrality (0.332) - this node is a cross-community bridge._
- **Are the 68 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 68 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.03278688524590164 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `marketData.ts`, `CLAUDE.md: start here`, `LiquidityService.ts`, `BinanceAdapter`, `LiquidityService`, `MarketDataService`, `OkxAdapter.ts`, `vite-plus`, `CandleInterval`?**
  _High betweenness centrality (0.251) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.0777323202805377 - nodes in this community are weakly interconnected._