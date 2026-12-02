# Graph Report - crypto_dashboard  (2026-12-02)

## Corpus Check
- 312 files · ~199,143 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 24 file(s) not represented in the graph (top: .scss 19, (none) 3, .nix 1)

## Summary
- 3234 nodes · 8661 edges · 134 communities (111 shown, 23 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 726 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `911c6ec0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- wall_record.py
- TradeRecorder
- test_candlesticks.py
- Files
- Series
- feeds/venues.py
- MarketType
- PatternHit
- PriceChart.tsx
- Candle
- HistoryService.ts
- create_app
- detectionConfig.ts
- drawPattern.ts
- DepthRecorder
- TickerStatsService.ts
- overlaySettings.ts
- DayData
- history.py
- OrderBookService.ts
- useDepthHistory.ts
- ChartPage.tsx
- BaseWebSocketClient
- orderflow.py
- candles
- steps
- package.json
- softCandleSeries.ts
- footprint.ts
- scripts
- candlesticks.py
- trendlines.py
- sampler.py
- react-router-dom
- flowFeed.ts
- compilerOptions
- SymbolBooks
- test_checklist.py
- MarketOverview.tsx
- types.py
- books.py
- depthBook.ts
- liquidityHeatmap.ts
- ._fill
- orderflowReads.ts
- LocalBook
- LiquidityService
- BybitBookSync
- compilerOptions
- start.mjs
- orderflow_service.py
- Phase 1 UX: setup scanner and chart workspace
- FlowCollector
- Architecture
- test_api.py
- numpy
- orderflowGuide.ts
- useDepthHistory.ts
- FootprintChart.tsx
- PatternRows.tsx
- test_orderflow.py
- test_feeds_flow.py
- CandleService
- formation_volume
- marketStats.ts
- react
- LocalBook
- README.md
- Socket
- options/venues.py
- LiquidityPanel.tsx
- Roadmap: from live dashboard to trade confirmations
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.11-r13`)
- dependencies
- BinanceBookSync
- allowScripts
- parse_coinbase_book
- _json
- indicators.ts
- Project status
- M1 · Market data
- M2 · Data store & history
- product/README.md
- M8 · Confirmation composer
- Product overview
- test_feeds_parse.py
- Tooling: what to use and when
- SoftCandleSeries
- M5 · Forward test (paper ledger)
- M6 · News impact
- options_service.py
- test_backfill.py
- vite-plus
- Minute
- MarketDataService.ts
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- orderflowView.ts
- test_options.py
- M10 · Order flow & volume (ATAS-grade, crypto)
- price
- app.py
- marketData.ts
- OrderFlowPage.tsx
- .okx
- schema.ts
- LiveMarketDataService
- Store
- .clear
- LiquidityHistoryService.ts
- LiquidityService.ts
- value_area
- react
- OrderFlowGuide.tsx
- FakeSocket
- Socket
- M7 · Risk manager
- Socket

## God Nodes (most connected - your core abstractions)
1. `Series` - 104 edges
2. `Decision log` - 76 edges
3. `ChartPage()` - 63 edges
4. `create_app()` - 54 edges
5. `react` - 48 edges
6. `CandleInterval` - 45 edges
7. `BaseWebSocketClient` - 44 edges
8. `Out` - 43 edges
9. `PatternHit` - 42 edges
10. `vite-plus` - 42 edges

## Surprising Connections (you probably didn't know these)
- `2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts` --references--> `OrderBookService`  [INFERRED]
  docs/context/DECISIONS.md → src/services/OrderBookService.ts
