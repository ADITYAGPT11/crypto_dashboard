# Graph Report - crypto_dashboard  (2026-12-15)

## Corpus Check
- 332 files · ~224,152 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 27 file(s) not represented in the graph (top: .scss 20, (none) 5, .example 1)

## Summary
- 3641 nodes · 10257 edges · 133 communities (104 shown, 29 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 982 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e229da9a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- test_wall_record.py
- ResearchStore
- test_candlesticks.py
- useAnalysisApi.ts
- mirror
- feeds/venues.py
- math
- PatternHit
- Record
- Candle
- Candle
- ts_types.py
- DashboardPage.tsx
- timeframeMapping.ts
- Series
- PriceCell.tsx
- profile.py
- Trades
- Store
- marketData.ts
- numpy
- OkxAdapter
- OptionsPanel.tsx
- BinanceKlines
- setupDesk.ts
- steps
- package.json
- softCandleSeries.ts
- footprint.ts
- scripts
- engine.py
- CandleInterval
- depth/recorder.py
- react-router-dom
- flowFeed.ts
- compilerOptions
- paperTest.ts
- indicators.py
- MarketOverview.tsx
- candles
- WatchlistPanel.tsx
- depthBook.ts
- liquidityHeatmap.ts
- ._fill
- orderflowReads.ts
- compact
- LiquidityService
- verify.py
- compilerOptions
- start.mjs
- schemas.py
- BaseWebSocketClient
- FlowCollector
- README.md
- test_api.py
- candlesticks.py
- orderflowGuide.ts
- BookSample
- FootprintChart.tsx
- confirmation.py
- orderFlow.ts
- Hub
- MarketType
- AlertError
- marketStats.ts
- ApiResource
- LocalBook
- TickerStatsService.ts
- Socket
- profile
- client.ts
- Roadmap
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.12-r17`)
- dependencies
- TradeService
- allowScripts
- Architecture
- Product overview
- indicators.ts
- Project status
- BinanceAdapter
- follow_through
- engine
- LiquidityHistoryService.ts
- Tooling: what to use and when
- SoftCandleSeries
- test_options.py
- PriceChart.tsx
- options_service.py
- TradeRecorder
- ChartPage.tsx
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- locate
- CLAUDE.md: start here
- M10 · Order flow & volume (ATAS-grade, crypto)
- LiquidityPanel.tsx
- Liquidation
- OrderFlowPage.tsx
- app.py
- schema.ts
- LiveMarketDataService
- wall_record.py
- LiquidityService.ts
- react
- OrderFlowGuide.tsx
- FakeSocket
- Socket
- OrderBookService.ts
- formation_volume
- .okx
- Socket
- paper.py

## God Nodes (most connected - your core abstractions)
1. `Series` - 148 edges
2. `Decision log` - 80 edges
3. `create_app()` - 73 edges
4. `ChartPage()` - 65 edges
5. `Store` - 60 edges
6. `Out` - 54 edges
7. `react` - 49 edges
8. `CandleInterval` - 48 edges
9. `Candle` - 47 edges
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

## Communities (133 total, 29 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (75): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+67 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (32): EX_LABEL, loadRecent(), Props, saveRecent(), Ticker(), useSymbolListings(), BinanceInfo, DeltaProducts (+24 more)

### Community 3 - "test_wall_record.py"
Cohesion: 0.28
Nodes (12): at_wall(), series(), snaps(), test_both_sides_in_one_bar_is_a_break(), test_call_wall_held_then_broke(), test_controls_are_other_round_levels(), test_grid_step(), test_no_wall_known_no_touch() (+4 more)

### Community 4 - "ResearchStore"
Cohesion: 0.07
Nodes (21): _rec(), research(), ResearchGroupOut, ResearchOut, JobState, ResearchJob, run_tf(), _merge() (+13 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "useAnalysisApi.ts"
Cohesion: 0.11
Nodes (35): Files, AnalysisOut, CatalogOut, ForwardOut, PaperOut, ResearchOut, ScannerOut, Props (+27 more)

### Community 7 - "mirror"
Cohesion: 0.10
Nodes (16): mirror(), random_walk(), real_eth_4h(), test_bearish_hits_are_the_bullish_rule_on_the_mirrored_series(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire() (+8 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.18
Nodes (25): binance(), _binance_oi(), parse(), _binance_parse(), parse(), bybit(), _bybit_parse(), parse() (+17 more)

### Community 9 - "math"
Cohesion: 0.05
Nodes (22): PatternSpec, to_exchange_symbol(), _add(), _Redact, _client(), Fill, GapFiller, GroupResult (+14 more)

### Community 10 - "PatternHit"
Cohesion: 0.13
Nodes (20): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+12 more)

### Community 11 - "Record"
Cohesion: 0.05
Nodes (31): Record, forward(), _rec(), ForwardCaseOut, ForwardOut, ForwardRecordOut, message(), _pct() (+23 more)

### Community 12 - "Candle"
Cohesion: 0.08
Nodes (9): Candle, SourceUnavailable, MinuteSource, aggregate(), flush(), OkxCandles, FakeSource, Down (+1 more)

### Community 13 - "Candle"
Cohesion: 0.06
Nodes (42): fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, toOkxBar(), EMPTY, LOADING, TfHistory (+34 more)

### Community 14 - "ts_types.py"
Cohesion: 0.36
Nodes (5): generate(), _literal(), _one_tuple(), _ts(), _wrap()

### Community 15 - "DashboardPage.tsx"
Cohesion: 0.06
Nodes (50): PatternOut, setWatchlist(), Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+42 more)

### Community 16 - "timeframeMapping.ts"
Cohesion: 0.07
Nodes (42): CheckOut, FILTERS, Flag, SHOW, Direction, FairValueGap, OrderBlock, PatternId (+34 more)

### Community 17 - "Series"
Cohesion: 0.11
Nodes (18): detect_structure(), _order_block(), _track_block(), _is_pivot(), Swing, swing_highs(), swing_lows(), _classify() (+10 more)

### Community 18 - "PriceCell.tsx"
Cohesion: 0.12
Nodes (22): formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, PriceRow(), Props, DataFreshness (+14 more)

### Community 19 - "profile.py"
Cohesion: 0.11
Nodes (13): classify(), developing_state(), nodes(), Profile, profile_of(), session_infos(), sessions(), single_prints() (+5 more)

### Community 20 - "Trades"
Cohesion: 0.08
Nodes (13): build_day(), DayCache, group_trades(), infer_tick(), load_day(), parse_aggtrades_csv(), save_day(), TickSource (+5 more)

### Community 21 - "Store"
Cohesion: 0.09
Nodes (10): FlowStore, Coverage, _month_starts(), _ms(), _migrate(), Store, test_store_keeps_only_the_retention_window(), test_store_round_trip() (+2 more)

### Community 22 - "marketData.ts"
Cohesion: 0.07
Nodes (28): eventemitter3, vite-plus, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg (+20 more)

### Community 23 - "numpy"
Cohesion: 0.10
Nodes (24): analyze_orderflow(), detect(), auto_bar_volume(), auto_mult(), build(), mirror(), nice_step(), DayData (+16 more)

### Community 24 - "OkxAdapter"
Cohesion: 0.13
Nodes (6): OkxAdapter, MarketDataService, onStatus(), ConnectionStatusPayload, formatCanonicalSymbol(), parseOkxSymbol()

### Community 25 - "OptionsPanel.tsx"
Cohesion: 0.15
Nodes (17): OptionsOut, OptionWallPointOut, WallRecordOut, OptionsPanel(), Props, rate(), STATE_TEXT, usd() (+9 more)

### Community 26 - "BinanceKlines"
Cohesion: 0.16
Nodes (4): BinanceKlines, _row(), test_binance_minutes_one_page(), test_rest_and_archive_rows_parse_taker_buy()

### Community 27 - "setupDesk.ts"
Cohesion: 0.08
Nodes (54): OccurrenceOut, RecordOut, VerificationOut, CHECK_ICON, DeskSetup, Rows(), Section(), SetupDesk() (+46 more)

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
Cohesion: 0.16
Nodes (16): drawFootprint(), Footprint, NONE, raw, useFootprint(), autoStep(), barOpen(), compactVolume() (+8 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "engine.py"
Cohesion: 0.15
Nodes (14): detect_candlesticks(), Checklist, Analysis, analyze(), detect_levels(), detect_patterns(), Occurrence, atr() (+6 more)

### Community 34 - "CandleInterval"
Cohesion: 0.10
Nodes (35): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Layers, Props (+27 more)

### Community 35 - "depth/recorder.py"
Cohesion: 0.03
Nodes (57): BinanceBookSync, BinanceDiff, BybitBookMsg, BybitBookSync, CoinbaseBookMsg, CoinbaseBookSync, far_book(), LocalBook (+49 more)

### Community 36 - "react-router-dom"
Cohesion: 0.17
Nodes (8): react-router-dom, App(), ChartPage, OrderFlowPage, RealTimeClock(), LINKS, TopNav(), container

### Community 37 - "flowFeed.ts"
Cohesion: 0.08
Nodes (29): FlowLiqOut, FlowMinuteOut, FlowOut, useFlow(), Entry, FlowConn, FlowService, FlowSnapshot (+21 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "paperTest.ts"
Cohesion: 0.19
Nodes (16): PaperTradeOut, ago(), openTrade(), paperCheck(), paperSummary(), PaperTradeRow, paperTrades(), priceText() (+8 more)

### Community 40 - "indicators.py"
Cohesion: 0.12
Nodes (22): Check, checker(), check(), _Side, ema(), rolling_vwap(), rsi(), sma() (+14 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.12
Nodes (32): val(), BubbleMap(), Period, CoinSearch(), Correlation(), DataHealth(), DOT, ago() (+24 more)

### Community 42 - "candles"
Cohesion: 0.11
Nodes (23): Zone, _body(), detect_zones(), _is_base(), _range(), _track(), candles(), chop() (+15 more)

### Community 43 - "WatchlistPanel.tsx"
Cohesion: 0.14
Nodes (9): dayChange(), Row(), WatchlistPanel(), Spark(), Tile(), LivePrice, useLivePrice(), signedPct() (+1 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.20
Nodes (12): pollDeep(), BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels() (+4 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.17
Nodes (18): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, LiquidityPool, liquidityPools() (+10 more)

### Community 46 - "._fill"
Cohesion: 0.19
Nodes (3): _day_of(), gap_spans(), test_gap_spans_leading_inner_trailing()

### Community 47 - "orderflowReads.ts"
Cohesion: 0.11
Nodes (38): FlowVenueOut, FpBarOut, SessionOut, Funding, Liq, liqBubbles(), liqTotals(), oiByBar() (+30 more)

### Community 48 - "compact"
Cohesion: 0.18
Nodes (10): BookShares(), ms(), pct(), usd(), VenuesPanel(), median(), VENUE_NAME, venueRows() (+2 more)

### Community 50 - "verify.py"
Cohesion: 0.10
Nodes (23): first_move(), first_moves(), Item, Result, _run(), tally(), add(), part() (+15 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "schemas.py"
Cohesion: 0.07
Nodes (45): Params, depth_history(), levels(), occurrence(), _point(), record(), _t(), verification() (+37 more)

### Community 54 - "BaseWebSocketClient"
Cohesion: 0.05
Nodes (33): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, DeltaExchangeAdapter, normalizeDeltaSymbol(), getSnapshot(), subscribe(), useMarketOverview(), EVERY, Fetcher (+25 more)

### Community 55 - "FlowCollector"
Cohesion: 0.09
Nodes (18): _book_frame(), bucket(), history(), _status_frame(), stream(), tick(), venue_status(), FlowFeedOut (+10 more)

### Community 56 - "README.md"
Cohesion: 0.14
Nodes (9): Browser data flow, Endpoints used, Pages, Project map, Attribution, GreenMTM, Project context, Quick start (+1 more)

### Community 57 - "test_api.py"
Cohesion: 0.23
Nodes (8): client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input(), test_scanner_lists_recent_setups_best_checklist_first()

### Community 58 - "candlesticks.py"
Cohesion: 0.16
Nodes (8): _Bars, _bullish(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer(), _morning_star()

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.11
Nodes (25): ConfirmationOut, GapCandleOut, OrderflowOut, FlowPanel(), Props, tradedToday(), ChartLegend(), LegendShow (+17 more)

### Community 60 - "BookSample"
Cohesion: 0.19
Nodes (10): CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, RasterInput, rasterizeHeatmap(), sampleEnd() (+2 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.12
Nodes (39): clearHeatmap(), drawDepthProfile(), drawHeatmap(), banner(), CellMode, DOWN, drawBigTrades(), drawCandleOnly() (+31 more)

### Community 62 - "confirmation.py"
Cohesion: 0.08
Nodes (31): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+23 more)

### Community 63 - "orderFlow.ts"
Cohesion: 0.12
Nodes (16): drawBigTrades(), BigTrades, NONE, useBigTrades(), useLiveCandle(), useLiveTrades(), BIG_TRADE_DEFAULTS, BigTrade (+8 more)

### Community 64 - "Hub"
Cohesion: 0.13
Nodes (10): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price() (+2 more)

### Community 65 - "MarketType"
Cohesion: 0.22
Nodes (5): CandleService, OrderBookService, candleKey(), ExchangeName, MarketType

### Community 66 - "AlertError"
Cohesion: 0.20
Nodes (3): AlertError, FakeBot, test_telegram_sends_and_never_leaks_the_token()

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (24): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+16 more)

### Community 70 - "TickerStatsService.ts"
Cohesion: 0.16
Nodes (12): useTickerStats(), Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol(), TickerStats (+4 more)

### Community 72 - "profile"
Cohesion: 0.17
Nodes (13): profile(), select(), Strike, walls(), Walls, wall_points(), oi(), test_call_wall_above_spot_and_put_wall_below() (+5 more)

### Community 73 - "client.ts"
Cohesion: 0.24
Nodes (8): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query, defaultLoader()

### Community 74 - "Roadmap"
Cohesion: 0.29
Nodes (7): Parking lot (ideas, not scheduled), Phase 1 · The pieces ✅ (2026-10 → 2026-12-02), Phase 2 · One advanced tool ✅ (2026-12-03; two items left), Phase 3 · Measure for real ✅ (2026-12-03), Phase 4 · Forward record + alerts (current: built 2026-12-03, now it needs time), Phase 5 · Risk + confirmations, Roadmap

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.12-r17`)"
Cohesion: 0.12
Nodes (16): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Double confirmation (r17: `analysis/follow_through.py`), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Options call / put walls (M10, r15: `analysis/options.py`) (+8 more)

