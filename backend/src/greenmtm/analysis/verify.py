"""Verification: what happened after every pattern the chart shows, against any candle (r17).

The owner asked for the UI's claims to be verified. A pattern, its "4/6" checklist and the
double confirmation are observations; this module measures them on the same candles the chart
shows, with a control, so the screen can say whether they did better than chance. Fixed before
looking at any result (change = new ``RULESET_VERSION``):

- **Start:** the close of the candle where the thing is known: the pattern's confirmation
  candle, or for a double confirmation the follow-through candle (``follow_through.py``).
- **Distance:** ``MOVE_ATR`` x ATR(14) of that candle, both ways.
- **Outcome:** **reached** = price moves the distance in the pattern's direction first;
  **failed** = it moves the distance against first. A candle reaching both counts as failed
  (conservative: the order inside a candle is unknown). Neither within ``HORIZON`` candles, or
  the series ends first = open, not counted.
- **Control (baseline):** the same rule from the close of EVERY candle, long and short apart.
  It answers "did the setup beat a random entry on this coin and timeframe?".
- **Break-even 50%:** both outcomes are the same distance, so a reached rate above 50% is
  needed to profit with a 1 ATR target and a 1 ATR stop, before costs (fees and slippage push
  it higher). Every record carries n and a Wilson 95% range; under 30 resolved = too few.

Not a trade plan and not a prediction: a measured description of this chart's past.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from greenmtm.analysis.checklist import MAX_SCORE
from greenmtm.analysis.confirmation import Record, wilson
from greenmtm.analysis.indicators import atr
from greenmtm.common.series import FloatArray, IntArray, Series

MOVE_ATR = 1.0
HORIZON = 20
BREAK_EVEN = 0.5

Outcome = Literal["reached", "failed"]


@dataclass(frozen=True, slots=True)
class Result:
    outcome: Outcome | None
    #: Candles from the start to the outcome (or to the horizon when open).
    bars: int


@dataclass(frozen=True, slots=True)
class Verification:
    #: Every pattern, each in its own direction, from its confirmation close.
    patterns: Record
    #: Key ``pattern|direction``.
    by_pattern: dict[str, Record]
    #: Index = checklist score 0..MAX_SCORE.
    by_score: list[Record]
    #: Patterns meeting the 1st confirmation (``follow_through.MIN_CHECKS``).
    first: Record
    #: Double confirmed, from the follow-through close.
    double: Record
    baseline_long: Record
    baseline_short: Record
    candles: int
    #: Patterns not resolved yet (too recent, or neither side within the horizon).
    open: int
    horizon: int = HORIZON
    move_atr: float = MOVE_ATR
    break_even: float = BREAK_EVEN
    results: list[Result] = field(default_factory=list[Result])


def _record(xs: list[Outcome | None]) -> Record:
    done = [x for x in xs if x is not None]
    wins = sum(1 for x in done if x == "reached")
    lo, hi = wilson(wins, len(done))
    return Record(len(done), wins, lo, hi, BREAK_EVEN)


def first_moves(s: Series, starts: IntArray, long: bool) -> list[Result]:
    """Outcome from the close of each candle in ``starts`` (vectorised; NaN pads the end)."""
    n = len(s)
    if n == 0 or len(starts) == 0:
        return []
    a = atr(s)
    pad = np.full(HORIZON, np.nan)
    highs = sliding_window_view(np.concatenate([s.high[1:], pad, [np.nan]]), HORIZON)
    lows = sliding_window_view(np.concatenate([s.low[1:], pad, [np.nan]]), HORIZON)
    k = starts.astype(np.int64)
    c: FloatArray = s.close[k]
    r: FloatArray = a[k] * MOVE_ATR
    hw, lw = highs[k], lows[k]
    up = hw >= (c + r)[:, None]
    down = lw <= (c - r)[:, None]
    good, bad = (up, down) if long else (down, up)
    first_good = np.where(good.any(axis=1), good.argmax(axis=1), HORIZON)
    first_bad = np.where(bad.any(axis=1), bad.argmax(axis=1), HORIZON)
    out: list[Result] = []
    for g, b, rr in zip(first_good.tolist(), first_bad.tolist(), r.tolist(), strict=True):
        if not np.isfinite(rr) or rr <= 0:
            out.append(Result(None, 0))
        elif b < HORIZON and b <= g:
            out.append(Result("failed", b + 1))
        elif g < HORIZON:
            out.append(Result("reached", g + 1))
        else:
            out.append(Result(None, HORIZON))
    return out


@dataclass(frozen=True, slots=True)
class Item:
    """One thing to verify: where it is known, its direction and how it is grouped."""

    index: int
    long: bool
    key: str
    score: int
    first: bool
    #: Follow-through candle when double confirmed, else None.
    double_at: int | None


def verify(s: Series, items: list[Item]) -> Verification:
    """Measure every item on ``s`` and the every-candle control."""

    def run(idx: list[int], long: list[bool]) -> list[Result]:
        res: list[Result | None] = [None] * len(idx)
        for side in (True, False):
            pos = [p for p, lg in enumerate(long) if lg == side]
            got = first_moves(s, np.asarray([idx[p] for p in pos], dtype=np.int64), side)
            for p, g in zip(pos, got, strict=True):
                res[p] = g
        return [x if x is not None else Result(None, 0) for x in res]

    results = run([x.index for x in items], [x.long for x in items])
    dbl = [x for x in items if x.double_at is not None]
    dbl_res = run([x.double_at for x in dbl if x.double_at is not None], [x.long for x in dbl])
    every = np.arange(len(s), dtype=np.int64)
    base_long: list[Outcome | None] = [r.outcome for r in first_moves(s, every, True)]
    base_short: list[Outcome | None] = [r.outcome for r in first_moves(s, every, False)]

    groups: dict[str, list[Outcome | None]] = {}
    scores: list[list[Outcome | None]] = [[] for _ in range(MAX_SCORE + 1)]
    for x, r in zip(items, results, strict=True):
        groups.setdefault(x.key, []).append(r.outcome)
        scores[min(max(x.score, 0), MAX_SCORE)].append(r.outcome)
    return Verification(
        patterns=_record([r.outcome for r in results]),
        by_pattern={k: _record(v) for k, v in sorted(groups.items())},
        by_score=[_record(v) for v in scores],
        first=_record([r.outcome for x, r in zip(items, results, strict=True) if x.first]),
        double=_record([r.outcome for r in dbl_res]),
        baseline_long=_record(base_long),
        baseline_short=_record(base_short),
        candles=len(s),
        open=sum(1 for r in results if r.outcome is None),
        results=results,
    )
