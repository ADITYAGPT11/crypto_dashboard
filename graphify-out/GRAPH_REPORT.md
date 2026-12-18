# Graph Report - crypto_dashboard  (2026-12-18)

## Corpus Check
- 354 files · ~246,236 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .scss 21, (none) 5, .example 1)

## Summary
- 4046 nodes · 11448 edges · 171 communities (137 shown, 34 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1081 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `693f3bb8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- wall_record.py
- series.py
- test_candlesticks.py
- useAnalysisApi.ts
- Series
- feeds/venues.py
- series.py
- PatternHit
- .tx
- Candle
- Candle
- ts_types.py
- detectionConfig.ts
- timeframeMapping.ts
- FakeSocket
- PriceCell.tsx
- profile.py
- Trades
- Store
- marketData.ts
- test_orderflow.py
- portfolio.py
- BaseWebSocketClient
- orderflow_service.py
- setupDesk.ts
- steps
- package.json
- softCandleSeries.ts
- footprint.ts
- scripts
- PriceChart.tsx
- ChartPage.tsx
- sampler.py
- react-router-dom
- flowFeed.ts
- compilerOptions
- DepthRecorder
- engine.py
- MarketOverview.tsx
- candles
- depth/recorder.py
- depthBook.ts
- liquidityHeatmap.ts
- schemas.py
- orderflowReads.ts
- LocalBook
- LiquidityService
- verify.py
- compilerOptions
- start.mjs
- data.py
- flow_service.py
- Socket
- Architecture
- collections_abc
- candlesticks.py
- SidePanel.tsx
- heatmapRender.ts
- FootprintChart.tsx
- orderflow.py
- PriceChart.tsx
- Liquidation
- CandleInterval
- feeds/collector.py
- marketStats.ts
- BinanceKlines
- LocalBook
- chartDisplay.ts
- Socket
- profile
- trendlines.py
- Roadmap
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.12-r17`)
- CubeStack.tsx
- BinanceBookSync
- allowScripts
- BybitBookSync
- _json
- indicators.ts
- FlowService
- BinanceAdapter
- test_gapfill.py
- metrics.py
- follow_through
- engine
- options_service.py
- Tooling: what to use and when
- SoftCandleSeries
- options/venues.py
- timeframeMapping.ts
- OptionsCollector
- TradeRecorder
- test_optimize.py
- makeStorage
- wall_record.py
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- Series
- CLAUDE.md: start here
- M10 · Order flow & volume (ATAS-grade, crypto)
- DashboardPage.tsx
- optimize_service.py
- optimizer.ts
- OrderFlowPage.tsx
- app.py
- schema.ts
- LiveMarketDataService
- numpy
- HistoryService.ts
- ema_cross.py
- LiquidityService.ts
- Project map
- react
- OrderFlowGuide.tsx
- FakeSocket
- vite-plus
- options/collector.py
- Feed
- GreenMTM
- formation_volume
- .okx
- _Resync
- typing
- BaseWebSocketClient
- PatternRows.tsx
- OptimizerApi.ts
- runner.py
- confirmation.py
- ConfigDetail.tsx
- Explorer3D.tsx
- Explorer.tsx
- optimizer.ts
- OkxAdapter
- OptionsStore
- DeltaExchangeAdapter.ts
- ChartPage
- Service
- SourceUnavailable
- cli.py
- LiquidityHistoryService.ts
- M11 · Strategy optimizer + 3D heatmap
- Sink
- tickerStats.test.ts
- Product overview
- binance.py
- test_orderflow_api.py
- deribit
- indicatorts
- @vitejs/plugin-react

## God Nodes (most connected - your core abstractions)
1. `Series` - 146 edges
2. `create_app()` - 90 edges
3. `Decision log` - 82 edges
4. `ChartPage()` - 65 edges
5. `Store` - 64 edges
6. `Out` - 64 edges
7. `react` - 58 edges
8. `Candle` - 48 edges
9. `CandleInterval` - 48 edges
10. `PatternHit` - 45 edges

