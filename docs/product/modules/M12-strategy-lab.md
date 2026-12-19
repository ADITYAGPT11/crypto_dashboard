# M12 · Strategy Lab (rule-based strategies as data)

**Status:** ✅ built 2026-12-19 (`lab-1`). **Page:** `/lab` (top nav "Strategy Lab").
**Engine:** `backend/src/greenmtm/strategy/` on M11's simulator (`optimize/`).
**Source:** artifact "From EMA-Cross Optimizer to a Reusable Rule-Based Strategy Engine".

Goal: test **any** rule-based strategy the way M11 tests the EMA cross, and say honestly whether
the best result is more than the luck of many tries. Backtests only; no orders.

```mermaid
flowchart LR
  B["Rule builder<br/>rows or JSON"] -->|POST /lab/count| C["Search-cost meter<br/>tests · tries · luck line"]
  B -->|POST /lab/experiments| R["StrategyRunner<br/>queue · pool · resume"]
  R --> E["StrategyLab<br/>features → setups → exits"] --> P["M11 simulate + metrics"]
  P --> S[("lab_results · lab_curves")] & L[("lab_ledger<br/>append-only")]
  S --> Q["Robustness suite<br/>DSR · PBO · SPA · WF · plateau · 2× costs"] --> V["Verdicts"]
  R -. SSE progress .-> UI["LabPage"]
  V --> UI
```

## Spec (`strategy/spec.py`)

| Part        | What it holds                                                                                        |
| ----------- | ---------------------------------------------------------------------------------------------------- |
| params      | `values` (numbers, text, pairs like `[9, 21]`, `null`) or `range`; used as `$name` / `$name[k]`      |
| constraints | `ema[0] < ema[1]` style, parsed safely (no eval); invalid combinations are skipped and counted       |
| features    | `{type, args, on}`: 12 types; `on` = higher timeframe, read only once its candle has closed          |
| entry       | `trigger` → `confirm` within `window` bars → `cancel` first; `level` = `cross`, a feature or a price |
| exits       | stop `ref` / `atr` / `trail` / `none` (× ATR), `target_r`, `invalidation`, `time_bars`, `exit_when`  |
| sides       | long rule; short = the same rule on the mirrored market (prices negated, high ↔ low)                 |

Conditions: `gt gte lt lte crosses_above crosses_below`, `rising` / `falling` over n bars,
`all` / `any` / `not`. Entry at the next open; a stop and a target in one candle → stop first;
gaps fill at the open. Identical tests (e.g. a `ref` stop with different ATR multipliers) run once.

## Templates (`strategy/templates.py`)

| Id                    | Rule                                                                    | Grid  |
| --------------------- | ----------------------------------------------------------------------- | ----- |
| `ema_cross_angle`     | M11's EMA cross + angle, same 8 axes (golden master: identical results) | 4,608 |
| `donchian_breakout`   | close crosses the prior N-bar high; ATR stop / trail; R target          | 48    |
| `rsi_reversion`       | RSI crosses up from oversold; exit at an RSI level or after n bars      | 72    |
| `bollinger_reversion` | close back inside the lower band; exit at the middle band               | small |
| `regime_trend`        | EMA trend entry only when relative volume ranks high                    | small |
| `mtf_trend`           | EMA cross on the chart timeframe, only above the daily EMA (`on: "1d"`) | small |

## Robustness suite (`strategy/robustness.py`, runs by itself after the grid)

| Test             | Question it answers                                                     | Pass                             |
| ---------------- | ----------------------------------------------------------------------- | -------------------------------- |
| Luck line (DSR)  | Is the best Sharpe above what this many tries reach with no edge?       | DSR ≥ 95% (ledger N)             |
| Overfitting      | PBO via CSCV (16 blocks): does the in-sample winner hold out of sample? | PBO < 20% (warn < 50%)           |
| Beats cash / B&H | Hansen SPA, stationary bootstrap, counting the whole search             | p < 0.05 vs both                 |
| Walk-forward     | M11's matrix on the kept daily curves (fitness Sharpe)                  | ≥ half the cells pass            |
| Plateau          | best vs its neighbours' median; grid-edge warning                       | gap ≤ 0.5 Sharpe, not on an edge |
| Doubled costs    | the best test with fees + slippage × 2                                  | net and Sharpe > 0               |
| Sample, coins    | trades of the best test; survivorship note (coins picked today)         | ≥ 100 (warn ≥ 30)                |

DSR is shown for N = this run, N = the ledger (every try on the question, ever) and effective N
(ρ̄ + (1 − ρ̄) M from mean pairwise correlation). "Edge" needs luck, PBO, SPA and walk-forward to
pass together. The meter shows the luck-line Sharpe **before** a run.

## Trial ledger (`strategy/ledger.py`)

`lab_ledger` (question, trial, data fingerprint) is append-only (SQLite triggers refuse UPDATE /
DELETE) and survives deleting an experiment. The same test on the same data counts once.

## API (`/api/v1/lab`)

`GET /lab` (templates, feature types, experiments, ledger questions) · `POST /lab/count` ·
`POST /lab/experiments` · `GET …/{id}` · `GET …/{id}/events` (SSE `progress` / `done`) ·
`GET …/{id}/results?sort=` · `GET …/{id}/slice?x=&y=&metric=&agg=` · `GET …/{id}/robustness` ·
`GET …/{id}/config/{i}` (full re-run, 2× costs, Monte Carlo) · `GET …/{id}/export` ·
`POST …/{id}/{pause|resume|cancel|rerun}` · `DELETE …/{id}` (ledger kept).

## Acceptance

- [x] `ema_cross_angle` = M11 on all 4,608 configurations (`tests/test_strategy.py`, runner bench)
- [x] No look-ahead: truncating candles never changes an earlier setup (every template); MTF
      features read only closed higher candles
- [x] Short side equals the long rule on the mirrored market
- [x] PBO high on noise / low with a planted winner; SPA rejects noise, finds a planted winner
- [x] Ledger append-only and de-duplicated; random search adds no repeat tries
- [x] Runner end to end (grid → ledger → robustness) and every route, SSE included
- [x] Speed: 4,608 configs in 5.8 s incl. daily curves vs M11 4.9 s (synthetic, 4 workers)
- [ ] Owner: decide which spec, if any, earns a forward log
