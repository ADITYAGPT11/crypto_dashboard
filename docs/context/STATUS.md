# Project status

_Last verified: 2026-12-02 · branch `claude/gallant-tesla-p7tofa` · rule set r13_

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

## Health (2026-12-02)

| Check               | State                                                                              |
| ------------------- | ---------------------------------------------------------------------------------- |
| `npm run check`     | ✅                                                                                 |
| `npm test`          | ✅ 295 tests, 35 files                                                             |
| `npm run build`     | ✅                                                                                 |
| `npm run api:check` | ✅ 229 tests                                                                       |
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
  toolbar (search, intervals, chart type incl. **3D candles**: glossy candles with depth and a
  soft shadow, flat again when zoomed out; indicators, overlays, patterns), drawing tools on the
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
- **Order Flow** (`/orderflow/:symbol`, M10, ATAS as the tool, poxisFX as the method). **Simple**
  (default): yesterday's POC / value high / value low in plain words, confirmed 4/4 setups, a side
  panel with "What's happening now", the latest level test (four step chips + why it stopped),
  4/4 list and the record vs every touch; **Pro**: footprint (Bid × Ask, Delta, Volume, Profile
  cells) on 1m–1h or volume bars, imbalances, stacked zones, bar POCs, session / previous /
  composite profiles (IB, naked POCs, HVN / LVN), signals (A R E T D F), big trades, CVD +
  big-order CVD, cluster statistics, side panel Confirm (4/4 by default, every touch on request) /
  Signals / Tape / DOM, replay. **🎓 Learn** replays a real past level test (prefers a resolved 4/4
  at yesterday's lines) with a coach card per step. **? How to use** = 4 pictures. Legend always
  shown; hover any line, letter or tag. History: Binance aggTrades archive (12 days); today from
  the live recorder; hours with no ticks show **candles only** (Binance 1m klines, else OKX),
  hatched, never analysed.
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

- 2026-11-29 · **Order Flow inside Chart** (owner): **⚡ Flow** toolbar button opens a right panel
  (takes the watchlist's place; Watchlist button swaps back): what's happening now, latest level
  test, 4/4 setups (click one: its level, entry and stop are drawn), record; **Tools** opens Tape /
  DOM / Signals / Confirm in a modal; ↗ opens the full workspace. Yesterday's POC / value high /
  low are drawn on the chart. The **Footprint** layer now uses the engine's tick history on 1m–1h
  (plus live trades); other intervals keep the live-only footprint.

- 2026-11-29 · **Order Flow live fixes** (owner): price now moves **tick by tick** (the page adds
  its own Binance trades after the engine's `asOf`; before, the engine's forming bar blocked the
  live bar); the overlay paints inside the chart's own update cycle and ticks update only the
  last bars (no reset on refresh); **▦ Heat** button: resting-order heatmap (Binance + OKX + Delta
  books) behind the bars + depth profile; status bar shows each exchange's book feed (hover =
  error); today's recorded trades are **saved to disk every minute** (`data/trades/`) and reload
  on restart; the REST backfill now fills **every hole** in today (restarts, outages), not only
  the morning. Sandbox: Binance REST / spot WS / depth refused (451), OKX + Delta live.

- 2026-11-29 · **Order Flow made beginner-friendly** (owner: "not user friendly"): **Simple / Pro**
  switch (Simple = yesterday's value area, 4/4 setups, "What's happening now", latest level test,
  record; Pro = everything), **🎓 Learn** (replays a real past test step by step: Context →
  Arrival → Reaction → Invalidation → outcome, as known then), picture guide in **? How to use**,
  always-visible legend + hover tips on lines / letters / 4/4 tags, Confirm tab shows 4/4 only by
  default. **Gap fill:** hours with no ticks yet show 1m candles (Binance klines with exact taker
  delta, else OKX price + volume), hatched and labelled "candles only, no footprint"; display only.
  Meanwhile the engine downloads the real ticks for those hours (`fapi/v1/aggTrades`, 1 call/s,
  progress shown) into today's recorder. Tip in the UI: run the engine 24/7 and there are no gaps.
  ⚠️ Live Binance REST not verified in the sandbox (HTTP 451); tested with a fake source.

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
