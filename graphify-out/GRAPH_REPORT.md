# Graph Report - crypto_dashboard  (2026-12-16)

## Corpus Check
- 351 files · ~242,475 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: .scss 21, (none) 5, .example 1)

## Summary
- 4004 nodes · 11364 edges · 166 communities (134 shown, 32 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 1099 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e229da9a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- wall_record.py
- series.py
- test_candlesticks.py
- ApiResource
- Series
- feeds/venues.py
- app.py
- PatternHit
- Record
- Candle
- marketData.ts
- ts_types.py
- detectionConfig.ts
- overlaySettings.ts
- FakeSocket
- PriceCell.tsx
- profile.py
- DayData
- Store
- BinanceAdapter.ts
- test_orderflow.py
- indicatorRegistry.ts
- MarketOverviewService.ts
- Params
- setupDesk.ts
- steps
- package.json
- softCandleSeries.ts
- footprint.ts
- scripts
- engine.py
- ChartPage.tsx
- math
- react-router-dom
- flowFeed.ts
- compilerOptions
- DepthRecorder
- indicators.py
- MarketOverview.tsx
- candles
- parse_levels
- depthBook.ts
- liquidityHeatmap.ts
- schemas.py
- orderflowReads.ts
- LocalBook
- LiquidityService
- verify.py
- compilerOptions
- start.mjs
- convert.py
- BaseWebSocketClient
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
- MarketType
- MarketOverviewService
- marketStats.ts
- Service
- LocalBook
- TickerStatsService.ts
- Socket
- test_options.py
- client.ts
- Roadmap
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.12-r17`)
- dependencies
- .clear
- allowScripts
- parse_coinbase_book
- _json
- indicators.ts
- Project status
- BinanceAdapter
- useMarketOverview.ts
- backtest.py
- follow_through
- engine
- LiquidityHistoryService.ts
- Tooling: what to use and when
- SoftCandleSeries
- OptionOi
- timeframeMapping.ts
- options_service.py
- TradeRecorder
- test_optimize.py
- watchlistStorage.ts
- DeltaExchangeAdapter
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
- create_app
- schema.ts
- LiveMarketDataService
- numpy
- BybitBookSync
- ema_cross.py
- LiquidityService.ts
- README.md
- react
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
- PatternRows.tsx
- OptimizerApi.ts
- OptimizerRunner
- Space
- ConfigDetail.tsx
- Explorer3D.tsx
- Explorer.tsx
- Lab
- OkxAdapter
- Trades
- load_dataset
- tickerStats.test.ts
- research_service.py
- test_feeds_parse.py
- AlertError
- FlowService
- M11 · Strategy optimizer + 3D heatmap
- Sink
- GreenMTM engine (`backend/src/greenmtm/`, Python)
- Product overview

## God Nodes (most connected - your core abstractions)
1. `Series` - 147 edges
2. `create_app()` - 90 edges
3. `Decision log` - 80 edges
4. `Store` - 66 edges
5. `ChartPage()` - 65 edges
6. `Out` - 64 edges
7. `react` - 57 edges
8. `Candle` - 48 edges
9. `CandleInterval` - 48 edges
10. `PatternHit` - 45 edges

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

## Communities (166 total, 32 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (74): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+66 more)

### Community 1 - "path"
Cohesion: 0.08
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.11
Nodes (26): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+18 more)

### Community 3 - "wall_record.py"
Cohesion: 0.15
Nodes (19): _call_side(), grid_step(), known_walls(), measure(), _rec(), Touch, WallSnap, at_wall() (+11 more)

### Community 4 - "series.py"
Cohesion: 0.05
Nodes (27): is_at_least(), JobState, ResearchJob, run_tf(), GroupResult, items_of(), _merge(), run() (+19 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "ApiResource"
Cohesion: 0.22
Nodes (5): ApiResource, EMPTY, Entry, ResourceOptions, ResourceState

### Community 7 - "Series"
Cohesion: 0.09
Nodes (19): Zone, _body(), detect_zones(), _is_base(), _range(), _track(), Series, real_eth_4h() (+11 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.19
Nodes (29): Funding, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse(), parse() (+21 more)

### Community 9 - "app.py"
Cohesion: 0.06
Nodes (13): PatternSpec, is_canonical(), to_exchange_symbol(), _depth_symbols(), _forward_tfs(), _universe(), _client(), _ms() (+5 more)

### Community 10 - "PatternHit"
Cohesion: 0.08
Nodes (33): bull_flags(), _bullish(), cups_with_handle(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders(), _not_rising() (+25 more)

### Community 11 - "Record"
Cohesion: 0.06
Nodes (30): Record, forward(), _rec(), last_closed_open(), message(), Notifier, _pct(), ForwardJob (+22 more)

### Community 12 - "Candle"
Cohesion: 0.05
Nodes (21): WallRecord, Candle, BinanceKlines, SourceUnavailable, _Coin, MinuteSource, WallRecords, aggregate() (+13 more)

### Community 13 - "marketData.ts"
Cohesion: 0.06
Nodes (51): vite-plus, fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, toOkxBar(), EMPTY, LOADING (+43 more)

### Community 14 - "ts_types.py"
Cohesion: 0.26
Nodes (6): generate(), _literal(), _one_tuple(), _ts(), _wrap(), test_schema_ts_is_up_to_date()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (27): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+19 more)

### Community 16 - "overlaySettings.ts"
Cohesion: 0.11
Nodes (24): FILTERS, Flag, SHOW, FairValueGap, OrderBlock, Zone, HeatContrast, Band (+16 more)

### Community 17 - "FakeSocket"
Cohesion: 0.31
Nodes (4): fake_connect(), connect(), fake_fetch(), FakeSocket

### Community 18 - "PriceCell.tsx"
Cohesion: 0.24
Nodes (11): formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness(), useLiveFundingRate() (+3 more)

### Community 19 - "profile.py"
Cohesion: 0.11
Nodes (13): accepted_beyond(), classify(), developing_state(), nodes(), Profile, profile_of(), session_infos(), sessions() (+5 more)

### Community 20 - "DayData"
Cohesion: 0.11
Nodes (9): build_day(), DayCache, DayData, load_day(), save_day(), TickSource, ddays(), fp5() (+1 more)

### Community 21 - "Store"
Cohesion: 0.05
Nodes (25): bucket(), _cell(), _forward(), main(), _optimize(), parse_timeframe(), Settings, Minute (+17 more)

### Community 22 - "BinanceAdapter.ts"
Cohesion: 0.06
Nodes (22): eventemitter3, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, buildSnapshot(), CombinedStreamMsg (+14 more)

### Community 23 - "test_orderflow.py"
Cohesion: 0.10
Nodes (20): detect(), auto_bar_volume(), auto_mult(), build(), mirror(), nice_step(), _bar(), _key() (+12 more)

### Community 24 - "indicatorRegistry.ts"
Cohesion: 0.08
Nodes (27): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, DrawingToolbar(), TOOLS, Icon(), P, CATEGORIES, IndicatorsDialog() (+19 more)

### Community 25 - "MarketOverviewService.ts"
Cohesion: 0.17
Nodes (22): EVERY, Fetcher, MarketOverview, per(), Source, SourceKey, SourceState, FearGreed (+14 more)

### Community 26 - "Params"
Cohesion: 0.21
Nodes (4): imbalances(), Params, _r(), test_days_on_screen_download_first()

### Community 27 - "setupDesk.ts"
Cohesion: 0.07
Nodes (60): AnalysisOut, ForwardOut, OccurrenceOut, RecordOut, ResearchGroupOut, ResearchOut, VerificationOut, CHECK_ICON (+52 more)

### Community 28 - "steps"
Cohesion: 0.10
Nodes (23): defaults, name, runs-on, steps, runs-on, steps, run, jobs (+15 more)

### Community 29 - "package.json"
Cohesion: 0.11
Nodes (22): devDependencies, sass-embedded@^1.92.1, @types/node@^26.6.5, @types/react@^19.1.10, @types/react-dom@^19.1.7, typescript@^7.0.2, vite@npm:@voidzero-dev/vite-plus-core@1.3.0, vite-plus@1.3.0 (+14 more)

### Community 30 - "softCandleSeries.ts"
Cohesion: 0.19
Nodes (12): faceGradient(), SOFT_COLORS, softBarColor(), SoftCandleData, Target, Rect, SoftCandleGeometry, softCandleGeometry() (+4 more)

### Community 31 - "footprint.ts"
Cohesion: 0.10
Nodes (21): drawFootprint(), Footprint, NONE, raw, useFootprint(), NONE, useLiveTrades(), MAX_TRADES_PER_KEY (+13 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "engine.py"
Cohesion: 0.18
Nodes (16): detect_candlesticks(), detect_chart_patterns(), Checklist, Analysis, analyze(), detect_levels(), detect_patterns(), Occurrence (+8 more)

### Community 34 - "ChartPage.tsx"
Cohesion: 0.07
Nodes (44): ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays(), setViewTf() (+36 more)

### Community 35 - "math"
Cohesion: 0.06
Nodes (27): flow_stream(), BinanceBookSync, BinanceDiff, parse_binance_diff(), _Resync, _add(), bucket_for_books(), Column (+19 more)

### Community 36 - "react-router-dom"
Cohesion: 0.17
Nodes (9): react-router-dom, App(), ChartPage, OptimizePage, OrderFlowPage, RealTimeClock(), LINKS, TopNav() (+1 more)

### Community 37 - "flowFeed.ts"
Cohesion: 0.08
Nodes (34): API_BASE, FlowLiqOut, FlowMinuteOut, FlowOut, ms(), pct(), usd(), VenuesPanel() (+26 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "DepthRecorder"
Cohesion: 0.17
Nodes (7): DepthRecorder, resnapshot(), session(), LiveBook, SymbolBooks, now(), run()

### Community 40 - "indicators.py"
Cohesion: 0.12
Nodes (22): Check, checker(), check(), _Side, ema(), rolling_vwap(), rsi(), sma() (+14 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.12
Nodes (30): BubbleMap(), Period, CoinSearch(), Correlation(), DataHealth(), DOT, ago(), clock() (+22 more)

### Community 42 - "candles"
Cohesion: 0.14
Nodes (17): candles(), chop(), test_bullish_break_of_structure_and_its_order_block(), test_choch_is_the_first_break_against_the_trend(), test_demand_zone_from_base_and_departure_then_tested_held_and_broken(), test_fair_value_gap_and_fill(), test_no_base_no_zone(), test_supply_zone_mirrors_demand() (+9 more)

### Community 43 - "parse_levels"
Cohesion: 0.27
Nodes (5): _num(), parse_delta_l2(), parse_levels(), parse_okx_full_book(), test_delta_snapshot_in_base_units()

### Community 44 - "depthBook.ts"
Cohesion: 0.21
Nodes (11): pollDeep(), BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), levels(), parseLevels(), parseOkxBook() (+3 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.20
Nodes (16): bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, liquidityPools(), mergeSamples(), midOf() (+8 more)

### Community 46 - "schemas.py"
Cohesion: 0.07
Nodes (33): _day_of(), gap_spans(), OrderflowService, AccountIn, AccountOut, BackfillOut, BigTradeOut, ConfirmationOut (+25 more)

### Community 47 - "orderflowReads.ts"
Cohesion: 0.08
Nodes (47): ConfirmationOut, FlowVenueOut, FpBarOut, OrderflowOut, SessionOut, Props, Funding, Liq (+39 more)

### Community 48 - "LocalBook"
Cohesion: 0.31
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 49 - "LiquidityService"
Cohesion: 0.16
Nodes (3): LiquidityService, resnapshot(), parseDeltaL2()

### Community 50 - "verify.py"
Cohesion: 0.09
Nodes (30): first_move(), first_moves(), Item, Result, _run(), tally(), add(), part() (+22 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "convert.py"
Cohesion: 0.15
Nodes (16): levels(), occurrence(), _point(), record(), _t(), verification(), CheckOut, FvgOut (+8 more)

### Community 54 - "BaseWebSocketClient"
Cohesion: 0.14
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 55 - "FlowCollector"
Cohesion: 0.14
Nodes (12): _book_frame(), history(), _status_frame(), stream(), tick(), venue_status(), Feed, FlowCollector (+4 more)

### Community 56 - "Architecture"
Cohesion: 0.33
Nodes (5): Architecture, Grow only when measured, Running 24/7 (Phase 4), Stack, System at a glance

### Community 57 - "test_api.py"
Cohesion: 0.21
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 58 - "candlesticks.py"
Cohesion: 0.16
Nodes (8): _Bars, _bullish(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer(), _morning_star()

### Community 59 - "SidePanel.tsx"
Cohesion: 0.12
Nodes (27): FlowSignalOut, FlowPanel(), tradedToday(), LatestTestCard(), NowCard(), pct(), Rec(), SimplePanel() (+19 more)

### Community 60 - "heatmapRender.ts"
Cohesion: 0.19
Nodes (9): CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap(), sampleEnd() (+1 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.09
Nodes (49): clearHeatmap(), drawDepthProfile(), drawHeatmap(), drawOverlay(), x(), xAt(), banner(), CellMode (+41 more)

### Community 62 - "confirmation.py"
Cohesion: 0.09
Nodes (30): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+22 more)

### Community 63 - "PriceChart.tsx"
Cohesion: 0.08
Nodes (30): drawBigTrades(), C, ChartHandle, fixed(), histColor(), IndicatorAction, IndicatorSeries, PriceChart() (+22 more)

### Community 64 - "Liquidation"
Cohesion: 0.13
Nodes (11): CoinFlow, Hub, Subscriber, Liquidation, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go() (+3 more)

### Community 65 - "MarketType"
Cohesion: 0.22
Nodes (5): CandleService, OrderBookService, candleKey(), ExchangeName, MarketType

### Community 66 - "MarketOverviewService"
Cohesion: 0.20
Nodes (3): MarketOverviewService, setState(), source()

### Community 67 - "marketStats.ts"
Cohesion: 0.15
Nodes (24): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+16 more)

### Community 68 - "Service"
Cohesion: 0.15
Nodes (9): coverage(), AnalysisOut, CandlesOut, CatalogOut, PatternOut, ScannerOut, BadRequest, Service (+1 more)

### Community 69 - "LocalBook"
Cohesion: 0.39
Nodes (4): 2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST, Feed, farBook(), LocalBook

### Community 70 - "TickerStatsService.ts"
Cohesion: 0.18
Nodes (9): useTickerStats(), Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol(), TickerStats (+1 more)

### Community 72 - "test_options.py"
Cohesion: 0.07
Nodes (23): profile(), select(), spot_estimate(), Strike, walls(), Walls, wall_points(), OptionsStore (+15 more)

### Community 73 - "client.ts"
Cohesion: 0.24
Nodes (9): ApiError, apiGet(), apiSend(), apiUrl(), Fetcher, OFFLINE_HINT, Query, countSpec() (+1 more)

### Community 74 - "Roadmap"
Cohesion: 0.25
Nodes (8): M11 · Strategy optimizer ✅ (2026-12-16, alongside Phase 4), Parking lot (ideas, not scheduled), Phase 1 · The pieces ✅ (2026-10 → 2026-12-02), Phase 2 · One advanced tool ✅ (2026-12-03; two items left), Phase 3 · Measure for real ✅ (2026-12-03), Phase 4 · Forward record + alerts (current: built 2026-12-03, now it needs time), Phase 5 · Risk + confirmations, Roadmap

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.12-r17`)"
Cohesion: 0.13
Nodes (15): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Double confirmation (r17: `analysis/follow_through.py`), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Options call / put walls (M10, r15: `analysis/options.py`) (+7 more)

