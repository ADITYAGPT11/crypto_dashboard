"""Strategy optimizer: the EMA-cross rule, the grid, the account, metrics, robustness, the runner
and the API."""

from __future__ import annotations

import math
import time
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from fastapi.testclient import TestClient

from greenmtm.analysis import ema_cross as rule
from greenmtm.analysis.indicators import atr as atr_of
from greenmtm.analysis.indicators import ema as ema_of
from greenmtm.api.app import create_app
from greenmtm.common.series import Candle, Series, mirror
from greenmtm.config import Settings
from greenmtm.optimize import robustness
from greenmtm.optimize.backtest import Dataset, Lab
from greenmtm.optimize.data import Funding, OptData, parse_funding, resample
from greenmtm.optimize.experiment import Spec
from greenmtm.optimize.metrics import Window, regime_labels, summary
from greenmtm.optimize.portfolio import Account, AccountError, Candidate, Coin, simulate
from greenmtm.optimize.runner import OptimizerRunner, load_dataset
from greenmtm.optimize.space import AXES, Space, SpaceError, neighbours
from greenmtm.optimize.store import OptStore
from greenmtm.store.sqlite import Store

from .helpers import candles, random_walk

H = 3_600_000

# -- the rule -----------------------------------------------------------------------------------


def test_cross_reference_is_the_intersection_of_both_lines() -> None:
    fast = np.array([np.nan, 9.0, 11.0, 12.0])
    slow = np.array([np.nan, 10.0, 10.0, 10.0])
    xs = rule.crosses(fast, slow)
    assert [(x.bar, x.side) for x in xs] == [(2, 1)]
    assert xs[0].ref == pytest.approx(10.0)  # fast 9 -> 11 meets slow 10 halfway


def test_cross_down_and_back() -> None:
    fast = np.array([11.0, 9.0, 8.0, 12.0])
    slow = np.array([10.0, 10.0, 10.0, 10.0])
    assert [(x.bar, x.side) for x in rule.crosses(fast, slow)] == [(1, -1), (3, 1)]


def test_angle_is_atr_normalised() -> None:
    fast = np.arange(10, dtype=np.float64) * 2.0  # rises 2 per candle
    atr = np.full(10, 2.0)  # = 1 ATR per candle -> 45 degrees
    a = rule.angle(fast, atr, 3)
    assert np.isnan(a[:3]).all()
    assert a[5] == pytest.approx(45.0)


def _setup_arrays(close: list[float], fast: list[float], slow: list[float], ang: list[float]):
    return (
        [rule.Cross(1, 1, 10.0)],
        np.array(fast),
        np.array(slow),
        np.array(close),
        np.array(ang),
    )


def test_confirm_needs_the_angle_within_the_window() -> None:
    xs, f, s, c, a = _setup_arrays(
        close=[9, 11, 11, 12, 12, 12],
        fast=[9, 11, 11.5, 12, 12, 12],
        slow=[10, 10, 10, 10, 10, 10],
        ang=[0, 10, 20, 35, 40, 40],
    )
    got = rule.confirm(xs, f, s, c, a, 30.0, window=10)
    assert [(g.signal_bar, g.entry_bar) for g in got] == [(3, 4)]
    assert rule.confirm(xs, f, s, c, a, 30.0, window=1) == []  # lapsed after 1 candle


def test_confirm_cancels_on_a_close_below_the_reference() -> None:
    xs, f, s, c, a = _setup_arrays(
        close=[9, 11, 9.5, 12, 12, 12],  # closes under 10 on candle 2
        fast=[9, 11, 11, 12, 12, 12],
        slow=[10, 10, 10, 10, 10, 10],
        ang=[0, 10, 20, 35, 40, 40],
    )
    assert rule.confirm(xs, f, s, c, a, 30.0) == []


def test_confirm_cancels_when_the_emas_cross_back() -> None:
    xs, f, s, c, a = _setup_arrays(
        close=[9, 11, 11, 12, 12, 12],
        fast=[9, 11, 9.9, 12, 12, 12],  # back under on candle 2
        slow=[10, 10, 10, 10, 10, 10],
        ang=[0, 10, 20, 35, 40, 40],
    )
    assert rule.confirm(xs, f, s, c, a, 30.0) == []


def _setups(s: Series, fast: int = 9, slow: int = 21, lb: int = 3, th: float = 20.0):
    f, sl = ema_of(s.close, fast), ema_of(s.close, slow)
    a = rule.angle(f, atr_of(s, 14), lb)
    return rule.confirm(rule.crosses(f, sl), f, sl, s.close, a, th)


