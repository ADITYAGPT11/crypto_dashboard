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
| 2   | Within 10 candles, a **close** past signal high/low, ≥ 1.5× vol, before a close through the pattern extreme | GreenMTM engine (`follow_through.py`) |

```bash
npm run api                                                    # engine on :8000 (once)
python3 "${CLAUDE_SKILL_DIR}/confirm.py" BTC-USDT              # 4h
python3 "${CLAUDE_SKILL_DIR}/confirm.py" ETH-USDT --tf 1h --json
```

Flags: `--min-checks 4` (which pattern to pick), `--api http://127.0.0.1:8000`. Exit 0 = double.
The rule lives in the engine (`analysis/follow_through.py`); the script only reads `/analysis`.

## Reply format (keep it short)

```
BTC-USDT 4h · Double bottom ▲ · 5/6
1st ✓  2nd ✓  → DOUBLE CONFIRMED (close 97,420 · 1.8× vol)
Measured here: 37% (24–52%, n 43) vs any candle 52% · break-even 50%
```

Then one line: "Observation, not advice. You decide the trade."

## Notes

- Crypto only (USDT pairs, Binance candles via the engine).
- The check is an observation. The engine measures it (`analysis/verify.py`, r17): did price move
  1 ATR its way before 1 ATR against, vs the same from every candle. Always quote that line with
  n and the range; never call it an edge unless the range's low is above 50%.
