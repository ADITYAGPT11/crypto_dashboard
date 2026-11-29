"""Record Binance perpetual taker trades live, so today's footprint exists before the archive
publishes it (the archive's daily file appears the next day).

One ``aggTrade`` socket per symbol with its own reconnect loop; one failing never stops the
others. Trades are kept in memory (chunked numpy columns) for the current and previous UTC
day only; :meth:`TradeRecorder.day` reduces them like an archive day, marked incomplete.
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
from datetime import UTC, date, datetime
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


class Socket(Protocol):
    def __aiter__(self) -> AsyncIterator[str | bytes]: ...


Connect = Callable[[str], contextlib.AbstractAsyncContextManager[Socket]]


def _default_connect(url: str) -> contextlib.AbstractAsyncContextManager[Socket]:
    import websockets

    return websockets.connect(url, open_timeout=15, ping_interval=20, max_size=2**22)  # type: ignore[return-value]


@dataclass
class DayBuffer:
    """Trades of one UTC day, appended in chunks."""

    chunks: list[tuple[list[int], list[float], list[float], list[bool]]] = field(
        default_factory=lambda: [([], [], [], [])]
    )
    built: DayData | None = None
    built_at: float = 0.0
    count: int = 0
    #: First live trade's time, and the newest trade time filled in before it by REST.
    first_live: int | None = None
    filled_to: int | None = None

    def add(self, t: int, p: float, q: float, sell: bool) -> None:
        if self.first_live is None:
            self.first_live = t
        c = self.chunks[-1]
        c[0].append(t)
        c[1].append(p)
        c[2].append(q)
        c[3].append(sell)
        self.count += 1
        if len(c[0]) >= 50_000:
            self.chunks.append(([], [], [], []))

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
    ) -> None:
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
        for s in self.configured:
            self._spawn(s)

    async def stop(self) -> None:
        for t in self._tasks:
            t.cancel()
        for t in self._tasks:
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await t
        self._tasks.clear()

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

    def gap(self, symbol: str, day: date) -> tuple[int, int] | None:
        """[start, end) of ``day`` before the first live trade not yet filled by REST."""
        with self._lock:
            buf = self.days.get(symbol, {}).get(day)
            if buf is None or buf.first_live is None:
                return None
            start = int(datetime(day.year, day.month, day.day, tzinfo=UTC).timestamp()) * 1000
            if buf.filled_to is not None:
                start = buf.filled_to + 1
            return (start, buf.first_live) if buf.first_live > start else None

    def backfill(
        self, symbol: str, rows: list[tuple[int, float, float, bool]], before: int
    ) -> None:
        """Add REST-fetched trades (ascending) that precede the first live trade."""
        if not rows:
            return
        day = datetime.fromtimestamp(rows[0][0] / 1000, UTC).date()
        with self._lock:
            buf = self.days.get(symbol, {}).get(day)
            if buf is None or buf.first_live is None:
                return
            end = min(before, buf.first_live)
            after = buf.filled_to if buf.filled_to is not None else -1
            keep = [r for r in rows if after < r[0] < end]
            if not keep:
                return
            buf.chunks.insert(
                0,
                (
                    [r[0] for r in keep],
                    [r[1] for r in keep],
                    [r[2] for r in keep],
                    [r[3] for r in keep],
                ),
            )
            buf.count += len(keep)
            buf.filled_to = keep[-1][0]
            buf.built = None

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
