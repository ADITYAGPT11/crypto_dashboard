# Project map

What exists in code **today**. Health is in `STATUS.md`. For "where does X live / what calls
Y", query the code graph first: `graphify query "<question>"` (rebuild: `npm run graph`).

Stack: React 19 · TypeScript (strict) · Vite+ (`vp`: Vite, Vitest, oxlint, oxfmt) · SCSS ·
react-router 7 · eventemitter3 · lightweight-charts 5. **GreenMTM engine: Python 3.12 + uv,
FastAPI, numpy, TA-Lib, httpx, SQLite** (`backend/src/greenmtm/`).

## Pages

| Route                | Component        | What it shows                                                                   |
| -------------------- | ---------------- | ------------------------------------------------------------------------------- |
| `/`                  | `DashboardPage/` | Market overview, market table, scanner, watchlist cards                         |
| `/orderflow/:symbol` | `OrderFlowPage/` | ATAS-style footprint, profiles, signals, Confirm / Signals / Tape / DOM, replay |
| `/chart/:symbol`     | `ChartPage/`     | Chart + **one** pattern drawn at a time, zones, heatmap, last 10                |
| anything else        | redirect to `/`  |                                                                                 |

Both pages share the **symbol search** (`common-components/SymbolSearch/`).

## GreenMTM engine (`backend/src/greenmtm/`, Python)

One rule set; the chart calls `analysis/engine.py::analyze` through the API.

- `common/`: `series.py` (column arrays, `head`/`scaled`/`mirror`), `timeframes.py`, `universe.py`
- `analysis/`: `catalog.py` (pattern ids, labels, `RULESET_VERSION`), `indicators.py` (TA-Lib
  ATR/EMA/SMA/RSI, VWAP, Supertrend), `swings.py` (pivots + `known_at`), `candlesticks.py`,
  `chart_patterns.py`, `mirroring.py` (bearish twins), `trendlines.py` (triangles, wedges,
  rectangles, channels), `sweeps.py`, `zones.py`, `smc.py` (BOS/CHoCH, order blocks, FVG),
  `location.py`, `checklist.py` (six checks → "4/6"), `engine.py`, `types.py`.
  Rules in words: `docs/product/patterns.md`.
- `marketdata/`: `binance.py` (REST klines + `data.binance.vision` zips), `history.py`
- `depth/`: `books.py`, `sampler.py`, `recorder.py` (order-book recorder for the heatmap;
  `GREENMTM_DEPTH_RECORD`, `GREENMTM_DEPTH_SYMBOLS`, `GREENMTM_DEPTH_DAYS`)
- `store/sqlite.py`: candles and depth (WAL), default `data/greenmtm.sqlite3`
- `api/`: `app.py` (`/api/v1/{health,patterns,candles,analysis,scanner,depth}`), `service.py`,
  `schemas.py`, `convert.py`, `ts_types.py` (generates `src/api/schema.ts`)
