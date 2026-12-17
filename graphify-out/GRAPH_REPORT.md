# Graph Report - crypto_dashboard  (2026-12-17)

## Corpus Check
- 351 files · ~243,053 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .scss 21, (none) 5, .example 1)

## Summary
- 4021 nodes · 11351 edges · 158 communities (128 shown, 30 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 1081 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ee3ec83c`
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
- math
- PatternHit
- Record
- Candle
- marketData.ts
- ts_types.py
- detectionConfig.ts
- timeframeMapping.ts
- FakeSocket
- vite-plus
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
- test_sweeps.py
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
- ticks.py
- flow_service.py
- FlowCollector
- Architecture
- test_api.py
- candlesticks.py
- SidePanel.tsx
- heatmapRender.ts
- FootprintChart.tsx
- confirmation.py
- PriceChart.tsx
- Liquidation
- CandleInterval
- feeds/collector.py
- marketStats.ts
- BinanceKlines
- LocalBook
- test_checklist.py
- Socket
- profile
- client.ts
- Roadmap
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.12-r17`)
- TradeRecorder
- BinanceBookSync
- allowScripts
- BybitBookSync
- _json
- indicators.ts
- Project status
- BinanceAdapter
- test_gapfill.py
- metrics.py
- follow_through
- engine
- options_service.py
- Tooling: what to use and when
- SoftCandleSeries
- OptionOi
- timeframeMapping.ts
- OptionsCollector
- TradeRecorder
- test_optimize.py
- watchlistStorage.ts
- .build
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- locate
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
- _deribit_rows
- ema_cross.py
- LiquidityService.ts
- README.md
- react
- OrderFlowGuide.tsx
- FakeSocket
- useDepthHistory.ts
- OptionOi
- Feed
- GreenMTM
- formation_volume
- .okx
- _Resync
- Socket
- PatternRows.tsx
- OptimizerApi.ts
- runner.py
- ConfigDetail.tsx
- Explorer3D.tsx
- Explorer.tsx
- Lab
- OkxAdapter
- DayBuffer
- test_feeds_parse.py
- cli.py
- M11 · Strategy optimizer + 3D heatmap
- Sink
- Product overview

## God Nodes (most connected - your core abstractions)
1. `Series` - 146 edges
2. `create_app()` - 90 edges
3. `Decision log` - 81 edges
4. `ChartPage()` - 65 edges
5. `Store` - 64 edges
6. `Out` - 64 edges
7. `react` - 57 edges
8. `Candle` - 48 edges
9. `CandleInterval` - 48 edges
10. `PatternHit` - 45 edges

## Surprising Connections (you probably didn't know these)
- `2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts` --references--> `OrderBookService`  [INFERRED]
  docs/context/DECISIONS.md → src/services/OrderBookService.ts
- `2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted` --references--> `analyze()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `2026-11-29 · Order flow (M10): own page, engine-side ticks, measured model` --references--> `analyze_orderflow()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `4. Rebuild order (free, crypto, measured)` --references--> `analyze()`  [INFERRED]
  docs/product/COMPETITORS.md → backend/src/greenmtm/analysis/engine.py
- `5 · Build plan (each phase shippable on its own)` --references--> `analyze()`  [INFERRED]
  docs/product/modules/M10-order-flow.md → backend/src/greenmtm/analysis/engine.py

## Import Cycles
- None detected.

## Communities (158 total, 30 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (73): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+65 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (26): detect_trendline_patterns(), mirror(), path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle (+18 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (35): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+27 more)

### Community 3 - "wall_record.py"
Cohesion: 0.15
Nodes (18): _call_side(), grid_step(), known_walls(), measure(), Touch, WallSnap, at_wall(), series() (+10 more)

