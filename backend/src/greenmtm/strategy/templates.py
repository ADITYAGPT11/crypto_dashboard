"""Starting strategies, each a filled spec with sensible ranges and what it tests.

``ema_cross_angle`` is the M11 optimizer's rule and default grid written as data: its parameters
are in the same order as ``optimize.space.AXES``, so configuration ``i`` here is configuration
``i`` there, and ``tests/test_strategy.py`` checks both give the same numbers.
"""

from __future__ import annotations

from typing import Any

from greenmtm.strategy.spec import StrategySpec, parse

_EMA_CROSS: dict[str, Any] = {
    "id": "ema_cross_angle",
    "name": "EMA cross + angle",
    "description": (
        "Trend following: the fast EMA crosses the slow one and its slope reaches the angle "
        "within 10 candles, unless it crosses back or a close falls through the crossing price "
        "first. Exits: ATR stop or trail, an R target, or a close back through the crossing price."
    ),
    "timeframe": "$tf",
    "params": {
        "ema": {"values": [[9, 21], [12, 26], [20, 50], [50, 200]], "label": "EMA pair"},
        "tf": {"values": ["15m", "30m", "1h", "4h"], "label": "Timeframe"},
        "angle": {"values": [15, 25, 35, 45], "label": "Angle ≥ (°)"},
        "angle_lb": {"values": [3, 5], "label": "Angle lookback"},
        "rr": {"values": [1.5, 2, 3, None], "label": "Target (R)"},
        "atr": {"values": [14], "label": "ATR period"},
        "mult": {"values": [1.5, 2, 3], "label": "ATR multiplier"},
        "stop": {"values": ["ref", "atr", "trail"], "label": "Stop"},
    },
    "constraints": ["ema[0] < ema[1]"],
    "features": {
        "fast": {"type": "ema", "args": {"length": "$ema[0]"}},
        "slow": {"type": "ema", "args": {"length": "$ema[1]"}},
        "atr": {"type": "atr", "args": {"length": "$atr"}},
        "ang": {"type": "angle", "args": {"of": "fast", "lookback": "$angle_lb", "atr": "atr"}},
    },
    "entry": {
        "trigger": {"op": "crosses_above", "left": "fast", "right": "slow"},
        "level": "cross",
        "cancel": {
            "op": "any",
            "of": [
                {"op": "lte", "left": "fast", "right": "slow"},
                {"op": "lt", "left": "close", "right": "level"},
            ],
        },
        "confirm": {"op": "gte", "left": "ang", "right": "$angle"},
        "window": 10,
    },
    "exits": {
        "stop": {"kind": "$stop", "mult": "$mult", "atr": "atr"},
        "target_r": "$rr",
        "invalidation": True,
    },
}

_DONCHIAN: dict[str, Any] = {
    "id": "donchian_breakout",
    "name": "Donchian breakout",
    "description": (
        "Breakout: a close above the highest high of the last N candles. The breakout level is "
        "the line in the sand: a close back below it exits. ATR stop or trail, optional target, "
        "optional time stop."
    ),
    "timeframe": "$tf",
    "params": {
        "tf": {"values": ["1h", "4h"], "label": "Timeframe"},
        "len": {"values": [20, 55], "label": "Channel length"},
        "mult": {"values": [2, 3], "label": "ATR multiplier"},
        "stop": {"values": ["atr", "trail"], "label": "Stop"},
        "rr": {"values": [2, 3, None], "label": "Target (R)"},
    },
    "features": {
        "dc": {"type": "donchian", "args": {"length": "$len", "offset": 1}},
        "atr": {"type": "atr", "args": {"length": 14}},
    },
    "entry": {
        "trigger": {"op": "crosses_above", "left": "close", "right": "dc.upper"},
        "level": "dc.upper",
    },
    "exits": {
        "stop": {"kind": "$stop", "mult": "$mult", "atr": "atr"},
        "target_r": "$rr",
        "invalidation": True,
        "time_bars": 60,
    },
}

_RSI: dict[str, Any] = {
    "id": "rsi_reversion",
    "name": "RSI mean reversion",
    "description": (
        "Mean reversion: RSI climbs back above an oversold line; out when RSI reaches the "
        "middle, at the ATR stop, or after a fixed number of candles."
    ),
    "timeframe": "$tf",
    "params": {
        "tf": {"values": ["1h", "4h"], "label": "Timeframe"},
        "lo": {"values": [20, 25, 30], "label": "Oversold below"},
        "exit": {"values": [50, 60], "label": "Exit at RSI"},
        "mult": {"values": [1.5, 2.5], "label": "ATR stop"},
        "hold": {"values": [12, 24, 48], "label": "Time stop (candles)"},
    },
    "features": {
        "rsi": {"type": "rsi", "args": {"length": 14}},
        "atr": {"type": "atr", "args": {"length": 14}},
    },
    "entry": {"trigger": {"op": "crosses_above", "left": "rsi", "right": "$lo"}},
    "exits": {
        "stop": {"kind": "atr", "mult": "$mult", "atr": "atr"},
        "invalidation": False,
        "time_bars": "$hold",
        "exit_when": {"op": "gte", "left": "rsi", "right": "$exit"},
    },
}

