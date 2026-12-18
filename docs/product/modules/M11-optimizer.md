# M11 · Strategy optimizer + 3D heatmap

**Status:** ✅ built 2026-12-16 (`ema-cross-1`). **Page:** `/optimize` (top nav "Optimizer").
**Engine:** `backend/src/greenmtm/optimize/` + rule in `analysis/ema_cross.py`.

Goal: find **stable regions** of an EMA-cross strategy's parameters, not the single best cell.
Every number is an in-sample backtest observation, shown with its sample size and a luck check.

```mermaid
flowchart LR
  F["Setup form<br/>5 dimensions · account · coins · dates"] -->|POST /optimize/experiments| R["Runner<br/>thread + process pool"]
  R --> D["Dataset<br/>archive candles + funding"] --> L["Lab per worker<br/>cached EMA/ATR/angle/crosses/exits"]
  L --> P["Portfolio sim<br/>$1,000 · limits · costs · funding"] --> M["Metrics<br/>IS / OOS · regimes"]
  M --> S[("opt_results")] --> A["Robustness<br/>neighbours · sensitivity · DSR"]
  A --> UI["Explorer<br/>3D · heatmap · rankings · config detail"]
```

## Strategy (`analysis/ema_cross.py`)

| Step    | Long (short is the mirror: prices negated)                                                                                                                              |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Cross   | fast EMA closes above slow; **ref** = the interpolated price where they crossed                                                                                         |
| Angle   | `atan((ema[i] − ema[i−lb]) / (lb × ATR[i]))` in degrees: 1 ATR per candle = 45°, so it means the same on every coin and timeframe                                       |
| Confirm | angle ≥ threshold on a close within the cross candle + 10 candles; **cancel** first if the EMAs cross back or a close is below ref                                      |
| Entry   | next candle's open (+ slippage)                                                                                                                                         |
| Exit    | close below ref → next open (always on); plus target at R:R × risk, ATR stop (mult × ATR), or ATR trail (chandelier: highest high since entry − mult × ATR, never down) |
| Risk    | ref stop: entry − ref (min 0.1 ATR); ATR stops: mult × ATR at entry                                                                                                     |

Same candle: stop before target (conservative). Gaps fill at the open. No look-ahead (test:
truncating the series never changes an earlier trade).

## Dimensions (8 axes from the brief's 5; exhaustive grid, max 200,000)

| Brief dimension | Axes                                                             | Default                          |
| --------------- | ---------------------------------------------------------------- | -------------------------------- |
| EMA pairs       | `ema`                                                            | 9/21, 12/26, 20/50, 50/200       |
| Timeframe       | `tf` (5m, 15m, 30m*, 1h, 2h*, 4h, 1d; * resampled from 15m / 1h) | 15m, 30m, 1h, 4h                 |
| EMA angle       | `angle` (°), `angle_lb` (candles)                                | 15, 25, 35, 45 · 3, 5            |
| Risk/Reward     | `rr` (incl. "none" = no target)                                  | 1.5, 2, 3, none                  |
| ATR config      | `atr` (period), `mult`, `stop` (ref / atr / trail)               | 14 · 1.5, 2, 3 · ref, atr, trail |

Default 4,608 combinations, 3,584 distinct (with stop = ref the multiplier does nothing, so those
cells share one test). The form shows both counts before running.

## Account (`optimize/portfolio.py`)

$1,000, risk 1% per trade (or fixed fraction / fixed notional), max 5 positions, one per coin,
max exposure 300% of equity, max open risk 5%, leverage 5× (margin = notional / leverage),
compounding on, fees 0.05% and slippage 0.02% per side, Binance historical funding (archive).
A signal that breaks a limit is shrunk to fit, else skipped (reason counted). Liquidation is not
modelled.

## Robustness (`optimize/robustness.py`)

Neighbours = configs one step away on any axis. Per config: profitable-neighbour %, mean /
median / dispersion of neighbour returns, worst neighbour drawdown, per-axis sensitivity,
profitable regimes (bull / bear / range by 30-day change ±10%), IS vs OOS (last 30%).
**Robust score** 0–100 = 30 neighbours + 20 OOS + 15 stability + 15 regimes + 10 itself + 10
sample, × min(1, trades / 30). **Deflated Sharpe** (Bailey & López de Prado) over all distinct
tests: the chance the Sharpe beats the best of that many lucky tries.

## Walk-forward matrix (`optimize/walkforward.py`, owner 2026-12-18)

