"""How price behaves at the options walls: a record, against other round levels (M10, r16).

Fixed before looking at any result (change = new ``RULESET_VERSION``):

- **Bars:** 5-minute candles; ATR = Wilder 14 of the bar before the touch.
- **Known wall:** the newest recorded snapshot (``options/store.py``) at or before the bar's
  open, no older than ``MAX_AGE_MS``. Bars with no fresh snapshot are skipped (walls and
  controls alike), so both cover the same time. No look-ahead.
- **Touch (call wall, from below):** previous close below ``L - TOUCH_ATR x ATR`` and the bar's
  high reaches it. Put wall: the mirror (from above, low reaches ``L + TOUCH_ATR x ATR``).
- **Outcome:** **held** = price moves ``MOVE_ATR x ATR`` back away from the level first;
  **broke** = it moves ``MOVE_ATR x ATR`` through it first. On the touch bar only the break
  counts (its low may come before the touch); a later bar reaching both = broke (conservative
  for "the wall holds"). Neither within ``HORIZON`` bars = unresolved, not counted.
- **Control:** the same rule at every other round level of the grid (the nice step at least
  ``GRID_PCT`` of price: 1, 2, 2.5 or 5 x 10^k), so the record answers "does a wall hold more
  often than any other round price?". Walls are round strikes too, so roundness alone is what
  the control removes; that big round numbers (70 000) may behave unlike small ones (61 000)
  is not removed.
- **One touch at a time** per level and side: a new touch counts after the last one resolved.
- **Break-even 50%:** held and broke are the same distance (1 ATR), so a fade at the wall with
  a 1 ATR target and a 1 ATR stop needs a hold rate above 50% (before costs).
- The put side is the call rule on the mirrored series (``mirror``), tested.
"""

from __future__ import annotations

import bisect
import math
from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from greenmtm.analysis.confirmation import Record, wilson
from greenmtm.analysis.indicators import atr
from greenmtm.common.series import Series, mirror

TOUCH_ATR = 0.1
MOVE_ATR = 1.0
HORIZON = 48
MAX_AGE_MS = 5 * 60_000
GRID_PCT = 0.01

Side = Literal["call", "put"]
Outcome = Literal["held", "broke"]


@dataclass(frozen=True, slots=True)
class WallSnap:
    """A recorded wall snapshot (time it was known, ms)."""

    t: int
    call: float | None
    put: float | None


@dataclass(frozen=True, slots=True)
class Touch:
    t: int
    side: Side
    level: float
    wall: bool
    outcome: Outcome | None
    #: Bars from the touch to the outcome (or to the horizon).
    bars: int


@dataclass(frozen=True, slots=True)
class WallRecord:
    walls: Record
    controls: Record
    call: Record
    put: Record
    touches: list[Touch] = field(default_factory=list[Touch])
    #: Bars with a fresh wall snapshot (the time measured).
    bars: int = 0
    #: Unresolved touches at walls (still open or never reached either side).
    open: int = 0


def grid_step(price: float) -> float:
    """The smallest of 1, 2, 2.5, 5 x 10^k at or above ``GRID_PCT`` of ``price``."""
    want = abs(price) * GRID_PCT
    if want <= 0 or not math.isfinite(want):
        return 1.0
    k = 10 ** math.floor(math.log10(want))
    for m in (1, 2, 2.5, 5, 10):
        if m * k >= want * (1 - 1e-9):
            return m * k
    return 10 * k


def _rec(xs: list[Touch]) -> Record:
    done = [x for x in xs if x.outcome is not None]
    w = sum(1 for x in done if x.outcome == "held")
    lo, hi = wilson(w, len(done))
    return Record(len(done), w, lo, hi)


def _call_side(s: Series, walls: list[float | None], step: float) -> tuple[list[Touch], int]:
    """Touches from below (the call-wall rule) at the walls given per bar and the grid."""
    a = atr(s)
    out: list[Touch] = []
    busy: dict[float, int] = {}
    n = len(s)
    measured = 0
    for i in range(1, n):
        w = walls[i]
        r = float(a[i - 1])
        if w is None or not math.isfinite(r) or r <= 0:
            continue
        measured += 1
        prev, hi = float(s.close[i - 1]), float(s.high[i])
        tol = TOUCH_ATR * r
        levels = {w}
        k0 = math.floor((prev + tol) / step) + 1
        k1 = math.floor((hi + tol) / step)
        levels.update(round(k * step, 10) for k in range(k0, k1 + 1))
        for lv in sorted(levels):
            if not (prev < lv - tol <= hi) or busy.get(lv, -1) >= i:
                continue
            up, down = lv + MOVE_ATR * r, lv - MOVE_ATR * r
            outcome: Outcome | None = None
            j = i
            if hi >= up:
                outcome = "broke"
            else:
                for j in range(i + 1, min(n, i + 1 + HORIZON)):
                    if s.high[j] >= up:
                        outcome = "broke"
                        break
                    if s.low[j] <= down:
                        outcome = "held"
                        break
            busy[lv] = j if outcome else i + HORIZON
            out.append(Touch(int(s.open_time[i]), "call", lv, lv == w, outcome, j - i))
    return out, measured


def known_walls(s: Series, snaps: list[WallSnap], side: Side) -> list[float | None]:
    """Per bar: the wall from the newest snapshot at or before its open (if fresh enough)."""
    ts = [p.t for p in snaps]
    out: list[float | None] = []
    for t in s.open_time.tolist():
        k = bisect.bisect_right(ts, t) - 1
        if k < 0 or t - ts[k] > MAX_AGE_MS:
            out.append(None)
            continue
        out.append(snaps[k].call if side == "call" else snaps[k].put)
    return out


def measure(s: Series, snaps: list[WallSnap]) -> WallRecord:
    """The record of every wall touch in ``s`` (5m bars) against round-level controls."""
    snaps = sorted(snaps, key=lambda p: p.t)
    if len(s) == 0:
        none = Record(0, 0, *wilson(0, 0))
        return WallRecord(none, none, none, none)
    step = grid_step(float(np.nanmedian(s.close)))
    call, measured = _call_side(s, known_walls(s, snaps, "call"), step)
    puts_raw, _ = _call_side(
        mirror(s), [None if w is None else -w for w in known_walls(s, snaps, "put")], step
    )
    put = [Touch(x.t, "put", -x.level, x.wall, x.outcome, x.bars) for x in puts_raw]
    touches = sorted(call + put, key=lambda x: (x.t, x.side, x.level))
    at = [x for x in touches if x.wall]
    return WallRecord(
        walls=_rec(at),
        controls=_rec([x for x in touches if not x.wall]),
        call=_rec([x for x in at if x.side == "call"]),
        put=_rec([x for x in at if x.side == "put"]),
        touches=touches,
        bars=measured,
        open=sum(1 for x in at if x.outcome is None),
    )