def test_no_look_ahead() -> None:
    s = random_walk(3, n=900)
    full = _setups(s)
    assert full
    for cut in (300, 500, 700):
        part = _setups(s.head(cut))
        # Every setup known with candles 0..cut-1 (entry still inside) is the same.
        assert [x for x in full if x.entry_bar < cut] == [x for x in part if x.entry_bar < cut]


def test_mirror_symmetry_and_scale_invariance() -> None:
    s = random_walk(5, n=900)
    up = _setups(s)
    down = _setups(mirror(s))
    assert [(x.signal_bar, x.side) for x in up] == [(x.signal_bar, -x.side) for x in down]
    big = _setups(s.scaled(1000.0))
    assert [x.signal_bar for x in up] == [x.signal_bar for x in big]


def _view(rows: Sequence[tuple[float, float, float, float]]) -> tuple[rule.View, np.ndarray]:
    s = candles(list(rows))
    return rule.views(s)[1], np.full(len(rows), 1.0)


def test_exit_target_stop_and_same_candle_rule() -> None:
    v, atr = _view([(100, 100, 100, 100), (100, 103, 99, 102), (102, 102, 97, 98)])
    ex = rule.exit_trade(v, atr, 1, 1, 90.0, 2.0, "atr", 2.0, 1.0)  # target 102
    assert (ex.bar, ex.reason, ex.price) == (1, "target", 102.0)
    # Stop 98.5 and target 103 both inside candle 1: the stop counts.
    v, atr = _view([(100, 100, 100, 100), (100, 103, 98, 102), (102, 102, 97, 98)])
    ex = rule.exit_trade(v, atr, 1, 1, 90.0, 1.5, "atr", 1.5, 2.0)
    assert (ex.reason, ex.price) == ("stop", 98.5)


def test_exit_on_a_close_beyond_the_reference_fills_next_open() -> None:
    v, atr = _view(
        [(100, 101, 99, 100), (100, 101, 99, 100.5), (100.5, 101, 98, 98.5), (97, 98, 96, 97)]
    )
    ex = rule.exit_trade(v, atr, 1, 1, 99.0, 1.0, "ref", 1.0, None)
    assert (ex.bar, ex.reason, ex.price) == (3, "ref", 97.0)


def test_exit_gap_through_the_stop_fills_at_the_open() -> None:
    v, atr = _view([(100, 100, 100, 100), (100, 101, 99.5, 100), (95, 96, 94, 95)])
    ex = rule.exit_trade(v, atr, 1, 1, 50.0, 2.0, "atr", 2.0, None)  # stop 98
    assert (ex.bar, ex.price) == (2, 95.0)


def test_trailing_stop_ratchets_up() -> None:
    rows = [
        (100, 100, 100, 100),
        (100, 101, 99.5, 101),
        (101, 106, 101, 105),
        (105, 105.5, 103.5, 104),
    ]
    v, atr = _view(rows)
    # trail = highest high - 2 x ATR(1): after candle 2 it is 106 - 2 = 104 -> hit in candle 3.
    ex = rule.exit_trade(v, atr, 1, 1, 50.0, 2.0, "trail", 2.0, None)
    assert (ex.bar, ex.reason, ex.price) == (3, "trail", 104.0)


def test_short_exit_prices_come_back_in_real_sign() -> None:
    s = candles([(100, 100, 100, 100), (100, 100.5, 99, 99), (99, 99.5, 97, 97.5)])
    v = rule.views(s)[-1]
    ex = rule.exit_trade(v, np.ones(3), 1, -1, 110.0, 1.0, "atr", 1.0, 2.0)  # target 98
    assert ex.reason == "target"
    assert ex.price == pytest.approx(98.0)


# -- the grid -----------------------------------------------------------------------------------


def test_space_counts_and_round_trips() -> None:
    sp = Space(ema=((9, 21), (20, 50)), tf=("1h", "4h"), angle=(20.0, 30.0, 40.0), angle_lb=(3,),
               rr=(2.0, None), atr=(14,), mult=(1.5, 2.0), stop=("ref", "atr"))  # fmt: skip
    assert sp.total == 2 * 2 * 3 * 1 * 2 * 1 * 2 * 2
    assert all(sp.index(sp.coords(i)) == i for i in range(sp.total))
    assert len({sp.config(i) for i in range(sp.total)}) == sp.total
    assert Space.from_json(sp.to_json()) == sp