## Surprising Connections (you probably didn't know these)
- `2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts` --references--> `OrderBookService`  [INFERRED]
  docs/context/DECISIONS.md → src/services/OrderBookService.ts
- `2026-11-29 · Order flow (M10): own page, engine-side ticks, measured model` --references--> `analyze_orderflow()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `4. Rebuild order (free, crypto, measured)` --references--> `analyze()`  [INFERRED]
  docs/product/COMPETITORS.md → backend/src/greenmtm/analysis/engine.py
- `5 · Build plan (each phase shippable on its own)` --references--> `analyze()`  [INFERRED]
  docs/product/modules/M10-order-flow.md → backend/src/greenmtm/analysis/engine.py
- `Chart patterns (in-house)` --references--> `formation_volume()`  [INFERRED]
  docs/product/patterns.md → backend/src/greenmtm/analysis/checklist.py

## Import Cycles
- None detected.

## Communities (171 total, 34 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (73): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+65 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (26): detect_trendline_patterns(), mirror(), path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle (+18 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.06
Nodes (36): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+28 more)

### Community 3 - "wall_record.py"
Cohesion: 0.31
Nodes (11): at_wall(), series(), snaps(), test_both_sides_in_one_bar_is_a_break(), test_call_wall_held_then_broke(), test_controls_are_other_round_levels(), test_no_wall_known_no_touch(), test_one_touch_at_a_time_per_level() (+3 more)

### Community 4 - "series.py"
Cohesion: 0.12
Nodes (11): _rec(), research(), JobState, ResearchJob, run_tf(), GroupResult, Study, from_json() (+3 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "useAnalysisApi.ts"
Cohesion: 0.09
Nodes (38): Files, AnalysisOut, CatalogOut, ForwardOut, OptionsOut, ResearchOut, ScannerOut, WallRecordOut (+30 more)

### Community 7 - "Series"
Cohesion: 0.14
Nodes (11): detect_patterns(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire(), test_labels_name_the_part_they_sit_on(), test_levels_known_when_formed(), test_no_look_ahead() (+3 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.13
Nodes (37): Funding, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse(), parse() (+29 more)

### Community 9 - "series.py"
Cohesion: 0.07
Nodes (16): is_at_least(), parse_timeframe(), _forward_tfs(), real_eth_4h(), client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist() (+8 more)

### Community 10 - "PatternHit"
Cohesion: 0.13
Nodes (20): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+12 more)

### Community 11 - ".tx"
Cohesion: 0.11
Nodes (10): ForwardJob, JobState, Alert, _case(), ForwardStore, Outcome, test_api_serves_the_forward_log(), test_job_logs_resolves_and_alerts_as_time_passes() (+2 more)

### Community 12 - "Candle"
Cohesion: 0.16
Nodes (6): Candle, MinuteSource, aggregate(), flush(), FakeSource, test_aggregate_taker_delta_and_unknown()

### Community 13 - "Candle"
Cohesion: 0.14
Nodes (19): eventemitter3, fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, LiveCandle, NONE, CandleListener (+11 more)

### Community 14 - "ts_types.py"
Cohesion: 0.26
Nodes (6): generate(), _literal(), _one_tuple(), _ts(), _wrap(), test_schema_ts_is_up_to_date()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.12
Nodes (27): PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS, PatternList() (+19 more)

### Community 16 - "timeframeMapping.ts"
Cohesion: 0.12
Nodes (25): CheckOut, OccurrenceOut, DeskSetup, Direction, FairValueGap, OrderBlock, PatternId, VolumeProfile (+17 more)

### Community 17 - "FakeSocket"
Cohesion: 0.31
Nodes (4): fake_connect(), connect(), fake_fetch(), FakeSocket

### Community 18 - "PriceCell.tsx"
Cohesion: 0.09
Nodes (22): dayChange(), Row(), WatchlistPanel(), formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props (+14 more)

### Community 19 - "profile.py"
Cohesion: 0.14
Nodes (18): analyze_orderflow(), OrderflowAnalysis, big_trades(), BigTrade, cell_floors(), failed_auctions(), classify(), composite() (+10 more)

### Community 20 - "Trades"
Cohesion: 0.08
Nodes (16): build_day(), DayCache, DayData, group_trades(), infer_tick(), load_day(), parse_aggtrades_csv(), save_day() (+8 more)

### Community 21 - "Store"
Cohesion: 0.08
Nodes (12): last_closed_open(), Coverage, History, _month_starts(), _ms(), _migrate(), Store, test_recorder_adds_up_all_five_exchanges() (+4 more)

### Community 22 - "marketData.ts"
Cohesion: 0.10
Nodes (21): NONE, NONE, raw, NONE, FundingRateEvent, MarketDataService, onStatus(), Bbo (+13 more)

### Community 23 - "test_orderflow.py"
Cohesion: 0.09
Nodes (20): nodes(), value_area(), auto_bar_volume(), auto_mult(), build(), mirror(), nice_step(), _key() (+12 more)

### Community 24 - "portfolio.py"
Cohesion: 0.11
Nodes (25): Dataset, Funding, Window, Account, AccountError, Book, Candidate, Coin (+17 more)

### Community 25 - "BaseWebSocketClient"
Cohesion: 0.09
Nodes (28): getSnapshot(), subscribe(), useMarketOverview(), EVERY, Fetcher, MarketOverview, MarketOverviewService, setState() (+20 more)

### Community 26 - "orderflow_service.py"
Cohesion: 0.11
Nodes (18): Params, _day_of(), gap_spans(), OrderflowService, _r(), _rec(), BackfillOut, BigTradeOut (+10 more)

### Community 27 - "setupDesk.ts"
Cohesion: 0.07
Nodes (55): ForwardRecordOut, RecordOut, ResearchGroupOut, VerificationOut, CHECK_ICON, Rows(), Section(), SetupDesk() (+47 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.14
Nodes (18): devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, vite-plus@1.3.0 (+10 more)

### Community 30 - "softCandleSeries.ts"
Cohesion: 0.36
Nodes (7): Rect, SoftCandleGeometry, softCandleGeometry(), SoftCandleInput, SoftDetail, softDetail(), up

### Community 31 - "footprint.ts"
Cohesion: 0.20
Nodes (12): drawFootprint(), useFootprint(), autoStep(), barOpen(), compactVolume(), FootprintBar, FootprintBook, FootprintRow (+4 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "PriceChart.tsx"
Cohesion: 0.08
Nodes (26): labelLayer(), C, ChartHandle, fixed(), histColor(), IndicatorAction, LegendRow(), mainSeriesFor() (+18 more)

### Community 34 - "ChartPage.tsx"
Cohesion: 0.08
Nodes (31): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, FLOW_QUERY, FLOW_TFS, DrawingToolbar(), TOOLS, Icon(), P (+23 more)

### Community 35 - "sampler.py"
Cohesion: 0.16
Nodes (12): LiveBook, _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket() (+4 more)

### Community 36 - "react-router-dom"
Cohesion: 0.11
Nodes (15): dependencies, eventemitter3@^5.0.4, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6, react-dom, react-router-dom, App() (+7 more)

### Community 37 - "flowFeed.ts"
Cohesion: 0.08
Nodes (35): API_BASE, ApiError, apiGet(), apiSend(), apiUrl(), Fetcher, OFFLINE_HINT, Query (+27 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "DepthRecorder"
Cohesion: 0.20
Nodes (6): DepthRecorder, resnapshot(), session(), SymbolBooks, now(), run()

### Community 40 - "engine.py"
Cohesion: 0.10
Nodes (27): Check, checker(), check(), Checklist, _Side, atr(), ema(), rolling_vwap() (+19 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.14
Nodes (29): BubbleMap(), CoinSearch(), Correlation(), DataHealth(), DOT, ago(), clock(), signed() (+21 more)

### Community 42 - "candles"
Cohesion: 0.14
Nodes (17): candles(), chop(), test_bullish_break_of_structure_and_its_order_block(), test_choch_is_the_first_break_against_the_trend(), test_demand_zone_from_base_and_departure_then_tested_held_and_broken(), test_fair_value_gap_and_fill(), test_no_base_no_zone(), test_supply_zone_mirrors_demand() (+9 more)

### Community 43 - "depth/recorder.py"
Cohesion: 0.21
Nodes (11): BinanceDiff, _num(), OkxBookMsg, parse_binance_diff(), parse_bybit_book(), parse_coinbase_book(), parse_delta_l2(), parse_levels() (+3 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.20
Nodes (12): pollDeep(), BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels() (+4 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.19
Nodes (17): bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, LiquidityPool, liquidityPools(), mergeSamples() (+9 more)

### Community 46 - "schemas.py"
Cohesion: 0.07
Nodes (36): Occurrence, coverage(), levels(), occurrence(), _point(), record(), _t(), verification() (+28 more)

### Community 47 - "orderflowReads.ts"
Cohesion: 0.11
Nodes (39): FlowVenueOut, FpBarOut, Funding, Liq, liqBubbles(), liqTotals(), oiByBar(), oiChangePct() (+31 more)

### Community 48 - "LocalBook"
Cohesion: 0.23
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 50 - "verify.py"
Cohesion: 0.10
Nodes (27): first_move(), first_moves(), Item, Result, _run(), tally(), add(), part() (+19 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "data.py"
Cohesion: 0.08
Nodes (12): base_tf(), fingerprint(), _funding_month(), _months(), OptData, parse_funding(), resample(), _lab() (+4 more)

### Community 54 - "flow_service.py"
Cohesion: 0.11
Nodes (17): _book_frame(), bucket(), history(), _status_frame(), stream(), tick(), venue_status(), FlowFeedOut (+9 more)

### Community 56 - "Architecture"
Cohesion: 0.33
Nodes (5): Architecture, Grow only when measured, Running 24/7 (Phase 4), Stack, System at a glance

### Community 57 - "collections_abc"
Cohesion: 0.09
Nodes (17): items_of(), _merge(), run(), verdict_of(), benjamini_hochberg(), binom_sf(), iid_loader(), rec() (+9 more)

### Community 58 - "candlesticks.py"
Cohesion: 0.15
Nodes (10): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+2 more)

### Community 59 - "SidePanel.tsx"
Cohesion: 0.08
Nodes (42): ConfirmationOut, FlowSignalOut, GapCandleOut, OrderflowOut, SessionOut, FlowPanel(), Props, tradedToday() (+34 more)

### Community 60 - "heatmapRender.ts"
Cohesion: 0.11
Nodes (18): DepthOut, DEPTH_HISTORY_MINUTES, DepthHistory, IDLE, LOADING, useDepthHistory(), CONTRAST_QUANTILE, contrastCut() (+10 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.09
Nodes (47): clearHeatmap(), drawDepthProfile(), drawHeatmap(), banner(), CellMode, DOWN, drawBigTrades(), drawCandleOnly() (+39 more)

### Community 62 - "orderflow.py"
Cohesion: 0.12
Nodes (14): _bull(), describe(), detect(), fmt(), imbalances(), runs(), session_cvd(), Signal (+6 more)

### Community 63 - "PriceChart.tsx"
Cohesion: 0.12
Nodes (15): drawBigTrades(), BigTrades, useBigTrades(), useLiveCandle(), useLiveTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector (+7 more)

### Community 64 - "Liquidation"
Cohesion: 0.12
Nodes (9): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price(), trade() (+1 more)

### Community 65 - "CandleInterval"
Cohesion: 0.13
Nodes (14): CandleService, OrderBookService, Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol() (+6 more)

### Community 66 - "feeds/collector.py"
Cohesion: 0.17
Nodes (8): Minute, Liquidation, FlowStore, test_bucket_sums_and_keeps_last_values(), test_flow_api_history_and_stream(), test_flow_stream_pushes_the_combined_live_book(), test_latency_and_slow_subscribers_never_block(), test_store_round_trip()

### Community 67 - "marketStats.ts"
Cohesion: 0.12
Nodes (26): Period, LABEL, Regime(), ROWS, buildCoinRows(), CoinRow, dailyCloses(), aboveEma() (+18 more)

### Community 68 - "BinanceKlines"
Cohesion: 0.15
Nodes (6): to_exchange_symbol(), BinanceKlines, _row(), test_binance_minutes_one_page(), test_rest_and_archive_rows_parse_taker_buy(), test_short_row_has_unknown_taker_buy()

### Community 69 - "LocalBook"
Cohesion: 0.39
Nodes (4): 2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST, Feed, farBook(), LocalBook

### Community 70 - "chartDisplay.ts"
Cohesion: 0.11
Nodes (28): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Layers, Props (+20 more)

### Community 72 - "profile"
Cohesion: 0.23
Nodes (11): profile(), Strike, walls(), oi(), test_bybit_documented_format(), test_call_wall_above_spot_and_put_wall_below(), test_expiry_windows_and_expired_options(), test_mirrored_book_mirrors_the_walls() (+3 more)

### Community 73 - "trendlines.py"
Cohesion: 0.12
Nodes (16): detect_fvgs(), detect_structure(), _order_block(), _track_block(), _is_pivot(), Swing, swing_highs(), swing_lows() (+8 more)

### Community 74 - "Roadmap"
Cohesion: 0.25
Nodes (8): M11 · Strategy optimizer ✅ (2026-12-16, alongside Phase 4), Parking lot (ideas, not scheduled), Phase 1 · The pieces ✅ (2026-10 → 2026-12-02), Phase 2 · One advanced tool ✅ (2026-12-03; two items left), Phase 3 · Measure for real ✅ (2026-12-03), Phase 4 · Forward record + alerts (current: built 2026-12-03, now it needs time), Phase 5 · Risk + confirmations, Roadmap

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.12-r17`)"
Cohesion: 0.13
Nodes (15): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Double confirmation (r17: `analysis/follow_through.py`), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Options call / put walls (M10, r15: `analysis/options.py`) (+7 more)

