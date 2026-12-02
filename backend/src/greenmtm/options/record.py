"""The walls' record from what the engine recorded: wall snapshots + OKX 1m candles → 5m bars.

Candles: OKX perpetual 1m (``orderflow/gapfill.OkxCandles``, public, paced), cached per coin
and fetched only from the newest minute already held; the forming 5m bar is dropped. The
record itself is ``analysis/wall_record.measure``; it is recomputed at most every ``FRESH_S``.
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from typing import Protocol

from greenmtm.analysis.options import Expiry
from greenmtm.analysis.wall_record import WallRecord, WallSnap, measure
from greenmtm.common.series import Candle, Series
from greenmtm.options.store import OptionsStore
from greenmtm.orderflow.gapfill import MAX_SPAN_MS, OkxCandles, aggregate

BAR_MS = 300_000
FRESH_S = 300.0
#: Candles kept per coin (the wall history is 30 days at most).
KEEP_MS = 31 * 86_400_000


class MinuteSource(Protocol):
    def minutes(self, symbol: str, start: int, end: int) -> list[Candle]: ...


@dataclass(slots=True)
class _Coin:
    minutes: dict[int, Candle] = field(default_factory=dict[int, Candle])
    results: dict[Expiry, tuple[float, WallRecord, int, int]] = field(
        default_factory=dict[Expiry, tuple[float, WallRecord, int, int]]
    )
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)


class WallRecords:
    def __init__(self, store: OptionsStore, candles: MinuteSource | None = None) -> None:
        self.store = store
        self._okx: MinuteSource | None = candles
        self._coins: dict[str, _Coin] = {}

    def _minutes(self, coin: _Coin, symbol: str, start: int, end: int) -> None:
        okx = self._okx or OkxCandles()
        self._okx = okx
        have = max(coin.minutes) if coin.minutes else start
        # The newest held minute may have been forming: fetch it again.
        a = max(start, have)
        while a < end:
            b = min(end, a + MAX_SPAN_MS)
            for c in okx.minutes(symbol, a, b):
                coin.minutes[c.open_time] = c
            a = b
        for t in [t for t in coin.minutes if t < end - KEEP_MS]:
            del coin.minutes[t]

    async def get(
        self, symbol: str, base: str, expiry: Expiry, now: int
    ) -> tuple[WallRecord, int, int]:
        """(record, first snapshot time, last bar close) for one coin and expiry window."""
        coin = self._coins.setdefault(symbol, _Coin())
        async with coin.lock:
            hit = coin.results.get(expiry)
            if hit and time.monotonic() - hit[0] < FRESH_S:
                return hit[1], hit[2], hit[3]
            pts = self.store.history(base, expiry, now - KEEP_MS)
            snaps = [WallSnap(p.t, p.call_wall, p.put_wall) for p in pts]
            if not snaps:
                rec = measure(Series.from_candles(symbol, "5m", []), [])
                coin.results[expiry] = (time.monotonic(), rec, 0, 0)
                return rec, 0, 0
            start = snaps[0].t - snaps[0].t % BAR_MS - 20 * BAR_MS  # ATR warm-up
            await asyncio.to_thread(self._minutes, coin, symbol, start, now)
            closed = now - now % BAR_MS
            bars = [
                c
                for _, c, _ in aggregate(
                    sorted(coin.minutes.values(), key=lambda c: c.open_time),
                    BAR_MS,
                    lambda t: start <= t < closed,
                )
            ]
            rec = measure(Series.from_candles(symbol, "5m", bars), snaps)
            last = bars[-1].open_time + BAR_MS if bars else 0
            coin.results[expiry] = (time.monotonic(), rec, snaps[0].t, last)
            return rec, snaps[0].t, last
