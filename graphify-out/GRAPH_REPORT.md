# Graph Report - crypto_dashboard  (2026-11-29)

## Corpus Check
- 255 files · ~151,118 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: .scss 12, (none) 3, .nix 1)

## Summary
- 2533 nodes · 6466 edges · 117 communities (100 shown, 17 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 409 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9db01089`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- service.py
- vite-plus
- test_candlesticks.py
- Files
- Series
- OkxAdapter
- MarketType
- PatternHit
- PriceChart.tsx
- BinanceKlines
- Candle
- ts_types.py
- detectionConfig.ts
- drawPattern.ts
- DepthRecorder
- PriceCell.tsx
- overlaySettings.ts
- ticks.py
- Store
- marketData.ts
- ChartPage.tsx
- indicatorRegistry.ts
- MarketOverviewService.ts
- engine.py
- Series
- steps
- devDependencies
- profile.py
- footprint.ts
- CandleService
- orderFlow.ts
- app.py
- math
- DashboardPage
- trendlines.py
- compilerOptions
- test_depth.py
- atr
- MarketOverview.tsx
- types.py
- ChartToolbar.tsx
- LiquidityService.ts
- liquidityHeatmap.ts
- orderflow_service.py
- books.py
- BinanceAdapter
- LiquidityService
- OkxBookSync
- compilerOptions
- start.mjs
- session_infos
- Phase 1 UX: setup scanner and chart workspace
- candlesticks.py
- Architecture
- test_api.py
- series.py
- .okx
- heatmapRender.ts
- schema.ts
- LiquidityPanel.tsx
- orderflow_service.py
- test_orderflow_api.py
- BaseWebSocketClient
- scripts
- marketStats.ts
- MarketOverviewService
- LocalBook
- product/README.md
- Socket
- test_orderflow.py
- CLAUDE.md: start here
- Roadmap: from live dashboard to trade confirmations
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.11-r13`)
- dependencies
- react
- useUniverseCandles.ts
- schema.ts
- formation_volume
- indicators.ts
- Project status
- M1 · Market data
- M2 · Data store & history
- M3 · Research & backtest engine
- M8 · Confirmation composer
- Product overview
- candles
- Tooling: what to use and when
- M4 · Signal engine
- M5 · Forward test (paper ledger)
- M6 · News impact
- M7 · Risk manager
- TradeRecorder
- allowScripts
- Phase 1 UX: setup scanner and chart workspace
- package.json
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- BinanceAdapter.ts
- M10 · Order flow & volume (ATAS-grade, crypto)
- DashboardPage.tsx
- _Resync
- DeltaExchangeAdapter
- useMarketOverview.ts

## God Nodes (most connected - your core abstractions)
1. `Series` - 97 edges
2. `Decision log` - 68 edges
3. `ChartPage()` - 56 edges
4. `CandleInterval` - 45 edges
5. `react` - 44 edges
6. `BaseWebSocketClient` - 41 edges
7. `PatternHit` - 41 edges
8. `Candle` - 40 edges
9. `MarketType` - 40 edges
10. `path()` - 38 edges

## Surprising Connections (you probably didn't know these)
- `2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts` --references--> `OrderBookService`  [INFERRED]
  docs/context/DECISIONS.md → src/services/OrderBookService.ts
- `Frontend (TypeScript), already: React 19, Vite+, react-router, eventemitter3, SCSS` --references--> `LiveMarketDataService`  [INFERRED]
  docs/context/ARCHITECTURE.md → src/services/LiveMarketDataService.ts