Rolling windows: OOS = N / (runs + (1 − p) / p) days, IS = N − runs × OOS; each run picks the top
config on IS (fitness Sharpe, net or **plateau** = median Sharpe of itself + neighbours; ≥ 20 IS
trades) and trades it on the next OOS window; OOS parts are stitched. Matrix: runs 5 / 10 / 15 / 20
× OOS 10 / 20 / 30 / 40%. A cell **passes** when stitched OOS net > 0, walk-forward efficiency
(OOS annual pace ÷ mean IS pace) ≥ 50% and ≥ 50% of runs profitable. Works on each distinct
config's daily equity over the whole window (`opt_curves`, computed once, ~1 min for 2,688
configs × 7 years), so an OOS part includes positions opened just before it (approximation; the
choice only uses earlier data). Baseline per cell: median qualifying config on the same OOS.

## Monte Carlo (`optimize/montecarlo.py`, owner 2026-12-18)

Per config, 1,000 seeded simulations of its trades (return on equity at entry, compounded in
sequence: overlap ignored, labelled approximation): shuffle order, bootstrap resample, skip 10%,
double fees + slippage, all combined. Shows p5 / p25 / p50 / p75 / p95 of net and max drawdown,
P(loss), P(DD ≥ 50%) and the bootstrap equity fan by trade number.

## Acceptance (met 2026-12-16)

- [x] Combination count before running; pause / resume / cancel / re-run / delete; progress.
- [x] Survives an engine restart (resumes "running" experiments; data fingerprint must match).
- [x] Reproducible: same spec + same data → identical results (test).
- [x] 3D explorer (drag, wheel, hover, click, neighbours, axis switch, layers, colour = metric).
- [x] Cube of every configuration (owner 2026-12-18): one small cube per config, each side of the
      big cube carries nested parameters (outer → inner, gaps between groups); peel any side,
      hide below, only selected + neighbours, reassign sides.
- [x] 2D heatmap of any two axes, others fixed / best / median; 8 metrics + robust score.
- [x] Config detail: equity + drawdown, margin, positions, neighbours, sensitivity, IS / OOS,
      regimes, long / short, coins, months, exits, skipped signals, trades.
- [x] CSV / JSON export of results and the spec.
- [x] Walk-forward matrix (owner 2026-12-18): fitness choice, pass rule, stitched OOS equity,
      chosen config per run (click to open), typical-config baseline.
- [x] Monte Carlo per config (owner 2026-12-18): 5 tests, percentiles, loss / ruin odds, fan.

## Longest run (2020-01-01 → 2026-12-17, 1h / 4h / 1d, default grid)

Asked for 10 years; Binance's perp archive starts **2020-01** (SOL / AVAX 2020-09, DOGE 2020-07),
so the engine cuts a longer window to the first candle (`OptData.first_day`). 3,456 configs
(2,688 distinct) in 19 s after a ~12 min download. 26–31% of configs are profitable, 19–27% out of
sample; many 4h / 1d cells barely trade (steep angles are rare). Top net: EMA 20/50 · 1h · 15° ·
lb 5 · 3R · 3× ATR stop: +924% (CAGR 40%), DD 35%, PF 1.28, n 898, OOS +59%. Steadiest region:
EMA 12/26 · 4h · 15° · lb 5 · 2R · ATR stop: +208–281%, DD 21–26%, every neighbour profitable,
OOS +33–47%. **Luck bar: Sharpe 1.77; best 1.35, deflated Sharpe ≤ 17%** (needs ≥ 95%): still no
measured edge. Same period, equal-weight buy-and-hold of the 10 coins: about ×7 (deeper drawdowns).

**Walk-forward on it** (re-run `b90c5460c336`): choosing by Sharpe 0 / 16 cells pass, by net
return 0 / 16 (huge OOS drawdowns), by plateau 2 / 16 (5 runs · 20%: +94%; 10 runs · 10%: +98%,
DD 25%, while the typical config made +3.8% on the same OOS). Picking on the past does not hold
up consistently: no robust edge. **Monte Carlo** of EMA 12/26 · 4h · 15° · lb 5 · 2R · 3× ATR stop
(670 trades): bootstrap net p5 / p50 / p95 +83 / +225 / +547%, DD p95 28%; combined worst case
p5 +40%, P(loss) 0.5%, P(DD ≥ 50%) 0%. Ranges of past trades, not a forecast.

## First run (10 coins, 2025-12-16 → 2026-12-16, default grid, 24 s)

15m and 30m lose heavily after costs. Best robust region: EMA 12/26 · 4h · 15° · lb 5 · 2–3R ·
ATR stop (e.g. +73.5%, DD 22.5%, PF 1.82, n 121, OOS +42.5%, robust 97). **Deflated Sharpe ≈ 0%
everywhere**: with 3,584 tries a Sharpe of ~7 could be luck, so nothing here is a measured edge
(the DSR is conservative because neighbouring tests are correlated). Needs 2+ years and a
forward test before any claim.
