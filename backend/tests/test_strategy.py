"""Strategy Lab: specs, the parameter space, features, the rule compiler, exits, parity with the
EMA-cross optimizer, the robustness layer, the trial ledger, the runner and the API."""

from __future__ import annotations

import json
import math
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from fastapi.testclient import TestClient

from greenmtm.analysis.ema_cross import View
from greenmtm.api.app import create_app
from greenmtm.common.series import Series, mirror
from greenmtm.config import Settings
from greenmtm.optimize.backtest import Dataset, Lab
from greenmtm.optimize.data import Funding
from greenmtm.optimize.metrics import Window
from greenmtm.optimize.portfolio import Account
from greenmtm.optimize.runner import OptimizerRunner
from greenmtm.optimize.space import Space
from greenmtm.optimize.store import OptStore
from greenmtm.store.sqlite import Store
from greenmtm.strategy import robustness
from greenmtm.strategy.engine import StrategyLab
from greenmtm.strategy.exits import walk
from greenmtm.strategy.experiment import Experiment, Search, check, plan
from greenmtm.strategy.features import FeatureBook
from greenmtm.strategy.ledger import Ledger, Trial
from greenmtm.strategy.rules import Evaluator, Setup
from greenmtm.strategy.runner import StrategyRunner
from greenmtm.strategy.spec import ParamSpace, SpecError, parse
from greenmtm.strategy.templates import TEMPLATES

from .helpers import path, random_walk
from .test_optimize import FakeData, fill_store

H = 3_600_000


def _coin(k: int, n: int) -> Series:
    s = random_walk(10 + k, n, "1h")
    return Series(f"C{k}-USDT", "1h", s.open_time, s.open, s.high, s.low, s.close, s.volume)


def _dataset(n: int = 1500, coins: int = 2) -> Dataset:
    parts = []
    for k in range(coins):
        s = _coin(k, n)
        ft = np.arange(0, n * H, 8 * H, dtype=np.int64)
        parts.append((s.symbol, s, Funding(ft, np.full(ft.shape[0], 0.01))))
    return Dataset.build("1h", Window(300 * H, 1100 * H, n * H), parts)


def _spec(**over: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "id": "t",
        "name": "t",
        "timeframe": "1h",
        "params": {"len": {"values": [10, 20]}},
        "features": {
            "ma": {"type": "sma", "args": {"length": "$len"}},
            "atr": {"type": "atr", "args": {"length": 14}},
        },
        "entry": {"trigger": {"op": "crosses_above", "left": "close", "right": "ma"}},
        "exits": {"stop": {"kind": "atr", "mult": 2}, "invalidation": False},
    }
    base.update(over)
    return base


# -- parity with the EMA-cross optimizer -------------------------------------------------------


def test_ema_cross_template_is_the_optimizer_grid() -> None:
    sp = ParamSpace(TEMPLATES["ema_cross_angle"])
    old = Space()
    assert sp.total == old.total == 4608
    assert len({sp.effective(i) for i in range(sp.total)}) == len(
        {old.config(i).effective for i in range(old.total)}
    )


def test_ema_cross_template_matches_the_optimizer_trade_for_trade() -> None:
    old_space = Space()
    sp = ParamSpace(TEMPLATES["ema_cross_angle"])
    old = Lab(_dataset(), Account())
    new = StrategyLab(_dataset(), Account(), sp)
    idx = [
        i
        for i in range(old_space.total)
        if old_space.config(i).tf == "1h" and old_space.config(i).slow <= 50
    ]
    group = None
    trades = 0
    for i in idx:
        cfg = old_space.config(i)
        if cfg.group != group:
            old.reset_exits()  # as the optimizer's runner does per indicator group
            group = cfg.group
        a = old.run(cfg)
        assert new.run(i) == a, cfg.describe()
        trades += int(a["trades"])
    assert trades > 1000


# -- spec and space -----------------------------------------------------------------------------


def test_params_must_exist_and_be_used() -> None:
    with pytest.raises(SpecError, match=r"unknown parameter \$nope"):
        ParamSpace(parse(_spec(features={"ma": {"type": "sma", "args": {"length": "$nope"}},
                                         "atr": {"type": "atr"}}, params={})))  # fmt: skip
    with pytest.raises(SpecError, match="never used"):
        ParamSpace(parse(_spec(params={"len": {"values": [10]}, "x": {"values": [1]}})))