- `2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted` --references--> `analyze()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `4. Rebuild order (free, crypto, measured)` --references--> `analyze()`  [INFERRED]
  docs/product/COMPETITORS.md → backend/src/greenmtm/analysis/engine.py
- `5 · Build plan (each phase shippable on its own)` --references--> `analyze()`  [INFERRED]
  docs/product/modules/M10-order-flow.md → backend/src/greenmtm/analysis/engine.py

## Import Cycles
- None detected.

## Communities (117 total, 17 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (64): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+56 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (35): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+27 more)

### Community 3 - "service.py"
Cohesion: 0.13
Nodes (12): coverage(), AnalysisOut, CandlesOut, CatalogOut, PatternOut, ScannerItemOut, ScannerOut, BadRequest (+4 more)

### Community 4 - "vite-plus"
Cohesion: 0.14
Nodes (9): vite-plus, CanonicalSymbol, GenericMarketData, formatCanonicalSymbol(), fundingUnitsVerified(), isLeveragedToken(), LEVERAGED_SUFFIXES, parseOkxSymbol() (+1 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "Files"
Cohesion: 0.07
Nodes (38): Browser data flow, Endpoints used, Files, Pages, Project map, API_BASE, ApiError, apiGet() (+30 more)

### Community 7 - "Series"
Cohesion: 0.10
Nodes (13): random_walk(), real_eth_4h(), test_bearish_hits_are_the_bullish_rule_on_the_mirrored_series(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire(), test_labels_name_the_part_they_sit_on() (+5 more)

### Community 8 - "OkxAdapter"
Cohesion: 0.13
Nodes (4): OkxAdapter, CandleSources, MarketDataService, onStatus()

### Community 9 - "MarketType"
Cohesion: 0.14
Nodes (12): LiquidityHistoryService, OrderBookService, Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol() (+4 more)

### Community 10 - "PatternHit"
Cohesion: 0.13
Nodes (20): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+12 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.11
Nodes (27): drawBigTrades(), drawFootprint(), clearHeatmap(), drawDepthProfile(), drawHeatmap(), labelLayer(), C, fixed() (+19 more)

### Community 13 - "Candle"
Cohesion: 0.10
Nodes (18): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, Phase 1a · Dashboard + Chart workspace in the browser ✅ (2026-11-01), CandlesOut, EMPTY, LOADING, TfHistory, BACKEND_TFS, BinanceKlineRow (+10 more)

### Community 14 - "ts_types.py"
Cohesion: 0.31
Nodes (6): generate(), _literal(), _one_tuple(), _ts(), _wrap(), test_schema_ts_is_up_to_date()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.12
Nodes (29): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+21 more)

### Community 16 - "drawPattern.ts"
Cohesion: 0.11
Nodes (23): Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn, YFn (+15 more)

### Community 17 - "DepthRecorder"
Cohesion: 0.15
Nodes (8): DepthRecorder, resnapshot(), session(), session(), session(), Feed, _json(), SymbolBooks

### Community 18 - "PriceCell.tsx"
Cohesion: 0.07
Nodes (25): (earlier) · Per-cell pub/sub store instead of React state for prices, formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness() (+17 more)

### Community 19 - "overlaySettings.ts"
Cohesion: 0.11
Nodes (24): FILTERS, Flag, SHOW, FairValueGap, OrderBlock, Zone, HeatContrast, Band (+16 more)

### Community 20 - "ticks.py"
Cohesion: 0.09
Nodes (11): to_exchange_symbol(), build_day(), DayCache, group_trades(), infer_tick(), load_day(), parse_aggtrades_csv(), save_day() (+3 more)

### Community 21 - "Store"
Cohesion: 0.10
Nodes (10): Candle, last_closed_open(), Coverage, History, _month_starts(), _ms(), _migrate(), Store (+2 more)

### Community 22 - "marketData.ts"
Cohesion: 0.13
Nodes (21): fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, toOkxBar(), LiveCandle, NONE, CandleListener (+13 more)

### Community 23 - "ChartPage.tsx"
Cohesion: 0.13
Nodes (16): ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays(), setViewTf() (+8 more)

### Community 24 - "indicatorRegistry.ts"
Cohesion: 0.09
Nodes (28): lightweight-charts-drawing, DrawingToolbar(), TOOLS, Icon(), P, CATEGORIES, IndicatorsDialog(), IndicatorSettings() (+20 more)

### Community 25 - "MarketOverviewService.ts"
Cohesion: 0.19
Nodes (21): EVERY, Fetcher, MarketOverview, Source, SourceKey, SourceState, FearGreed, FuturesTicker (+13 more)

### Community 26 - "engine.py"
Cohesion: 0.08
Nodes (35): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), Record (+27 more)

### Community 27 - "Series"
Cohesion: 0.11
Nodes (14): analyze(), detect_levels(), detect_patterns(), detect_fvgs(), FairValueGap, Levels, Zone, _body() (+6 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "devDependencies"
Cohesion: 0.15
Nodes (12): devDependencies, sass-embedded@^1.92.1, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite-plus@1.3.0, @vitejs/plugin-react@^6.1.2, sass-embedded (+4 more)

### Community 30 - "profile.py"
Cohesion: 0.11
Nodes (12): imbalances(), runs(), nodes(), profile_of(), single_prints(), value_area(), FpBar, _bar() (+4 more)

### Community 31 - "footprint.ts"
Cohesion: 0.13
Nodes (14): Footprint, NONE, raw, useFootprint(), TradeService, TradeEvent, autoStep(), barOpen() (+6 more)

### Community 32 - "CandleService"
Cohesion: 0.28
Nodes (3): CandleService, CandleInterval, candleKey()

### Community 33 - "orderFlow.ts"
Cohesion: 0.16
Nodes (12): BigTrades, NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions, bubbleRadius() (+4 more)

### Community 34 - "app.py"
Cohesion: 0.09
Nodes (17): create_app(), analysis(), candles(), health(), orderflow_route(), scanner(), _symbol(), _tf() (+9 more)

### Community 35 - "math"
Cohesion: 0.21
Nodes (8): _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket(), test_nice_step_and_stable_bucket()

### Community 36 - "DashboardPage"
Cohesion: 0.26
Nodes (5): react-router-dom, App(), ChartPage, OrderFlowPage, container

### Community 37 - "trendlines.py"
Cohesion: 0.15
Nodes (15): detect_structure(), _order_block(), _track_block(), _is_pivot(), Swing, swing_highs(), swing_lows(), _classify() (+7 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "test_depth.py"
Cohesion: 0.11
Nodes (12): book(), diff(), fake_connect(), fake_fetch(), FakeSocket, test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure(), test_no_column_without_books() (+4 more)

### Community 40 - "atr"
Cohesion: 0.20
Nodes (17): Check, checker(), check(), Checklist, mirror(), checks(), hit(), series() (+9 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.12
Nodes (32): react, BubbleMap(), Period, CoinSearch(), Connections(), Correlation(), DataHealth(), DOT (+24 more)

### Community 42 - "types.py"
Cohesion: 0.23
Nodes (12): _intact(), locate(), OrderBlock, block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time() (+4 more)

### Community 43 - "ChartToolbar.tsx"
Cohesion: 0.12
Nodes (26): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Layers, Props (+18 more)

### Community 44 - "LiquidityService.ts"
Cohesion: 0.13
Nodes (18): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS, BinanceDiff (+10 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.21
Nodes (17): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), columnsToSamples(), HEAT_WINDOW, liquidityPools() (+9 more)

### Community 46 - "orderflow_service.py"
Cohesion: 0.09
Nodes (8): PatternSpec, fmt(), _client(), _row(), snapshot(), test_matches_golden_snapshot(), test_rest_and_archive_rows_parse_taker_buy(), test_short_row_has_unknown_taker_buy()

### Community 47 - "books.py"
Cohesion: 0.19
Nodes (11): BinanceDiff, far_book(), _num(), OkxBookMsg, parse_binance_diff(), parse_delta_l2(), parse_levels(), parse_okx_book() (+3 more)

### Community 48 - "BinanceAdapter"
Cohesion: 0.19
Nodes (7): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), buildSnapshot(), fromWireSymbol(), nextRequestId(), toWireSymbol()

### Community 49 - "LiquidityService"
Cohesion: 0.14
Nodes (3): useDepthHistory(), LiquidityService, resnapshot()

### Community 50 - "OkxBookSync"
Cohesion: 0.15
Nodes (4): BinanceBookSync, LocalBook, OkxBookSync, test_okx_sync_checks_sequence_and_multiplies_contracts()

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "session_infos"
Cohesion: 0.21
Nodes (7): accepted_beyond(), classify(), developing_state(), Profile, session_infos(), sessions(), test_sessions_have_a_state_after_the_first()

### Community 54 - "Phase 1 UX: setup scanner and chart workspace"
Cohesion: 0.22
Nodes (6): Acceptance criteria, M9 · Dashboard UI, Phase 1 UX, Rules, Screens, Reference designs

### Community 55 - "candlesticks.py"
Cohesion: 0.16
Nodes (9): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+1 more)

### Community 56 - "Architecture"
Cohesion: 0.17
Nodes (12): 1 · System at a glance, 2 · Inside the backend, 3 · Folder structure (target), 4 · Packages, 5 · Tools, 6 · Migration path from today, 7 · Scaling path (only when measured), Architecture (+4 more)

### Community 57 - "test_api.py"
Cohesion: 0.11
Nodes (9): client(), FakeSource, settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input() (+1 more)

### Community 58 - "series.py"
Cohesion: 0.18
Nodes (8): _Side, atr(), ema(), rolling_vwap(), rsi(), sma(), supertrend(), test_supertrend_flips_with_the_trend_and_vwap_weights_volume()

### Community 60 - "heatmapRender.ts"
Cohesion: 0.13
Nodes (15): DepthOut, DEPTH_HISTORY_MINUTES, DepthHistory, IDLE, LOADING, CONTRAST_QUANTILE, contrastCut(), heatIndex() (+7 more)

### Community 61 - "schema.ts"
Cohesion: 0.07
Nodes (65): ConfirmationOut, FlowSignalOut, FpBarOut, OrderflowOut, RecordOut, CellMode, DOWN, drawBigTrades() (+57 more)

### Community 62 - "LiquidityPanel.tsx"
Cohesion: 0.27
Nodes (9): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+1 more)

### Community 63 - "orderflow_service.py"
Cohesion: 0.08
Nodes (31): Analysis, Occurrence, depth_history(), levels(), occurrence(), _point(), _t(), _r() (+23 more)

### Community 64 - "test_orderflow_api.py"
Cohesion: 0.14
Nodes (5): OrderflowService, FakeTicks, test_days_on_screen_download_first(), test_orderflow_endpoint(), test_orderflow_rejects_bad_bars()

### Community 66 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (24): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+16 more)

### Community 68 - "MarketOverviewService"
Cohesion: 0.16
Nodes (4): MarketOverviewService, setState(), per(), source()

### Community 69 - "LocalBook"
Cohesion: 0.25
Nodes (4): Feed, BinanceBookSync, LocalBook, book()

### Community 70 - "product/README.md"
Cohesion: 0.18
Nodes (5): Mind map, Attribution, GreenMTM, Project context, Quick start

### Community 71 - "Socket"
Cohesion: 0.20
Nodes (4): _default_connect(), Socket, _default_connect(), Socket

### Community 72 - "test_orderflow.py"
Cohesion: 0.09
Nodes (21): auto_bar_volume(), auto_mult(), build(), nice_step(), DayData, test_minute_columns_average_samples_and_add_exchanges(), ddays(), fp5() (+13 more)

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
Cohesion: 0.20
Nodes (10): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Order-book liquidity (browser, observation only), Order flow (M10, r14: `analysis/orderflow.py`, `profile.py`, `confirmation.py`) (+2 more)

### Community 77 - "dependencies"
Cohesion: 0.18
Nodes (11): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, lightweight-charts-drawing@0.6.3, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.12.0 (+3 more)

### Community 78 - "react"
Cohesion: 0.09
Nodes (17): ConnectionStatus(), ConnectionStatusProps, LABELS, PriceRow(), Props, PriceTable(), PriceTableProps, DOT (+9 more)

### Community 79 - "useUniverseCandles.ts"
Cohesion: 0.18
Nodes (12): setWatchlist(), NO_CANDLES, researchUniverse(), UniverseCandles, RESEARCH_UNIVERSE, makeStorage(), DEFAULT_WATCHLIST, loadWatchlist() (+4 more)

### Community 80 - "schema.ts"
Cohesion: 0.06
Nodes (47): BigTradeOut, CheckOut, CoverageOut, DepthColumnOut, DepthFeedOut, FvgOut, HealthOut, LineOut (+39 more)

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

### Community 89 - "candles"
Cohesion: 0.15
Nodes (17): candles(), chop(), test_bullish_break_of_structure_and_its_order_block(), test_choch_is_the_first_break_against_the_trend(), test_demand_zone_from_base_and_departure_then_tested_held_and_broken(), test_fair_value_gap_and_fill(), test_no_base_no_zone(), test_supply_zone_mirrors_demand() (+9 more)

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

### Community 95 - "TradeRecorder"
Cohesion: 0.16
Nodes (3): DayBuffer, Feed, TradeRecorder

### Community 96 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 97 - "Phase 1 UX: setup scanner and chart workspace"
Cohesion: 0.29
Nodes (7): Acceptance criteria (real implementation), Detection scope for Phase 1, Honesty rules for pattern statistics, Phase 1 UX: setup scanner and chart workspace, Screens (simplified 2026-11-29), Visual language, What the owner wants first

### Community 98 - "package.json"
Cohesion: 0.18
Nodes (10): @types/node@^26.6.5, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, name, overrides, vite, private, type, version (+2 more)

### Community 110 - "BinanceAdapter.ts"
Cohesion: 0.06
Nodes (34): eventemitter3, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg, FundingRateEvent (+26 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.22
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "DashboardPage.tsx"
Cohesion: 0.13
Nodes (17): dayChange(), Row(), WatchlistPanel(), Band(), CHECK_SHORT, DashboardPage(), INTERVAL, Spark() (+9 more)

### Community 116 - "DeltaExchangeAdapter"
Cohesion: 0.25
Nodes (3): DeltaExchangeAdapter, normalizeDeltaSymbol(), wrapper()

### Community 118 - "useMarketOverview.ts"
Cohesion: 0.70
Nodes (3): getSnapshot(), subscribe(), useMarketOverview()

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 865 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `Series` to `Decision log`, `service.py`, `series.py`, `atr`, `CLAUDE.md: start here`, `types.py`, `PatternHit`, `1. Who sells what`, `orderflow_service.py`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `formation_volume`, `engine.py`, `orderflow_service.py`?**
  _High betweenness centrality (0.312) - this node is a cross-community bridge._
- **Are the 64 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 64 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.03125 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `MarketOverviewService`, `OkxAdapter`, `CLAUDE.md: start here`, `LiquidityService.ts`, `BinanceAdapter.ts`, `BinanceAdapter`, `LiquidityService`, `DeltaExchangeAdapter`, `marketData.ts`, `MarketOverviewService.ts`?**
  _High betweenness centrality (0.269) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07390873015873016 - nodes in this community are weakly interconnected._