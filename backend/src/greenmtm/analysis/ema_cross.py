"""EMA-cross trend following: the rule the strategy optimizer tests (``optimize/``).

Long (short is the mirror, written once with ``side`` = +1 / -1):

1. The fast EMA closes above the slow EMA (it was at or below on the candle before).
2. The intersection of the two EMA lines between those two closes is the **reference level**
   (linear interpolation of both lines; a horizontal price).
3. From the crossing candle on, every close is checked, in this order:
   - cancel if the EMAs cross back (fast at or below slow),
   - cancel if the close is below the reference level,
   - confirm if the fast EMA's **angle** is at least the threshold.
   Checked on the crossing candle and the ``window`` candles after it; then it lapses.
4. Entry at the next candle's open (the next executable price; the portfolio adds slippage).

Exits (``exit_trade``), checked on every candle from the entry candle on:

- intrabar first: the ATR stop / ATR trailing stop (if chosen), then the R:R target (if any);
  stop and target in the same candle count as the stop (the cautious reading); a gap through
  either fills at the open;
- then the close: a close beyond the reference level exits at the next open (the baseline,
  always on).

The **angle** is ``degrees(atan((ema[i] - ema[i - lookback]) / (lookback * ATR[i])))``: a slope of
one ATR per candle is 45 degrees, so thresholds mean the same on every coin and timeframe.

No look-ahead: every decision on candle ``i`` uses closes up to ``i``; entries and exits fill on
a later candle's open, or intrabar at a level fixed before that candle opened.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

import numpy as np

from greenmtm.common.series import FloatArray, Series

StopModel = Literal["ref", "atr", "trail"]
#: ``exit`` (a strategy's exit rule) and ``time`` (time stop) come from ``strategy/`` specs.
ExitReason = Literal["ref", "stop", "trail", "target", "end", "exit", "time"]

#: Candles after the crossing candle during which the angle may confirm.
CONFIRM_WINDOW = 10
#: With the reference-level stop the risk unit R is entry - reference, never below this x ATR
#: (an entry right on the level would otherwise size a position without limit).
MIN_R_ATR = 0.1


@dataclass(frozen=True, slots=True)
class Cross:
    """EMAs crossing on candle ``bar`` (+1 fast over slow, -1 fast under slow)."""

    bar: int
    side: int
    ref: float


@dataclass(frozen=True, slots=True)
class Setup:
    """A confirmed cross: enter at the open of ``entry_bar``."""

    cross: int  # index into the crosses list
    side: int
    ref: float
    signal_bar: int  # candle whose close confirmed
    entry_bar: int


@dataclass(frozen=True, slots=True)
class Exit:
    bar: int  # candle on whose open (or inside which) the exit fills
    price: float
    reason: ExitReason
    #: Most favourable / adverse excursion while open, in R (for the trade table).
    mfe_r: float
    mae_r: float


def angle(fast: FloatArray, atr: FloatArray, lookback: int) -> FloatArray:
    """Angle of ``fast`` in degrees (ATR-normalised); NaN where unknown."""
    out = np.full(fast.shape[0], np.nan)
    if fast.shape[0] <= lookback:
        return out
    rise = fast[lookback:] - fast[:-lookback]
    run = lookback * atr[lookback:]
    with np.errstate(invalid="ignore", divide="ignore"):
        out[lookback:] = np.degrees(np.arctan(rise / run))
    out[~np.isfinite(out)] = np.nan
    return out


def crosses(fast: FloatArray, slow: FloatArray) -> list[Cross]:
    """Every crossing of ``fast`` over / under ``slow``, with its reference level."""
    d = fast - slow
    ok = np.isfinite(d)
    prev_ok = np.concatenate([[False], ok[:-1]])
    prev = np.concatenate([[np.nan], d[:-1]])
    with np.errstate(invalid="ignore"):
        up = ok & prev_ok & (d > 0) & ~(prev > 0)
        down = ok & prev_ok & (d < 0) & ~(prev < 0)
    out: list[Cross] = []
    for i in np.flatnonzero(up | down):
        i = int(i)
        side = 1 if up[i] else -1
        d0, d1 = float(d[i - 1]), float(d[i])
        t = d0 / (d0 - d1) if d0 != d1 else 1.0
        ref = float(fast[i - 1] + t * (fast[i] - fast[i - 1]))
        out.append(Cross(i, side, ref))
    return out


def confirm(
    xs: list[Cross],
    fast: FloatArray,
    slow: FloatArray,
    close: FloatArray,
    ang: FloatArray,
    threshold: float,
    window: int = CONFIRM_WINDOW,
) -> list[Setup]:
    """The crosses whose angle reached ``threshold`` in time (vectorised over every cross)."""
    n = close.shape[0]
    if not xs or n == 0:
        return []
    bars = np.array([x.bar for x in xs], dtype=np.int64)
    side = np.array([x.side for x in xs], dtype=np.float64)[:, None]
    ref = np.array([x.ref for x in xs], dtype=np.float64)[:, None]
    idx = bars[:, None] + np.arange(window + 1, dtype=np.int64)[None, :]
    valid = idx < n
    j = np.minimum(idx, n - 1)
    with np.errstate(invalid="ignore"):
        back = side * (fast[j] - slow[j]) <= 0
        beyond = side * (close[j] - ref) < 0
        hit = side * ang[j] >= threshold
    cancel = (back | beyond) & valid
    conf = hit & valid
    big = window + 1
    first_cancel = np.where(cancel.any(axis=1), cancel.argmax(axis=1), big)
    first_conf = np.where(conf.any(axis=1), conf.argmax(axis=1), big)
    out: list[Setup] = []
    for k in np.flatnonzero((first_conf < first_cancel) & (first_conf < big)):
        k = int(k)
        sig = int(bars[k] + first_conf[k])
        if sig + 1 < n:
            out.append(Setup(k, xs[k].side, xs[k].ref, sig, sig + 1))
    return out


@dataclass(frozen=True, slots=True)
class View:
    """One direction of a series, as long-only arrays (short = the mirrored prices)."""

    open: FloatArray
    high: FloatArray
    low: FloatArray
    close: FloatArray


def views(s: Series) -> dict[int, View]:
    return {
        1: View(s.open, s.high, s.low, s.close),
        -1: View(-s.open, -s.low, -s.high, -s.close),
    }


def risk_unit(
    entry: float, ref: float, side: int, atr: float, stop: StopModel, mult: float
) -> float:
    """R in price units: the stop distance the position is sized on."""
    if stop == "ref":
        return max(side * (entry - ref), MIN_R_ATR * atr)
    return mult * atr


def exit_trade(
    v: View,
    atr: FloatArray,
    entry_bar: int,
    side: int,
    ref: float,
    r: float,
    stop: StopModel,
    mult: float,
    rr: float | None,
) -> Exit:
    """Where a trade entered at ``open[entry_bar]`` leaves (prices returned in real sign)."""
    n = v.close.shape[0]
    e = entry_bar
    entry = float(v.open[e])
    ref_l = side * ref  # reference level in this view's (long) prices
    stop0 = entry - r if stop != "ref" else -math.inf
    target = entry + rr * r if rr is not None else math.inf
    trail_run = stop0
    hh_run = -math.inf
    hh = best = np.full(1, -math.inf)
    k0 = e
    step = 64
    while k0 < n:
        k1 = min(n, k0 + step)
        hi = v.high[k0:k1]
        lo = v.low[k0:k1]
        cl = v.close[k0:k1]
        op = v.open[k0:k1]
        if stop == "trail":
            # Chandelier: at each close, highest high since entry - mult x ATR; the level in force
            # during candle k is the best of those up to k - 1 (never lower than the first stop).
            hh = np.maximum(np.maximum.accumulate(hi), hh_run)
            cand = np.nan_to_num(hh - mult * atr[k0:k1], nan=-math.inf)
            best = np.maximum.accumulate(cand)
            lvl = np.maximum(trail_run, np.concatenate([[-math.inf], best[:-1]]))
        else:
            lvl = np.full(k1 - k0, stop0)
        stop_hit = lo <= lvl
        tgt_hit = hi >= target
        close_hit = cl < ref_l
        any_hit = stop_hit | tgt_hit | close_hit
        if any_hit.any():
            i = int(any_hit.argmax())
            k = k0 + i
            if stop_hit[i]:
                px = min(float(op[i]), float(lvl[i]))
                reason: ExitReason = "trail" if stop == "trail" else "stop"
                return _done(v, e, k, k, px, reason, side, entry, r)
            if tgt_hit[i]:
                px = max(float(op[i]), target)
                return _done(v, e, k, k, px, "target", side, entry, r)
            if k + 1 < n:
                return _done(v, e, k, k + 1, float(v.open[k + 1]), "ref", side, entry, r)
            return _done(v, e, k, k, float(cl[i]), "end", side, entry, r)
        if stop == "trail":
            trail_run = max(trail_run, float(best[-1]))
            hh_run = float(hh[-1])
        k0 = k1
        step = min(step * 4, 16_384)
    return _done(v, e, n - 1, n - 1, float(v.close[n - 1]), "end", side, entry, r)


def _done(
    v: View,
    e: int,
    last: int,
    bar: int,
    px: float,
    reason: ExitReason,
    side: int,
    entry: float,
    r: float,
) -> Exit:
    hi = float(v.high[e : last + 1].max())
    lo = float(v.low[e : last + 1].min())
    return Exit(bar, side * px, reason, (hi - entry) / r, (lo - entry) / r)
