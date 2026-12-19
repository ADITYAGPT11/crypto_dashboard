"""Runs Strategy Lab experiments in the background of the API (one at a time, worker processes).

The queue, pause / resume / cancel, resume-after-restart and the data fingerprint are the
optimizer's (``optimize.runner``). What differs: any spec runs through ``strategy.engine``, each
distinct test's daily equity is kept as it runs (the robustness suite reads the cube without a
second pass), every test goes into the trial ledger, and the robustness suite runs by itself
once the grid is done.
"""

from __future__ import annotations

import json
import logging
import time
from concurrent.futures import FIRST_COMPLETED, Future, wait
from dataclasses import replace
from typing import Any

import numpy as np

from greenmtm.optimize.data import OPT_TF_MS, OptData
from greenmtm.optimize.runner import CHUNK, OptimizerRunner, Progress
from greenmtm.optimize.space import OptTimeframe, chunks
from greenmtm.optimize.store import ExperimentRow, OptStore
from greenmtm.optimize.walkforward import DAY_MS
from greenmtm.store.sqlite import Store
from greenmtm.strategy import robustness
from greenmtm.strategy.engine import StrategyLab
from greenmtm.strategy.experiment import Experiment, days_in, load, plan
from greenmtm.strategy.ledger import Ledger, Trial, trial_id
from greenmtm.strategy.spec import spec_hash

log = logging.getLogger(__name__)

ROBUSTNESS = "robustness"

# -- worker side --------------------------------------------------------------------------------

_LABS: dict[tuple[str, str, str], StrategyLab] = {}
_KEEP = 2


def _lab(db_path: str, key: str, exp: Experiment, tf: OptTimeframe) -> StrategyLab:
    k = (db_path, key, tf)
    lab = _LABS.get(k)
    if lab is None:
        data = OptData(Store(db_path))
        lab = StrategyLab(load(data, exp, tf), exp.account, exp.space)
        while len(_LABS) >= _KEEP:
            _LABS.pop(next(iter(_LABS)))
        _LABS[k] = lab
    return lab


def run_lab_chunk(
    db_path: str, key: str, exp_json: dict[str, Any], indices: list[int]
) -> list[tuple[int, dict[str, float], bytes, bytes]]:
    """Top level (runs in a worker): figures and daily curves of ``indices``."""
    exp = Experiment.from_json(exp_json)
    days = days_in(exp)
    out: list[tuple[int, dict[str, float], bytes, bytes]] = []
    for i in indices:
        lab = _lab(db_path, key, exp, exp.space.timeframe(i))  # type: ignore[arg-type]
        m, eq, closed = lab.run_with_curve(i, days)
        out.append((i, m, eq.astype(np.float32).tobytes(), closed.astype(np.int32).tobytes()))
    return out


# -- API side -----------------------------------------------------------------------------------


