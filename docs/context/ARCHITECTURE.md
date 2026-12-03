# Architecture

What runs today and the rule for growing it. File-level detail: `PROJECT_MAP.md`. Why each
choice: `DECISIONS.md`.

Guiding rule: **fewest moving parts**. Add infrastructure only when a measured need appears.

## System at a glance

```mermaid
flowchart LR
  EX["Exchanges (public)<br/>Binance · OKX · Bybit · Coinbase · Delta · Deribit"]
  subgraph ENGINE["GreenMTM engine · Python 3.12 · one FastAPI process :8000"]
    MD["marketdata/ · orderflow/<br/>candles, ticks"]
    FEEDS["feeds/ · depth/ · options/<br/>24/7 collectors"]
    AN["analysis/<br/>every rule + verification"]
    DB[("SQLite (WAL)<br/>data/greenmtm.sqlite3")]
    API["api/ REST + WebSocket"]
  end
  subgraph WEB["Browser · React 19 + Vite+ :3000"]
    PAGES["Dashboard · Chart + 🧭 Desk · Order Flow"]
    WS["exchange sockets<br/>(live prices only)"]
  end
  EX --> MD --> DB
  EX --> FEEDS --> DB
  DB --> AN --> API --> PAGES
  FEEDS -- push --> API
  EX --> WS --> PAGES
```

- **One engine process** owns every rule (`analysis/`), every collector and the store. Rules are
  pure functions on column arrays (`common/series.py`), versioned by `RULESET_VERSION`, tested
  for no look-ahead, scale invariance, determinism and mirror symmetry.
- **The browser** draws and words results; it never re-implements a detector. It keeps its own
  exchange sockets only for live prices and the market table.
- **Types** flow one way: Pydantic `api/schemas.py` → `npm run api:types` → `src/api/schema.ts`.

## Stack

| Layer   | Choice                                                                        |
| ------- | ----------------------------------------------------------------------------- |
| Web     | React 19, TypeScript strict, Vite+ (`vp`), SCSS modules, lightweight-charts 5 |
| Engine  | Python 3.12, uv, FastAPI, numpy, TA-Lib, httpx, websockets                    |
| Store   | SQLite (WAL) + `.npz` tick cache in `data/`                                   |
| Quality | Vitest, oxlint, oxfmt · ruff, pyright strict, pytest · GitHub Actions CI      |

## Grow only when measured

| Symptom                                       | Step                                      |
| --------------------------------------------- | ----------------------------------------- |
| SQLite write contention or > ~50 GB of data   | QuestDB (or ClickHouse for ticks)         |
| One collector blocks the API                  | Split collectors into their own process   |
| Engine must run 24/7 unattended               | Small VPS + Docker Compose (engine + web) |
| Many API screens with request state           | TanStack Query in the web app             |
| Latency proven to cost money in forward tests | Rewrite that hot path                     |