### Community 77 - "dependencies"
Cohesion: 0.18
Nodes (11): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, lightweight-charts-drawing@0.6.3, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6 (+3 more)

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "Architecture"
Cohesion: 0.33
Nodes (5): Architecture, Grow only when measured, Running 24/7 (Phase 4), Stack, System at a glance

### Community 81 - "Product overview"
Cohesion: 0.33
Nodes (6): Glossary, Modules, Product overview, Product principles, The tool today: one chart, one desk, What we're building

### Community 82 - "indicators.ts"
Cohesion: 0.24
Nodes (15): aligned(), atr(), CandleLike, ema(), emaSeries(), macd(), MacdPoint, rsi() (+7 more)

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-12-03), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

### Community 84 - "BinanceAdapter"
Cohesion: 0.17
Nodes (8): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), buildSnapshot(), fromWireSymbol(), nextRequestId(), toWireSymbol(), CandleSources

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

### Community 92 - "test_options.py"
Cohesion: 0.08
Nodes (30): OptionOi, spot_estimate(), VenueState, WallPoint, bybit(), parse(), delta(), parse() (+22 more)

### Community 93 - "PriceChart.tsx"
Cohesion: 0.06
Nodes (46): Align, drawPattern(), label(), LabelLayer, labelLayer(), pillRect(), softPill(), XFn (+38 more)

