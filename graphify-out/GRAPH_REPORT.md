# Graph Report - crypto_dashboard  (2026-12-03)

## Corpus Check
- 324 files · ~215,136 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 27 file(s) not represented in the graph (top: .scss 20, (none) 5, .example 1)

## Summary
- 3508 nodes · 9767 edges · 147 communities (113 shown, 34 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 865 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `85a7cc7d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- measure
- pooled.py
- test_candlesticks.py
- Files
- mirror
- feeds/venues.py
- app.py
- PatternHit
- test_forward.py
- Candle
- CandleInterval
- ts_types.py
- detectionConfig.ts
- timeframeMapping.ts
- FakeSocket
- PriceCell.tsx
- profile.py
- .get
- Store
- marketData.ts
- test_orderflow.py
- ChartPage.tsx
- marketOverview.ts
- orderflow.py
- setupDesk.ts
- steps
- package.json
- softCandleSeries.ts
- footprint.ts
- scripts
- engine.py
- chartDisplay.ts
- depth/recorder.py
- react-router-dom
- flowFeed.ts
- compilerOptions
- DepthRecorder
- test_checklist.py
- MarketOverview.tsx
- candles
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
- README.md
- test_api.py
- numpy
- orderflowGuide.ts
- BookSample
- FootprintChart.tsx
- confirmation.py
- orderFlow.ts
- Hub
- CandleInterval
- MarketOverviewService
- marketStats.ts
- service.py
- LocalBook
- TickerStatsService.ts
- Socket
- test_options.py
- useDepthHistory.ts
- Roadmap
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.12-r17`)
- dependencies
- BinanceBookSync
- allowScripts
- parse_coinbase_book
- _json
- indicators.ts
- Project status
- BinanceAdapter
- MarketOverviewService.ts
- test_sweeps.py
- follow_through
- engine
- LiquidityHistoryService.ts
- Tooling: what to use and when
- SoftCandleSeries
- OptionOi
- PriceChart.tsx
- options_service.py
- TradeRecorder
- FpBar
- ChartPage.tsx
- DeltaExchangeAdapter
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- locate
- CLAUDE.md: start here
- M10 · Order flow & volume (ATAS-grade, crypto)
- react
- feeds/collector.py
- vite-plus
- OrderFlowPage.tsx
- create_app
- schema.ts
- LiveMarketDataService
- OptionsStore
- BybitBookSync
- footprint.py
- LiquidityService.ts
- GreenMTM
- MarketTable.tsx
- OrderFlowGuide.tsx
- FakeSocket
- Socket
- SymbolService.ts
- Feed
- OrderBookService.ts
- formation_volume
- .okx
- Socket
- _Redact
- _Resync

## God Nodes (most connected - your core abstractions)
1. `Series` - 129 edges
2. `Decision log` - 79 edges
3. `create_app()` - 66 edges
4. `ChartPage()` - 65 edges
5. `Store` - 53 edges
6. `Out` - 51 edges
7. `react` - 49 edges
8. `CandleInterval` - 48 edges
9. `Candle` - 47 edges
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
- `Chart patterns (in-house)` --references--> `formation_volume()`  [INFERRED]
  docs/product/patterns.md → backend/src/greenmtm/analysis/checklist.py

## Import Cycles
- None detected.

## Communities (147 total, 34 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (74): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+66 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.12
Nodes (25): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+17 more)

### Community 3 - "measure"
Cohesion: 0.15
Nodes (18): _call_side(), grid_step(), known_walls(), measure(), Touch, WallSnap, at_wall(), series() (+10 more)

