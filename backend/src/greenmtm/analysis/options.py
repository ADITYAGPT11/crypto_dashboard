"""Options call wall and put wall (M10 positioning): where option open interest piles up.

Input: every listed option's open interest from the venues (``options/venues.py``), in base
units, merged by strike across venues and expiries.

- **Call wall** = the strike at or above spot with the most call open interest.
- **Put wall** = the strike at or below spot with the most put open interest.
  Ties go to the strike nearest spot.
- **Expiry window**: ``all`` listed expiries, ``next`` (the nearest one still open), ``7d`` or
  ``30d`` (expiring within that many days). Expired options are dropped.

Open interest is an observation (what the exchanges publish). Reading a wall as support or
resistance assumes dealers hedge those options; who is long or short them cannot be seen, so
that part is an estimate, never a forecast. There is no look-ahead: a wall is known only from
the snapshot it was computed from (the engine keeps them, ``options/store.py``).
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

OptionVenue = Literal["DERIBIT", "OKX", "BYBIT", "DELTA"]
OPTION_VENUES: tuple[OptionVenue, ...] = ("DERIBIT", "OKX", "BYBIT", "DELTA")
Kind = Literal["C", "P"]
Expiry = Literal["all", "next", "7d", "30d"]
EXPIRIES: tuple[Expiry, ...] = ("all", "next", "7d", "30d")
DAY_MS = 86_400_000
_WINDOW_DAYS: dict[Expiry, int] = {"7d": 7, "30d": 30}


@dataclass(frozen=True, slots=True)
class OptionOi:
    """One listed option's open interest at one venue."""

    venue: OptionVenue
    #: Expiry time, ms.
    expiry: int
    strike: float
    kind: Kind
    #: Open interest in base units (contracts x contract size).
    oi: float
    #: The venue's underlying / index price for this option (NaN when it gives none).
    underlying: float = math.nan


@dataclass(frozen=True, slots=True)
class Strike:
    strike: float
    #: Open interest in base units, summed over the venues and expiries kept.
    call_oi: float
    put_oi: float


@dataclass(frozen=True, slots=True)
class Walls:
    call_wall: float | None
    #: Call open interest at the call wall (base units).
    call_wall_oi: float
    put_wall: float | None
    put_wall_oi: float
    #: Totals over every strike kept (base units).
    call_oi: float
    put_oi: float


def select(rows: Iterable[OptionOi], now: int, expiry: Expiry) -> list[OptionOi]:
    """The options still open at ``now`` inside the expiry window, with open interest."""
    live = [r for r in rows if r.expiry > now and r.oi > 0 and math.isfinite(r.oi)]
    if expiry == "all" or not live:
        return live
    if expiry == "next":
        first = min(r.expiry for r in live)
        return [r for r in live if r.expiry == first]
    until = now + _WINDOW_DAYS[expiry] * DAY_MS
    return [r for r in live if r.expiry <= until]


def profile(rows: Iterable[OptionOi]) -> list[Strike]:
    """Call and put open interest per strike (every venue and expiry added), low to high."""
    acc: dict[float, list[float]] = {}
    for r in rows:
        v = acc.setdefault(r.strike, [0.0, 0.0])
        v[0 if r.kind == "C" else 1] += r.oi
    return [Strike(k, c, p) for k, (c, p) in sorted(acc.items())]


def spot_estimate(rows: Iterable[OptionOi]) -> float | None:
    """Median underlying price of the nearest expiry (it trades closest to spot)."""
    xs = [r for r in rows if math.isfinite(r.underlying) and r.underlying > 0]
    if not xs:
        return None
    first = min(r.expiry for r in xs)
    return statistics.median(r.underlying for r in xs if r.expiry == first)


def walls(strikes: list[Strike], spot: float) -> Walls:
    """Call wall at or above ``spot``, put wall at or below it (see the module doc)."""

    def best(cands: list[tuple[float, float]]) -> tuple[float | None, float]:
        cands = [(k, oi) for k, oi in cands if oi > 0]
        if not cands:
            return None, 0.0
        k, oi = max(cands, key=lambda c: (c[1], -abs(c[0] - spot)))
        return k, oi

    call, call_oi = best([(s.strike, s.call_oi) for s in strikes if s.strike >= spot])
    put, put_oi = best([(s.strike, s.put_oi) for s in strikes if s.strike <= spot])
    return Walls(
        call_wall=call,
        call_wall_oi=call_oi,
        put_wall=put,
        put_wall_oi=put_oi,
        call_oi=sum(s.call_oi for s in strikes),
        put_oi=sum(s.put_oi for s in strikes),
    )
