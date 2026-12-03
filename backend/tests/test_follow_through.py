"""The double confirmation's second step (``analysis/follow_through.py``), clause by clause."""

from __future__ import annotations

from collections.abc import Sequence

from greenmtm.analysis.follow_through import FOLLOW_BARS, MIN_CHECKS, follow_through
from greenmtm.analysis.types import PatternHit
from greenmtm.common.series import Candle, Series, mirror
from greenmtm.common.timeframes import TF_MS

SIGNAL = 25  # the signal candle: high 101, low 99, pattern low (extreme) 95


def series(after: Sequence[tuple[float, float]], total: int | None = None) -> Series:
    """25 flat candles (100, volume 100), the signal candle, then (close, volume) rows."""
    rows = [(100.0, 100.0)] * SIGNAL + [(100.0, 100.0)] + list(after)
    if total is not None:
        rows += [(100.0, 100.0)] * (total - len(rows))
    out = [
        Candle(i * TF_MS["1h"], c, c + 1 if i != SIGNAL else 101, c - 1, c, v)
        for i, (c, v) in enumerate(rows)
    ]
    return Series.from_candles("TEST-USDT", "1h", out)


def hit(long: bool = True) -> PatternHit:
    return PatternHit(
        "doubleBottom" if long else "doubleTop",
        "long" if long else "short",
        SIGNAL,
        100.0 if long else -100.0,
        95.0 if long else -95.0,
        110.0 if long else -110.0,
        10,
        95.0 if long else -95.0,
    )


def test_close_beyond_the_signal_high_on_volume_confirms() -> None:
    s = series([(100.5, 100), (101.5, 200)], total=60)
    f = follow_through(s, hit(), MIN_CHECKS)
    assert f.status == "confirmed" and f.index == SIGNAL + 2
    assert f.level == 101 and f.close == 101.5
    assert f.volume_x is not None and abs(f.volume_x - 2.0) < 1e-9
    assert f.first and f.double


def test_a_wick_through_is_not_a_close() -> None:
    # Highs reach 102 (close + 1) but the close stays at 100.9, below the 101 level.
    s = series([(100.9, 300)] * FOLLOW_BARS, total=60)
    assert follow_through(s, hit(), MIN_CHECKS).status == "lapsed"


def test_a_close_beyond_on_low_volume_does_not_count() -> None:
    s = series([(101.5, 120)] * FOLLOW_BARS, total=60)
    assert follow_through(s, hit(), MIN_CHECKS).status == "lapsed"


def test_a_close_through_the_pattern_extreme_first_invalidates() -> None:
    s = series([(94.0, 100), (101.5, 300)], total=60)
    f = follow_through(s, hit(), MIN_CHECKS)
    assert f.status == "invalid" and f.index == SIGNAL + 1 and not f.double


def test_too_few_candles_after_the_signal_is_waiting() -> None:
    s = series([(100.5, 100)] * 3)
    f = follow_through(s, hit(), MIN_CHECKS)
    assert f.status == "waiting" and f.index is None


def test_a_confirmation_after_the_window_is_too_late() -> None:
    s = series([(100.5, 100)] * FOLLOW_BARS + [(101.5, 300)], total=60)
    assert follow_through(s, hit(), MIN_CHECKS).status == "lapsed"


def test_below_min_checks_is_never_double() -> None:
    s = series([(101.5, 300)], total=60)
    f = follow_through(s, hit(), MIN_CHECKS - 1)
    assert f.status == "confirmed" and not f.first and not f.double


def test_short_is_the_mirror_of_long() -> None:
    for after in ([(101.5, 300)], [(94.0, 100)], [(100.9, 300)] * FOLLOW_BARS):
        s = series(after, total=60)
        a = follow_through(s, hit(True), MIN_CHECKS)
        b = follow_through(mirror(s), hit(False), MIN_CHECKS)
        assert (a.status, a.index, a.volume_x) == (b.status, b.index, b.volume_x)
        assert a.level == -b.level