_ZSCORE: dict[str, Any] = {
    "id": "bollinger_reversion",
    "name": "Bollinger / z-score reversion",
    "description": (
        "Mean reversion: price closes back inside the lower Bollinger band (z-score crosses up "
        "through -k); out at the middle band, the ATR stop or the time stop."
    ),
    "timeframe": "$tf",
    "params": {
        "tf": {"values": ["1h", "4h"], "label": "Timeframe"},
        "len": {"values": [20, 50], "label": "Band length"},
        "k": {"values": [-2, -2.5], "label": "Z-score line"},
        "mult": {"values": [2, 3], "label": "ATR stop"},
    },
    "features": {
        "z": {"type": "zscore", "args": {"length": "$len"}},
        "bb": {"type": "bbands", "args": {"length": "$len", "mult": 2}},
        "atr": {"type": "atr", "args": {"length": 14}},
    },
    "entry": {"trigger": {"op": "crosses_above", "left": "z", "right": "$k"}},
    "exits": {
        "stop": {"kind": "atr", "mult": "$mult", "atr": "atr"},
        "invalidation": False,
        "time_bars": 48,
        "exit_when": {"op": "gte", "left": "close", "right": "bb.mid"},
    },
}

_REGIME: dict[str, Any] = {
    "id": "regime_trend",
    "name": "EMA trend in calm markets",
    "description": (
        "Trend following only when volatility is not extreme: an EMA cross is taken only while "
        "realised volatility is below a percentile of its last 200 candles."
    ),
    "timeframe": "$tf",
    "params": {
        "tf": {"values": ["1h", "4h"], "label": "Timeframe"},
        "ema": {"values": [[20, 50], [50, 200]], "label": "EMA pair"},
        "vmax": {"values": [50, 80, 100], "label": "Vol percentile ≤"},
        "mult": {"values": [2, 3], "label": "ATR multiplier"},
        "rr": {"values": [2, None], "label": "Target (R)"},
    },
    "features": {
        "fast": {"type": "ema", "args": {"length": "$ema[0]"}},
        "slow": {"type": "ema", "args": {"length": "$ema[1]"}},
        "vol": {"type": "rvol", "args": {"length": 20}},
        "vrank": {"type": "rank", "args": {"of": "vol", "length": 200}},
        "atr": {"type": "atr", "args": {"length": 14}},
    },
    "entry": {
        "trigger": {
            "op": "all",
            "of": [
                {"op": "crosses_above", "left": "fast", "right": "slow"},
                {"op": "lte", "left": "vrank", "right": "$vmax"},
            ],
        },
    },
    "exits": {
        "stop": {"kind": "trail", "mult": "$mult", "atr": "atr"},
        "target_r": "$rr",
        "invalidation": False,
        "exit_when": {"op": "crosses_below", "left": "fast", "right": "slow"},
    },
}

_MTF: dict[str, Any] = {
    "id": "mtf_trend",
    "name": "Multi-timeframe trend",
    "description": (
        "A lower-timeframe EMA cross taken only in the direction of the daily trend (close above "
        "the daily EMA, read from the last closed daily candle)."
    ),
    "timeframe": "$tf",
    "params": {
        "tf": {"values": ["1h", "4h"], "label": "Timeframe"},
        "ema": {"values": [[9, 21], [20, 50]], "label": "EMA pair"},
        "htf": {"values": [20, 50], "label": "Daily EMA"},
        "mult": {"values": [2, 3], "label": "ATR multiplier"},
        "rr": {"values": [2, 3, None], "label": "Target (R)"},
    },
    "features": {
        "fast": {"type": "ema", "args": {"length": "$ema[0]"}},
        "slow": {"type": "ema", "args": {"length": "$ema[1]"}},
        "daily": {"type": "ema", "args": {"length": "$htf"}, "on": "1d"},
        "atr": {"type": "atr", "args": {"length": 14}},
    },
    "entry": {
        "trigger": {
            "op": "all",
            "of": [
                {"op": "crosses_above", "left": "fast", "right": "slow"},
                {"op": "gt", "left": "close", "right": "daily"},
            ],
        },
    },
    "exits": {
        "stop": {"kind": "atr", "mult": "$mult", "atr": "atr"},
        "target_r": "$rr",
        "invalidation": False,
        "exit_when": {"op": "crosses_below", "left": "fast", "right": "slow"},
    },
}

TEMPLATES: dict[str, StrategySpec] = {
    t["id"]: parse(t) for t in (_EMA_CROSS, _DONCHIAN, _RSI, _ZSCORE, _REGIME, _MTF)
}
