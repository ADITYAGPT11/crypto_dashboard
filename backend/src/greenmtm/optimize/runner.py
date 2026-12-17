"""Runs experiments in the background of the API: one at a time, in parallel worker processes.

- **Exhaustive**: every configuration of the grid; identical tests (``Config.effective``) run
  once and their result is stored for each of them.
- **Parallel**: chunks of one indicator group (timeframe x EMA pair x ATR period) go to a pool
  of worker processes; each worker keeps its datasets and indicators cached between chunks.
- **Pause / resume / cancel**: no new chunks are sent; chunks in flight finish and are stored.
  Results are stored as they arrive, so a paused, failed or interrupted experiment resumes
  where it stopped (an experiment running when the engine stopped resumes when it starts).
- **Reproducible**: the data window is fixed in the spec and the data's fingerprint is stored
  on the first run; a resume on different data fails instead of mixing results.
"""

from __future__ import annotations

import json
import logging
import multiprocessing as mp
import os
import threading
import time
from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from greenmtm.optimize.backtest import Dataset, Lab
from greenmtm.optimize.data import OptData, fingerprint
from greenmtm.optimize.experiment import Spec
from greenmtm.optimize.space import Config, OptTimeframe, chunks
from greenmtm.optimize.store import ExperimentRow, OptStore
from greenmtm.store.sqlite import Store

log = logging.getLogger(__name__)

CHUNK = 48
IDLE_S = 2.0


def default_workers() -> int:
    return max(1, (os.cpu_count() or 2) - 1)


# -- worker side --------------------------------------------------------------------------------

_DATASETS: dict[tuple[str, str, OptTimeframe], Lab] = {}
_KEEP = 2


def load_dataset(data: OptData, spec: Spec, tf: OptTimeframe) -> Dataset:
    w = spec.window
    parts = []
    for sym in spec.symbols:
        s = data.candles(sym, tf, w.since, w.until, spec.warmup(tf))
        f = data.funding(sym, w.since, w.until)
        parts.append((sym, s, f))
    return Dataset.build(tf, w, parts)


def _lab(db_path: str, key: str, spec: Spec, tf: OptTimeframe) -> Lab:
    k = (db_path, key, tf)
    lab = _DATASETS.get(k)
    if lab is None:
        data = OptData(Store(db_path))
        lab = Lab(load_dataset(data, spec, tf), spec.account)
        while len(_DATASETS) >= _KEEP:
            _DATASETS.pop(next(iter(_DATASETS)))
        _DATASETS[k] = lab
    return lab


def run_chunk(
    db_path: str, key: str, spec_json: dict[str, Any], indices: list[int]
) -> list[tuple[int, dict[str, float]]]:
    """Top level (runs in a worker): backtest ``indices`` of the experiment's grid."""
    spec = Spec.from_json(spec_json)
    out: list[tuple[int, dict[str, float]]] = []
    lab: Lab | None = None
    group: tuple[Any, ...] | None = None
    for i in indices:
        cfg: Config = spec.space.config(i)
        if lab is None or cfg.group != group:
            lab = _lab(db_path, key, spec, cfg.tf)
            if group is not None and cfg.group != group:
                lab.reset_exits()
            group = cfg.group
        out.append((i, lab.run(cfg)))
    return out


# -- API side -----------------------------------------------------------------------------------


@dataclass(slots=True)
class Progress:
    phase: str = "queued"  # queued | data | running | idle
    message: str = ""
    rate: float = 0.0  # configurations per second (this run)
    eta_s: float | None = None
    started: float = field(default_factory=time.monotonic)


Executor = Callable[[int], Any]


