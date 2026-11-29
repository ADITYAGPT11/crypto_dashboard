# Project status

_Last verified: 2026-11-29 · branch `claude/compassionate-clarke-wb79mn` · rule set r13_

## Phase

**Simplified (2026-11-29, owner).** Three pages: **Dashboard** (market overview, market table,
scanner, watchlist), **Chart** (one pattern at a time) and **Order Flow** (ATAS-style, M10).
Crypto only. The **GreenMTM engine** (`backend/src/greenmtm/`, Python) owns every
rule: patterns, zones, order blocks, the six-item checklist ("4/6"). No trade plan, no win-rate
statistics, no execution.

## Next up (details in `ROADMAP.md`)

0. Owner: try the **Order Flow** page (`/orderflow/BTC-USDT`); the first open of a coin downloads
   12 days of Binance ticks (BTC ≈ 25 MB a day) in the background.
1. Owner: try the new symbol search and the one-pattern chart on live data.
2. Owner: run `npm start` where Binance is reachable; check the heatmap recorder goes live.
3. Measure the double-confirmation rule (backtest + Wilson range) before calling it an edge.
4. Verify Delta funding-rate units.

## Health (2026-11-29)

| Check               | State                                                                              |
| ------------------- | ---------------------------------------------------------------------------------- |
| `npm run check`     | ✅                                                                                 |
| `npm test`          | ✅ 273 tests, 32 files                                                             |
| `npm run build`     | ✅                                                                                 |
| `npm run api:check` | ✅ 194 tests                                                                       |
| App in Chromium     | ✅ Dashboard, Chart, search at 1440 px and 400 px (no sideways scroll)             |
| Order flow          | ✅ SOL 13 days: footprint, profiles, signals, model, tape, DOM in Chromium; replay |
| Double-confirm      | ✅ `confirm.py` ran against the local engine (BTC 4h, ETH 1d)                      |
| Graphify            | ✅ `npm run graph` builds `graphify-out/graph.json`; hooks in `.claude/settings`   |

## What exists

- **Dashboard** (`/`), top to bottom: market overview for the 10 research coins (search ⌘K
  opens the symbol search, sentiment, movers, correlation, liquidations, regime, data health);
  **market table** (your coins × Binance / Delta / OKX, spot + perp, live price, 24 h change,
  funding; **+ Add coin**, ✕ removes); scanner band + "setups detected now" (engine `/scanner`,
  last 3 closed 4h candles); watchlist cards. Table and cards share one watchlist.
- **Chart** (`/chart/:symbol`): a **TradingView-style workspace** filling the screen: top
  toolbar (search, intervals, chart type, indicators, overlays, patterns), drawing tools on the
  left, **watchlist panel** on the right (last, 24 h change; + adds, ✕ removes), bottom bar
  (date ranges 1D … All that switch interval like TradingView, UTC clock, `%` / `log` / `auto`,
  Watchlist button), TradingView dark colours. Switching coin keeps the layout still (spinner on
  the chart), auto-scales and shows the latest 150 bars; prices use the coin's own decimals
  (BTC 1, PEPE 10); interval and panels are remembered; `»` scrolls back to the latest bar;
  Alt+R resets. Candles: Binance perp, else the engine's archive, else **OKX perp, else OKX
  spot** (the legend names the source; PEPE is `1000PEPE` on Binance). Your features stay:
  zones, order blocks, FVG, volume profile, heatmap, and **exactly one pattern drawn** (by
  default the newest). The chart always fits the window (no page scroll). One **Patterns**
  button in the toolbar (badge = patterns listed) opens a sheet over the chart with tabs
  **Last 10** (click one: it closes and draws it), **Settings** (timeframes and which patterns
  are detected) and, with the heatmap on, **Liquidity**.
- **Symbol search** (chart toolbar button, or just start typing on the chart): ranks exact
  ticker → prefix → coin name → contains; understands `btc`, `BTCUSDT.P`, `btc/usdt`,
  `okx:sol`, `bitcoin`; filters by exchange (Binance / OKX / Delta) and market (Perp / Spot);
  shows where each coin trades; arrow keys + Enter; recent picks remembered. Chart candles are
  Binance perpetual whatever the pick.
- **Order Flow** (`/orderflow/:symbol`, M10, ATAS as the tool, poxisFX as the method):
  footprint (Bid × Ask, Delta, Volume, Profile cells) on 1m–1h or volume bars, diagonal
  imbalances (ratio, volume floor), stacked zones, bar POCs, session / previous / composite
  profiles (POC, VAH, VAL, IB, naked POCs, HVN / LVN), session profile histogram, signals
  (absorption + retest, exhaustion, trapped, divergence, failed auction), big trades, CVD candles
  - CVD of big orders, cluster-statistics table; side panel: **Confirm** (the four-step model per
    level touch, its record against every touch), Signals, Tape (merged orders, size filter, speed),
    DOM (Binance + OKX + Delta resting liquidity, traded per band); replay (as known then). History
    from the Binance aggTrades archive (12 days, cached per day), today from the engine's live
    recorder since it started (gaps are marked on the chart). Yesterday downloads first, with a
    progress card; **? How to use** explains the page in five steps.
- **Engine API**: `/api/v1/{health,patterns,candles,analysis,scanner,depth}` on :8000.
- **Claude Code skills** (`.claude/skills/`): `visual-brief` (replies: visual + ≤ 5 bullets),
  `double-confirm` (crypto: pattern 4+/6, then a later close beyond the signal candle on 1.5×
  volume). Crypto only.

## Known issues

1. **Binance REST and spot WebSocket refuse the dev sandbox** (HTTP 451, Binance's geo rule).
   In the sandbox: candles from the archive (up to a day behind), search lists only OKX + Delta,
   Binance spot prices show "–". Not an issue where Binance is reachable.
2. **The checklist and the double confirmation are not measured**: observations, not
   probabilities.
3. Order-book heatmap adds Binance + OKX + Delta within ±2% of mid; Delta is USD-quoted.
4. Delta funding-rate units unverified.

## History

- 2026-11-29 · **Order Flow module (M10)** built in one go: engine tick archive + live recorder,
  footprints, profiles and state, detectors, the confirmation model with its record, API, and
  the ATAS-style page (rule set r14). First measurement (SOL 5m, 13 days): 4/4 setups reached +1R
  first 38% (31–46%, n 165) vs 50% for every touch: the model has not shown an edge yet.

- 2026-11-29 · Chart rebuilt as a TradingView-style workspace (owner): full-screen layout,
  watchlist panel, range bar, TradingView palette, per-coin precision, clean coin switching,
  OKX fallback for coins Binance has no perp for.

- 2026-11-29 · **Simplified** (owner): engine renamed `tcs` → `greenmtm` (package, CLI, env vars
  `GREENMTM_*`, DB `data/greenmtm.sqlite3`; old local DB is not migrated, candles re-download);
  logo removed; Risk, Alerts, Markets, Tech overview, About pages removed, with the Node
  Telegram prototype, alerts and arbitrage; chart draws one pattern, rows no longer merge;
  smart symbol search; Graphify, `visual-brief`, `double-confirm` added. Same day, owner: the
  old Dashboard restored with the market table added; day-trader skills removed (stocks only).
- 2026-11-26 · Pattern rules r13 (rectangle, channels, triple bottom, pennant, cup with handle,
  liquidity sweep).
- 2026-11-22 · Trade plan and win-rate statistics removed (owner); checklist "4/6" only.
- Older: see `git log`.
