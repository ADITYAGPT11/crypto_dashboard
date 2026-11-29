# Graph Report - crypto_dashboard  (2026-11-29)

## Corpus Check
- 235 files · ~123,432 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: .scss 11, (none) 3, .nix 1)

## Summary
- 2167 nodes · 5429 edges · 114 communities (99 shown, 15 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 342 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8eac219d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- app.py
- marketData.ts
- test_candlesticks.py
- Files
- Series
- series.py
- MarketType
- PatternHit
- PriceChart.tsx
- Candle
- Candle
- config.py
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
- devDependencies
- TickerStatsService.ts
- footprint.ts
- timeframeMapping.ts
- orderFlow.ts
- history.py
- math
- DashboardPage
- MarketOverviewService.ts
- compilerOptions
- test_depth.py
- numpy
- MarketOverview.tsx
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
- DeltaExchangeAdapter.ts
- test_api.py
- CandleInterval
- useDepthHistory.ts
- heatmapRender.ts
- series.py
- LiquidityPanel.tsx
- convert.py
- Series
- Architecture
- scripts
- marketStats.ts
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
- react
- DashboardPage.tsx
- formation_volume
- ts_types.py
- indicators.ts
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
- Sentiment.tsx
- allowScripts
- client.ts
- package.json
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- ApiResource
- LiquidityHistoryService
- Regime.tsx
- vite-plus
- @vitejs/plugin-react

## God Nodes (most connected - your core abstractions)
1. `Series` - 98 edges
2. `Decision log` - 65 edges
3. `ChartPage()` - 52 edges
4. `CandleInterval` - 43 edges
5. `PatternHit` - 42 edges
6. `BaseWebSocketClient` - 41 edges
7. `MarketType` - 40 edges
8. `react` - 40 edges
9. `Candle` - 39 edges
10. `path()` - 38 edges

## Surprising Connections (you probably didn't know these)
- `2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts` --references--> `OrderBookService`  [INFERRED]
  docs/context/DECISIONS.md → src/services/OrderBookService.ts
- `2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted` --references--> `analyze()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST` --references--> `farBook()`  [INFERRED]
  docs/context/DECISIONS.md → src/utils/depthBook.ts
- `Frontend (TypeScript), already: React 19, Vite+, react-router, eventemitter3, SCSS` --references--> `LiveMarketDataService`  [INFERRED]
  docs/context/ARCHITECTURE.md → src/services/LiveMarketDataService.ts
- `4. Rebuild order (free, crypto, measured)` --references--> `analyze()`  [INFERRED]
  docs/product/COMPETITORS.md → backend/src/greenmtm/analysis/engine.py

## Import Cycles
- None detected.

## Communities (114 total, 15 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (61): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+53 more)

### Community 1 - "path"
Cohesion: 0.08
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.06
Nodes (37): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+29 more)

### Community 3 - "app.py"
Cohesion: 0.12
Nodes (15): PatternSpec, create_app(), health(), AnalysisOut, CandlesOut, CatalogOut, HealthOut, PatternOut (+7 more)