class StrategyRunner(OptimizerRunner):
    def __init__(
        self,
        store: OptStore,
        data: OptData,
        db_path: Any,
        workers: int | None = None,
        executor: Any = None,
    ) -> None:
        super().__init__(store, data, db_path, workers, executor)
        self.ledger = Ledger(store.store)

    def submit_experiment(self, exp: Experiment, name: str) -> ExperimentRow:
        pl = plan(exp)
        row = self.store.create(name, exp.to_json(), sum(len(m) for m in pl.members.values()))
        self._wake.set()
        return row

    def prepare_lab(self, exp: Experiment, eid: str | None = None, download: bool = True) -> str:
        from greenmtm.optimize.data import fingerprint

        w = exp.window
        tfs = exp.timeframes()
        for tf in tfs if download else ():
            for k, sym in enumerate(exp.symbols):
                if eid:
                    self.progress[eid].message = f"candles {tf} {sym} ({k + 1}/{len(exp.symbols)})"
                self.data.ensure(sym, tf, w.since, w.until, exp.warmup(tf))
        if download and exp.account.funding:
            for k, sym in enumerate(exp.symbols):
                if eid:
                    self.progress[eid].message = f"funding {sym} ({k + 1}/{len(exp.symbols)})"
                self.data.ensure_funding(sym, w.since, w.until)
        parts = []
        for tf in tfs:
            for sym in exp.symbols:
                s = self.data.candles(sym, tf, w.since, w.until, exp.warmup(tf))
                parts.append((f"{sym}|{tf}", s, self.data.funding(sym, w.since, w.until)))
        return fingerprint(parts)

    def run(self, row: ExperimentRow) -> None:
        eid = row.id
        self.current = eid
        exp = Experiment.from_json(row.spec)
        prog = self.progress[eid] = Progress(phase="data", message="checking data")
        self.store.update(
            eid, status="running", started_at=row.started_at or int(time.time() * 1000)
        )
        fp = self.prepare_lab(exp, eid)
        start = self.data.first_day(exp.symbols, exp.timeframes())
        if not row.fingerprint and start is not None and exp.since < start < exp.until:
            # Nothing computed yet: start the window where the data starts (as the optimizer does).
            exp = replace(exp, since=start)
            self.store.update(eid, spec=json.dumps(exp.to_json()))
            fp = self.prepare_lab(exp, eid)
        if row.fingerprint and row.fingerprint != fp:
            raise RuntimeError(
                f"the stored data changed since this experiment started ({row.fingerprint} → {fp});"
                " re-run it as a new experiment"
            )
        self.store.update(eid, fingerprint=fp)
        if self.flags.get(eid):
            self._finish(eid)
            return
        pl = plan(exp)
        sp = exp.space
        have = self.store.curve_indices(eid)
        todo = [i for i in pl.members if i not in have]
        by: dict[str, list[int]] = {}
        for i in todo:
            by.setdefault(sp.signal_key(i), []).append(i)
        groups = sorted(by.values(), key=lambda g: (sp.timeframe(g[0]), g[0]))
        tasks = [c for g in groups for c in chunks(g, CHUNK)]
        prog.phase = "running"
        prog.message = f"{len(todo):,} distinct tests to run"
        prog.started = time.monotonic()
        base = len(have)
        key = f"{eid}:{fp}"
        method = exp.search.method
        shash = spec_hash(exp.spec)
        pool = self._pool()
        pending: set[Future[list[tuple[int, dict[str, float], bytes, bytes]]]] = set()
        it = iter(tasks)
        t_run = time.monotonic()
        try:
            while True:
                stop = self.flags.get(eid)
                while not stop and len(pending) < self.workers * 2:
                    nxt = next(it, None)
                    if nxt is None:
                        break
                    pending.add(pool.submit(run_lab_chunk, self.db_path, key, exp.to_json(), nxt))
                if not pending:
                    break
                finished, pending = wait(pending, timeout=1.0, return_when=FIRST_COMPLETED)
                for fut in finished:
                    res = fut.result()
                    self.store.put_curves(eid, [(i, eq, cl) for i, _m, eq, cl in res])
                    n = self.store.put_results(
                        eid, [(j, m) for i, m, _e, _c in res for j in pl.members[i]]
                    )
                    self.ledger.record(
                        exp.topic,
                        fp,
                        shash,
                        eid,
                        method,
                        [
                            Trial(
                                trial_id(sp.effective(i)),
                                m["sr_daily"],
                                m["sharpe"],
                                int(m["trades"]),
                            )
                            for i, m, _e, _c in res
                        ],
                    )
                    base += len(res)
                    done = base
                    el = time.monotonic() - prog.started
                    ran = done - len(have)
                    prog.rate = ran / el if el > 0 else 0.0
                    left = len(pl.members) - done
                    prog.eta_s = left / prog.rate if prog.rate > 0 else None
                    prog.message = f"{done:,} / {len(pl.members):,} tests · {n:,} grid cells"
        finally:
            pool.shutdown(wait=True, cancel_futures=True)
            got = self.store.get(eid)
            self.store.update(eid, seconds=(got.seconds if got else 0.0) + time.monotonic() - t_run)
        self._finish_lab(eid, len(pl.members))

    def _finish_lab(self, eid: str, tests: int) -> None:
        flag = self.flags.get(eid)
        if flag is None and len(self.store.curve_indices(eid)) >= tests:
            self.store.update(eid, status="done", finished_at=int(time.time() * 1000))
            self.progress[eid].phase = "idle"
            self.store.put_analysis(eid, ROBUSTNESS, "queued", {})
            self._wake.set()
            return
        self._finish(eid)

    def _finish(self, eid: str) -> None:
        got = self.store.get(eid)
        if got is None:
            return
        flag = self.flags.get(eid)
        if flag == "cancel":
            status = "cancelled"
        elif flag == "stop":
            status = "queued"
        else:
            status = "paused"
        self.store.update(eid, status=status)
        self.progress[eid].phase = "idle"

    def _analyse(self, eid: str, kind: str) -> None:
        key = f"{eid}:{kind}"
        try:
            if kind != ROBUSTNESS:
                raise RuntimeError(f"unknown analysis {kind}")
            self.run_robustness(eid)
        except Exception as err:  # keep the loop alive
            log.exception("analysis %s failed", key)
            self.store.update_analysis(eid, kind, status="failed", error=str(err)[:500])
        finally:
            if key in self.progress:
                self.progress[key].phase = "idle"

    def run_robustness(self, eid: str) -> None:
        key = f"{eid}:{ROBUSTNESS}"
        row = self.store.get(eid)
        if row is None or row.status != "done":
            raise RuntimeError("the experiment has not finished")
        prog = self.progress[key] = Progress(phase="running", message="robustness")
        self.store.update_analysis(eid, ROBUSTNESS, status="running", error=None)
        exp = Experiment.from_json(row.spec)
        result = self.robustness(exp, eid, row.fingerprint or "")
        prog.message = "done"
        self.store.update_analysis(
            eid, ROBUSTNESS, status="done", result=result, finished_at=int(time.time() * 1000)
        )

    def robustness(self, exp: Experiment, eid: str, fp: str) -> dict[str, Any]:
        pl = plan(exp)
        reps = list(pl.members)
        rep_of = {j: rep for rep, m in pl.members.items() for j in m}
        days_n = days_in(exp)
        stored = self.store.curves(eid)
        cols = self.store.results(eid, exp.space.total)
        reps = [i for i in reps if i in stored]
        if not reps:
            raise RuntimeError("no configuration has results yet")
        eq = np.empty((len(reps), days_n))
        closed = np.zeros((len(reps), days_n), dtype=np.int64)
        for k, i in enumerate(reps):
            e, c = stored[i]
            eq[k] = np.frombuffer(e, dtype=np.float32)
            closed[k] = np.frombuffer(c, dtype=np.int32)
        metrics = [{name: float(col[i]) for name, col in cols.items()} for i in reps]
        days = exp.since + (np.arange(days_n, dtype=np.int64) + 1) * DAY_MS
        led = self.ledger.stats(exp.topic)
        basket = self._basket(exp, days)
        t0 = time.monotonic()
        best = reps[robustness.pick_best(metrics)] if reps else 0
        lab = StrategyLab(
            load(self.data, exp, exp.space.timeframe(best)),  # type: ignore[arg-type]
            exp.account,
            exp.space,
        )
        stress = lab.stressed(best)
        result = robustness.suite(
            exp.space,
            reps,
            rep_of,
            metrics,
            eq,
            closed,
            days,
            exp.account.capital,
            led.trials,
            led.sr_daily,
            basket,
            stress,
        )
        result["seconds"] = time.monotonic() - t0
        result["question"] = {
            "id": exp.topic,
            "trials": led.trials,
            "experiments": led.experiments,
            "since": led.first_at,
            "data": fp,
        }
        return result

    def _basket(self, exp: Experiment, days: Any) -> Any:
        closes = []
        tf: OptTimeframe = exp.timeframes()[0]
        ms = OPT_TF_MS[tf]
        for sym in exp.symbols:
            s = self.data.candles(sym, tf, exp.since, exp.until, 0)
            if len(s) == 0:
                continue
            i = np.searchsorted(s.open_time + ms, days, side="right") - 1
            closes.append(np.where(i >= 0, s.close[np.clip(i, 0, None)], np.nan))
        return robustness.basket_returns(closes) if closes else None
