"""The in-process hub: every normalized event goes through ``publish`` once.

It (1) pushes each event to the browsers watching that coin, without ever blocking the feeds
(each subscriber has a bounded queue; when a slow client falls behind, its oldest events are
dropped and counted), (2) folds trades into one-minute buckets per venue and market (buy /
sell USD, big orders, trade count, close, open interest, funding), and (3) measures latency
(``recv - t``: the exchange's event time to this process, per venue).

"Big" = a trade at or above the 99th percentile of that venue and market's last 5 000 trade
sizes (USD), recomputed every 500 trades: relative, so it adapts per venue and coin.
"""

from __future__ import annotations

import asyncio
import math
from collections import deque
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from greenmtm.feeds.model import Event, Funding, Liquidation, Market, OpenInterest, Trade, Venue

MINUTE = 60_000
SIZE_WINDOW = 5_000
SIZE_EVERY = 500
BIG_PCT = 99.0
#: Closed minutes and liquidations kept in memory (the store keeps more).
MEMORY_MS = 24 * 3_600_000
LAT_WINDOW = 2_000
QUEUE_MAX = 20_000

Key = tuple[Venue, Market]


@dataclass(slots=True)
class Minute:
    venue: Venue
    market: Market
    t: int
    buy: float = 0.0
    sell: float = 0.0
    big_buy: float = 0.0
    big_sell: float = 0.0
    n: int = 0
    close: float = math.nan
    oi: float | None = None
    funding: float | None = None


@dataclass(slots=True, eq=False)
class Subscriber:
    queue: asyncio.Queue[list[Any]] = field(default_factory=lambda: asyncio.Queue(QUEUE_MAX))
    dropped: int = 0

    def put(self, item: list[Any]) -> None:
        try:
            self.queue.put_nowait(item)
        except asyncio.QueueFull:
            # Never block the feeds: drop the oldest event for this slow client.
            self.queue.get_nowait()
            self.dropped += 1
            self.queue.put_nowait(item)


@dataclass(slots=True)
class CoinFlow:
    base: str
    current: dict[Key, Minute] = field(default_factory=dict[Key, Minute])
    closed: deque[Minute] = field(default_factory=deque[Minute])
    liqs: deque[Liquidation] = field(default_factory=deque[Liquidation])
    oi: dict[Venue, tuple[int, float]] = field(default_factory=dict[Venue, tuple[int, float]])
    funding: dict[Venue, Funding] = field(default_factory=dict[Venue, Funding])
    last: dict[Key, tuple[int, float]] = field(default_factory=dict[Key, tuple[int, float]])
    sizes: dict[Key, deque[float]] = field(default_factory=dict[Key, deque[float]])
    big: dict[Key, float] = field(default_factory=dict[Key, float])
    seen: dict[Key, int] = field(default_factory=dict[Key, int])
    lat: dict[Venue, deque[int]] = field(default_factory=dict[Venue, deque[int]])
    subs: set[Subscriber] = field(default_factory=set[Subscriber])
    #: Closed minutes and liquidations not yet written to the store.
    pending_minutes: list[Minute] = field(default_factory=list[Minute])
    pending_liqs: list[Liquidation] = field(default_factory=list[Liquidation])


