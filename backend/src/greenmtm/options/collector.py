"""Polls every venue's options open interest for the coins asked for, inside the API process.

Every ``POLL_S`` seconds per coin: all venues at once (one failing never blocks the others),
then the walls for each expiry window (``analysis/options.py``), kept in memory for the page
and on disk for the wall's history (``options/store.py``). A venue's rows are dropped when its
last good answer is older than ``STALE_MS``.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import time
from collections.abc import Awaitable, Callable, Iterable
from dataclasses import dataclass, field
from typing import Any, Literal

import httpx

from greenmtm.analysis.options import (
    EXPIRIES,
    OPTION_VENUES,
    Expiry,
    OptionOi,
    OptionVenue,
    profile,
    select,
    spot_estimate,
    walls,
)
from greenmtm.options.store import OptionsStore, WallPoint
from greenmtm.options.venues import BUILDERS, NoOptions, Source

log = logging.getLogger(__name__)

POLL_S = 60.0
STALE_MS = 10 * 60_000
MAX_COINS = 8
PRUNE_EVERY_MS = 3_600_000

State = Literal["connecting", "live", "error", "none"]
Fetch = Callable[[str, dict[str, str]], Awaitable[Any]]


def now_ms() -> int:
    return int(time.time() * 1000)


@dataclass(slots=True)
class VenueState:
    state: State = "connecting"
    error: str | None = None
    #: When the rows were fetched (ms); 0 = never.
    t: int = 0
    rows: list[OptionOi] = field(default_factory=list[OptionOi])


@dataclass(slots=True)
class Coin:
    venues: dict[OptionVenue, VenueState] = field(
        default_factory=lambda: {v: VenueState() for v in OPTION_VENUES}
    )
    #: Time of the last completed poll; 0 = none yet.
    t: int = 0
    spot: float | None = None
    ready: asyncio.Event = field(default_factory=asyncio.Event)

    def rows(self, now: int) -> list[OptionOi]:
        return [r for s in self.venues.values() if now - s.t <= STALE_MS for r in s.rows]


def wall_points(rows: list[OptionOi], spot: float, now: int) -> dict[Expiry, WallPoint]:
    out: dict[Expiry, WallPoint] = {}
    for e in EXPIRIES:
        w = walls(profile(select(rows, now, e)), spot)
        out[e] = WallPoint(
            now, spot, w.call_wall, w.call_wall_oi, w.put_wall, w.put_wall_oi, w.call_oi, w.put_oi
        )
    return out


class OptionsCollector:
    def __init__(
        self,
        store: OptionsStore | None,
        bases: Iterable[str] = (),
        *,
        retention_days: int = 30,
        sources: dict[OptionVenue, Callable[[str], Source]] | None = None,
        fetch: Fetch | None = None,
        poll_s: float = POLL_S,
    ) -> None:
        self.store = store
        self.coins: dict[str, Coin] = {}
        self._initial = tuple(dict.fromkeys(bases))
        self._sources = sources or BUILDERS
        self._fetch = fetch
        self.poll_s = poll_s
        self._retention_ms = retention_days * 86_400_000
        self._tasks: dict[str, asyncio.Task[None]] = {}
        self._client: httpx.AsyncClient | None = None
        self._running = False
        self._pruned = 0

    async def start(self) -> None:
        self._running = True
        if self._fetch is None:
            self._client = httpx.AsyncClient(
                timeout=15, headers={"User-Agent": "greenmtm-research/0.1"}
            )
        for b in self._initial:
            self.ensure(b)

    async def stop(self) -> None:
        self._running = False
        tasks = list(self._tasks.values())
        for t in tasks:
            t.cancel()
        for t in tasks:
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await t
        self._tasks.clear()
        if self._client:
            await self._client.aclose()
            self._client = None

    def ensure(self, base: str) -> bool:
        """Poll ``base`` (e.g. "BTC") if not already; False when the coin limit is reached."""
        if base in self._tasks:
            return True
        if not self._running or len(self._tasks) >= MAX_COINS:
            return False
        self.coins.setdefault(base, Coin())
        self._tasks[base] = asyncio.create_task(self._loop(base), name=f"options-{base}")
        return True

    def collected(self) -> list[str]:
        return sorted(self._tasks)

    async def first(self, base: str, timeout: float) -> None:
        """Wait (up to ``timeout`` s) for the first poll of ``base`` to finish."""
        coin = self.coins.get(base)
        if coin and not coin.ready.is_set():
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(coin.ready.wait(), timeout)

    async def _get(self, url: str, params: dict[str, str]) -> Any:
        if self._fetch:
            return await self._fetch(url, params)
        assert self._client is not None
        r = await self._client.get(url, params=params)
        # OKX answers 400 with a JSON body for a coin it lists no options for.
        try:
            return r.json()
        except ValueError:
            r.raise_for_status()
            raise

    async def _venue(self, base: str, v: OptionVenue, s: VenueState) -> None:
        src = self._sources[v](base)
        try:
            bodies = [await self._get(url, q) for url, q in src.calls]
            s.rows = src.parse(bodies)
            s.state, s.error, s.t = "live", None, now_ms()
        except NoOptions:
            s.rows, s.state, s.error, s.t = [], "none", None, now_ms()
        except Exception as err:
            s.state, s.error = "error", f"{type(err).__name__}: {err}"[:200]
            log.debug("options %s %s: %s", v, base, err)

    async def poll(self, base: str) -> None:
        """One round: every venue, then the walls (memory and disk)."""
        coin = self.coins.setdefault(base, Coin())
        await asyncio.gather(*(self._venue(base, v, s) for v, s in coin.venues.items()))
        now = now_ms()
        rows = coin.rows(now)
        coin.spot = spot_estimate(rows)
        coin.t = now
        coin.ready.set()
        if self.store and coin.spot is not None and rows:
            self.store.put(base, wall_points(rows, coin.spot, now))
            if now - self._pruned > PRUNE_EVERY_MS:
                self._pruned = now
                self.store.prune(now - self._retention_ms)

    async def _loop(self, base: str) -> None:
        while self._running:
            try:
                await self.poll(base)
            except Exception:
                log.exception("options poll %s", base)
            await asyncio.sleep(self.poll_s)