- `orderflow/` (M10): `ticks.py` (aggTrades archive → `DayData`: 1-minute × tick footprint, minute
  OHLC, big-order groups; `.npz` cache in `data/orderflow/`), `footprint.py` (roll-up to time or
  volume bars at any row size; `mirror`), `recorder.py` (live aggTrade recorder for today; minute chunks in `data/trades/`, `holes()`),
  `backfill.py` (today's missing ticks from `fapi/v1/aggTrades`, 1 call/s, into the recorder),
  `gapfill.py` (display-only 1m candles for tick-less hours: Binance klines, else OKX; never analysed)
- `analysis/profile.py` (sessions, value area, nodes, IB, singles, state), `analysis/orderflow.py`
  (imbalances, stacks, absorption, exhaustion, trapped, divergence, failed auction, big trades),
  `analysis/confirmation.py` (four-step model + record); entry `engine.analyze_orderflow`;
  `api/orderflow_service.py` (background day downloads, `pending`, 15 s cache, `gap_candles`)
- `cli.py`: `greenmtm serve | backfill | openapi | ts-types`
- `tests/`: invariants (no look-ahead, scale, determinism, mirror), per-clause rules, golden
  snapshot, API

## Browser data flow

```mermaid
flowchart LR
  WS["WebSockets<br/>Binance · OKX · Delta"] --> AD["Adapters"] --> MDS["MarketDataService"]
  MDS --> LIVE["LiveMarketDataService"] --> PT["Dashboard PriceTable"]
  MDS --> OB["OrderBookService"] --> LH["LiquidityHistoryService"]
  MDS --> TR["TradeService"]
  AD --> CS["CandleService"] --> CH["Chart"]
  REST["REST lists"] --> SS["SymbolService"] --> SRCH["SymbolSearch"]
  API["GreenMTM engine :8000"] --> AA["AnalysisApi"] --> CH
```

## Files

**Shell**: `index.html` → `src/main.tsx` → `src/App.tsx` (`TopNav` + routes);
`scripts/start.mjs` (`npm start`: engine + web); `src/styles/tokens.css`, `_page.scss`.

**Exchange connectivity**: `websocket/BaseWebSocketClient.ts`; `adapters/{Binance,Okx,DeltaExchange}Adapter.ts`.

**Services** (singletons, `getInstance()` / `resetInstance()`): `MarketDataService` (wires
adapters → stores), `LiveMarketDataService`, `CandleService`, `OrderBookService`,
`LiquidityHistoryService`, `TradeService`, `TickerStatsService`, `LiquidityService` (heatmap
books), `HistoryService` (closed candles: Binance perp → engine archive → OKX perp → OKX spot, with `source`), `AnalysisApi` + `ApiResource` (engine resources),
`MarketOverviewService` (Dashboard market data: tickers, funding, OI, long/short, Fear &
Greed, dominance, liquidations; polls only while subscribed), `DerivativesService` (Order Flow:
one symbol's open interest, funding, liquidations; Binance, else OKX; polls only while
subscribed; hook `useDerivatives`), `SymbolService` (every USDT instrument: Binance spot + perp, OKX spot + swap, Delta perps; each
source fails on its own).

**Hooks** (`custom-hooks/`): `useAnalysisApi` (`useCatalog`, `useAnalysis`, `useScanner`), `useMarketOverview`, `useSymbolListings`, `useUniverseCandles`,
`useHistories`, `useLiveCandle`, `useLivePrice`, `useLiveFundingRate`, `useDataFreshness`,
`useTickerStats`, `useConnectionSummary`, `useLiquidity`, `useDepthHistory`, `useDerivatives`, `useFootprint`,
`useBigTrades`, `useNow`.

**Pure utils** (tests in `utils/__tests__/`): `orderflowView` (CVD candles, cluster stats, live bar, replay slice, tape), `orderflowGuide` (plain-English wording, Now summary, gap-candle merge), `orderflowReads` (the seven standard uses as one observation each; wording only), `derivatives` (OI / funding / liquidation parsers, per-bar alignment), `marketStats`, `marketOverview`, `marketRows`,
`indicators`, `symbolSearch` (query parsing, ranking, filters),
`patternList` (10 newest patterns with 3+ checks, one per row), `patternGeometry`,
`timeframeMapping`, `overlaySettings`, `detectionConfig`, `labelPlacement`, `volumeProfile`,
`depthBook`, `liquidityHeatmap`, `heatmapRender`, `orderFlow`, `footprint`, `indicatorRegistry`,
`chartDisplay`, `candleUtils`, `liveCandle`, `symbolUtils`, `connectionState`, `tickerStats`,
`priceUtils`, `format`, `patternLabels`, `watchlistStorage`.

**UI**: `FlowPanel/` (⚡ Order Flow panel on the Chart page: engine order flow, Tools modal), `OrderFlowPage/` (tool chips + side tabs; `FootprintChart` (price, CVD, OI and stats panes), `drawOrderflow` (cells, levels, signals, big trades, liquidations), `SidePanel` (Book / Tape / Signals / 4/4 tabs, also used by `FlowPanel`), `ReadsPanel/`, `OrderFlowGuide/` ("What is order flow" + pictures), `Guide` (Flow panel cards), `ChartLegend`), `TopNav/`, `DashboardPage/` (+ `MarketOverview/`: strip, `CoinSearch` (opens the
symbol search), `Connections`, `BubbleMap`, `Sentiment`, `MarketMonitor`, `Correlation`,
`Liquidations`, `Regime`, `Movers`, `DataHealth`; `MarketTable/`), `dashboard/` (`PriceTable` → `PriceRow` → `PriceCell`,
`ConnectionStatus`), `ChartPage/` (`PriceChart`, `ChartToolbar`, `DrawingToolbar`,
`DetectionSettings`, `PatternRows`, `WatchlistPanel` (right sidebar), `RangeBar` (date ranges, scale, panels), `LiquidityPanel`, `draw*`, dialogs),
`common-components/` (`SymbolSearch`, `Evidence`, `RealTimeClock`).

**Claude Code** (`.claude/`): `skills/visual-brief` (reply style), `skills/double-confirm`
(crypto double confirmation via the engine), `settings.json` (Graphify hooks).

## Endpoints used

- Binance WS spot `stream.binance.com`, futures `fstream.binance.com/{public,market}/stream`;
  REST `api.binance.com/api/v3/{exchangeInfo,klines,ticker/24hr}`,
  `fapi.binance.com/fapi/v1/{exchangeInfo,klines,ticker/24hr,depth}`
- OKX WS `ws.okx.com/ws/v5/public`; REST `www.okx.com/api/v5/{public/instruments,market/*}`
- Delta India WS `public-socket.india.delta.exchange`, `socket.india.delta.exchange`; REST
  `api.india.delta.exchange/v2/products`
- Engine (Python): Binance `fapi…/klines`, `data.binance.vision`
- Browser → engine: dev proxy `/api/v1/*` → `http://localhost:8000` (`vite.config.ts`)
