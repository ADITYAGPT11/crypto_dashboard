# Graph Report - crypto_dashboard  (2026-12-02)

## Corpus Check
- 309 files · ~195,805 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 24 file(s) not represented in the graph (top: .scss 19, (none) 3, .nix 1)

## Summary
- 3164 nodes · 8462 edges · 133 communities (114 shown, 19 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 700 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1a6f1f14`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- service.py
- MarketOverviewService
- test_candlesticks.py
- Files
- test_invariants.py
- feeds/venues.py
- CandleInterval
- PatternHit
- PriceChart.tsx
- Candle
- HistoryService.ts
- ts_types.py
- detectionConfig.ts
- drawPattern.ts
- DepthRecorder
- TickerStatsService.ts
- overlaySettings.ts
- ticks.py
- history.py
- marketData.ts
- ChartPage.tsx
- indicatorRegistry.ts
- MarketOverviewService.ts
- orderflow.py
- candles
- steps
- package.json
- softCandleSeries.ts
- footprint.ts
- scripts
- orderFlow.ts
- Series
- depth/recorder.py
- react-router-dom
- flowFeed.ts
- compilerOptions
- FakeSocket
- test_checklist.py
- MarketOverview.tsx
- types.py
- chartDisplay.ts
- depthBook.ts
- liquidityHeatmap.ts
- config.py
- orderflowReads.ts
- BinanceAdapter
- LiquidityService
- BinanceBookSync
- compilerOptions
- start.mjs
- orderflow_service.py
- Phase 1 UX: setup scanner and chart workspace
- FlowCollector
- Architecture
- test_api.py
- numpy
- orderflowGuide.ts
- useDepthHistory.ts
- FootprintChart.tsx
- PatternRows.tsx
- test_orderflow.py
- test_feeds_flow.py
- BaseWebSocketClient
- engine.py
- marketStats.ts
- react
- LocalBook
- product/README.md
- Socket
- options/venues.py
- CLAUDE.md: start here
- Roadmap: from live dashboard to trade confirmations
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.11-r13`)
- dependencies
- useMarketOverview.ts
- allowScripts
- timeframeMapping.ts
- app.py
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
- OptionsCollector
- TradeRecorder
- MarketDataService.ts
- Minute
- OkxAdapter.ts
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- orderflowView.ts
- test_options.py
- M10 · Order flow & volume (ATAS-grade, crypto)
- DashboardPage.tsx
- options/collector.py
- BinanceAdapter.ts
- OrderFlowPage.tsx
- DeltaExchangeAdapter
- schema.ts
- LiveMarketDataService
- Store
- OptionsStore
- LiquidityHistoryService.ts
- LiquidityService.ts
- MarketTable.tsx
- watchlistStorage.ts
- OrderFlowGuide.tsx
- FakeSocket
- vite-plus
- _Resync

## God Nodes (most connected - your core abstractions)
1. `Series` - 98 edges
2. `Decision log` - 75 edges
3. `ChartPage()` - 63 edges
4. `create_app()` - 51 edges
5. `react` - 48 edges
6. `CandleInterval` - 45 edges
7. `BaseWebSocketClient` - 44 edges
8. `PatternHit` - 42 edges
9. `vite-plus` - 42 edges
10. `Out` - 41 edges

## Surprising Connections (you probably didn't know these)
- `Chart patterns (in-house)` --references--> `formation_volume()`  [INFERRED]
  docs/product/patterns.md → backend/src/greenmtm/analysis/checklist.py
- `2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted` --references--> `analyze()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `4. Rebuild order (free, crypto, measured)` --references--> `analyze()`  [INFERRED]
  docs/product/COMPETITORS.md → backend/src/greenmtm/analysis/engine.py
- `5 · Build plan (each phase shippable on its own)` --references--> `analyze()`  [INFERRED]
  docs/product/modules/M10-order-flow.md → backend/src/greenmtm/analysis/engine.py
- `2026-11-29 · Order flow (M10): own page, engine-side ticks, measured model` --references--> `analyze_orderflow()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py

## Import Cycles
- None detected.

## Communities (133 total, 19 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (70): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+62 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (27): detect_trendline_patterns(), mirror(), path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle (+19 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.06
Nodes (37): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+29 more)

### Community 3 - "service.py"
Cohesion: 0.14
Nodes (11): PatternSpec, AnalysisOut, CandlesOut, CatalogOut, PatternOut, ScannerItemOut, ScannerOut, BadRequest (+3 more)