### Community 77 - "CubeStack.tsx"
Cohesion: 0.15
Nodes (24): CubeStack(), pick(), Face, inside(), SIDE_NAMES, START, autoSides(), cellOf() (+16 more)

### Community 78 - "BinanceBookSync"
Cohesion: 0.23
Nodes (6): BinanceBookSync, OkxBookSync, diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure(), test_okx_sync_checks_sequence_and_multiplies_contracts()

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "BybitBookSync"
Cohesion: 0.14
Nodes (8): BybitBookMsg, BybitBookSync, CoinbaseBookMsg, CoinbaseBookSync, test_bybit_gap_means_resync_and_deltas_wait_for_a_snapshot(), test_bybit_snapshot_then_consecutive_deltas(), test_coinbase_changes_set_and_remove_levels(), test_coinbase_snapshot_then_changes()

### Community 81 - "_json"
Cohesion: 0.18
Nodes (5): session(), session(), session(), session(), _json()

### Community 82 - "indicators.ts"
Cohesion: 0.24
Nodes (15): aligned(), atr(), CandleLike, ema(), emaSeries(), macd(), MacdPoint, rsi() (+7 more)

### Community 83 - "FlowService"
Cohesion: 0.14
Nodes (8): Health (2026-12-16), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists, FlowService

