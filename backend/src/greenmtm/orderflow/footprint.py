"""Footprint bars: the 1-minute x one-tick day data rolled up to a bar type and a row size.

Bar types: time bars (any whole number of minutes) or **volume bars** (a new bar once the
traded volume reaches a size; built at minute resolution, so a bar holds whole minutes).
Rows are ``step = tick x mult`` wide; row ``r`` covers prices ``[r x step, (r + 1) x step)``.

``bid`` = aggressive sell volume, ``ask`` = aggressive buy volume (base units).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from greenmtm.orderflow.ticks import DayData

MINUTE_MS = 60_000
#: Rows across a typical bar when the row size is chosen automatically.
AUTO_ROWS = 14

F64 = NDArray[np.float64]
I64 = NDArray[np.int64]

BarType = Literal["1m", "5m", "15m", "30m", "1h", "vol"]
BAR_MINUTES: dict[str, int] = {"1m": 1, "5m": 5, "15m": 15, "30m": 30, "1h": 60}


@dataclass(frozen=True, slots=True)
class FpBar:
    #: Open time and end time (exclusive), ms.
    t: int
    end: int
    o: float
    h: float
    l: float  # noqa: E741 (OHLC convention)
    c: float
    #: Row indices ascending, and the volumes and prints at each.
    rows: I64
    bid: F64
    ask: F64
    trades: I64
    #: Running delta's extremes inside the bar (minute resolution).
    dmax: float
    dmin: float
    #: Delta of big taker orders (top 1% of the day's order sizes): CVD by size.
    big_delta: float

    @property
    def volume(self) -> float:
        return float(self.bid.sum() + self.ask.sum())

    @property
    def delta(self) -> float:
        return float(self.ask.sum() - self.bid.sum())

    @property
    def n_trades(self) -> int:
        return int(self.trades.sum())

    @property
    def poc_row(self) -> int:
        v = self.bid + self.ask
        return int(self.rows[int(np.argmax(v))]) if len(v) else 0


@dataclass(frozen=True, slots=True)
class Footprint:
    bars: list[FpBar]
    step: float
    tick: float
    bar_type: BarType
    #: Volume per bar for volume bars (else 0).
    bar_volume: float

    def price(self, row: int | float) -> float:
        return float(row) * self.step


def nice_step(x: float) -> float:
    if not (x > 0) or not math.isfinite(x):
        return 1.0
    exp = math.floor(math.log10(x))
    base = 10.0**exp
    f = x / base
    nice = 1.0 if f < 1.5 else 2.0 if f < 2.25 else 2.5 if f < 3.5 else 5.0 if f < 7.5 else 10.0
    return nice * base


def auto_mult(days: list[DayData], minutes: int, tick: float) -> int:
    """Row multiple giving about ``AUTO_ROWS`` rows across a median bar of ``minutes``."""
    ranges: list[float] = []
    for d in days:
        n = (len(d.h) // minutes) * minutes
        hh = d.h[:n].reshape(-1, minutes)
        ll = d.lo[:n].reshape(-1, minutes)
        ok = ~np.all(np.isnan(hh), axis=1)
        if ok.any():
            r = np.nanmax(hh[ok], axis=1) - np.nanmin(ll[ok], axis=1)
            ranges.extend(r[r > 0].tolist())
    if not ranges:
        return 1
    want = nice_step(float(np.median(ranges)) / AUTO_ROWS)
    return max(1, round(want / tick))


def auto_bar_volume(days: list[DayData]) -> float:
    """About three minutes of typical activity per volume bar (poxisFX: 1-3 minutes)."""
    per_min: list[float] = []
    for d in days:
        v = np.bincount(d.minute, weights=d.bid + d.ask, minlength=1440)
        per_min.extend(v[v > 0].tolist())
    if not per_min:
        return 1.0
    x = float(np.median(per_min)) * 3.0
    return nice_step(x)


def build(
    days: list[DayData],
    bar_type: BarType = "5m",
    mult: int | None = None,
    bar_volume: float | None = None,
) -> Footprint:
    """Footprint bars over ``days`` (ascending, same symbol)."""
    days = sorted(days, key=lambda d: d.day)
    if not days:
        return Footprint([], 1.0, 1.0, bar_type, 0.0)
    tick = max(d.tick for d in days)
    minutes = BAR_MINUTES.get(bar_type, 5)
    mult = mult or auto_mult(days, minutes, tick)
    step = tick * mult
    # Absolute minute index of every cell, row at the bar's step.
    abs_min = np.concatenate([d.start // MINUTE_MS + d.minute for d in days])
    row = np.concatenate([np.floor(d.row * (d.tick / step) + 1e-6).astype(np.int64) for d in days])
    bid = np.concatenate([d.bid for d in days])
    ask = np.concatenate([d.ask for d in days])
    trd = np.concatenate([d.trades for d in days])
    # Minute series (OHLC, big delta) over the whole span.
    m0 = days[0].start // MINUTE_MS
    span = (days[-1].start - days[0].start) // MINUTE_MS + 1440
    mo = np.full(span, np.nan)
    mh = np.full(span, np.nan)
    ml = np.full(span, np.nan)
    mc = np.full(span, np.nan)
    mbig = np.zeros(span)
    for d in days:
        off = d.start // MINUTE_MS - m0
        mo[off : off + 1440] = d.o
        mh[off : off + 1440] = d.h
        ml[off : off + 1440] = d.lo
        mc[off : off + 1440] = d.c
        mbig[off : off + 1440] = d.big_delta
    mdelta = np.bincount(abs_min - m0, weights=ask - bid, minlength=span)
    mvol = np.bincount(abs_min - m0, weights=ask + bid, minlength=span)
    traded = ~np.isnan(mo)

    # Bar id per minute.
    if bar_type == "vol":
        bar_volume = bar_volume or auto_bar_volume(days)
        bar_of_min = np.full(span, -1, dtype=np.int64)
        b, acc = 0, 0.0
        for i in range(span):
            if not traded[i]:
                continue
            bar_of_min[i] = b
            acc += mvol[i]
            if acc >= bar_volume:
                b, acc = b + 1, 0.0
    else:
        bar_volume = 0.0
        bar_of_min = np.where(traded, np.arange(span) // minutes, -1)

    bar_of_cell = bar_of_min[abs_min - m0]
    keep = bar_of_cell >= 0
    rmin = int(row.min())
    key = bar_of_cell[keep] * (1 << 32) + (row[keep] - rmin)
    uniq, inv = np.unique(key, return_inverse=True)
    cb = np.bincount(inv, weights=bid[keep], minlength=len(uniq))
    ca = np.bincount(inv, weights=ask[keep], minlength=len(uniq))
    ct = np.bincount(inv, weights=trd[keep], minlength=len(uniq)).astype(np.int64)
    cbar = uniq >> 32
    crow = (uniq & 0xFFFFFFFF).astype(np.int64) + rmin

    # Traded minutes of each bar (bar ids rise with time).
    tm = np.flatnonzero(traded)
    tb = bar_of_min[tm]
    starts = np.flatnonzero(np.r_[True, tb[1:] != tb[:-1]])
    minutes_of = {
        int(tb[s0]): tm[s0:s1] for s0, s1 in zip(starts, np.r_[starts[1:], len(tm)], strict=True)
    }

    bars: list[FpBar] = []
    bounds = np.flatnonzero(np.r_[True, cbar[1:] != cbar[:-1], True])
    for k in range(len(bounds) - 1):
        a, z = int(bounds[k]), int(bounds[k + 1])
        sel = minutes_of.get(int(cbar[a]))
        if sel is None or len(sel) == 0:
            continue
        first, last = int(sel[0]), int(sel[-1])
        run = np.cumsum(mdelta[sel])
        if bar_type == "vol":
            t0 = (m0 + first) * MINUTE_MS
            t1 = (m0 + last + 1) * MINUTE_MS
        else:
            t0 = (m0 + (first // minutes) * minutes) * MINUTE_MS
            t1 = t0 + minutes * MINUTE_MS
        bars.append(
            FpBar(
                t=t0,
                end=t1,
                o=float(mo[sel[0]]),
                h=float(np.nanmax(mh[sel])),
                l=float(np.nanmin(ml[sel])),
                c=float(mc[sel[-1]]),
                rows=crow[a:z],
                bid=cb[a:z],
                ask=ca[a:z],
                trades=ct[a:z],
                dmax=float(max(0.0, run.max())),
                dmin=float(min(0.0, run.min())),
                big_delta=float(mbig[sel].sum()),
            )
        )
    return Footprint(bars, step, tick, bar_type, float(bar_volume))


def mirror(fp: Footprint) -> Footprint:
    """Upside down: prices negated, buyers and sellers swapped. Row r → -r - 1."""
    bars = [
        replace(
            b,
            o=-b.o,
            h=-b.l,
            l=-b.h,
            c=-b.c,
            rows=(-b.rows - 1)[::-1].copy(),
            bid=b.ask[::-1].copy(),
            ask=b.bid[::-1].copy(),
            trades=b.trades[::-1].copy(),
            dmax=-b.dmin,
            dmin=-b.dmax,
            big_delta=-b.big_delta,
        )
        for b in fp.bars
    ]
    return replace(fp, bars=bars)
