"""The forward log's loop, a daemon thread in the API process (Phase 4).

Shortly after each candle close of a watched timeframe (and at least every ``RECHECK_MS``), for
every watched coin: download the new candles, run the same ``analyze`` the chart runs, log new
double confirmations, decide the outcomes that can be decided, then send the alerts due.
One coin failing never stops the others. About 0.15 s of analysis per coin and timeframe.
"""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import cast

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.confirmation import Record
from greenmtm.analysis.engine import analyze
from greenmtm.common.series import Series
from greenmtm.common.timeframes import TF_MS, Timeframe, last_closed_open
from greenmtm.forward.alerts import AlertError, Notifier, message
from greenmtm.forward.store import Alert, Case, ForwardStore
from greenmtm.forward.watch import detect, resolve
from greenmtm.research.store import ResearchStore

log = logging.getLogger(__name__)

FORWARD_TFS: tuple[Timeframe, ...] = ("15m", "1h", "4h", "1d")
#: Candles analysed per coin (the scanner's window).
LIMIT = 1500
#: Wait after a close before looking (the exchange publishes the closed candle).
SETTLE_MS = 20_000
#: Look again at least this often (catches candles that arrived late).
RECHECK_MS = 10 * 60_000
TICK_S = 15.0

#: ``load(symbol, tf, since_ms, now_ms)`` -> closed candles (downloading what is missing).
Loader = Callable[[str, Timeframe, int, int], Series]


@dataclass(slots=True)
class JobState:
    #: Per timeframe: when the last pass finished (ms).
    checked: dict[str, int] = field(default_factory=dict[str, int])
    #: Per timeframe: open time of the newest closed candle the last pass expected.
    seen: dict[str, int] = field(default_factory=dict[str, int])
    #: Per timeframe: the newest candle any coin had on the last pass (shows a lagging source).
    newest: dict[str, int] = field(default_factory=dict[str, int])
    #: Coins that failed on the last pass of each timeframe.
    failed: dict[str, list[str]] = field(default_factory=dict[str, list[str]])
    error: str | None = None


class ForwardJob:
    def __init__(
        self,
        store: ForwardStore,
        studies: ResearchStore,
        load: Loader,
        symbols: tuple[str, ...],
        tfs: tuple[Timeframe, ...] = FORWARD_TFS,
        notifier: Notifier | None = None,
    ) -> None:
        self.store = store
        self.studies = studies
        self.load = load
        self.symbols = symbols
        self.tfs = tfs
        self.notifier = notifier
        self.state = JobState()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def backtest(self, tf: str) -> tuple[Record | None, str | None]:
        """The pooled study's "double" record on ``tf`` (current rule set only) and its verdict."""
        got = self.studies.get(cast(Timeframe, tf))
        if got is None or got[1] != RULESET_VERSION:
            return None, None
        g = next((g for g in got[0].groups if g.group == "double"), None)
        return (g.all, g.verdict) if g else (None, None)

    def check(self, tf: Timeframe, now: int) -> list[Case]:
        """One pass over every coin on ``tf``. Returns the cases logged by this pass."""
        started = self.store.started(RULESET_VERSION, now)
        since = last_closed_open(now, tf) - (LIMIT - 1) * TF_MS[tf]
        new: list[Case] = []
        failed: list[str] = []
        newest = 0
        for sym in self.symbols:
            try:
                s = self.load(sym, tf, since, now)
                if len(s) == 0:
                    raise ValueError("no candles")
                newest = max(newest, int(s.open_time[-1]))
                a = analyze(s)
                for c in detect(s, a, sym, tf, RULESET_VERSION, started, now):
                    if self.store.add(c):
                        new.append(c)
                        log.info("forward: logged %s", c.id)
                for c in self.store.pending(RULESET_VERSION, sym, tf):
                    o = resolve(s, c, now)
                    if o is not None:
                        self.store.resolve(c.id, o)
            except Exception:
                failed.append(sym)
                log.exception("forward %s %s failed", sym, tf)
        self.state.failed[tf] = failed
        self.state.newest[tf] = newest
        self.state.checked[tf] = int(time.time() * 1000)
        self.alert(now)
        return new

    def alert(self, now: int) -> None:
        """Send every alert due. A case found more than one candle after its close is logged
        but not alerted (``late``): the alert would arrive after the moment it describes."""
        due = self.store.alerts_due(RULESET_VERSION)
        if not due:
            return
        records = self.store.tallies(RULESET_VERSION)
        for c in due:
            if self.notifier is None:
                self.store.put_alert(c.id, Alert("off", 0, None, now))
                continue
            if c.lag_ms > TF_MS[cast(Timeframe, c.tf)]:
                self.store.put_alert(c.id, Alert("late", 0, None, now))
                continue
            tally, other = records.get(c.tf, (None, 0))
            fwd = tally.record() if tally else Record(0, 0, 0.0, 0.0, 0.5)
            back, verdict = self.backtest(c.tf)
            tries = self.store.tries(c.id) + 1
            try:
                self.notifier.send(message(c, back, verdict, fwd, other))
                self.store.put_alert(c.id, Alert("sent", tries, None, now))
            except AlertError as err:
                self.store.put_alert(c.id, Alert("failed", tries, str(err), now))
                log.warning("forward alert %s failed: %s", c.id, err)

    def due(self, tf: Timeframe, now: int) -> bool:
        expect = last_closed_open(now - SETTLE_MS, tf)
        return (
            self.state.seen.get(tf) != expect or now - self.state.checked.get(tf, 0) >= RECHECK_MS
        )

    def tick(self, now: int) -> None:
        for tf in self.tfs:
            if self._stop.is_set():
                return
            if not self.due(tf, now):
                continue
            self.state.seen[tf] = last_closed_open(now - SETTLE_MS, tf)
            try:
                self.check(tf, now)
                self.state.error = None
            except Exception as err:  # keep the API up whatever happens here
                self.state.error = f"{tf}: {type(err).__name__}"
                log.exception("forward %s failed", tf)

    def _loop(self) -> None:
        while not self._stop.is_set():
            self.tick(int(time.time() * 1000))
            self._stop.wait(TICK_S)

    def start(self) -> None:
        if self._thread is None:
            self._thread = threading.Thread(target=self._loop, name="forward", daemon=True)
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()
