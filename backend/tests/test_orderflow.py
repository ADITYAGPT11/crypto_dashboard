"""Order flow (M10): tick reduction, footprints, profiles, detectors, the confirmation model.

Invariants as for the candle detectors: no look-ahead, symmetry (bearish = bullish rule on the
mirrored footprint), determinism; plus exact volume accounting from trades to bars.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pytest

from greenmtm.analysis import confirmation as cm
from greenmtm.analysis.engine import analyze_orderflow
from greenmtm.analysis.orderflow import detect, imbalances, runs
from greenmtm.analysis.profile import nodes, session_infos, value_area
from greenmtm.orderflow.footprint import Footprint, FpBar, build, mirror
from greenmtm.orderflow.ticks import (
    DayData,
    Trades,
    build_day,
    group_trades,
    infer_tick,
    parse_aggtrades_csv,
)

DAY0 = date(2026, 11, 1)


def synthetic_trades(day: date, seed: int, n: int = 30_000) -> Trades:
    """A day of trades: a trending random walk at a 0.01 tick, sides following the move."""
    rng = np.random.default_rng(seed)
    start = int(datetime(day.year, day.month, day.day, tzinfo=UTC).timestamp()) * 1000
    t = np.sort(rng.integers(0, 86_400_000, n)) + start
    drift = np.repeat(rng.normal(0, 0.0004, n // 600 + 1), 600)[:n]
    steps = drift + rng.normal(0, 0.0006, n)
    price = np.round(100 * np.exp(np.cumsum(steps)), 2)
    up = np.r_[0.0, np.diff(price)]
    rand = rng.random(n)
    sell = np.where(up < 0, rand < 0.8, np.where(up > 0, rand < 0.2, rand < 0.5))
    qty = np.round(rng.lognormal(0, 1.2, n), 3) + 0.001
    return Trades(t.astype(np.int64), price, qty, sell)


def make_days(k: int = 4, seed: int = 7) -> list[DayData]:
    out: list[DayData] = []
    for i in range(k):
        d = DAY0 + timedelta(days=i)
        out.append(build_day("TEST-USDT", d, synthetic_trades(d, seed + i)))
    return out


@pytest.fixture(scope="module")
def ddays() -> list[DayData]:
    return make_days()


@pytest.fixture(scope="module")
def fp5(ddays: list[DayData]) -> Footprint:
    return build(ddays, "5m")


# ------------------------------------------------------------------------------ ticks


def test_parse_csv_with_and_without_header() -> None:
    body = "1,70.99,22.41,1,3,1795737600004,true\n2,71.00,0.19,4,5,1795737600154,false\n"
    header = (
        "agg_trade_id,price,quantity,first_trade_id,last_trade_id,transact_time,is_buyer_maker\n"
    )
    for raw in (body, header + body):
        t = parse_aggtrades_csv(raw.encode())
        assert len(t) == 2
        assert t.sell.tolist() == [True, False]
        assert t.price.tolist() == [70.99, 71.0]
        assert infer_tick(t.price) == pytest.approx(0.01)


def test_day_keeps_every_unit_of_volume() -> None:
    tr = synthetic_trades(DAY0, 3)
    d = build_day("TEST-USDT", DAY0, tr)
    assert d.bid.sum() == pytest.approx(tr.qty[tr.sell].sum())
    assert d.ask.sum() == pytest.approx(tr.qty[~tr.sell].sum())
    assert d.trades.sum() == len(tr)


def test_one_taker_order_across_prices_is_one_group() -> None:
    t = Trades(
        np.array([1, 1, 1, 2, 2], dtype=np.int64),
        np.array([10.0, 10.01, 10.02, 10.0, 9.99]),
        np.array([1.0, 2.0, 3.0, 1.0, 1.0]),
        np.array([False, False, False, True, True]),
    )
    _, gp, gq, gs, lo, hi = group_trades(t)
    assert gq.tolist() == [6.0, 2.0]
    assert gs.tolist() == [False, True]
    assert (lo[0], hi[0]) == (10.0, 10.02)
    assert gp[0] == pytest.approx((10 + 2 * 10.01 + 3 * 10.02) / 6)


# -------------------------------------------------------------------------- footprints


@pytest.mark.parametrize("bt", ["1m", "5m", "1h", "vol"])
def test_bars_keep_volume_and_rows_inside_the_range(ddays: list[DayData], bt: str) -> None:
    fp = build(ddays, bt)  # type: ignore[arg-type]
    total = sum(float(d.bid.sum() + d.ask.sum()) for d in ddays)
    assert sum(b.volume for b in fp.bars) == pytest.approx(total)
    for b in fp.bars:
        assert b.rows[0] * fp.step <= b.l + 1e-9
        assert (b.rows[-1] + 1) * fp.step >= b.h - 1e-9
        assert b.dmin <= 0 <= b.dmax
        assert np.all(np.diff(b.rows) > 0)
    assert [b.t for b in fp.bars] == sorted({b.t for b in fp.bars})


def test_volume_bars_reach_their_size(ddays: list[DayData]) -> None:
    fp = build(ddays, "vol")
    assert fp.bar_volume > 0
    assert all(b.volume >= fp.bar_volume for b in fp.bars[:-1])


def test_mirror_twice_is_identity(fp5: Footprint) -> None:
    back = mirror(mirror(fp5))
    for a, b in zip(fp5.bars, back.bars, strict=True):
        assert (a.o, a.h, a.l, a.c) == (b.o, b.h, b.l, b.c)
        assert a.rows.tolist() == b.rows.tolist()
        assert a.bid.tolist() == b.bid.tolist()


# ---------------------------------------------------------------------------- profiles


def test_value_area_grows_from_the_poc() -> None:
    v = np.array([1, 2, 10, 30, 12, 3, 1], dtype=float)
    p, lo, hi = value_area(v)
    assert p == 3
    assert v[lo : hi + 1].sum() >= 0.7 * v.sum()
    assert (lo, hi) == (3, 4)  # 30 + 12 = 42 of 59 already passes 70%


def test_nodes_find_peaks_and_valleys() -> None:
    v = np.array([5, 5, 5, 20, 5, 5, 5, 1, 5, 5, 5], dtype=float)
    hvn, lvn = nodes(v, sensitivity=2)
    assert 3 in hvn
    assert 7 in lvn


def test_sessions_have_a_state_after_the_first(fp5: Footprint) -> None:
    infos = session_infos(fp5)
    assert len(infos) == 4
    assert infos[0].state == "unknown"
    assert all(i.state in ("balance", "imbalanceUp", "imbalanceDown") for i in infos[1:])
    for i in infos:
        assert i.profile.val <= i.profile.poc <= i.profile.vah


# --------------------------------------------------------------------------- detectors


def _bar(
    t: int, rows: Sequence[tuple[int, float, float]], ohlc: tuple[float, float, float, float]
) -> FpBar:
    r = np.array([x[0] for x in rows], dtype=np.int64)
    o, h, lo, c = ohlc
    return FpBar(
        t, t + 300_000, o, h, lo, c, r,
        np.array([x[1] for x in rows]), np.array([x[2] for x in rows]),
        np.ones(len(rows), dtype=np.int64), 0.0, 0.0, 0.0,
    )  # fmt: skip


def test_diagonal_imbalance_and_stacks() -> None:
    b = _bar(0, [(10, 1, 2), (11, 1, 9), (12, 1, 9), (13, 2, 9), (14, 0, 1)], (1, 1.5, 1, 1.4))
    buys, sells = imbalances(b, 3.0, 3.0)
    assert buys == [11, 12, 13]  # 9 >= 3 x the bid one row lower; rows 10 and 14 below the floor
    assert runs(buys, 3) == [(11, 13)]
    assert sells == []


def test_absorption_on_a_crafted_low() -> None:
    bars: list[FpBar] = []
    for i in range(25):
        p = 100 + (i % 3)
        bars.append(_bar(i * 300_000, [(p, 5, 5), (p + 1, 5, 5)], (p, p + 2, p, p + 1)))
    # Spike: heavy selling at the low rows (100-101), close near the top: someone absorbed it.
    rows = [(100, 60, 5), (101, 40, 5), (102, 5, 10), (103, 3, 6)]
    bars.append(_bar(25 * 300_000, rows, (102, 104, 100, 103.5)))
    fp = Footprint(bars, 1.0, 1.0, "5m", 0.0)
    sig, _ = detect(fp)
    kinds = {(s.kind, s.direction, s.bar) for s in sig}
    assert ("absorption", "long", 25) in kinds
    assert ("trapped", "long", 25) in kinds


# --------------------------------------------------------------------------- invariants


def _key(s: object) -> tuple[object, ...]:
    return (s.kind, s.direction, s.bar, s.known, round(s.price, 6))  # type: ignore[attr-defined]


def test_symmetry_bearish_is_the_mirrored_bullish_rule(fp5: Footprint) -> None:
    sig, _ = detect(fp5)
    msig, _ = detect(mirror(fp5))
    flipped = sorted(
        (s.kind, "short" if s.direction == "long" else "long", s.bar, s.known, round(-s.price, 6))
        for s in msig
    )
    assert sorted(map(_key, sig)) == flipped
    assert any(s.direction == "long" for s in sig)
    assert any(s.direction == "short" for s in sig)


def test_no_look_ahead(fp5: Footprint) -> None:
    sig, _ = detect(fp5)
    for cut in (120, 400, 700):
        psig, _ = detect(replace(fp5, bars=fp5.bars[: cut + 1]))
        a = sorted(_key(s) for s in sig if s.known <= cut)
        b = sorted(_key(s) for s in psig if s.known <= cut)
        assert a == b


def test_deterministic(ddays: list[DayData]) -> None:
    a = analyze_orderflow(build(ddays, "5m"), ddays)
    b = analyze_orderflow(build(ddays, "5m"), ddays)
    assert [_key(s) for s in a.signals] == [_key(s) for s in b.signals]
    assert a.model.confirmed == b.model.confirmed


# ------------------------------------------------------------------------ the model


def test_model_checks_run_in_order_and_record_is_honest(ddays: list[DayData]) -> None:
    a = analyze_orderflow(build(ddays, "5m"), ddays)
    assert a.model.items
    for c in a.model.items:
        assert [k.id for k in c.checks][:3] == ["context", "arrival", "reaction"]
        assert c.confirmed == (len(c.checks) == 4 and all(k.passed for k in c.checks))
        assert (c.outcome is not None) == c.confirmed
        if c.confirmed:
            assert c.stop is not None
            assert c.entry is not None
            assert (c.stop < c.entry) if c.direction == "long" else (c.stop > c.entry)
    r = a.model.confirmed
    assert r.n == sum(1 for c in a.model.items if c.outcome in ("win", "loss"))
    assert 0 <= r.low <= r.high <= 1


def test_wilson() -> None:
    lo, hi = cm.wilson(36, 95)
    assert lo == pytest.approx(0.288, abs=0.002)
    assert hi == pytest.approx(0.479, abs=0.002)
    assert cm.wilson(0, 0) == (0.0, 1.0)


def test_model_knows_its_answer_without_later_bars(ddays: list[DayData]) -> None:
    fp = build(ddays, "5m")
    full = analyze_orderflow(fp, ddays)
    cut = len(fp.bars) - 150
    part = analyze_orderflow(replace(fp, bars=fp.bars[: cut + 1]), ddays)

    def key(c: cm.Confirmation) -> tuple[object, ...]:
        return (c.bar, c.direction, c.level.kind, round(c.level.price, 6), c.score)

    # Levels come from completed earlier sessions only; stack zones are left out because their
    # "broken" status is set by later bars.
    a = {key(c) for c in full.model.items if c.known <= cut and c.level.kind != "stack"}
    b = {
        key(c)
        for c in part.model.items
        if c.known <= cut and c.level.kind != "stack" and not c.waiting
    }
    assert a == b
    # At the live edge an open window waits instead of failing.
    assert all(c.checks[2].detail.startswith("waiting") for c in part.model.items if c.waiting)