### Community 77 - "dependencies"
Cohesion: 0.20
Nodes (10): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6, indicatorts (+2 more)

### Community 78 - ".clear"
Cohesion: 0.18
Nodes (5): OkxBookMsg, OkxBookSync, parse_okx_book(), session(), test_okx_sync_checks_sequence_and_multiplies_contracts()

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "parse_coinbase_book"
Cohesion: 0.31
Nodes (5): CoinbaseBookMsg, CoinbaseBookSync, parse_coinbase_book(), test_coinbase_changes_set_and_remove_levels(), test_coinbase_snapshot_then_changes()

### Community 81 - "_json"
Cohesion: 0.25
Nodes (4): session(), session(), session(), _json()

### Community 82 - "indicators.ts"
Cohesion: 0.24
Nodes (15): aligned(), atr(), CandleLike, ema(), emaSeries(), macd(), MacdPoint, rsi() (+7 more)

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-12-16), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

### Community 84 - "BinanceAdapter"
Cohesion: 0.17
Nodes (5): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), nextRequestId(), toWireSymbol()

### Community 85 - "useMarketOverview.ts"
Cohesion: 0.70
Nodes (3): getSnapshot(), subscribe(), useMarketOverview()

### Community 86 - "backtest.py"
Cohesion: 0.07
Nodes (26): wilson(), Dataset, fingerprint(), Funding, _at(), daily(), _dd(), detail() (+18 more)

