"""Record Binance perpetual taker trades live, so today's footprint exists before the archive
publishes it (the archive's daily file appears the next day).

One ``aggTrade`` socket per symbol with its own reconnect loop; one failing never stops the
others. Trades are kept in memory for the current and previous UTC day; :meth:`TradeRecorder.day`
reduces them like an archive day, marked incomplete. With a ``store`` directory, new trades are
also written to small ``.npz`` chunks every minute and read back on start, so restarting the
engine keeps today. :meth:`TradeRecorder.holes` lists the spans with no trade (before the first
recording, engine restarts, socket outages) for the REST backfill.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import threading
import time
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from greenmtm.common.universe import to_exchange_symbol
from greenmtm.orderflow.ticks import DayData, Trades, build_day

log = logging.getLogger(__name__)

WS = "wss://fstream.binance.com/market/stream?streams={sym}@aggTrade"
BACKOFF_S = (1.0, 2.0, 5.0, 15.0, 30.0, 60.0)
MAX_SYMBOLS = 6
DAY_MS = 86_400_000
#: A reduced day is rebuilt at most this often (seconds).
REBUILD_S = 20.0
#: New trades are written to disk this often (seconds).
SAVE_S = 60.0
#: A span this long with no trade at all counts as missing data (not a quiet market).
MIN_HOLE_MS = 5 * 60_000

Row = tuple[int, float, float, bool]


class Socket(Protocol):
    def __aiter__(self) -> AsyncIterator[str | bytes]: ...


Connect = Callable[[str], contextlib.AbstractAsyncContextManager[Socket]]


def _default_connect(url: str) -> contextlib.AbstractAsyncContextManager[Socket]:
    import websockets

    return websockets.connect(url, open_timeout=15, ping_interval=20, max_size=2**22)  # type: ignore[return-value]


@dataclass
class DayBuffer:
    """Trades of one UTC day, appended in chunks (any order; sorted when read)."""

    chunks: list[tuple[list[int], list[float], list[float], list[bool]]] = field(
        default_factory=lambda: [([], [], [], [])]
    )
    built: DayData | None = None
    built_at: float = 0.0
    count: int = 0
    #: Trades not written to disk yet.
    unsaved: list[Row] = field(default_factory=lambda: list[Row]())

    def add(self, t: int, p: float, q: float, sell: bool) -> None:
        c = self.chunks[-1]
        c[0].append(t)
        c[1].append(p)
        c[2].append(q)
        c[3].append(sell)
        self.count += 1
        self.unsaved.append((t, p, q, sell))
        if len(c[0]) >= 50_000:
            self.chunks.append(([], [], [], []))

    def extend(self, rows: list[Row], save: bool = True) -> None:
        self.chunks.insert(
            0,
            (
                [r[0] for r in rows],
                [r[1] for r in rows],
                [r[2] for r in rows],
                [r[3] for r in rows],
            ),
        )
        self.count += len(rows)
        if save:
            self.unsaved.extend(rows)
        self.built = None

    def times(self) -> np.ndarray:
        return np.sort(np.array([x for c in self.chunks for x in c[0]], dtype=np.int64))

    def trades(self) -> Trades:
        t = np.array([x for c in self.chunks for x in c[0]], dtype=np.int64)
        p = np.array([x for c in self.chunks for x in c[1]], dtype=np.float64)
        q = np.array([x for c in self.chunks for x in c[2]], dtype=np.float64)
        s = np.array([x for c in self.chunks for x in c[3]], dtype=bool)
        o = np.argsort(t, kind="stable")
        return Trades(t[o], p[o], q[o], s[o])


@dataclass
class Feed:
    state: str = "connecting"
    error: str | None = None
    since: int | None = None


class TradeRecorder:
    def __init__(
        self,
        symbols: tuple[str, ...],
        *,
        connect: Connect | None = None,
        now: Callable[[], int] = lambda: int(time.time() * 1000),
        store: Path | None = None,
    ) -> None:
        #: Where today's trades are kept across restarts (None = memory only).
        self.store = store
        self.configured = symbols
        self._connect = connect or _default_connect
        self._now = now
        self.days: dict[str, dict[date, DayBuffer]] = {}
        self.feeds: dict[str, Feed] = {}
        self._tasks: list[asyncio.Task[None]] = []
        self._loop: asyncio.AbstractEventLoop | None = None
        self._lock = threading.Lock()

    async def start(self) -> None:
        self._loop = asyncio.get_running_loop()
        if self.store is not None:
            await asyncio.to_thread(self.load)
            self._tasks.append(asyncio.create_task(self._saver()))
        for s in self.configured:
            self._spawn(s)

    async def stop(self) -> None:
        for t in self._tasks:
            t.cancel()
        for t in self._tasks:
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await t
        self._tasks.clear()
        if self.store is not None:
            await asyncio.to_thread(self.save)

    async def _saver(self) -> None:
        while True:
            await asyncio.sleep(SAVE_S)
            try:
                await asyncio.to_thread(self.save)
            except Exception as err:  # disk full etc.: keep recording in memory
                log.info("trades save: %s", err)

    # Persistence ----------------------------------------------------------------------

    def save(self) -> None:
        """Write trades not saved yet, one small chunk file per symbol and day."""
        if self.store is None:
            return
        with self._lock:
            todo = [
                (sym, day, buf.unsaved)
                for sym, days in self.days.items()
                for day, buf in days.items()
                if buf.unsaved
            ]
            for days in self.days.values():
                for buf in days.values():
                    buf.unsaved = []
        for sym, day, rows in todo:
            folder = self.store / sym / day.isoformat()
            folder.mkdir(parents=True, exist_ok=True)
            arr = np.array(rows, dtype=np.float64)
            path = folder / f"{int(time.time() * 1000)}-{len(rows)}.npz"
            tmp = path.with_suffix(".tmp.npz")
            np.savez_compressed(
                tmp, t=arr[:, 0].astype(np.int64), p=arr[:, 1], q=arr[:, 2], s=arr[:, 3] > 0.5
            )
            tmp.rename(path)

    def load(self) -> None:
        """Read back today's and yesterday's saved trades; delete older days."""
        if self.store is None or not self.store.exists():
            return
        today = datetime.fromtimestamp(self._now() / 1000, UTC).date()
        keep = {today, today - timedelta(days=1)}
        for sym_dir in self.store.iterdir():
            if not sym_dir.is_dir():
                continue
            for day_dir in sym_dir.iterdir():
                try:
                    day = date.fromisoformat(day_dir.name)
                except ValueError:
                    continue
                if day not in keep:
                    for f in day_dir.glob("*"):
                        f.unlink()
                    day_dir.rmdir()
                    continue
                rows: list[Row] = []
                for f in sorted(day_dir.glob("*.npz")):
                    if f.name.endswith(".tmp.npz"):
                        continue
                    with np.load(f) as z:
                        rows.extend(
                            zip(
                                z["t"].tolist(),
                                z["p"].tolist(),
                                z["q"].tolist(),
                                z["s"].tolist(),
                                strict=True,
                            )
                        )
                if rows:
                    with self._lock:
                        buf = self.days.setdefault(sym_dir.name, {}).setdefault(day, DayBuffer())
                        buf.extend(rows, save=False)

    def ensure(self, symbol: str) -> bool:
        """Start recording ``symbol`` if there is room; True when it is (now) recorded."""
        if symbol in self.feeds:
            return True
        if self._loop is None or len(self.feeds) >= MAX_SYMBOLS:
            return False
        self._loop.call_soon_threadsafe(self._spawn, symbol)
        return True

    def _spawn(self, symbol: str) -> None:
        if symbol in self.feeds:
            return
        self.feeds[symbol] = Feed()
        self.days.setdefault(symbol, {})
        self._tasks.append(asyncio.create_task(self._run(symbol)))

    def on_message(self, symbol: str, raw: str | bytes) -> None:
        msg: Any = json.loads(raw)
        d = msg.get("data", msg)
        if d.get("e") != "aggTrade":
            return
        t = int(d["T"])
        day = datetime.fromtimestamp(t / 1000, UTC).date()
        with self._lock:
            days = self.days.setdefault(symbol, {})
            buf = days.get(day)
            if buf is None:
                buf = days[day] = DayBuffer()
                for old in sorted(days)[:-2]:
                    del days[old]
            buf.add(t, float(d["p"]), float(d["q"]), bool(d["m"]))

    def holes(self, symbol: str, day: date, now: int) -> list[tuple[int, int]]:
        """[start, end) spans of ``day`` with no trade for ``MIN_HOLE_MS`` or more, up to the
        newest trade: before the first recording, engine restarts, socket outages. Empty
        when this symbol is not being recorded (nothing to anchor the day to)."""
        with self._lock:
            buf = self.days.get(symbol, {}).get(day)
            if buf is None or buf.count == 0:
                return []
            t = buf.times()
        start = int(datetime(day.year, day.month, day.day, tzinfo=UTC).timestamp()) * 1000
        edges = np.concatenate(([start - 1], t))
        gaps = np.diff(edges)
        idx = np.flatnonzero(gaps >= MIN_HOLE_MS)
        return [(int(edges[k]) + 1, int(edges[k + 1])) for k in idx if edges[k + 1] <= now]

    def backfill(self, symbol: str, rows: list[Row], start: int, end: int) -> None:
        """Add REST-fetched trades that fall inside the hole [start, end)."""
        keep = [r for r in rows if start <= r[0] < end]
        if not keep:
            return
        day = datetime.fromtimestamp(keep[0][0] / 1000, UTC).date()
        with self._lock:
            buf = self.days.get(symbol, {}).get(day)
            if buf is None:
                return
            buf.extend(keep)

    def day(self, symbol: str, day: date) -> DayData | None:
        """The recorded part of ``day`` reduced (incomplete), or None when nothing recorded."""
        with self._lock:
            buf = self.days.get(symbol, {}).get(day)
            if buf is None or buf.count == 0:
                return None
            if buf.built is not None and time.monotonic() - buf.built_at < REBUILD_S:
                return buf.built
            trades = buf.trades()
        built = build_day(symbol, day, trades, complete=False)
        with self._lock:
            buf.built, buf.built_at = built, time.monotonic()
        return built

    def recorded(self) -> list[str]:
        return list(self.feeds)

    async def _run(self, symbol: str) -> None:
        feed = self.feeds[symbol]
        url = WS.format(sym=to_exchange_symbol(symbol).lower())
        attempt = 0
        while True:
            started = time.monotonic()
            try:
                async with self._connect(url) as ws:
                    feed.state, feed.error, feed.since = "live", None, self._now()
                    async for raw in ws:
                        self.on_message(symbol, raw)
                feed.state = "connecting"
            except asyncio.CancelledError:
                raise
            except Exception as err:
                feed.state, feed.error = "down", (str(err).splitlines() or [type(err).__name__])[0]
                log.info("trades %s: %s", symbol, feed.error)
            if time.monotonic() - started > 60:
                attempt = 0
            await asyncio.sleep(BACKOFF_S[min(attempt, len(BACKOFF_S) - 1)])
            attempt += 1