### Community 84 - "BinanceAdapter"
Cohesion: 0.11
Nodes (18): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BINANCE_STREAM_TAIL, BinanceAdapter, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, binanceSocketFor(), BinanceStreamKind (+10 more)

### Community 85 - "test_gapfill.py"
Cohesion: 0.20
Nodes (6): Fill, GapFiller, Down, Okx, test_endpoint_adds_gap_candles(), test_filler_falls_back_to_okx_and_caches()

### Community 86 - "metrics.py"
Cohesion: 0.14
Nodes (15): wilson(), _at(), daily(), _dd(), detail(), downsample(), _group(), _month() (+7 more)

### Community 87 - "follow_through"
Cohesion: 0.25
Nodes (12): follow_through(), FollowThrough, hit(), series(), test_a_close_beyond_on_low_volume_does_not_count(), test_a_close_through_the_pattern_extreme_first_invalidates(), test_a_confirmation_after_the_window_is_too_late(), test_a_wick_through_is_not_a_close() (+4 more)

### Community 88 - "engine"
Cohesion: 0.15
Nodes (12): build, env_file, ports, restart, stop_grace_period, volumes, path, required (+4 more)

### Community 89 - "options_service.py"
Cohesion: 0.21
Nodes (10): options(), _rec(), wall_record(), OptionsOut, OptionStrikeOut, OptionVenueOut, OptionWallPointOut, WallRecordOut (+2 more)

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 91 - "SoftCandleSeries"
Cohesion: 0.20
Nodes (7): lightweight-charts@^5.2.1, lightweight-charts, faceGradient(), SOFT_COLORS, SoftCandleData, SoftCandleRenderer, Target