### Community 87 - "follow_through"
Cohesion: 0.25
Nodes (12): follow_through(), FollowThrough, hit(), series(), test_a_close_beyond_on_low_volume_does_not_count(), test_a_close_through_the_pattern_extreme_first_invalidates(), test_a_confirmation_after_the_window_is_too_late(), test_a_wick_through_is_not_a_close() (+4 more)

### Community 88 - "engine"
Cohesion: 0.15
Nodes (12): build, env_file, ports, restart, stop_grace_period, volumes, path, required (+4 more)

### Community 89 - "LiquidityHistoryService.ts"
Cohesion: 0.19
Nodes (6): LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityHistoryService, LiquidityLevel, MAX_LIQUIDITY_FRAMES, OrderBookSnapshot

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 91 - "SoftCandleSeries"
Cohesion: 0.22
Nodes (3): mainSeriesFor(), SoftCandleRenderer, SoftCandleSeries

### Community 92 - "OptionOi"
Cohesion: 0.12
Nodes (22): OptionOi, Coin, bybit(), parse(), delta(), parse(), deribit(), parse() (+14 more)

### Community 93 - "timeframeMapping.ts"
Cohesion: 0.06
Nodes (41): CheckOut, Align, drawPattern(), label(), LabelLayer, labelLayer(), pillRect(), softPill() (+33 more)

