# Roadmap

One tool, built in small measured steps. Each phase ends with something **measurable**.
Older plans (QuestDB, monorepo, M1–M9 specs, mind map) were dropped on 2026-12-03: see git
history and `DECISIONS.md`.

```mermaid
flowchart LR
  P1["Phase 1 ✅<br/>chart · patterns · order flow · options"] --> P2["Phase 2 ✅<br/>one tool: Setup Desk<br/>+ verification"]
  P2 --> P3["Phase 3 ✅<br/>measure for real<br/>pooled · out-of-sample · costs"]
  P3 --> P4["Phase 4 🚧<br/>forward record<br/>+ alerts"]
  P4 --> P5["Phase 5<br/>risk + confirmations"]
```

## Phase 1 · The pieces ✅ (2026-10 → 2026-12-02)

Dashboard (market table, scanner, overview), Chart (TradingView-style, one pattern at a time,
symbol search), GreenMTM engine (patterns, zones, order blocks, six-item checklist), Order Flow
(footprint, CVD, heatmap, OI, liquidations, 5 venues, 4/4 model with its record), options walls
with their record. Details: `STATUS.md`.

## Phase 2 · One advanced tool ✅ (2026-12-03; two items left)

Goal: everything about a setup in one place, and every claim on screen **verified**.

- [x] Engine owns the double confirmation (`analysis/follow_through.py`, r17); the skill reads it
- [x] Engine measures every pattern it shows (`analysis/verify.py`, r17): 1 ATR its way first vs
      against, per pattern, per score, 4+ checks, double confirmed, against every candle
- [x] 🧭 **Setup Desk** on the Chart: setup + double confirmation, "verified on this chart" table,
      levels, multi-venue flow, options walls, data check (source + freshness of every number)
- [x] Pattern rows and the scanner show 2× (double) and ✓ / ✗ (what happened afterwards)
- [ ] Desk on phones (today the right column hides under 1000 px)
- [ ] Desk reads from the Order Flow page too (same column there)

**Exit:** the owner can open one coin and see setup, evidence, context and data health without
switching pages.

## Phase 3 · Measure for real ✅ (2026-12-03)

- [x] Pooled record: the same verification over the 10 research coins × 2 years (background job)
- [x] Out-of-sample split (year 1 / year 2) and a multiple-testing correction (FDR) on verdicts
- [x] Costs: fees + slippage in the break-even line
- [x] Research harness in `backend/src/greenmtm/research/` (re-run any study with one command)

**Exit:** each verdict on the Desk names its sample, its split and its after-cost break-even. ✅
First result: **0 groups pass** FDR on 4h, 1d, 1h, 15m over 10 coins × 2 years. Nothing to promote
to Phase 4 yet; next is the owner's call (new rules to test, or forward-log anyway).

## Phase 4 · Forward record + alerts (current: built 2026-12-03, now it needs time)

- [x] Log every double confirmation as it happens (never edited), compare with the backtest band
      (`forward/`, Desk "Forward log", `greenmtm forward`)
- [x] Server-side alerts (Telegram) for double confirmations, with the record attached (off until
      the owner sets a bot token in `.env`)
- [x] Package the engine for 24/7 (`docker compose up -d`)
- [ ] Owner: run it on an always-on machine where Binance REST is reachable; set up Telegram

**Exit:** ≥ 30 forward cases per promoted setup, inside the backtest's 95% band. No setup is
promoted (Phase 3 found none), so the log watches every double confirmation. At the backtest's
rate (10 coins) n 30 takes about 1 day on 15m, 4 days on 1h, 3 weeks on 4h, 5 months on 1d.

## M11 · Strategy optimizer ✅ (2026-12-16, alongside Phase 4)

- [x] EMA-cross rule, exhaustive grid, multi-coin portfolio with limits and costs, robustness,
      3D explorer, heatmaps, experiment history (`docs/product/modules/M11-optimizer.md`)
- [ ] Owner: run on 2+ years; pick a robust region (or none) for a forward log
- [x] Walk-forward matrix and Monte Carlo tests (2026-12-18)
- [ ] Liquidation in the sim

## M12 · Strategy Lab ✅ (2026-12-19, alongside Phase 4)

- [x] Strategies as specs on M11's simulator, 12 features, 6 templates, grid / random search,
      trial ledger, robustness suite + verdicts, SSE progress, rule builder
      (`docs/product/modules/M12-strategy-lab.md`)
- [ ] Owner: run the templates on 2+ years; only a spec that passes every verdict earns a forward log
- [ ] Optuna (TPE) search behind the same ledger (counts every trial it asks for)
- [ ] Rotation / selector stage (rank coins each period, hold the top k) and pairs

## Phase 5 · Risk + confirmations

- [ ] Position sizing, exposure and loss limits (veto any setup)
- [ ] Confirmation card only for setups whose after-cost range is above break-even out of sample

**Exit:** confirmations live; calibration within ± 5%.

## Parking lot (ideas, not scheduled)

- Options: gamma-weighted walls (GEX), max pain, Binance options, a Read in the Reads tab.
- Owner decision (rule change): skip setups whose reward / risk is under 0.5.
- Order-book features for research (full depth needs snapshot + diff sync).
- Estimated liquidation map; absorption / stop-run / iceberg as measured context.
- Top news panel (needs a source: backend RSS or a free key, owner to approve).
- Browser push notifications and quiet hours.
- ML as a _filter_ on rule-based signals, never a black box.
- Auto-execution, only after Phase 4/5 evidence justifies it.
- Verify Delta funding-rate units against the docs.
- Strategy Lab: pyramiding and partial exits; CPCV (combinatorial purged CV) beside PBO; a
  point-in-time coin universe (delisted coins) to remove survivorship; MTF features on 1d+ base.
