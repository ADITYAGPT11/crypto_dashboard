# Graph Report - crypto_dashboard  (2026-12-19)

## Corpus Check
- 386 files · ~280,993 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .scss 22, (none) 5, .example 1)

## Summary
- 4677 nodes · 13728 edges · 162 communities (137 shown, 25 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 1379 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d86e7ba5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- mirror
- symbolSearch.ts
- numpy
- strategy/runner.py
- test_candlesticks.py
- useAnalysisApi.ts
- verify.py
- feeds/venues.py
- test_api.py
- PatternHit
- Record
- optimize/runner.py
- MonteCarlo.tsx
- ts_types.py
- DashboardPage.tsx
- LabApi.ts
- DashboardPage.tsx
- types.py
- Builder.tsx
- Trades
- BinanceAdapter.ts
- MarketType
- test_orderflow.py
- strategy/experiment.py
- MarketOverviewService.ts
- .get
- setupDesk.ts
- steps
- package.json
- softCandleSeries.ts
- marketData.ts
- scripts
- PriceChart.tsx
- ChartPage.tsx
- depth/recorder.py
- App.tsx
- FlowService.ts
- compilerOptions
- DepthRecorder
- spec.py
- react
- candles
- Hub
- depthBook.ts
- liquidityHeatmap.ts
- app.py
- orderflowReads.ts
- profile.py
- LiquidityService
- test_checklist.py
- compilerOptions
- start.mjs
- options_service.py
- FlowCollector
- StrategyLab
- get_row
- series.py
- candlesticks.py
- orderflowGuide.ts
- BookSample
- FootprintChart.tsx
- orderflow.py
- ParamSpace
- orderflow_service.py
- react
- time
- flow_service.py
- Candle
- LocalBook
- chartDisplay.ts
- Socket
- OptionsPanel.tsx
- features.py
- Roadmap
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.12-r17`)
- CubeStack.tsx
- depth/recorder.py
- footprint.ts
- test_strategy.py
- confirmation.py
- indicators.ts
- FlowService
- strategy/robustness.py
- DeltaExchangeAdapter.ts
- backtest.py
- follow_through
- engine
- montecarlo.py
- Tooling: what to use and when
- CandleInterval
- OptionOi
- drawPattern.ts
- forward_service.py
- TradeRecorder
- test_optimize.py
- test_options.py
- wall_record.py
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- Series
- CLAUDE.md: start here
- M10 · Order flow & volume (ATAS-grade, crypto)
- LiquidityPanel.tsx
- optimize_service.py
- optimizer.ts
- OrderFlowPage.tsx
- convert.py
- schema.ts
- LiveMarketDataService
- tickerStats.test.ts
- HistoryService.ts
- Market
- watchlistStorage.ts
- Project map
- MarketTable.tsx
- OrderFlowGuide.tsx
- useLiveCandle.ts
- overlaySettings.ts
- typing
- test_taker_volume.py
- README.md
- FpBar
- .okx
- Space
- footprint.py
- BaseWebSocketClient
- record.py
- Socket
- OptimizerApi.ts
- .tx
- FakeSocket
- WalkForward.tsx
- Socket
- Explorer.tsx
- test_orderflow_api.py
- OkxAdapter
- options/collector.py
- OkxAdapter.ts
- M12 · Strategy Lab (rule-based strategies as data)
- GreenMTM
- M11 · Strategy optimizer + 3D heatmap
- Product overview

## God Nodes (most connected - your core abstractions)
1. `Series` - 167 edges
2. `create_app()` - 121 edges
3. `Out` - 93 edges
4. `Decision log` - 84 edges
5. `Store` - 74 edges
6. `ChartPage()` - 65 edges
7. `react` - 65 edges
8. `CandleInterval` - 48 edges
9. `Candle` - 48 edges
10. `vite-plus` - 47 edges

## Surprising Connections (you probably didn't know these)
- `2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts` --references--> `OrderBookService`  [INFERRED]
  docs/context/DECISIONS.md → src/services/OrderBookService.ts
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

## Communities (162 total, 25 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (76): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+68 more)

### Community 1 - "mirror"
Cohesion: 0.08
Nodes (25): mirror(), path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom (+17 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (35): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+27 more)

### Community 3 - "numpy"
Cohesion: 0.11
Nodes (19): _Side, atr(), ema(), rolling_vwap(), rsi(), sma(), supertrend(), _call_side() (+11 more)

### Community 4 - "strategy/runner.py"
Cohesion: 0.08
Nodes (28): _cube(), export(), _lab(), fingerprint(), Progress, chunks(), StrategyLab, days_in() (+20 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "useAnalysisApi.ts"
Cohesion: 0.11
Nodes (30): Files, ForwardOut, OptionsOut, ResearchOut, ScannerOut, IDLE, orderflowKey(), useAnalysis() (+22 more)

### Community 7 - "verify.py"
Cohesion: 0.08
Nodes (29): first_move(), first_moves(), Result, _run(), tally(), add(), part(), Tally (+21 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.14
Nodes (37): Funding, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse(), parse() (+29 more)

### Community 9 - "test_api.py"
Cohesion: 0.23
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 10 - "PatternHit"
Cohesion: 0.09
Nodes (32): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+24 more)

### Community 11 - "Record"
Cohesion: 0.05
Nodes (33): Record, forward(), AlertError, message(), Notifier, _pct(), _price(), _Redact (+25 more)

### Community 12 - "optimize/runner.py"
Cohesion: 0.09
Nodes (15): Dataset, Lab, resolve(), Funding, Window, default_workers(), _lab(), load_dataset() (+7 more)

### Community 13 - "MonteCarlo.tsx"
Cohesion: 0.17
Nodes (18): MonteCarloOut, Fan(), line(), sx(), sy(), money(), MonteCarlo(), PAD (+10 more)

### Community 14 - "ts_types.py"
Cohesion: 0.22
Nodes (7): generate(), _literal(), _one_tuple(), _top_union(), _ts(), _wrap(), test_schema_ts_is_up_to_date()

### Community 15 - "DashboardPage.tsx"
Cohesion: 0.08
Nodes (38): PatternOut, ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays() (+30 more)

### Community 16 - "LabApi.ts"
Cohesion: 0.07
Nodes (53): LabConfigOut, LabCountOut, LabExperimentOut, LabOut, LabParamOut, LabResultsOut, LabRobustnessOut, LabRunIn (+45 more)

### Community 17 - "DashboardPage.tsx"
Cohesion: 0.10
Nodes (25): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE (+17 more)

### Community 18 - "types.py"
Cohesion: 0.24
Nodes (11): _intact(), locate(), block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time(), test_zone_broken_before_confirmation_does_not_count() (+3 more)

### Community 19 - "Builder.tsx"
Cohesion: 0.09
Nodes (43): Compare, FeatureTypeOut, Group, Not, ParamDef, TemplateOut, Trend, Builder() (+35 more)

### Community 20 - "Trades"
Cohesion: 0.16
Nodes (6): group_trades(), infer_tick(), parse_aggtrades_csv(), Trades, test_one_taker_order_across_prices_is_one_group(), test_parse_csv_with_and_without_header()

### Community 21 - "BinanceAdapter.ts"
Cohesion: 0.11
Nodes (18): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BINANCE_STREAM_TAIL, BinanceAdapter, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, binanceSocketFor(), BinanceStreamKind (+10 more)

### Community 22 - "MarketType"
Cohesion: 0.13
Nodes (12): LiquidityHistoryService, OrderBookService, Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol() (+4 more)

### Community 23 - "test_orderflow.py"
Cohesion: 0.11
Nodes (17): build(), build_day(), DayData, ddays(), fp5(), _key(), make_days(), synthetic_trades() (+9 more)

### Community 24 - "strategy/experiment.py"
Cohesion: 0.11
Nodes (17): _acyclic(), visit(), check_resolved(), _operand_ok(), _operands(), Plan, args_of(), operand_ok() (+9 more)

### Community 25 - "MarketOverviewService.ts"
Cohesion: 0.09
Nodes (27): getSnapshot(), subscribe(), useMarketOverview(), EVERY, Fetcher, MarketOverview, MarketOverviewService, setState() (+19 more)

### Community 26 - ".get"
Cohesion: 0.28
Nodes (3): DayCache, load_day(), save_day()

### Community 27 - "setupDesk.ts"
Cohesion: 0.07
Nodes (58): AnalysisOut, ForwardRecordOut, OccurrenceOut, RecordOut, ResearchGroupOut, VerificationOut, CHECK_ICON, DeskSetup (+50 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.07
Nodes (35): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1, dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, react@^19.1.1 (+27 more)

### Community 30 - "softCandleSeries.ts"
Cohesion: 0.17
Nodes (12): faceGradient(), SOFT_COLORS, SoftCandleData, SoftCandleRenderer, Target, Rect, SoftCandleGeometry, softCandleGeometry() (+4 more)

### Community 31 - "marketData.ts"
Cohesion: 0.09
Nodes (21): eventemitter3, NONE, raw, NONE, LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityLevel, MAX_LIQUIDITY_FRAMES (+13 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "PriceChart.tsx"
Cohesion: 0.06
Nodes (46): lightweight-charts@^5.2.1, lightweight-charts, drawBigTrades(), drawFootprint(), clearHeatmap(), drawDepthProfile(), drawHeatmap(), labelLayer() (+38 more)

### Community 34 - "ChartPage.tsx"
Cohesion: 0.05
Nodes (47): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, FLOW_QUERY, FLOW_TFS, DrawingToolbar(), TOOLS, Icon(), P (+39 more)

### Community 35 - "depth/recorder.py"
Cohesion: 0.10
Nodes (17): _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket(), book() (+9 more)

### Community 36 - "App.tsx"
Cohesion: 0.15
Nodes (10): react-router-dom, App(), ChartPage, LabPage, OptimizePage, OrderFlowPage, RealTimeClock(), LINKS (+2 more)

### Community 37 - "FlowService.ts"
Cohesion: 0.10
Nodes (25): API_BASE, ApiError, apiGet(), apiSend(), apiUrl(), Fetcher, OFFLINE_HINT, Query (+17 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "DepthRecorder"
Cohesion: 0.10
Nodes (13): DepthRecorder, resnapshot(), session(), session(), sub(), session(), session(), session() (+5 more)

### Community 40 - "spec.py"
Cohesion: 0.11
Nodes (17): _bars(), _compare(), Evaluator, operands(), _prev(), Setup, uses_level(), Compare (+9 more)

### Community 41 - "react"
Cohesion: 0.08
Nodes (51): BubbleMap(), Period, CoinSearch(), Correlation(), clock(), signed(), tone(), usdCompact() (+43 more)

### Community 42 - "candles"
Cohesion: 0.13
Nodes (19): resample(), candles(), chop(), test_bullish_break_of_structure_and_its_order_block(), test_choch_is_the_first_break_against_the_trend(), test_demand_zone_from_base_and_departure_then_tested_held_and_broken(), test_fair_value_gap_and_fill(), test_no_base_no_zone() (+11 more)

### Community 43 - "Hub"
Cohesion: 0.13
Nodes (10): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price() (+2 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.20
Nodes (12): pollDeep(), BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels() (+4 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.17
Nodes (20): DepthExchange, FeedState, FetchJson, SAMPLE_MS, farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK (+12 more)

### Community 46 - "app.py"
Cohesion: 0.05
Nodes (62): create_app(), depth_history(), health(), lab_overview(), optimize_overview(), overview(), AccountIn, AnalysisOut (+54 more)

### Community 47 - "orderflowReads.ts"
Cohesion: 0.10
Nodes (38): FlowVenueOut, SessionOut, Funding, Liq, liqBubbles(), liqTotals(), oiByBar(), oiChangePct() (+30 more)

### Community 48 - "profile.py"
Cohesion: 0.12
Nodes (15): accepted_beyond(), classify(), composite(), developing_state(), naked_pocs(), nodes(), Profile, profile_of() (+7 more)

### Community 49 - "LiquidityService"
Cohesion: 0.13
Nodes (5): IDLE, emptyFeeds(), LiquidityService, resnapshot(), LiquiditySnapshot

### Community 50 - "test_checklist.py"
Cohesion: 0.16
Nodes (17): Check, checker(), check(), formation_volume(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend() (+9 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "options_service.py"
Cohesion: 0.11
Nodes (20): analysis(), candles(), flow_history(), forward_route(), options_record(), options_route(), orderflow_route(), research_route() (+12 more)

### Community 54 - "FlowCollector"
Cohesion: 0.12
Nodes (11): _book_frame(), history(), _status_frame(), stream(), tick(), venue_status(), FlowFeedOut, Feed (+3 more)

### Community 55 - "StrategyLab"
Cohesion: 0.11
Nodes (12): _done(), Exit, exit_trade(), risk_unit(), View, views(), Compiled, resolve() (+4 more)

### Community 56 - "get_row"
Cohesion: 0.10
Nodes (20): lab_action(), _lab_call(), lab_config(), lab_create(), lab_delete(), lab_events(), lab_export(), lab_get() (+12 more)

### Community 57 - "series.py"
Cohesion: 0.07
Nodes (21): JobState, ResearchJob, _merge(), run(), Study, verdict_of(), benjamini_hochberg(), binom_sf() (+13 more)

### Community 58 - "candlesticks.py"
Cohesion: 0.15
Nodes (10): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+2 more)

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.10
Nodes (36): ConfirmationOut, FlowSignalOut, GapCandleOut, OrderflowOut, FlowPanel(), Props, tradedToday(), LatestTestCard() (+28 more)

### Community 60 - "BookSample"
Cohesion: 0.19
Nodes (10): CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap(), sampleEnd() (+2 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.09
Nodes (48): FpBarOut, banner(), CellMode, DOWN, drawBigTrades(), drawCandleOnly(), drawCells(), drawGaps() (+40 more)

### Community 62 - "orderflow.py"
Cohesion: 0.14
Nodes (17): analyze_orderflow(), OrderflowAnalysis, big_trades(), BigTrade, _bull(), cell_floors(), describe(), detect() (+9 more)

### Community 63 - "ParamSpace"
Cohesion: 0.18
Nodes (8): check(), _sample(), canonical(), ParamSpace, test_every_template_runs_and_reports_finite_figures(), test_identical_tests_share_one_run_and_neighbours_skip_them(), test_ranges_constraints_and_linked_values(), test_setups_never_look_ahead()

### Community 64 - "orderflow_service.py"
Cohesion: 0.09
Nodes (20): Params, _day_of(), gap_spans(), OrderflowService, _r(), _rec(), BackfillOut, BigTradeOut (+12 more)

### Community 65 - "react"
Cohesion: 0.13
Nodes (19): react, formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, PriceRow(), Props (+11 more)

### Community 66 - "time"
Cohesion: 0.07
Nodes (16): lab_count(), count(), create(), experiment_from_in(), _cell(), _forward(), main(), _optimize() (+8 more)

### Community 67 - "flow_service.py"
Cohesion: 0.17
Nodes (8): bucket(), FlowLiqOut, FlowVenueOut, Minute, Liquidation, FlowStore, test_bucket_sums_and_keeps_last_values(), test_store_round_trip()

### Community 68 - "Candle"
Cohesion: 0.07
Nodes (16): Candle, BinanceKlines, _row(), SourceUnavailable, aggregate(), flush(), BinanceTickArchive, FakeSource (+8 more)

### Community 69 - "LocalBook"
Cohesion: 0.29
Nodes (4): Feed, BinanceBookSync, LocalBook, book()

### Community 70 - "chartDisplay.ts"
Cohesion: 0.13
Nodes (26): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Layers, Props (+18 more)

### Community 72 - "OptionsPanel.tsx"
Cohesion: 0.14
Nodes (17): OptionStrikeOut, OptionWallPointOut, WallRecordOut, OptionsPanel(), Props, rate(), STATE_TEXT, usd() (+9 more)

### Community 73 - "features.py"
Cohesion: 0.13
Nodes (14): Arg, _bbands(), _donchian(), feature_lengths(), FeatureBook, dep(), FeatureType, _nan() (+6 more)

### Community 74 - "Roadmap"
Cohesion: 0.22
Nodes (9): M11 · Strategy optimizer ✅ (2026-12-16, alongside Phase 4), M12 · Strategy Lab ✅ (2026-12-19, alongside Phase 4), Parking lot (ideas, not scheduled), Phase 1 · The pieces ✅ (2026-10 → 2026-12-02), Phase 2 · One advanced tool ✅ (2026-12-03; two items left), Phase 3 · Measure for real ✅ (2026-12-03), Phase 4 · Forward record + alerts (current: built 2026-12-03, now it needs time), Phase 5 · Risk + confirmations (+1 more)

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.12-r17`)"
Cohesion: 0.13
Nodes (15): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Double confirmation (r17: `analysis/follow_through.py`), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Options call / put walls (M10, r15: `analysis/options.py`) (+7 more)