### Community 4 - "pooled.py"
Cohesion: 0.05
Nodes (25): _rec(), research(), JobState, ResearchJob, GroupResult, items_of(), _merge(), run() (+17 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "Files"
Cohesion: 0.10
Nodes (32): Files, CatalogOut, ScannerOut, IDLE, orderflowKey(), useAnalysis(), useCatalog(), useForward() (+24 more)

### Community 7 - "mirror"
Cohesion: 0.10
Nodes (14): Series, real_eth_4h(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire(), test_labels_name_the_part_they_sit_on(), test_levels_known_when_formed() (+6 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.14
Nodes (38): Funding, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse(), parse() (+30 more)

### Community 9 - "app.py"
Cohesion: 0.06
Nodes (16): PatternSpec, wilson(), spot_estimate(), _rec(), now_ms(), is_at_least(), parse_timeframe(), to_exchange_symbol() (+8 more)

### Community 10 - "PatternHit"
Cohesion: 0.08
Nodes (33): bull_flags(), _bullish(), cups_with_handle(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders(), _not_rising() (+25 more)

### Community 11 - "test_forward.py"
Cohesion: 0.05
Nodes (32): Record, forward(), _rec(), ForwardOut, last_closed_open(), message(), Notifier, _pct() (+24 more)

### Community 12 - "Candle"
Cohesion: 0.06
Nodes (18): Candle, BinanceKlines, _row(), SourceUnavailable, aggregate(), flush(), Fill, GapFiller (+10 more)

### Community 13 - "CandleInterval"
Cohesion: 0.09
Nodes (22): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, CandlesOut, EMPTY, LOADING, TfHistory, BACKEND_TFS, BinanceKlineRow, DEFAULT_FALLBACKS (+14 more)

### Community 14 - "ts_types.py"
Cohesion: 0.36
Nodes (5): generate(), _literal(), _one_tuple(), _ts(), _wrap()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.09
Nodes (36): PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS, PatternList() (+28 more)

### Community 16 - "timeframeMapping.ts"
Cohesion: 0.07
Nodes (43): CheckOut, FILTERS, Flag, SHOW, Layers, Direction, FairValueGap, OrderBlock (+35 more)

### Community 17 - "FakeSocket"
Cohesion: 0.31
Nodes (4): fake_connect(), connect(), fake_fetch(), FakeSocket

### Community 18 - "PriceCell.tsx"
Cohesion: 0.17
Nodes (17): formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness(), useLiveFundingRate() (+9 more)

### Community 19 - "profile.py"
Cohesion: 0.13
Nodes (14): classify(), composite(), developing_state(), naked_pocs(), nodes(), Profile, profile_of(), session_infos() (+6 more)

### Community 20 - ".get"
Cohesion: 0.24
Nodes (4): DayCache, load_day(), save_day(), TickSource

### Community 21 - "Store"
Cohesion: 0.06
Nodes (19): _cell(), _forward(), main(), Settings, AlertError, Telegram, Coverage, History (+11 more)

### Community 22 - "marketData.ts"
Cohesion: 0.05
Nodes (51): eventemitter3, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg, fromWireSymbol() (+43 more)

### Community 23 - "test_orderflow.py"
Cohesion: 0.09
Nodes (22): build(), build_day(), DayData, group_trades(), infer_tick(), ddays(), fp5(), _key() (+14 more)

### Community 24 - "ChartPage.tsx"
Cohesion: 0.09
Nodes (25): CATEGORIES, IndicatorSettings(), reset(), LiveCandle, NONE, useLiveCandle(), UniverseCandles, Candle (+17 more)

### Community 25 - "marketOverview.ts"
Cohesion: 0.40
Nodes (12): num(), parseBtcDominance(), parseFearGreed(), at(), parseForceOrder(), parseFuturesTickers(), parseLongShortRatio(), parseOpenInterestChange() (+4 more)

### Community 26 - "orderflow.py"
Cohesion: 0.15
Nodes (17): analyze_orderflow(), OrderflowAnalysis, big_trades(), BigTrade, _bull(), cell_floors(), describe(), detect() (+9 more)

### Community 27 - "setupDesk.ts"
Cohesion: 0.07
Nodes (62): AnalysisOut, ForwardOut, OccurrenceOut, RecordOut, ResearchGroupOut, ResearchOut, VerificationOut, CHECK_ICON (+54 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.11
Nodes (22): devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, vite-plus@1.3.0 (+14 more)

### Community 30 - "softCandleSeries.ts"
Cohesion: 0.20
Nodes (12): faceGradient(), SOFT_COLORS, SoftCandleData, SoftCandleRenderer, Target, Rect, SoftCandleGeometry, softCandleGeometry() (+4 more)

### Community 31 - "footprint.ts"
Cohesion: 0.17
Nodes (15): drawFootprint(), Footprint, NONE, raw, useFootprint(), autoStep(), barOpen(), compactVolume() (+7 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "engine.py"
Cohesion: 0.19
Nodes (16): detect_candlesticks(), detect_chart_patterns(), Checklist, Analysis, analyze(), detect_levels(), detect_patterns(), Occurrence (+8 more)

### Community 34 - "chartDisplay.ts"
Cohesion: 0.11
Nodes (28): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Props, RangeBar() (+20 more)

### Community 35 - "depth/recorder.py"
Cohesion: 0.14
Nodes (12): LiveBook, _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket() (+4 more)

### Community 36 - "react-router-dom"
Cohesion: 0.17
Nodes (8): react-router-dom, App(), ChartPage, OrderFlowPage, RealTimeClock(), LINKS, TopNav(), container

### Community 37 - "flowFeed.ts"
Cohesion: 0.09
Nodes (27): FlowLiqOut, FlowMinuteOut, FlowOut, Entry, FlowConn, FlowService, FlowSnapshot, Loader (+19 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "DepthRecorder"
Cohesion: 0.23
Nodes (6): DepthRecorder, resnapshot(), session(), SymbolBooks, now(), run()

### Community 40 - "test_checklist.py"
Cohesion: 0.25
Nodes (15): Check, checker(), check(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror() (+7 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.12
Nodes (33): BubbleMap(), Period, Connections(), DOT, EXCHANGES, Correlation(), DataHealth(), DOT (+25 more)

### Community 42 - "candles"
Cohesion: 0.15
Nodes (13): _body(), detect_zones(), _is_base(), _range(), _track(), candles(), chop(), test_bullish_break_of_structure_and_its_order_block() (+5 more)

### Community 43 - "books.py"
Cohesion: 0.20
Nodes (11): BinanceDiff, _num(), OkxBookMsg, parse_binance_diff(), parse_bybit_book(), parse_delta_l2(), parse_levels(), parse_okx_book() (+3 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.20
Nodes (12): pollDeep(), BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels() (+4 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.24
Nodes (15): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, liquidityPools(), midOf() (+7 more)

### Community 46 - "OrderflowService"
Cohesion: 0.11
Nodes (17): imbalances(), _day_of(), gap_spans(), OrderflowService, _r(), _rec(), BackfillOut, BigTradeOut (+9 more)

### Community 47 - "orderflowReads.ts"
Cohesion: 0.11
Nodes (39): FlowVenueOut, SessionOut, Funding, Liq, liqBubbles(), liqTotals(), oiByBar(), oiChangePct() (+31 more)

### Community 48 - "LocalBook"
Cohesion: 0.23
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 50 - "test_verify.py"
Cohesion: 0.10
Nodes (26): first_move(), first_moves(), Item, Result, _run(), tally(), add(), part() (+18 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "schemas.py"
Cohesion: 0.08
Nodes (29): Verification, depth_history(), levels(), occurrence(), _point(), record(), _t(), verification() (+21 more)

### Community 54 - "BaseWebSocketClient"
Cohesion: 0.16
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 55 - "FlowCollector"
Cohesion: 0.10
Nodes (16): _book_frame(), bucket(), history(), _status_frame(), stream(), tick(), venue_status(), FlowFeedOut (+8 more)

### Community 56 - "README.md"
Cohesion: 0.13
Nodes (9): Architecture, Grow only when measured, Running 24/7 (Phase 4), Stack, System at a glance, Browser data flow, Endpoints used, Pages (+1 more)

### Community 57 - "test_api.py"
Cohesion: 0.12
Nodes (10): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first() (+2 more)

### Community 58 - "numpy"
Cohesion: 0.11
Nodes (15): _Bars, _bullish(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer(), _morning_star() (+7 more)

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.08
Nodes (41): GapCandleOut, OrderflowOut, FlowPanel(), Props, tradedToday(), LegendShow, LatestTestCard(), NowCard() (+33 more)

### Community 60 - "BookSample"
Cohesion: 0.19
Nodes (9): CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap(), sampleEnd() (+1 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.08
Nodes (52): ConfirmationOut, FpBarOut, clearHeatmap(), drawDepthProfile(), drawHeatmap(), drawOverlay(), x(), xAt() (+44 more)

### Community 62 - "confirmation.py"
Cohesion: 0.13
Nodes (14): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+6 more)

### Community 63 - "orderFlow.ts"
Cohesion: 0.15
Nodes (14): drawBigTrades(), BigTrades, NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions (+6 more)

### Community 64 - "Hub"
Cohesion: 0.14
Nodes (9): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price() (+1 more)

### Community 65 - "CandleInterval"
Cohesion: 0.17
Nodes (6): CandleService, OrderBookService, TradeService, candleKey(), ExchangeName, MarketType

### Community 66 - "MarketOverviewService"
Cohesion: 0.20
Nodes (3): MarketOverviewService, setState(), per()

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (25): LABEL, Regime(), ROWS, atr(), trueRange(), buildCoinRows(), dailyCloses(), aboveEma() (+17 more)

### Community 68 - "service.py"
Cohesion: 0.14
Nodes (10): coverage(), AnalysisOut, CandlesOut, CatalogOut, CoverageOut, PatternOut, ScannerItemOut, ScannerOut (+2 more)

### Community 69 - "LocalBook"
Cohesion: 0.29
Nodes (4): Feed, BinanceBookSync, LocalBook, book()

### Community 70 - "TickerStatsService.ts"
Cohesion: 0.15
Nodes (13): useTickerStats(), Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol(), TickerStats (+5 more)

### Community 72 - "test_options.py"
Cohesion: 0.17
Nodes (13): profile(), select(), Strike, walls(), Walls, wall_points(), oi(), test_call_wall_above_spot_and_put_wall_below() (+5 more)

### Community 73 - "useDepthHistory.ts"
Cohesion: 0.13
Nodes (16): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query, DepthOut (+8 more)

### Community 74 - "Roadmap"
Cohesion: 0.12
Nodes (13): Parking lot (ideas, not scheduled), Phase 1 · The pieces ✅ (2026-10 → 2026-12-02), Phase 2 · One advanced tool ✅ (2026-12-03; two items left), Phase 3 · Measure for real ✅ (2026-12-03), Phase 4 · Forward record + alerts (current: built 2026-12-03, now it needs time), Phase 5 · Risk + confirmations, Roadmap, Glossary (+5 more)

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
Cohesion: 0.18
Nodes (6): BinanceBookSync, OkxBookSync, diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure(), test_okx_sync_checks_sequence_and_multiplies_contracts()

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "parse_coinbase_book"
Cohesion: 0.27
Nodes (6): CoinbaseBookMsg, CoinbaseBookSync, parse_coinbase_book(), test_coinbase_changes_set_and_remove_levels(), test_coinbase_snapshot_then_changes(), test_junk_is_ignored()

### Community 81 - "_json"
Cohesion: 0.20
Nodes (4): session(), session(), session(), _json()

### Community 82 - "indicators.ts"
Cohesion: 0.26
Nodes (13): aligned(), CandleLike, ema(), emaSeries(), macd(), MacdPoint, rsi(), sma() (+5 more)

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-12-03), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

### Community 84 - "BinanceAdapter"
Cohesion: 0.20
Nodes (6): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), buildSnapshot(), nextRequestId(), toWireSymbol()

### Community 85 - "MarketOverviewService.ts"
Cohesion: 0.15
Nodes (13): getSnapshot(), subscribe(), useMarketOverview(), EVERY, Fetcher, MarketOverview, Source, source() (+5 more)

### Community 86 - "test_sweeps.py"
Cohesion: 0.32
Nodes (9): rows_of(), sweeps(), test_a_low_already_taken_cannot_be_swept_again(), test_a_one_tick_poke_is_not_enough(), test_a_wick_through_the_low_closing_back_above_is_a_sweep(), test_bearish_sweep_is_the_mirror(), test_closing_below_the_low_is_a_break_not_a_sweep(), test_only_an_obvious_low_counts() (+1 more)

### Community 87 - "follow_through"
Cohesion: 0.25
Nodes (12): follow_through(), FollowThrough, hit(), series(), test_a_close_beyond_on_low_volume_does_not_count(), test_a_close_through_the_pattern_extreme_first_invalidates(), test_a_confirmation_after_the_window_is_too_late(), test_a_wick_through_is_not_a_close() (+4 more)

### Community 88 - "engine"
Cohesion: 0.15
Nodes (12): build, env_file, ports, restart, stop_grace_period, volumes, path, required (+4 more)

### Community 89 - "LiquidityHistoryService.ts"
Cohesion: 0.19
Nodes (5): LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityHistoryService, LiquidityLevel, MAX_LIQUIDITY_FRAMES

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 92 - "OptionOi"
Cohesion: 0.11
Nodes (22): OptionOi, Coin, bybit(), parse(), delta(), parse(), deribit(), parse() (+14 more)

### Community 93 - "PriceChart.tsx"
Cohesion: 0.06
Nodes (44): Align, drawPattern(), label(), LabelLayer, labelLayer(), pillRect(), softPill(), XFn (+36 more)

### Community 94 - "options_service.py"
Cohesion: 0.10
Nodes (12): options(), _rec(), wall_record(), OptionsOut, OptionStrikeOut, OptionVenueOut, OptionWallPointOut, WallRecordOut (+4 more)

### Community 95 - "TradeRecorder"
Cohesion: 0.06
Nodes (16): Job, Sink, TickBackfill, DayBuffer, Feed, TradeRecorder, FakeRest, live() (+8 more)

### Community 96 - "FpBar"
Cohesion: 0.22
Nodes (5): runs(), FpBar, _bar(), test_absorption_on_a_crafted_low(), test_diagonal_imbalance_and_stacks()

### Community 97 - "ChartPage.tsx"
Cohesion: 0.06
Nodes (39): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators() (+31 more)

### Community 109 - "locate"
Cohesion: 0.19
Nodes (12): _intact(), locate(), Zone, block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time() (+4 more)

### Community 110 - "CLAUDE.md: start here"
Cohesion: 0.22
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.25
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "react"
Cohesion: 0.11
Nodes (24): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+16 more)

### Community 113 - "feeds/collector.py"
Cohesion: 0.21
Nodes (5): Minute, Liquidation, FlowStore, test_flow_api_history_and_stream(), test_store_round_trip()

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.08
Nodes (30): BookShares(), ChartLegend(), OrderFlowGuide(), BAR_MS, BOOK_EXCHANGES, DEFAULT, hm(), NO_CANDLES (+22 more)

### Community 116 - "create_app"
Cohesion: 0.07
Nodes (26): create_app(), analysis(), candles(), flow_history(), flow_stream(), forward_route(), health(), options_record() (+18 more)

### Community 117 - "schema.ts"
Cohesion: 0.06
Nodes (41): BackfillOut, BigTradeOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut, FlowSignalOut, FollowOut (+33 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.11
Nodes (5): (earlier) · Per-cell pub/sub store instead of React state for prices, FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "OptionsStore"
Cohesion: 0.11
Nodes (12): WallRecord, _Coin, MinuteSource, WallRecords, OptionsStore, WallPoint, fake_fetch(), frozen() (+4 more)

### Community 120 - "BybitBookSync"
Cohesion: 0.36
Nodes (4): BybitBookMsg, BybitBookSync, test_bybit_gap_means_resync_and_deltas_wait_for_a_snapshot(), test_bybit_snapshot_then_consecutive_deltas()

### Community 122 - "footprint.py"
Cohesion: 0.32
Nodes (3): auto_bar_volume(), auto_mult(), nice_step()

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "GreenMTM"
Cohesion: 0.40
Nodes (5): Attribution, GreenMTM, Project context, Quick start, Run the engine 24/7 (forward log, alerts, walls, flow)

### Community 125 - "MarketTable.tsx"
Cohesion: 0.14
Nodes (12): react, ConnectionStatus(), ConnectionStatusProps, LABELS, PriceRow(), Props, PriceTable(), PriceTableProps (+4 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.23
Nodes (8): LIMITS, TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic(), ValueAreaPic()

### Community 129 - "SymbolService.ts"
Cohesion: 0.10
Nodes (13): BinanceInfo, DeltaProducts, OkxInstruments, Source, SOURCES, SourceState, SymbolService, CanonicalSymbol (+5 more)

### Community 134 - "OrderBookService.ts"
Cohesion: 0.33
Nodes (5): Bbo, BboListener, Bucket, Listener, Snapshot

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1130 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `engine.py` to `Decision log`, `service.py`, `pooled.py`, `formation_volume`, `test_checklist.py`, `mirror`, `PatternHit`, `app.py`, `test_forward.py`, `locate`, `CLAUDE.md: start here`, `feeds/venues.py`, `1. Who sells what`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `test_verify.py`, `follow_through`, `test_api.py`?**
  _High betweenness centrality (0.287) - this node is a cross-community bridge._
- **Are the 73 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 73 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `DeltaExchangeAdapter`, `MarketOverviewService`, `flowFeed.ts`, `CLAUDE.md: start here`, `LiquidityService`, `BinanceAdapter`, `MarketOverviewService.ts`, `marketData.ts`, `LiquidityService.ts`?**
  _High betweenness centrality (0.237) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `load()`) actually correct?**
  _`create_app()` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07211538461538461 - nodes in this community are weakly interconnected._