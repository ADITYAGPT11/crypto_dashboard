# GreenMTM analysis service (Python)

One rule set for pattern detection, demand/supply zones, order blocks and the setup checklist.
The chart and the scanner call it on recent candles: see `src/greenmtm/analysis/engine.py`.

```bash
uv sync                   # Python 3.12 + locked deps (TA-Lib ships as a wheel)
uv run greenmtm serve          # API on :8000 (npm run api from the root)
uv run greenmtm backfill       # download history into data/greenmtm.sqlite3
uv run greenmtm research       # pooled study (10 coins × 2 years, year 1 / year 2, FDR, costs)
uv run greenmtm forward        # the forward log (--check: one pass now; --test-alert: Telegram)
uv run pytest             # tests; plus ruff format/check and pyright (npm run api:check)
```

Settings (environment): `GREENMTM_DB` (SQLite path, default `data/greenmtm.sqlite3`),
`GREENMTM_HISTORY_DAYS` (what `greenmtm backfill` downloads, default 730), `GREENMTM_UNIVERSE` (comma list,
default the 10 research coins), `GREENMTM_HOST`, `GREENMTM_PORT`, `GREENMTM_RESEARCH` /
`GREENMTM_RESEARCH_DAYS` (pooled study job), `GREENMTM_FORWARD` / `GREENMTM_FORWARD_TFS` (forward
log), `GREENMTM_PAPER` (the $1,000 paper test of the 4h trend rule; `0` = off). The one secret: `GREENMTM_TELEGRAM_TOKEN` + `GREENMTM_TELEGRAM_CHAT` (alerts; environment
only, never logged). 24/7: `Dockerfile` + `docker-compose.yml` at the repo root.

Data: Binance USDⓈ-M public REST for the recent tail and Binance's public archive
(`data.binance.vision`) for bulk history. Both free, no key. Where REST is geo-blocked the data
ends at the last archived day and every response says how many candles it is behind.

Pattern rules and their sources: `docs/product/patterns.md`. Changing a rule means bumping
`RULESET_VERSION` in `src/greenmtm/analysis/catalog.py` and regenerating the golden snapshot
(`uv run python -m tests.test_golden`).