### Community 77 - "CubeStack.tsx"
Cohesion: 0.12
Nodes (33): CubeStack(), pick(), Face, inside(), SIDE_NAMES, START, Explorer3D(), START (+25 more)

### Community 78 - "depth/recorder.py"
Cohesion: 0.07
Nodes (28): BinanceBookSync, BinanceDiff, BybitBookMsg, BybitBookSync, CoinbaseBookMsg, CoinbaseBookSync, far_book(), LocalBook (+20 more)

### Community 79 - "footprint.ts"
Cohesion: 0.13
Nodes (13): useBigTrades(), useFootprint(), useLiveTrades(), autoStep(), barOpen(), compactVolume(), FootprintBook, FootprintRow (+5 more)

### Community 80 - "test_strategy.py"
Cohesion: 0.13
Nodes (15): parse(), space_of(), _coin(), _key(), _spec(), test_bad_specs_fail_before_running(), test_effective_trials_collapse_correlated_tries(), test_exit_rule_fires_on_the_close_and_fills_next_open() (+7 more)

### Community 81 - "confirmation.py"
Cohesion: 0.16
Nodes (13): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+5 more)

### Community 82 - "indicators.ts"
Cohesion: 0.24
Nodes (15): aligned(), atr(), CandleLike, ema(), emaSeries(), macd(), MacdPoint, rsi() (+7 more)

