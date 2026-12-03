"""Follow-through: the second half of the double confirmation (r17).

The rule was a skill script (``.claude/skills/double-confirm/confirm.py``); it now lives here
so the chart, the scanner and the skill all show the same answer. Fixed before measuring:

- **1st confirmation:** the pattern meets at least ``MIN_CHECKS`` of the six checklist items.
- **Level:** the signal (confirmation) candle's high for longs, its low for shorts.
- **2nd confirmation:** one of the next ``FOLLOW_BARS`` candles CLOSES beyond the level (a wick
  is not enough) on at least ``FOLLOW_VOLUME`` x the mean volume of the ``FOLLOW_VOL_BARS``
  candles before it.
- **Invalid:** a close beyond the pattern's extreme (its low for longs, high for shorts) before
  that: the pattern failed, nothing later counts.
- **Lapsed:** ``FOLLOW_BARS`` candles passed with neither.
- **Waiting:** fewer than ``FOLLOW_BARS`` candles exist after the signal and neither happened.

``double`` = 1st and 2nd. An observation: whether it means anything is measured in
``verify.py`` and shown beside it, never assumed.

Bearish setups use the mirror (``mirror``), tested in ``tests/test_follow_through.py``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

from greenmtm.analysis.types import PatternHit
from greenmtm.common.series import Series

MIN_CHECKS = 4
FOLLOW_BARS = 10
FOLLOW_VOLUME = 1.5
FOLLOW_VOL_BARS = 20

Status = Literal["confirmed", "waiting", "lapsed", "invalid"]


@dataclass(frozen=True, slots=True)
class FollowThrough:
    status: Status
    #: The close has to get beyond this: signal candle high (long) / low (short).
    level: float
    #: Candle that confirmed (or invalidated); None while waiting or when lapsed.
    index: int | None = None
    close: float | None = None
    #: Volume of the confirming candle over its 20-candle mean.
    volume_x: float | None = None
    #: 1st confirmation: the checklist met ``MIN_CHECKS``.
    first: bool = False

    @property
    def double(self) -> bool:
        return self.first and self.status == "confirmed"


def follow_through(s: Series, hit: PatternHit, score: int) -> FollowThrough:
    """The follow-through of ``hit`` on ``s`` (uses candles after the signal by definition)."""
    i = hit.index
    long = hit.direction == "long"
    level = float(s.high[i] if long else s.low[i])
    first = score >= MIN_CHECKS
    n = len(s)
    last = min(n - 1, i + FOLLOW_BARS)
    for j in range(i + 1, last + 1):
        c = float(s.close[j])
        if (c < hit.extreme) if long else (c > hit.extreme):
            return FollowThrough("invalid", level, j, c, None, first)
        if not ((c > level) if long else (c < level)):
            continue
        window = s.volume[max(0, j - FOLLOW_VOL_BARS) : j]
        avg = float(np.mean(window)) if len(window) else float("nan")
        if np.isfinite(avg) and avg > 0 and float(s.volume[j]) >= FOLLOW_VOLUME * avg:
            return FollowThrough("confirmed", level, j, c, float(s.volume[j]) / avg, first)
    status: Status = "lapsed" if i + FOLLOW_BARS <= n - 1 else "waiting"
    return FollowThrough(status, level, None, None, None, first)