### Community 92 - "options/venues.py"
Cohesion: 0.17
Nodes (15): bybit(), parse(), delta(), parse(), parse(), _deribit_rows(), _dmmmyy(), _f() (+7 more)

### Community 93 - "timeframeMapping.ts"
Cohesion: 0.11
Nodes (23): Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn, YFn (+15 more)

### Community 94 - "OptionsCollector"
Cohesion: 0.14
Nodes (3): Coin, OptionsCollector, Source

### Community 95 - "TradeRecorder"
Cohesion: 0.07
Nodes (15): Job, TickBackfill, DayBuffer, Feed, TradeRecorder, FakeRest, live(), test_as_of_is_newest_recorded_trade() (+7 more)

### Community 96 - "test_optimize.py"
Cohesion: 0.07
Nodes (27): test_delta_snapshot_in_base_units(), FakeData, _metrics(), _runner(), _setup_arrays(), test_account_refuses_bad_settings(), test_angle_is_atr_normalised(), test_api_end_to_end() (+19 more)

### Community 98 - "wall_record.py"
Cohesion: 0.14
Nodes (11): _call_side(), grid_step(), known_walls(), measure(), _rec(), Touch, WallRecord, WallSnap (+3 more)

### Community 109 - "Series"
Cohesion: 0.07
Nodes (29): Analysis, analyze(), detect_levels(), _intact(), locate(), Levels, OrderBlock, Zone (+21 more)