### Community 4 - "series.py"
Cohesion: 0.07
Nodes (20): _rec(), research(), ResearchGroupOut, ResearchOut, JobState, ResearchJob, _merge(), run() (+12 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "useAnalysisApi.ts"
Cohesion: 0.10
Nodes (30): Files, ResearchOut, ScannerOut, IDLE, orderflowKey(), useAnalysis(), useCatalog(), useForward() (+22 more)

### Community 7 - "Series"
Cohesion: 0.13
Nodes (12): real_eth_4h(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire(), test_labels_name_the_part_they_sit_on(), test_levels_known_when_formed(), test_no_look_ahead() (+4 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.19
Nodes (30): Funding, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse(), parse() (+22 more)

### Community 9 - "math"
Cohesion: 0.06
Nodes (15): PatternSpec, wilson(), _rec(), OkxCandles, GroupResult, verdict_of(), benjamini_hochberg(), binom_sf() (+7 more)

### Community 10 - "PatternHit"
Cohesion: 0.08
Nodes (33): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+25 more)

### Community 11 - "Record"
Cohesion: 0.05
Nodes (33): Record, record(), Tally, forward(), _rec(), ForwardOut, last_closed_open(), message() (+25 more)

### Community 12 - "Candle"
Cohesion: 0.11
Nodes (8): Candle, SourceUnavailable, MinuteSource, aggregate(), flush(), FakeSource, test_aggregate_taker_delta_and_unknown(), FakeOkx

### Community 13 - "marketData.ts"
Cohesion: 0.06
Nodes (45): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, EMPTY, LOADING, TfHistory (+37 more)

### Community 14 - "ts_types.py"
Cohesion: 0.36
Nodes (5): generate(), _literal(), _one_tuple(), _ts(), _wrap()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.08
Nodes (39): CatalogOut, PatternOut, ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators() (+31 more)

### Community 16 - "timeframeMapping.ts"
Cohesion: 0.06
Nodes (43): CheckOut, FvgOut, OrderBlockOut, ZoneOut, FILTERS, Flag, SHOW, Direction (+35 more)

### Community 17 - "FakeSocket"
Cohesion: 0.31
Nodes (4): fake_connect(), connect(), fake_fetch(), FakeSocket

### Community 18 - "vite-plus"
Cohesion: 0.08
Nodes (23): vite-plus, formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness() (+15 more)

### Community 19 - "profile.py"
Cohesion: 0.10
Nodes (15): accepted_beyond(), classify(), composite(), developing_state(), nodes(), Profile, profile_of(), session_infos() (+7 more)

### Community 20 - "Trades"
Cohesion: 0.09
Nodes (12): build_day(), DayCache, group_trades(), infer_tick(), load_day(), parse_aggtrades_csv(), save_day(), Trades (+4 more)

### Community 21 - "Store"
Cohesion: 0.06
Nodes (17): WallRecord, flow_stream(), _Coin, WallRecords, OptionsStore, WallPoint, _migrate(), Store (+9 more)

### Community 22 - "marketData.ts"
Cohesion: 0.06
Nodes (46): eventemitter3, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg, fromWireSymbol() (+38 more)

### Community 23 - "test_orderflow.py"
Cohesion: 0.13
Nodes (16): auto_bar_volume(), auto_mult(), build(), nice_step(), DayData, ddays(), fp5(), _key() (+8 more)

### Community 24 - "portfolio.py"
Cohesion: 0.17
Nodes (16): Account, AccountError, Coin, _curves(), nan_safe(), _Open, simulate(), _cand() (+8 more)

### Community 25 - "BaseWebSocketClient"
Cohesion: 0.05
Nodes (33): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, DeltaExchangeAdapter, normalizeDeltaSymbol(), getSnapshot(), subscribe(), useMarketOverview(), EVERY, Fetcher (+25 more)

### Community 26 - "orderflow_service.py"
Cohesion: 0.11
Nodes (16): _day_of(), gap_spans(), OrderflowService, _r(), _rec(), BigTradeOut, ConfirmationOut, FlowSignalOut (+8 more)

### Community 27 - "setupDesk.ts"
Cohesion: 0.06
Nodes (66): AnalysisOut, FlowVenueOut, ForwardOut, OccurrenceOut, RecordOut, CHECK_ICON, DeskSetup, Props (+58 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.10
Nodes (24): indicatorts@2.2.2, devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0 (+16 more)

### Community 30 - "softCandleSeries.ts"
Cohesion: 0.36
Nodes (7): Rect, SoftCandleGeometry, softCandleGeometry(), SoftCandleInput, SoftDetail, softDetail(), up

### Community 31 - "footprint.ts"
Cohesion: 0.16
Nodes (14): drawFootprint(), Footprint, useFootprint(), useLiveTrades(), autoStep(), barOpen(), compactVolume(), FootprintBar (+6 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "test_sweeps.py"
Cohesion: 0.24
Nodes (11): detect_sweeps(), both(), rows_of(), sweeps(), test_a_low_already_taken_cannot_be_swept_again(), test_a_one_tick_poke_is_not_enough(), test_a_wick_through_the_low_closing_back_above_is_a_sweep(), test_bearish_sweep_is_the_mirror() (+3 more)

### Community 34 - "ChartPage.tsx"
Cohesion: 0.05
Nodes (72): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, FLOW_QUERY, FLOW_TFS, ChartToolbar(), LayerFlag, LAYERS, LiveBadge() (+64 more)

### Community 35 - "sampler.py"
Cohesion: 0.16
Nodes (12): LiveBook, _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket() (+4 more)

### Community 36 - "react-router-dom"
Cohesion: 0.11
Nodes (15): dependencies, eventemitter3@^5.0.4, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6, react-dom, react-router-dom, App() (+7 more)

### Community 37 - "flowFeed.ts"
Cohesion: 0.09
Nodes (27): FlowLiqOut, FlowMinuteOut, FlowOut, Entry, FlowConn, FlowService, FlowSnapshot, Loader (+19 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "DepthRecorder"
Cohesion: 0.20
Nodes (6): DepthRecorder, resnapshot(), session(), SymbolBooks, now(), run()

### Community 40 - "engine.py"
Cohesion: 0.09
Nodes (22): Check, check(), Checklist, _Side, ModelResult, Analysis, analyze(), detect_levels() (+14 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.13
Nodes (31): react, BubbleMap(), Period, CoinSearch(), Correlation(), DataHealth(), DOT, ago() (+23 more)

### Community 42 - "candles"
Cohesion: 0.14
Nodes (15): _body(), detect_zones(), _is_base(), _range(), _track(), candles(), chop(), test_bullish_break_of_structure_and_its_order_block() (+7 more)

### Community 43 - "depth/recorder.py"
Cohesion: 0.21
Nodes (11): BinanceDiff, _num(), OkxBookMsg, parse_binance_diff(), parse_bybit_book(), parse_coinbase_book(), parse_delta_l2(), parse_levels() (+3 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.22
Nodes (11): BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels(), parseOkxBook() (+3 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.22
Nodes (16): 2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST, farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, liquidityPools() (+8 more)

### Community 46 - "schemas.py"
Cohesion: 0.06
Nodes (44): depth_history(), health(), levels(), occurrence(), _point(), record(), _t(), verification() (+36 more)

### Community 47 - "orderflowReads.ts"
Cohesion: 0.13
Nodes (32): SessionOut, Funding, OiPoint, absorption(), aggression(), allVenues(), bigPlayers(), q() (+24 more)

### Community 48 - "LocalBook"
Cohesion: 0.23
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 50 - "verify.py"
Cohesion: 0.06
Nodes (33): first_move(), first_moves(), Item, Result, _run(), tally(), add(), part() (+25 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "ticks.py"
Cohesion: 0.15
Nodes (5): to_exchange_symbol(), _client(), _funding_month(), _months(), parse_funding()

### Community 54 - "flow_service.py"
Cohesion: 0.13
Nodes (14): _book_frame(), bucket(), history(), _status_frame(), stream(), tick(), venue_status(), FlowFeedOut (+6 more)

### Community 55 - "FlowCollector"
Cohesion: 0.13
Nodes (7): _default_connect(), Feed, FlowCollector, Socket, test_collector_reads_frames_into_the_hub_and_resubscribes(), connect(), go()

### Community 56 - "Architecture"
Cohesion: 0.33
Nodes (5): Architecture, Grow only when measured, Running 24/7 (Phase 4), Stack, System at a glance

### Community 57 - "test_api.py"
Cohesion: 0.23
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 58 - "candlesticks.py"
Cohesion: 0.15
Nodes (10): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+2 more)

### Community 59 - "SidePanel.tsx"
Cohesion: 0.10
Nodes (37): ConfirmationOut, FlowSignalOut, OrderflowOut, FlowPanel(), Props, tradedToday(), LatestTestCard(), NowCard() (+29 more)

### Community 60 - "heatmapRender.ts"
Cohesion: 0.19
Nodes (9): CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap(), sampleEnd() (+1 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.07
Nodes (56): FpBarOut, clearHeatmap(), drawDepthProfile(), drawHeatmap(), labelLayer(), fixed(), PriceChart(), drawOverlay() (+48 more)

### Community 62 - "confirmation.py"
Cohesion: 0.07
Nodes (36): Check, Confirmation, _developing(), _evaluate(), Level, _outcome(), run(), session_levels() (+28 more)

### Community 63 - "PriceChart.tsx"
Cohesion: 0.15
Nodes (14): drawBigTrades(), BigTrades, NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions (+6 more)

### Community 64 - "Liquidation"
Cohesion: 0.14
Nodes (9): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price(), trade() (+1 more)

### Community 65 - "CandleInterval"
Cohesion: 0.08
Nodes (20): CandleService, LiquidityHistoryService, OrderBookService, Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService (+12 more)

### Community 66 - "feeds/collector.py"
Cohesion: 0.23
Nodes (5): Minute, Liquidation, FlowStore, test_latency_and_slow_subscribers_never_block(), test_store_round_trip()

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (24): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+16 more)

### Community 68 - "BinanceKlines"
Cohesion: 0.17
Nodes (4): BinanceKlines, _row(), test_binance_minutes_one_page(), test_rest_and_archive_rows_parse_taker_buy()

### Community 69 - "LocalBook"
Cohesion: 0.29
Nodes (4): Feed, BinanceBookSync, LocalBook, book()

### Community 70 - "test_checklist.py"
Cohesion: 0.29
Nodes (13): checker(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror(), test_expanding_atr_passes_and_quiet_atr_fails(), test_no_look_ahead() (+5 more)

### Community 72 - "profile"
Cohesion: 0.23
Nodes (11): profile(), Strike, walls(), Walls, wall_points(), oi(), test_call_wall_above_spot_and_put_wall_below(), test_mirrored_book_mirrors_the_walls() (+3 more)

### Community 73 - "client.ts"
Cohesion: 0.20
Nodes (11): API_BASE, ApiError, apiGet(), apiSend(), apiUrl(), Fetcher, OFFLINE_HINT, Query (+3 more)

### Community 74 - "Roadmap"
Cohesion: 0.25
Nodes (8): M11 · Strategy optimizer ✅ (2026-12-16, alongside Phase 4), Parking lot (ideas, not scheduled), Phase 1 · The pieces ✅ (2026-10 → 2026-12-02), Phase 2 · One advanced tool ✅ (2026-12-03; two items left), Phase 3 · Measure for real ✅ (2026-12-03), Phase 4 · Forward record + alerts (current: built 2026-12-03, now it needs time), Phase 5 · Risk + confirmations, Roadmap

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.12-r17`)"
Cohesion: 0.13
Nodes (15): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Double confirmation (r17: `analysis/follow_through.py`), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Options call / put walls (M10, r15: `analysis/options.py`) (+7 more)

### Community 77 - "TradeRecorder"
Cohesion: 0.13
Nodes (3): Feed, TradeRecorder, test_no_holes_without_recording()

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

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-12-16), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

### Community 84 - "BinanceAdapter"
Cohesion: 0.21
Nodes (6): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), buildSnapshot(), nextRequestId(), toWireSymbol()

### Community 85 - "test_gapfill.py"
Cohesion: 0.20
Nodes (6): Fill, GapFiller, Down, Okx, test_endpoint_adds_gap_candles(), test_filler_falls_back_to_okx_and_caches()

### Community 86 - "metrics.py"
Cohesion: 0.16
Nodes (14): _at(), daily(), _dd(), detail(), downsample(), _group(), _month(), _pf() (+6 more)

### Community 87 - "follow_through"
Cohesion: 0.22
Nodes (12): follow_through(), hit(), series(), test_a_close_beyond_on_low_volume_does_not_count(), test_a_close_through_the_pattern_extreme_first_invalidates(), test_a_confirmation_after_the_window_is_too_late(), test_a_wick_through_is_not_a_close(), test_below_min_checks_is_never_double() (+4 more)

### Community 88 - "engine"
Cohesion: 0.15
Nodes (12): build, env_file, ports, restart, stop_grace_period, volumes, path, required (+4 more)

### Community 89 - "options_service.py"
Cohesion: 0.22
Nodes (8): select(), options(), _rec(), wall_record(), WallRecordOut, WallTouchOut, now_ms(), test_expiry_windows_and_expired_options()

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 91 - "SoftCandleSeries"
Cohesion: 0.13
Nodes (9): lightweight-charts@^5.2.1, lightweight-charts, mainSeriesFor(), faceGradient(), SOFT_COLORS, SoftCandleData, SoftCandleRenderer, SoftCandleSeries (+1 more)

### Community 92 - "OptionOi"
Cohesion: 0.12
Nodes (12): bybit(), delta(), deribit(), parse(), NoOptions, okx(), Source, test_bybit_documented_format() (+4 more)

### Community 93 - "timeframeMapping.ts"
Cohesion: 0.10
Nodes (24): Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn, YFn (+16 more)

### Community 95 - "TradeRecorder"
Cohesion: 0.15
Nodes (12): Job, TickBackfill, FakeRest, live(), test_as_of_is_newest_recorded_trade(), test_backfill_failure_keeps_what_arrived_and_resumes_from_the_hole(), test_backfill_fills_before_first_live_trade(), test_endpoint_reports_backfill() (+4 more)

### Community 96 - "test_optimize.py"
Cohesion: 0.06
Nodes (31): test_delta_snapshot_in_base_units(), FakeData, _fill(), _metrics(), _runner(), _setup_arrays(), _setups(), test_account_refuses_bad_settings() (+23 more)

### Community 97 - "watchlistStorage.ts"
Cohesion: 0.27
Nodes (8): setWatchlist(), makeStorage(), DEFAULT_WATCHLIST, loadWatchlist(), parseWatchlist(), readStoredWatchlist(), saveWatchlist(), WATCHLIST_STORAGE_KEY

### Community 98 - ".build"
Cohesion: 0.18
Nodes (6): regime_labels(), _exit_key(), funding_cum(), grid_of(), test_lab_matches_a_direct_simulation(), test_regimes_use_past_closes_only()

### Community 109 - "locate"
Cohesion: 0.19
Nodes (12): _intact(), locate(), Zone, block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time() (+4 more)

### Community 110 - "CLAUDE.md: start here"
Cohesion: 0.22
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.25
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "DashboardPage.tsx"
Cohesion: 0.10
Nodes (25): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+17 more)

### Community 113 - "optimize_service.py"
Cohesion: 0.09
Nodes (29): _opt_call(), optimize_action(), optimize_config(), optimize_count(), optimize_create(), optimize_get(), optimize_results(), axes_out() (+21 more)

### Community 114 - "optimizer.ts"
Cohesion: 0.09
Nodes (29): AccountIn, SpecIn, SpecOut, Form, fromSpec(), Props, SetupForm(), num() (+21 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.07
Nodes (32): BookShares(), ChartLegend(), LegendShow, OrderFlowGuide(), BAR_MS, BOOK_EXCHANGES, DEFAULT, hm() (+24 more)

### Community 116 - "app.py"
Cohesion: 0.06
Nodes (32): create_app(), analysis(), candles(), flow_history(), forward_route(), optimize_overview(), options_record(), options_route() (+24 more)

### Community 117 - "schema.ts"
Cohesion: 0.05
Nodes (48): AccountOut, BackfillOut, BigTradeOut, CandlesOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut (+40 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.16
Nodes (6): (earlier) · Per-cell pub/sub store instead of React state for prices, useLiveFundingRate(), FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "numpy"
Cohesion: 0.10
Nodes (16): distinct(), analyse(), deflated_sharpe(), expected_max_sharpe(), _f(), _nanmax(), _nanmedian(), neighbourhood() (+8 more)

### Community 120 - "_deribit_rows"
Cohesion: 0.36
Nodes (8): parse(), parse(), _deribit_rows(), _dmmmyy(), _f(), _kind(), _ms(), parse()

### Community 122 - "ema_cross.py"
Cohesion: 0.10
Nodes (13): angle(), confirm(), Cross, crosses(), _done(), Exit, exit_trade(), risk_unit() (+5 more)

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "README.md"
Cohesion: 0.17
Nodes (4): Browser data flow, Endpoints used, Pages, Project map

### Community 125 - "react"
Cohesion: 0.13
Nodes (12): ConnectionStatus(), PriceRow(), Props, PriceTable(), PriceTableProps, Connections(), DOT, EXCHANGES (+4 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.23
Nodes (8): LIMITS, TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic(), ValueAreaPic()

### Community 128 - "useDepthHistory.ts"
Cohesion: 0.24
Nodes (8): DepthOut, DEPTH_HISTORY_MINUTES, DepthHistory, IDLE, LOADING, useDepthHistory(), BookSample, columnsToSamples()

### Community 129 - "OptionOi"
Cohesion: 0.32
Nodes (4): OptionOi, spot_estimate(), Coin, test_spot_is_the_nearest_expiry_median()

### Community 134 - "GreenMTM"
Cohesion: 0.40
Nodes (5): Attribution, GreenMTM, Project context, Quick start, Run the engine 24/7 (forward log, alerts, walls, flow)

### Community 141 - "PatternRows.tsx"
Cohesion: 0.16
Nodes (15): CheckTags(), Found, PatternRows(), Props, TAG, whenText(), TF_COLOR, TfBadge() (+7 more)

### Community 142 - "OptimizerApi.ts"
Cohesion: 0.11
Nodes (27): ConfigOut, CountOut, ExperimentOut, OptimizerOut, day(), ExperimentHeader(), act(), remove() (+19 more)

### Community 147 - "runner.py"
Cohesion: 0.06
Nodes (19): optimize_export(), export(), _lab(), Dataset, fingerprint(), Funding, OptData, Spec (+11 more)

### Community 149 - "ConfigDetail.tsx"
Cohesion: 0.21
Nodes (12): Body(), ConfigDetail(), Groups(), money(), pct(), REASONS, SKIPS, tone() (+4 more)

### Community 150 - "Explorer3D.tsx"
Cohesion: 0.17
Nodes (17): AxisOut, MetricOut, CORNERS, Explorer3D(), FACES, Props, rotZ(), shadeColor() (+9 more)

### Community 151 - "Explorer.tsx"
Cohesion: 0.16
Nodes (16): ResultsOut, defaultAxes(), describeConfig(), Explorer(), describe(), PREFER, Props, RANK_COLS (+8 more)

### Community 152 - "Lab"
Cohesion: 0.16
Nodes (3): Lab, Candidate, Config

### Community 153 - "OkxAdapter"
Cohesion: 0.13
Nodes (3): OkxAdapter, toOkxBar(), CandleSources

### Community 158 - "test_feeds_parse.py"
Cohesion: 0.26
Nodes (7): run(), test_binance_perp_trade_liquidation_and_funding(), test_bybit_trades_tickers_and_liquidations(), test_coinbase_side_is_the_makers(), test_delta_contracts_microseconds_and_percent_funding(), test_okx_contracts_become_base_units(), test_okx_skips_swap_trades_until_contract_value_known()

### Community 159 - "cli.py"
Cohesion: 0.06
Nodes (19): coverage(), _cell(), _forward(), main(), _optimize(), parse_timeframe(), _forward_tfs(), Settings (+11 more)

### Community 161 - "M11 · Strategy optimizer + 3D heatmap"
Cohesion: 0.29
Nodes (7): Acceptance (met 2026-12-16), Account (`optimize/portfolio.py`), Dimensions (8 axes from the brief's 5; exhaustive grid, max 200,000), First run (10 coins, 2025-12-16 → 2026-12-16, default grid, 24 s), M11 · Strategy optimizer + 3D heatmap, Robustness (`optimize/robustness.py`), Strategy (`analysis/ema_cross.py`)

### Community 164 - "Product overview"
Cohesion: 0.33
Nodes (6): Glossary, Modules, Product overview, Product principles, The tool today: one chart, one desk, What we're building

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1285 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `engine.py` to `Decision log`, `path`, `test_checklist.py`, `formation_volume`, `Series`, `math`, `PatternHit`, `Record`, `1. Who sells what`, `locate`, `CLAUDE.md: start here`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `verify.py`, `app.py`, `test_orderflow.py`, `follow_through`?**
  _High betweenness centrality (0.234) - this node is a cross-community bridge._
- **Are the 97 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 97 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.0273972602739726 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `flowFeed.ts`, `marketData.ts`, `CLAUDE.md: start here`, `LiquidityService`, `vite-plus`, `BinanceAdapter`, `marketData.ts`, `OkxAdapter`, `LiquidityService.ts`?**
  _High betweenness centrality (0.216) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `load()`) actually correct?**
  _`create_app()` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07327001356852103 - nodes in this community are weakly interconnected._