### Community 94 - "options_service.py"
Cohesion: 0.11
Nodes (12): options_record(), options(), _rec(), wall_record(), OptionsOut, OptionStrikeOut, OptionVenueOut, OptionWallPointOut (+4 more)

### Community 95 - "TradeRecorder"
Cohesion: 0.10
Nodes (15): Job, TickBackfill, Feed, TradeRecorder, FakeRest, live(), test_as_of_is_newest_recorded_trade(), test_backfill_failure_keeps_what_arrived_and_resumes_from_the_hole() (+7 more)

### Community 96 - "test_optimize.py"
Cohesion: 0.09
Nodes (32): Account, simulate(), _cand(), _coin(), FakeData, _metrics(), _runner(), _setup_arrays() (+24 more)

### Community 97 - "watchlistStorage.ts"
Cohesion: 0.27
Nodes (8): setWatchlist(), makeStorage(), DEFAULT_WATCHLIST, loadWatchlist(), parseWatchlist(), readStoredWatchlist(), saveWatchlist(), WATCHLIST_STORAGE_KEY

### Community 109 - "locate"
Cohesion: 0.21
Nodes (11): _intact(), locate(), block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time(), test_zone_broken_before_confirmation_does_not_count() (+3 more)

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
Cohesion: 0.08
Nodes (30): axes_out(), _clean(), _columns(), config(), count(), default_name(), export(), get_row() (+22 more)

