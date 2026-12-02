"""The wall record (``analysis/wall_record.py``): touches, outcomes, controls, mirror twin."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from greenmtm.analysis.wall_record import (
    HORIZON,
    Touch,
    WallSnap,
    grid_step,
    known_walls,
    measure,
)
from greenmtm.common.series import Series, mirror

BAR = 300_000
T0 = 1_796_000_000_000


def series(hlc: Sequence[tuple[float, float, float]]) -> Series:
    """Bars from (high, low, close); 20 flat warm-up bars first so ATR = 2 at the start."""
    warm = [(101.0, 99.0, 100.0)] * 20
    rows = [*warm, *hlc]
    n = len(rows)
    h = np.array([r[0] for r in rows])
    lo = np.array([r[1] for r in rows])
    c = np.array([r[2] for r in rows])
    o = np.concatenate([[c[0]], c[:-1]])
    t = T0 + BAR * np.arange(n, dtype=np.int64)
    return Series("X-USDT", "5m", t, o, h, lo, c, np.ones(n))


def snaps(s: Series, call: float | None, put: float | None) -> list[WallSnap]:
    """A fresh snapshot at every bar open (the engine polls once a minute)."""
    return [WallSnap(int(t), call, put) for t in s.open_time.tolist()]


def at_wall(touches: list[Touch]) -> list[Touch]:
    return [x for x in touches if x.wall]


def test_grid_step() -> None:
    assert grid_step(60_000) == 1000
    assert grid_step(1_700) == 20
    assert grid_step(72) == 1
    assert grid_step(0.94) == 0.01


def test_call_wall_held_then_broke() -> None:
    # Up into 104 (ATR ~2, touch tolerance 0.2), back down to <= 102: held.
    held = series([(102, 100, 101.5), (104, 101, 103), (103, 101.5, 102), (102.5, 101.9, 102)])
    r = measure(held, snaps(held, 104, None))
    (t,) = at_wall(r.touches)
    assert (t.side, t.level, t.outcome) == ("call", 104, "held")
    assert (r.walls.n, r.walls.wins) == (1, 1)
    # Same touch, then through 106 first: broke.
    broke = series([(102, 100, 101.5), (104, 101, 103), (106.5, 103, 106)])
    (t,) = at_wall(measure(broke, snaps(broke, 104, None)).touches)
    assert t.outcome == "broke"


def test_touch_bar_counts_only_the_break() -> None:
    # The touch bar spans 101..104: its low is not a "held" (it may come first).
    s = series(
        [(102, 100, 101.9), (104, 99, 103.5), (103.9, 103, 103.5)] + [(103.9, 103, 103.5)] * 60
    )
    (t,) = at_wall(measure(s, snaps(s, 104, None)).touches)
    assert t.outcome is None


def test_both_sides_in_one_bar_is_a_break() -> None:
    s = series([(102, 100, 101.5), (104, 101, 103), (107, 101, 104)])
    (t,) = at_wall(measure(s, snaps(s, 104, None)).touches)
    assert t.outcome == "broke"


def test_unresolved_after_the_horizon() -> None:
    flat = [(103.9, 103.1, 103.5)] * (HORIZON + 5)
    s = series([(102, 100, 101.5), (104, 101, 103.5), *flat])
    r = measure(s, snaps(s, 104, None))
    (t,) = at_wall(r.touches)
    assert t.outcome is None and r.walls.n == 0 and r.open == 1


def test_no_wall_known_no_touch() -> None:
    """A snapshot after the touch bar opened, or a stale one, is not used (no look-ahead)."""
    s = series([(102, 100, 101.5), (104, 101, 103), (103, 101.5, 102), (102.5, 101.9, 102)])
    touch_open = int(s.open_time[21])
    late = [WallSnap(touch_open + 1, 104, None)]
    assert at_wall(measure(s, late).touches) == []
    stale = [WallSnap(touch_open - 6 * 60_000, 104, None)]
    assert known_walls(s, stale, "call")[21] is None


def test_controls_are_other_round_levels() -> None:
    s = series([(102, 100, 101.5), (104, 101, 103), (103, 101.5, 102), (102.5, 101.9, 102)])
    r = measure(s, snaps(s, 104.5, None))  # wall off the grid (step 1)
    ctrl = {x.level for x in r.touches if not x.wall and x.side == "call"}
    assert {102.0, 103.0, 104.0} <= ctrl
    assert all(x.level != 104.5 for x in r.touches if not x.wall)


def test_put_side_is_the_mirrored_call_rule() -> None:
    s = series([(102, 100, 101.5), (104, 101, 103), (103, 101.5, 102), (102.5, 101.9, 102)])
    up = measure(s, snaps(s, 104, None))
    m = mirror(s)
    down = measure(m, snaps(m, None, -104))
    assert sorted(
        (x.t, x.level, x.wall, x.outcome or "") for x in up.touches if x.side == "call"
    ) == sorted((x.t, -x.level, x.wall, x.outcome or "") for x in down.touches if x.side == "put")
    assert (down.put.n, down.put.wins) == (up.call.n, up.call.wins)


def test_one_touch_at_a_time_per_level() -> None:
    # Two quick pokes at 104 while the first touch is still unresolved: one touch.
    s = series(
        [(102, 100, 101.5), (104, 101, 103), (103.5, 102.8, 103), (104, 102.9, 103.5)]
        + [(103.9, 103.1, 103.5)] * 3
        + [(103, 101.5, 101.8)]
    )
    assert len(at_wall(measure(s, snaps(s, 104, None)).touches)) == 1
