"""The parameter space: every axis, the exhaustive grid and each configuration's neighbours.

The five dimensions of the strategy are split into eight axes, each an ordered list, so that
"one step along one axis" is a meaningful neighbour:

====================  ===========================  ==========================================
dimension             axis                         values
====================  ===========================  ==========================================
EMA pair              ``ema``                      ``"9/21"``, ``"20/50"`` ... (fast/slow)
timeframe             ``tf``                       ``5m 15m 30m 1h 2h 4h 1d``
EMA angle             ``angle``, ``angle_lb``      threshold in degrees, lookback in candles
risk / reward         ``rr``                       target in R, ``None`` = no target
ATR configuration     ``atr``, ``mult``, ``stop``  period, multiplier, ``ref`` / ``atr`` / ``trail``
====================  ===========================  ==========================================

Configuration ``i`` is the mixed-radix number of its axis positions (last axis fastest), so a
result needs no stored coordinates and the grid is a plain N-d array.
"""

from __future__ import annotations

import itertools
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any, Literal, cast, get_args

from greenmtm.analysis.ema_cross import StopModel

OptTimeframe = Literal["5m", "15m", "30m", "1h", "2h", "4h", "1d"]
OPT_TIMEFRAMES: tuple[OptTimeframe, ...] = get_args(OptTimeframe)
STOP_MODELS: tuple[StopModel, ...] = ("ref", "atr", "trail")

Axis = Literal["ema", "tf", "angle", "angle_lb", "rr", "atr", "mult", "stop"]
AXES: tuple[Axis, ...] = get_args(Axis)

#: Which of the five dimensions each axis belongs to (the page groups them).
DIMENSION: dict[Axis, str] = {
    "ema": "EMA pair",
    "tf": "Timeframe",
    "angle": "EMA angle",
    "angle_lb": "EMA angle",
    "rr": "Risk / reward",
    "atr": "ATR",
    "mult": "ATR",
    "stop": "ATR",
}

MAX_COMBINATIONS = 200_000


class SpaceError(ValueError):
    """The requested ranges are not a valid space."""


