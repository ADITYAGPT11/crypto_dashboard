# Graph Report - crypto_dashboard  (2026-12-03)

## Corpus Check
- 316 files · ~206,522 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 24 file(s) not represented in the graph (top: .scss 20, (none) 3, .gz 1)

## Summary
- 3354 nodes · 9258 edges · 146 communities (113 shown, 33 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 773 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `576b3f29`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- SymbolSearch.tsx
- measure
- pooled.py
- test_candlesticks.py
- Files
- mirror
- feeds/venues.py
- app.py
- PatternHit
- PriceChart.tsx
- Candle
- CandleInterval
- config.py
- detectionConfig.ts
- timeframeMapping.ts
- FakeSocket
- PriceCell.tsx
- profile.py
- ticks.py
- Store
- marketData.ts
- test_orderflow.py
- ChartPage.tsx
- MarketOverviewService.ts
- confirmation.py
- setupDesk.ts
- steps
- package.json
- softCandleSeries.ts
- footprint.ts
- scripts
- candlesticks.py
- chartDisplay.ts
- depth/recorder.py
- react-router-dom
- flowFeed.ts
- compilerOptions
- DepthRecorder
- test_checklist.py
- MarketOverview.tsx
- Series
- books.py
- depthBook.ts
- liquidityHeatmap.ts
- OrderflowService
- orderflowReads.ts
- LocalBook
- LiquidityService
- test_verify.py
- compilerOptions
- start.mjs
- schemas.py
- BaseWebSocketClient
- FlowCollector
- Architecture
- test_api.py
- numpy
- orderflowGuide.ts
- BookSample
- FootprintChart.tsx
- PatternRows.tsx
- orderFlow.ts
- Hub
- CandleInterval
- MarketOverviewService
- marketStats.ts
- service.py
- LocalBook
- Project map
- Socket
- test_options.py
- test_gapfill.py
- Roadmap
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.12-r17`)
- dependencies
- BinanceBookSync
- allowScripts
- pathlib
- _json
- indicators.ts
- Project status
- BinanceAdapter
- binance.py
- follow_through
- Product overview
- DayBuffer
- Tooling: what to use and when
- SoftCandleSeries
- OptionOi
- drawPattern.ts
- options_service.py
- TradeRecorder
- OkxAdapter
- ChartPage
- MarketDataService
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- locate
- CLAUDE.md: start here
- M10 · Order flow & volume (ATAS-grade, crypto)
- react
- feeds/collector.py
- BinanceAdapter.ts
- OrderFlowPage.tsx
- create_app
- schema.ts
- LiveMarketDataService
- OptionsStore
- BinanceKlines
- symbolSearch.ts
- LiquidityService.ts
- GreenMTM
- MarketTable.tsx
- OrderFlowGuide.tsx
- FakeSocket
- .get
- SymbolService.ts
- Feed
- FlowService
- formation_volume
- .okx
- SymbolService
- Socket
- LiveMarketDataService.ts
- _Resync

## God Nodes (most connected - your core abstractions)
1. `Series` - 121 edges
2. `Decision log` - 78 edges
3. `ChartPage()` - 65 edges
4. `create_app()` - 59 edges
5. `react` - 49 edges
6. `Out` - 48 edges
7. `Candle` - 47 edges
8. `CandleInterval` - 47 edges
9. `Store` - 46 edges
10. `PatternHit` - 45 edges

## Surprising Connections (you probably didn't know these)
- `2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts` --references--> `OrderBookService`  [INFERRED]
  docs/context/DECISIONS.md → src/services/OrderBookService.ts
- `2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted` --references--> `analyze()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST` --references--> `farBook()`  [INFERRED]
  docs/context/DECISIONS.md → src/utils/depthBook.ts
- `2026-11-29 · Order flow (M10): own page, engine-side ticks, measured model` --references--> `analyze_orderflow()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `History` --references--> `FlowService`  [INFERRED]
  docs/context/STATUS.md → src/services/FlowService.ts

## Import Cycles
- None detected.

## Communities (146 total, 33 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (73): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+65 more)

### Community 1 - "path"
Cohesion: 0.05
Nodes (41): candles(), path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom (+33 more)

### Community 2 - "SymbolSearch.tsx"
Cohesion: 0.16
Nodes (13): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+5 more)

