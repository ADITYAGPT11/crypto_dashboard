# Product overview

## What we're building

A **trade confirmation system**: it watches crypto markets, and only when a setup with a
_proven, measured edge_ appears does it issue a confirmation. Each confirmation carries the
entry, stop, target, size, and the evidence behind it: backtest stats, forward-test record,
news check and risk check.

It is **not** a signal-spam bot. Silence is the default output. A confirmation must be earned.

## Product principles

1. **Evidence over opinion.** No strategy goes live without a backtest report _and_ a forward-test
   record that agrees with it.
2. **Costs are real.** Fees, slippage, funding and spread are in every number we show.
3. **Calibrated confidence.** "80 % confidence" must mean ~80 % of such calls historically
   worked, measured on out-of-sample data, never on in-sample fit.
4. **Risk first.** Risk management can veto any signal; nothing can override the risk module.
5. **Explainable.** Every confirmation shows _why_, in plain language, with links to the data.
6. **Human in the loop.** The system confirms; the trader executes (auto-execution is out of
   scope until Phase 4 results justify it).

## The tool today: one chart, one desk

```mermaid
flowchart LR
  D["Dashboard<br/>table · scanner (2×)"] -- "click a coin" --> C["Chart<br/>one pattern drawn"]
  C --> K["🧭 Setup Desk<br/>setup · double confirm · verified record<br/>levels · flow · options · data check"]
  C --> F["⚡ Flow panel"] -- "↗" --> O["Order Flow page<br/>footprint · CVD · heatmap · OI · walls"]
```

## Modules

| #   | Module                    | Status                                             | Where                                                      |
| --- | ------------------------- | -------------------------------------------------- | ---------------------------------------------------------- |
| 1   | Market data               | ✅ 5 venues, candles, ticks, books, options OI     | engine `marketdata/ feeds/ depth/ options/`                |
| 2   | Patterns + checklist      | ✅ r17                                             | engine `analysis/`, `patterns.md`                          |
| 3   | Verification              | 🚧 per chart ✅; pooled, out-of-sample, costs next | engine `analysis/verify.py`                                |
| 4   | Order flow & volume (M10) | ✅                                                 | [modules/M10-order-flow.md](modules/M10-order-flow.md)     |
| 5   | Forward record + alerts   | ⬜                                                 | `ROADMAP.md` Phase 4                                       |
| 6   | Risk + confirmations      | ⬜                                                 | `ROADMAP.md` Phase 5                                       |
| 7   | Strategy optimizer (M11)  | ✅ ema-cross-1                                     | [modules/M11-optimizer.md](modules/M11-optimizer.md)       |
| 8   | Strategy Lab (M12)        | ✅ lab-1                                           | [modules/M12-strategy-lab.md](modules/M12-strategy-lab.md) |

Delivery order: [`../context/ROADMAP.md`](../context/ROADMAP.md).

## Glossary

- **Edge**: positive expectancy after costs, i.e. `win% × avg win − loss% × avg loss − costs > 0`.
- **Expectancy (R)**: average result per trade in units of initial risk (1R = entry→stop distance).
- **Out-of-sample (OOS)**: data the strategy was never tuned on.
- **Walk-forward**: repeatedly tune on window _t_, test on _t+1_, roll forward.
- **Funding rate**: periodic payment between perp longs and shorts; positive means longs pay.
- **Basis**: futures price − spot price.