@dataclass(frozen=True, slots=True)
class Space:
    ema: tuple[tuple[int, int], ...] = ((9, 21), (12, 26), (20, 50), (50, 200))
    tf: tuple[OptTimeframe, ...] = ("15m", "30m", "1h", "4h")
    angle: tuple[float, ...] = (15.0, 25.0, 35.0, 45.0)
    angle_lb: tuple[int, ...] = (3, 5)
    rr: tuple[float | None, ...] = (1.5, 2.0, 3.0, None)
    atr: tuple[int, ...] = (14,)
    mult: tuple[float, ...] = (1.5, 2.0, 3.0)
    stop: tuple[StopModel, ...] = STOP_MODELS
    #: Candles after the cross during which the angle may confirm (fixed, not an axis).
    window: int = 10
    _sizes: tuple[int, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        for name in AXES:
            vals = cast(tuple[Any, ...], getattr(self, name))
            if not vals:
                raise SpaceError(f"{name}: pick at least one value")
            if len(set(vals)) != len(vals):
                raise SpaceError(f"{name}: values repeat")
        for f, s in self.ema:
            if not 1 < f < s <= 500:
                raise SpaceError(f"EMA pair {f}/{s}: need 1 < fast < slow <= 500")
        for t in self.tf:
            if t not in OPT_TIMEFRAMES:
                raise SpaceError(f"timeframe {t}: use one of {', '.join(OPT_TIMEFRAMES)}")
        if any(not 0 < a < 90 for a in self.angle):
            raise SpaceError("angle thresholds are degrees between 0 and 90")
        if any(not 1 <= lb <= 50 for lb in self.angle_lb):
            raise SpaceError("angle lookback: 1 to 50 candles")
        if any(r is not None and not 0.2 <= r <= 20 for r in self.rr):
            raise SpaceError("R:R targets: 0.2 to 20 (or none)")
        if any(not 2 <= p <= 200 for p in self.atr):
            raise SpaceError("ATR period: 2 to 200")
        if any(not 0.1 <= m <= 20 for m in self.mult):
            raise SpaceError("ATR multiplier: 0.1 to 20")
        if any(s not in STOP_MODELS for s in self.stop):
            raise SpaceError("stop: ref, atr or trail")
        if not 1 <= self.window <= 50:
            raise SpaceError("confirmation window: 1 to 50 candles")
        object.__setattr__(self, "_sizes", tuple(len(self.values(a)) for a in AXES))
        if self.total > MAX_COMBINATIONS:
            raise SpaceError(
                f"{self.total:,} combinations; the limit is {MAX_COMBINATIONS:,}: narrow a range"
            )

    def values(self, axis: Axis) -> tuple[Any, ...]:
        return cast(tuple[Any, ...], getattr(self, axis))

    @property
    def shape(self) -> tuple[int, ...]:
        return self._sizes

    @property
    def total(self) -> int:
        n = 1
        for s in self._sizes:
            n *= s
        return n

    def coords(self, index: int) -> tuple[int, ...]:
        out: list[int] = []
        for size in reversed(self._sizes):
            out.append(index % size)
            index //= size
        return tuple(reversed(out))

    def index(self, coords: tuple[int, ...]) -> int:
        i = 0
        for c, size in zip(coords, self._sizes, strict=True):
            i = i * size + c
        return i

    def config(self, index: int) -> Config:
        c = self.coords(index)
        v = {a: self.values(a)[c[k]] for k, a in enumerate(AXES)}
        f, s = v["ema"]
        return Config(
            index=index,
            fast=f,
            slow=s,
            tf=v["tf"],
            angle=float(v["angle"]),
            angle_lb=int(v["angle_lb"]),
            rr=None if v["rr"] is None else float(v["rr"]),
            atr=int(v["atr"]),
            mult=float(v["mult"]),
            stop=v["stop"],
            window=self.window,
        )

    def configs(self) -> Iterator[Config]:
        for i in range(self.total):
            yield self.config(i)

    def labels(self, axis: Axis) -> list[str]:
        return [label(axis, v) for v in self.values(axis)]

    def to_json(self) -> dict[str, Any]:
        return {
            "ema": [list(p) for p in self.ema],
            "tf": list(self.tf),
            "angle": list(self.angle),
            "angle_lb": list(self.angle_lb),
            "rr": list(self.rr),
            "atr": list(self.atr),
            "mult": list(self.mult),
            "stop": list(self.stop),
            "window": self.window,
        }

    @staticmethod
    def from_json(d: dict[str, Any]) -> Space:
        try:
            return Space(
                ema=tuple((int(p[0]), int(p[1])) for p in d["ema"]),
                tf=tuple(d["tf"]),
                angle=tuple(float(x) for x in d["angle"]),
                angle_lb=tuple(int(x) for x in d["angle_lb"]),
                rr=tuple(None if x is None else float(x) for x in d["rr"]),
                atr=tuple(int(x) for x in d["atr"]),
                mult=tuple(float(x) for x in d["mult"]),
                stop=tuple(d["stop"]),
                window=int(d.get("window", 10)),
            )
        except (KeyError, TypeError, IndexError) as err:
            raise SpaceError(f"bad parameter space: {err}") from err


def label(axis: Axis, v: Any) -> str:
    if axis == "ema":
        return f"{v[0]}/{v[1]}"
    if axis == "rr":
        return "none" if v is None else f"{v:g}R"
    if axis == "angle":
        return f"{v:g}°"
    if axis == "mult":
        return f"{v:g}x"
    return str(v)


@dataclass(frozen=True, slots=True)
class Config:
    index: int
    fast: int
    slow: int
    tf: OptTimeframe
    angle: float
    angle_lb: int
    rr: float | None
    atr: int
    mult: float
    stop: StopModel
    window: int = 10

    @property
    def group(self) -> tuple[OptTimeframe, int, int, int]:
        """Configurations sharing indicators (one task of the runner)."""
        return (self.tf, self.fast, self.slow, self.atr)

    @property
    def effective(self) -> tuple[Any, ...]:
        """What the backtest depends on: the ATR multiplier means nothing with the
        reference-level stop, so those configurations are the same test."""
        mult = self.mult if self.stop != "ref" else 0.0
        return (self.tf, self.fast, self.slow, self.angle, self.angle_lb, self.rr, self.atr, mult,
                self.stop, self.window)  # fmt: skip

    def describe(self) -> str:
        rr = "no target" if self.rr is None else f"{self.rr:g}R"
        stop = {"ref": "ref-level exit", "atr": f"{self.mult:g}x ATR stop",
                "trail": f"{self.mult:g}x ATR trail"}[self.stop]  # fmt: skip
        return (
            f"EMA {self.fast}/{self.slow} · {self.tf} · angle ≥{self.angle:g}° over "
            f"{self.angle_lb} · {rr} · ATR {self.atr} · {stop}"
        )


def neighbours(space: Space, index: int) -> list[int]:
    """Configurations one step away along one axis, excluding identical tests."""
    c = space.coords(index)
    me = space.config(index).effective
    out: list[int] = []
    for k, size in enumerate(space.shape):
        for d in (-1, 1):
            v = c[k] + d
            if 0 <= v < size:
                j = space.index((*c[:k], v, *c[k + 1 :]))
                if space.config(j).effective != me:
                    out.append(j)
    return out


def groups(space: Space, indices: list[int]) -> list[list[int]]:
    """``indices`` split by indicator group, in grid order."""
    by: dict[tuple[Any, ...], list[int]] = {}
    for i in indices:
        by.setdefault(space.config(i).group, []).append(i)
    return list(by.values())


def chunks(xs: list[int], size: int) -> Iterator[list[int]]:
    it = iter(xs)
    while batch := list(itertools.islice(it, size)):
        yield batch
