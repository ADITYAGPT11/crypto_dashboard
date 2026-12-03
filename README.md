# GreenMTM

Building an intelligent, research-driven trading system that generates **high-confidence trade
confirmations** from deep research, historical backtesting, forward testing, mathematical edge,
statistical probability, technical analysis, news impact and risk management.

**Current stage (Phase 2):** one analysis tool over public exchange APIs. The **Chart** draws one
pattern at a time with the **🧭 Setup Desk** beside it: the pattern's six-item checklist, its
double confirmation, how such setups did on this chart (n, Wilson 95% range, against every
candle), levels, flow from five venues, options walls and a data check. Plus a **Dashboard**
(market table, scanner) and an ATAS-style **Order Flow** page. The **GreenMTM engine** (Python,
`backend/`) owns every rule. Analysis only; no trade execution. See [`docs/context/STATUS.md`](docs/context/STATUS.md).

## Quick start

Requires Node 22.5+ and [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 itself).

```bash
npm ci
npm start          # web app + GreenMTM engine → http://localhost:3000
```

Ctrl+C stops everything.

| Script              | What it does                                      |
| ------------------- | ------------------------------------------------- |
| `npm start`         | Web app + GreenMTM engine in one terminal         |
| `npm run dev`       | Vite+ dev server on <http://localhost:3000>       |
| `npm test`          | Unit tests (Vitest)                               |
| `npm run check`     | Format + lint + type-check                        |
| `npm run build`     | Type-check + production build into `dist/`        |
| `npm run preview`   | Serve the production build                        |
| `npm run api`       | GreenMTM engine (FastAPI) on port 8000            |
| `npm run graph`     | Rebuild the Graphify code graph (`graphify-out/`) |
| `npm run api:check` | Python format, lint, strict types and tests       |

No API keys or `.env` are needed for the dashboard; only public exchange endpoints are used.

### Run the engine 24/7 (forward log, alerts, walls, flow)

```bash
cp .env.example .env        # optional: Telegram bot token + chat id for alerts
docker compose up -d        # engine on 127.0.0.1:8000, restarts by itself
npm run dev                 # the page, whenever you want it (not npm start: one engine only)
docker compose exec engine greenmtm forward --test-alert   # check Telegram
```

Telegram: create a bot with @BotFather (token), message it once, then read your chat id from
`https://api.telegram.org/bot<token>/getUpdates`. Both stay in `.env`, never in git.

## Project context

- [`CLAUDE.md`](CLAUDE.md): entry point for AI-assisted work (guardrails, conventions, commands)
- [`docs/context/STATUS.md`](docs/context/STATUS.md): what works, what's broken, what's next
- [`docs/context/PROJECT_MAP.md`](docs/context/PROJECT_MAP.md): today's code: data flow, files, events
- [`docs/context/ARCHITECTURE.md`](docs/context/ARCHITECTURE.md): what runs today and when to grow it
- [`docs/product/README.md`](docs/product/README.md): product principles and modules
- [`docs/product/patterns.md`](docs/product/patterns.md): every pattern, zone and order-block rule and its source
- [`docs/context/ROADMAP.md`](docs/context/ROADMAP.md): phases from dashboard to confirmations
- [`docs/context/DECISIONS.md`](docs/context/DECISIONS.md): why things are the way they are
- [`docs/context/TOOLING.md`](docs/context/TOOLING.md): AI tools, reuse audit, alternatives considered

## Attribution

- Candlestick charts are built with [Lightweight Charts™](https://www.tradingview.com/lightweight-charts/)
  (Apache-2.0), Copyright (c) TradingView, Inc. In line with its licence, the TradingView
  attribution logo is displayed on every chart.
- Exchange data: Binance, OKX and Delta Exchange India public APIs.