### Community 3 - "measure"
Cohesion: 0.14
Nodes (20): wilson(), _call_side(), grid_step(), known_walls(), measure(), _rec(), Touch, WallSnap (+12 more)

### Community 4 - "pooled.py"
Cohesion: 0.05
Nodes (33): Record, _rec(), research(), last_closed_open(), Coverage, History, _month_starts(), _ms() (+25 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "Files"
Cohesion: 0.12
Nodes (26): Files, ScannerOut, IDLE, orderflowKey(), useAnalysis(), useCatalog(), useOptions(), useOrderflow() (+18 more)

### Community 7 - "mirror"
Cohesion: 0.10
Nodes (13): real_eth_4h(), snapshot(), test_matches_golden_snapshot(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire(), test_labels_name_the_part_they_sit_on() (+5 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.14
Nodes (37): Funding, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse(), parse() (+29 more)

### Community 9 - "app.py"
Cohesion: 0.10
Nodes (10): flow_stream(), is_canonical(), _depth_symbols(), _universe(), test_recorder_adds_up_all_five_exchanges(), test_collector_reads_frames_into_the_hub_and_resubscribes(), test_flow_api_history_and_stream(), test_flow_stream_pushes_the_combined_live_book() (+2 more)

### Community 10 - "PatternHit"
Cohesion: 0.10
Nodes (28): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+20 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.10
Nodes (24): labelLayer(), C, ChartHandle, fixed(), histColor(), IndicatorAction, LegendRow(), mainSeriesFor() (+16 more)

### Community 12 - "Candle"
Cohesion: 0.13
Nodes (8): Candle, SourceUnavailable, MinuteSource, aggregate(), flush(), FakeSource, test_aggregate_taker_delta_and_unknown(), FakeOkx

### Community 13 - "CandleInterval"
Cohesion: 0.08
Nodes (24): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, CandlesOut, EMPTY, LOADING, TfHistory, LiveCandle, NONE, useLiveCandle() (+16 more)

### Community 14 - "config.py"
Cohesion: 0.16
Nodes (9): generate(), _literal(), _one_tuple(), _ts(), _wrap(), _cell(), main(), parse_timeframe() (+1 more)

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (27): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+19 more)

### Community 16 - "timeframeMapping.ts"
Cohesion: 0.07
Nodes (44): CheckOut, FvgOut, OrderBlockOut, ZoneOut, FILTERS, Flag, SHOW, Direction (+36 more)

### Community 17 - "FakeSocket"
Cohesion: 0.31
Nodes (4): fake_connect(), connect(), fake_fetch(), FakeSocket

### Community 18 - "PriceCell.tsx"
Cohesion: 0.09
Nodes (29): formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness(), useLiveFundingRate() (+21 more)

### Community 19 - "profile.py"
Cohesion: 0.08
Nodes (17): accepted_beyond(), classify(), developing_state(), nodes(), Profile, profile_of(), session_infos(), sessions() (+9 more)

### Community 20 - "ticks.py"
Cohesion: 0.08
Nodes (12): BinanceTickArchive, build_day(), DayCache, DayData, load_day(), parse_aggtrades_csv(), save_day(), Trades (+4 more)

### Community 21 - "Store"
Cohesion: 0.16
Nodes (5): _migrate(), Store, test_store_keeps_only_the_retention_window(), test_old_store_gains_the_column_and_refetches_candles(), test_store_round_trips_known_and_unknown_taker_buy()

### Community 22 - "marketData.ts"
Cohesion: 0.07
Nodes (29): eventemitter3, DeltaFundingRateMessage, DeltaSubscribeMsg, DeltaTradeMessage, ConnectionStatusProps, LABELS, NONE, LIQUIDITY_RECORD_INTERVAL_MS (+21 more)

### Community 23 - "test_orderflow.py"
Cohesion: 0.09
Nodes (20): imbalances(), build(), group_trades(), infer_tick(), _bar(), fp5(), _key(), test_absorption_on_a_crafted_low() (+12 more)

### Community 24 - "ChartPage.tsx"
Cohesion: 0.09
Nodes (25): react, CATEGORIES, IndicatorsDialog(), IndicatorSettings(), reset(), Modal(), IndicatorSeries, FlowPanel() (+17 more)

### Community 25 - "MarketOverviewService.ts"
Cohesion: 0.19
Nodes (21): vite-plus, EVERY, Fetcher, MarketOverview, Source, SourceKey, SourceState, FearGreed (+13 more)

### Community 26 - "confirmation.py"
Cohesion: 0.08
Nodes (34): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+26 more)

### Community 27 - "setupDesk.ts"
Cohesion: 0.08
Nodes (47): AnalysisOut, OccurrenceOut, RecordOut, ResearchGroupOut, ResearchOut, VerificationOut, CHECK_ICON, DeskSetup (+39 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.11
Nodes (22): devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, vite-plus@1.3.0 (+14 more)

### Community 30 - "softCandleSeries.ts"
Cohesion: 0.21
Nodes (11): faceGradient(), SOFT_COLORS, SoftCandleData, Target, Rect, SoftCandleGeometry, softCandleGeometry(), SoftCandleInput (+3 more)

### Community 31 - "footprint.ts"
Cohesion: 0.14
Nodes (16): drawFootprint(), Footprint, NONE, raw, useFootprint(), useLiveTrades(), autoStep(), barOpen() (+8 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "candlesticks.py"
Cohesion: 0.16
Nodes (9): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+1 more)

### Community 34 - "chartDisplay.ts"
Cohesion: 0.09
Nodes (39): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, FLOW_QUERY, FLOW_TFS, ChartToolbar(), LayerFlag, LAYERS, LiveBadge() (+31 more)

### Community 35 - "depth/recorder.py"
Cohesion: 0.16
Nodes (12): LiveBook, _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket() (+4 more)

### Community 36 - "react-router-dom"
Cohesion: 0.13
Nodes (12): react-router-dom, App(), ChartPage, OrderFlowPage, RealTimeClock(), Connections(), DOT, EXCHANGES (+4 more)

### Community 37 - "flowFeed.ts"
Cohesion: 0.07
Nodes (40): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query, FlowLiqOut (+32 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "DepthRecorder"
Cohesion: 0.20
Nodes (6): DepthRecorder, resnapshot(), session(), SymbolBooks, now(), run()

### Community 40 - "test_checklist.py"
Cohesion: 0.26
Nodes (14): checker(), mirror(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror(), test_expanding_atr_passes_and_quiet_atr_fails() (+6 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.12
Nodes (34): BubbleMap(), Period, CoinSearch(), Correlation(), DataHealth(), DOT, ago(), clock() (+26 more)

### Community 42 - "Series"
Cohesion: 0.09
Nodes (19): detect_levels(), detect_fvgs(), detect_structure(), _order_block(), _track_block(), _is_pivot(), swing_highs(), FairValueGap (+11 more)

### Community 43 - "books.py"
Cohesion: 0.22
Nodes (10): BinanceDiff, _num(), OkxBookMsg, parse_binance_diff(), parse_bybit_book(), parse_delta_l2(), parse_levels(), parse_okx_book() (+2 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.18
Nodes (13): resnapshot(), pollDeep(), BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels() (+5 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.19
Nodes (16): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, liquidityPools(), mergeSamples() (+8 more)

### Community 46 - "OrderflowService"
Cohesion: 0.11
Nodes (18): _day_of(), gap_spans(), OrderflowService, _r(), _rec(), BackfillOut, BigTradeOut, ConfirmationOut (+10 more)

### Community 47 - "orderflowReads.ts"
Cohesion: 0.10
Nodes (41): FlowVenueOut, FpBarOut, OrderflowOut, Props, Funding, Liq, liqBubbles(), liqTotals() (+33 more)

### Community 48 - "LocalBook"
Cohesion: 0.23
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 50 - "test_verify.py"
Cohesion: 0.12
Nodes (21): first_moves(), Result, _run(), tally(), add(), part(), Tally, rec() (+13 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "schemas.py"
Cohesion: 0.09
Nodes (30): levels(), occurrence(), _point(), record(), _t(), verification(), _rec(), wall_record() (+22 more)

### Community 54 - "BaseWebSocketClient"
Cohesion: 0.09
Nodes (7): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, DeltaExchangeAdapter, normalizeDeltaSymbol(), BaseWebSocketClient, wrapper(), BaseWSOptions, Listener

### Community 55 - "FlowCollector"
Cohesion: 0.12
Nodes (14): _book_frame(), bucket(), history(), _status_frame(), stream(), tick(), venue_status(), FlowLiqOut (+6 more)

### Community 56 - "Architecture"
Cohesion: 0.40
Nodes (4): Architecture, Grow only when measured, Stack, System at a glance

### Community 57 - "test_api.py"
Cohesion: 0.23
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 58 - "numpy"
Cohesion: 0.10
Nodes (21): Check, check(), Checklist, _Side, Analysis, analyze(), detect_patterns(), Occurrence (+13 more)

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.13
Nodes (22): GapCandleOut, SessionOut, ChartLegend(), LegendShow, LatestTestCard(), NowCard(), pct(), Rec() (+14 more)

### Community 60 - "BookSample"
Cohesion: 0.12
Nodes (17): DepthOut, DEPTH_HISTORY_MINUTES, DepthHistory, IDLE, LOADING, useDepthHistory(), CONTRAST_QUANTILE, contrastCut() (+9 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.12
Nodes (40): ConfirmationOut, clearHeatmap(), drawDepthProfile(), drawHeatmap(), banner(), CellMode, DOWN, drawBigTrades() (+32 more)

### Community 62 - "PatternRows.tsx"
Cohesion: 0.13
Nodes (18): CheckTags(), Found, PatternRows(), Props, TAG, whenText(), TF_COLOR, TfBadge() (+10 more)

### Community 63 - "orderFlow.ts"
Cohesion: 0.15
Nodes (14): drawBigTrades(), BigTrades, NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions (+6 more)

### Community 64 - "Hub"
Cohesion: 0.11
Nodes (10): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price() (+2 more)

### Community 65 - "CandleInterval"
Cohesion: 0.15
Nodes (8): CandleService, LiquidityHistoryService, OrderBookService, CandleInterval, candleKey(), ExchangeName, MarketType, tickerStatsKey()

### Community 66 - "MarketOverviewService"
Cohesion: 0.14
Nodes (7): getSnapshot(), subscribe(), useMarketOverview(), MarketOverviewService, setState(), per(), source()

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (23): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+15 more)

### Community 68 - "service.py"
Cohesion: 0.11
Nodes (13): coverage(), AnalysisOut, CandlesOut, CatalogOut, PatternOut, ScannerItemOut, ScannerOut, BadRequest (+5 more)

### Community 69 - "LocalBook"
Cohesion: 0.25
Nodes (4): Feed, BinanceBookSync, LocalBook, book()

### Community 70 - "Project map"
Cohesion: 0.40
Nodes (4): Browser data flow, Endpoints used, Pages, Project map

### Community 72 - "test_options.py"
Cohesion: 0.12
Nodes (17): profile(), select(), spot_estimate(), Strike, walls(), Walls, wall_points(), oi() (+9 more)

### Community 73 - "test_gapfill.py"
Cohesion: 0.20
Nodes (6): Fill, GapFiller, Down, Okx, test_endpoint_adds_gap_candles(), test_filler_falls_back_to_okx_and_caches()

### Community 74 - "Roadmap"
Cohesion: 0.29
Nodes (7): Parking lot (ideas, not scheduled), Phase 1 · The pieces ✅ (2026-10 → 2026-12-02), Phase 2 · One advanced tool ✅ (2026-12-03; two items left), Phase 3 · Measure for real ✅ (2026-12-03), Phase 4 · Forward record + alerts (next), Phase 5 · Risk + confirmations, Roadmap

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.12-r17`)"
Cohesion: 0.13
Nodes (15): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Double confirmation (r17: `analysis/follow_through.py`), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Options call / put walls (M10, r15: `analysis/options.py`) (+7 more)

### Community 77 - "dependencies"
Cohesion: 0.20
Nodes (10): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6, indicatorts (+2 more)

### Community 78 - "BinanceBookSync"
Cohesion: 0.19
Nodes (6): BinanceBookSync, OkxBookSync, diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure(), test_okx_sync_checks_sequence_and_multiplies_contracts()

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "pathlib"
Cohesion: 0.14
Nodes (10): BybitBookMsg, BybitBookSync, CoinbaseBookMsg, CoinbaseBookSync, parse_coinbase_book(), test_bybit_gap_means_resync_and_deltas_wait_for_a_snapshot(), test_bybit_snapshot_then_consecutive_deltas(), test_coinbase_changes_set_and_remove_levels() (+2 more)

### Community 81 - "_json"
Cohesion: 0.18
Nodes (5): session(), session(), session(), session(), _json()

### Community 82 - "indicators.ts"
Cohesion: 0.24
Nodes (15): aligned(), atr(), CandleLike, ema(), emaSeries(), macd(), MacdPoint, rsi() (+7 more)

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-12-03), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

### Community 84 - "BinanceAdapter"
Cohesion: 0.25
Nodes (5): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), nextRequestId(), toWireSymbol()

### Community 85 - "binance.py"
Cohesion: 0.19
Nodes (4): _client(), _row(), test_rest_and_archive_rows_parse_taker_buy(), test_short_row_has_unknown_taker_buy()

### Community 87 - "follow_through"
Cohesion: 0.25
Nodes (12): follow_through(), FollowThrough, hit(), series(), test_a_close_beyond_on_low_volume_does_not_count(), test_a_close_through_the_pattern_extreme_first_invalidates(), test_a_confirmation_after_the_window_is_too_late(), test_a_wick_through_is_not_a_close() (+4 more)

### Community 88 - "Product overview"
Cohesion: 0.33
Nodes (6): Glossary, Modules, Product overview, Product principles, The tool today: one chart, one desk, What we're building

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 92 - "OptionOi"
Cohesion: 0.15
Nodes (19): OptionOi, bybit(), parse(), delta(), parse(), deribit(), parse(), _deribit_rows() (+11 more)

### Community 93 - "drawPattern.ts"
Cohesion: 0.11
Nodes (23): Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn, YFn (+15 more)

### Community 94 - "options_service.py"
Cohesion: 0.09
Nodes (10): PatternSpec, options(), OptionsOut, OptionStrikeOut, OptionVenueOut, OptionWallPointOut, Coin, now_ms() (+2 more)

### Community 95 - "TradeRecorder"
Cohesion: 0.07
Nodes (16): Job, Sink, TickBackfill, Feed, TradeRecorder, FakeRest, live(), test_as_of_is_newest_recorded_trade() (+8 more)

### Community 96 - "OkxAdapter"
Cohesion: 0.14
Nodes (12): fetchOkxCandlePage(), fetchOkxHistory(), OkxAdapter, OkxMessage, OkxTickerRow, toOkxBar(), CandleListener, CandleSources (+4 more)

### Community 97 - "ChartPage"
Cohesion: 0.11
Nodes (15): ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays(), setViewTf() (+7 more)

### Community 109 - "locate"
Cohesion: 0.21
Nodes (11): _intact(), locate(), block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time(), test_zone_broken_before_confirmation_does_not_count() (+3 more)

### Community 110 - "CLAUDE.md: start here"
Cohesion: 0.22
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.25
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "react"
Cohesion: 0.07
Nodes (34): Chip(), Explain(), Tone, setWatchlist(), duration(), historyText(), LiquidityPanel(), money() (+26 more)

### Community 113 - "feeds/collector.py"
Cohesion: 0.17
Nodes (6): _default_connect(), Socket, Minute, Liquidation, FlowStore, test_store_round_trip()

### Community 114 - "BinanceAdapter.ts"
Cohesion: 0.10
Nodes (21): BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, buildSnapshot(), CombinedStreamMsg, fromWireSymbol() (+13 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.06
Nodes (45): BookShares(), BAR_MS, BOOK_EXCHANGES, DEFAULT, hm(), NO_CANDLES, OrderFlowPage(), patch() (+37 more)

### Community 116 - "create_app"
Cohesion: 0.17
Nodes (16): create_app(), analysis(), candles(), depth_history(), flow_history(), health(), options_record(), options_route() (+8 more)

### Community 117 - "schema.ts"
Cohesion: 0.07
Nodes (36): BackfillOut, BigTradeOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut, FlowSignalOut, FollowOut (+28 more)

### Community 119 - "OptionsStore"
Cohesion: 0.16
Nodes (9): WallRecords, OptionsStore, WallPoint, fake_fetch(), frozen(), test_one_venue_failing_never_blocks_the_others(), test_options_endpoint(), test_options_off() (+1 more)

### Community 120 - "BinanceKlines"
Cohesion: 0.19
Nodes (3): to_exchange_symbol(), BinanceKlines, test_binance_minutes_one_page()

### Community 122 - "symbolSearch.ts"
Cohesion: 0.20
Nodes (12): baseOf(), groupListings(), highlight(), matchRank(), ParsedQuery, parseQuery(), placeholderRows(), QUOTES (+4 more)

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "GreenMTM"
Cohesion: 0.50
Nodes (4): Attribution, GreenMTM, Project context, Quick start

### Community 125 - "MarketTable.tsx"
Cohesion: 0.18
Nodes (8): ConnectionStatus(), PriceRow(), Props, PriceTable(), PriceTableProps, EXCHANGES, MarketTable(), TYPES

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.22
Nodes (9): LIMITS, OrderFlowGuide(), TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic() (+1 more)

### Community 128 - ".get"
Cohesion: 0.18
Nodes (3): WallRecord, _Coin, OkxCandles

### Community 129 - "SymbolService.ts"
Cohesion: 0.17
Nodes (8): BinanceInfo, DeltaProducts, OkxInstruments, Source, SOURCES, SourceState, QUOTE, SearchExchange

### Community 137 - "SymbolService"
Cohesion: 0.28
Nodes (3): SymbolService, Listing, isLeveragedToken()

### Community 139 - "LiveMarketDataService.ts"
Cohesion: 0.50
Nodes (3): FundingRateSnapshot, Listener, PriceKey

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1072 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `numpy` to `Decision log`, `service.py`, `pooled.py`, `formation_volume`, `test_checklist.py`, `mirror`, `Series`, `PatternHit`, `1. Who sells what`, `locate`, `CLAUDE.md: start here`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `ticks.py`, `follow_through`?**
  _High betweenness centrality (0.294) - this node is a cross-community bridge._
- **Are the 73 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 73 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.0273972602739726 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `OkxAdapter`, `MarketOverviewService`, `MarketDataService`, `flowFeed.ts`, `CLAUDE.md: start here`, `LiquidityService`, `BinanceAdapter.ts`, `BinanceAdapter`, `marketData.ts`, `MarketOverviewService.ts`, `LiquidityService.ts`?**
  _High betweenness centrality (0.266) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.050061050061050064 - nodes in this community are weakly interconnected._