def test_ranges_constraints_and_linked_values() -> None:
    p = parse(
        _spec(
            params={"len": {"range": {"min": 10, "max": 30, "step": 10}},
                    "pair": {"values": [[5, 10], [20, 10]]}},
            constraints=["pair[0] < pair[1]", "len >= 20"],
            features={"ma": {"type": "sma", "args": {"length": "$len"}},
                      "f": {"type": "ema", "args": {"length": "$pair[0]"}},
                      "s": {"type": "ema", "args": {"length": "$pair[1]"}},
                      "atr": {"type": "atr"}},
        )
    )  # fmt: skip
    sp = ParamSpace(p)
    assert sp.shape == (3, 2) and sp.total == 6
    assert [i for i in range(6) if sp.valid(i)] == [2, 4]
    assert sp.resolved(2).features["s"].args["length"] == 10
    with pytest.raises(SpecError, match="write it as"):
        ParamSpace(parse(_spec(constraints=["len"])))


def test_a_stored_experiment_keeps_the_meaning_of_every_index() -> None:
    sp = ParamSpace(TEMPLATES["ema_cross_angle"])
    exp = Experiment(TEMPLATES["ema_cross_angle"], Account(), ("A-USDT",), 0, 400 * 86_400_000)
    again = Experiment.from_json(json.loads(json.dumps(exp.to_json())))
    assert again.space.names == sp.names
    assert all(again.space.describe(i) == sp.describe(i) for i in (0, 2, 1200, 4607))


def test_identical_tests_share_one_run_and_neighbours_skip_them() -> None:
    sp = ParamSpace(TEMPLATES["ema_cross_angle"])
    c = list(sp.coords(0))
    stop, mult = sp.names.index("stop"), sp.names.index("mult")
    c[stop] = 0  # ref: the multiplier means nothing
    a = sp.index(tuple(c))
    c[mult] = 1
    b = sp.index(tuple(c))
    assert sp.effective(a) == sp.effective(b)
    assert b not in sp.neighbours(a)


@pytest.mark.parametrize(
    ("over", "msg"),
    [
        ({"features": {"ma": {"type": "nope"}, "atr": {"type": "atr"}}, "params": {}}, "unknown feature"),
        ({"entry": {"trigger": {"op": "gt", "left": "close", "right": "ma"}, "level": "cross"}}, "needs a crosses"),
        ({"exits": {"stop": {"kind": "ref"}}}, "needs an entry level"),
        ({"entry": {"trigger": {"op": "gt", "left": "close", "right": "level"}}}, "only works in"),
        ({"entry": {"trigger": {"op": "gt", "left": "close", "right": "nothing"}}}, "neither a price"),
        ({"exits": {"stop": {"kind": "atr", "atr": "ma"}}}, "ATR feature"),
    ],
)  # fmt: skip
def test_bad_specs_fail_before_running(over: dict[str, Any], msg: str) -> None:
    d = _spec(**over)
    if "params" not in over and "$len" not in json.dumps(d["features"]):
        d["params"] = {}
    with pytest.raises(SpecError, match=msg):
        check(ParamSpace(parse(d)))


# -- features -----------------------------------------------------------------------------------


def test_feature_cache_is_keyed_by_arguments_not_names() -> None:
    s = _coin(0, 300)
    book = FeatureBook(s, "1h", 1)
    f1 = parse(_spec()).features
    a = book.feature("ma", {"ma": f1["ma"].model_copy(update={"args": {"length": 10}})})
    b = book.feature("x", {"x": f1["ma"].model_copy(update={"args": {"length": 10}})})
    c = book.feature("ma", {"ma": f1["ma"].model_copy(update={"args": {"length": 11}})})
    assert a["value"] is b["value"]
    assert not np.array_equal(a["value"], c["value"], equal_nan=True)


