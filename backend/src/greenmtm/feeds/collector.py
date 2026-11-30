"""Runs every venue's public streams for the coins asked for, inside the engine (24/7).

Hot path per message: read the frame, stamp ``recv``, ``orjson`` parse, the venue's pure
``parse``, ``Hub.publish`` (no await, no I/O). Sockets run with compression off (no inflate
cost per frame) and their own reconnect loop with back-off, re-sending subscriptions on every
connect; one venue failing never touches the others. The store is written every few seconds
from a worker thread, never on the hot path.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import time
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass, field
from typing import Any, Literal, Protocol

import httpx
import orjson

from greenmtm.feeds.hub import Hub, Minute
from greenmtm.feeds.model import VENUES, Liquidation, Venue
from greenmtm.feeds.store import FlowStore
from greenmtm.feeds.venues import BUILDERS, Poll, Stream

log = logging.getLogger(__name__)

BACKOFF_S = (0.5, 1.0, 2.0, 5.0, 15.0, 30.0)
FLUSH_S = 5.0
MAX_COINS = 6
DAY_MS = 86_400_000

State = Literal["connecting", "live", "down"]


def now_ms() -> int:
    return time.time_ns() // 1_000_000


@dataclass(slots=True)
class Feed:
    venue: Venue
    name: str
    state: State = "connecting"
    error: str | None = None
    since: int = field(default_factory=now_ms)
    messages: int = 0
    last: int = 0

    def set(self, state: State, error: str | None = None) -> None:
        if state != self.state:
            self.since = now_ms()
        self.state, self.error = state, error


class Socket(Protocol):
    def __aiter__(self) -> AsyncIterator[str | bytes]: ...
    async def send(self, message: str) -> None: ...


Connect = Callable[[str], contextlib.AbstractAsyncContextManager[Socket]]


def _default_connect(url: str) -> contextlib.AbstractAsyncContextManager[Socket]:
    import websockets

    return websockets.connect(  # type: ignore[return-value]
        url, open_timeout=15, ping_interval=20, max_size=2**23, compression=None
    )


class FlowCollector:
    def __init__(
        self,
        store: FlowStore | None,
        bases: tuple[str, ...],
        venues: tuple[Venue, ...] = VENUES,
        connect: Connect = _default_connect,
        retention_days: int = 30,
    ) -> None:
        self.hub = Hub()
        self.store = store
        self.venues = venues
        self.retention_days = retention_days
        self.feeds: dict[str, list[Feed]] = {}
        self._initial = bases
        self._connect = connect
        self._tasks: dict[str, list[asyncio.Task[None]]] = {}
        self._writer: asyncio.Task[None] | None = None
        self._client: httpx.AsyncClient | None = None
        self._running = False

    # Lifecycle ----------------------------------------------------------------------

    async def start(self) -> None:
        self._running = True
        self._client = httpx.AsyncClient(
            timeout=10, headers={"User-Agent": "greenmtm-research/0.1"}
        )
        for b in self._initial:
            self.ensure(b)
        if self.store:
            self._writer = asyncio.create_task(self._write_loop())

    async def stop(self) -> None:
        self._running = False
        tasks = [t for ts in self._tasks.values() for t in ts]
        if self._writer:
            tasks.append(self._writer)
        for t in tasks:
            t.cancel()
        for t in tasks:
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await t
        self._tasks.clear()
        self._writer = None
        self.flush()
        if self._client:
            await self._client.aclose()
            self._client = None

    def ensure(self, base: str) -> bool:
        """Collect ``base`` (e.g. "BTC") if not already; False when the coin limit is reached."""
        if base in self._tasks:
            return True
        if not self._running or len(self._tasks) >= MAX_COINS:
            return False
        feeds: list[Feed] = []
        tasks: list[asyncio.Task[None]] = []
        for v in self.venues:
            streams, polls = BUILDERS[v](base)
            for s in streams:
                f = Feed(v, s.name)
                feeds.append(f)
                tasks.append(asyncio.create_task(self._stream(base, s, f)))
            for p in polls:
                f = Feed(v, p.name)
                feeds.append(f)
                tasks.append(asyncio.create_task(self._poll(p, f)))
        self.feeds[base] = feeds
        self._tasks[base] = tasks
        self.hub.coin(base)
        return True

    def collected(self) -> list[str]:
        return sorted(self._tasks)

    # Streams ------------------------------------------------------------------------

    async def _stream(self, base: str, s: Stream, f: Feed) -> None:
        attempt = 0
        while True:
            started = time.monotonic()
            try:
                await self._session(s, f)
                f.set("connecting")
            except asyncio.CancelledError:
                raise
            except Exception as err:
                f.set("down", (str(err).splitlines() or [type(err).__name__])[0][:200])
                log.info("flow %s %s %s: %s", base, s.venue, s.name, f.error)
            if time.monotonic() - started > 60:
                attempt = 0
            await asyncio.sleep(BACKOFF_S[min(attempt, len(BACKOFF_S) - 1)])
            attempt += 1

    async def _session(self, s: Stream, f: Feed) -> None:
        if s.prepare and self._client:
            url, read = s.prepare
            res = await self._client.get(url)
            res.raise_for_status()
            read(res.json(), s.ctx)
        publish = self.hub.publish
        parse = s.parse
        async with self._connect(s.url) as ws:
            for sub in s.subscribe:
                await ws.send(orjson.dumps(sub).decode())
            pinger = asyncio.create_task(self._ping(ws, s.ping)) if s.ping else None
            f.set("live")
            try:
                async for raw in ws:
                    recv = time.time_ns() // 1_000_000
                    f.messages += 1
                    f.last = recv
                    if raw == "pong" or raw == b"pong":
                        continue
                    try:
                        msg: Any = orjson.loads(raw)
                    except orjson.JSONDecodeError:
                        continue
                    for e in parse(msg, recv):
                        publish(e)
            finally:
                if pinger:
                    pinger.cancel()

    @staticmethod
    async def _ping(ws: Socket, ping: tuple[str, float]) -> None:
        msg, every = ping
        while True:
            await asyncio.sleep(every)
            await ws.send(msg)

    async def _poll(self, p: Poll, f: Feed) -> None:
        attempt = 0
        while True:
            try:
                if self._client is None:
                    return
                res = await self._client.get(p.url)
                res.raise_for_status()
                recv = now_ms()
                f.messages += 1
                f.last = recv
                for e in p.parse(res.json(), recv):
                    self.hub.publish(e)
                f.set("live")
                attempt = 0
                await asyncio.sleep(p.every)
            except asyncio.CancelledError:
                raise
            except Exception as err:
                f.set("down", (str(err).splitlines() or [type(err).__name__])[0][:200])
                await asyncio.sleep(max(p.every, BACKOFF_S[min(attempt, len(BACKOFF_S) - 1)] * 4))
                attempt += 1

    # Store --------------------------------------------------------------------------

    def _take(self) -> list[tuple[str, list[Minute], list[Liquidation]]]:
        """Pending rows, taken on the event loop (the hub is only touched from there)."""
        out: list[tuple[str, list[Minute], list[Liquidation]]] = []
        for base in list(self.hub.coins):
            minutes, liqs = self.hub.drain(base)
            if minutes or liqs:
                out.append((base, minutes, liqs))
        return out

    def _put(self, batches: list[tuple[str, list[Minute], list[Liquidation]]]) -> None:
        if self.store:
            for base, minutes, liqs in batches:
                self.store.put(base, minutes, liqs)

    def flush(self) -> None:
        self._put(self._take())

    async def _write_loop(self) -> None:
        last_prune = 0.0
        while True:
            await asyncio.sleep(FLUSH_S)
            try:
                await asyncio.to_thread(self._put, self._take())
                if self.store and time.monotonic() - last_prune > 3600:
                    last_prune = time.monotonic()
                    cutoff = now_ms() - self.retention_days * DAY_MS
                    await asyncio.to_thread(self.store.prune, cutoff)
            except Exception as err:
                log.warning("flow store write failed: %s", err)
