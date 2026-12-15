"""The 4h EMA-cross trend rule the paper test trades (``forward/paper.py``).

Fixed before the paper test started (a change = a new ``RULE_ID`` and a new paper test).
Long side shown; the short side is the mirror image.

1. **Cross:** a candle closes with EMA(fast) above EMA(slow) after closing below it on the
   previous candle. The **line** is that candle's close; ATR(14) at the cross is noted.
2. **Angle:** within the next ``window`` closes, EMA(fast) - line ≥ tan(angle) x ATR(cross) x
   (candles since the cross). Cancelled if the EMAs cross back first or the window passes.
3. **Entry:** at market on the close that passes the angle test (fill = close + slippage).
4. **Stop:** line - 0.1 ATR(cross). Skipped when the stop is under 0.5 ATR(cross) from the fill.
5. **Target:** 3R. A candle that reaches both counts as the stop. A gap through either fills
   at the open.
6. **Time limit:** a trade that reached neither after ``max_bars`` candles closes at that
   candle's close (the stale-trade exit).

Only candles that have closed are read: an entry is known when its candle closes, an exit
when its candle closes. Research (scratch, 20 coins, Binance spot 4h, Aug 2017 to Dec 2026,
fees + slippage + funding): every signal, one open trade per coin, +0.41R a trade
[95% +0.26, +0.57], n 468; 2022 to 2026 alone +0.33R [+0.15, +0.51], n 334. One trade at a
time across all 20 coins: +0.34R [+0.08, +0.60], n 164. A backtest, not a promise.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

import numpy as np

from greenmtm.analysis.indicators import atr, ema
from greenmtm.common.series import FloatArray, Series

#: Identifies this rule and its parameters in the paper ledger. Change any rule = new id.
RULE_ID = "trend4h-v1"

ExitReason = Literal["stop", "target", "time"]


@dataclass(frozen=True, slots=True)
class Params:
    fast: int = 7
    slow: int = 34
    angle_deg: float = 20.0
    window: int = 10
    stop_pad_atr: float = 0.1
    min_stop_atr: float = 0.5
    rr: float = 3.0
    max_bars: int = 120
    #: Taker fee per side and slippage on market and stop fills (fractions of price).
    fee: float = 0.0005
    slip: float = 0.0002
    #: Candles skipped at the start of a series so the EMAs and ATR settle.
    warm: int = 200


PARAMS = Params()


@dataclass(frozen=True, slots=True)
class Entry:
    #: Index of the entry candle (its close is the entry).
    index: int
    #: +1 long, -1 short.
    direction: int
    cross_index: int
    line: float
    atr: float
    #: Fill price including slippage.
    price: float
    stop: float
    target: float

    @property
    def risk(self) -> float:
        """Price distance from the fill to the stop (1R)."""
        return self.direction * (self.price - self.stop)


@dataclass(frozen=True, slots=True)
class Exit:
    #: Index of the candle the trade ended on.
    index: int
    #: Fill price, slippage included where it applies (stop, gap and time exits).
    price: float
    reason: ExitReason


def _sgn(x: float) -> int:
    """Sign of an EMA gap; 0 while either EMA is not defined yet."""
    if x > 0:
        return 1
    if x < 0:
        return -1
    return 0


def exit_of(
    s: Series, entry_index: int, direction: int, stop: float, target: float, p: Params = PARAMS
) -> Exit | None:
    """How a trade entered on the close of candle ``entry_index`` ended, from the candles of
    ``s`` after it; None while it is still open."""
    d = direction
    for k in range(entry_index + 1, len(s)):
        o, h, lo, c = float(s.open[k]), float(s.high[k]), float(s.low[k]), float(s.close[k])
        adverse, favour = (lo, h) if d > 0 else (h, lo)
        if d * (o - stop) <= 0:
            return Exit(k, o * (1 - d * p.slip), "stop")
        if d * (stop - adverse) >= 0:
            return Exit(k, stop * (1 - d * p.slip), "stop")
        if d * (o - target) >= 0:
            return Exit(k, o, "target")
        if d * (favour - target) >= 0:
            return Exit(k, target, "target")
        if k - entry_index >= p.max_bars:
            return Exit(k, c * (1 - d * p.slip), "time")
    return None


def net_r(e: Entry, exit_price: float, p: Params = PARAMS) -> float:
    """Result in R after fees (slippage is already in both prices). Funding is not included."""
    return (e.direction * (exit_price - e.price) - p.fee * (e.price + exit_price)) / e.risk


def trades(s: Series, p: Params = PARAMS) -> list[tuple[Entry, Exit | None]]:
    """Every trade the rule takes on ``s`` alone, one at a time, oldest first; the last may
    still be open (exit None)."""
    n = len(s)
    if n <= max(p.warm, p.slow) + 2:
        return []
    ef: FloatArray = ema(s.close, p.fast)
    es: FloatArray = ema(s.close, p.slow)
    a: FloatArray = atr(s)
    slope = math.tan(math.radians(p.angle_deg))
    gap = np.nan_to_num(ef - es, nan=0.0).tolist()
    close = s.close.tolist()
    out: list[tuple[Entry, Exit | None]] = []
    state, k = 0, p.warm
    d = cx = 0
    line = a_x = 0.0
    while k < n:
        if state == 0:
            s0, s1 = _sgn(gap[k]), _sgn(gap[k - 1])
            a_k = float(a[k])
            if s0 != 0 and s1 != 0 and s0 != s1 and math.isfinite(a_k) and a_k > 0:
                d, cx, line, a_x = s0, k, close[k], a_k
                state = 1
            k += 1
            continue
        # state 1: waiting for the angle
        if _sgn(gap[k]) != d:
            state = 0
            continue  # this candle may be the opposite cross: look at it again
        if d * (float(ef[k]) - line) / ((k - cx) * a_x) >= slope:
            fill = close[k] * (1 + d * p.slip)
            stop = line - d * p.stop_pad_atr * a_x
            state = 0
            if d * (fill - stop) >= p.min_stop_atr * a_x:
                target = fill + d * p.rr * d * (fill - stop)
                e = Entry(k, d, cx, line, a_x, fill, stop, target)
                x = exit_of(s, k, d, stop, target, p)
                out.append((e, x))
                if x is None:
                    return out
                k = x.index
        elif k - cx >= p.window:
            state = 0
        k += 1
    return out