class Hub:
    def __init__(self) -> None:
        self.coins: dict[str, CoinFlow] = {}

    def coin(self, base: str) -> CoinFlow:
        c = self.coins.get(base)
        if c is None:
            c = self.coins[base] = CoinFlow(base)
        return c

    # Subscriptions ------------------------------------------------------------------

    def subscribe(self, base: str) -> Subscriber:
        s = Subscriber()
        self.coin(base).subs.add(s)
        return s

    def unsubscribe(self, base: str, s: Subscriber) -> None:
        self.coin(base).subs.discard(s)

    # Events -------------------------------------------------------------------------

    def _minute(self, c: CoinFlow, venue: Venue, market: Market, t: int) -> Minute:
        k = (venue, market)
        start = t - t % MINUTE
        m = c.current.get(k)
        if m is None or start > m.t:
            if m is not None:
                c.closed.append(m)
                c.pending_minutes.append(m)
                while c.closed and c.closed[0].t < start - MEMORY_MS:
                    c.closed.popleft()
            prev = m
            m = c.current[k] = Minute(venue, market, start)
            if prev is not None:  # carry the slow-moving values into the new minute
                m.oi, m.funding = prev.oi, prev.funding
        return m

    def _is_big(self, c: CoinFlow, k: Key, usd: float) -> bool:
        win = c.sizes.get(k)
        if win is None:
            win = c.sizes[k] = deque(maxlen=SIZE_WINDOW)
        win.append(usd)
        n = c.seen[k] = c.seen.get(k, 0) + 1
        if n % SIZE_EVERY == 0 and len(win) >= SIZE_EVERY:
            c.big[k] = float(np.percentile(np.fromiter(win, float, len(win)), BIG_PCT))
        return usd >= c.big.get(k, math.inf)

    def publish(self, e: Event) -> None:
        c = self.coin(e.base)
        if isinstance(e, Trade):
            k = (e.venue, e.market)
            usd = e.usd
            big = self._is_big(c, k, usd)
            m = self._minute(c, e.venue, e.market, e.t)
            if e.sell:
                m.sell += usd
                if big:
                    m.big_sell += usd
            else:
                m.buy += usd
                if big:
                    m.big_buy += usd
            m.n += 1
            m.close = e.px
            c.last[k] = (e.t, e.px)
            lat = c.lat.get(e.venue)
            if lat is None:
                lat = c.lat[e.venue] = deque(maxlen=LAT_WINDOW)
            lat.append(e.recv - e.t)
            item: list[Any] = [
                "t",
                e.venue,
                e.market,
                e.t,
                e.recv,
                e.px,
                usd,
                int(e.sell),
                int(big),
            ]
        elif isinstance(e, Liquidation):
            c.liqs.append(e)
            c.pending_liqs.append(e)
            while c.liqs and c.liqs[0].t < e.t - MEMORY_MS:
                c.liqs.popleft()
            item = ["l", e.venue, e.t, e.recv, e.px, e.usd, e.side]
        elif isinstance(e, OpenInterest):
            usd = e.usd
            if usd is None:
                last = c.last.get((e.venue, "FUT"))
                if last is None or e.qty is None:
                    return
                usd = e.qty * last[1]
            c.oi[e.venue] = (e.t, usd)
            self._minute(c, e.venue, "FUT", e.t).oi = usd
            item = ["o", e.venue, e.t, e.recv, usd]
        else:
            c.funding[e.venue] = e
            self._minute(c, e.venue, "FUT", e.t).funding = e.pct
            item = ["f", e.venue, e.t, e.recv, e.pct, e.next]
        for s in c.subs:
            s.put(item)

    # Reads --------------------------------------------------------------------------

    def latency(self, base: str, venue: Venue) -> tuple[float, float] | None:
        """(p50, p95) ms from the exchange's event time to this process; None without data."""
        lat = self.coin(base).lat.get(venue)
        if not lat:
            return None
        a = np.fromiter(lat, float, len(lat))
        return float(np.percentile(a, 50)), float(np.percentile(a, 95))

    def minutes(self, base: str, since: int) -> list[Minute]:
        """Closed minutes in memory since ``since``, then the forming ones."""
        c = self.coin(base)
        return [m for m in c.closed if m.t >= since] + [
            m for m in c.current.values() if m.t >= since
        ]

    def drain(self, base: str) -> tuple[list[Minute], list[Liquidation]]:
        """Take what the store has not seen yet."""
        c = self.coin(base)
        m, liq = c.pending_minutes, c.pending_liqs
        c.pending_minutes, c.pending_liqs = [], []
        return m, liq