### Community 83 - "FlowService"
Cohesion: 0.13
Nodes (9): Health (2026-12-19), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists, useFlow() (+1 more)

### Community 84 - "strategy/robustness.py"
Cohesion: 0.09
Nodes (22): cell(), day_curve(), matrix(), scores(), _seg(), Stats, windows(), basket_returns() (+14 more)

### Community 85 - "DeltaExchangeAdapter.ts"
Cohesion: 0.15
Nodes (9): DeltaExchangeAdapter, DeltaFundingRateMessage, DeltaSubscribeMsg, DeltaTradeMessage, normalizeDeltaSymbol(), DOWN_AFTER_FAILED_RECONNECTS, stateAfterClose(), BaseWSOptions (+1 more)

### Community 86 - "backtest.py"
Cohesion: 0.07
Nodes (25): wilson(), _at(), daily(), _dd(), detail(), downsample(), _group(), _month() (+17 more)

### Community 87 - "follow_through"
Cohesion: 0.35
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

### Community 91 - "CandleInterval"
Cohesion: 0.21
Nodes (7): CandleListener, CandleService, CandleData, CandleInterval, candleKey(), mergeCandle(), prependCandles()

### Community 92 - "OptionOi"
Cohesion: 0.15
Nodes (20): OptionOi, bybit(), parse(), delta(), parse(), deribit(), parse(), _deribit_rows() (+12 more)

