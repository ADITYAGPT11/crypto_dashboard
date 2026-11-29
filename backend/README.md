# GreenMTM analysis service (Python)

One rule set for pattern detection, demand/supply zones, order blocks and the setup checklist.
The chart and the scanner call it on recent candles: see `src/greenmtm/analysis/engine.py`.

```bash
uv sync                   # Python 3.12 + locked deps (TA-Lib ships as a wheel)
uv run greenmtm serve          # API on :8000 (npm run api from the root)
uv run greenmtm backfill       # download history into data/greenmtm.sqlite3
uv run pytest             # tests; plus ruff format/check and pyright (npm run api:check)
```

Settings (environment, no secrets): `GREENMTM_DB` (SQLite path, default `data/greenmtm.sqlite3`),
`GREENMTM_HISTORY_DAYS` (what `greenmtm backfill` downloads, default 730), `GREENMTM_UNIVERSE` (comma list,
default the 10 research coins), `GREENMTM_HOST`, `GREENMTM_PORT`.

Data: Binance USDⓈ-M public REST for the recent tail and Binance's public archive
(`data.binance.vision`) for bulk history. Both free, no key. Where REST is geo-blocked the data
ends at the last archived day and every response says how many candles it is behind.

Pattern rules and their sources: `docs/product/patterns.md`. Changing a rule means bumping
`RULESET_VERSION` in `src/greenmtm/analysis/catalog.py` and regenerating the golden snapshot
(`uv run python -m tests.test_golden`).
