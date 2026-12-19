"""Where a trade leaves: one walk over the candles for every exit a spec can combine.

Prices are one side's (the mirrored market for shorts), so the walk is always a long's. Checked on
every candle from the entry candle on, in this order (the cautious reading when several hit):

1. intrabar: the stop (fixed ATR or chandelier trail), then the R target; a gap through either
   fills at the open;
2. on the close: a close beyond the entry's level (``invalidation``) or the spec's ``exit_when``
   exits at the next open;
3. the time stop: the open ``time_bars`` candles after the entry.

The EMA-cross walk (``analysis.ema_cross.exit_trade``) is the special case with no time stop and
no ``exit_when``; ``tests/test_strategy.py`` checks the two agree trade for trade.
"""

from __future__ import annotations

import math

import numpy as np

from greenmtm.analysis.ema_cross import MIN_R_ATR, Exit, ExitReason, View
from greenmtm.common.series import FloatArray
from greenmtm.strategy.rules import BoolArray


def risk_unit(entry: float, level: float, atr: float, stop: str, mult: float) -> float:
    """R in price units (this side's prices): the distance the position is sized on."""
    if stop == "ref":
        return max(entry - level, MIN_R_ATR * atr)
    return mult * atr


def walk(
    v: View,
    atr: FloatArray,
    entry_bar: int,
    level: float,
    r: float,
    stop: str,
    mult: float,
    rr: float | None,
    invalidation: bool,
    exit_mask: BoolArray | None,
    time_bars: int | None,
) -> Exit:
    n = v.close.shape[0]
    e = entry_bar
    entry = float(v.open[e])
    stop0 = entry - r if stop in ("atr", "trail") else -math.inf
    target = entry + rr * r if rr is not None else math.inf
    use_level = invalidation and math.isfinite(level)
    limit = n if time_bars is None else min(n, e + time_bars)
    trail_run = stop0
    hh_run = -math.inf
    hh = best = np.full(1, -math.inf)
    k0 = e
    step = 64
    while k0 < limit:
        k1 = min(limit, k0 + step)
        hi = v.high[k0:k1]
        lo = v.low[k0:k1]
        cl = v.close[k0:k1]
        op = v.open[k0:k1]
        if stop == "trail":
            hh = np.maximum(np.maximum.accumulate(hi), hh_run)
            cand = np.nan_to_num(hh - mult * atr[k0:k1], nan=-math.inf)
            best = np.maximum.accumulate(cand)
            lvl = np.maximum(trail_run, np.concatenate([[-math.inf], best[:-1]]))
        else:
            lvl = np.full(k1 - k0, stop0)
        stop_hit = lo <= lvl
        tgt_hit = hi >= target
        close_hit = cl < level if use_level else np.zeros(k1 - k0, dtype=np.bool_)
        rule_hit = exit_mask[k0:k1] if exit_mask is not None else np.zeros(k1 - k0, dtype=np.bool_)
        any_hit = stop_hit | tgt_hit | close_hit | rule_hit
        if any_hit.any():
            i = int(any_hit.argmax())
            k = k0 + i
            if stop_hit[i]:
                px = min(float(op[i]), float(lvl[i]))
                reason: ExitReason = "trail" if stop == "trail" else "stop"
                return _done(v, e, k, k, px, reason, entry, r)
            if tgt_hit[i]:
                return _done(v, e, k, k, max(float(op[i]), target), "target", entry, r)
            why: ExitReason = "ref" if close_hit[i] else "exit"
            if k + 1 < n:
                return _done(v, e, k, k + 1, float(v.open[k + 1]), why, entry, r)
            return _done(v, e, k, k, float(cl[i]), "end", entry, r)
        if stop == "trail":
            trail_run = max(trail_run, float(best[-1]))
            hh_run = float(hh[-1])
        k0 = k1
        step = min(step * 4, 16_384)
    if limit < n:
        return _done(v, e, limit - 1, limit, float(v.open[limit]), "time", entry, r)
    return _done(v, e, n - 1, n - 1, float(v.close[n - 1]), "end", entry, r)


def _done(
    v: View, e: int, last: int, bar: int, px: float, reason: ExitReason, entry: float, r: float
) -> Exit:
    """The exit in this side's prices (the caller flips the price back for shorts)."""
    hi = float(v.high[e : last + 1].max())
    lo = float(v.low[e : last + 1].min())
    return Exit(bar, px, reason, (hi - entry) / r, (lo - entry) / r)
