# Graph Report - crypto_dashboard  (2026-12-03)

## Corpus Check
- 308 files · ~200,902 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 24 file(s) not represented in the graph (top: .scss 20, (none) 3, .gz 1)

## Summary
- 3245 nodes · 8933 edges · 134 communities (106 shown, 28 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 747 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e91d3012`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- measure
- TradeRecorder
- test_candlesticks.py
- Files
- mirror
- feeds/venues.py
- ExchangeName
- PatternHit
- PriceChart.tsx
- Candle
- CandleInterval
- config.py
- detectionConfig.ts
- timeframeMapping.ts
- FakeSocket
- TickerStatsService.ts
- overlaySettings.ts
- orderflow_service.py
- Store
- OrderBookService.ts
- useDepthHistory.ts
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
- helpers.py
- compilerOptions
- start.mjs
- app.py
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
- MarketType
- MarketOverviewService
- marketStats.ts
- PriceCell.tsx
- LocalBook
- Project map
- Socket
- test_options.py
- time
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
- math
- follow_through
- Product overview
- DayBuffer
- Tooling: what to use and when
- SoftCandleSeries
- watchlistStorage.ts
- tickerStats.test.ts
- options_service.py
- test_backfill.py
- OkxAdapter
- flow_service.py
- MarketDataService
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- Job
- CLAUDE.md: start here
- M10 · Order flow & volume (ATAS-grade, crypto)
- react
- feeds/collector.py
- marketData.ts
- OrderFlowPage.tsx
- DeltaExchangeAdapter
- schema.ts
- LiveMarketDataService
- useMarketOverview.ts
- OkxBookSync
- LiquidityHistoryService.ts
- LiquidityService.ts
- GreenMTM
- MarketDataService.ts
- OrderFlowGuide.tsx
- FakeSocket
- .routeStream
- gap_spans
- Feed

## God Nodes (most connected - your core abstractions)
1. `Series` - 114 edges
2. `Decision log` - 77 edges
3. `ChartPage()` - 65 edges
4. `create_app()` - 55 edges
5. `react` - 49 edges
6. `Candle` - 47 edges
7. `CandleInterval` - 47 edges
8. `Out` - 46 edges
9. `PatternHit` - 45 edges
10. `BaseWebSocketClient` - 44 edges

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

## Communities (134 total, 28 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (73): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+65 more)

### Community 1 - "path"
Cohesion: 0.05
Nodes (41): candles(), path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom (+33 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.06
Nodes (36): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+28 more)

### Community 3 - "measure"
Cohesion: 0.17
Nodes (16): grid_step(), known_walls(), measure(), WallSnap, at_wall(), series(), snaps(), test_both_sides_in_one_bar_is_a_break() (+8 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "Files"
Cohesion: 0.08
Nodes (33): Files, API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query (+25 more)

### Community 7 - "mirror"
Cohesion: 0.11
Nodes (16): mirror(), random_walk(), test_bearish_hits_are_the_bullish_rule_on_the_mirrored_series(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), both(), test_every_pattern_in_the_catalogue_can_fire() (+8 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.14
Nodes (37): Funding, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse(), parse() (+29 more)

### Community 10 - "PatternHit"
Cohesion: 0.10
Nodes (29): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+21 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.10
Nodes (23): LabelLayer, labelLayer(), C, ChartHandle, fixed(), histColor(), IndicatorAction, IndicatorSeries (+15 more)

### Community 12 - "Candle"
Cohesion: 0.06
Nodes (16): WallRecord, Candle, BinanceKlines, _row(), SourceUnavailable, _Coin, MinuteSource, WallRecords (+8 more)

### Community 13 - "CandleInterval"
Cohesion: 0.08
Nodes (27): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, Found, DeskSetup, EMPTY, LOADING, TfHistory, useHistories(), NO_CANDLES (+19 more)

### Community 14 - "config.py"
Cohesion: 0.15
Nodes (10): flow_stream(), generate(), _literal(), _one_tuple(), _ts(), _wrap(), is_canonical(), _depth_symbols() (+2 more)

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (27): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+19 more)

### Community 16 - "timeframeMapping.ts"
Cohesion: 0.07
Nodes (44): CheckOut, OccurrenceOut, Align, drawPattern(), label(), pillRect(), softPill(), XFn (+36 more)

### Community 17 - "FakeSocket"
Cohesion: 0.31
Nodes (4): fake_connect(), connect(), fake_fetch(), FakeSocket

### Community 18 - "TickerStatsService.ts"
Cohesion: 0.18
Nodes (9): useTickerStats(), Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol(), TickerStats (+1 more)

### Community 19 - "overlaySettings.ts"
Cohesion: 0.12
Nodes (21): FILTERS, Flag, SHOW, Layers, HeatContrast, Band, dedupe(), DEFAULT_OVERLAYS (+13 more)

### Community 20 - "orderflow_service.py"
Cohesion: 0.05
Nodes (22): to_exchange_symbol(), _client(), _default_connect(), Feed, Socket, BinanceTickArchive, build_day(), DayCache (+14 more)

### Community 21 - "Store"
Cohesion: 0.07
Nodes (13): main(), is_at_least(), last_closed_open(), parse_timeframe(), Coverage, History, _month_starts(), _ms() (+5 more)

### Community 22 - "OrderBookService.ts"
Cohesion: 0.29
Nodes (6): Bbo, BboListener, Bucket, Listener, Snapshot, OrderBookBbo

### Community 23 - "useDepthHistory.ts"
Cohesion: 0.29
Nodes (6): DepthOut, DEPTH_HISTORY_MINUTES, IDLE, LOADING, useDepthHistory(), columnsToSamples()

### Community 24 - "ChartPage.tsx"
Cohesion: 0.06
Nodes (44): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators() (+36 more)

### Community 25 - "MarketOverviewService.ts"
Cohesion: 0.17
Nodes (22): EVERY, Fetcher, MarketOverview, per(), Source, SourceKey, SourceState, FearGreed (+14 more)

### Community 26 - "confirmation.py"
Cohesion: 0.04
Nodes (64): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), run() (+56 more)

### Community 27 - "setupDesk.ts"
Cohesion: 0.09
Nodes (36): AnalysisOut, RecordOut, VerificationOut, CHECK_ICON, Props, Rows(), Section(), SetupDesk() (+28 more)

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
Cohesion: 0.10
Nodes (21): drawFootprint(), Footprint, NONE, raw, useFootprint(), NONE, useLiveTrades(), MAX_TRADES_PER_KEY (+13 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "candlesticks.py"
Cohesion: 0.16
Nodes (8): _Bars, _bullish(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer(), _morning_star()

### Community 34 - "chartDisplay.ts"
Cohesion: 0.12
Nodes (27): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Props, RangeBar() (+19 more)

### Community 35 - "depth/recorder.py"
Cohesion: 0.13
Nodes (12): _Resync, _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket() (+4 more)

### Community 36 - "react-router-dom"
Cohesion: 0.17
Nodes (8): react-router-dom, App(), ChartPage, OrderFlowPage, RealTimeClock(), LINKS, TopNav(), container

### Community 37 - "flowFeed.ts"
Cohesion: 0.08
Nodes (28): FlowLiqOut, FlowMinuteOut, FlowOut, useFlow(), Entry, FlowConn, FlowService, FlowSnapshot (+20 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "DepthRecorder"
Cohesion: 0.15
Nodes (7): DepthRecorder, resnapshot(), session(), LiveBook, SymbolBooks, now(), run()

### Community 40 - "test_checklist.py"
Cohesion: 0.23
Nodes (13): checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror(), test_expanding_atr_passes_and_quiet_atr_fails(), test_no_look_ahead(), test_open_space_fails_location() (+5 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.13
Nodes (29): BubbleMap(), Period, CoinSearch(), Correlation(), DataHealth(), DOT, ago(), clock() (+21 more)

### Community 42 - "Series"
Cohesion: 0.07
Nodes (28): detect_levels(), _intact(), locate(), detect_fvgs(), detect_structure(), _order_block(), _track_block(), FairValueGap (+20 more)

### Community 43 - "books.py"
Cohesion: 0.24
Nodes (8): BinanceDiff, _num(), parse_binance_diff(), parse_bybit_book(), parse_delta_l2(), parse_levels(), parse_okx_full_book(), test_delta_snapshot_in_base_units()

### Community 44 - "depthBook.ts"
Cohesion: 0.19
Nodes (12): resnapshot(), BinanceDiff, farBook(), Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels() (+4 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.22
Nodes (15): bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, liquidityPools(), mergeSamples(), midOf() (+7 more)

### Community 46 - "OrderflowService"
Cohesion: 0.10
Nodes (15): _day_of(), OrderflowService, _r(), BackfillOut, BigTradeOut, ConfirmationOut, FlowSignalOut, FpBarOut (+7 more)

### Community 47 - "orderflowReads.ts"
Cohesion: 0.10
Nodes (41): FlowVenueOut, FpBarOut, OrderflowOut, SessionOut, Props, Funding, Liq, liqBubbles() (+33 more)

### Community 48 - "LocalBook"
Cohesion: 0.31
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 50 - "helpers.py"
Cohesion: 0.11
Nodes (13): PatternSpec, real_eth_4h(), snapshot(), test_matches_golden_snapshot(), bars(), one(), test_a_candle_reaching_both_counts_as_failed(), test_groups_and_double_start_from_the_follow_through() (+5 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "app.py"
Cohesion: 0.06
Nodes (49): create_app(), analysis(), candles(), depth_history(), flow_history(), health(), options_route(), orderflow_route() (+41 more)

### Community 54 - "BaseWebSocketClient"
Cohesion: 0.16
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 55 - "FlowCollector"
Cohesion: 0.11
Nodes (7): _default_connect(), Feed, FlowCollector, Socket, test_collector_reads_frames_into_the_hub_and_resubscribes(), connect(), go()

### Community 56 - "Architecture"
Cohesion: 0.40
Nodes (4): Architecture, Grow only when measured, Stack, System at a glance

### Community 57 - "test_api.py"
Cohesion: 0.21
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 58 - "numpy"
Cohesion: 0.09
Nodes (27): detect_candlesticks(), Check, checker(), check(), Checklist, formation_volume(), _Side, Analysis (+19 more)

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.13
Nodes (21): GapCandleOut, ChartLegend(), LegendShow, LatestTestCard(), NowCard(), pct(), Rec(), SimplePanel() (+13 more)

### Community 60 - "BookSample"
Cohesion: 0.18
Nodes (11): DepthHistory, CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap() (+3 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.11
Nodes (43): ConfirmationOut, clearHeatmap(), drawDepthProfile(), drawHeatmap(), drawOverlay(), x(), xAt(), banner() (+35 more)

### Community 62 - "PatternRows.tsx"
Cohesion: 0.15
Nodes (16): CheckTags(), PatternRows(), Props, TAG, whenText(), TF_COLOR, TfBadge(), SetupCheck (+8 more)

### Community 63 - "orderFlow.ts"
Cohesion: 0.15
Nodes (14): drawBigTrades(), BigTrades, NONE, useBigTrades(), BIG_TRADE_DEFAULTS, BigTrade, BigTradeDetector, BigTradeOptions (+6 more)

### Community 64 - "Hub"
Cohesion: 0.14
Nodes (9): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price() (+1 more)

### Community 65 - "MarketType"
Cohesion: 0.28
Nodes (3): CandleService, candleKey(), MarketType

### Community 66 - "MarketOverviewService"
Cohesion: 0.20
Nodes (3): MarketOverviewService, setState(), source()

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (24): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+16 more)

### Community 68 - "PriceCell.tsx"
Cohesion: 0.27
Nodes (10): formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness(), formatSignedPercent() (+2 more)

### Community 69 - "LocalBook"
Cohesion: 0.13
Nodes (7): Feed, pollDeep(), BinanceBookSync, LocalBook, OkxBookSync, parseOkxFullBook(), book()

### Community 70 - "Project map"
Cohesion: 0.40
Nodes (4): Browser data flow, Endpoints used, Pages, Project map

### Community 72 - "test_options.py"
Cohesion: 0.07
Nodes (36): OptionOi, profile(), select(), spot_estimate(), Strike, walls(), Walls, wall_points() (+28 more)

### Community 73 - "time"
Cohesion: 0.23
Nodes (8): Down, Okx, test_endpoint_adds_gap_candles(), test_filler_falls_back_to_okx_and_caches(), FakeTicks, test_days_on_screen_download_first(), test_orderflow_endpoint(), test_orderflow_rejects_bad_bars()

### Community 74 - "Roadmap"
Cohesion: 0.29
Nodes (7): Parking lot (ideas, not scheduled), Phase 1 · The pieces ✅ (2026-10 → 2026-12-02), Phase 2 · One advanced tool (current), Phase 3 · Measure for real, Phase 4 · Forward record + alerts, Phase 5 · Risk + confirmations, Roadmap

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.12-r17`)"
Cohesion: 0.14
Nodes (14): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Double confirmation (r17: `analysis/follow_through.py`), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Options call / put walls (M10, r15: `analysis/options.py`) (+6 more)

