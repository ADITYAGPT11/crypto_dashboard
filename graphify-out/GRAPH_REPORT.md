# Graph Report - crypto_dashboard  (2026-12-02)

## Corpus Check
- 270 files · ~165,806 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 19 file(s) not represented in the graph (top: .scss 14, (none) 3, .nix 1)

## Summary
- 2701 nodes · 7058 edges · 121 communities (104 shown, 17 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 510 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `78563452`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- app.py
- MarketOverviewService
- test_candlesticks.py
- Files
- Series
- CandleInterval
- PatternHit
- PriceChart.tsx
- Candle
- vite-plus
- ts_types.py
- detectionConfig.ts
- drawPattern.ts
- DepthRecorder
- TickerStatsService.ts
- overlaySettings.ts
- DayData
- Store
- marketData.ts
- ChartPage
- ChartPage.tsx
- MarketOverviewService.ts
- orderflow.py
- candles
- steps
- package.json
- softCandleSeries.ts
- orderFlow.ts
- scripts
- MarketDataService
- smc.py
- sampler.py
- react
- OrderFlowPage.tsx
- compilerOptions
- FakeSocket
- test_checklist.py
- MarketOverview.tsx
- locate
- chartDisplay.ts
- depthBook.ts
- liquidityHeatmap.ts
- depth/recorder.py
- books.py
- BinanceAdapter
- LiquidityService
- BinanceBookSync
- compilerOptions
- start.mjs
- orderflow_service.py
- Phase 1 UX: setup scanner and chart workspace
- candlesticks.py
- Architecture
- test_api.py
- numpy
- orderflowGuide.ts
- heatmapRender.ts
- drawOrderflow.ts
- PatternRows.tsx
- Liquidations.tsx
- LocalBook
- BaseWebSocketClient
- engine.py
- marketStats.ts
- PriceCell.tsx
- LocalBook
- product/README.md
- Socket
- session
- CLAUDE.md: start here
- Roadmap: from live dashboard to trade confirmations
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.11-r13`)
- dependencies
- useMarketOverview.ts
- allowScripts
- timeframeMapping.ts
- formation_volume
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
- OkxAdapter
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- orderflowView.ts
- M10 · Order flow & volume (ATAS-grade, crypto)
- DashboardPage.tsx
- BinanceAdapter.ts
- SidePanel.tsx
- adapterUnsubscribe.test.ts
- schema.ts
- LiveMarketDataService
- Project map
- useDepthHistory.ts
- LiquidityService.ts
- Sentiment.tsx
- LiveMarketDataService.ts

## God Nodes (most connected - your core abstractions)
1. `Series` - 98 edges
2. `Decision log` - 71 edges
3. `ChartPage()` - 63 edges
4. `react` - 47 edges
5. `CandleInterval` - 45 edges
6. `PatternHit` - 42 edges
7. `BaseWebSocketClient` - 41 edges
8. `OrderflowService` - 40 edges
9. `MarketType` - 40 edges
10. `Candle` - 40 edges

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

## Communities (121 total, 17 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (65): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout, 2026-11-01 · One context system: `CLAUDE.md` + `docs/`; `agent-docs/` folded in and deleted (+57 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (35): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+27 more)

### Community 3 - "app.py"
Cohesion: 0.06
Nodes (45): PatternSpec, create_app(), analysis(), candles(), depth_history(), health(), orderflow_route(), scanner() (+37 more)

### Community 4 - "MarketOverviewService"
Cohesion: 0.17
Nodes (4): MarketOverviewService, setState(), per(), source()

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "Files"
Cohesion: 0.11
Nodes (25): Files, AnalysisOut, ScannerOut, IDLE, orderflowKey(), useAnalysis(), useCatalog(), useOrderflow() (+17 more)

### Community 7 - "Series"
Cohesion: 0.10
Nodes (15): Series, random_walk(), real_eth_4h(), snapshot(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire() (+7 more)

### Community 9 - "CandleInterval"
Cohesion: 0.21
Nodes (6): 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, CandleService, OrderBookService, CandleInterval, ExchangeName, MarketType

### Community 10 - "PatternHit"
Cohesion: 0.09
Nodes (27): bull_flags(), _bullish(), cups_with_handle(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders(), _not_rising() (+19 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.08
Nodes (26): Props, C, ChartHandle, fixed(), histColor(), IndicatorAction, IndicatorSeries, Layers (+18 more)

### Community 12 - "Candle"
Cohesion: 0.06
Nodes (16): Candle, to_exchange_symbol(), BinanceKlines, _client(), _row(), SourceUnavailable, History, _ms() (+8 more)

### Community 13 - "vite-plus"
Cohesion: 0.07
Nodes (20): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, Phase 1a · Dashboard + Chart workspace in the browser ✅ (2026-11-01), vite-plus, CandlesOut, EMPTY, LOADING, TfHistory, BACKEND_TFS (+12 more)

### Community 14 - "ts_types.py"
Cohesion: 0.36
Nodes (4): _literal(), _one_tuple(), _ts(), _wrap()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (26): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+18 more)

### Community 16 - "drawPattern.ts"
Cohesion: 0.11
Nodes (24): Align, drawPattern(), label(), LabelLayer, labelLayer(), pillRect(), softPill(), XFn (+16 more)

### Community 17 - "DepthRecorder"
Cohesion: 0.16
Nodes (5): DepthRecorder, Feed, SymbolBooks, now(), run()

### Community 18 - "TickerStatsService.ts"
Cohesion: 0.16
Nodes (12): Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol(), TickerStats, tickerStatsKey() (+4 more)

### Community 19 - "overlaySettings.ts"
Cohesion: 0.11
Nodes (23): FILTERS, Flag, SHOW, FairValueGap, OrderBlock, HeatContrast, Band, dedupe() (+15 more)

### Community 20 - "DayData"
Cohesion: 0.06
Nodes (19): BinanceTickArchive, build_day(), DayCache, DayData, group_trades(), infer_tick(), load_day(), parse_aggtrades_csv() (+11 more)

### Community 21 - "Store"
Cohesion: 0.11
Nodes (7): Coverage, _month_starts(), _migrate(), Store, test_store_keeps_only_the_retention_window(), test_old_store_gains_the_column_and_refetches_candles(), test_store_round_trips_known_and_unknown_taker_buy()

### Community 22 - "marketData.ts"
Cohesion: 0.10
Nodes (23): fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, toOkxBar(), LiveCandle, NONE, useLiveCandle() (+15 more)

### Community 23 - "ChartPage"
Cohesion: 0.14
Nodes (12): ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays(), setViewTf() (+4 more)

### Community 24 - "ChartPage.tsx"
Cohesion: 0.08
Nodes (32): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, FLOW_QUERY, FLOW_TFS, DrawingToolbar(), TOOLS, Icon(), P (+24 more)

### Community 25 - "MarketOverviewService.ts"
Cohesion: 0.20
Nodes (20): EVERY, Fetcher, MarketOverview, Source, SourceKey, SourceState, FearGreed, FuturesTicker (+12 more)

### Community 26 - "orderflow.py"
Cohesion: 0.04
Nodes (64): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+56 more)

### Community 27 - "candles"
Cohesion: 0.17
Nodes (12): Zone, _body(), detect_zones(), _is_base(), _range(), _track(), candles(), chop() (+4 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.11
Nodes (22): devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, vite-plus@1.3.0 (+14 more)

### Community 30 - "softCandleSeries.ts"
Cohesion: 0.17
Nodes (12): faceGradient(), SOFT_COLORS, SoftCandleData, SoftCandleRenderer, Target, Rect, SoftCandleGeometry, softCandleGeometry() (+4 more)

### Community 31 - "orderFlow.ts"
Cohesion: 0.11
Nodes (23): drawBigTrades(), drawFootprint(), Footprint, NONE, raw, useFootprint(), autoStep(), barOpen() (+15 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "MarketDataService"
Cohesion: 0.10
Nodes (14): BigTrades, NONE, useBigTrades(), NONE, useLiveTrades(), MarketDataService, onStatus(), MAX_TRADES_PER_KEY (+6 more)

### Community 34 - "smc.py"
Cohesion: 0.24
Nodes (7): detect_structure(), _order_block(), _track_block(), FairValueGap, StructureBreak, test_bullish_break_of_structure_and_its_order_block(), test_choch_is_the_first_break_against_the_trend()

### Community 35 - "sampler.py"
Cohesion: 0.19
Nodes (11): _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket(), book() (+3 more)

### Community 36 - "react"
Cohesion: 0.08
Nodes (24): react, react-router-dom, App(), ChartPage, OrderFlowPage, RealTimeClock(), ConnectionStatus(), ConnectionStatusProps (+16 more)

### Community 37 - "OrderFlowPage.tsx"
Cohesion: 0.08
Nodes (25): RecordOut, ChartLegend(), CellMode, CARDS, HowToUse(), LearnCoach(), pct(), BAR_MS (+17 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "FakeSocket"
Cohesion: 0.28
Nodes (3): fake_connect(), fake_fetch(), FakeSocket

### Community 40 - "test_checklist.py"
Cohesion: 0.25
Nodes (15): Check, checker(), check(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror() (+7 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.15
Nodes (22): BubbleMap(), Period, CoinSearch(), Connections(), Correlation(), signed(), tone(), cls() (+14 more)

### Community 42 - "locate"
Cohesion: 0.19
Nodes (12): _intact(), locate(), OrderBlock, block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time() (+4 more)

### Community 43 - "chartDisplay.ts"
Cohesion: 0.13
Nodes (24): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), usePopover(), Props, RangeBar(), utc() (+16 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.23
Nodes (10): BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels(), parseOkxBook() (+2 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.20
Nodes (18): 2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST, farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), columnsToSamples(), HEAT_WINDOW (+10 more)

### Community 46 - "depth/recorder.py"
Cohesion: 0.07
Nodes (11): generate(), main(), is_canonical(), _depth_symbols(), _universe(), _Resync, _default_connect(), Socket (+3 more)

### Community 47 - "books.py"
Cohesion: 0.19
Nodes (12): BinanceDiff, _num(), OkxBookMsg, OkxBookSync, parse_binance_diff(), parse_delta_l2(), parse_levels(), parse_okx_book() (+4 more)

### Community 48 - "BinanceAdapter"
Cohesion: 0.27
Nodes (5): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), nextRequestId(), toWireSymbol()

### Community 50 - "BinanceBookSync"
Cohesion: 0.24
Nodes (4): BinanceBookSync, diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure()

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "orderflow_service.py"
Cohesion: 0.07
Nodes (30): Record, imbalances(), Params, _day_of(), gap_spans(), OrderflowService, _r(), _rec() (+22 more)

### Community 54 - "Phase 1 UX: setup scanner and chart workspace"
Cohesion: 0.12
Nodes (13): Acceptance criteria, M9 · Dashboard UI, Phase 1 UX, Rules, Screens, Acceptance criteria (real implementation), Detection scope for Phase 1, Honesty rules for pattern statistics (+5 more)

### Community 55 - "candlesticks.py"
Cohesion: 0.16
Nodes (8): _Bars, _bullish(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer(), _morning_star()

### Community 56 - "Architecture"
Cohesion: 0.15
Nodes (12): 1 · System at a glance, 2 · Inside the backend, 3 · Folder structure (target), 4 · Packages, 5 · Tools, 6 · Migration path from today, 7 · Scaling path (only when measured), Architecture (+4 more)

### Community 57 - "test_api.py"
Cohesion: 0.21
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 58 - "numpy"
Cohesion: 0.23
Nodes (7): _Side, ema(), rolling_vwap(), rsi(), sma(), supertrend(), test_supertrend_flips_with_the_trend_and_vwap_weights_volume()

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.12
Nodes (20): SessionOut, LatestTestCard(), NowCard(), pct(), Rec(), SimplePanel(), StepDots(), time() (+12 more)

### Community 60 - "heatmapRender.ts"
Cohesion: 0.18
Nodes (11): DepthHistory, CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap() (+3 more)

### Community 61 - "drawOrderflow.ts"
Cohesion: 0.15
Nodes (29): clearHeatmap(), drawDepthProfile(), drawHeatmap(), drawOverlay(), x(), xAt(), banner(), DOWN (+21 more)

### Community 62 - "PatternRows.tsx"
Cohesion: 0.11
Nodes (22): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+14 more)

### Community 63 - "Liquidations.tsx"
Cohesion: 0.38
Nodes (8): DataHealth(), DOT, ago(), clock(), usdCompact(), Liquidations(), WINDOWS, sumLiquidations()

### Community 64 - "LocalBook"
Cohesion: 0.31
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 65 - "BaseWebSocketClient"
Cohesion: 0.16
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 66 - "engine.py"
Cohesion: 0.20
Nodes (16): detect_candlesticks(), detect_chart_patterns(), Checklist, Analysis, analyze(), detect_levels(), detect_patterns(), Occurrence (+8 more)

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (23): LABEL, ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble, BubbleInput (+15 more)

### Community 68 - "PriceCell.tsx"
Cohesion: 0.11
Nodes (23): formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness(), useLiveFundingRate() (+15 more)

### Community 69 - "LocalBook"
Cohesion: 0.13
Nodes (7): Feed, pollDeep(), BinanceBookSync, LocalBook, OkxBookSync, parseOkxFullBook(), book()

### Community 70 - "product/README.md"
Cohesion: 0.22
Nodes (5): Mind map, Attribution, GreenMTM, Project context, Quick start

### Community 72 - "session"
Cohesion: 0.29
Nodes (3): session(), session(), _json()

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
Cohesion: 0.18
Nodes (10): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Order-book liquidity (browser, observation only), Order flow (M10, r14: `analysis/orderflow.py`, `profile.py`, `confirmation.py`) (+2 more)

### Community 77 - "dependencies"
Cohesion: 0.20
Nodes (10): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.12.0, indicatorts (+2 more)

### Community 78 - "useMarketOverview.ts"
Cohesion: 0.70
Nodes (3): getSnapshot(), subscribe(), useMarketOverview()

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "timeframeMapping.ts"
Cohesion: 0.13
Nodes (21): CheckOut, OccurrenceOut, Direction, PatternId, SetupLocation, VolumeProfile, Zone, barAt() (+13 more)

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
Cohesion: 0.32
Nodes (9): rows_of(), sweeps(), test_a_low_already_taken_cannot_be_swept_again(), test_a_one_tick_poke_is_not_enough(), test_a_wick_through_the_low_closing_back_above_is_a_sweep(), test_bearish_sweep_is_the_mirror(), test_closing_below_the_low_is_a_break_not_a_sweep(), test_only_an_obvious_low_counts() (+1 more)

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

### Community 95 - "TradeRecorder"
Cohesion: 0.06
Nodes (16): Job, Sink, TickBackfill, DayBuffer, Feed, TradeRecorder, FakeRest, live() (+8 more)

### Community 109 - "orderflowView.ts"
Cohesion: 0.17
Nodes (14): setData(), cv(), t(), bigCvd(), clusterStats(), CvdCandle, cvdCandles(), mergeLiveTrades() (+6 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.22
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "DashboardPage.tsx"
Cohesion: 0.09
Nodes (27): setWatchlist(), dayChange(), Row(), WatchlistPanel(), Band(), CHECK_SHORT, DashboardPage(), INTERVAL (+19 more)

### Community 114 - "BinanceAdapter.ts"
Cohesion: 0.06
Nodes (33): eventemitter3, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, buildSnapshot(), CombinedStreamMsg (+25 more)

### Community 115 - "SidePanel.tsx"
Cohesion: 0.18
Nodes (16): FlowSignalOut, FlowPanel(), tradedToday(), ConfirmTab(), DomTab(), pct(), RecordLine(), SidePanel() (+8 more)

### Community 116 - "adapterUnsubscribe.test.ts"
Cohesion: 0.21
Nodes (4): DeltaExchangeAdapter, normalizeDeltaSymbol(), BaseWSOptions, Listener

### Community 117 - "schema.ts"
Cohesion: 0.10
Nodes (22): BackfillOut, BigTradeOut, ConfirmationOut, CoverageOut, DepthColumnOut, DepthFeedOut, FpBarOut, FvgOut (+14 more)

### Community 119 - "Project map"
Cohesion: 0.40
Nodes (4): Browser data flow, Endpoints used, Pages, Project map

### Community 120 - "useDepthHistory.ts"
Cohesion: 0.16
Nodes (12): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query, DepthOut (+4 more)

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 126 - "Sentiment.tsx"
Cohesion: 0.48
Nodes (6): ARC, fgTone(), Gauge(), point(), Sentiment(), meanOf()

### Community 129 - "LiveMarketDataService.ts"
Cohesion: 0.50
Nodes (3): FundingRateSnapshot, Listener, PriceKey

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 920 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `engine.py` to `Decision log`, `app.py`, `Series`, `test_checklist.py`, `CLAUDE.md: start here`, `locate`, `PatternHit`, `1. Who sells what`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `formation_volume`, `DayData`?**
  _High betweenness centrality (0.300) - this node is a cross-community bridge._
- **Are the 68 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 68 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.03076923076923077 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `OkxAdapter`, `PriceCell.tsx`, `MarketOverviewService`, `CLAUDE.md: start here`, `BinanceAdapter`, `LiquidityService`, `BinanceAdapter.ts`, `adapterUnsubscribe.test.ts`, `marketData.ts`, `MarketOverviewService.ts`, `LiquidityService.ts`?**
  _High betweenness centrality (0.239) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07390873015873016 - nodes in this community are weakly interconnected._