### Community 114 - "optimizer.ts"
Cohesion: 0.09
Nodes (32): AccountIn, SpecIn, SpecOut, Form, fromSpec(), Props, SetupForm(), num() (+24 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.07
Nodes (49): Files, BookShares(), ChartLegend(), LegendShow, OrderFlowGuide(), BAR_MS, BOOK_EXCHANGES, DEFAULT (+41 more)

### Community 116 - "create_app"
Cohesion: 0.11
Nodes (25): create_app(), analysis(), candles(), depth_history(), flow_history(), forward_route(), health(), _opt_call() (+17 more)

### Community 117 - "schema.ts"
Cohesion: 0.05
Nodes (55): AccountOut, BackfillOut, BigTradeOut, CandlesOut, CoverageOut, DepthColumnOut, DepthFeedOut, DepthOut (+47 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.11
Nodes (5): (earlier) · Per-cell pub/sub store instead of React state for prices, FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "numpy"
Cohesion: 0.09
Nodes (19): resample(), analyse(), deflated_sharpe(), expected_max_sharpe(), _f(), _nanmax(), _nanmedian(), neighbourhood() (+11 more)

### Community 120 - "BybitBookSync"
Cohesion: 0.25
Nodes (6): BybitBookMsg, BybitBookSync, parse_bybit_book(), test_bybit_gap_means_resync_and_deltas_wait_for_a_snapshot(), test_bybit_snapshot_then_consecutive_deltas(), test_junk_is_ignored()

### Community 122 - "ema_cross.py"
Cohesion: 0.10
Nodes (13): angle(), confirm(), Cross, crosses(), _done(), Exit, exit_trade(), risk_unit() (+5 more)

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "README.md"
Cohesion: 0.17
Nodes (5): Attribution, GreenMTM, Project context, Quick start, Run the engine 24/7 (forward log, alerts, walls, flow)

### Community 125 - "react"
Cohesion: 0.13
Nodes (19): react, ConnectionStatus(), ConnectionStatusProps, LABELS, PriceRow(), Props, PriceTable(), PriceTableProps (+11 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.23
Nodes (8): LIMITS, TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic(), ValueAreaPic()

### Community 129 - "SymbolService.ts"
Cohesion: 0.12
Nodes (9): BinanceInfo, DeltaProducts, OkxInstruments, Source, SOURCES, SourceState, SymbolService, Listing (+1 more)

### Community 134 - "OrderBookService.ts"
Cohesion: 0.29
Nodes (6): Bbo, BboListener, Bucket, Listener, Snapshot, OrderBookBbo

### Community 141 - "PatternRows.tsx"
Cohesion: 0.10
Nodes (24): FvgOut, OrderBlockOut, ZoneOut, CheckTags(), Found, PatternRows(), Props, TAG (+16 more)

### Community 142 - "OptimizerApi.ts"
Cohesion: 0.14
Nodes (23): ConfigOut, CountOut, ExperimentOut, OptimizerOut, ConfigDetail(), day(), ExperimentHeader(), act() (+15 more)

### Community 147 - "OptimizerRunner"
Cohesion: 0.15
Nodes (8): create(), experiment_out(), rerun(), ExperimentOut, OptimizerRunner, Progress, ExperimentRow, _row()

### Community 148 - "Space"
Cohesion: 0.21
Nodes (9): distinct(), groups(), label(), neighbours(), Space, test_neighbours_skip_identical_tests(), test_plateau_beats_an_isolated_peak(), test_runner_runs_every_configuration_and_copies_identical_tests() (+1 more)

### Community 149 - "ConfigDetail.tsx"
Cohesion: 0.16
Nodes (14): GroupOut, Body(), Groups(), money(), pct(), REASONS, SKIPS, tone() (+6 more)

### Community 150 - "Explorer3D.tsx"
Cohesion: 0.18
Nodes (16): AxisOut, MetricOut, CORNERS, Explorer3D(), FACES, Props, rotZ(), shadeColor() (+8 more)

### Community 151 - "Explorer.tsx"
Cohesion: 0.14
Nodes (16): ResultsOut, defaultAxes(), describeConfig(), Explorer(), describe(), PREFER, Props, RANK_COLS (+8 more)

### Community 152 - "Lab"
Cohesion: 0.17
Nodes (5): Lab, Candidate, run_chunk(), Config, test_lab_matches_a_direct_simulation()

### Community 153 - "OkxAdapter"
Cohesion: 0.18
Nodes (4): OkxAdapter, CandleSources, MarketDataService, onStatus()

### Community 154 - "Trades"
Cohesion: 0.13
Nodes (4): DayBuffer, Trades, synthetic_trades(), test_day_keeps_every_unit_of_volume()

### Community 155 - "load_dataset"
Cohesion: 0.18
Nodes (3): base_tf(), _lab(), load_dataset()

### Community 156 - "tickerStats.test.ts"
Cohesion: 0.27
Nodes (10): formatCompact(), formatCompactQty(), formatCompactUsd(), trimCompactZeros(), BINANCE_ROW, OKX_ROW, finiteNumber(), parseBinance24hTicker() (+2 more)

### Community 157 - "research_service.py"
Cohesion: 0.21
Nodes (7): research_route(), _rec(), _rec(), research(), RecordOut, ResearchGroupOut, ResearchOut

### Community 158 - "test_feeds_parse.py"
Cohesion: 0.23
Nodes (8): okx(), run(), test_binance_oi_poll_is_valued_later(), test_binance_perp_trade_liquidation_and_funding(), test_bybit_trades_tickers_and_liquidations(), test_delta_contracts_microseconds_and_percent_funding(), test_okx_contracts_become_base_units(), test_okx_skips_swap_trades_until_contract_value_known()

### Community 159 - "AlertError"
Cohesion: 0.20
Nodes (3): AlertError, Telegram, test_telegram_sends_and_never_leaks_the_token()

### Community 161 - "M11 · Strategy optimizer + 3D heatmap"
Cohesion: 0.29
Nodes (7): Acceptance (met 2026-12-16), Account (`optimize/portfolio.py`), Dimensions (8 axes from the brief's 5; exhaustive grid, max 200,000), First run (10 coins, 2025-12-16 → 2026-12-16, default grid, 24 s), M11 · Strategy optimizer + 3D heatmap, Robustness (`optimize/robustness.py`), Strategy (`analysis/ema_cross.py`)

### Community 163 - "GreenMTM engine (`backend/src/greenmtm/`, Python)"
Cohesion: 0.33
Nodes (5): Browser data flow, Endpoints used, GreenMTM engine (`backend/src/greenmtm/`, Python), Pages, Project map

### Community 164 - "Product overview"
Cohesion: 0.33
Nodes (6): Glossary, Modules, Product overview, Product principles, The tool today: one chart, one desk, What we're building

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1272 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Files` connect `OrderFlowPage.tsx` to `SymbolService.ts`, `symbolSearch.ts`, `ApiResource`, `marketData.ts`, `PriceCell.tsx`, `OkxAdapter`, `footprint.ts`, `FlowService`, `GreenMTM engine (`backend/src/greenmtm/`, Python)`, `MarketOverview.tsx`, `LiquidityService`, `SidePanel.tsx`, `PriceChart.tsx`, `MarketType`, `MarketOverviewService`, `TickerStatsService.ts`, `useMarketOverview.ts`, `LiquidityHistoryService.ts`, `DashboardPage.tsx`, `LiveMarketDataService`, `react`?**
  _High betweenness centrality (0.214) - this node is a cross-community bridge._
- **Are the 100 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 100 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `GreenMTM engine (`backend/src/greenmtm/`, Python)` connect `GreenMTM engine (`backend/src/greenmtm/`, Python)` to `test_optimize.py`, `engine.py`, `feeds/venues.py`, `Record`, `optimize_service.py`, `verify.py`, `DayData`, `Lab`, `OptionOi`, `confirmation.py`, `TradeRecorder`?**
  _High betweenness centrality (0.202) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `load()`) actually correct?**
  _`create_app()` has 22 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07773664727657324 - nodes in this community are weakly interconnected._