"""Today's missing ticks from Binance REST (M10): every hole in the live recording (the hours
before the engine started, restarts, socket outages), one hole at a time.

``fapi/v1/aggTrades`` returns at most 1000 trades per call (weight 20 of the 2400/min IP
budget). Pages walk forward by ``fromId``; one call per second keeps us at half the budget, so
SOL's missing day takes a couple of minutes and BTC's (≈1.2M trades) about 20. Trades go into
the recorder's day as they arrive, so the footprint fills in while the download runs. The same
ticks the archive would give: the analysis treats them as such.

Leaving the engine running 24/7 avoids the gap entirely (the recorder never stops).
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Literal, Protocol

import httpx

from greenmtm.common.universe import to_exchange_symbol
from greenmtm.marketdata.binance import SourceUnavailable

REST = "https://fapi.binance.com/fapi/v1/aggTrades"
PAGE = 1000
#: One call a second: 20 weight x 60 = 1200 of the 2400/min IP budget.
MIN_INTERVAL_S = 1.0
#: Hand trades to the recorder every this many pages.
FLUSH_PAGES = 20
RETRY_S = 300.0
#: The first call finds the start by time; the window must be under an hour.
WINDOW_MS = 3_540_000

State = Literal["running", "done", "failed"]
Row = tuple[int, float, float, bool]


class Sink(Protocol):
    def backfill(self, symbol: str, rows: list[Row], start: int, end: int) -> None: ...


Fetch = Callable[[dict[str, str | int]], object]


@dataclass
class Job:
    start: int
    end: int
    state: State = "running"
    reached: int = 0
    error: str | None = None
    finished_at: float = 0.0

    @property
    def progress(self) -> float:
        span = self.end - self.start
        return 1.0 if span <= 0 else max(0.0, min(1.0, (self.reached - self.start) / span))


class TickBackfill:
    def __init__(
        self,
        sink: Sink,
        fetch: Fetch | None = None,
        interval_s: float = MIN_INTERVAL_S,
    ) -> None:
        self.sink = sink
        self._client: httpx.Client | None = None
        self._fetch = fetch or self._http
        self.interval_s = interval_s
        self._pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="backfill")
        self._lock = threading.Lock()
        self.jobs: dict[str, Job] = {}
        #: Spans downloaded completely, per symbol.
        self.covered: dict[str, list[tuple[int, int]]] = {}

    def _http(self, params: dict[str, str | int]) -> object:
        if self._client is None:
            self._client = httpx.Client(timeout=20, headers={"User-Agent": "greenmtm-research/0.1"})
        try:
            res = self._client.get(REST, params=params)
        except httpx.HTTPError as err:
            raise SourceUnavailable(f"Binance REST unreachable: {err}") from err
        if res.status_code != 200:
            raise SourceUnavailable(f"Binance REST HTTP {res.status_code}")
        return res.json()

    def ensure(self, symbol: str, start: int, end: int) -> Job | None:
        """Start (or report) the download of the hole [start, end) for ``symbol``. One job runs
        per symbol; a span already downloaded is not asked for again (a quiet market leaves
        holes REST cannot fill); a failed job is retried after ``RETRY_S``."""
        with self._lock:
            job = self.jobs.get(symbol)
            if job is not None and job.state == "running":
                return job
            if end - start < 60_000 or any(
                a <= start and end <= b for a, b in self.covered.get(symbol, [])
            ):
                return job
            if (
                job is not None
                and job.state == "failed"
                and time.monotonic() - job.finished_at < RETRY_S
            ):
                return job
            job = self.jobs[symbol] = Job(start, end, reached=start)
        self._pool.submit(self._run, symbol, job)
        return job

    def _run(self, symbol: str, job: Job) -> None:
        sym = to_exchange_symbol(symbol)
        rows: list[Row] = []
        pages = 0
        last_call = 0.0

        def call(params: dict[str, str | int]) -> list[dict[str, object]]:
            nonlocal last_call
            wait = last_call + self.interval_s - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            last_call = time.monotonic()
            body = self._fetch({"symbol": sym, "limit": PAGE, **params})
            return [r for r in body if isinstance(r, dict)] if isinstance(body, list) else []

        try:
            # Find the first trade: hour-wide windows by time, then pages by id.
            page: list[dict[str, object]] = []
            cursor = job.start
            while not page and cursor < job.end:
                page = call({"startTime": cursor, "endTime": min(cursor + WINDOW_MS, job.end) - 1})
                if not page:
                    cursor += WINDOW_MS
                    job.reached = cursor
            while page:
                last_id = 0
                for r in page:
                    t = int(str(r["T"]))
                    last_id = int(str(r["a"]))
                    if t >= job.end:
                        page = []
                        break
                    rows.append((t, float(str(r["p"])), float(str(r["q"])), bool(r["m"])))
                    job.reached = t
                pages += 1
                if pages % FLUSH_PAGES == 0 and rows:
                    self.sink.backfill(symbol, rows, job.start, job.end)
                    rows = []
                if not page:
                    break
                page = call({"fromId": last_id + 1})
            if rows:
                self.sink.backfill(symbol, rows, job.start, job.end)
            job.reached = job.end
            job.state = "done"
            with self._lock:
                self.covered.setdefault(symbol, []).append((job.start, job.end))
        except (SourceUnavailable, KeyError, ValueError) as err:
            if rows:
                self.sink.backfill(symbol, rows, job.start, job.end)
            job.state, job.error = "failed", str(err)
        finally:
            job.finished_at = time.monotonic()
