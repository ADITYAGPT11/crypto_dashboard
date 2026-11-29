# Project status

_Last verified: 2026-11-29 · branch `claude/compassionate-clarke-wb79mn` · rule set r13_

## Phase

**Simplified (2026-11-29, owner).** Two pages: **Dashboard** (market overview, market table,
scanner, watchlist) and **Chart** (one pattern at a time). Crypto only. The **GreenMTM engine** (`backend/src/greenmtm/`, Python) owns every
rule: patterns, zones, order blocks, the six-item checklist ("4/6"). No trade plan, no win-rate
statistics, no execution.

## Next up (details in `ROADMAP.md`)

0. **Order flow & volume module (M10)**: research done (poxisFX method + ATAS tools), spec and
   5-phase plan in `docs/product/modules/M10-order-flow.md`; next is phase 1, the footprint
   engine (aggTrades collector + history).
1. Owner: try the new symbol search and the one-pattern chart on live data.
2. Owner: run `npm start` where Binance is reachable; check the heatmap recorder goes live.
3. Measure the double-confirmation rule (backtest + Wilson range) before calling it an edge.
4. Verify Delta funding-rate units.

## Health (2026-11-29)

| Check               | State                                                                            |
| ------------------- | -------------------------------------------------------------------------------- |
| `npm run check`     | ✅                                                                               |
| `npm test`          | ✅ 273 tests, 32 files                                                           |
| `npm run build`     | ✅                                                                               |
| `npm run api:check` | ✅ 194 tests                                                                     |
| App in Chromium     | ✅ Dashboard, Chart, search at 1440 px and 400 px (no sideways scroll)           |
| Double-confirm      | ✅ `confirm.py` ran against the local engine (BTC 4h, ETH 1d)                    |
| Graphify            | ✅ `npm run graph` builds `graphify-out/graph.json`; hooks in `.claude/settings` |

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
