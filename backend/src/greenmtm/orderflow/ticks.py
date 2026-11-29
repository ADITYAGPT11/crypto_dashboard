"""Tick trades from Binance USDⓈ-M perpetuals, and the one-day footprint they reduce to.

History comes from the public archive (``data.binance.vision`` → ``futures/um/daily/aggTrades``,
one zip per symbol and UTC day, published the next day). An aggTrade is one taker order filled
at one price; ``is_buyer_maker`` true means the taker SOLD (hit the bid).

A day is reduced once to :class:`DayData` (1-minute x one-tick footprint, minute OHLC, big-trade
groups) and cached as ``.npz`` next to the database, so the 25 MB BTC zip is read only once.
"""

from __future__ import annotations

import io
import math
import threading
import zipfile
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Protocol

import httpx
import numpy as np
from numpy.typing import NDArray

from greenmtm.common.universe import to_exchange_symbol
from greenmtm.marketdata.binance import SourceUnavailable

ARCHIVE = "https://data.binance.vision/data/futures/um/daily/aggTrades"
DAY_MS = 86_400_000
MINUTE_MS = 60_000
MINUTES = 1440
#: Big-trade groups kept per day: at or above this percentile of the day's group sizes.
GROUP_KEEP_PCT = 98.0

F64 = NDArray[np.float64]
I64 = NDArray[np.int64]
B = NDArray[np.bool_]


@dataclass(frozen=True, slots=True)
class Trades:
    """Trades of one period, ascending by time (columns)."""

    time: I64
    price: F64
    qty: F64
    #: True when the aggressor sold (hit the bid).
    sell: B

    def __len__(self) -> int:
        return len(self.time)


def parse_aggtrades_csv(raw: bytes) -> Trades:
    """Archive CSV: agg_trade_id, price, quantity, first_id, last_id, transact_time, is_buyer_maker.

    Older files have no header line; both are read.
    """
    text = raw.decode("ascii", errors="replace").replace("true", "1").replace("false", "0")
    text = text.replace("True", "1").replace("False", "0")
    first = text[: text.find("\n")] if "\n" in text else text
    skip = 0 if first[:1].isdigit() else 1
    if not text.strip() or (skip and text.count("\n") <= 1):
        e = np.empty(0)
        return Trades(e.astype(np.int64), e, e, e.astype(bool))
    arr = np.loadtxt(io.StringIO(text), delimiter=",", skiprows=skip, usecols=(1, 2, 5, 6), ndmin=2)
    order = np.argsort(arr[:, 2], kind="stable")
    arr = arr[order]
    return Trades(
        time=arr[:, 2].astype(np.int64),
        price=arr[:, 0].astype(np.float64),
        qty=arr[:, 1].astype(np.float64),
        sell=arr[:, 3] > 0.5,
    )


