# Graph Report - crypto_dashboard  (2026-12-18)

## Corpus Check
- 360 files · ~254,595 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .scss 21, (none) 5, .example 1)

## Summary
- 4168 nodes · 11847 edges · 160 communities (130 shown, 30 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1112 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `640df448`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- SidePanel.tsx
- setupDesk.ts
- test_candlesticks.py
- useAnalysisApi.ts
- helpers.py
- feeds/venues.py
- test_api.py
- PatternHit
- Record
- backtest.py
- MonteCarlo.tsx
- ts_types.py
- detectionConfig.ts
- timeframeMapping.ts
- FakeSocket
- locate
- profile.py
- pytest
- Store
- MarketType
- test_orderflow.py
- portfolio.py
- BaseWebSocketClient
- .get
- setupDesk.ts
- steps
- package.json
- softCandleSeries.ts
- marketData.ts
- scripts
- PriceChart.tsx
- ChartPage.tsx
- sampler.py
- react-router-dom
- flowFeed.ts
- compilerOptions
- DepthRecorder
- test_checklist.py
- MarketOverview.tsx
- candles
- depth/recorder.py
- depthBook.ts
- liquidityHeatmap.ts
- schemas.py
- orderflowReads.ts
- LocalBook
- LiquidityService
- numpy
- compilerOptions
- start.mjs
- useOptimizer.ts
- flow_service.py
- Socket
- Architecture
- math
- candlesticks.py
- SidePanel.tsx
- heatmapRender.ts
- FootprintChart.tsx
- orderflow.py
- PriceChart.tsx
- Liquidation
- PriceCell.tsx
- Liquidation
- marketStats.ts
- Candle
- LocalBook
- chartDisplay.ts
- Socket
- OptionsPanel.tsx
- ApiResource
- Roadmap
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.12-r17`)
- CubeStack.tsx
- BinanceBookSync
- allowScripts
- BybitBookSync
- _json
- indicators.ts
- Project status
- BinanceAdapter
- parse_coinbase_book
- metrics.py
- follow_through
- engine
- montecarlo.py
- Tooling: what to use and when
- SoftCandleSeries
- options/venues.py
- timeframeMapping.ts
- test_sweeps.py
- TradeRecorder
- test_optimize.py
- test_feeds_parse.py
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
- CandleInterval
- ema_cross.py
- LiquidityService.ts
- Project map
- react
- OrderFlowGuide.tsx
- FakeSocket
- vite-plus
- test_golden.py
- Feed
- README.md
- formation_volume
- .okx
- useDepthHistory.ts
- Socket
- BaseWebSocketClient
- PatternRows.tsx
- OptimizerApi.ts
- .tx
- confirmation.py
- ConfigDetail.tsx
- _Redact
- Explorer.tsx
- OkxAdapter
- test_options.py
- vite-plus
- ChartPage
- M11 · Strategy optimizer + 3D heatmap
- Sink
- Product overview
- dependencies

## God Nodes (most connected - your core abstractions)
1. `Series` - 145 edges
2. `create_app()` - 93 edges
3. `Decision log` - 83 edges
4. `Out` - 70 edges
5. `ChartPage()` - 65 edges
6. `Store` - 63 edges
7. `react` - 60 edges
8. `Candle` - 48 edges
9. `CandleInterval` - 48 edges
10. `vite-plus` - 46 edges

## Surprising Connections (you probably didn't know these)
- `2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted` --references--> `analyze()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST` --references--> `farBook()`  [INFERRED]
  docs/context/DECISIONS.md → src/utils/depthBook.ts
- `2026-11-29 · Order flow (M10): own page, engine-side ticks, measured model` --references--> `analyze_orderflow()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `4. Rebuild order (free, crypto, measured)` --references--> `analyze()`  [INFERRED]
  docs/product/COMPETITORS.md → backend/src/greenmtm/analysis/engine.py
- `5 · Build plan (each phase shippable on its own)` --references--> `analyze()`  [INFERRED]
  docs/product/modules/M10-order-flow.md → backend/src/greenmtm/analysis/engine.py

## Import Cycles
- None detected.

## Communities (160 total, 30 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (75): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout, 2026-11-01 · One context system: `CLAUDE.md` + `docs/`; `agent-docs/` folded in and deleted (+67 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (26): detect_trendline_patterns(), mirror(), path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle (+18 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (36): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+28 more)

### Community 3 - "SidePanel.tsx"
Cohesion: 0.11
Nodes (28): FlowSignalOut, OrderflowOut, FlowPanel(), Props, tradedToday(), ConfirmTab(), DomLadder(), DomTab() (+20 more)

### Community 4 - "setupDesk.ts"
Cohesion: 0.11
Nodes (29): RecordOut, totalOi(), ago(), CheckState, COMPARE, DataCheck, dataChecks(), EvidenceRow (+21 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "useAnalysisApi.ts"
Cohesion: 0.15
Nodes (30): Files, AnalysisOut, ForwardOut, OptionsOut, ResearchOut, ScannerOut, WallRecordOut, Props (+22 more)

### Community 7 - "helpers.py"
Cohesion: 0.11
Nodes (17): random_walk(), real_eth_4h(), test_bearish_hits_are_the_bullish_rule_on_the_mirrored_series(), test_every_pattern_in_the_catalogue_can_fire(), _setups(), test_mirror_symmetry_and_scale_invariance(), test_no_look_ahead(), bars() (+9 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.16
Nodes (33): Funding, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse(), parse() (+25 more)

### Community 9 - "test_api.py"
Cohesion: 0.23
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 10 - "PatternHit"
Cohesion: 0.09
Nodes (32): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+24 more)

### Community 11 - "Record"
Cohesion: 0.05
Nodes (32): PatternSpec, Record, Tally, forward(), _rec(), ForwardOut, ForwardRecordOut, AlertError (+24 more)

### Community 12 - "backtest.py"
Cohesion: 0.13
Nodes (8): Dataset, Lab, Funding, regime_labels(), Candidate, Config, test_lab_matches_a_direct_simulation(), test_regimes_use_past_closes_only()

### Community 13 - "MonteCarlo.tsx"
Cohesion: 0.17
Nodes (18): MonteCarloOut, Fan(), line(), sx(), sy(), money(), MonteCarlo(), PAD (+10 more)

### Community 14 - "ts_types.py"
Cohesion: 0.29
Nodes (6): generate(), _literal(), _one_tuple(), _top_union(), _ts(), _wrap()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (26): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+18 more)

### Community 16 - "timeframeMapping.ts"
Cohesion: 0.12
Nodes (22): CheckOut, FvgOut, OrderBlockOut, ZoneOut, Direction, PatternId, SetupCheck, VolumeProfile (+14 more)

### Community 17 - "FakeSocket"
Cohesion: 0.31
Nodes (4): fake_connect(), connect(), fake_fetch(), FakeSocket

### Community 18 - "locate"
Cohesion: 0.21
Nodes (11): _intact(), locate(), block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time(), test_zone_broken_before_confirmation_does_not_count() (+3 more)

### Community 19 - "profile.py"
Cohesion: 0.11
Nodes (13): classify(), composite(), developing_state(), nodes(), Profile, profile_of(), session_infos(), sessions() (+5 more)

### Community 20 - "pytest"
Cohesion: 0.08
Nodes (12): parse_funding(), DayBuffer, group_trades(), infer_tick(), parse_aggtrades_csv(), Trades, test_delta_snapshot_in_base_units(), test_parse_funding_in_percent() (+4 more)

### Community 21 - "Store"
Cohesion: 0.05
Nodes (22): flow_stream(), coverage(), _cell(), _forward(), main(), _optimize(), parse_timeframe(), Settings (+14 more)

### Community 22 - "MarketType"
Cohesion: 0.09
Nodes (23): 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, eventemitter3, NONE, LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityHistoryService, LiquidityLevel, MAX_LIQUIDITY_FRAMES (+15 more)

### Community 23 - "test_orderflow.py"
Cohesion: 0.11
Nodes (19): auto_bar_volume(), auto_mult(), build(), build_day(), DayData, ddays(), fp5(), _key() (+11 more)

### Community 24 - "portfolio.py"
Cohesion: 0.13
Nodes (19): Account, AccountError, Coin, _curves(), _exit_key(), funding_cum(), grid_of(), nan_safe() (+11 more)

### Community 25 - "BaseWebSocketClient"
Cohesion: 0.09
Nodes (28): getSnapshot(), subscribe(), useMarketOverview(), EVERY, Fetcher, MarketOverview, MarketOverviewService, setState() (+20 more)

### Community 26 - ".get"
Cohesion: 0.18
Nodes (4): _day_of(), DayCache, load_day(), save_day()

### Community 27 - "setupDesk.ts"
Cohesion: 0.11
Nodes (28): OccurrenceOut, ResearchGroupOut, VerificationOut, CHECK_ICON, DeskSetup, Rows(), Section(), SetupDesk() (+20 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.11
Nodes (22): devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, vite-plus@1.3.0 (+14 more)

### Community 30 - "softCandleSeries.ts"
Cohesion: 0.36
Nodes (7): Rect, SoftCandleGeometry, softCandleGeometry(), SoftCandleInput, SoftDetail, softDetail(), up

### Community 31 - "marketData.ts"
Cohesion: 0.09
Nodes (27): Footprint, NONE, raw, useFootprint(), EMPTY, LOADING, TfHistory, LiveCandle (+19 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "PriceChart.tsx"
Cohesion: 0.10
Nodes (30): drawBigTrades(), drawFootprint(), clearHeatmap(), drawDepthProfile(), drawHeatmap(), labelLayer(), C, ChartHandle (+22 more)

### Community 34 - "ChartPage.tsx"
Cohesion: 0.09
Nodes (26): FLOW_QUERY, FLOW_TFS, DrawingToolbar(), TOOLS, Icon(), P, CATEGORIES, IndicatorsDialog() (+18 more)

### Community 35 - "sampler.py"
Cohesion: 0.15
Nodes (12): _Resync, _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket() (+4 more)

### Community 36 - "react-router-dom"
Cohesion: 0.17
Nodes (8): App(), ChartPage, OptimizePage, OrderFlowPage, RealTimeClock(), LINKS, TopNav(), container

### Community 37 - "flowFeed.ts"
Cohesion: 0.08
Nodes (29): API_BASE, FlowLiqOut, FlowMinuteOut, FlowOut, defaultLoader(), Entry, FlowConn, FlowService (+21 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "DepthRecorder"
Cohesion: 0.18
Nodes (5): DepthRecorder, LiveBook, SymbolBooks, now(), run()

### Community 40 - "test_checklist.py"
Cohesion: 0.29
Nodes (13): checker(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror(), test_expanding_atr_passes_and_quiet_atr_fails(), test_no_look_ahead() (+5 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.14
Nodes (29): react-router-dom, BubbleMap(), Period, CoinSearch(), Correlation(), clock(), signed(), tone() (+21 more)

### Community 42 - "candles"
Cohesion: 0.11
Nodes (17): detect_structure(), _order_block(), _track_block(), FairValueGap, OrderBlock, StructureBreak, resample(), candles() (+9 more)

### Community 43 - "depth/recorder.py"
Cohesion: 0.22
Nodes (10): BinanceDiff, BybitBookMsg, _num(), parse_binance_diff(), parse_bybit_book(), parse_delta_l2(), parse_levels(), parse_okx_full_book() (+2 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.24
Nodes (9): BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), levels(), parseLevels(), parseOkxBook(), Side (+1 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.22
Nodes (16): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, liquidityPools(), mergeSamples() (+8 more)

### Community 46 - "schemas.py"
Cohesion: 0.05
Nodes (53): levels(), occurrence(), _point(), record(), _t(), verification(), gap_spans(), OrderflowService (+45 more)

### Community 47 - "orderflowReads.ts"
Cohesion: 0.11
Nodes (39): FlowVenueOut, SessionOut, Funding, Liq, liqBubbles(), liqTotals(), oiByBar(), oiChangePct() (+31 more)

### Community 48 - "LocalBook"
Cohesion: 0.31
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 50 - "numpy"
Cohesion: 0.07
Nodes (37): Check, check(), Checklist, _Side, Analysis, analyze(), detect_levels(), detect_patterns() (+29 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "useOptimizer.ts"
Cohesion: 0.16
Nodes (14): ConfigOut, OptimizerOut, WalkForwardOut, ConfigDetail(), describeConfig(), Explorer(), describe(), OptimizePage() (+6 more)

### Community 54 - "flow_service.py"
Cohesion: 0.14
Nodes (12): _book_frame(), history(), _status_frame(), stream(), tick(), venue_status(), Feed, FlowCollector (+4 more)

### Community 56 - "Architecture"
Cohesion: 0.33
Nodes (5): Architecture, Grow only when measured, Running 24/7 (Phase 4), Stack, System at a glance

### Community 57 - "math"
Cohesion: 0.03
Nodes (43): last_closed_open(), is_canonical(), to_exchange_symbol(), _depth_symbols(), _forward_tfs(), _universe(), _client(), _ms() (+35 more)

### Community 58 - "candlesticks.py"
Cohesion: 0.16
Nodes (9): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+1 more)

### Community 59 - "SidePanel.tsx"
Cohesion: 0.13
Nodes (23): ConfirmationOut, FpBarOut, GapCandleOut, ChartLegend(), LegendShow, LatestTestCard(), NowCard(), pct() (+15 more)

### Community 60 - "heatmapRender.ts"
Cohesion: 0.18
Nodes (11): DepthHistory, CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap() (+3 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.13
Nodes (36): banner(), CellMode, DOWN, drawBigTrades(), drawCandleOnly(), drawCells(), drawGaps(), drawLevels() (+28 more)

### Community 62 - "orderflow.py"
Cohesion: 0.11
Nodes (23): analyze_orderflow(), OrderflowAnalysis, big_trades(), BigTrade, _bull(), cell_floors(), describe(), detect() (+15 more)

### Community 63 - "PriceChart.tsx"
Cohesion: 0.16
Nodes (12): BigTrades, NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions, bubbleRadius() (+4 more)

### Community 64 - "Liquidation"
Cohesion: 0.13
Nodes (10): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price() (+2 more)

### Community 65 - "PriceCell.tsx"
Cohesion: 0.08
Nodes (32): formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness(), useTickerStats() (+24 more)

### Community 66 - "Liquidation"
Cohesion: 0.18
Nodes (6): bucket(), Minute, Liquidation, FlowStore, test_bucket_sums_and_keeps_last_values(), test_store_round_trip()

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (24): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+16 more)

### Community 68 - "Candle"
Cohesion: 0.05
Nodes (20): Candle, BinanceKlines, _row(), SourceUnavailable, MinuteSource, WallRecords, aggregate(), flush() (+12 more)

### Community 69 - "LocalBook"
Cohesion: 0.24
Nodes (5): BinanceBookSync, LocalBook, parseDeltaL2(), parseOkxFullBook(), book()

### Community 70 - "chartDisplay.ts"
Cohesion: 0.11
Nodes (30): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Layers, Props (+22 more)

### Community 72 - "OptionsPanel.tsx"
Cohesion: 0.18
Nodes (14): OptionWallPointOut, OptionsPanel(), rate(), STATE_TEXT, usd(), VENUE, when(), fromSpot() (+6 more)

### Community 73 - "ApiResource"
Cohesion: 0.22
Nodes (5): ApiResource, EMPTY, Entry, ResourceOptions, ResourceState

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
Cohesion: 0.13
Nodes (29): CubeStack(), pick(), Face, inside(), SIDE_NAMES, START, Explorer3D(), START (+21 more)

### Community 78 - "BinanceBookSync"
Cohesion: 0.36
Nodes (4): BinanceBookSync, diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure()

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "BybitBookSync"
Cohesion: 0.15
Nodes (7): BybitBookSync, OkxBookMsg, OkxBookSync, parse_okx_book(), test_bybit_gap_means_resync_and_deltas_wait_for_a_snapshot(), test_bybit_snapshot_then_consecutive_deltas(), test_okx_sync_checks_sequence_and_multiplies_contracts()

### Community 81 - "_json"
Cohesion: 0.18
Nodes (5): session(), session(), session(), session(), _json()

### Community 82 - "indicators.ts"
Cohesion: 0.24
Nodes (15): aligned(), atr(), CandleLike, ema(), emaSeries(), macd(), MacdPoint, rsi() (+7 more)

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-12-18), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

### Community 84 - "BinanceAdapter"
Cohesion: 0.19
Nodes (7): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), buildSnapshot(), fromWireSymbol(), nextRequestId(), toWireSymbol()

### Community 85 - "parse_coinbase_book"
Cohesion: 0.24
Nodes (6): CoinbaseBookMsg, CoinbaseBookSync, parse_coinbase_book(), test_coinbase_changes_set_and_remove_levels(), test_coinbase_snapshot_then_changes(), test_junk_is_ignored()

### Community 86 - "metrics.py"
Cohesion: 0.16
Nodes (15): wilson(), _at(), daily(), _dd(), detail(), downsample(), _group(), _month() (+7 more)

### Community 87 - "follow_through"
Cohesion: 0.29
Nodes (11): follow_through(), hit(), series(), test_a_close_beyond_on_low_volume_does_not_count(), test_a_close_through_the_pattern_extreme_first_invalidates(), test_a_confirmation_after_the_window_is_too_late(), test_a_wick_through_is_not_a_close(), test_below_min_checks_is_never_double() (+3 more)

### Community 88 - "engine"
Cohesion: 0.15
Nodes (12): build, env_file, ports, restart, stop_grace_period, volumes, path, required (+4 more)

### Community 89 - "montecarlo.py"
Cohesion: 0.28
Nodes (7): _max_dd_pct(), _paths(), _pct(), run(), _sequences(), trade_returns(), TradeReturns

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 91 - "SoftCandleSeries"
Cohesion: 0.16
Nodes (6): faceGradient(), SOFT_COLORS, SoftCandleData, SoftCandleRenderer, SoftCandleSeries, Target

### Community 92 - "options/venues.py"
Cohesion: 0.12
Nodes (22): OptionOi, Coin, bybit(), parse(), delta(), parse(), deribit(), parse() (+14 more)

### Community 93 - "timeframeMapping.ts"
Cohesion: 0.11
Nodes (23): Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn, YFn (+15 more)

### Community 94 - "test_sweeps.py"
Cohesion: 0.32
Nodes (9): rows_of(), sweeps(), test_a_low_already_taken_cannot_be_swept_again(), test_a_one_tick_poke_is_not_enough(), test_a_wick_through_the_low_closing_back_above_is_a_sweep(), test_bearish_sweep_is_the_mirror(), test_closing_below_the_low_is_a_break_not_a_sweep(), test_only_an_obvious_low_counts() (+1 more)

### Community 95 - "TradeRecorder"
Cohesion: 0.07
Nodes (15): Job, TickBackfill, Feed, TradeRecorder, FakeRest, live(), test_as_of_is_newest_recorded_trade(), test_backfill_failure_keeps_what_arrived_and_resumes_from_the_hole() (+7 more)

### Community 96 - "test_optimize.py"
Cohesion: 0.06
Nodes (33): FakeData, _fill(), _metrics(), _runner(), _setup_arrays(), test_account_refuses_bad_settings(), test_angle_is_atr_normalised(), test_api_end_to_end() (+25 more)

### Community 97 - "test_feeds_parse.py"
Cohesion: 0.27
Nodes (5): run(), test_binance_oi_poll_is_valued_later(), test_binance_perp_trade_liquidation_and_funding(), test_coinbase_side_is_the_makers(), test_okx_skips_swap_trades_until_contract_value_known()

### Community 98 - "wall_record.py"
Cohesion: 0.12
Nodes (21): _call_side(), grid_step(), known_walls(), measure(), _rec(), Touch, WallRecord, WallSnap (+13 more)

### Community 109 - "Series"
Cohesion: 0.10
Nodes (17): Zone, _body(), detect_zones(), _is_base(), _range(), _track(), Series, load() (+9 more)

### Community 110 - "CLAUDE.md: start here"
Cohesion: 0.22
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.25
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "DashboardPage.tsx"
Cohesion: 0.08
Nodes (30): Chip(), Explain(), Tone, setWatchlist(), duration(), historyText(), LiquidityPanel(), money() (+22 more)

### Community 113 - "optimize_service.py"
Cohesion: 0.06
Nodes (54): _opt_call(), optimize_action(), optimize_config(), optimize_count(), optimize_create(), optimize_export(), optimize_get(), optimize_montecarlo() (+46 more)

### Community 114 - "optimizer.ts"
Cohesion: 0.09
Nodes (33): AccountIn, SpecIn, SpecOut, Form, fromSpec(), Props, SetupForm(), num() (+25 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.07
Nodes (28): BookShares(), BAR_MS, BOOK_EXCHANGES, DEFAULT, hm(), NO_CANDLES, OrderFlowPage(), patch() (+20 more)

### Community 116 - "app.py"
Cohesion: 0.06
Nodes (32): create_app(), analysis(), candles(), depth_history(), flow_history(), forward_route(), health(), optimize_overview() (+24 more)

### Community 117 - "schema.ts"
Cohesion: 0.07
Nodes (29): AccountOut, BackfillOut, BigTradeOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut, FollowOut (+21 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.16
Nodes (6): (earlier) · Per-cell pub/sub store instead of React state for prices, useLiveFundingRate(), FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "numpy"
Cohesion: 0.06
Nodes (26): distinct(), analyse(), deflated_sharpe(), expected_max_sharpe(), _f(), _nanmax(), _nanmedian(), neighbourhood() (+18 more)

### Community 120 - "CandleInterval"
Cohesion: 0.06
Nodes (35): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, toOkxBar(), CandlesOut, NO_CANDLES (+27 more)

### Community 122 - "ema_cross.py"
Cohesion: 0.10
Nodes (13): angle(), confirm(), Cross, crosses(), _done(), Exit, exit_trade(), risk_unit() (+5 more)

### Community 123 - "LiquidityService.ts"
Cohesion: 0.22
Nodes (8): IDLE, DepthExchange, emptyFeeds(), Feed, FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "Project map"
Cohesion: 0.40
Nodes (4): Browser data flow, Endpoints used, Pages, Project map

### Community 125 - "react"
Cohesion: 0.11
Nodes (20): react, ConnectionStatus(), ConnectionStatusProps, LABELS, PriceRow(), Props, PriceTable(), PriceTableProps (+12 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.22
Nodes (9): LIMITS, OrderFlowGuide(), TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic() (+1 more)

### Community 128 - "vite-plus"
Cohesion: 0.11
Nodes (24): FILTERS, Flag, SHOW, FairValueGap, OrderBlock, Zone, HeatContrast, Band (+16 more)

### Community 134 - "README.md"
Cohesion: 0.17
Nodes (5): Attribution, GreenMTM, Project context, Quick start, Run the engine 24/7 (forward log, alerts, walls, flow)

### Community 137 - "useDepthHistory.ts"
Cohesion: 0.33
Nodes (5): DepthOut, DEPTH_HISTORY_MINUTES, IDLE, LOADING, columnsToSamples()

### Community 139 - "BaseWebSocketClient"
Cohesion: 0.12
Nodes (5): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, DeltaExchangeAdapter, normalizeDeltaSymbol(), BaseWebSocketClient, wrapper()

### Community 141 - "PatternRows.tsx"
Cohesion: 0.14
Nodes (17): CheckTags(), Found, PatternRows(), Props, TAG, whenText(), TF_COLOR, TfBadge() (+9 more)

### Community 142 - "OptimizerApi.ts"
Cohesion: 0.11
Nodes (25): ApiError, apiGet(), apiSend(), apiUrl(), Fetcher, OFFLINE_HINT, Query, CountOut (+17 more)

### Community 147 - ".tx"
Cohesion: 0.05
Nodes (14): base_tf(), _lab(), load_dataset(), OptimizerRunner, Progress, run_chunk(), run_curves_chunk(), _analysis() (+6 more)

### Community 148 - "confirmation.py"
Cohesion: 0.14
Nodes (15): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+7 more)

### Community 149 - "ConfigDetail.tsx"
Cohesion: 0.15
Nodes (22): Body(), Groups(), money(), pct(), REASONS, SKIPS, tone(), LineChart() (+14 more)

### Community 151 - "Explorer.tsx"
Cohesion: 0.16
Nodes (18): AxisOut, MetricOut, ResultsOut, Props, Props, defaultAxes(), PREFER, Props (+10 more)

### Community 153 - "OkxAdapter"
Cohesion: 0.09
Nodes (6): OkxAdapter, CandleSources, MarketDataService, onStatus(), formatCanonicalSymbol(), parseOkxSymbol()

### Community 154 - "test_options.py"
Cohesion: 0.05
Nodes (34): profile(), select(), spot_estimate(), Strike, walls(), Walls, options_record(), options() (+26 more)

### Community 155 - "vite-plus"
Cohesion: 0.08
Nodes (21): vite-plus, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg, FundingRateEvent (+13 more)

### Community 156 - "ChartPage"
Cohesion: 0.14
Nodes (15): ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays(), setViewTf() (+7 more)

### Community 161 - "M11 · Strategy optimizer + 3D heatmap"
Cohesion: 0.22
Nodes (9): Acceptance (met 2026-12-16), Account (`optimize/portfolio.py`), Dimensions (8 axes from the brief's 5; exhaustive grid, max 200,000), First run (10 coins, 2025-12-16 → 2026-12-16, default grid, 24 s), M11 · Strategy optimizer + 3D heatmap, Monte Carlo (`optimize/montecarlo.py`, owner 2026-12-18), Robustness (`optimize/robustness.py`), Strategy (`analysis/ema_cross.py`) (+1 more)

### Community 164 - "Product overview"
Cohesion: 0.33
Nodes (6): Glossary, Modules, Product overview, Product principles, The tool today: one chart, one desk, What we're building

### Community 169 - "dependencies"
Cohesion: 0.17
Nodes (12): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, lightweight-charts-drawing@0.6.3, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6 (+4 more)

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1315 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `numpy` to `Decision log`, `path`, `test_golden.py`, `formation_volume`, `test_checklist.py`, `helpers.py`, `PatternHit`, `Record`, `1. Who sells what`, `Series`, `CLAUDE.md: start here`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `locate`, `app.py`, `follow_through`, `math`?**
  _High betweenness centrality (0.227) - this node is a cross-community bridge._
- **Are the 96 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 96 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.02666666666666667 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `flowFeed.ts`, `LiquidityService.ts`, `CLAUDE.md: start here`, `LiquidityService`, `BinanceAdapter`, `CandleInterval`, `OkxAdapter`, `vite-plus`, `BaseWebSocketClient`?**
  _High betweenness centrality (0.210) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `load()`) actually correct?**
  _`create_app()` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07155399473222125 - nodes in this community are weakly interconnected._