### Community 110 - "CLAUDE.md: start here"
Cohesion: 0.12
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.25
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "DashboardPage.tsx"
Cohesion: 0.10
Nodes (27): Chip(), Explain(), Tone, setWatchlist(), duration(), historyText(), LiquidityPanel(), money() (+19 more)

### Community 113 - "optimize_service.py"
Cohesion: 0.09
Nodes (31): _opt_call(), optimize_action(), optimize_config(), optimize_count(), optimize_create(), optimize_export(), optimize_get(), optimize_results() (+23 more)

### Community 114 - "optimizer.ts"
Cohesion: 0.13
Nodes (19): AccountIn, SpecOut, Form, fromSpec(), Props, SetupForm(), num(), run() (+11 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.08
Nodes (30): BookShares(), ChartLegend(), BAR_MS, BOOK_EXCHANGES, DEFAULT, hm(), NO_CANDLES, OrderFlowPage() (+22 more)

### Community 116 - "app.py"
Cohesion: 0.06
Nodes (34): create_app(), analysis(), candles(), depth_history(), flow_history(), flow_stream(), forward_route(), health() (+26 more)

### Community 117 - "schema.ts"
Cohesion: 0.06
Nodes (39): AccountOut, BackfillOut, BigTradeOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut, FollowOut (+31 more)

### Community 119 - "numpy"
Cohesion: 0.08
Nodes (17): distinct(), analyse(), deflated_sharpe(), _f(), _nanmax(), _nanmedian(), neighbourhood(), psr() (+9 more)

### Community 120 - "HistoryService.ts"
Cohesion: 0.10
Nodes (17): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, CandlesOut, EMPTY, LOADING, TfHistory, BACKEND_TFS, BinanceKlineRow, DEFAULT_FALLBACKS (+9 more)

### Community 122 - "ema_cross.py"
Cohesion: 0.07
Nodes (15): angle(), confirm(), Cross, crosses(), _done(), Exit, exit_trade(), risk_unit() (+7 more)

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "Project map"
Cohesion: 0.40
Nodes (4): Browser data flow, Endpoints used, Pages, Project map

### Community 125 - "react"
Cohesion: 0.13
Nodes (17): react, ConnectionStatus(), ConnectionStatusProps, LABELS, PriceRow(), Props, PriceTable(), PriceTableProps (+9 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.22
Nodes (9): LIMITS, OrderFlowGuide(), TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic() (+1 more)

### Community 128 - "vite-plus"
Cohesion: 0.12
Nodes (20): vite-plus, FILTERS, Flag, SHOW, Band, dedupe(), DEFAULT_OVERLAYS, HEAT_CONTRASTS (+12 more)

### Community 129 - "options/collector.py"
Cohesion: 0.17
Nodes (7): OptionOi, select(), spot_estimate(), Walls, VenueState, wall_points(), test_spot_is_the_nearest_expiry_median()

### Community 134 - "GreenMTM"
Cohesion: 0.40
Nodes (5): Attribution, GreenMTM, Project context, Quick start, Run the engine 24/7 (forward log, alerts, walls, flow)

### Community 138 - "typing"
Cohesion: 0.08
Nodes (18): PatternSpec, Record, forward(), _rec(), message(), Notifier, _pct(), _price() (+10 more)

### Community 139 - "BaseWebSocketClient"
Cohesion: 0.16
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 141 - "PatternRows.tsx"
Cohesion: 0.15
Nodes (17): CheckTags(), Found, PatternRows(), Props, TAG, whenText(), TfBadge(), SetupCheck (+9 more)

### Community 142 - "OptimizerApi.ts"
Cohesion: 0.13
Nodes (24): ConfigOut, CountOut, ExperimentOut, OptimizerOut, SpecIn, ConfigDetail(), day(), ExperimentHeader() (+16 more)

### Community 147 - "runner.py"
Cohesion: 0.08
Nodes (8): default_workers(), OptimizerRunner, Progress, run_chunk(), chunks(), ExperimentRow, OptStore, _row()

### Community 148 - "confirmation.py"
Cohesion: 0.16
Nodes (13): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+5 more)

### Community 149 - "ConfigDetail.tsx"
Cohesion: 0.17
Nodes (15): GroupOut, Body(), Groups(), money(), pct(), REASONS, SKIPS, tone() (+7 more)

### Community 150 - "Explorer3D.tsx"
Cohesion: 0.42
Nodes (8): AxisOut, MetricOut, Props, Props, START, Props, Cell, Scale

### Community 151 - "Explorer.tsx"
Cohesion: 0.15
Nodes (14): ResultsOut, defaultAxes(), describeConfig(), Explorer(), describe(), PREFER, Props, RANK_COLS (+6 more)

### Community 152 - "optimizer.ts"
Cohesion: 0.15
Nodes (18): Explorer3D(), AXES, AxisId, colorOf(), coordsOf(), countCombinations(), DOWN, goodness() (+10 more)

### Community 153 - "OkxAdapter"
Cohesion: 0.12
Nodes (7): OkxAdapter, toOkxBar(), CandleSources, CanonicalSymbol, formatCanonicalSymbol(), LEVERAGED_SUFFIXES, parseOkxSymbol()

### Community 154 - "OptionsStore"
Cohesion: 0.13
Nodes (9): OptionsStore, WallPoint, fake_fetch(), FakeOkx, frozen(), test_one_venue_failing_never_blocks_the_others(), test_options_endpoint(), test_options_off() (+1 more)

### Community 155 - "DeltaExchangeAdapter.ts"
Cohesion: 0.15
Nodes (9): DeltaExchangeAdapter, DeltaFundingRateMessage, DeltaSubscribeMsg, DeltaTradeMessage, normalizeDeltaSymbol(), DOWN_AFTER_FAILED_RECONNECTS, stateAfterClose(), BaseWSOptions (+1 more)

### Community 156 - "ChartPage"
Cohesion: 0.17
Nodes (12): ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays(), setViewTf() (+4 more)

### Community 157 - "Service"
Cohesion: 0.24
Nodes (6): CandlesOut, CatalogOut, PatternOut, ScannerItemOut, ScannerOut, Service

### Community 159 - "cli.py"
Cohesion: 0.14
Nodes (8): _cell(), _forward(), main(), Settings, AlertError, Telegram, FakeBot, test_telegram_sends_and_never_leaks_the_token()

### Community 160 - "LiquidityHistoryService.ts"
Cohesion: 0.19
Nodes (5): LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityHistoryService, LiquidityLevel, MAX_LIQUIDITY_FRAMES

### Community 161 - "M11 · Strategy optimizer + 3D heatmap"
Cohesion: 0.29
Nodes (7): Acceptance (met 2026-12-16), Account (`optimize/portfolio.py`), Dimensions (8 axes from the brief's 5; exhaustive grid, max 200,000), First run (10 coins, 2025-12-16 → 2026-12-16, default grid, 24 s), M11 · Strategy optimizer + 3D heatmap, Robustness (`optimize/robustness.py`), Strategy (`analysis/ema_cross.py`)

### Community 163 - "tickerStats.test.ts"
Cohesion: 0.29
Nodes (10): formatCompact(), formatCompactQty(), formatCompactUsd(), trimCompactZeros(), BINANCE_ROW, OKX_ROW, finiteNumber(), parseBinance24hTicker() (+2 more)

### Community 164 - "Product overview"
Cohesion: 0.33
Nodes (6): Glossary, Modules, Product overview, Product principles, The tool today: one chart, one desk, What we're building

### Community 166 - "test_orderflow_api.py"
Cohesion: 0.43
Nodes (4): FakeTicks, test_days_on_screen_download_first(), test_orderflow_endpoint(), test_orderflow_rejects_bad_bars()

### Community 168 - "deribit"
Cohesion: 0.50
Nodes (3): deribit(), test_deribit_decimal_strikes_and_usdc_only_coins(), test_deribit_inverse_and_usdc_rows()

### Community 169 - "indicatorts"
Cohesion: 0.33
Nodes (4): indicatorts@2.2.2, overrides, vite, indicatorts

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1290 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `Series` to `path`, `Series`, `engine.py`, `formation_volume`, `PatternHit`, `series.py`, `typing`, `.tx`, `schemas.py`, `CLAUDE.md: start here`, `1. Who sells what`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `verify.py`, `profile.py`, `Trades`, `follow_through`, `collections_abc`?**
  _High betweenness centrality (0.222) - this node is a cross-community bridge._
- **Are the 97 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 97 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.0273972602739726 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `flowFeed.ts`, `LiquidityService.ts`, `Candle`, `CLAUDE.md: start here`, `LiquidityService`, `BinanceAdapter`, `OkxAdapter`, `DeltaExchangeAdapter.ts`, `BaseWebSocketClient`?**
  _High betweenness centrality (0.214) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `load()`) actually correct?**
  _`create_app()` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07327001356852103 - nodes in this community are weakly interconnected._