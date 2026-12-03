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
- **Break-even after costs (r18):** both outcomes are the same distance, so 50% breaks even
  before costs. A round trip costs ``COST_PCT`` of price (taker fees + slippage), which is
  ``c = COST_PCT x close / (MOVE_ATR x ATR)`` of the distance; winning ``1 - c`` and losing
  ``1 + c`` breaks even at ``(1 + c) / 2``. Each record's break-even is that, with ``c``
  averaged over its resolved cases. Every record carries n and a Wilson 95% range; under 30
  resolved = too few.
- **Split (r18):** ``tally`` can count cases before and after a time apart (year 1 / year 2),
  for the pooled study in ``research/pooled.py``.

Not a trade plan and not a prediction: a measured description of this chart's past.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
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
#: Round trip in fraction of price: Binance USDⓈ-M taker 0.05% x 2 + about 0.025% slippage x 2.
COST_PCT = 0.0015

Outcome = Literal["reached", "failed"]


@dataclass(frozen=True, slots=True)
class Result:
    outcome: Outcome | None
    #: Candles from the start to the outcome (or to the horizon when open).
    bars: int
    #: Round-trip cost as a fraction of the 1-ATR distance (0 when ATR is unknown).
    cost_r: float = 0.0


@dataclass(slots=True)
class Tally:
    """Resolved cases of one group: n, reached, and the summed cost (for the break-even)."""

    n: int = 0
    wins: int = 0
    cost: float = 0.0

    def add(self, r: Result) -> None:
        if r.outcome is None:
            return
        self.n += 1
        self.wins += r.outcome == "reached"
        self.cost += r.cost_r

    def merge(self, o: Tally) -> None:
        self.n += o.n
        self.wins += o.wins
        self.cost += o.cost

    def record(self) -> Record:
        lo, hi = wilson(self.wins, self.n)
        be = BREAK_EVEN + (self.cost / self.n) / 2 if self.n else BREAK_EVEN
        return Record(self.n, self.wins, lo, hi, be)


#: Group ids: ``all``, ``first``, ``double``, ``score:<n>``, ``pattern:<id>|<direction>``,
#: and the controls ``base:long``, ``base:short``.
Tallies = dict[str, Tally]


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
    cost_pct: float = COST_PCT
    results: list[Result] = field(default_factory=list[Result])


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
    with np.errstate(divide="ignore", invalid="ignore"):
        cost = np.abs(COST_PCT * c / r)
    out: list[Result] = []
    for g, b, rr, cr in zip(
        first_good.tolist(), first_bad.tolist(), r.tolist(), cost.tolist(), strict=True
    ):
        if not np.isfinite(rr) or rr <= 0:
            out.append(Result(None, 0))
        elif b < HORIZON and b <= g:
            out.append(Result("failed", b + 1, cr))
        elif g < HORIZON:
            out.append(Result("reached", g + 1, cr))
        else:
            out.append(Result(None, HORIZON, cr))
    return out


def first_move(
    close: float, atr_value: float, long: bool, highs: Sequence[float], lows: Sequence[float]
) -> Result:
    """``first_moves`` for one case from stored values (the forward log, ``forward/``).

    ``highs`` / ``lows`` are the candles after the start; only the first ``HORIZON`` count.
    ``outcome`` None with ``bars < HORIZON`` = not decided yet; with ``bars == HORIZON`` =
    open (neither side within the horizon)."""
    r = atr_value * MOVE_ATR
    if not math.isfinite(r) or r <= 0:
        return Result(None, 0)
    cost = abs(COST_PCT * close / r)
    for j, (h, lo) in enumerate(zip(highs[:HORIZON], lows[:HORIZON], strict=True)):
        up, down = h >= close + r, lo <= close - r
        good, bad = (up, down) if long else (down, up)
        if bad:
            return Result("failed", j + 1, cost)
        if good:
            return Result("reached", j + 1, cost)
    return Result(None, min(len(highs), HORIZON), cost)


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


def _run(s: Series, idx: list[int], long: list[bool]) -> list[Result]:
    res: list[Result | None] = [None] * len(idx)
    for side in (True, False):
        pos = [p for p, lg in enumerate(long) if lg == side]
        got = first_moves(s, np.asarray([idx[p] for p in pos], dtype=np.int64), side)
        for p, g in zip(pos, got, strict=True):
            res[p] = g
    return [x if x is not None else Result(None, 0) for x in res]


def tally(
    s: Series, items: list[Item], split_at: int | None = None
) -> tuple[list[Tallies], list[Result]]:
    """Every group's tally on ``s``: one part, or two when ``split_at`` (ms) is given (cases
    starting before it, then the rest). Also each item's own result."""
    parts: list[Tallies] = [{}, {}] if split_at is not None else [{}]
    times = s.open_time

    def part(i: int) -> Tallies:
        return parts[1] if split_at is not None and int(times[i]) >= split_at else parts[0]

    def add(group: str, i: int, r: Result) -> None:
        part(i).setdefault(group, Tally()).add(r)

    results = _run(s, [x.index for x in items], [x.long for x in items])
    for x, r in zip(items, results, strict=True):
        add("all", x.index, r)
        add(f"pattern:{x.key}", x.index, r)
        add(f"score:{min(max(x.score, 0), MAX_SCORE)}", x.index, r)
        if x.first:
            add("first", x.index, r)
    dbl = [x for x in items if x.double_at is not None]
    at = [x.double_at for x in dbl if x.double_at is not None]
    for i, r in zip(at, _run(s, at, [x.long for x in dbl]), strict=True):
        add("double", i, r)
    every = np.arange(len(s), dtype=np.int64)
    for side, name in ((True, "base:long"), (False, "base:short")):
        for i, r in enumerate(first_moves(s, every, side)):
            add(name, i, r)
    return parts, results


def verify(s: Series, items: list[Item]) -> Verification:
    """Measure every item on ``s`` and the every-candle control (no split)."""
    (t,), results = tally(s, items)

    def rec(group: str) -> Record:
        return t.get(group, Tally()).record()

    return Verification(
        patterns=rec("all"),
        by_pattern={
            k.removeprefix("pattern:"): v.record()
            for k, v in sorted(t.items())
            if k.startswith("pattern:")
        },
        by_score=[rec(f"score:{i}") for i in range(MAX_SCORE + 1)],
        first=rec("first"),
        double=rec("double"),
        baseline_long=rec("base:long"),
        baseline_short=rec("base:short"),
        candles=len(s),
        open=sum(1 for r in results if r.outcome is None),
        results=results,
    )
