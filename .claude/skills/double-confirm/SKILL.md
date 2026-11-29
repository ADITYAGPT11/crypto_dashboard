---
name: double-confirm
description: >-
  Double confirmation for a crypto setup from the local GreenMTM engine: (1) a pattern with 4+
  of 6 checks, (2) a later candle CLOSES beyond the signal candle on 1.5x volume. Use when the
  user says "double confirmation", "is BTC confirmed", "confirm this setup", "check ETH 1h",
  or asks whether a GreenMTM pattern has follow-through.
argument-hint: "[SYMBOL] [--tf 15m|1h|4h|1d]"
---

# double-confirm

Two yes/no checks. Both yes = **double confirmed**. Never a prediction, never a trade.

| #   | Check                                                     | Source                    |
| --- | --------------------------------------------------------- | ------------------------- |
| 1   | Pattern with ≥ 4 of 6 checks                              | GreenMTM engine           |
| 2   | Later candle **closes** past signal high/low, ≥ 1.5× vol  | trader-entry's close rule |

```bash
npm run api                                                    # engine on :8000 (once)
python3 "${CLAUDE_SKILL_DIR}/confirm.py" BTC-USDT              # 4h
python3 "${CLAUDE_SKILL_DIR}/confirm.py" ETH-USDT --tf 1h --json
```

Flags: `--min-checks 4`, `--vol-x 1.5`, `--api http://127.0.0.1:8000`. Exit 0 = double.

## Reply format (keep it short)

```
BTC-USDT 4h · Double bottom ▲ · 5/6
1st ✓  2nd ✓  → DOUBLE CONFIRMED (close 97,420 · 1.8× vol)
```

Then one line: "Observation, not advice. You decide the trade."

## Notes

- Stocks instead of crypto: `/trader-scanner` then `/trader-entry` (US market hours, Yahoo data).
- The check is an observation. No win rate: none is measured yet (guardrail 3 in CLAUDE.md).
