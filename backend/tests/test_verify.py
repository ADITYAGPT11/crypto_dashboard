"""Verification (``analysis/verify.py``): first move of 1 ATR, the control, the grouping."""

from __future__ import annotations

import numpy as np

from greenmtm.analysis.engine import analyze
from greenmtm.analysis.verify import HORIZON, Item, first_moves, verify
from greenmtm.common.series import Candle, Series, mirror
from greenmtm.common.timeframes import TF_MS

from .helpers import random_walk, real_eth_4h

START = 30  # after the ATR(14) warm-up


def bars(rows: list[tuple[float, float, float]]) -> Series:
    """(high, low, close) rows after 30 candles ranging 99-101 (ATR 2)."""
    flat = [(101.0, 99.0, 100.0)] * (START + 1)
    out = [Candle(i * TF_MS["1h"], c, h, lo, c, 100.0) for i, (h, lo, c) in enumerate(flat + rows)]
    return Series.from_candles("TEST-USDT", "1h", out)


def one(s: Series, long: bool, start: int = START) -> tuple[str | None, int]:
    r = first_moves(s, np.asarray([start], dtype=np.int64), long)[0]
    return r.outcome, r.bars


def test_up_first_is_reached_for_longs_and_failed_for_shorts() -> None:
    s = bars([(101.0, 99.5, 100.5), (103.0, 100.0, 102.5)] + [(103.0, 101.0, 102.0)] * 30)
    assert one(s, True) == ("reached", 2)
    assert one(s, False) == ("failed", 2)


def test_a_candle_reaching_both_counts_as_failed() -> None:
    s = bars([(103.0, 97.0, 100.0)] + [(101.0, 99.0, 100.0)] * 30)
    assert one(s, True) == ("failed", 1)
    assert one(s, False) == ("failed", 1)


def test_neither_side_within_the_horizon_is_open() -> None:
    s = bars([(101.0, 99.0, 100.0)] * (HORIZON + 5))
    assert one(s, True) == (None, HORIZON)


def test_the_end_of_the_series_is_open_not_failed() -> None:
    s = bars([(101.0, 99.0, 100.0)] * 3)
    assert one(s, True)[0] is None


def test_nothing_after_the_horizon_matters() -> None:
    quiet = [(101.0, 99.0, 100.0)] * HORIZON
    a = bars([*quiet, (110.0, 99.0, 109.0)])
    b = bars([*quiet, (101.0, 90.0, 91.0)])
    assert one(a, True) == one(b, True) == (None, HORIZON)


def test_short_is_the_mirror_of_long() -> None:
    s = random_walk(7)
    k = np.arange(len(s), dtype=np.int64)
    assert first_moves(s, k, True) == first_moves(mirror(s), k, False)


def test_groups_and_double_start_from_the_follow_through() -> None:
    s = bars([(101.0, 99.5, 100.5), (103.0, 100.0, 102.5)] + [(103.0, 101.0, 102.0)] * 30)
    items = [
        Item(START, True, "x|long", 5, True, None),
        Item(START, False, "y|short", 2, False, None),
        # Double confirmed at the candle after the rise: flat afterwards, so still open.
        Item(START, True, "x|long", 4, True, START + 2),
    ]
    v = verify(s, items)
    assert (v.patterns.n, v.patterns.wins) == (3, 2)
    assert (v.by_pattern["x|long"].n, v.by_pattern["x|long"].wins) == (2, 2)
    assert (v.by_pattern["y|short"].n, v.by_pattern["y|short"].wins) == (1, 0)
    assert (v.first.n, v.first.wins) == (2, 2)
    assert v.double.n == 0
    assert [r.n for r in v.by_score] == [0, 0, 1, 0, 1, 1, 0]
    assert v.break_even == 0.5 and v.open == 0
    assert v.baseline_long.n > 0 and v.baseline_short.n > 0


def test_records_on_real_candles_are_consistent() -> None:
    a = analyze(real_eth_4h().tail(1200))
    v = a.verification
    assert len(v.results) == len(a.occurrences)
    assert v.patterns.n + v.open == len(a.occurrences)
    assert sum(r.n for r in v.by_score) == v.patterns.n
    assert sum(r.n for r in v.by_pattern.values()) == v.patterns.n
    assert v.double.n <= sum(o.follow.double for o in a.occurrences)
    for r in (v.patterns, v.first, v.double, v.baseline_long, v.baseline_short):
        assert 0 <= r.low <= r.high <= 1 and r.wins <= r.n