def infer_tick(price: F64) -> float:
    """The price tick: exchange prices come in tick steps, so the most decimals seen is the tick."""
    if len(price) == 0:
        return 0.01
    sample = np.unique(price[:: max(1, len(price) // 20_000)])
    decimals = 0
    for p in sample[:5000]:
        s = f"{float(p):.10f}".rstrip("0")
        decimals = max(decimals, len(s.split(".")[1]) if "." in s else 0)
    return float(10.0 ** -min(decimals, 10))


@dataclass(frozen=True, slots=True)
class DayData:
    """One UTC day of one symbol, reduced: the base every footprint is rolled up from."""

    symbol: str
    day: date
    tick: float
    #: Footprint cells: minute of day (0-1439), price row (price = row x tick), volumes, prints.
    minute: I64
    row: I64
    bid: F64
    ask: F64
    trades: I64
    #: Minute OHLC (NaN when nothing traded) and delta of big groups (CVD by size).
    o: F64
    h: F64
    lo: F64
    c: F64
    big_delta: F64
    #: Big-trade groups (one taker order across prices): time, VWAP, size, side, price range.
    g_time: I64
    g_price: F64
    g_qty: F64
    g_sell: B
    g_low: F64
    g_high: F64
    #: The day's 99th percentile group size (the "medium" big-trade threshold).
    g_p99: float
    #: True once the full day is in (archive), False for a day still being recorded.
    complete: bool = True
    #: Time of the newest trade reduced into this day (ms; 0 when unknown, e.g. from cache).
    last_time: int = 0

    @property
    def start(self) -> int:
        return (
            int(datetime(self.day.year, self.day.month, self.day.day, tzinfo=UTC).timestamp())
            * 1000
        )


def group_trades(t: Trades) -> tuple[I64, F64, F64, B, F64, F64]:
    """Merge consecutive prints with the same millisecond and side: one taker order that swept
    several prices (Binance splits it into one aggTrade per price)."""
    n = len(t)
    if n == 0:
        e = np.empty(0)
        return e.astype(np.int64), e, e, e.astype(bool), e, e
    brk = np.ones(n, dtype=bool)
    brk[1:] = (t.time[1:] != t.time[:-1]) | (t.sell[1:] != t.sell[:-1])
    gid = np.cumsum(brk) - 1
    ng = int(gid[-1]) + 1
    qty = np.bincount(gid, weights=t.qty, minlength=ng)
    notional = np.bincount(gid, weights=t.qty * t.price, minlength=ng)
    starts = np.flatnonzero(brk)
    low = np.minimum.reduceat(t.price, starts)
    high = np.maximum.reduceat(t.price, starts)
    return t.time[starts], notional / qty, qty, t.sell[starts], low, high


def build_day(
    symbol: str, day: date, t: Trades, tick: float | None = None, complete: bool = True
) -> DayData:
    """Reduce one day's trades (all inside the day) to a :class:`DayData`."""
    tick = tick or infer_tick(t.price)
    start = int(datetime(day.year, day.month, day.day, tzinfo=UTC).timestamp()) * 1000
    minute = np.clip((t.time - start) // MINUTE_MS, 0, MINUTES - 1).astype(np.int64)
    row = np.floor(t.price / tick + 1e-6).astype(np.int64)
    # Footprint cells.
    rmin = int(row.min()) if len(row) else 0
    key = minute * (1 << 32) + (row - rmin)
    uniq, inv = np.unique(key, return_inverse=True)
    bid = np.bincount(inv, weights=np.where(t.sell, t.qty, 0.0), minlength=len(uniq))
    ask = np.bincount(inv, weights=np.where(t.sell, 0.0, t.qty), minlength=len(uniq))
    prints = np.bincount(inv, minlength=len(uniq)).astype(np.int64)
    # Minute OHLC.
    o = np.full(MINUTES, np.nan)
    h = np.full(MINUTES, np.nan)
    lo = np.full(MINUTES, np.nan)
    c = np.full(MINUTES, np.nan)
    if len(t):
        starts = np.flatnonzero(np.r_[True, minute[1:] != minute[:-1]])
        ends = np.r_[starts[1:], len(minute)] - 1
        mins = minute[starts]
        o[mins] = t.price[starts]
        c[mins] = t.price[ends]
        h[mins] = np.maximum.reduceat(t.price, starts)
        lo[mins] = np.minimum.reduceat(t.price, starts)
    # Big-trade groups (and the delta of the big ones per minute).
    gt, gp, gq, gs, gl, gh = group_trades(t)
    p99 = float(np.percentile(gq, 99.0)) if len(gq) else math.inf
    keep = gq >= (np.percentile(gq, GROUP_KEEP_PCT) if len(gq) else math.inf)
    big_delta = np.zeros(MINUTES)
    if len(gq):
        big = gq >= p99
        gm = np.clip((gt[big] - start) // MINUTE_MS, 0, MINUTES - 1)
        np.add.at(big_delta, gm, np.where(gs[big], -gq[big], gq[big]))
    return DayData(
        symbol=symbol,
        day=day,
        tick=tick,
        minute=(uniq >> 32).astype(np.int64),
        row=(uniq & 0xFFFFFFFF).astype(np.int64) + rmin,
        bid=bid,
        ask=ask,
        trades=prints,
        o=o,
        h=h,
        lo=lo,
        c=c,
        big_delta=big_delta,
        g_time=gt[keep],
        g_price=gp[keep],
        g_qty=gq[keep],
        g_sell=gs[keep],
        g_low=gl[keep],
        g_high=gh[keep],
        g_p99=p99,
        complete=complete,
        last_time=int(t.time[-1]) if len(t) else 0,
    )


def save_day(path: Path, d: DayData) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(
        tmp,
        meta=np.array([d.tick, d.g_p99, 1.0 if d.complete else 0.0]),
        minute=d.minute, row=d.row, bid=d.bid, ask=d.ask, trades=d.trades,
        o=d.o, h=d.h, lo=d.lo, c=d.c, big_delta=d.big_delta,
        g_time=d.g_time, g_price=d.g_price, g_qty=d.g_qty, g_sell=d.g_sell,
        g_low=d.g_low, g_high=d.g_high,
    )  # fmt: skip
    tmp.replace(path)


def load_day(path: Path, symbol: str, day: date) -> DayData:
    with np.load(path) as z:
        meta = z["meta"]
        return DayData(
            symbol=symbol, day=day, tick=float(meta[0]),
            minute=z["minute"], row=z["row"], bid=z["bid"], ask=z["ask"], trades=z["trades"],
            o=z["o"], h=z["h"], lo=z["lo"], c=z["c"], big_delta=z["big_delta"],
            g_time=z["g_time"], g_price=z["g_price"], g_qty=z["g_qty"], g_sell=z["g_sell"],
            g_low=z["g_low"], g_high=z["g_high"], g_p99=float(meta[1]), complete=bool(meta[2] > 0.5),
        )  # fmt: skip


class TickSource(Protocol):
    def day(self, symbol: str, day: date) -> Trades | None:
        """The day's trades, or None when the archive has not published it yet."""
        ...


class BinanceTickArchive:
    """Daily aggTrades zips from data.binance.vision (free, no key)."""

    def __init__(self, client: httpx.Client | None = None) -> None:
        self.client = client or httpx.Client(
            timeout=120, headers={"User-Agent": "greenmtm-research/0.1"}, follow_redirects=True
        )

    def day(self, symbol: str, day: date) -> Trades | None:
        sym = to_exchange_symbol(symbol)
        url = f"{ARCHIVE}/{sym}/{sym}-aggTrades-{day.isoformat()}.zip"
        try:
            res = self.client.get(url)
        except httpx.HTTPError as err:
            raise SourceUnavailable(f"archive unreachable: {err}") from err
        if res.status_code == 404:
            return None
        if res.status_code != 200:
            raise SourceUnavailable(f"archive HTTP {res.status_code}")
        with zipfile.ZipFile(io.BytesIO(res.content)) as z:
            return parse_aggtrades_csv(z.read(z.namelist()[0]))


class DayCache:
    """Reduced days on disk, fetched from a :class:`TickSource` once."""

    def __init__(self, root: Path, source: TickSource) -> None:
        self.root = root
        self.source = source
        self._locks: dict[str, threading.Lock] = {}
        self._guard = threading.Lock()

    def path(self, symbol: str, day: date) -> Path:
        return self.root / symbol / f"{day.isoformat()}.npz"

    def cached(self, symbol: str, day: date) -> DayData | None:
        p = self.path(symbol, day)
        return load_day(p, symbol, day) if p.exists() else None

    def get(self, symbol: str, day: date) -> DayData | None:
        """The day from disk, else fetched and reduced (slow the first time); None if unpublished."""
        hit = self.cached(symbol, day)
        if hit is not None:
            return hit
        with self._guard:
            lock = self._locks.setdefault(f"{symbol}|{day}", threading.Lock())
        with lock:
            hit = self.cached(symbol, day)
            if hit is not None:
                return hit
            trades = self.source.day(symbol, day)
            if trades is None or len(trades) == 0:
                return None
            d = build_day(symbol, day, trades)
            save_day(self.path(symbol, day), d)
            return d