### Community 77 - "dependencies"
Cohesion: 0.20
Nodes (10): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6, indicatorts (+2 more)

### Community 78 - "BinanceBookSync"
Cohesion: 0.16
Nodes (8): BinanceBookSync, BybitBookMsg, BybitBookSync, test_bybit_gap_means_resync_and_deltas_wait_for_a_snapshot(), test_bybit_snapshot_then_consecutive_deltas(), diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure()

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "pathlib"
Cohesion: 0.22
Nodes (6): CoinbaseBookMsg, CoinbaseBookSync, parse_coinbase_book(), test_coinbase_changes_set_and_remove_levels(), test_coinbase_snapshot_then_changes(), test_junk_is_ignored()

### Community 81 - "_json"
Cohesion: 0.25
Nodes (4): session(), session(), session(), _json()

### Community 82 - "indicators.ts"
Cohesion: 0.24
Nodes (15): aligned(), atr(), CandleLike, ema(), emaSeries(), macd(), MacdPoint, rsi() (+7 more)

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-12-03), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

### Community 84 - "BinanceAdapter"
Cohesion: 0.24
Nodes (6): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), nextRequestId(), toWireSymbol(), CandleSources

### Community 85 - "math"
Cohesion: 0.20
Nodes (8): Record, record(), wilson(), _record(), _call_side(), _rec(), Touch, test_short_row_has_unknown_taker_buy()

