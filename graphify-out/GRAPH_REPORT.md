# Graph Report - crypto_dashboard  (2026-11-29)

## Corpus Check
- 262 files · ~158,932 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: .scss 13, (none) 3, .nix 1)

## Summary
- 2609 nodes · 6782 edges · 130 communities (110 shown, 20 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 470 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2a51c7ec`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- app.py
- adapterParsing.test.ts
- test_candlesticks.py
- useAnalysisApi.ts
- Series
- MarketDataService
- MarketType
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
- Store
- OkxAdapter.ts
- PatternRows.tsx
- ChartPage.tsx
- MarketOverviewService.ts
- orderflow.py
- candles
- steps
- package.json
- profile.py
- footprint.ts
- CandleInterval
- marketData.ts
- history.py
- sampler.py
- react-router-dom
- OrderFlowPage.tsx
- compilerOptions
- FakeSocket
- mirror
- MarketOverview.tsx
- locate
- chartDisplay.ts
- depthBook.ts
- liquidityHeatmap.ts
- depth/recorder.py
- books.py
- BinanceAdapter
- LiquidityService
- LocalBook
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
- LiquidityPanel.tsx
- schemas.py
- test_orderflow_api.py
- BaseWebSocketClient
- engine.py
- marketStats.ts
- react
- LocalBook
- product/README.md
- Socket
- footprint.py
- CLAUDE.md: start here
- Roadmap: from live dashboard to trade confirmations
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.11-r13`)
- dependencies
- MarketTable.tsx
- useUniverseCandles.ts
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
- vite-plus
- confirmation.py
- OkxAdapter
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- orderflowView.ts
- BinanceAdapter.ts
- M10 · Order flow & volume (ATAS-grade, crypto)
- DashboardPage.tsx
- MarketDataService.ts
- OrderBookService.ts
- SidePanel.tsx
- DeltaExchangeAdapter
- schema.ts
- LiveMarketDataService
- Files
- client.ts
- config.py
- LiquidityService.ts
- ApiResource
- useDepthHistory.ts
- Sentiment.tsx
- useHistories.ts
- ApiResource.ts
- LiveMarketDataService.ts

## God Nodes (most connected - your core abstractions)
1. `Series` - 98 edges
2. `Decision log` - 69 edges
3. `ChartPage()` - 57 edges
4. `react` - 45 edges
5. `CandleInterval` - 45 edges
6. `PatternHit` - 42 edges
7. `BaseWebSocketClient` - 41 edges
8. `MarketType` - 40 edges
9. `Candle` - 40 edges
10. `Candle` - 39 edges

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

## Communities (130 total, 20 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (65): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+57 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.12
Nodes (25): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+17 more)