### Community 4 - "MarketOverviewService"
Cohesion: 0.20
Nodes (3): MarketOverviewService, setState(), source()

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "Files"
Cohesion: 0.07
Nodes (37): Browser data flow, Endpoints used, Files, Pages, Project map, API_BASE, ApiError, apiGet() (+29 more)

### Community 7 - "test_invariants.py"
Cohesion: 0.10
Nodes (14): random_walk(), real_eth_4h(), test_bearish_hits_are_the_bullish_rule_on_the_mirrored_series(), snapshot(), test_matches_golden_snapshot(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones() (+6 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.13
Nodes (39): Funding, Liquidation, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse() (+31 more)

### Community 9 - "CandleInterval"
Cohesion: 0.14
Nodes (11): CandleListener, CandleService, History, OrderBookService, TickerStatsService, CandleData, CandleInterval, candleKey() (+3 more)

### Community 10 - "PatternHit"
Cohesion: 0.11
Nodes (24): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+16 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.08
Nodes (23): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, C, ChartHandle, fixed(), histColor(), IndicatorAction, IndicatorSeries (+15 more)

### Community 12 - "Candle"
Cohesion: 0.05
Nodes (22): Candle, to_exchange_symbol(), BinanceKlines, _client(), _row(), SourceUnavailable, aggregate(), flush() (+14 more)

### Community 13 - "HistoryService.ts"
Cohesion: 0.09
Nodes (21): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, Phase 1a · Dashboard + Chart workspace in the browser ✅ (2026-11-01), CandlesOut, EMPTY, LOADING, TfHistory, NO_CANDLES, UniverseCandles (+13 more)

### Community 14 - "ts_types.py"
Cohesion: 0.26
Nodes (6): generate(), _literal(), _one_tuple(), _ts(), _wrap(), test_schema_ts_is_up_to_date()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (26): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+18 more)

### Community 16 - "drawPattern.ts"
Cohesion: 0.11
Nodes (24): Align, drawPattern(), label(), LabelLayer, labelLayer(), pillRect(), softPill(), XFn (+16 more)

### Community 17 - "DepthRecorder"
Cohesion: 0.08
Nodes (14): DepthRecorder, resnapshot(), session(), session(), session(), session(), Feed, _json() (+6 more)

### Community 18 - "TickerStatsService.ts"
Cohesion: 0.24
Nodes (10): Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, toWireSymbol(), TickerStats, finiteNumber(), parseBinance24hTicker() (+2 more)

### Community 19 - "overlaySettings.ts"
Cohesion: 0.09
Nodes (29): FvgOut, OrderBlockOut, ZoneOut, FILTERS, Flag, SHOW, FairValueGap, OrderBlock (+21 more)

### Community 20 - "ticks.py"
Cohesion: 0.06
Nodes (18): DayBuffer, _default_connect(), Feed, Socket, build_day(), DayCache, DayData, group_trades() (+10 more)

### Community 21 - "history.py"
Cohesion: 0.10
Nodes (10): coverage(), main(), is_at_least(), last_closed_open(), next_close(), parse_timeframe(), Coverage, History (+2 more)

### Community 22 - "marketData.ts"
Cohesion: 0.15
Nodes (13): LiveCandle, NONE, useLiveCandle(), Bbo, BboListener, Bucket, Listener, Snapshot (+5 more)

### Community 23 - "ChartPage.tsx"
Cohesion: 0.10
Nodes (26): ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays(), setViewTf() (+18 more)

### Community 24 - "indicatorRegistry.ts"
Cohesion: 0.10
Nodes (21): DrawingToolbar(), TOOLS, Icon(), P, CATEGORIES, IndicatorsDialog(), IndicatorSettings(), reset() (+13 more)

### Community 25 - "MarketOverviewService.ts"
Cohesion: 0.17
Nodes (22): EVERY, Fetcher, MarketOverview, per(), Source, SourceKey, SourceState, FearGreed (+14 more)

### Community 26 - "orderflow.py"
Cohesion: 0.06
Nodes (44): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+36 more)

