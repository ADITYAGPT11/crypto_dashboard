# Project status

_Last verified: 2026-11-29 · branch `claude/compassionate-clarke-wb79mn` · rule set r13_

## Phase

**Simplified (2026-11-29, owner).** Two pages: **Dashboard** (market table) and **Chart**
(one pattern at a time). The **GreenMTM engine** (`backend/src/greenmtm/`, Python) owns every
rule: patterns, zones, order blocks, the six-item checklist ("4/6"). No trade plan, no win-rate
statistics, no execution.

## Next up (details in `ROADMAP.md`)

1. Owner: try the new symbol search and the one-pattern chart on live data.
2. Owner: run `npm start` where Binance is reachable; check the heatmap recorder goes live.
3. Measure the double-confirmation rule (backtest + Wilson range) before calling it an edge.
4. Verify Delta funding-rate units.

## Health (2026-11-29)

| Check               | State                                                                            |
| ------------------- | -------------------------------------------------------------------------------- |
| `npm run check`     | ✅                                                                               |
| `npm test`          | ✅ 224 tests, 27 files                                                           |
| `npm run build`     | ✅                                                                               |
| `npm run api:check` | ✅ 194 tests                                                                     |
| App in Chromium     | ✅ Dashboard, Chart, search at 1440 px and 400 px (no sideways scroll)           |
| Double-confirm      | ✅ `confirm.py` ran against the local engine (BTC 4h, ETH 1d)                    |
| Graphify            | ✅ `npm run graph` builds `graphify-out/graph.json`; hooks in `.claude/settings` |

## What exists

- **Dashboard** (`/`): your coins (watchlist, saved per browser) × Binance / Delta / OKX, spot
  and perp rows, live price, 24 h change, funding. **+ Add coin** opens the symbol search. Click a
  coin for its chart.
- **Chart** (`/chart/:symbol`): TradingView-style chart (timeframes, chart types, indicators,
  drawings, live candle), demand/supply zones, order blocks, FVG, volume profile, liquidity
  heatmap. **Exactly one pattern is drawn**: the selected row, by default the newest. "Last 10
  patterns" list under the chart, one pattern per row, each with its six checks.
- **Symbol search** (chart toolbar button, or just start typing on the chart): ranks exact
  ticker → prefix → coin name → contains; understands `btc`, `BTCUSDT.P`, `btc/usdt`,
  `okx:sol`, `bitcoin`; filters by exchange (Binance / OKX / Delta) and market (Perp / Spot);
  shows where each coin trades; arrow keys + Enter; recent picks remembered. Chart candles are
  Binance perpetual whatever the pick.
- **Engine API**: `/api/v1/{health,patterns,candles,analysis,scanner,depth}` on :8000.
- **Claude Code skills** (`.claude/skills/`): `visual-brief` (replies: visual + ≤ 5 bullets),
  `double-confirm` (crypto: pattern 4+/6, then a later close beyond the signal candle on 1.5×
  volume), `trader-scanner` + `trader-entry` (vendored, US stocks only).

## Known issues

1. **Binance REST and spot WebSocket refuse the dev sandbox** (HTTP 451, Binance's geo rule).
   In the sandbox: candles from the archive (up to a day behind), search lists only OKX + Delta,
   Binance spot prices show "–". Not an issue where Binance is reachable.
2. **The checklist and the double confirmation are not measured**: observations, not
   probabilities.
3. Order-book heatmap adds Binance + OKX + Delta within ±2% of mid; Delta is USD-quoted.
4. Delta funding-rate units unverified.
5. The engine's `/scanner` endpoint has no UI any more (kept for the skill and later use).

## History

- 2026-11-29 · **Simplified** (owner): engine renamed `tcs` → `greenmtm` (package, CLI, env vars
  `GREENMTM_*`, DB `data/greenmtm.sqlite3`; old local DB is not migrated, candles re-download);
  logo removed; Risk, Alerts, Markets, Tech overview, About pages removed, with the Node
  Telegram prototype, alerts, arbitrage, market overview and scanner UI; Dashboard = market
  table; chart draws one pattern, rows no longer merge; smart symbol search; Graphify,
  `visual-brief`, `double-confirm` and two day-trader skills added.
- 2026-11-26 · Pattern rules r13 (rectangle, channels, triple bottom, pennant, cup with handle,
  liquidity sweep).
- 2026-11-22 · Trade plan and win-rate statistics removed (owner); checklist "4/6" only.
- Older: see `git log`.