class OptimizerRunner:
    def __init__(
        self,
        store: OptStore,
        data: OptData,
        db_path: Path | str,
        workers: int | None = None,
        executor: Executor | None = None,
    ) -> None:
        self.store = store
        self.data = data
        self.db_path = str(db_path)
        self.workers = workers or default_workers()
        self.executor = executor
        self.progress: dict[str, Progress] = {}
        self.flags: dict[str, str] = {}  # id -> "pause" | "cancel"
        self._wake = threading.Event()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.current: str | None = None

    # control -----------------------------------------------------------------------------
    def submit(self, spec: Spec, name: str) -> ExperimentRow:
        row = self.store.create(name, spec.to_json(), spec.space.total)
        self._wake.set()
        return row

    def pause(self, eid: str) -> None:
        row = self.store.get(eid)
        if row and row.status in ("queued", "running"):
            if self.current == eid:
                self.flags[eid] = "pause"
            else:
                self.store.update(eid, status="paused")

    def resume(self, eid: str) -> None:
        row = self.store.get(eid)
        if row and row.status in ("paused", "failed", "cancelled"):
            self.store.update(eid, status="queued", error=None)
            self._wake.set()

    def cancel(self, eid: str) -> None:
        row = self.store.get(eid)
        if row and row.status in ("queued", "running", "paused"):
            if self.current == eid:
                self.flags[eid] = "cancel"
            else:
                self.store.update(eid, status="cancelled")

    def delete(self, eid: str) -> None:
        if self.current == eid:
            self.flags[eid] = "cancel"
            for _ in range(200):
                if self.current != eid:
                    break
                time.sleep(0.05)
        self.store.delete(eid)

    # loop --------------------------------------------------------------------------------
    def start(self) -> None:
        for row in self.store.all():
            if row.status == "running":  # the engine stopped mid-run: carry on
                self.store.update(row.id, status="queued")
        if self._thread is None:
            self._thread = threading.Thread(target=self._loop, name="optimizer", daemon=True)
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._wake.set()
        if self.current:
            self.flags[self.current] = "stop"

    def _next(self) -> ExperimentRow | None:
        queued = [r for r in self.store.all() if r.status == "queued"]
        return min(queued, key=lambda r: r.created_at) if queued else None

    def _loop(self) -> None:
        while not self._stop.is_set():
            row = self._next()
            if row is None:
                self._wake.wait(IDLE_S)
                self._wake.clear()
                continue
            try:
                self.run(row)
            except Exception as err:  # keep the API up whatever happens here
                log.exception("experiment %s failed", row.id)
                self.store.update(row.id, status="failed", error=str(err)[:500])
            finally:
                self.current = None
                self.flags.pop(row.id, None)

    def prepare(self, spec: Spec, eid: str | None = None) -> str:
        """Download what is missing and return the data's fingerprint."""
        w = spec.window
        parts = []
        for tf in spec.space.tf:
            for k, sym in enumerate(spec.symbols):
                if eid:
                    self.progress[eid].message = f"candles {tf} {sym} ({k + 1}/{len(spec.symbols)})"
                self.data.ensure(sym, tf, w.since, w.until, spec.warmup(tf))
        for k, sym in enumerate(spec.symbols):
            if eid:
                self.progress[eid].message = f"funding {sym} ({k + 1}/{len(spec.symbols)})"
            if spec.account.funding:
                self.data.ensure_funding(sym, w.since, w.until)
        for tf in spec.space.tf:
            for sym in spec.symbols:
                s = self.data.candles(sym, tf, w.since, w.until, spec.warmup(tf))
                parts.append((f"{sym}|{tf}", s, self.data.funding(sym, w.since, w.until)))
        return fingerprint(parts)

    def run(self, row: ExperimentRow) -> None:
        eid = row.id
        self.current = eid
        spec = Spec.from_json(row.spec)
        prog = self.progress[eid] = Progress(phase="data", message="checking data")
        self.store.update(
            eid, status="running", started_at=row.started_at or int(time.time() * 1000)
        )
        fp = self.prepare(spec, eid)
        start = self.data.first_day(spec.symbols, spec.space.tf)
        if not row.fingerprint and start is not None and start > spec.since:
            # Nothing computed yet: start the window where the data starts, so CAGR, Sharpe
            # and the in-sample / out-of-sample split are not diluted by years without candles.
            spec = replace(spec, since=start)
            self.store.update(eid, spec=json.dumps(spec.to_json()))
            fp = self.prepare(spec, eid)
        if row.fingerprint and row.fingerprint != fp:
            raise RuntimeError(
                "the stored data changed since this experiment started (fingerprint "
                f"{row.fingerprint} → {fp}); re-run it as a new experiment"
            )
        self.store.update(eid, fingerprint=fp)
        if self.flags.get(eid):
            self._finish(eid)
            return

        # Identical tests run once.
        space = spec.space
        done = self.store.done_indices(eid)
        members: dict[tuple[Any, ...], list[int]] = {}
        for i in range(space.total):
            members.setdefault(space.config(i).effective, []).append(i)
        todo = [m[0] for m in members.values() if not all(j in done for j in m)]
        reps = {m[0]: m for m in members.values()}
        by_group: dict[tuple[Any, ...], list[int]] = {}
        for i in todo:
            by_group.setdefault(space.config(i).group, []).append(i)
        tasks = [c for g in by_group.values() for c in chunks(g, CHUNK)]
        prog.phase = "running"
        prog.message = f"{len(todo):,} distinct tests to run"
        prog.started = time.monotonic()
        base_done = len(done)
        key = f"{eid}:{fp}"
        t_run = time.monotonic()
        pool = self._pool()
        pending: set[Future[list[tuple[int, dict[str, float]]]]] = set()
        it = iter(tasks)
        ran = 0
        try:
            while True:
                stop = self.flags.get(eid)
                while not stop and len(pending) < self.workers * 2:
                    nxt = next(it, None)
                    if nxt is None:
                        break
                    pending.add(pool.submit(run_chunk, self.db_path, key, spec.to_json(), nxt))
                if not pending:
                    break
                finished, pending = wait(pending, timeout=1.0, return_when=FIRST_COMPLETED)
                for fut in finished:
                    res = fut.result()
                    rows = [(j, m) for i, m in res for j in reps[i]]
                    n = self.store.put_results(eid, rows)
                    ran += len(res)
                    el = time.monotonic() - prog.started
                    prog.rate = (n - base_done) / el if el > 0 else 0.0
                    left = space.total - n
                    prog.eta_s = left / prog.rate if prog.rate > 0 else None
                    prog.message = f"{n:,} / {space.total:,}"
        finally:
            pool.shutdown(wait=True, cancel_futures=True)
            secs = time.monotonic() - t_run
            got = self.store.get(eid)
            self.store.update(eid, seconds=(got.seconds if got else 0.0) + secs)
        log.info("experiment %s: %d distinct tests in %.0fs", eid, ran, time.monotonic() - t_run)
        self._finish(eid)

    def _finish(self, eid: str) -> None:
        flag = self.flags.get(eid)
        got = self.store.get(eid)
        if got is None:
            return
        if flag == "cancel":
            status = "cancelled"
        elif flag in ("pause", "stop"):
            status = "paused" if flag == "pause" else "queued"
        elif got.done >= got.total:
            status = "done"
        else:
            status = "paused"
        self.store.update(
            eid, status=status, finished_at=int(time.time() * 1000) if status == "done" else None
        )
        self.progress[eid].phase = "idle"

    def _pool(self) -> Any:
        if self.executor is not None:
            return self.executor(self.workers)
        return ProcessPoolExecutor(max_workers=self.workers, mp_context=mp.get_context("spawn"))