### Community 27 - "candles"
Cohesion: 0.16
Nodes (13): _body(), detect_zones(), _is_base(), _range(), _track(), candles(), chop(), test_bullish_break_of_structure_and_its_order_block() (+5 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.13
Nodes (19): devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, name (+11 more)

### Community 30 - "softCandleSeries.ts"
Cohesion: 0.17
Nodes (12): faceGradient(), SOFT_COLORS, SoftCandleData, SoftCandleRenderer, Target, Rect, SoftCandleGeometry, softCandleGeometry() (+4 more)

### Community 31 - "footprint.ts"
Cohesion: 0.11
Nodes (20): drawFootprint(), Footprint, NONE, raw, useFootprint(), NONE, MAX_TRADES_PER_KEY, TradeBucket (+12 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "orderFlow.ts"
Cohesion: 0.15
Nodes (14): drawBigTrades(), BigTrades, NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions (+6 more)

### Community 34 - "Series"
Cohesion: 0.13
Nodes (14): detect_levels(), detect_fvgs(), detect_structure(), _order_block(), _track_block(), _is_pivot(), swing_highs(), swing_lows() (+6 more)

### Community 35 - "depth/recorder.py"
Cohesion: 0.07
Nodes (26): BinanceDiff, far_book(), LocalBook, _num(), OkxBookMsg, OkxBookSync, parse_binance_diff(), parse_delta_l2() (+18 more)

### Community 36 - "react-router-dom"
Cohesion: 0.17
Nodes (8): react-router-dom, App(), ChartPage, OrderFlowPage, RealTimeClock(), LINKS, TopNav(), container

### Community 37 - "flowFeed.ts"
Cohesion: 0.08
Nodes (29): FlowLiqOut, FlowMinuteOut, FlowOut, useFlow(), Entry, FlowService, FlowSnapshot, Loader (+21 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "FakeSocket"
Cohesion: 0.31
Nodes (4): fake_connect(), connect(), fake_fetch(), FakeSocket

### Community 40 - "test_checklist.py"
Cohesion: 0.29
Nodes (13): checker(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror(), test_expanding_atr_passes_and_quiet_atr_fails(), test_no_look_ahead() (+5 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.12
Nodes (33): val(), BubbleMap(), Period, CoinSearch(), Correlation(), DataHealth(), DOT, ago() (+25 more)

### Community 42 - "types.py"
Cohesion: 0.16
Nodes (13): _intact(), locate(), OrderBlock, Zone, block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match() (+5 more)

### Community 43 - "chartDisplay.ts"
Cohesion: 0.12
Nodes (27): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Layers, Props (+19 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.20
Nodes (12): pollDeep(), BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels() (+4 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.21
Nodes (17): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), columnsToSamples(), HEAT_WINDOW, liquidityPools() (+9 more)

### Community 46 - "config.py"
Cohesion: 0.47
Nodes (3): is_canonical(), _depth_symbols(), _universe()

### Community 47 - "orderflowReads.ts"
Cohesion: 0.10
Nodes (39): FlowVenueOut, FpBarOut, SessionOut, Funding, Liq, liqBubbles(), liqTotals(), oiByBar() (+31 more)

### Community 48 - "BinanceAdapter"
Cohesion: 0.25
Nodes (5): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), nextRequestId(), toWireSymbol()

### Community 50 - "BinanceBookSync"
Cohesion: 0.09
Nodes (16): BinanceBookSync, BybitBookMsg, BybitBookSync, CoinbaseBookMsg, CoinbaseBookSync, parse_bybit_book(), parse_coinbase_book(), session() (+8 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "orderflow_service.py"
Cohesion: 0.07
Nodes (41): Record, imbalances(), Params, levels(), occurrence(), _point(), _t(), history() (+33 more)

### Community 54 - "Phase 1 UX: setup scanner and chart workspace"
Cohesion: 0.12
Nodes (13): Acceptance criteria, M9 · Dashboard UI, Phase 1 UX, Rules, Screens, Acceptance criteria (real implementation), Detection scope for Phase 1, Honesty rules for pattern statistics (+5 more)

### Community 55 - "FlowCollector"
Cohesion: 0.09
Nodes (13): flow_stream(), _book_frame(), _status_frame(), stream(), tick(), _default_connect(), Feed, FlowCollector (+5 more)

### Community 56 - "Architecture"
Cohesion: 0.15
Nodes (12): 1 · System at a glance, 2 · Inside the backend, 3 · Folder structure (target), 4 · Packages, 5 · Tools, 6 · Migration path from today, 7 · Scaling path (only when measured), Architecture (+4 more)

### Community 57 - "test_api.py"
Cohesion: 0.20
Nodes (9): Settings, client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input() (+1 more)

### Community 58 - "numpy"
Cohesion: 0.10
Nodes (17): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+9 more)

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.10
Nodes (28): ConfirmationOut, GapCandleOut, OrderflowOut, RecordOut, FlowPanel(), Props, tradedToday(), ChartLegend() (+20 more)

### Community 60 - "useDepthHistory.ts"
Cohesion: 0.13
Nodes (15): DepthOut, DEPTH_HISTORY_MINUTES, DepthHistory, IDLE, LOADING, CONTRAST_QUANTILE, contrastCut(), heatIndex() (+7 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.11
Nodes (40): clearHeatmap(), drawDepthProfile(), drawHeatmap(), drawOverlay(), x(), xAt(), banner(), CellMode (+32 more)

### Community 62 - "PatternRows.tsx"
Cohesion: 0.16
Nodes (16): CheckTags(), Found, PatternRows(), Props, TAG, whenText(), SetupOccurrence, monthDay() (+8 more)

### Community 63 - "test_orderflow.py"
Cohesion: 0.07
Nodes (22): nodes(), value_area(), auto_bar_volume(), auto_mult(), build(), nice_step(), _bar(), fp5() (+14 more)

### Community 64 - "test_feeds_flow.py"
Cohesion: 0.11
Nodes (11): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_flow_api_history_and_stream(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go() (+3 more)

### Community 65 - "BaseWebSocketClient"
Cohesion: 0.14
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 66 - "engine.py"
Cohesion: 0.17
Nodes (10): Check, check(), Checklist, formation_volume(), Analysis, analyze(), detect_patterns(), Occurrence (+2 more)

### Community 67 - "marketStats.ts"
Cohesion: 0.15
Nodes (22): LABEL, ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble, BubbleInput (+14 more)

### Community 68 - "react"
Cohesion: 0.12
Nodes (23): react, formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, PriceRow(), Props (+15 more)

### Community 69 - "LocalBook"
Cohesion: 0.20
Nodes (5): Feed, BinanceBookSync, LocalBook, OkxBookSync, book()

### Community 70 - "product/README.md"
Cohesion: 0.12
Nodes (10): Mind map, Acceptance criteria, Default limits (configurable), Flow, M7 · Risk manager, Responsibilities, Attribution, GreenMTM (+2 more)

### Community 72 - "options/venues.py"
Cohesion: 0.14
Nodes (19): bybit(), parse(), delta(), parse(), deribit(), parse(), _deribit_rows(), _dmmmyy() (+11 more)

### Community 73 - "CLAUDE.md: start here"
Cohesion: 0.22
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 74 - "Roadmap: from live dashboard to trade confirmations"
Cohesion: 0.22
Nodes (9): Parking lot (ideas, not scheduled), Phase 0 · Stabilise the browser app (current), Phase 1 · Backend + history (M1, M2), Phase 2 · Research + backtest (M3), Phase 3 · Signal engine (M4) + UI, Phase 4 · Forward test (M5), Phase 5 · News impact (M6), can run in parallel after P1, Phase 6 · Risk + confirmations (M7, M8) (+1 more)

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.11-r13`)"
Cohesion: 0.17
Nodes (11): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Options call / put walls (M10, r15: `analysis/options.py`), Order-book liquidity (browser, observation only) (+3 more)

### Community 77 - "dependencies"
Cohesion: 0.22
Nodes (9): dependencies, indicatorts@2.2.2, lightweight-charts@^5.2.1, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6, indicatorts, lightweight-charts (+1 more)

### Community 78 - "useMarketOverview.ts"
Cohesion: 0.70
Nodes (3): getSnapshot(), subscribe(), useMarketOverview()

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "timeframeMapping.ts"
Cohesion: 0.13
Nodes (20): CheckOut, OccurrenceOut, Props, Direction, PatternId, barAt(), LevelLayer, logicalAt() (+12 more)

### Community 81 - "app.py"
Cohesion: 0.12
Nodes (16): create_app(), analysis(), candles(), depth_history(), flow_history(), health(), options_route(), orderflow_route() (+8 more)

### Community 82 - "indicators.ts"
Cohesion: 0.22
Nodes (17): aligned(), atr(), bollingerBands(), BollingerPoint, CandleLike, ema(), emaSeries(), macd() (+9 more)

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-12-02), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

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
Cohesion: 0.24
Nodes (11): detect_sweeps(), both(), rows_of(), sweeps(), test_a_low_already_taken_cannot_be_swept_again(), test_a_one_tick_poke_is_not_enough(), test_a_wick_through_the_low_closing_back_above_is_a_sweep(), test_bearish_sweep_is_the_mirror() (+3 more)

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

### Community 94 - "OptionsCollector"
Cohesion: 0.12
Nodes (8): options(), OptionsOut, OptionStrikeOut, OptionVenueOut, OptionWallPointOut, Coin, now_ms(), OptionsCollector

### Community 95 - "TradeRecorder"
Cohesion: 0.07
Nodes (14): Job, Sink, TickBackfill, TradeRecorder, FakeRest, live(), test_as_of_is_newest_recorded_trade(), test_backfill_failure_keeps_what_arrived_and_resumes_from_the_hole() (+6 more)

### Community 96 - "MarketDataService.ts"
Cohesion: 0.11
Nodes (14): eventemitter3@^5.0.4, eventemitter3, DeltaFundingRateMessage, DeltaSubscribeMsg, DeltaTradeMessage, ConnectionStatusProps, LABELS, ConnectionStatus (+6 more)

### Community 97 - "Minute"
Cohesion: 0.13
Nodes (6): bucket(), Minute, FlowStore, _migrate(), test_bucket_sums_and_keeps_last_values(), test_store_round_trip()

### Community 98 - "OkxAdapter.ts"
Cohesion: 0.08
Nodes (15): fetchOkxCandlePage(), fetchOkxHistory(), OkxAdapter, OkxMessage, OkxTickerRow, toOkxBar(), CandleSources, MarketDataService (+7 more)

### Community 109 - "orderflowView.ts"
Cohesion: 0.12
Nodes (17): BookShares(), ms(), pct(), usd(), VenuesPanel(), FlowConn, median(), VENUE_NAME (+9 more)

### Community 110 - "test_options.py"
Cohesion: 0.17
Nodes (13): profile(), Strike, walls(), Walls, frozen(), oi(), test_bybit_documented_format(), test_call_wall_above_spot_and_put_wall_below() (+5 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.22
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "DashboardPage.tsx"
Cohesion: 0.10
Nodes (23): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+15 more)

### Community 113 - "options/collector.py"
Cohesion: 0.18
Nodes (7): OptionOi, select(), spot_estimate(), VenueState, wall_points(), WallPoint, test_spot_is_the_nearest_expiry_median()

### Community 114 - "BinanceAdapter.ts"
Cohesion: 0.11
Nodes (21): BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, buildSnapshot(), CombinedStreamMsg, fromWireSymbol() (+13 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.09
Nodes (33): BAR_MS, BOOK_EXCHANGES, DEFAULT, hm(), NO_CANDLES, OrderFlowPage(), patch(), setQ() (+25 more)

### Community 117 - "schema.ts"
Cohesion: 0.08
Nodes (31): BackfillOut, BigTradeOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut, FlowSignalOut, HealthOut (+23 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.11
Nodes (5): (earlier) · Per-cell pub/sub store instead of React state for prices, FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "Store"
Cohesion: 0.23
Nodes (5): Store, test_old_store_gains_the_column_and_refetches_candles(), test_rest_and_archive_rows_parse_taker_buy(), test_short_row_has_unknown_taker_buy(), test_store_round_trips_known_and_unknown_taker_buy()

### Community 120 - "OptionsStore"
Cohesion: 0.18
Nodes (5): OptionsStore, fake_fetch(), test_one_venue_failing_never_blocks_the_others(), test_options_endpoint(), test_options_off()

### Community 122 - "LiquidityHistoryService.ts"
Cohesion: 0.19
Nodes (6): LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityHistoryService, LiquidityLevel, MAX_LIQUIDITY_FRAMES, OrderBookSnapshot

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "MarketTable.tsx"
Cohesion: 0.19
Nodes (8): ConnectionStatus(), Connections(), DOT, EXCHANGES, EXCHANGES, MarketTable(), TYPES, useConnectionSummary()

### Community 125 - "watchlistStorage.ts"
Cohesion: 0.27
Nodes (8): setWatchlist(), makeStorage(), DEFAULT_WATCHLIST, loadWatchlist(), parseWatchlist(), readStoredWatchlist(), saveWatchlist(), WATCHLIST_STORAGE_KEY

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.22
Nodes (9): LIMITS, OrderFlowGuide(), TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic() (+1 more)

### Community 128 - "vite-plus"
Cohesion: 0.40
Nodes (4): vite-plus@1.3.0, @vitejs/plugin-react@^6.1.2, vite-plus, @vitejs/plugin-react

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1037 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `engine.py` to `Decision log`, `path`, `Series`, `service.py`, `test_invariants.py`, `test_checklist.py`, `CLAUDE.md: start here`, `PatternHit`, `types.py`, `feeds/venues.py`, `1. Who sells what`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `numpy`?**
  _High betweenness centrality (0.251) - this node is a cross-community bridge._
- **Are the 68 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 68 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.02857142857142857 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `MarketDataService.ts`, `OkxAdapter.ts`, `MarketOverviewService`, `flowFeed.ts`, `CLAUDE.md: start here`, `BinanceAdapter`, `LiquidityService`, `BinanceAdapter.ts`, `DeltaExchangeAdapter`, `MarketOverviewService.ts`, `LiquidityService.ts`?**
  _High betweenness centrality (0.228) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.06915113871635611 - nodes in this community are weakly interconnected._