def test_higher_timeframe_feature_reads_only_closed_candles() -> None:
    s = _coin(0, 24 * 5)
    f = parse(_spec(params={}, features={"d": {"type": "sma", "args": {"length": 1}, "on": "1d"},
                                         "atr": {"type": "atr"}},
                    entry={"trigger": {"op": "gt", "left": "close", "right": "d"}})).features  # fmt: skip
    v = FeatureBook(s, "1h", 1).feature("d", f)["value"]
    assert np.isnan(v[:23]).all()  # the first day closes with candle 23
    assert v[23] == s.close[23] and v[24] == s.close[23] and v[47] == s.close[47]
    # Appending future candles never changes the past.
    short = Series(s.symbol, "1h", s.open_time[:60], s.open[:60], s.high[:60], s.low[:60],
                   s.close[:60], s.volume[:60])  # fmt: skip
    v2 = FeatureBook(short, "1h", 1).feature("d", f)["value"]
    assert np.array_equal(v2, v[:60], equal_nan=True)


def _key(x: Setup) -> tuple[int, int, int, float | None]:
    return (x.trigger_bar, x.signal_bar, x.entry_bar, None if math.isnan(x.level) else x.level)


def test_setups_never_look_ahead() -> None:
    for name in TEMPLATES:
        sp = ParamSpace(TEMPLATES[name])
        i = next(j for j in range(sp.total) if sp.valid(j) and sp.timeframe(j) == "1h")
        r = sp.resolved(i)
        s = _coin(3, 1200)
        cut = 900
        head = Series(s.symbol, "1h", s.open_time[:cut], s.open[:cut], s.high[:cut], s.low[:cut],
                      s.close[:cut], s.volume[:cut])  # fmt: skip
        full = Evaluator(FeatureBook(s, "1h", 1), r.features).setups(r.entry)
        part = Evaluator(FeatureBook(head, "1h", 1), r.features).setups(r.entry)
        window = int(r.entry.window) if r.entry.confirm is not None else 0
        early = [_key(x) for x in full if x.trigger_bar + window + 1 < cut - 1]
        assert early == [_key(x) for x in part if x.trigger_bar + window + 1 < cut - 1], name


def test_short_side_is_the_long_rule_on_the_mirrored_market() -> None:
    r = ParamSpace(TEMPLATES["donchian_breakout"]).resolved(0)
    s = _coin(1, 800)
    shorts = Evaluator(FeatureBook(s, "1h", -1), r.features).setups(r.entry)
    longs_of_mirror = Evaluator(FeatureBook(mirror(s), "1h", 1), r.features).setups(r.entry)
    assert [_key(x) for x in shorts] == [_key(x) for x in longs_of_mirror] and shorts


# -- exits --------------------------------------------------------------------------------------


def _view(prices: list[float]) -> View:
    p = np.array(prices)
    return View(p, p + 0.5, p - 0.5, p)


def test_time_stop_exits_at_the_open_n_candles_later() -> None:
    v = _view([10, 10, 10.1, 10.2, 10.3, 10.4, 10.5])
    atr = np.full(7, 1.0)
    ex = walk(v, atr, 1, math.nan, 2.0, "atr", 2.0, None, True, None, 3)
    assert (ex.bar, ex.reason, ex.price) == (4, "time", 10.3)


def test_exit_rule_fires_on_the_close_and_fills_next_open() -> None:
    v = _view([10, 10, 10.1, 10.2, 10.3, 10.4])
    mask = np.array([False, False, True, False, False, False])
    ex = walk(v, np.full(6, 1.0), 1, math.nan, 2.0, "none", 2.0, None, False, mask, None)
    assert (ex.bar, ex.reason, ex.price) == (3, "exit", 10.2)


def test_every_template_runs_and_reports_finite_figures() -> None:
    ds = _dataset(n=24 * 70)
    for name, t in TEMPLATES.items():
        sp = ParamSpace(t)
        check(sp)
        lab = StrategyLab(ds, Account(), sp)
        i = next(j for j in range(sp.total) if sp.valid(j) and sp.timeframe(j) == "1h")
        m = lab.run(i)
        assert all(math.isfinite(v) for v in m.values()), name


# -- robustness -----------------------------------------------------------------------------------


