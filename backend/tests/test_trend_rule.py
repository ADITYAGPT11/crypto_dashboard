"""The 4h trend rule the paper test trades (``analysis/trend_rule.py``): no look-ahead, the mirror
twin, scale invariance, and the exit order (stop first, gaps at the open, the time limit)."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from greenmtm.analysis.trend_rule import PARAMS, Entry, Exit, Params, exit_of, net_r, trades
from greenmtm.common.series import Series, mirror

from .helpers import candles, random_walk

WALKS = [random_walk(seed, n=1500, tf="4h") for seed in (1, 2, 3, 4, 5)]
FREE = Params(fee=0.0, slip=0.0)


def _key(t: list[tuple[Entry, Exit | None]]) -> list[tuple[int, int]]:
    return [(e.index, e.direction) for e, _ in t]


def test_random_walks_trade_both_ways() -> None:
    got = [t for s in WALKS for t in trades(s)]
    assert len(got) >= 10
    assert {e.direction for e, _ in got} == {1, -1}
    for e, x in got:
        assert e.risk >= PARAMS.min_stop_atr * e.atr * 0.999
        assert e.direction * (e.target - e.price) == pytest.approx(PARAMS.rr * e.risk)
        if x is not None:
            assert 0 < x.index - e.index <= PARAMS.max_bars


@pytest.mark.parametrize("s", WALKS, ids=lambda s: str(int(s.close[-1])))
def test_no_look_ahead(s: Series) -> None:
    """A trade entered on candle i is found, identically, with only candles 0..i; its exit
    with only candles 0..exit."""
    full = trades(s)
    for e, x in full:
        head = trades(s.head(e.index + 1))
        assert head and head[-1][0] == e and head[-1][1] is None
        if x is not None:
            upto = trades(s.head(x.index + 1))
            assert upto[-1] == (e, x)


@pytest.mark.parametrize("s", WALKS, ids=lambda s: str(int(s.close[-1])))
def test_short_side_is_the_mirrored_long_rule(s: Series) -> None:
    a, b = trades(s, FREE), trades(mirror(s), FREE)
    assert [(i, -d) for i, d in _key(a)] == _key(b)
    for (ea, xa), (eb, xb) in zip(a, b, strict=True):
        assert (xa is None) == (xb is None)
        if xa is not None and xb is not None:
            assert (xa.index, xa.reason) == (xb.index, xb.reason)
            assert net_r(ea, xa.price, FREE) == pytest.approx(net_r(eb, xb.price, FREE))


def test_scale_invariant() -> None:
    s = WALKS[0]
    k = 1000.0
    big = dataclasses.replace(s, open=s.open * k, high=s.high * k, low=s.low * k, close=s.close * k)
    assert _key(trades(s)) == _key(trades(big))


def _entry(d: int = 1) -> Entry:
    return Entry(0, d, 0, 100.0, 10.0, 100.0, 100.0 - d * 10.0, 100.0 + d * 30.0)


def test_stop_counts_first_when_a_candle_reaches_both() -> None:
    s = candles([(100, 101, 99, 100), (100, 131, 89, 120)])
    x = exit_of(s, 0, 1, 90.0, 130.0)
    assert x is not None and x.reason == "stop" and x.index == 1
    assert x.price == pytest.approx(90.0 * (1 - PARAMS.slip))


def test_gaps_fill_at_the_open() -> None:
    down = candles([(100, 101, 99, 100), (85, 86, 84, 85)])
    x = exit_of(down, 0, 1, 90.0, 130.0)
    assert x is not None and x.reason == "stop" and x.price == pytest.approx(85 * (1 - PARAMS.slip))
    up = candles([(100, 101, 99, 100), (140, 141, 139, 140)])
    y = exit_of(up, 0, 1, 90.0, 130.0)
    assert y is not None and y.reason == "target" and y.price == 140


def test_time_limit_closes_a_stale_trade() -> None:
    rows = [(100.0, 101.0, 99.0, 100.0)] * (PARAMS.max_bars + 5)
    s = candles(rows)
    x = exit_of(s, 0, 1, 90.0, 130.0)
    assert x is not None and x.reason == "time" and x.index == PARAMS.max_bars
    assert exit_of(s.head(PARAMS.max_bars), 0, 1, 90.0, 130.0) is None


def test_net_r_counts_fees() -> None:
    e = _entry()
    assert net_r(e, 130.0, FREE) == pytest.approx(3.0)
    assert net_r(e, 130.0) == pytest.approx(3.0 - PARAMS.fee * 230.0 / 10.0)
    assert net_r(_entry(-1), 70.0, FREE) == pytest.approx(3.0)


def test_short_series_has_no_trades() -> None:
    assert trades(WALKS[0].head(100)) == []
    assert np.isfinite([e.price for s in WALKS for e, _ in trades(s)]).all()