- `2026-11-11 · The Python service owns every rule; the TypeScript detectors are deleted` --references--> `analyze()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `2026-11-29 · Order flow (M10): own page, engine-side ticks, measured model` --references--> `analyze_orderflow()`  [INFERRED]
  docs/context/DECISIONS.md → backend/src/greenmtm/analysis/engine.py
- `History` --references--> `FlowService`  [INFERRED]
  docs/context/STATUS.md → src/services/FlowService.ts
- `5 · Build plan (each phase shippable on its own)` --references--> `analyze()`  [INFERRED]
  docs/product/modules/M10-order-flow.md → backend/src/greenmtm/analysis/engine.py

## Import Cycles
- None detected.

## Communities (134 total, 23 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (70): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+62 more)

### Community 1 - "path"
Cohesion: 0.08
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (35): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+27 more)

### Community 3 - "wall_record.py"
Cohesion: 0.11
Nodes (24): Record, record(), wilson(), _call_side(), grid_step(), known_walls(), measure(), _rec() (+16 more)

### Community 4 - "TradeRecorder"
Cohesion: 0.08
Nodes (6): DayBuffer, Feed, TradeRecorder, test_as_of_is_newest_recorded_trade(), test_no_holes_without_recording(), test_recorded_trades_survive_a_restart()

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "Files"
Cohesion: 0.11
Nodes (26): Files, AnalysisOut, ScannerOut, IDLE, orderflowKey(), useAnalysis(), useCatalog(), useOptions() (+18 more)

### Community 7 - "Series"
Cohesion: 0.09
Nodes (20): Zone, _body(), detect_zones(), _is_base(), _range(), _track(), Series, random_walk() (+12 more)

### Community 8 - "feeds/venues.py"
Cohesion: 0.18
Nodes (33): Funding, OpenInterest, Trade, binance(), _binance_oi(), parse(), _binance_parse(), parse() (+25 more)

### Community 9 - "MarketType"
Cohesion: 0.24
Nodes (4): OrderBookService, TradeService, ExchangeName, MarketType

### Community 10 - "PatternHit"
Cohesion: 0.14
Nodes (19): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+11 more)

### Community 11 - "PriceChart.tsx"
Cohesion: 0.08
Nodes (35): drawBigTrades(), labelLayer(), C, ChartHandle, fixed(), histColor(), IndicatorAction, IndicatorSeries (+27 more)

### Community 12 - "Candle"
Cohesion: 0.04
Nodes (27): Candle, to_exchange_symbol(), BinanceKlines, _client(), _row(), SourceUnavailable, aggregate(), flush() (+19 more)

### Community 13 - "HistoryService.ts"
Cohesion: 0.09
Nodes (21): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, Phase 1a · Dashboard + Chart workspace in the browser ✅ (2026-11-01), CandlesOut, EMPTY, LOADING, TfHistory, useHistories(), useUniverseCandles() (+13 more)

### Community 14 - "create_app"
Cohesion: 0.08
Nodes (25): create_app(), analysis(), candles(), flow_history(), flow_stream(), options_record(), options_route(), orderflow_route() (+17 more)

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (27): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+19 more)

### Community 16 - "drawPattern.ts"
Cohesion: 0.11
Nodes (23): Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn, YFn (+15 more)

### Community 17 - "DepthRecorder"
Cohesion: 0.11
Nodes (11): _book_frame(), DepthRecorder, LiveBook, diff(), fake_connect(), connect(), fake_fetch(), FakeSocket (+3 more)

### Community 18 - "TickerStatsService.ts"
Cohesion: 0.15
Nodes (13): useTickerStats(), Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol(), TickerStats (+5 more)

### Community 19 - "overlaySettings.ts"
Cohesion: 0.06
Nodes (47): CheckOut, FvgOut, OrderBlockOut, ZoneOut, FILTERS, Flag, SHOW, Layers (+39 more)

### Community 20 - "DayData"
Cohesion: 0.13
Nodes (8): build_day(), DayCache, DayData, load_day(), save_day(), TickSource, ddays(), make_days()

### Community 21 - "history.py"
Cohesion: 0.07
Nodes (19): coverage(), AnalysisOut, CandlesOut, CatalogOut, PatternOut, ScannerItemOut, ScannerOut, BadRequest (+11 more)

### Community 22 - "OrderBookService.ts"
Cohesion: 0.33
Nodes (5): Bbo, BboListener, Bucket, Listener, Snapshot

### Community 23 - "useDepthHistory.ts"
Cohesion: 0.13
Nodes (15): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query, DepthOut (+7 more)

### Community 24 - "ChartPage.tsx"
Cohesion: 0.05
Nodes (64): lightweight-charts-drawing@0.6.3, lightweight-charts-drawing, ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators() (+56 more)

### Community 25 - "BaseWebSocketClient"
Cohesion: 0.05
Nodes (39): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+31 more)

### Community 26 - "orderflow.py"
Cohesion: 0.07
Nodes (39): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), run() (+31 more)

### Community 27 - "candles"
Cohesion: 0.15
Nodes (17): candles(), chop(), test_bullish_break_of_structure_and_its_order_block(), test_choch_is_the_first_break_against_the_trend(), test_demand_zone_from_base_and_departure_then_tested_held_and_broken(), test_fair_value_gap_and_fill(), test_no_base_no_zone(), test_supply_zone_mirrors_demand() (+9 more)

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
Nodes (22): drawFootprint(), useBigTrades(), Footprint, NONE, raw, useFootprint(), useLiveTrades(), MAX_TRADES_PER_KEY (+14 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "candlesticks.py"
Cohesion: 0.16
Nodes (9): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+1 more)

### Community 34 - "trendlines.py"
Cohesion: 0.13
Nodes (17): detect_structure(), _order_block(), _track_block(), _is_pivot(), Swing, swing_highs(), swing_lows(), _classify() (+9 more)

### Community 35 - "sampler.py"
Cohesion: 0.18
Nodes (11): _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket(), book() (+3 more)

### Community 36 - "react-router-dom"
Cohesion: 0.13
Nodes (12): react-router-dom, App(), ChartPage, OrderFlowPage, RealTimeClock(), Connections(), DOT, EXCHANGES (+4 more)

### Community 37 - "flowFeed.ts"
Cohesion: 0.09
Nodes (26): FlowLiqOut, FlowMinuteOut, FlowOut, Entry, FlowConn, FlowService, FlowSnapshot, Loader (+18 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "SymbolBooks"
Cohesion: 0.27
Nodes (4): resnapshot(), session(), Feed, SymbolBooks

### Community 40 - "test_checklist.py"
Cohesion: 0.32
Nodes (13): mirror(), checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend(), test_bearish_setups_use_the_mirror(), test_expanding_atr_passes_and_quiet_atr_fails(), test_no_look_ahead() (+5 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.12
Nodes (30): BubbleMap(), Period, CoinSearch(), Correlation(), DataHealth(), DOT, ago(), clock() (+22 more)

### Community 42 - "types.py"
Cohesion: 0.21
Nodes (11): _intact(), locate(), block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time(), test_zone_broken_before_confirmation_does_not_count() (+3 more)

### Community 43 - "books.py"
Cohesion: 0.25
Nodes (9): BinanceDiff, _num(), OkxBookMsg, parse_binance_diff(), parse_delta_l2(), parse_levels(), parse_okx_book(), parse_okx_full_book() (+1 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.20
Nodes (12): pollDeep(), BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels() (+4 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.20
Nodes (17): 2026-11-17 · Heatmap: per-snapshot columns, thermal palette, deep book from OKX REST, farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), HEAT_WINDOW, LiquidityPool (+9 more)

### Community 46 - "._fill"
Cohesion: 0.18
Nodes (3): _day_of(), gap_spans(), test_gap_spans_leading_inner_trailing()

### Community 47 - "orderflowReads.ts"
Cohesion: 0.09
Nodes (38): FlowVenueOut, SessionOut, Funding, Liq, liqBubbles(), liqTotals(), oiByBar(), oiChangePct() (+30 more)

### Community 48 - "LocalBook"
Cohesion: 0.23
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 50 - "BybitBookSync"
Cohesion: 0.19
Nodes (7): BybitBookMsg, BybitBookSync, parse_bybit_book(), test_bybit_gap_means_resync_and_deltas_wait_for_a_snapshot(), test_bybit_snapshot_then_consecutive_deltas(), test_coinbase_snapshot_then_changes(), test_junk_is_ignored()

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "orderflow_service.py"
Cohesion: 0.07
Nodes (43): imbalances(), depth_history(), health(), levels(), occurrence(), _point(), _t(), OrderflowService (+35 more)

### Community 54 - "Phase 1 UX: setup scanner and chart workspace"
Cohesion: 0.12
Nodes (13): Acceptance criteria, M9 · Dashboard UI, Phase 1 UX, Rules, Screens, Acceptance criteria (real implementation), Detection scope for Phase 1, Honesty rules for pattern statistics (+5 more)

### Community 55 - "FlowCollector"
Cohesion: 0.18
Nodes (9): history(), _status_frame(), stream(), tick(), venue_status(), Feed, FlowCollector, now_ms() (+1 more)

### Community 56 - "Architecture"
Cohesion: 0.15
Nodes (12): 1 · System at a glance, 2 · Inside the backend, 3 · Folder structure (target), 4 · Packages, 5 · Tools, 6 · Migration path from today, 7 · Scaling path (only when measured), Architecture (+4 more)

### Community 57 - "test_api.py"
Cohesion: 0.13
Nodes (11): real_eth_4h(), client(), settings(), test_candles_carry_taker_buy_volume(), test_chart_analysis_carries_each_patterns_checklist(), test_no_statistics_endpoints_remain(), test_patterns_are_found_on_15m_too(), test_rejects_bad_input() (+3 more)

### Community 58 - "numpy"
Cohesion: 0.10
Nodes (20): Check, checker(), check(), Checklist, _Side, Analysis, analyze(), detect_levels() (+12 more)

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.10
Nodes (35): ConfirmationOut, OrderflowOut, FlowPanel(), Props, tradedToday(), LatestTestCard(), NowCard(), pct() (+27 more)

### Community 60 - "useDepthHistory.ts"
Cohesion: 0.21
Nodes (8): CONTRAST_QUANTILE, contrastCut(), heatIndex(), heatPalette(), Raster, rasterizeHeatmap(), sampleEnd(), STOPS

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.09
Nodes (48): FpBarOut, clearHeatmap(), drawDepthProfile(), drawHeatmap(), banner(), CellMode, DOWN, drawBigTrades() (+40 more)

### Community 62 - "PatternRows.tsx"
Cohesion: 0.12
Nodes (20): OccurrenceOut, CheckTags(), Found, PatternRows(), Props, TAG, whenText(), TF_COLOR (+12 more)

### Community 63 - "test_orderflow.py"
Cohesion: 0.06
Nodes (24): runs(), build(), FpBar, mirror(), group_trades(), infer_tick(), _bar(), fp5() (+16 more)

### Community 64 - "test_feeds_flow.py"
Cohesion: 0.14
Nodes (10): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price() (+2 more)

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (24): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+16 more)

### Community 68 - "react"
Cohesion: 0.19
Nodes (16): formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, DataFreshness, useDataFreshness(), formatCompact() (+8 more)

### Community 69 - "LocalBook"
Cohesion: 0.25
Nodes (4): Feed, BinanceBookSync, LocalBook, book()

### Community 70 - "README.md"
Cohesion: 0.13
Nodes (9): Mind map, Browser data flow, Endpoints used, Pages, Project map, Attribution, GreenMTM, Project context (+1 more)

### Community 72 - "options/venues.py"
Cohesion: 0.08
Nodes (23): OptionOi, Coin, OptionsCollector, VenueState, bybit(), parse(), delta(), parse() (+15 more)

### Community 73 - "LiquidityPanel.tsx"
Cohesion: 0.30
Nodes (8): Chip(), Explain(), Tone, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE

### Community 74 - "Roadmap: from live dashboard to trade confirmations"
Cohesion: 0.22
Nodes (9): Parking lot (ideas, not scheduled), Phase 0 · Stabilise the browser app (current), Phase 1 · Backend + history (M1, M2), Phase 2 · Research + backtest (M3), Phase 3 · Signal engine (M4) + UI, Phase 4 · Forward test (M5), Phase 5 · News impact (M6), can run in parallel after P1, Phase 6 · Risk + confirmations (M7, M8) (+1 more)

### Community 75 - "1. Who sells what"
Cohesion: 0.20
Nodes (9): 1. Who sells what, 2. What really works (evidence, not marketing), 3. How each feature is built, and our free data for it, 4. Rebuild order (free, crypto, measured), Bookmap (futures, stocks, crypto), Competitor research: order-flow and order-block tools, Crypto-native order-flow and derivatives tools, DeepCharts (Volumetrica Trading, Italy; marketed by ACFV Tech Solutions, Dubai) (+1 more)

### Community 76 - "Pattern, zone and order-block rules (rule set `2026.11-r13`)"
Cohesion: 0.17
Nodes (12): Candlestick patterns (in-house since r5), Chart patterns (in-house), Demand and supply zones (base and departure, after Seiden), Liquidity sweeps (`analysis/sweeps.py`, r13), Location, Market structure, order blocks, fair value gaps (ICT / SMC), Options call / put walls (M10, r15: `analysis/options.py`), Order-book liquidity (browser, observation only) (+4 more)

### Community 77 - "dependencies"
Cohesion: 0.20
Nodes (10): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6, indicatorts (+2 more)

### Community 78 - "BinanceBookSync"
Cohesion: 0.40
Nodes (3): BinanceBookSync, test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure()

### Community 79 - "allowScripts"
Cohesion: 0.50
Nodes (4): allowScripts, esbuild@0.25.12, @parcel/watcher@2.6.0, unrs-resolver@1.11.1

### Community 80 - "parse_coinbase_book"
Cohesion: 0.27
Nodes (5): CoinbaseBookMsg, CoinbaseBookSync, parse_coinbase_book(), session(), test_coinbase_changes_set_and_remove_levels()

### Community 81 - "_json"
Cohesion: 0.20
Nodes (4): session(), session(), session(), _json()

### Community 82 - "indicators.ts"
Cohesion: 0.22
Nodes (17): aligned(), atr(), bollingerBands(), BollingerPoint, CandleLike, ema(), emaSeries(), macd() (+9 more)

### Community 83 - "Project status"
Cohesion: 0.25
Nodes (7): Health (2026-12-02), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists

### Community 84 - "M1 · Market data"
Cohesion: 0.29
Nodes (6): Acceptance criteria, Flow, M1 · Market data, Normalised events, Open questions, Responsibilities

### Community 85 - "M2 · Data store & history"
Cohesion: 0.29
Nodes (6): Acceptance criteria, Core tables (all QuestDB), Flow, M2 · Data store & history, Responsibilities, Storage choice

### Community 86 - "product/README.md"
Cohesion: 0.13
Nodes (11): Acceptance criteria, M3 · Research & backtest engine, Research pipeline, Responsibilities, Strategy report contents, The gate (initial thresholds, tune later), Acceptance criteria, Flow (+3 more)

### Community 87 - "M8 · Confirmation composer"
Cohesion: 0.29
Nodes (6): Acceptance criteria, Calibrated confidence, Confirmation card, Flow, M8 · Confirmation composer, Responsibilities

### Community 88 - "Product overview"
Cohesion: 0.29
Nodes (7): Glossary, Life of a confirmation, Modules, Product overview, Product principles, Target architecture, What we're building

### Community 89 - "test_feeds_parse.py"
Cohesion: 0.27
Nodes (5): run(), test_binance_oi_poll_is_valued_later(), test_binance_perp_trade_liquidation_and_funding(), test_coinbase_side_is_the_makers(), test_okx_skips_swap_trades_until_contract_value_known()

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 91 - "SoftCandleSeries"
Cohesion: 0.22
Nodes (3): mainSeriesFor(), SoftCandleRenderer, SoftCandleSeries

### Community 92 - "M5 · Forward test (paper ledger)"
Cohesion: 0.33
Nodes (5): Acceptance criteria, Flow, M5 · Forward test (paper ledger), Promotion rule, Responsibilities

### Community 93 - "M6 · News impact"
Cohesion: 0.33
Nodes (5): Acceptance criteria, Flow, M6 · News impact, Open questions, Responsibilities

### Community 94 - "options_service.py"
Cohesion: 0.23
Nodes (6): options(), _rec(), wall_record(), WallRecordOut, WallTouchOut, now_ms()

### Community 95 - "test_backfill.py"
Cohesion: 0.16
Nodes (10): Job, Sink, TickBackfill, FakeRest, live(), test_backfill_failure_keeps_what_arrived_and_resumes_from_the_hole(), test_backfill_fills_before_first_live_trade(), test_endpoint_reports_backfill() (+2 more)

### Community 96 - "vite-plus"
Cohesion: 0.16
Nodes (6): vite-plus, CanonicalSymbol, formatCanonicalSymbol(), isLeveragedToken(), LEVERAGED_SUFFIXES, parseOkxSymbol()

### Community 97 - "Minute"
Cohesion: 0.18
Nodes (6): bucket(), Minute, Liquidation, FlowStore, test_bucket_sums_and_keeps_last_values(), test_store_round_trip()

### Community 98 - "MarketDataService.ts"
Cohesion: 0.05
Nodes (22): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), buildSnapshot(), nextRequestId(), toWireSymbol(), DeltaExchangeAdapter, DeltaFundingRateMessage (+14 more)

### Community 109 - "orderflowView.ts"
Cohesion: 0.18
Nodes (10): BookShares(), ms(), pct(), usd(), VenuesPanel(), median(), VENUE_NAME, venueRows() (+2 more)

### Community 110 - "test_options.py"
Cohesion: 0.10
Nodes (15): profile(), select(), Strike, walls(), Walls, wall_points(), frozen(), oi() (+7 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.22
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "price"
Cohesion: 0.25
Nodes (11): dayChange(), Row(), WatchlistPanel(), Tile(), LivePrice, useLivePrice(), MONTHS, price() (+3 more)

### Community 113 - "app.py"
Cohesion: 0.08
Nodes (9): PatternSpec, spot_estimate(), FlowOut, _Resync, auto_bar_volume(), auto_mult(), nice_step(), test_collector_reads_frames_into_the_hub_and_resubscribes() (+1 more)

### Community 114 - "marketData.ts"
Cohesion: 0.07
Nodes (42): eventemitter3, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg, fromWireSymbol() (+34 more)

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.09
Nodes (29): ChartLegend(), LegendShow, BAR_MS, BOOK_EXCHANGES, DEFAULT, hm(), NO_CANDLES, OrderFlowPage() (+21 more)

### Community 117 - "schema.ts"
Cohesion: 0.07
Nodes (35): BackfillOut, BigTradeOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut, FlowSignalOut, GapCandleOut (+27 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.16
Nodes (6): (earlier) · Per-cell pub/sub store instead of React state for prices, useLiveFundingRate(), FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "Store"
Cohesion: 0.07
Nodes (14): MinuteSource, WallRecords, OptionsStore, WallPoint, _migrate(), Store, test_store_keeps_only_the_retention_window(), fake_fetch() (+6 more)

### Community 122 - "LiquidityHistoryService.ts"
Cohesion: 0.20
Nodes (5): LIQUIDITY_RECORD_INTERVAL_MS, LiquidityFrame, LiquidityHistoryService, LiquidityLevel, MAX_LIQUIDITY_FRAMES

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "value_area"
Cohesion: 0.29
Nodes (4): nodes(), value_area(), test_nodes_find_peaks_and_valleys(), test_value_area_grows_from_the_poc()

### Community 125 - "react"
Cohesion: 0.08
Nodes (28): react, setWatchlist(), ConnectionStatus(), ConnectionStatusProps, LABELS, PriceRow(), Props, PriceTable() (+20 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.22
Nodes (9): LIMITS, OrderFlowGuide(), TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic() (+1 more)

### Community 129 - "M7 · Risk manager"
Cohesion: 0.33
Nodes (5): Acceptance criteria, Default limits (configurable), Flow, M7 · Risk manager, Responsibilities

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1062 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `numpy` to `Decision log`, `formation_volume`, `Series`, `test_checklist.py`, `feeds/venues.py`, `PatternHit`, `types.py`, `1. Who sells what`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `history.py`, `test_api.py`, `BaseWebSocketClient`?**
  _High betweenness centrality (0.287) - this node is a cross-community bridge._
- **Are the 69 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 69 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.02857142857142857 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `MarketDataService.ts`, `flowFeed.ts`, `LiquidityService`, `marketData.ts`, `LiquidityService.ts`?**
  _High betweenness centrality (0.247) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ChartPage()` (e.g. with `parseChartPrefs()` and `parseInstances()`) actually correct?**
  _`ChartPage()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07578084997439836 - nodes in this community are weakly interconnected._