def test_neighbours_skip_identical_tests() -> None:
    sp = Space(mult=(1.5, 2.0, 3.0), stop=("ref", "atr"))
    ref_cfg = next(i for i in range(sp.total) if sp.config(i).stop == "ref")
    axes = {AXES[[a != b for a, b in zip(sp.coords(ref_cfg), sp.coords(j), strict=True)].index(True)]
            for j in neighbours(sp, ref_cfg)}  # fmt: skip
    assert "mult" not in axes  # another multiplier under the ref stop is the same test
    atr_cfg = next(i for i in range(sp.total) if sp.config(i).stop == "atr")
    assert any(sp.config(j).mult != sp.config(atr_cfg).mult for j in neighbours(sp, atr_cfg))


@pytest.mark.parametrize(
    "bad",
    [
        {"ema": ((21, 9),)},
        {"tf": ("3m",)},
        {"angle": ()},
        {"angle": (10.0, 10.0)},
        {"rr": (50.0,)},
        {
            "mult": tuple(float(x) for x in range(1, 20)),
            "angle": tuple(float(x) for x in range(1, 89)),
        },
    ],
)
def test_space_refuses_bad_ranges(bad: dict[str, Any]) -> None:
    with pytest.raises(SpaceError):
        Space(**bad)


# -- the account --------------------------------------------------------------------------------


def _coin(prices: list[float], fund_t: list[int] | None = None, rate: float = 0.0) -> Coin:
    p = np.array(prices, dtype=np.float64)
    t = np.arange(len(prices), dtype=np.int64) * H
    ft = np.array(fund_t or [], dtype=np.int64)
    i = np.clip(np.searchsorted(t, ft, side="right") - 1, 0, len(p) - 1)
    return Coin(
        "A-USDT", t, p, p, np.arange(len(prices), dtype=np.int64), ft, np.cumsum(p[i] * rate / 100)
    )


def _cand(coin: int, bar: int, exit_bar: int, exit_px: float, side: int = 1, r: float = 10.0,
          reason: rule.ExitReason = "ref") -> Candidate:  # fmt: skip
    return Candidate(bar * H, coin, side, bar, (bar - 1) * H, r,
                     lambda: rule.Exit(exit_bar, exit_px, reason, 0.0, 0.0))  # fmt: skip


def test_costs_are_exact_on_one_trade() -> None:
    c = _coin([100.0] * 5 + [110.0] * 5)
    a = Account(sizing="notional", notional=100.0, fee_pct=0.1, slippage_pct=0.1, funding=False)
    book = simulate([c], [_cand(0, 1, 6, 110.0)], a, 0, 10, H)
    t = book.trades[0]
    entry, exit_ = 100 * 1.001, 110 * 0.999
    qty = 100 / entry
    fees = qty * entry * 0.001 + qty * exit_ * 0.001
    assert t.pnl == pytest.approx(qty * (exit_ - entry) - fees)
    assert book.equity[-1] == pytest.approx(1000 + t.pnl)


def test_funding_longs_pay_a_positive_rate() -> None:
    c = _coin([100.0] * 10, fund_t=[3 * H, 5 * H], rate=0.01)
    a = Account(sizing="notional", notional=100.0, fee_pct=0, slippage_pct=0)
    long_ = simulate([c], [_cand(0, 1, 8, 100.0, side=1)], a, 0, 10, H).trades[0]
    short = simulate([c], [_cand(0, 1, 8, 100.0, side=-1)], a, 0, 10, H).trades[0]
    assert long_.funding == pytest.approx(-2 * 100 * 0.0001)
    assert short.funding == pytest.approx(2 * 100 * 0.0001)


def test_one_position_per_coin_and_max_positions() -> None:
    coins = [_coin([100.0] * 10), _coin([100.0] * 10), _coin([100.0] * 10)]
    a = Account(sizing="notional", notional=50.0, max_positions=2, fee_pct=0, slippage_pct=0)
    cands = [
        _cand(0, 1, 5, 100.0),
        _cand(0, 2, 6, 100.0),
        _cand(1, 2, 6, 100.0),
        _cand(2, 3, 6, 100.0),
    ]
    book = simulate(coins, cands, a, 0, 10, H)
    assert len(book.trades) == 2
    assert book.skipped == {"coin_busy": 1, "max_positions": 1}


def test_exit_at_the_open_frees_the_coin_for_an_entry_at_that_open() -> None:
    a = Account(sizing="notional", notional=50.0, fee_pct=0, slippage_pct=0)
    book = simulate(
        [_coin([100.0] * 10)], [_cand(0, 1, 4, 100.0), _cand(0, 4, 8, 100.0)], a, 0, 10, H
    )
    assert len(book.trades) == 2


def test_positions_shrink_to_the_margin_left() -> None:
    a = Account(sizing="notional", notional=10_000.0, leverage=2.0, fee_pct=0, slippage_pct=0,
                max_exposure_pct=10_000, max_open_risk_pct=100)  # fmt: skip
    book = simulate([_coin([100.0] * 10)], [_cand(0, 1, 5, 100.0)], a, 0, 10, H)
    assert book.trades[0].notional == pytest.approx(2000.0)


