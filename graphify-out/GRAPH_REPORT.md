# Graph Report - crypto_dashboard  (2026-12-15)

## Corpus Check
- 332 files · ~224,798 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 27 file(s) not represented in the graph (top: .scss 20, (none) 5, .example 1)

## Summary
- 3651 nodes · 10251 edges · 154 communities (124 shown, 30 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 963 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b293a165`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Decision log
- path
- symbolSearch.ts
- test_paper.py
- app.py
- test_candlesticks.py
- useAnalysisApi.ts
- mirror
- _f
- math
- PatternHit
- Record
- drawPattern.ts
- Candle
- ts_types.py
- detectionConfig.ts
- timeframeMapping.ts
- Series
- PriceCell.tsx
- profile.py
- DayData
- Store
- marketData.ts
- test_orderflow.py
- OkxAdapter
- OptionsPanel.tsx
- orderflow_service.py
- setupDesk.ts
- steps
- package.json
- softCandleSeries.ts
- footprint.ts
- scripts
- atr
- CandleInterval
- BinanceBookSync
- react-router-dom
- flowFeed.ts
- compilerOptions
- paperTest.ts
- indicators.py
- MarketOverview.tsx
- candles
- DashboardPage.tsx
- depthBook.ts
- liquidityHeatmap.ts
- OrderflowService
- orderflowReads.ts
- OrderFlowPage.tsx
- LiquidityService
- verify.py
- compilerOptions
- start.mjs
- schemas.py
- BaseWebSocketClient
- flow_service.py
- README.md
- PaperStore
- candlesticks.py
- orderflowGuide.ts
- BookSample
- FootprintChart.tsx
- engine.py
- confirmation.py
- Hub
- MarketType
- AlertError
- marketStats.ts
- Service
- convert.py
- TickerStatsService.ts
- Socket
- numpy
- ApiResource
- Roadmap
- 1. Who sells what
- Pattern, zone and order-block rules (rule set `2026.12-r17`)
- dependencies
- DepthRecorder
- allowScripts
- Architecture
- Product overview
- indicators.ts
- FlowService
- BinanceAdapter
- useUniverseCandles.ts
- books.py
- follow_through
- engine
- MarketOverviewService
- Tooling: what to use and when
- SoftCandleSeries
- test_options.py
- PriceChart.tsx
- options_service.py
- TradeRecorder
- marketOverview.ts
- ChartPage.tsx
- PaperJob
- styles.d.ts
- tsconfig.json
- backend/README.md
- greenmtm
- locate
- CLAUDE.md: start here
- M10 · Order flow & volume (ATAS-grade, crypto)
- LiquidityPanel.tsx
- Liquidation
- forward_service.py
- OrderFlowPage.tsx
- app.py
- schema.ts
- LiveMarketDataService
- wall_record.py
- MarketOverviewService.ts
- FpBar
- LiquidityService.ts
- BybitBookSync
- react
- OrderFlowGuide.tsx
- FakeSocket
- Socket
- LocalBook
- test_recorder_adds_up_all_five_exchanges
- _json
- formation_volume
- .okx
- FlowCollector
- .tx
- footprint.py
- parse_coinbase_book
- Notifier
- ._live
- pytest
- detect
- GreenMTM
- useMarketOverview.ts
- Feed
- _Redact

## God Nodes (most connected - your core abstractions)
1. `Series` - 144 edges
2. `Decision log` - 81 edges
3. `create_app()` - 73 edges
4. `ChartPage()` - 65 edges
5. `Store` - 60 edges
6. `Out` - 54 edges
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

## Communities (154 total, 30 thin omitted)

### Community 0 - "Decision log"
Cohesion: 0.03
Nodes (75): 2026-11-01 · Backend in Python 3.12 + FastAPI, frontend stays React/TS (approved), 2026-11-01 · Backend prototype back under type-check and lint; started via a bundle (supersedes the exclusion above), 2026-11-01 · Context lives in `CLAUDE.md` + `docs/context/`, 2026-11-01 · Frozen `src/backend` excluded from the app's type-check and lint, 2026-11-01 · Merged master's "AI code" into PR #1; master's code wins conflicts, 2026-11-01 · Mind map as Mermaid in Markdown, 2026-11-01 · "Never claim an edge" guardrail reconciled with the mission, 2026-11-01 · One backend process with an in-process event bus; monorepo layout (+67 more)

### Community 1 - "path"
Cohesion: 0.07
Nodes (24): path(), falling_into(), of(), pole_and_pause(), TestBullFlag, TestCupWithHandle, TestDoubleBottom, TestInverseHeadShoulders (+16 more)

### Community 2 - "symbolSearch.ts"
Cohesion: 0.07
Nodes (35): EX_LABEL, loadRecent(), Props, saveRecent(), SymbolSearch(), onKey(), pick(), Ticker() (+27 more)

### Community 3 - "test_paper.py"
Cohesion: 0.09
Nodes (11): FakeBot, job(), live(), load(), ran(), test_alerts_say_paper_and_not_executed(), test_late_and_failed_alerts(), test_ledger_is_append_only() (+3 more)

### Community 4 - "app.py"
Cohesion: 0.06
Nodes (31): PatternSpec, Record, Tally, _rec(), message(), _pct(), price_text(), Backtest (+23 more)

### Community 5 - "test_candlesticks.py"
Cohesion: 0.16
Nodes (16): confirm_up(), decline(), engulfing(), flip(), found(), hammer(), harami(), hits() (+8 more)

### Community 6 - "useAnalysisApi.ts"
Cohesion: 0.14
Nodes (32): Files, AnalysisOut, ForwardOut, OptionsOut, PaperOut, ResearchOut, ScannerOut, WallRecordOut (+24 more)

### Community 7 - "mirror"
Cohesion: 0.13
Nodes (12): real_eth_4h(), key(), sample(), test_bearish_patterns_are_mirrored_bullish_ones(), test_every_pattern_in_the_catalogue_can_fire(), test_labels_name_the_part_they_sit_on(), test_levels_known_when_formed(), test_no_look_ahead() (+4 more)

### Community 8 - "_f"
Cohesion: 0.30
Nodes (12): parse(), parse(), parse(), _delta_ct(), parse(), _f(), _i(), _iso_ms() (+4 more)

### Community 9 - "math"
Cohesion: 0.07
Nodes (19): _Resync, _add(), bucket_for_books(), Column, mid_of(), MinuteSampler, nice_step(), stable_bucket() (+11 more)

### Community 10 - "PatternHit"
Cohesion: 0.08
Nodes (35): bull_flags(), _bullish(), cups_with_handle(), detect_chart_patterns(), double_bottoms(), _finite(), _fit_line(), inverse_head_shoulders() (+27 more)

### Community 11 - "Record"
Cohesion: 0.10
Nodes (10): ForwardJob, Case, _case(), ForwardStore, Outcome, case(), test_api_serves_the_forward_log(), test_job_logs_resolves_and_alerts_as_time_passes() (+2 more)

### Community 12 - "drawPattern.ts"
Cohesion: 0.11
Nodes (23): Align, drawPattern(), label(), LabelLayer, pillRect(), softPill(), XFn, YFn (+15 more)

### Community 13 - "Candle"
Cohesion: 0.06
Nodes (42): 2026-11-01 · Phase 1a: analysis runs in the browser on Binance public history, vite-plus, fetchOkxCandlePage(), fetchOkxHistory(), OkxMessage, OkxTickerRow, toOkxBar(), EMPTY (+34 more)

### Community 14 - "ts_types.py"
Cohesion: 0.36
Nodes (5): generate(), _literal(), _one_tuple(), _ts(), _wrap()

### Community 15 - "detectionConfig.ts"
Cohesion: 0.14
Nodes (27): CatalogOut, PatternOut, Check(), DetectionSettings(), count(), detectionSummary(), Dropdown(), KINDS (+19 more)

### Community 16 - "timeframeMapping.ts"
Cohesion: 0.06
Nodes (45): CheckOut, FvgOut, OrderBlockOut, ZoneOut, FILTERS, Flag, SHOW, Direction (+37 more)

### Community 17 - "Series"
Cohesion: 0.13
Nodes (11): _body(), detect_zones(), _is_base(), _range(), _track(), Series, resolve(), load() (+3 more)

### Community 18 - "PriceCell.tsx"
Cohesion: 0.16
Nodes (16): react, formatAge(), formatFundingTime(), formatInterval(), PriceCell(), Props, PriceRow(), Props (+8 more)

### Community 19 - "profile.py"
Cohesion: 0.13
Nodes (14): classify(), composite(), developing_state(), naked_pocs(), nodes(), Profile, profile_of(), session_infos() (+6 more)

### Community 20 - "DayData"
Cohesion: 0.23
Nodes (4): DayCache, DayData, load_day(), save_day()

### Community 21 - "Store"
Cohesion: 0.04
Nodes (27): BadRequest, Candle, is_at_least(), last_closed_open(), Coverage, History, _month_starts(), _ms() (+19 more)

### Community 22 - "marketData.ts"
Cohesion: 0.05
Nodes (39): eventemitter3, BINANCE_STREAM_TAIL, BinanceBookTickerMsg, BinanceMarket, BinancePartialDepth, BinanceStreamKind, CombinedStreamMsg, FundingRateEvent (+31 more)

### Community 23 - "test_orderflow.py"
Cohesion: 0.13
Nodes (15): build(), ddays(), fp5(), _key(), make_days(), synthetic_trades(), test_bars_keep_volume_and_rows_inside_the_range(), test_day_keeps_every_unit_of_volume() (+7 more)

### Community 24 - "OkxAdapter"
Cohesion: 0.08
Nodes (7): DeltaExchangeAdapter, normalizeDeltaSymbol(), OkxAdapter, useLiveCandle(), CandleSources, MarketDataService, onStatus()

### Community 25 - "OptionsPanel.tsx"
Cohesion: 0.16
Nodes (15): OptionStrikeOut, OptionWallPointOut, OptionsPanel(), rate(), STATE_TEXT, usd(), VENUE, when() (+7 more)

### Community 26 - "orderflow_service.py"
Cohesion: 0.03
Nodes (26): to_exchange_symbol(), BinanceKlines, _client(), _row(), SourceUnavailable, Job, Sink, TickBackfill (+18 more)

### Community 27 - "setupDesk.ts"
Cohesion: 0.07
Nodes (58): OccurrenceOut, RecordOut, ResearchGroupOut, VerificationOut, CHECK_ICON, DeskSetup, Rows(), Section() (+50 more)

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
Cohesion: 0.19
Nodes (13): drawFootprint(), Footprint, useFootprint(), autoStep(), barOpen(), compactVolume(), FootprintBar, FootprintBook (+5 more)

### Community 32 - "scripts"
Cohesion: 0.15
Nodes (13): scripts, api, api:check, api:types, build, check, dev, graph (+5 more)

### Community 33 - "atr"
Cohesion: 0.18
Nodes (9): analyze(), detect_levels(), detect_patterns(), atr(), detect_fvgs(), detect_trendline_patterns(), FairValueGap, Levels (+1 more)

### Community 34 - "CandleInterval"
Cohesion: 0.10
Nodes (30): ChartToolbar(), LayerFlag, LAYERS, LiveBadge(), Props, usePopover(), Layers, Props (+22 more)

### Community 35 - "BinanceBookSync"
Cohesion: 0.18
Nodes (6): BinanceBookSync, OkxBookSync, diff(), test_binance_resyncs_when_the_stream_starts_after_the_snapshot(), test_binance_sync_follows_the_documented_procedure(), test_okx_sync_checks_sequence_and_multiplies_contracts()

### Community 36 - "react-router-dom"
Cohesion: 0.17
Nodes (7): App(), ChartPage, OrderFlowPage, RealTimeClock(), LINKS, TopNav(), container

### Community 37 - "flowFeed.ts"
Cohesion: 0.11
Nodes (27): FlowLiqOut, FlowMinuteOut, FlowOut, defaultLoader(), Entry, FlowConn, FlowSnapshot, Loader (+19 more)

### Community 38 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, jsx, lib, module, moduleDetection, moduleResolution, noEmit (+12 more)

### Community 39 - "paperTest.ts"
Cohesion: 0.19
Nodes (16): PaperTradeOut, ago(), openTrades(), paperCheck(), paperSummary(), PaperTradeRow, paperTrades(), priceText() (+8 more)

### Community 40 - "indicators.py"
Cohesion: 0.22
Nodes (16): Check, checker(), check(), Checklist, checks(), hit(), series(), test_a_healthy_rise_at_a_zone_passes_location_rsi_vwap_supertrend() (+8 more)

### Community 41 - "MarketOverview.tsx"
Cohesion: 0.12
Nodes (32): react-router-dom, BubbleMap(), Period, CoinSearch(), Correlation(), DataHealth(), DOT, ago() (+24 more)

### Community 42 - "candles"
Cohesion: 0.15
Nodes (17): candles(), chop(), test_bullish_break_of_structure_and_its_order_block(), test_choch_is_the_first_break_against_the_trend(), test_demand_zone_from_base_and_departure_then_tested_held_and_broken(), test_fair_value_gap_and_fill(), test_no_base_no_zone(), test_supply_zone_mirrors_demand() (+9 more)

### Community 43 - "DashboardPage.tsx"
Cohesion: 0.12
Nodes (17): Chip(), Explain(), Tone, dayChange(), Row(), WatchlistPanel(), Band(), CHECK_SHORT (+9 more)

### Community 44 - "depthBook.ts"
Cohesion: 0.23
Nodes (10): BinanceDiff, Level, OkxBookMsg, parseBinanceDiff(), parseDeltaL2(), levels(), parseLevels(), parseOkxBook() (+2 more)

### Community 45 - "liquidityHeatmap.ts"
Cohesion: 0.21
Nodes (17): farBook(), bucketBook(), bucketForBooks(), BUCKETS_ACROSS_BOOK, bucketSize(), columnsToSamples(), HEAT_WINDOW, liquidityPools() (+9 more)

### Community 46 - "OrderflowService"
Cohesion: 0.08
Nodes (14): _day_of(), gap_spans(), OrderflowService, BackfillOut, OrderflowOut, Down, Okx, test_endpoint_adds_gap_candles() (+6 more)

### Community 47 - "orderflowReads.ts"
Cohesion: 0.14
Nodes (29): SessionOut, absorption(), aggression(), allVenues(), bigPlayers(), q(), flowReads(), fmtPrice() (+21 more)

### Community 48 - "OrderFlowPage.tsx"
Cohesion: 0.07
Nodes (41): FlowVenueOut, BookShares(), ChartLegend(), CellMode, BAR_MS, BOOK_EXCHANGES, DEFAULT, hm() (+33 more)

### Community 50 - "verify.py"
Cohesion: 0.09
Nodes (27): first_move(), first_moves(), Item, Result, _run(), tally(), add(), part() (+19 more)

### Community 51 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, lib, module, moduleDetection, moduleResolution, noEmit, noFallthroughCasesInSwitch (+9 more)

### Community 52 - "start.mjs"
Cohesion: 0.15
Nodes (11): env, findUv(), missingUv(), pipe(), running, services, stopAll(), tint() (+3 more)

### Community 53 - "schemas.py"
Cohesion: 0.09
Nodes (24): depth_history(), levels(), _r(), BigTradeOut, ConfirmationOut, DepthColumnOut, DepthFeedOut, DepthOut (+16 more)

### Community 54 - "BaseWebSocketClient"
Cohesion: 0.14
Nodes (3): 2026-11-11 · Liquidity heatmap in the browser from Binance + OKX full depth, BaseWebSocketClient, wrapper()

### Community 55 - "flow_service.py"
Cohesion: 0.13
Nodes (14): _book_frame(), bucket(), history(), _status_frame(), stream(), tick(), venue_status(), FlowFeedOut (+6 more)

### Community 56 - "README.md"
Cohesion: 0.18
Nodes (4): Browser data flow, Endpoints used, Pages, Project map

### Community 57 - "PaperStore"
Cohesion: 0.14
Nodes (9): paper(), closed_equity(), pnl(), PaperEntry, PaperExit, PaperStore, _trade(), Alert (+1 more)

### Community 58 - "candlesticks.py"
Cohesion: 0.16
Nodes (9): _Bars, _bullish(), detect_candlesticks(), _downtrend(), _engulfing(), _hammer(), _harami(), _inverted_hammer() (+1 more)

### Community 59 - "orderflowGuide.ts"
Cohesion: 0.12
Nodes (24): ConfirmationOut, FpBarOut, OrderflowOut, Props, LegendShow, Props, LatestTestCard(), NowCard() (+16 more)

### Community 60 - "BookSample"
Cohesion: 0.17
Nodes (12): DepthHistory, CONTRAST_QUANTILE, contrastCut(), HeatContrast, heatIndex(), heatPalette(), Raster, RasterInput (+4 more)

### Community 61 - "FootprintChart.tsx"
Cohesion: 0.13
Nodes (35): clearHeatmap(), drawDepthProfile(), drawHeatmap(), banner(), DOWN, drawBigTrades(), drawCandleOnly(), drawCells() (+27 more)

### Community 62 - "engine.py"
Cohesion: 0.16
Nodes (16): analyze_orderflow(), OrderflowAnalysis, big_trades(), BigTrade, _bull(), cell_floors(), describe(), detect() (+8 more)

### Community 63 - "confirmation.py"
Cohesion: 0.16
Nodes (13): Check, Confirmation, _developing(), _evaluate(), Level, ModelResult, _outcome(), record() (+5 more)

### Community 64 - "Hub"
Cohesion: 0.13
Nodes (10): CoinFlow, Hub, Subscriber, test_big_orders_are_the_top_one_percent_of_recent_sizes(), test_hub_minutes_split_by_venue_market_and_side(), test_latency_and_slow_subscribers_never_block(), go(), test_open_interest_in_base_units_is_valued_at_the_last_price() (+2 more)

### Community 65 - "MarketType"
Cohesion: 0.14
Nodes (9): CandleListener, CandleService, LiquidityHistoryService, OrderBookService, CandleData, CandleInterval, candleKey(), ExchangeName (+1 more)

### Community 66 - "AlertError"
Cohesion: 0.22
Nodes (3): AlertError, FakeBot, test_telegram_sends_and_never_leaks_the_token()

### Community 67 - "marketStats.ts"
Cohesion: 0.14
Nodes (24): LABEL, Regime(), ROWS, buildCoinRows(), dailyCloses(), aboveEma(), atrPct(), Bubble (+16 more)

### Community 68 - "Service"
Cohesion: 0.15
Nodes (11): paper_route(), coverage(), AnalysisOut, CandlesOut, CatalogOut, CoverageOut, PatternOut, ScannerItemOut (+3 more)

### Community 69 - "convert.py"
Cohesion: 0.16
Nodes (15): Analysis, Occurrence, Verification, occurrence(), _point(), record(), _t(), verification() (+7 more)

### Community 70 - "TickerStatsService.ts"
Cohesion: 0.12
Nodes (19): Bucket, Listener, REST_24H_REFRESH_MS, REST_24H_URLS, TickerStatsService, toWireSymbol(), TickerStats, tickerStatsKey() (+11 more)

### Community 72 - "numpy"
Cohesion: 0.23
Nodes (7): _Side, ema(), rolling_vwap(), rsi(), sma(), supertrend(), test_supertrend_flips_with_the_trend_and_vwap_weights_volume()

### Community 73 - "ApiResource"
Cohesion: 0.12
Nodes (12): API_BASE, ApiError, apiGet(), apiUrl(), Fetcher, OFFLINE_HINT, Query, ApiResource (+4 more)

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
Cohesion: 0.17
Nodes (12): dependencies, eventemitter3@^5.0.4, indicatorts@2.2.2, lightweight-charts@^5.2.1, lightweight-charts-drawing@0.6.3, react@^19.1.1, react-dom@^19.1.1, react-router-dom@^7.18.6 (+4 more)

### Community 78 - "DepthRecorder"
Cohesion: 0.30
Nodes (4): DepthRecorder, resnapshot(), session(), SymbolBooks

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

### Community 83 - "FlowService"
Cohesion: 0.14
Nodes (8): Health (2026-12-03), History, Known issues, Next up (details in `ROADMAP.md`), Phase, Project status, What exists, FlowService

### Community 84 - "BinanceAdapter"
Cohesion: 0.19
Nodes (7): 2026-11-17 · Exchange sockets on port 443, Binance futures split by path, BinanceAdapter, binanceSocketFor(), buildSnapshot(), fromWireSymbol(), nextRequestId(), toWireSymbol()

### Community 85 - "useUniverseCandles.ts"
Cohesion: 0.18
Nodes (12): setWatchlist(), NO_CANDLES, researchUniverse(), UniverseCandles, RESEARCH_UNIVERSE, makeStorage(), DEFAULT_WATCHLIST, loadWatchlist() (+4 more)

### Community 86 - "books.py"
Cohesion: 0.22
Nodes (10): BinanceDiff, _num(), OkxBookMsg, parse_binance_diff(), parse_bybit_book(), parse_delta_l2(), parse_levels(), parse_okx_book() (+2 more)

### Community 87 - "follow_through"
Cohesion: 0.25
Nodes (12): follow_through(), FollowThrough, hit(), series(), test_a_close_beyond_on_low_volume_does_not_count(), test_a_close_through_the_pattern_extreme_first_invalidates(), test_a_confirmation_after_the_window_is_too_late(), test_a_wick_through_is_not_a_close() (+4 more)

### Community 88 - "engine"
Cohesion: 0.15
Nodes (12): build, env_file, ports, restart, stop_grace_period, volumes, path, required (+4 more)

### Community 90 - "Tooling: what to use and when"
Cohesion: 0.29
Nodes (6): 1 · AI workflow (Claude Code), 2 · Chosen stack, 3 · Alternatives considered (not adopted now), 4 · Reuse audit (mandatory before adding a dependency or copying code), Free data sources (no key, no dependency), Tooling: what to use and when

### Community 91 - "SoftCandleSeries"
Cohesion: 0.22
Nodes (3): mainSeriesFor(), SoftCandleRenderer, SoftCandleSeries

### Community 92 - "test_options.py"
Cohesion: 0.06
Nodes (44): OptionOi, profile(), select(), spot_estimate(), Strike, walls(), Walls, VenueState (+36 more)

### Community 93 - "PriceChart.tsx"
Cohesion: 0.07
Nodes (38): drawBigTrades(), labelLayer(), C, ChartHandle, fixed(), histColor(), IndicatorAction, IndicatorSeries (+30 more)

### Community 94 - "options_service.py"
Cohesion: 0.10
Nodes (12): options(), _rec(), wall_record(), OptionsOut, OptionStrikeOut, OptionVenueOut, OptionWallPointOut, WallRecordOut (+4 more)

### Community 95 - "TradeRecorder"
Cohesion: 0.09
Nodes (12): Feed, TradeRecorder, FakeRest, live(), test_as_of_is_newest_recorded_trade(), test_backfill_failure_keeps_what_arrived_and_resumes_from_the_hole(), test_backfill_fills_before_first_live_trade(), test_endpoint_reports_backfill() (+4 more)

### Community 96 - "marketOverview.ts"
Cohesion: 0.33
Nodes (13): per(), num(), parseBtcDominance(), parseFearGreed(), at(), parseForceOrder(), parseFuturesTickers(), parseLongShortRatio() (+5 more)

### Community 97 - "ChartPage.tsx"
Cohesion: 0.05
Nodes (55): ChartPage(), addIndicator(), onIndicator(), patchPrefs(), setConfig(), setIndicators(), setOverlays(), setViewTf() (+47 more)

### Community 98 - "PaperJob"
Cohesion: 0.19
Nodes (3): Params, PaperJob, PaperState

### Community 109 - "locate"
Cohesion: 0.23
Nodes (12): _intact(), locate(), Zone, block(), long_hit(), test_confluence_and_order_block_only(), test_direction_must_match(), test_higher_timeframe_zone_known_by_its_close_time() (+4 more)

### Community 110 - "CLAUDE.md: start here"
Cohesion: 0.22
Nodes (9): CLAUDE.md: start here, Commands (Vite+ `vp` is the toolchain, not plain Vite), Context hygiene (how we keep this fast), Context map: read in this order, only as deep as the task needs, Conventions (follow the existing code), Find code fast, graphify, Guardrails (non-negotiable) (+1 more)

### Community 111 - "M10 · Order flow & volume (ATAS-grade, crypto)"
Cohesion: 0.25
Nodes (8): 1 · The method (poxisFX), as rules we can compute, 2 · ATAS tool catalogue (what "same quality" means), 3 · Crypto data: what is possible free, 4 · Gap: what we have vs ATAS, 5 · Build plan (each phase shippable on its own), Acceptance (module), M10 · Order flow & volume (ATAS-grade, crypto), Sources (read 2026-11-29)

### Community 112 - "LiquidityPanel.tsx"
Cohesion: 0.21
Nodes (10): DepthOut, duration(), historyText(), LiquidityPanel(), money(), STATE_TONE, DEPTH_HISTORY_MINUTES, IDLE (+2 more)

### Community 113 - "Liquidation"
Cohesion: 0.15
Nodes (27): Funding, OpenInterest, Trade, binance(), _binance_oi(), _binance_parse(), parse(), bybit() (+19 more)

### Community 114 - "forward_service.py"
Cohesion: 0.22
Nodes (7): forward(), _rec(), _rec(), ForwardCaseOut, ForwardOut, ForwardRecordOut, RecordOut

### Community 115 - "OrderFlowPage.tsx"
Cohesion: 0.10
Nodes (26): FlowPanel(), tradedToday(), ConfirmTab(), DomLadder(), DomTab(), pct(), RecordLine(), SidePanel() (+18 more)

### Community 116 - "app.py"
Cohesion: 0.05
Nodes (38): create_app(), analysis(), candles(), flow_history(), flow_stream(), forward_route(), health(), options_record() (+30 more)

### Community 117 - "schema.ts"
Cohesion: 0.07
Nodes (26): BackfillOut, BigTradeOut, CandlesOut, CoverageOut, DepthColumnOut, DepthFeedOut, FlowFeedOut, FlowSignalOut (+18 more)

### Community 118 - "LiveMarketDataService"
Cohesion: 0.18
Nodes (5): (earlier) · Per-cell pub/sub store instead of React state for prices, FundingRateSnapshot, Listener, LiveMarketDataService, PriceKey

### Community 119 - "wall_record.py"
Cohesion: 0.11
Nodes (23): wilson(), _call_side(), grid_step(), known_walls(), measure(), _rec(), Touch, WallRecord (+15 more)

### Community 120 - "MarketOverviewService.ts"
Cohesion: 0.19
Nodes (10): EVERY, Fetcher, MarketOverview, Source, source(), SourceKey, SourceState, FearGreed (+2 more)

### Community 122 - "FpBar"
Cohesion: 0.20
Nodes (6): imbalances(), runs(), FpBar, _bar(), test_absorption_on_a_crafted_low(), test_diagonal_imbalance_and_stacks()

### Community 123 - "LiquidityService.ts"
Cohesion: 0.24
Nodes (7): IDLE, DepthExchange, emptyFeeds(), FeedState, FetchJson, LiquiditySnapshot, SAMPLE_MS

### Community 124 - "BybitBookSync"
Cohesion: 0.23
Nodes (5): BybitBookMsg, BybitBookSync, test_bybit_gap_means_resync_and_deltas_wait_for_a_snapshot(), test_bybit_snapshot_then_consecutive_deltas(), test_junk_is_ignored()

### Community 125 - "react"
Cohesion: 0.16
Nodes (12): ConnectionStatus(), ConnectionStatusProps, LABELS, Connections(), DOT, EXCHANGES, EXCHANGES, MarketTable() (+4 more)

### Community 126 - "OrderFlowGuide.tsx"
Cohesion: 0.22
Nodes (9): LIMITS, OrderFlowGuide(), TOOLS, USES, WHO, AbsorptionPic(), BookTapePic(), FootprintPic() (+1 more)

### Community 129 - "LocalBook"
Cohesion: 0.26
Nodes (3): far_book(), LocalBook, test_far_book_keeps_only_levels_beyond_the_live_books()

### Community 133 - "test_recorder_adds_up_all_five_exchanges"
Cohesion: 0.26
Nodes (7): fake_connect(), connect(), fake_fetch(), FakeSocket, test_recorder_adds_up_all_five_exchanges(), now(), run()

### Community 134 - "_json"
Cohesion: 0.18
Nodes (5): session(), session(), session(), session(), _json()

### Community 136 - ".okx"
Cohesion: 0.13
Nodes (7): Feed, pollDeep(), BinanceBookSync, LocalBook, OkxBookSync, parseOkxFullBook(), book()

### Community 137 - "FlowCollector"
Cohesion: 0.16
Nodes (4): Feed, FlowCollector, Liquidation, go()

### Community 138 - ".tx"
Cohesion: 0.38
Nodes (3): Minute, FlowStore, test_store_round_trip()

### Community 139 - "footprint.py"
Cohesion: 0.22
Nodes (5): auto_bar_volume(), auto_mult(), mirror(), nice_step(), test_mirror_twice_is_identity()

### Community 140 - "parse_coinbase_book"
Cohesion: 0.31
Nodes (5): CoinbaseBookMsg, CoinbaseBookSync, parse_coinbase_book(), test_coinbase_changes_set_and_remove_levels(), test_coinbase_snapshot_then_changes()

### Community 144 - "pytest"
Cohesion: 0.11
Nodes (20): Entry, Exit, exit_of(), net_r(), _sgn(), trades(), size(), test_wilson() (+12 more)

### Community 148 - "GreenMTM"
Cohesion: 0.40
Nodes (5): Attribution, GreenMTM, Project context, Quick start, Run the engine 24/7 (forward log, alerts, walls, flow)

### Community 149 - "useMarketOverview.ts"
Cohesion: 0.70
Nodes (3): getSnapshot(), subscribe(), useMarketOverview()

## Knowledge Gaps
- **1 isolated node(s):** `greenmtm`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1179 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `analyze()` connect `atr` to `Decision log`, `app.py`, `formation_volume`, `mirror`, `math`, `PatternHit`, `Record`, `Series`, `detect`, `Store`, `indicators.py`, `verify.py`, `engine.py`, `Service`, `convert.py`, `1. Who sells what`, `follow_through`, `locate`, `CLAUDE.md: start here`, `M10 · Order flow & volume (ATAS-grade, crypto)`, `Liquidation`?**
  _High betweenness centrality (0.253) - this node is a cross-community bridge._
- **Are the 95 inferred relationships involving `Series` (e.g. with `_Bars` and `_bullish()`) actually correct?**
  _`Series` has 95 INFERRED edges - model-reasoned connections that need verification._
- **What connects `greenmtm` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Decision log` be split into smaller, more focused modules?**
  _Cohesion score 0.02666666666666667 - nodes in this community are weakly interconnected._
- **Why does `BaseWebSocketClient` connect `BaseWebSocketClient` to `flowFeed.ts`, `Candle`, `CLAUDE.md: start here`, `LiquidityService`, `BinanceAdapter`, `marketData.ts`, `OkxAdapter`, `MarketOverviewService`, `LiquidityService.ts`, `MarketOverviewService.ts`?**
  _High betweenness centrality (0.225) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `create_app()` (e.g. with `lifespan()` and `load()`) actually correct?**
  _`create_app()` has 16 INFERRED edges - model-reasoned connections that need verification._
- **Should `path` be split into smaller, more focused modules?**
  _Cohesion score 0.07211538461538461 - nodes in this community are weakly interconnected._