### Community 87 - "follow_through"
Cohesion: 0.35
Nodes (11): follow_through(), hit(), series(), test_a_close_beyond_on_low_volume_does_not_count(), test_a_close_through_the_pattern_extreme_first_invalidates(), test_a_confirmation_after_the_window_is_too_late(), test_a_wick_through_is_not_a_close(), test_below_min_checks_is_never_double() (+3 more)

### Community 88 - "Product overview"
Cohesion: 0.33
Nodes (6): Glossary, Modules, Product overview, Product principles, The tool today: one chart, one desk, What we're building

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 92 - "watchlistStorage.ts"
Cohesion: 0.27
Nodes (8): setWatchlist(), makeStorage(), DEFAULT_WATCHLIST, loadWatchlist(), parseWatchlist(), readStoredWatchlist(), saveWatchlist(), WATCHLIST_STORAGE_KEY

### Community 93 - "tickerStats.test.ts"
Cohesion: 0.29
Nodes (10): formatCompact(), formatCompactQty(), formatCompactUsd(), trimCompactZeros(), BINANCE_ROW, OKX_ROW, finiteNumber(), parseBinance24hTicker() (+2 more)

### Community 94 - "options_service.py"
Cohesion: 0.06
Nodes (22): options_record(), options(), _rec(), wall_record(), _rec(), OptionStrikeOut, OptionVenueOut, OptionWallPointOut (+14 more)