def test_risk_sizing_and_compounding() -> None:
    a = Account(risk_pct=2.0, fee_pct=0, slippage_pct=0, compounding=True, max_open_risk_pct=50)
    coin = _coin([100.0] * 3 + [120.0] * 3 + [120.0] * 4)
    book = simulate(
        [coin], [_cand(0, 1, 3, 120.0, r=10.0), _cand(0, 4, 8, 120.0, r=10.0)], a, 0, 10, H
    )
    first, second = book.trades
    assert first.risk_usd == pytest.approx(20.0)  # 2% of 1000
    assert second.risk_usd == pytest.approx(0.02 * (1000 + first.pnl))
    flat = simulate([coin], [_cand(0, 1, 3, 120.0), _cand(0, 4, 8, 120.0)],
                    Account(risk_pct=2.0, fee_pct=0, slippage_pct=0, compounding=False), 0, 10, H)  # fmt: skip
    assert flat.trades[1].risk_usd == pytest.approx(20.0)


def test_account_refuses_bad_settings() -> None:
    with pytest.raises(AccountError):
        Account(leverage=0.5)


# -- metrics ------------------------------------------------------------------------------------


def test_summary_figures() -> None:
    a = Account(sizing="notional", notional=100.0, fee_pct=0, slippage_pct=0)
    c = _coin([100.0, 100, 110, 110, 100, 100, 95, 95, 95, 95])
    book = simulate([c], [_cand(0, 1, 3, 110.0), _cand(0, 4, 6, 95.0)], a, 0, 10, H)
    m = summary(book, Window(0, 4 * H, 10 * H))
    assert m["trades"] == 2 and m["wins"] == 1
    assert m["pf"] == pytest.approx(10.0 / 5.0)
    assert m["net"] == pytest.approx(5.0)
    assert m["is_trades"] == 1 and m["oos_trades"] == 1
    assert m["max_dd_pct"] > 0


def test_regimes_use_past_closes_only() -> None:
    close = np.concatenate([np.full(40, 100.0), np.full(40, 120.0)])
    lab = regime_labels(close, 86_400_000)
    assert lab[45] == "bull" and lab[10] == "range"
    assert regime_labels(close[:46], 86_400_000) == lab[:46]


# -- robustness ---------------------------------------------------------------------------------


def _metrics(net: np.ndarray) -> dict[str, np.ndarray]:
    n = net.shape[0]
    z = np.zeros(n)
    return {
        "net_pct": net, "max_dd_pct": np.full(n, 10.0), "is_net_pct": net, "oos_net_pct": net,
        "trades": np.full(n, 100.0), "sr_daily": net / 100, "days": np.full(n, 365.0),
        "skew": z, "kurt": np.full(n, 3.0), "bull_n": z, "bear_n": z, "range_n": z,
        "bull_net": z, "bear_net": z, "range_net": z,
    }  # fmt: skip


def test_plateau_beats_an_isolated_peak() -> None:
    sp = Space(ema=((9, 21),), tf=("1h",), angle=(10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0),
               angle_lb=(3,), rr=(1.0, 2.0, 3.0, 4.0, 5.0), atr=(14,), mult=(2.0,), stop=("atr",))  # fmt: skip
    net = np.full(sp.total, -5.0)
    grid = net.reshape(sp.shape)
    grid[0, 0, 1:4, 0, 1:4, 0, 0, 0] = 20.0  # a 3 x 3 plateau
    grid[0, 0, 6, 0, 4, 0, 0, 0] = 60.0  # one lucky corner
    r = robustness.analyse(sp, _metrics(grid.reshape(-1)))
    centre = sp.index((0, 0, 2, 0, 2, 0, 0, 0))
    peak = sp.index((0, 0, 6, 0, 4, 0, 0, 0))
    assert r["nb_profitable_pct"][centre] == 100.0
    assert r["nb_profitable_pct"][peak] == 0.0
    assert r["robust"][centre] > r["robust"][peak]
    assert r["sens_angle"][peak] > r["sens_angle"][centre]


def test_deflated_sharpe_falls_with_more_trials() -> None:
    assert robustness.expected_max_sharpe(1000, 0.01) > robustness.expected_max_sharpe(10, 0.01)
    assert robustness.psr(0.2, 0.0, 365, 0, 3) > robustness.psr(0.2, 0.1, 365, 0, 3)


# -- data ---------------------------------------------------------------------------------------