### Community 4 - "marketData.ts"
Cohesion: 0.07
Nodes (27): eventemitter3, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg, fromWireSymbol() (+19 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "Files"
Cohesion: 0.16
Nodes (22): Files, AnalysisOut, ScannerOut, IDLE, useAnalysis(), useCatalog(), useResource(), useScanner() (+14 more)

### Community 7 - "Series"
Cohesion: 0.13
Nodes (12): random_walk(), test_bearish_hits_are_the_bullish_rule_on_the_mirrored_series(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire(), test_labels_name_the_part_they_sit_on(), test_levels_known_when_formed() (+4 more)

### Community 8 - "series.py"
Cohesion: 0.10
Nodes (17): detect_structure(), _order_block(), _track_block(), _bullish(), _is_pivot(), Swing, swing_highs(), swing_lows() (+9 more)

### Community 9 - "MarketType"
Cohesion: 0.27
Nodes (5): OrderBookService, TickerStatsService, ExchangeName, MarketType, tickerStatsKey()

### Community 10 - "PatternHit"
Cohesion: 0.16
Nodes (17): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+9 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.12
Nodes (25): clearHeatmap(), drawDepthProfile(), drawHeatmap(), labelLayer(), C, histColor(), LegendRow(), mainSeriesFor() (+17 more)

### Community 12 - "Candle"
Cohesion: 0.09
Nodes (9): Candle, to_exchange_symbol(), BinanceKlines, _client(), _row(), SourceUnavailable, FakeSource, test_rest_and_archive_rows_parse_taker_buy() (+1 more)

### Community 13 - "Candle"
Cohesion: 0.13
Nodes (13): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, Phase 1a · Dashboard + Chart workspace in the browser ✅ (2026-11-01), BACKEND_TFS, backendFallback(), BinanceKlineRow, defaultFetcher(), Fallback, Fetcher (+5 more)

### Community 14 - "config.py"
Cohesion: 0.20
Nodes (8): analysis(), candles(), scanner(), _symbol(), _tf(), is_canonical(), _depth_symbols(), _universe()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (27): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+19 more)

### Community 16 - "drawPattern.ts"
Cohesion: 0.11
Nodes (23): Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn, YFn (+15 more)

### Community 17 - "DepthRecorder"
Cohesion: 0.14
Nodes (9): DepthRecorder, resnapshot(), session(), session(), session(), Feed, _json(), SymbolBooks (+1 more)

### Community 18 - "react"
Cohesion: 0.17
Nodes (17): formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness(), useTickerStats() (+9 more)

### Community 19 - "overlaySettings.ts"
Cohesion: 0.11
Nodes (24): FILTERS, Flag, SHOW, FairValueGap, OrderBlock, Zone, HeatContrast, Band (+16 more)

### Community 20 - "MarketDataService"
Cohesion: 0.08
Nodes (7): OkxAdapter, toOkxBar(), useLiveCandle(), CandleSources, MarketDataService, onStatus(), ConnectionStatusPayload

### Community 21 - "Store"
Cohesion: 0.15
Nodes (5): _migrate(), Store, test_store_keeps_only_the_retention_window(), test_old_store_gains_the_column_and_refetches_candles(), test_store_round_trips_known_and_unknown_taker_buy()

### Community 22 - "OkxAdapter.ts"
Cohesion: 0.16
Nodes (16): fetchOkxCandlePage(), OkxMessage, OkxTickerRow, CandleListener, CandleData, CanonicalSymbol, INTERVAL_TO_MS, MAX_CANDLE_BUFFER (+8 more)

### Community 23 - "ChartPage.tsx"
Cohesion: 0.16
Nodes (11): ChartPage(), addIndicator(), onIndicator(), setConfig(), setIndicators(), setOverlays(), setPrefs(), foundId() (+3 more)

### Community 24 - "indicatorRegistry.ts"
Cohesion: 0.09
Nodes (28): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, DrawingToolbar(), TOOLS, Icon(), P, CATEGORIES, IndicatorsDialog() (+20 more)

### Community 25 - "BaseWebSocketClient"
Cohesion: 0.16
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 26 - "engine.py"
Cohesion: 0.16
Nodes (13): Check, check(), Checklist, Analysis, analyze(), detect_levels(), detect_patterns(), Occurrence (+5 more)

### Community 27 - "candles"
Cohesion: 0.13
Nodes (18): detect_sweeps(), candles(), chop(), test_bullish_break_of_structure_and_its_order_block(), test_choch_is_the_first_break_against_the_trend(), test_demand_zone_from_base_and_departure_then_tested_held_and_broken(), test_fair_value_gap_and_fill(), test_no_base_no_zone() (+10 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "devDependencies"
Cohesion: 0.17
Nodes (12): devDependencies, sass-embedded@^1.92.1, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, vite-plus@1.3.0, sass-embedded (+4 more)

### Community 30 - "TickerStatsService.ts"
Cohesion: 0.24
Nodes (10): Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, toWireSymbol(), TickerStats, finiteNumber(), parseBinance24hTicker() (+2 more)

### Community 31 - "footprint.ts"
Cohesion: 0.17
Nodes (15): drawFootprint(), Footprint, NONE, raw, useFootprint(), autoStep(), barOpen(), compactVolume() (+7 more)

### Community 32 - "timeframeMapping.ts"
Cohesion: 0.08
Nodes (36): CandlesOut, CheckOut, CoverageOut, DepthColumnOut, DepthFeedOut, FvgOut, HealthOut, LineOut (+28 more)

### Community 33 - "orderFlow.ts"
Cohesion: 0.15
Nodes (13): drawBigTrades(), NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions, bubbleRadius() (+5 more)

### Community 34 - "history.py"
Cohesion: 0.10
Nodes (10): coverage(), main(), last_closed_open(), next_close(), parse_timeframe(), Settings, Coverage, History (+2 more)

### Community 35 - "math"
Cohesion: 0.20
Nodes (9): _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket(), test_nice_step_and_stable_bucket() (+1 more)

### Community 36 - "DashboardPage"
Cohesion: 0.18
Nodes (7): react-router-dom, App(), ChartPage, RealTimeClock(), LINKS, TopNav(), container

### Community 37 - "MarketOverviewService.ts"
Cohesion: 0.09
Nodes (28): getSnapshot(), subscribe(), useMarketOverview(), EVERY, Fetcher, MarketOverview, MarketOverviewService, setState() (+20 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "test_depth.py"
Cohesion: 0.14
Nodes (9): book(), fake_connect(), fake_fetch(), FakeSocket, test_delta_snapshot_in_base_units(), test_minute_columns_average_samples_and_add_exchanges(), test_okx_sync_checks_sequence_and_multiplies_contracts(), test_recorder_adds_up_all_three_exchanges() (+1 more)

### Community 40 - "numpy"
Cohesion: 0.11
Nodes (17): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+9 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.18
Nodes (21): BubbleMap(), Period, CoinSearch(), Connections(), Correlation(), signed(), tone(), usdCompact() (+13 more)

### Community 42 - "locate"
Cohesion: 0.34
Nodes (10): locate(), block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time(), test_zone_broken_before_confirmation_does_not_count(), test_zone_formed_during_the_pattern_does_not_count() (+2 more)

### Community 43 - "ChartToolbar.tsx"
Cohesion: 0.15
Nodes (18): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Layers, useNow() (+10 more)

### Community 44 - "LiquidityService.ts"
Cohesion: 0.15
Nodes (16): DepthExchange, FeedState, FetchJson, SAMPLE_MS, BinanceDiff, Level, OkxBookMsg, OkxBookSync (+8 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.22
Nodes (16): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, liquidityPools(), mergeSamples() (+8 more)

### Community 46 - "mirror"
Cohesion: 0.26
Nodes (14): checker(), mirror(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror(), test_expanding_atr_passes_and_quiet_atr_fails() (+6 more)

### Community 47 - "recorder.py"
Cohesion: 0.17
Nodes (11): BinanceDiff, far_book(), _num(), OkxBookMsg, parse_binance_diff(), parse_delta_l2(), parse_levels(), parse_okx_book() (+3 more)

### Community 48 - "BinanceAdapter"
Cohesion: 0.20
Nodes (6): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), buildSnapshot(), nextRequestId(), toWireSymbol()

### Community 49 - "LiquidityService"
Cohesion: 0.09
Nodes (7): IDLE, useLiquidity(), emptyFeeds(), LiquidityService, resnapshot(), pollDeep(), LiquiditySnapshot

### Community 50 - "BinanceBookSync"
Cohesion: 0.16
Nodes (6): BinanceBookSync, LocalBook, OkxBookSync, diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure()

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "PatternRows.tsx"
Cohesion: 0.17
Nodes (14): CheckTags(), PatternRows(), Props, TAG, whenText(), TF_COLOR, TfBadge(), SetupCheck (+6 more)

### Community 54 - "Phase 1 UX: setup scanner and chart workspace"
Cohesion: 0.12
Nodes (13): Acceptance criteria, M9 · Dashboard UI, Phase 1 UX, Rules, Screens, Acceptance criteria (real implementation), Detection scope for Phase 1, Honesty rules for pattern statistics (+5 more)

### Community 55 - "WatchlistStrip.tsx"
Cohesion: 0.43
Nodes (6): Chip(), dayChange(), WatchlistStrip(), LivePrice, useLivePrice(), signedPct()

### Community 56 - "DeltaExchangeAdapter.ts"
Cohesion: 0.11
Nodes (14): DeltaExchangeAdapter, DeltaFundingRateMessage, DeltaSubscribeMsg, DeltaTradeMessage, normalizeDeltaSymbol(), ConnectionStatusProps, DOT, EXCHANGES (+6 more)

### Community 57 - "test_api.py"
Cohesion: 0.21
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 58 - "CandleInterval"
Cohesion: 0.28
Nodes (3): CandleService, CandleInterval, candleKey()

### Community 59 - "useDepthHistory.ts"
Cohesion: 0.33
Nodes (6): DepthOut, DEPTH_HISTORY_MINUTES, IDLE, LOADING, useDepthHistory(), columnsToSamples()

### Community 60 - "heatmapRender.ts"
Cohesion: 0.18
Nodes (11): DepthHistory, CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap() (+3 more)

### Community 61 - "series.py"
Cohesion: 0.15
Nodes (3): real_eth_4h(), snapshot(), test_matches_golden_snapshot()

### Community 62 - "LiquidityPanel.tsx"
Cohesion: 0.27
Nodes (9): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+1 more)

### Community 63 - "convert.py"
Cohesion: 0.16
Nodes (18): depth_history(), levels(), occurrence(), _point(), _t(), CheckOut, CoverageOut, DepthColumnOut (+10 more)

### Community 64 - "Series"
Cohesion: 0.15
Nodes (9): _intact(), Zone, _body(), detect_zones(), _is_base(), _range(), _track(), Series (+1 more)

### Community 65 - "Architecture"
Cohesion: 0.15
Nodes (12): 1 · System at a glance, 2 · Inside the backend, 3 · Folder structure (target), 4 · Packages, 5 · Tools, 6 · Migration path from today, 7 · Scaling path (only when measured), Architecture (+4 more)

### Community 66 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 67 - "marketStats.ts"
Cohesion: 0.18
Nodes (19): buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble, BubbleInput, changePct(), correlation() (+11 more)

### Community 68 - "LiveMarketDataService"
Cohesion: 0.16
Nodes (6): (earlier) · Per-cell pub/sub store instead of React state for prices, useLiveFundingRate(), FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 69 - "LocalBook"
Cohesion: 0.23
Nodes (4): Feed, BinanceBookSync, LocalBook, book()

### Community 70 - "product/README.md"
Cohesion: 0.14
Nodes (9): Mind map, Browser data flow, Endpoints used, Pages, Project map, Attribution, GreenMTM, Project context (+1 more)

### Community 71 - "useLiveCandle.ts"
Cohesion: 0.22
Nodes (9): EMPTY, LOADING, TfHistory, LiveCandle, NONE, Candle, LIVE_STALE_MS, LiveSource (+1 more)

### Community 72 - "TradeEvent"
Cohesion: 0.33
Nodes (4): MAX_TRADES_PER_KEY, TradeBucket, TradeService, TradeEvent

### Community 73 - "CLAUDE.md: start here"
Cohesion: 0.20
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 74 - "Roadmap: from live dashboard to trade confirmations"
Cohesion: 0.22
Nodes (9): Parking lot (ideas, not scheduled), Phase 0 · Stabilise the browser app (current), Phase 1 · Backend + history (M1, M2), Phase 2 · Research + backtest (M3), Phase 3 · Signal engine (M4) + UI, Phase 4 · Forward test (M5), Phase 5 · News impact (M6), can run in parallel after P1, Phase 6 · Risk + confirmations (M7, M8) (+1 more)

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.11-r13`)"
Cohesion: 0.22
Nodes (9): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Order-book liquidity (browser, observation only), Pattern, zone and order-block rules (rule set `2026.11-r13`) (+1 more)

### Community 77 - "dependencies"
Cohesion: 0.20
Nodes (10): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.12.0, indicatorts (+2 more)

### Community 78 - "react"
Cohesion: 0.18
Nodes (10): react, ConnectionStatus(), LABELS, PriceRow(), Props, PriceTable(), PriceTableProps, EXCHANGES (+2 more)

### Community 79 - "DashboardPage.tsx"
Cohesion: 0.11
Nodes (19): toggleWatch(), Band(), CHECK_SHORT, DashboardPage(), INTERVAL, Spark(), Tile(), NO_CANDLES (+11 more)

### Community 81 - "ts_types.py"
Cohesion: 0.26
Nodes (6): generate(), _literal(), _one_tuple(), _ts(), _wrap(), test_schema_ts_is_up_to_date()

### Community 82 - "indicators.ts"
Cohesion: 0.22
Nodes (17): aligned(), atr(), bollingerBands(), BollingerPoint, CandleLike, ema(), emaSeries(), macd() (+9 more)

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
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 91 - "M4 · Signal engine"
Cohesion: 0.25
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

### Community 95 - "Sentiment.tsx"
Cohesion: 0.26
Nodes (11): DataHealth(), DOT, ago(), clock(), ARC, fgTone(), Gauge(), point() (+3 more)

### Community 96 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 97 - "client.ts"
Cohesion: 0.27
Nodes (7): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query

### Community 98 - "package.json"
Cohesion: 0.22
Nodes (8): @types/node@^26.6.5, name, overrides, vite, private, type, version, @types/node

### Community 111 - "Regime.tsx"
Cohesion: 0.40
Nodes (5): LABEL, Regime(), ROWS, sessionsAt(), VolRegimeResult

### Community 112 - "vite-plus"
Cohesion: 0.50
Nodes (3): vite-plus, MONTHS, shortDate()

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 745 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `engine.py` to `Series`, `Decision log`, `app.py`, `numpy`, `CLAUDE.md: start here`, `PatternHit`, `locate`, `1. Who sells what`, `mirror`, `formation_volume`, `series.py`?**
  _High betweenness centrality (0.316) - this node is a cross-community bridge._
- **Are the 68 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 68 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.03278688524590164 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `marketData.ts`, `MarketOverviewService.ts`, `CLAUDE.md: start here`, `LiquidityService.ts`, `BinanceAdapter`, `LiquidityService`, `MarketDataService`, `OkxAdapter.ts`, `DeltaExchangeAdapter.ts`?**
  _High betweenness centrality (0.283) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07570621468926554 - nodes in this community are weakly interconnected._