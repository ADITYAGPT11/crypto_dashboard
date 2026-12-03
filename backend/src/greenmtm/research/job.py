"""Keeps the pooled study fresh inside the API process, without slowing the API.

Each timeframe runs in a child process (the analysis is CPU-bound), one at a time, when its
stored study is missing, from an older rule set or older than ``REFRESH_MS``.
"""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.common.series import Series
from greenmtm.common.timeframes import Timeframe
from greenmtm.marketdata.history import History
from greenmtm.research.pooled import DAYS, Study, run
from greenmtm.research.store import ResearchStore
from greenmtm.store.sqlite import Store

log = logging.getLogger(__name__)

#: Order of work: the chart's default first, the slowest last.
RESEARCH_TFS: tuple[Timeframe, ...] = ("4h", "1d", "1h", "15m")
REFRESH_MS = 24 * 3_600_000
CHECK_S = 600.0


def run_tf(db_path: str, symbols: list[str], tf: Timeframe, days: int = DAYS) -> Study:
    """One timeframe, start to finish (downloads what is missing). Top level: runs in a child."""
    history = History(Store(db_path))

    def load(sym: str, t: Timeframe, since: int, now: int) -> Series:
        history.ensure(sym, t, since, now)
        return history.load(sym, t, since, now)

    return run(load, symbols, tf, days)


Runner = Callable[[str, list[str], Timeframe, int], Study]


@dataclass(slots=True)
class JobState:
    running: Timeframe | None = None
    error: str | None = None


class ResearchJob:
    def __init__(
        self,
        store: ResearchStore,
        db_path: Path,
        symbols: tuple[str, ...],
        days: int = DAYS,
        runner: Runner | None = None,
    ) -> None:
        self.store = store
        self.db_path = db_path
        self.symbols = list(symbols)
        self.days = days
        self.runner = runner
        self.state = JobState()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def due(self, tf: Timeframe, now: int) -> bool:
        got = self.store.get(tf)
        if got is None:
            return True
        study, ruleset = got
        return ruleset != RULESET_VERSION or now - study.computed_at > REFRESH_MS

    def run_once(self, tf: Timeframe) -> Study:
        self.state.running = tf
        try:
            if self.runner is not None:
                study = self.runner(str(self.db_path), self.symbols, tf, self.days)
            else:
                with ProcessPoolExecutor(max_workers=1) as pool:
                    study = pool.submit(
                        run_tf, str(self.db_path), self.symbols, tf, self.days
                    ).result()
            self.store.put(study, RULESET_VERSION)
            self.state.error = None
            log.info(
                "research %s: %d coins, %d tested, %d pass, %.0fs",
                tf,
                len(study.coins),
                study.tested,
                study.passed,
                study.seconds,
            )
            return study
        finally:
            self.state.running = None

    def _loop(self) -> None:
        while not self._stop.is_set():
            for tf in RESEARCH_TFS:
                if self._stop.is_set():
                    return
                if not self.due(tf, int(time.time() * 1000)):
                    continue
                try:
                    self.run_once(tf)
                except Exception as err:  # keep the API up whatever happens here
                    self.state.error = f"{tf}: {err}"
                    log.exception("research %s failed", tf)
            self._stop.wait(CHECK_S)

    def start(self) -> None:
        if self._thread is None:
            self._thread = threading.Thread(target=self._loop, name="research", daemon=True)
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()