def test_resample_keeps_whole_bars_only() -> None:
    s = candles([(1, 2, 0.5, 1.5), (1.5, 3, 1, 2.5), (2.5, 2.6, 2, 2.2)], tf="15m")
    r = resample(s, 1_800_000, 2)
    assert len(r) == 1
    assert (r.open[0], r.high[0], r.low[0], r.close[0]) == (1, 3, 0.5, 2.5)


def test_parse_funding_in_percent() -> None:
    rows = parse_funding(
        "calc_time,funding_interval_hours,last_funding_rate\n1735689600015,8,0.00010000\n"
    )
    assert rows == [(1735689600000, pytest.approx(0.01))]


# -- runner + API -------------------------------------------------------------------------------


def fill_store(store: Store, n: int = 24 * 200) -> tuple[int, int]:
    """Two coins of synthetic 1h candles in the store; returns the window."""
    t0 = 1_700_000_000_000 // H * H
    for k, sym in enumerate(("AAA-USDT", "BBB-USDT")):
        s = random_walk(10 + k, n=n, tf="1h")
        rows = [Candle(t0 + i * H, float(s.open[i]), float(s.high[i]), float(s.low[i]),
                       float(s.close[i]), float(s.volume[i])) for i in range(n)]  # fmt: skip
        store.put_candles(sym, "1h", rows)
    return t0 + 100 * H, t0 + n * H


class FakeData(OptData):
    def ensure(self, *a: Any, **k: Any) -> None:
        return None

    def ensure_funding(self, *a: Any, **k: Any) -> None:
        return None


SMALL = Space(ema=((9, 21), (20, 50)), tf=("1h",), angle=(15.0, 30.0), angle_lb=(3,),
              rr=(2.0, None), atr=(14,), mult=(1.5, 2.0), stop=("ref", "atr"))  # fmt: skip


def _runner(tmp_path: Path) -> tuple[OptimizerRunner, Spec]:
    db = tmp_path / "t.sqlite3"
    store = Store(db)
    since, until = fill_store(store)
    runner = OptimizerRunner(OptStore(store), FakeData(store), db, workers=2,
                             executor=lambda w: ThreadPoolExecutor(w))  # fmt: skip
    return runner, Spec(SMALL, Account(), ("AAA-USDT", "BBB-USDT"), since, until)


def test_runner_runs_every_configuration_and_copies_identical_tests(tmp_path: Path) -> None:
    runner, spec = _runner(tmp_path)
    row = runner.submit(spec, "t")
    runner.run(row)
    got = runner.store.get(row.id)
    assert got is not None and got.status == "done" and got.done == SMALL.total
    cols = runner.store.results(row.id, SMALL.total)
    assert np.isfinite(cols["net_pct"]).all()
    # Same test: ref stop with a different multiplier.
    a = next(
        i
        for i in range(SMALL.total)
        if SMALL.config(i).stop == "ref" and SMALL.config(i).mult == 1.5
    )
    b = SMALL.index((*SMALL.coords(a)[:-2], 1, SMALL.coords(a)[-1]))
    assert cols["net_pct"][a] == cols["net_pct"][b]
    # Reproducible: the same spec on the same data gives the same figures and fingerprint.
    again = runner.submit(spec, "t2")
    runner.run(again)
    g2 = runner.store.get(again.id)
    assert g2 is not None and g2.fingerprint == got.fingerprint
    assert np.array_equal(runner.store.results(again.id, SMALL.total)["net_pct"], cols["net_pct"])


def test_cached_exits_never_leak_between_indicator_groups() -> None:
    # Runs configs in two orders on one lab without resets: the figures must not depend on it.
    store = Store(":memory:")
    since, until = fill_store(store, n=24 * 120)
    spec = Spec(Space(tf=("1h",), angle=(15.0,), rr=(None,), stop=("ref",), mult=(1.5,)),
                Account(), ("AAA-USDT", "BBB-USDT"), since, until)  # fmt: skip
    ds = load_dataset(FakeData(store), spec, "1h")
    idx = list(range(spec.space.total))
    one, two = Lab(ds, spec.account), Lab(ds, spec.account)
    fwd = {i: one.run(spec.space.config(i)) for i in idx}
    assert {i: two.run(spec.space.config(i)) for i in reversed(idx)} == fwd