### Community 3 - "app.py"
Cohesion: 0.10
Nodes (20): PatternSpec, create_app(), analysis(), candles(), orderflow_route(), scanner(), _symbol(), _tf() (+12 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "useAnalysisApi.ts"
Cohesion: 0.21
Nodes (18): AnalysisOut, ScannerOut, IDLE, orderflowKey(), useAnalysis(), useCatalog(), useOrderflow(), useResource() (+10 more)

### Community 7 - "Series"
Cohesion: 0.10
Nodes (15): Series, random_walk(), real_eth_4h(), test_bearish_hits_are_the_bullish_rule_on_the_mirrored_series(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire() (+7 more)

### Community 9 - "MarketType"
Cohesion: 0.21
Nodes (5): OrderBookService, TradeService, ExchangeName, MarketType, tickerStatsKey()

### Community 10 - "PatternHit"
Cohesion: 0.09
Nodes (31): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+23 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.09
Nodes (32): Props, clearHeatmap(), drawDepthProfile(), drawHeatmap(), labelLayer(), C, ChartHandle, fixed() (+24 more)

### Community 12 - "Candle"
Cohesion: 0.06
Nodes (19): Candle, to_exchange_symbol(), BinanceKlines, _client(), _row(), SourceUnavailable, aggregate(), flush() (+11 more)

### Community 13 - "HistoryService.ts"
Cohesion: 0.12
Nodes (14): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, Phase 1a · Dashboard + Chart workspace in the browser ✅ (2026-11-01), CandlesOut, BACKEND_TFS, BinanceKlineRow, DEFAULT_FALLBACKS, Fallback, Fetcher (+6 more)

### Community 14 - "ts_types.py"
Cohesion: 0.36
Nodes (5): generate(), _literal(), _one_tuple(), _ts(), _wrap()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (27): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+19 more)

### Community 16 - "drawPattern.ts"
Cohesion: 0.11
Nodes (23): Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn, YFn (+15 more)

### Community 17 - "DepthRecorder"
Cohesion: 0.12
Nodes (9): DepthRecorder, resnapshot(), session(), session(), session(), Feed, _json(), SymbolBooks (+1 more)

### Community 18 - "TickerStatsService.ts"
Cohesion: 0.13
Nodes (18): Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol(), TickerStats, formatCompact() (+10 more)

### Community 19 - "overlaySettings.ts"
Cohesion: 0.13
Nodes (19): FILTERS, Flag, SHOW, Band, dedupe(), DEFAULT_OVERLAYS, HEAT_CONTRASTS, keyLevels() (+11 more)

### Community 20 - "ticks.py"
Cohesion: 0.07
Nodes (17): DayBuffer, BinanceTickArchive, build_day(), DayCache, DayData, group_trades(), infer_tick(), load_day() (+9 more)

### Community 21 - "Store"
Cohesion: 0.12
Nodes (7): _add(), _migrate(), Store, test_store_keeps_only_the_retention_window(), test_old_store_gains_the_column_and_refetches_candles(), test_short_row_has_unknown_taker_buy(), test_store_round_trips_known_and_unknown_taker_buy()

### Community 22 - "OkxAdapter.ts"
Cohesion: 0.20
Nodes (14): eventemitter3, fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, CandleListener, CandleData, INTERVAL_TO_MS (+6 more)

### Community 23 - "PatternRows.tsx"
Cohesion: 0.15
Nodes (16): CheckTags(), Found, PatternRows(), Props, TAG, whenText(), TF_COLOR, TfBadge() (+8 more)

### Community 24 - "ChartPage.tsx"
Cohesion: 0.07
Nodes (37): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators() (+29 more)

### Community 25 - "MarketOverviewService.ts"
Cohesion: 0.09
Nodes (28): getSnapshot(), subscribe(), useMarketOverview(), EVERY, Fetcher, MarketOverview, MarketOverviewService, setState() (+20 more)

### Community 26 - "orderflow.py"
Cohesion: 0.08
Nodes (30): analyze_orderflow(), atr(), big_trades(), BigTrade, _bull(), cell_floors(), describe(), detect() (+22 more)

### Community 27 - "candles"
Cohesion: 0.17
Nodes (12): Zone, _body(), detect_zones(), _is_base(), _range(), _track(), candles(), chop() (+4 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.05
Nodes (43): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1, indicatorts@2.2.2, lightweight-charts@^5.2.1, devDependencies, sass-embedded@^1.92.1 (+35 more)

### Community 30 - "profile.py"
Cohesion: 0.11
Nodes (14): accepted_beyond(), classify(), composite(), developing_state(), nodes(), Profile, profile_of(), session_infos() (+6 more)

### Community 31 - "footprint.ts"
Cohesion: 0.16
Nodes (15): drawFootprint(), Footprint, NONE, raw, useFootprint(), autoStep(), barOpen(), compactVolume() (+7 more)

### Community 32 - "CandleInterval"
Cohesion: 0.28
Nodes (3): CandleService, CandleInterval, candleKey()

### Community 33 - "marketData.ts"
Cohesion: 0.09
Nodes (24): drawBigTrades(), BigTrades, NONE, useBigTrades(), LiveCandle, NONE, useLiveCandle(), MAX_TRADES_PER_KEY (+16 more)

### Community 34 - "history.py"
Cohesion: 0.10
Nodes (10): coverage(), main(), is_at_least(), last_closed_open(), next_close(), parse_timeframe(), Coverage, History (+2 more)

### Community 35 - "sampler.py"
Cohesion: 0.22
Nodes (8): bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket(), test_nice_step_and_stable_bucket(), test_no_column_without_books()

### Community 36 - "react-router-dom"
Cohesion: 0.15
Nodes (10): react-dom@^19.1.1, react-dom, react-router-dom, App(), ChartPage, OrderFlowPage, RealTimeClock(), LINKS (+2 more)

### Community 37 - "OrderFlowPage.tsx"
Cohesion: 0.07
Nodes (25): ChartLegend(), CellMode, Layers, CARDS, HowToUse(), BAR_MS, DEFAULT, LAYER_LABEL (+17 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "FakeSocket"
Cohesion: 0.28
Nodes (3): fake_connect(), fake_fetch(), FakeSocket

### Community 40 - "mirror"
Cohesion: 0.32
Nodes (13): mirror(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror(), test_expanding_atr_passes_and_quiet_atr_fails(), test_no_look_ahead() (+5 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.13
Nodes (29): BubbleMap(), Period, CoinSearch(), Connections(), DOT, EXCHANGES, Correlation(), DataHealth() (+21 more)

### Community 42 - "locate"
Cohesion: 0.19
Nodes (12): _intact(), locate(), OrderBlock, block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time() (+4 more)

### Community 43 - "chartDisplay.ts"
Cohesion: 0.13
Nodes (25): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), usePopover(), Props, RangeBar(), utc() (+17 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.19
Nodes (12): resnapshot(), BinanceDiff, farBook(), Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels() (+4 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.22
Nodes (15): bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, liquidityPools(), mergeSamples(), midOf() (+7 more)

### Community 46 - "depth/recorder.py"
Cohesion: 0.11
Nodes (11): far_book(), _Resync, _default_connect(), Socket, book(), test_delta_snapshot_in_base_units(), test_far_book_keeps_only_levels_beyond_the_live_books(), test_minute_columns_average_samples_and_add_exchanges() (+3 more)

### Community 47 - "books.py"
Cohesion: 0.27
Nodes (8): BinanceDiff, _num(), OkxBookMsg, parse_binance_diff(), parse_delta_l2(), parse_levels(), parse_okx_book(), parse_okx_full_book()

### Community 48 - "BinanceAdapter"
Cohesion: 0.24
Nodes (5): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), nextRequestId(), toWireSymbol()

### Community 50 - "LocalBook"
Cohesion: 0.16
Nodes (6): BinanceBookSync, LocalBook, OkxBookSync, diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure()

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "orderflow_service.py"
Cohesion: 0.12
Nodes (19): OrderflowAnalysis, imbalances(), Params, SessionInfo, gap_spans(), OrderflowService, _r(), _rec() (+11 more)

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
Cohesion: 0.11
Nodes (14): _Side, ema(), rolling_vwap(), rsi(), sma(), supertrend(), detect_structure(), _order_block() (+6 more)

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.14
Nodes (21): ConfirmationOut, GapCandleOut, RecordOut, SessionOut, LatestTestCard(), NowCard(), pct(), Rec() (+13 more)

### Community 60 - "heatmapRender.ts"
Cohesion: 0.18
Nodes (11): DepthHistory, CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap() (+3 more)

### Community 61 - "drawOrderflow.ts"
Cohesion: 0.20
Nodes (23): banner(), DOWN, drawBigTrades(), drawCandleOnly(), drawCells(), drawGaps(), drawLevels(), drawModel() (+15 more)

### Community 62 - "LiquidityPanel.tsx"
Cohesion: 0.27
Nodes (9): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+1 more)

### Community 63 - "schemas.py"
Cohesion: 0.14
Nodes (20): depth_history(), health(), levels(), occurrence(), _point(), _t(), CheckOut, CoverageOut (+12 more)

### Community 64 - "test_orderflow_api.py"
Cohesion: 0.21
Nodes (6): FakeTicks, test_days_on_screen_download_first(), test_orderflow_endpoint(), test_orderflow_rejects_bad_bars(), synthetic_trades(), test_day_keeps_every_unit_of_volume()

### Community 65 - "BaseWebSocketClient"
Cohesion: 0.16
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 66 - "engine.py"
Cohesion: 0.14
Nodes (15): detect_candlesticks(), Check, checker(), check(), Checklist, Analysis, analyze(), detect_levels() (+7 more)

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (23): LABEL, ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble, BubbleInput (+15 more)

### Community 68 - "react"
Cohesion: 0.16
Nodes (16): react, formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, PriceRow(), Props (+8 more)

### Community 69 - "LocalBook"
Cohesion: 0.13
Nodes (7): Feed, pollDeep(), BinanceBookSync, LocalBook, OkxBookSync, parseOkxFullBook(), book()

### Community 70 - "product/README.md"
Cohesion: 0.22
Nodes (5): Mind map, Attribution, GreenMTM, Project context, Quick start

### Community 72 - "footprint.py"
Cohesion: 0.19
Nodes (6): auto_bar_volume(), auto_mult(), build(), nice_step(), test_bars_keep_volume_and_rows_inside_the_range(), test_volume_bars_reach_their_size()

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
Cohesion: 0.50
Nodes (4): dependencies, eventemitter3@^5.0.4, react@^19.1.1, react-router-dom@^7.12.0

### Community 78 - "MarketTable.tsx"
Cohesion: 0.29
Nodes (4): ConnectionStatus(), EXCHANGES, MarketTable(), TYPES

### Community 79 - "useUniverseCandles.ts"
Cohesion: 0.18
Nodes (12): setWatchlist(), NO_CANDLES, researchUniverse(), UniverseCandles, RESEARCH_UNIVERSE, makeStorage(), DEFAULT_WATCHLIST, loadWatchlist() (+4 more)

### Community 80 - "timeframeMapping.ts"
Cohesion: 0.10
Nodes (28): CheckOut, FvgOut, OccurrenceOut, OrderBlockOut, ZoneOut, Direction, FairValueGap, OrderBlock (+20 more)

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

### Community 96 - "vite-plus"
Cohesion: 0.10
Nodes (12): vite-plus, BinanceInfo, DeltaProducts, OkxInstruments, Source, SOURCES, SourceState, SymbolService (+4 more)

### Community 97 - "confirmation.py"
Cohesion: 0.17
Nodes (13): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), Record (+5 more)

### Community 98 - "OkxAdapter"
Cohesion: 0.16
Nodes (7): OkxAdapter, toOkxBar(), CandleSources, CanonicalSymbol, formatCanonicalSymbol(), LEVERAGED_SUFFIXES, parseOkxSymbol()

### Community 109 - "orderflowView.ts"
Cohesion: 0.16
Nodes (15): FpBarOut, OrderflowOut, setData(), Props, t(), bigCvd(), clusterStats(), CvdCandle (+7 more)

### Community 110 - "BinanceAdapter.ts"
Cohesion: 0.10
Nodes (15): BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, buildSnapshot(), CombinedStreamMsg, fromWireSymbol() (+7 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.22
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "DashboardPage.tsx"
Cohesion: 0.14
Nodes (15): dayChange(), Row(), WatchlistPanel(), Band(), CHECK_SHORT, DashboardPage(), INTERVAL, Spark() (+7 more)

### Community 113 - "MarketDataService.ts"
Cohesion: 0.20
Nodes (11): DeltaFundingRateMessage, DeltaSubscribeMsg, DeltaTradeMessage, ConnectionStatusProps, LABELS, ConnectionStatus, FundingRateEvent, ConnectionState (+3 more)

### Community 114 - "OrderBookService.ts"
Cohesion: 0.12
Nodes (12): LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityHistoryService, LiquidityLevel, MAX_LIQUIDITY_FRAMES, Bbo, BboListener, Bucket (+4 more)

### Community 115 - "SidePanel.tsx"
Cohesion: 0.29
Nodes (13): ConfirmTab(), DomTab(), pct(), RecordLine(), SidePanel(), SignalsTab(), STEP_NAME, STEP_SHORT (+5 more)

### Community 117 - "schema.ts"
Cohesion: 0.15
Nodes (12): BigTradeOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowSignalOut, HealthOut, LineOut, ModelCheckOut (+4 more)

### Community 119 - "Files"
Cohesion: 0.20
Nodes (9): Browser data flow, Endpoints used, Files, GreenMTM engine (`backend/src/greenmtm/`, Python), Pages, Project map, useHistories(), useUniverseCandles() (+1 more)

### Community 120 - "client.ts"
Cohesion: 0.27
Nodes (7): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query

### Community 122 - "config.py"
Cohesion: 0.27
Nodes (3): is_canonical(), _depth_symbols(), _universe()

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 125 - "useDepthHistory.ts"
Cohesion: 0.29
Nodes (6): DepthOut, DEPTH_HISTORY_MINUTES, IDLE, LOADING, useDepthHistory(), columnsToSamples()

### Community 126 - "Sentiment.tsx"
Cohesion: 0.48
Nodes (6): ARC, fgTone(), Gauge(), point(), Sentiment(), meanOf()

### Community 127 - "useHistories.ts"
Cohesion: 0.50
Nodes (4): EMPTY, LOADING, TfHistory, HistorySource

### Community 128 - "ApiResource.ts"
Cohesion: 0.40
Nodes (4): EMPTY, Entry, ResourceOptions, ResourceState

### Community 129 - "LiveMarketDataService.ts"
Cohesion: 0.50
Nodes (3): FundingRateSnapshot, Listener, PriceKey

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 887 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `engine.py` to `Decision log`, `app.py`, `Series`, `mirror`, `CLAUDE.md: start here`, `locate`, `PatternHit`, `1. Who sells what`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `formation_volume`, `Files`?**
  _High betweenness centrality (0.327) - this node is a cross-community bridge._
- **Are the 68 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 68 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.03076923076923077 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `OkxAdapter`, `MarketDataService`, `CLAUDE.md: start here`, `BinanceAdapter.ts`, `BinanceAdapter`, `MarketDataService.ts`, `LiquidityService`, `DeltaExchangeAdapter`, `OkxAdapter.ts`, `MarketOverviewService.ts`, `LiquidityService.ts`?**
  _High betweenness centrality (0.259) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07486338797814207 - nodes in this community are weakly interconnected._