### Community 95 - "test_backfill.py"
Cohesion: 0.21
Nodes (10): TickBackfill, FakeRest, live(), test_as_of_is_newest_recorded_trade(), test_backfill_failure_keeps_what_arrived_and_resumes_from_the_hole(), test_backfill_fills_before_first_live_trade(), test_endpoint_reports_backfill(), test_holes_inside_the_day_are_found_and_filled() (+2 more)

### Community 96 - "OkxAdapter"
Cohesion: 0.18
Nodes (5): OkxAdapter, CanonicalSymbol, formatCanonicalSymbol(), LEVERAGED_SUFFIXES, parseOkxSymbol()

### Community 97 - "flow_service.py"
Cohesion: 0.17
Nodes (13): _book_frame(), bucket(), history(), _status_frame(), stream(), tick(), venue_status(), FlowFeedOut (+5 more)

### Community 110 - "CLAUDE.md: start here"
Cohesion: 0.22
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.25
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "react"
Cohesion: 0.10
Nodes (26): react, Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money() (+18 more)

### Community 113 - "feeds/collector.py"
Cohesion: 0.17
Nodes (7): Minute, Liquidation, FlowStore, test_recorder_adds_up_all_five_exchanges(), test_flow_api_history_and_stream(), test_flow_stream_pushes_the_combined_live_book(), test_store_round_trip()