### Community 93 - "drawPattern.ts"
Cohesion: 0.07
Nodes (38): CheckOut, Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn (+30 more)

### Community 94 - "forward_service.py"
Cohesion: 0.14
Nodes (8): _rec(), _rec(), research(), ForwardCaseOut, ForwardRecordOut, RecordOut, ResearchGroupOut, ResearchOut

### Community 95 - "TradeRecorder"
Cohesion: 0.06
Nodes (16): Job, Sink, TickBackfill, DayBuffer, Feed, TradeRecorder, FakeRest, live() (+8 more)

### Community 96 - "test_optimize.py"
Cohesion: 0.07
Nodes (47): Account, AccountError, _cand(), _coin(), FakeData, fill_store(), _metrics(), _runner() (+39 more)

### Community 97 - "test_options.py"
Cohesion: 0.13
Nodes (16): profile(), select(), spot_estimate(), Strike, walls(), Walls, wall_points(), oi() (+8 more)

### Community 98 - "wall_record.py"
Cohesion: 0.17
Nodes (16): grid_step(), known_walls(), measure(), WallSnap, at_wall(), series(), snaps(), test_both_sides_in_one_bar_is_a_break() (+8 more)

### Community 109 - "Series"
Cohesion: 0.06
Nodes (36): Checklist, Analysis, analyze(), detect_levels(), Occurrence, FollowThrough, detect_fvgs(), detect_structure() (+28 more)