def test_pbo_is_high_on_noise_and_low_with_a_real_winner() -> None:
    rng = np.random.default_rng(1)
    noise = rng.normal(0, 0.01, (60, 400))
    p = robustness.pbo(noise)
    assert p is not None and 0.25 < p["pbo"] < 0.85
    planted = noise.copy()
    planted[7] += 0.004
    q = robustness.pbo(planted)
    assert q is not None and q["pbo"] < 0.05


def test_spa_finds_a_real_winner_and_not_noise() -> None:
    rng = np.random.default_rng(2)
    noise = rng.normal(0, 0.01, (40, 500))
    a = robustness.spa(noise, np.zeros(500), np.random.default_rng(3), reps=400)
    assert a is not None and a["p_value"] > 0.05
    planted = noise.copy()
    planted[3] += 0.005
    b = robustness.spa(planted, np.zeros(500), np.random.default_rng(3), reps=400)
    assert b is not None and b["p_value"] < 0.05


def test_effective_trials_collapse_correlated_tries() -> None:
    rng = np.random.default_rng(4)
    base = rng.normal(0, 0.01, 300)
    same = np.stack([base + rng.normal(0, 1e-5, 300) for _ in range(50)])
    rho, n = robustness.effective_trials(same, rng)
    assert rho > 0.99 and n < 2
    indep = rng.normal(0, 0.01, (50, 300))
    _, n2 = robustness.effective_trials(indep, rng)
    assert n2 > 40


# -- ledger -------------------------------------------------------------------------------------


def test_ledger_counts_each_trial_once_and_refuses_edits(tmp_path: Path) -> None:
    store = Store(tmp_path / "l.sqlite3")
    led = Ledger(store)
    rows = [Trial("a", 0.01, 0.2, 10), Trial("b", -0.01, -0.2, 5)]
    led.record("q", "fp", "h", "e1", "grid", rows)
    led.record("q", "fp", "h", "e2", "grid", rows)  # the same tries again: not new tries
    led.record("q", "fp2", "h", "e3", "random", rows[:1])  # other data: a new try
    st = led.stats("q")
    assert st.trials == 3 and st.experiments == 2
    with store.tx() as db, pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db.execute("DELETE FROM lab_ledger")


# -- runner + API -------------------------------------------------------------------------------


def _small(since: int, until: int, method: str = "grid") -> Experiment:
    t = TEMPLATES["donchian_breakout"].model_dump(mode="json")
    t["params"]["tf"]["values"] = ["1h"]
    return Experiment(
        parse(t), Account(), ("AAA-USDT", "BBB-USDT"), since, until,
        search=Search(method, 5, 1),  # type: ignore[arg-type]
    )  # fmt: skip


def _lab_runner(tmp_path: Path) -> tuple[StrategyRunner, int, int]:
    db = tmp_path / "t.sqlite3"
    store = Store(db)
    since, until = fill_store(store)
    runner = StrategyRunner(OptStore(store, "lab"), FakeData(store), db, workers=2,
                            executor=lambda w: ThreadPoolExecutor(w))  # fmt: skip
    return runner, since, until


def test_runner_runs_the_grid_then_the_robustness_suite(tmp_path: Path) -> None:
    runner, since, until = _lab_runner(tmp_path)
    exp = _small(since, until)
    row = runner.submit_experiment(exp, "t")
    runner.run(row)
    got = runner.store.get(row.id)
    assert got is not None and got.status == "done" and got.done == got.total
    tests = len(plan(Experiment.from_json(got.spec)).members)
    assert runner.ledger.stats(exp.topic).trials == tests
    job = runner.store.analysis(row.id, "robustness")
    assert job is not None and job.status == "queued"
    runner.run_robustness(row.id)
    job = runner.store.analysis(row.id, "robustness")
    assert job is not None and job.status == "done" and job.result is not None
    keys = {v["key"] for v in job.result["verdicts"]}
    assert {"luck", "pbo", "spa", "wf", "plateau", "costs", "sample"} <= keys
    # A random search over the same question adds no new tries (all were tested already).
    again = runner.submit_experiment(_small(since, until, "random"), "r")
    runner.run(again)
    assert runner.ledger.stats(exp.topic).trials == tests