### Community 114 - "marketData.ts"
Cohesion: 0.06
Nodes (44): eventemitter3, vite-plus, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg (+36 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.06
Nodes (52): FlowSignalOut, BookShares(), BAR_MS, BOOK_EXCHANGES, DEFAULT, hm(), NO_CANDLES, OrderFlowPage() (+44 more)

### Community 117 - "schema.ts"
Cohesion: 0.06
Nodes (39): BackfillOut, BigTradeOut, CandlesOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut, FollowOut (+31 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.16
Nodes (6): (earlier) · Per-cell pub/sub store instead of React state for prices, useLiveFundingRate(), FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "useMarketOverview.ts"
Cohesion: 0.70
Nodes (3): getSnapshot(), subscribe(), useMarketOverview()

### Community 120 - "OkxBookSync"
Cohesion: 0.22
Nodes (5): OkxBookMsg, OkxBookSync, parse_okx_book(), session(), test_okx_sync_checks_sequence_and_multiplies_contracts()

### Community 122 - "LiquidityHistoryService.ts"
Cohesion: 0.19
Nodes (6): LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityHistoryService, LiquidityLevel, MAX_LIQUIDITY_FRAMES, OrderBookSnapshot

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "GreenMTM"
Cohesion: 0.50
Nodes (4): Attribution, GreenMTM, Project context, Quick start

### Community 125 - "MarketDataService.ts"
Cohesion: 0.12
Nodes (18): ConnectionStatus(), ConnectionStatusProps, LABELS, PriceRow(), Props, PriceTable(), PriceTableProps, Connections() (+10 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.22
Nodes (9): LIMITS, OrderFlowGuide(), TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic() (+1 more)

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1033 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `numpy` to `Decision log`, `mirror`, `Series`, `PatternHit`, `1. Who sells what`, `CLAUDE.md: start here`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `helpers.py`, `orderflow_service.py`, `app.py`, `follow_through`?**
  _High betweenness centrality (0.291) - this node is a cross-community bridge._
- **Are the 80 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 80 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.0273972602739726 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `OkxAdapter`, `MarketOverviewService`, `MarketDataService`, `flowFeed.ts`, `CLAUDE.md: start here`, `LiquidityService`, `marketData.ts`, `DeltaExchangeAdapter`, `BinanceAdapter`, `MarketOverviewService.ts`, `LiquidityService.ts`?**
  _High betweenness centrality (0.254) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.051055867415129644 - nodes in this community are weakly interconnected._