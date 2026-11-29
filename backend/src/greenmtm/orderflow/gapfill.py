"""Candles for the hours that have no ticks yet (M10 display only).

Binance publishes a day's aggTrades archive only the next day, and the live recorder holds
today only since the engine started. The hours in between have no footprint, so the price
path jumps. This fills them with 1-minute candles for the chart: **Binance USDⓈ-M klines**
first (taker buy volume gives the exact per-minute taker delta), else **OKX perpetual
candles** (price and volume, delta unknown). Free public REST, paced, cached.

The candles never reach a detector: patterns, levels and the confirmation model run on ticks
only, so nothing here changes a rule.
"""

from __future__ import annotations

import math
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Literal

import httpx

from greenmtm.common.series import Candle
from greenmtm.marketdata.binance import BinanceKlines, SourceUnavailable

MINUTE_MS = 60_000
OKX_CANDLES = "https://www.okx.com/api/v5/market/history-candles"
OKX_PAGE = 100
#: OKX allows 20 requests / 2 s on this endpoint; stay well under.
OKX_INTERVAL_S = 0.15
#: A filled span is reused this long (the newest minutes keep moving).
FRESH_S = 60.0
RETRY_S = 120.0
#: Never fill more than this (a day).
MAX_SPAN_MS = 86_400_000

Source = Literal["binance", "okx"]


@dataclass(frozen=True, slots=True)
class Fill:
    candles: list[Candle]
    source: Source


class OkxCandles:
    """OKX perpetual 1m candles (``BASE-QUOTE-SWAP``), paged backwards. Volume in base coin."""

    def __init__(self, client: httpx.Client | None = None) -> None:
        self.client = client or httpx.Client(
            timeout=15, headers={"User-Agent": "greenmtm-research/0.1"}
        )
        self._last = 0.0
        self._lock = threading.Lock()

    def _pace(self) -> None:
        with self._lock:
            wait = self._last + OKX_INTERVAL_S - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()

    def minutes(self, symbol: str, start: int, end: int) -> list[Candle]:
        """Closed and forming 1m candles with open time in [start, end)."""
        out: dict[int, Candle] = {}
        after = end
        for _ in range(MAX_SPAN_MS // (OKX_PAGE * MINUTE_MS) + 2):
            self._pace()
            try:
                res = self.client.get(
                    OKX_CANDLES,
                    params={
                        "instId": f"{symbol}-SWAP",
                        "bar": "1m",
                        "after": str(after),
                        "limit": str(OKX_PAGE),
                    },
                )
            except httpx.HTTPError as err:
                raise SourceUnavailable(f"OKX unreachable: {err}") from err
            body: object = res.json() if res.status_code == 200 else None
            rows = body.get("data") if isinstance(body, dict) else None
            if not isinstance(rows, list) or not rows:
                break
            oldest = after
            for r in rows:
                if not isinstance(r, list) or len(r) < 7:
                    continue
                t = int(r[0])
                oldest = min(oldest, t)
                if start <= t < end:
                    out[t] = Candle(
                        t, float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[6])
                    )
            if oldest <= start or oldest >= after:
                break
            after = oldest
        return [out[t] for t in sorted(out)]


class GapFiller:
    """Fetches gap candles in the background; ``get`` returns what is ready (or None)."""

    def __init__(
        self,
        binance: BinanceKlines | None = None,
        okx: OkxCandles | None = None,
        workers: int = 1,
    ) -> None:
        self.binance = binance if binance is not None else BinanceKlines()
        self.okx = okx if okx is not None else OkxCandles()
        self._pool = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="gapfill")
        self._lock = threading.Lock()
        self._done: dict[tuple[str, int, int], tuple[float, Fill | None]] = {}
        self._pending: set[tuple[str, int, int]] = set()

    def _fetch(self, key: tuple[str, int, int]) -> None:
        symbol, start, end = key
        fill: Fill | None = None
        try:
            fill = Fill(self.binance.minutes(symbol, start, end), "binance")
        except SourceUnavailable:
            fill = None
        if not fill or not fill.candles:
            try:
                got = self.okx.minutes(symbol, start, end)
                fill = Fill(got, "okx") if got else None
            except (SourceUnavailable, ValueError):
                fill = None
        with self._lock:
            self._done[key] = (time.monotonic(), fill)
            self._pending.discard(key)
            while len(self._done) > 64:
                self._done.pop(next(iter(self._done)))

    def get(self, symbol: str, start: int, end: int) -> tuple[Fill | None, bool]:
        """(fill if ready, still fetching). Spans are minute-aligned and capped at a day."""
        start = max(start - start % MINUTE_MS, end - MAX_SPAN_MS)
        end = end - end % MINUTE_MS
        if end <= start:
            return None, False
        key = (symbol, start, end)
        now = time.monotonic()
        with self._lock:
            hit = self._done.get(key)
            # Any recent fill for this symbol and start serves while a newer one is fetched.
            near = next(
                (
                    v
                    for k, v in reversed(self._done.items())
                    if k[0] == symbol and k[1] == start and v[1] is not None
                ),
                None,
            )
            fresh = hit is not None and now - hit[0] < (FRESH_S if hit[1] else RETRY_S)
            if not fresh and key not in self._pending:
                self._pending.add(key)
                self._pool.submit(self._fetch, key)
            pending = key in self._pending
        best = hit if hit is not None and hit[1] is not None else near
        return (best[1] if best else None), pending and best is None


def aggregate(
    candles: list[Candle], bar_ms: int, keep: Callable[[int], bool]
) -> list[tuple[int, Candle, float | None]]:
    """1m candles → bars of ``bar_ms`` (open time, candle, taker delta or None). ``keep``
    picks the bar open times to return (those inside a gap)."""
    out: list[tuple[int, Candle, float | None]] = []
    cur: list[Candle] = []
    t0 = -1

    def flush() -> None:
        if not cur or not keep(t0):
            return
        vol = sum(c.volume for c in cur)
        taker = [c.taker_buy for c in cur]
        delta = None if any(math.isnan(x) for x in taker) else 2 * sum(taker) - vol
        out.append(
            (
                t0,
                Candle(
                    t0,
                    cur[0].open,
                    max(c.high for c in cur),
                    min(c.low for c in cur),
                    cur[-1].close,
                    vol,
                ),
                delta,
            )
        )

    for c in candles:
        t = c.open_time - c.open_time % bar_ms
        if t != t0:
            flush()
            cur = []
            t0 = t
        cur.append(c)
    flush()
    return out