### Community 110 - "CLAUDE.md: start here"
Cohesion: 0.22
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.25
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "LiquidityPanel.tsx"
Cohesion: 0.25
Nodes (7): DepthOut, DEPTH_HISTORY_MINUTES, DepthHistory, IDLE, LOADING, useDepthHistory(), columnsToSamples()

### Community 113 - "optimize_service.py"
Cohesion: 0.06
Nodes (49): _opt_call(), optimize_action(), optimize_config(), optimize_count(), optimize_create(), optimize_export(), optimize_get(), optimize_montecarlo() (+41 more)

### Community 114 - "optimizer.ts"
Cohesion: 0.09
Nodes (28): AccountIn, SpecIn, SpecOut, Form, fromSpec(), Props, SetupForm(), num() (+20 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.06
Nodes (43): FlowLiqOut, FlowMinuteOut, BookShares(), ChartLegend(), LegendShow, BAR_MS, BOOK_EXCHANGES, DEFAULT (+35 more)

### Community 116 - "convert.py"
Cohesion: 0.10
Nodes (19): coverage(), levels(), occurrence(), _point(), record(), _t(), verification(), CheckOut (+11 more)

### Community 117 - "schema.ts"
Cohesion: 0.04
Nodes (53): AccountOut, BackfillOut, BigTradeOut, CatalogOut, CoverageOut, DepthColumnOut, DepthFeedOut, DsrOut (+45 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.11
Nodes (5): (earlier) · Per-cell pub/sub store instead of React state for prices, FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "tickerStats.test.ts"
Cohesion: 0.27
Nodes (11): formatCompact(), formatCompactQty(), formatCompactUsd(), formatSignedPercent(), trimCompactZeros(), BINANCE_ROW, OKX_ROW, finiteNumber() (+3 more)

### Community 120 - "HistoryService.ts"
Cohesion: 0.09
Nodes (26): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, CandlesOut, EMPTY, LOADING, TfHistory, useHistories(), NO_CANDLES, researchUniverse() (+18 more)

### Community 122 - "Market"
Cohesion: 0.16
Nodes (6): angle(), confirm(), Cross, crosses(), Setup, Market

### Community 123 - "watchlistStorage.ts"
Cohesion: 0.27
Nodes (8): setWatchlist(), makeStorage(), DEFAULT_WATCHLIST, loadWatchlist(), parseWatchlist(), readStoredWatchlist(), saveWatchlist(), WATCHLIST_STORAGE_KEY

### Community 124 - "Project map"
Cohesion: 0.40
Nodes (4): Browser data flow, Endpoints used, Pages, Project map

### Community 125 - "MarketTable.tsx"
Cohesion: 0.14
Nodes (15): ConnectionStatus(), ConnectionStatusProps, LABELS, Connections(), DOT, EXCHANGES, DataHealth(), DOT (+7 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.22
Nodes (9): LIMITS, OrderFlowGuide(), TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic() (+1 more)

### Community 127 - "useLiveCandle.ts"
Cohesion: 0.29
Nodes (6): LiveCandle, NONE, useLiveCandle(), LIVE_STALE_MS, LiveSource, pickLive()

### Community 128 - "overlaySettings.ts"
Cohesion: 0.12
Nodes (23): FILTERS, Flag, SHOW, FairValueGap, OrderBlock, Zone, Band, dedupe() (+15 more)

### Community 129 - "typing"
Cohesion: 0.06
Nodes (22): PatternSpec, flow_stream(), is_at_least(), last_closed_open(), parse_timeframe(), is_canonical(), to_exchange_symbol(), _depth_symbols() (+14 more)

### Community 133 - "test_taker_volume.py"
Cohesion: 0.09
Nodes (9): Coverage, _month_starts(), _migrate(), Store, test_recorder_adds_up_all_five_exchanges(), now(), test_store_keeps_only_the_retention_window(), test_old_store_gains_the_column_and_refetches_candles() (+1 more)

### Community 134 - "README.md"
Cohesion: 0.14
Nodes (5): Architecture, Grow only when measured, Running 24/7 (Phase 4), Stack, System at a glance

### Community 135 - "FpBar"
Cohesion: 0.24
Nodes (5): imbalances(), FpBar, _bar(), test_absorption_on_a_crafted_low(), test_diagonal_imbalance_and_stacks()

### Community 137 - "Space"
Cohesion: 0.08
Nodes (22): distinct(), analyse(), deflated_sharpe(), expected_max_sharpe(), _f(), _nanmax(), _nanmedian(), neighbourhood() (+14 more)

### Community 138 - "footprint.py"
Cohesion: 0.32
Nodes (3): auto_bar_volume(), auto_mult(), nice_step()

### Community 139 - "BaseWebSocketClient"
Cohesion: 0.15
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 140 - "record.py"
Cohesion: 0.09
Nodes (10): WallRecord, _Coin, MinuteSource, WallRecords, OptionsStore, WallPoint, OkxCandles, FakeOkx (+2 more)

### Community 142 - "OptimizerApi.ts"
Cohesion: 0.12
Nodes (28): ConfigOut, CountOut, ExperimentOut, GroupOut, OptimizerOut, WalkForwardIn, WalkForwardOut, ConfigDetail() (+20 more)

### Community 147 - ".tx"
Cohesion: 0.09
Nodes (7): OptimizerRunner, _analysis(), AnalysisRow, ExperimentRow, OptStore, _row(), 2026-12-19 · Strategy Lab: specs compile onto M11's simulator; M11 stays the golden master

### Community 149 - "WalkForward.tsx"
Cohesion: 0.13
Nodes (23): WfCellOut, Body(), Groups(), money(), pct(), tone(), LineChart(), PAD (+15 more)

### Community 151 - "Explorer.tsx"
Cohesion: 0.13
Nodes (23): AxisOut, MetricOut, ResultsOut, Props, Props, defaultAxes(), describeConfig(), Explorer() (+15 more)

### Community 152 - "test_orderflow_api.py"
Cohesion: 0.43
Nodes (4): FakeTicks, test_days_on_screen_download_first(), test_orderflow_endpoint(), test_orderflow_rejects_bad_bars()

### Community 153 - "OkxAdapter"
Cohesion: 0.13
Nodes (6): OkxAdapter, toOkxBar(), CandleSources, MarketDataService, onStatus(), ConnectionStatusPayload

### Community 154 - "options/collector.py"
Cohesion: 0.10
Nodes (7): Coin, OptionsCollector, VenueState, fake_fetch(), test_one_venue_failing_never_blocks_the_others(), test_options_endpoint(), test_options_off()

### Community 155 - "OkxAdapter.ts"
Cohesion: 0.17
Nodes (12): fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, CANDLE_INTERVALS, INTERVAL_TO_MS, MAX_CANDLE_BUFFER, normalizeHistory() (+4 more)

### Community 156 - "M12 · Strategy Lab (rule-based strategies as data)"
Cohesion: 0.29
Nodes (7): Acceptance, API (`/api/v1/lab`), M12 · Strategy Lab (rule-based strategies as data), Robustness suite (`strategy/robustness.py`, runs by itself after the grid), Spec (`strategy/spec.py`), Templates (`strategy/templates.py`), Trial ledger (`strategy/ledger.py`)

### Community 157 - "GreenMTM"
Cohesion: 0.40
Nodes (5): Attribution, GreenMTM, Project context, Quick start, Run the engine 24/7 (forward log, alerts, walls, flow)

### Community 161 - "M11 · Strategy optimizer + 3D heatmap"
Cohesion: 0.20
Nodes (10): Acceptance (met 2026-12-16), Account (`optimize/portfolio.py`), Dimensions (8 axes from the brief's 5; exhaustive grid, max 200,000), First run (10 coins, 2025-12-16 → 2026-12-16, default grid, 24 s), Longest run (2020-01-01 → 2026-12-17, 1h / 4h / 1d, default grid), M11 · Strategy optimizer + 3D heatmap, Monte Carlo (`optimize/montecarlo.py`, owner 2026-12-18), Robustness (`optimize/robustness.py`) (+2 more)

### Community 164 - "Product overview"
Cohesion: 0.33
Nodes (6): Glossary, Modules, Product overview, Product principles, The tool today: one chart, one desk, What we're building

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1443 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `useAnalysisApi.ts` to `symbolSearch.ts`, `LabApi.ts`, `DashboardPage.tsx`, `MarketType`, `OkxAdapter`, `MarketOverviewService.ts`, `marketData.ts`, `LiquidityService`, `orderflowGuide.ts`, `react`, `chartDisplay.ts`, `footprint.ts`, `FlowService`, `CandleInterval`, `LiquidityPanel.tsx`, `LiveMarketDataService`, `HistoryService.ts`, `Project map`, `MarketTable.tsx`, `useLiveCandle.ts`?**
  _High betweenness centrality (0.245) - this node is a cross-community bridge._
- **Are the 117 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 117 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.02631578947368421 - nodes in this community are weakly interconnected._
- **Why does `GreenMTM engine (`backend/src/greenmtm/`, Python)` connect `strategy/runner.py` to `test_optimize.py`, `verify.py`, `feeds/venues.py`, `features.py`, `spec.py`, `Record`, `optimize/runner.py`, `Series`, `Project map`, `optimize_service.py`, `.tx`, `StrategyLab`, `backtest.py`, `test_orderflow.py`, `OptionOi`, `ParamSpace`, `orderflow.py`, `TradeRecorder`?**
  _High betweenness centrality (0.230) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `load()`) actually correct?**
  _`create_app()` has 34 INFERRED edges - model-reasoned connections that need verification._
- **Should `mirror` be split into smaller, more focused modules?**
  _Cohesion score 0.07596153846153846 - nodes in this community are weakly interconnected._