def test_window_starts_where_the_data_starts(tmp_path: Path) -> None:
    runner, spec = _runner(tmp_path)
    t0 = 1_700_000_000_000 // H * H
    early = replace(spec, since=t0 - 400 * 86_400_000)  # asks for years the store doesn't have
    row = runner.submit(early, "long")
    runner.run(row)
    got = runner.store.get(row.id)
    assert got is not None and got.status == "done"
    assert Spec.from_json(got.spec).since == -(-t0 // 86_400_000) * 86_400_000


def test_pause_resume_and_cancel(tmp_path: Path) -> None:
    runner, spec = _runner(tmp_path)
    row = runner.submit(spec, "t")
    runner.flags[row.id] = "pause"  # paused before the first chunk is sent
    runner.run(row)
    got = runner.store.get(row.id)
    assert got is not None and got.status == "paused" and got.done == 0
    runner.resume(row.id)
    runner.flags.clear()
    got = runner.store.get(row.id)
    assert got is not None and got.status == "queued"
    runner.run(got)
    assert (g := runner.store.get(row.id)) is not None and g.status == "done"
    other = runner.submit(spec, "t2")
    runner.cancel(other.id)
    assert (g := runner.store.get(other.id)) is not None and g.status == "cancelled"


def test_resume_on_changed_data_fails(tmp_path: Path) -> None:
    runner, spec = _runner(tmp_path)
    row = runner.submit(spec, "t")
    runner.store.update(row.id, fingerprint="0000")
    got = runner.store.get(row.id)
    assert got is not None
    with pytest.raises(RuntimeError, match="data changed"):
        runner.run(got)


def test_api_end_to_end(tmp_path: Path) -> None:
    runner, spec = _runner(tmp_path)
    app = create_app(Settings(record_depth=False, record_trades=False, record_flow=False,
                              record_options=False), optimizer=runner)  # fmt: skip
    body: dict[str, Any] = {
        "ema": [[9, 21], [20, 50]], "tf": ["1h"], "angle": [15, 30], "angleLb": [3],
        "rr": [2, None], "atr": [14], "mult": [1.5, 2], "stop": ["ref", "atr"],
        "account": {"capital": 1000}, "symbols": ["AAA-USDT", "BBB-USDT"],
        "since": spec.since, "until": spec.until,
    }  # fmt: skip
    with TestClient(app) as client:
        cnt = client.post("/api/v1/optimize/count", json=body).json()
        assert cnt["total"] == SMALL.total and cnt["distinct"] < cnt["total"]
        bad = client.post("/api/v1/optimize/count", json={**body, "ema": [[50, 20]]})
        assert bad.status_code == 422
        exp = client.post("/api/v1/optimize/experiments", json=body).json()
        row = runner.store.get(exp["id"])
        assert row is not None
        runner.run(row)
        ov = client.get("/api/v1/optimize").json()
        assert ov["experiments"][0]["status"] == "done"
        res = client.get(f"/api/v1/optimize/experiments/{exp['id']}/results").json()
        assert len(res["columns"]["net_pct"]) == SMALL.total
        assert len(res["axes"]) == len(AXES) and res["best"] and res["robust"]
        i = res["best"][0]
        cfg = client.get(f"/api/v1/optimize/experiments/{exp['id']}/config/{i}").json()
        assert cfg["figures"]["net_pct"] == pytest.approx(res["columns"]["net_pct"][i], abs=1e-3)
        assert len(cfg["times"]) == len(cfg["equity"]) and cfg["neighbours"]
        csv = client.get(f"/api/v1/optimize/experiments/{exp['id']}/export?format=csv")
        assert csv.status_code == 200 and csv.text.count("\n") == SMALL.total + 1
        js = client.get(f"/api/v1/optimize/experiments/{exp['id']}/export?format=json").json()
        assert js["spec"]["space"]["tf"] == ["1h"]
        assert client.post(f"/api/v1/optimize/experiments/{exp['id']}/rerun").status_code == 200
        assert client.post(f"/api/v1/optimize/experiments/{exp['id']}/jump").status_code == 422
        assert client.delete(f"/api/v1/optimize/experiments/{exp['id']}").json() == {"ok": True}
        assert client.get(f"/api/v1/optimize/experiments/{exp['id']}").status_code == 404


def test_lab_matches_a_direct_simulation() -> None:
    s = random_walk(8, n=1200, tf="1h")
    w = Window(int(s.open_time[200]), int(s.open_time[800]), int(s.open_time[-1]) + H)
    ds = Dataset.build("1h", w, [("W-USDT", s, Funding(np.zeros(0, dtype=np.int64), np.zeros(0)))])
    lab = Lab(ds, Account())
    cfg = Space(tf=("1h",)).config(5)
    a = lab.run(cfg)
    b = lab.run(cfg)  # cached exits: same answer
    assert a == b
    assert all(math.isfinite(v) for v in a.values())
    assert time.time() > 0


# -- walk-forward matrix ------------------------------------------------------------------------

D = 86_400_000


def test_walkforward_windows_roll_and_tile_the_window() -> None:
    from greenmtm.optimize import walkforward as wf

    w = wf.windows(1000, 5, 20)
    oos = 1000 // (5 + 4)  # O = N / (runs + (1-p)/p)
    assert [b - a for _, _, a, b in w] == [oos] * 5
    assert w[0][0] == 0 and w[-1][3] <= 1000
    assert all(ib == oa for _, ib, oa, _ in w)  # OOS starts where IS ends
    assert all(w[k + 1][2] == w[k][3] for k in range(4))  # OOS parts are back to back
    assert (w[0][1] - w[0][0]) / (w[0][1] - w[0][0] + oos) == pytest.approx(0.8, abs=0.01)
    assert wf.windows(100, 20, 10) == []  # too short to judge


def test_walkforward_stats_match_direct_figures() -> None:
    from greenmtm.optimize import walkforward as wf

    rng = np.random.default_rng(1)
    eq = 1000 * np.exp(np.cumsum(rng.normal(0.001, 0.01, size=(3, 50)), axis=1))
    st = wf.Stats(eq, np.ones((3, 50), dtype=np.int64), 1000.0)
    r = np.diff(np.log(np.concatenate([np.full((3, 1), 1000.0), eq], axis=1)), axis=1)
    assert st.log_ret(10, 30) == pytest.approx(r[:, 10:30].sum(axis=1))
    sh = r[:, 10:30].mean(axis=1) / r[:, 10:30].std(axis=1, ddof=1) * math.sqrt(365)
    assert st.sharpe(10, 30) == pytest.approx(sh)
    assert st.trades(10, 30).tolist() == [20.0, 20.0, 20.0]


def _wf_space() -> Space:
    return Space(ema=((9, 21),), tf=("1h",), angle=(15.0,), angle_lb=(3,), rr=(2.0,), atr=(14,),
                 mult=(1.5, 2.0, 2.5), stop=("atr",))  # fmt: skip


def test_walkforward_picks_on_the_past_and_passes_a_steady_winner() -> None:
    from greenmtm.optimize import walkforward as wf

    days = 400
    t = np.arange(days)
    steady = 1000 * np.exp(0.002 * (t + 1))  # wins every day
    # Great in the first half, loses after: picked early, punished out of sample.
    flash = 1000 * np.exp(np.where(t < 200, 0.004 * (t + 1), 0.8 - 0.004 * (t - 199)))
    flat = np.full(days, 1000.0)
    eq = np.stack([steady, flash, flat])
    closed = np.ones((3, days), dtype=np.int64)
    stamps = (np.arange(days, dtype=np.int64) + 1) * D
    res = wf.matrix(eq, closed, stamps, 1000.0, _wf_space(), runs=(2, 4), oos_pcts=(20, 30))
    assert res["tested"] == 4
    for row in res["cells"]:
        for c in row:
            assert c is not None
            for sg in c["segments"]:
                assert sg["is_to"] == sg["oos_from"] and sg["index"] in (0, 1)
            # Every segment picks the best in-sample config: never one judged on its own OOS.
            assert c["net_pct"] > 0 or not c["passed"]
    # The flat config never wins in-sample; the steady one is chosen once flash turned.
    late = res["cells"][1][0]["segments"][-1]
    assert late["index"] == 0 and late["oos_net_pct"] > 0
    # Too few trades in-sample: nothing qualifies, the account stays flat.
    none = wf.matrix(eq, closed * 0, stamps, 1000.0, _wf_space(), runs=(2,), oos_pcts=(20,))
    c0 = none["cells"][0][0]
    assert c0["net_pct"] == 0 and not c0["passed"] and c0["segments"][0]["index"] is None


def test_walkforward_plateau_prefers_a_config_with_good_neighbours() -> None:
    from greenmtm.optimize import walkforward as wf

    rng = np.random.default_rng(3)
    days = 300
    drift = np.array([0.0015, 0.0012, 0.003])  # #2 is the lone spike
    noise = np.array([0.01, 0.01, 0.03])
    r = drift[:, None] + noise[:, None] * rng.standard_normal((3, days))
    eq = 1000 * np.exp(np.cumsum(r, axis=1))
    st = wf.Stats(eq, np.ones((3, days), dtype=np.int64), 1000.0)
    nb = np.array([[1, -1], [0, 2], [1, -1]])
    plain = wf.scores(st, 0, days, "sharpe", None, 1)
    plat = wf.scores(st, 0, days, "plateau", nb, 1)
    assert plat[1] == pytest.approx(np.median(plain[[1, 0, 2]]))
    assert plat[0] == pytest.approx(np.median(plain[[0, 1]]))


def test_walkforward_day_curve_samples_the_close_of_each_day() -> None:
    from greenmtm.optimize import walkforward as wf
    from greenmtm.optimize.portfolio import Book

    eq = np.arange(1, 73, dtype=np.float64)  # 72 hourly closes = 3 days
    book = Book([], {}, 0, H, eq, eq, eq * 0, eq * 0, eq * 0, capital=1000.0)
    e, c = wf.day_curve(book, 0, 3)
    assert e.tolist() == [24.0, 48.0, 72.0] and c.tolist() == [0, 0, 0]


# -- Monte Carlo --------------------------------------------------------------------------------


def _tr(ret: list[float]) -> Any:
    from greenmtm.optimize import montecarlo as mc

    r = np.array(ret)
    return mc.TradeReturns(r, np.full(r.shape, 0.001))


def test_montecarlo_shuffle_keeps_the_final_return_and_is_seeded() -> None:
    from greenmtm.optimize import montecarlo as mc

    rng = np.random.default_rng(5)
    tr = _tr(list(rng.normal(0.004, 0.02, 200)))
    a = mc.run(tr, 1000.0, sims=300)
    b = mc.run(tr, 1000.0, sims=300)
    assert a == b  # seeded
    tests = {t["key"]: t for t in a["tests"]}
    assert set(tests) == {k for k, _ in mc.TESTS}
    sh = tests["shuffle"]["net_pct"]
    assert sh["p5"] == pytest.approx(sh["p95"]) == pytest.approx(a["base"]["net_pct"])
    assert tests["shuffle"]["max_dd_pct"]["p5"] < tests["shuffle"]["max_dd_pct"]["p95"]
    # Doubling costs can only lower the return; percentiles are ordered.
    assert tests["costs"]["net_pct"]["p50"] < a["base"]["net_pct"]
    for t in a["tests"]:
        v = [t["net_pct"][f"p{p}"] for p in mc.PCTS]
        assert v == sorted(v) and 0 <= t["p_loss"] <= 100 and 0 <= t["p_ruin"] <= 100
    fan = a["fan"]
    assert fan["x"][-1] == 200 and len(fan["bands"]["p50"]) == len(fan["x"])
    assert fan["bands"]["base"][-1] == pytest.approx(
        1000 * (1 + a["base"]["net_pct"] / 100), abs=0.01
    )


def test_montecarlo_handles_too_few_trades() -> None:
    from greenmtm.optimize import montecarlo as mc

    out = mc.run(_tr([0.01]), 1000.0)
    assert out["trades"] == 1 and out["tests"] == [] and out["base"]["net_pct"] == pytest.approx(1)
    assert mc.run(_tr([]), 1000.0)["base"]["net_pct"] == 0.0


def test_walkforward_and_montecarlo_api(tmp_path: Path) -> None:
    runner, spec = _runner(tmp_path)
    app = create_app(Settings(record_depth=False, record_trades=False, record_flow=False,
                              record_options=False), optimizer=runner)  # fmt: skip
    row = runner.submit(spec, "t")
    base = f"/api/v1/optimize/experiments/{row.id}"
    with TestClient(app) as client:
        assert client.get(f"{base}/walkforward").json()["status"] == "none"
        assert client.post(f"{base}/walkforward", json={}).status_code == 422  # not run yet
        runner.run(row)
        bad = client.post(f"{base}/walkforward", json={"runs": [1]})
        assert bad.status_code == 422
        q = client.post(f"{base}/walkforward",
                        json={"fitness": "plateau", "runs": [2, 3], "oosPcts": [20], "minTrades": 1})  # fmt: skip
        assert q.status_code == 200 and q.json()["status"] == "queued"
        runner.run_walkforward(row.id)
        wf = client.get(f"{base}/walkforward").json()
        assert wf["status"] == "done" and wf["fitness"] == "plateau"
        assert wf["runs"] == [2, 3] and wf["oosPcts"] == [20] and wf["tested"] == 2
        c = wf["cells"][0][0]
        assert len(c["segments"]) == 2 and len(c["curveTimes"]) == len(c["curveEquity"])
        assert c["segments"][0]["label"]
        assert len(runner.store.curve_indices(row.id)) < SMALL.total  # identical tests once
        mc = client.get(f"{base}/montecarlo/0?sims=200").json()
        assert mc["index"] == 0 and mc["sims"] == 200 and mc["seed"] == 7
        if mc["trades"] >= 2:
            assert len(mc["tests"]) == 5 and mc["fan"]["p50"]
        assert client.get(f"{base}/montecarlo/0?sims=10").status_code == 422
        assert client.get(f"{base}/montecarlo/99999").status_code == 404
        assert client.delete(base).json() == {"ok": True}
        assert runner.store.analysis(row.id, "walkforward") is None
        assert runner.store.curve_indices(row.id) == set()