def test_lab_api_end_to_end(tmp_path: Path) -> None:
    runner, since, until = _lab_runner(tmp_path)
    opt = OptimizerRunner(OptStore(runner.store.store), runner.data, runner.db_path)
    app = create_app(Settings(record_depth=False, record_trades=False, record_flow=False,
                              record_options=False), optimizer=opt, lab_runner=runner)  # fmt: skip
    spec = _small(since, until).spec.model_dump(mode="json")
    body = {"spec": spec, "symbols": ["AAA-USDT", "BBB-USDT"], "since": since, "until": until}
    with TestClient(app) as client:
        ov = client.get("/api/v1/lab").json()
        assert {t["id"] for t in ov["templates"]} == set(TEMPLATES)
        assert any(f["type"] == "donchian" for f in ov["features"])
        cnt = client.post("/api/v1/lab/count", json=body).json()
        assert cnt["toRun"] == cnt["distinct"] > 0 and cnt["luckSharpe"] > 0
        bad = client.post("/api/v1/lab/count", json={**body, "spec": {**spec, "timeframe": "7m"}})
        assert bad.status_code == 422
        res = client.post("/api/v1/lab/experiments", json=body)
        assert res.status_code == 202
        eid = res.json()["id"]
        row = runner.store.get(eid)
        assert row is not None
        runner.run(row)
        runner.run_robustness(eid)
        with client.stream("GET", f"/api/v1/lab/experiments/{eid}/events") as ev:
            text = "".join(ev.iter_text())
        assert "event: done" in text and '"status":"done"' in text
        r = client.get(f"/api/v1/lab/experiments/{eid}/results?sort=plateau").json()
        assert r["rows"] and r["rows"][0]["plateau"] is not None
        sl = client.get(f"/api/v1/lab/experiments/{eid}/slice?x=len&y=rr").json()
        assert len(sl["cells"]) == 3 and len(sl["cells"][0]) == 2  # rows are y
        rb = client.get(f"/api/v1/lab/experiments/{eid}/robustness").json()
        assert rb["status"] == "done" and rb["result"]["verdicts"]
        i = rb["result"]["bestIndex"]
        cfg = client.get(f"/api/v1/lab/experiments/{eid}/config/{i}").json()
        assert cfg["figures"]["sharpe"] == pytest.approx(rb["result"]["best"]["sharpe"])
        assert cfg["monteCarlo"] and cfg["stressed"]["trades"] == cfg["figures"]["trades"]
        assert client.get(f"/api/v1/lab/experiments/{eid}/export").json()["rows"]
        assert client.post(f"/api/v1/lab/experiments/{eid}/jump").status_code == 422
        assert client.delete(f"/api/v1/lab/experiments/{eid}").json() == {"ok": True}
        assert client.get(f"/api/v1/lab/experiments/{eid}").status_code == 404
        # The trials stay counted after the experiment is gone.
        assert client.get("/api/v1/lab").json()["questions"][0]["trials"] > 0


def test_hand_drawn_breakout_enters_after_the_close_and_exits_on_invalidation() -> None:
    # Flat at 100 for 30 candles, a breakout to 110, then a fall back through the level.
    s = path([(0, 100.0), (30, 100.0), (33, 110.0), (36, 95.0), (45, 95.0)], wick=0.2)
    r = parse(
        _spec(params={}, features={"dc": {"type": "donchian", "args": {"length": 20}},
                                   "atr": {"type": "atr", "args": {"length": 5}}},
              entry={"trigger": {"op": "crosses_above", "left": "close", "right": "dc.upper"},
                     "level": "dc.upper"},
              exits={"stop": {"kind": "ref"}, "invalidation": True})
    )  # fmt: skip
    sts = Evaluator(FeatureBook(s, "1h", 1), r.features).setups(r.entry)
    assert sts and sts[0].entry_bar == sts[0].signal_bar + 1
    lv = sts[0].level
    v = View(s.open, s.high, s.low, s.close)
    ex = walk(
        v, np.full(len(s), 1.0), sts[0].entry_bar, lv, 1.0, "ref", 0.0, None, True, None, None
    )
    assert ex.reason == "ref" and s.close[ex.bar - 1] < lv