### Community 94 - "options_service.py"
Cohesion: 0.09
Nodes (12): options(), _rec(), wall_record(), OptionStrikeOut, OptionWallPointOut, WallRecordOut, WallTouchOut, Coin (+4 more)

### Community 95 - "TradeRecorder"
Cohesion: 0.06
Nodes (16): Job, Sink, TickBackfill, DayBuffer, Feed, TradeRecorder, FakeRest, live() (+8 more)

### Community 97 - "ChartPage.tsx"
Cohesion: 0.06
Nodes (44): lightweight-charts-drawing, ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays() (+36 more)

### Community 109 - "locate"
Cohesion: 0.19
Nodes (12): _intact(), locate(), OrderBlock, block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time() (+4 more)

### Community 110 - "CLAUDE.md: start here"
Cohesion: 0.20
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.22
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "LiquidityPanel.tsx"
Cohesion: 0.16
Nodes (14): DepthOut, Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money() (+6 more)

### Community 113 - "Liquidation"
Cohesion: 0.20
Nodes (15): Funding, Liquidation, OpenInterest, Trade, _okx_parse(), parse(), run(), test_binance_oi_poll_is_valued_later() (+7 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.06
Nodes (47): FlowSignalOut, SymbolSearch(), onKey(), pick(), BAR_MS, BOOK_EXCHANGES, DEFAULT, hm() (+39 more)

### Community 116 - "app.py"
Cohesion: 0.05
Nodes (45): create_app(), analysis(), candles(), flow_history(), flow_stream(), forward_route(), health(), options_record() (+37 more)

### Community 117 - "schema.ts"
Cohesion: 0.07
Nodes (26): BackfillOut, BigTradeOut, CandlesOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut, FollowOut (+18 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.18
Nodes (5): (earlier) · Per-cell pub/sub store instead of React state for prices, FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "wall_record.py"
Cohesion: 0.15
Nodes (11): wilson(), _call_side(), grid_step(), known_walls(), measure(), _rec(), Touch, WallRecord (+3 more)

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 125 - "react"
Cohesion: 0.15
Nodes (15): react, ConnectionStatus(), ConnectionStatusProps, LABELS, PriceTable(), PriceTableProps, Connections(), DOT (+7 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.22
Nodes (9): LIMITS, OrderFlowGuide(), TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic() (+1 more)

### Community 134 - "OrderBookService.ts"
Cohesion: 0.33
Nodes (5): Bbo, BboListener, Bucket, Listener, Snapshot

### Community 144 - "paper.py"
Cohesion: 0.04
Nodes (49): Entry, Exit, exit_of(), net_r(), Params, _sgn(), trades(), paper() (+41 more)

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1169 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `engine.py` to `Decision log`, `formation_volume`, `indicators.py`, `mirror`, `PatternHit`, `math`, `Record`, `locate`, `CLAUDE.md: start here`, `1. Who sells what`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `Series`, `verify.py`, `Liquidation`, `app.py`, `follow_through`?**
  _High betweenness centrality (0.243) - this node is a cross-community bridge._
- **Are the 102 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 102 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.02666666666666667 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `flowFeed.ts`, `Candle`, `CLAUDE.md: start here`, `LiquidityService`, `BinanceAdapter`, `marketData.ts`, `OkxAdapter`, `LiquidityService.ts`?**
  _High betweenness centrality (0.215) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `load()`) actually correct?**
  _`create_app()` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07211538461538461 - nodes in this community are weakly interconnected._