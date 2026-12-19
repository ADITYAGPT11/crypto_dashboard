"""The rule compiler: a condition tree becomes a boolean array over candles, and an entry spec
becomes setups (trigger, level, signal candle, entry candle).

Everything is evaluated on one side's market (the mirrored one for shorts), so a long rule read
there is its short twin. Conditions that compare against the setup's ``level`` are evaluated on
a (setups x window) grid of candle indices instead of the whole series.

No look-ahead: a condition on candle ``i`` reads values up to ``i``; ``crosses_*`` compares
candle ``i`` with ``i - 1``; the entry fills on the open of the candle after the signal.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from greenmtm.common.series import FloatArray, IntArray
from greenmtm.strategy.features import FeatureBook
from greenmtm.strategy.spec import (
    LEVEL,
    Compare,
    Condition,
    EntrySpec,
    FeatureSpec,
    Group,
    Not,
    SpecError,
    Trend,
    canonical,
)

BoolArray = npt.NDArray[np.bool_]
MAX_TREND_BARS = 50


@dataclass(frozen=True, slots=True)
class Setup:
    """A confirmed entry on one side: open at ``entry_bar``; ``level`` is in that side's prices."""

    trigger_bar: int
    level: float
    signal_bar: int
    entry_bar: int


def uses_level(c: Condition) -> bool:
    if isinstance(c, Group):
        return any(uses_level(x) for x in c.of)
    if isinstance(c, Not):
        return uses_level(c.cond)
    if isinstance(c, Compare):
        return c.left == LEVEL or c.right == LEVEL
    return c.arg == LEVEL


def operands(c: Condition) -> list[float | str]:
    if isinstance(c, Group):
        return [o for x in c.of for o in operands(x)]
    if isinstance(c, Not):
        return operands(c.cond)
    if isinstance(c, Compare):
        return [c.left, c.right]
    return [c.arg]


class Evaluator:
    """Conditions on one side of one market, cached by their canonical form."""

    def __init__(self, book: FeatureBook, features: dict[str, FeatureSpec]) -> None:
        self.book = book
        self.features = features
        self.n = book.n
        self._cache: dict[str, BoolArray] = {}
        self._series: dict[str, FloatArray] = {}

    def series(self, o: float | str) -> FloatArray:
        if isinstance(o, str):
            if o == LEVEL:
                raise SpecError("'level' can only be used in entry.confirm and entry.cancel")
            got = self._series.get(o)
            if got is None:
                got = self._series[o] = self.book.operand(o, self.features)
            return got
        return np.full(self.n, float(o))

    def full(self, c: Condition) -> BoolArray:
        """``c`` on every candle."""
        key = canonical(c.model_dump(mode="json"))
        got = self._cache.get(key)
        if got is not None:
            return got
        out = self._full(c)
        if len(self._cache) > 1024:
            self._cache.clear()
        self._cache[key] = out
        return out

    def _full(self, c: Condition) -> BoolArray:
        if isinstance(c, Group):
            parts = [self.full(x) for x in c.of]
            if not parts:
                return np.zeros(self.n, dtype=np.bool_)
            return (np.logical_and if c.op == "all" else np.logical_or).reduce(parts)
        if isinstance(c, Not):
            return ~self.full(c.cond)
        if isinstance(c, Trend):
            x = self.series(c.arg)
            k = _bars(c.bars)
            out = np.ones(self.n, dtype=np.bool_)
            with np.errstate(invalid="ignore"):
                for j in range(k):
                    a = np.concatenate([np.full(j, np.nan), x[: self.n - j]])
                    b = np.concatenate([np.full(j + 1, np.nan), x[: self.n - j - 1]])
                    out &= (a > b) if c.op == "rising" else (a < b)
            return out
        a, b = self.series(c.left), self.series(c.right)
        return _compare(c.op, a, b, _prev(a), _prev(b))

    def at(self, c: Condition, idx: IntArray, level: FloatArray) -> BoolArray:
        """``c`` at candle indices ``idx`` (any shape, clipped into range), with ``level``
        broadcast against them."""
        if not uses_level(c):
            return self.full(c)[np.clip(idx, 0, self.n - 1)]
        if isinstance(c, Group):
            parts = [self.at(x, idx, level) for x in c.of]
            return (np.logical_and if c.op == "all" else np.logical_or).reduce(parts)
        if isinstance(c, Not):
            return ~self.at(c.cond, idx, level)
        if isinstance(c, Trend):
            return np.zeros(idx.shape, dtype=np.bool_)  # a fixed level never rises or falls
        a, pa = self._at(c.left, idx, level)
        b, pb = self._at(c.right, idx, level)
        return _compare(c.op, a, b, pa, pb)

    def _at(
        self, o: float | str, idx: IntArray, level: FloatArray
    ) -> tuple[FloatArray, FloatArray]:
        if o == LEVEL:
            v = np.broadcast_to(level, idx.shape).astype(np.float64)
            return v, v
        x = self.series(o)
        cur = x[np.clip(idx, 0, self.n - 1)]
        prev = np.where(idx >= 1, x[np.clip(idx - 1, 0, self.n - 1)], np.nan)
        return cur, prev

    def setups(self, entry: EntrySpec) -> list[Setup]:
        n = self.n
        if n < 2:
            return []
        bars = np.flatnonzero(self.full(entry.trigger))
        if bars.shape[0] == 0:
            return []
        lv = self._levels(entry, bars)
        if entry.confirm is None:
            sig = bars
        else:
            window = _bars(entry.window, lo=0)
            idx = bars[:, None] + np.arange(window + 1, dtype=np.int64)[None, :]
            valid = idx < n
            lvl = lv[:, None]
            with np.errstate(invalid="ignore"):
                conf = self.at(entry.confirm, idx, lvl) & valid
                cancel = (
                    self.at(entry.cancel, idx, lvl) & valid
                    if entry.cancel is not None
                    else np.zeros(idx.shape, dtype=np.bool_)
                )
            big = window + 1
            first_cancel = np.where(cancel.any(axis=1), cancel.argmax(axis=1), big)
            first_conf = np.where(conf.any(axis=1), conf.argmax(axis=1), big)
            ok = (first_conf < first_cancel) & (first_conf < big)
            sig = np.where(ok, bars + first_conf, -1)
        out: list[Setup] = []
        for k in range(bars.shape[0]):
            s = int(sig[k])
            if s >= 0 and s + 1 < n:
                out.append(Setup(int(bars[k]), float(lv[k]), s, s + 1))
        return out

    def _levels(self, entry: EntrySpec, bars: IntArray) -> FloatArray:
        lv = entry.level
        if lv is None:
            return np.full(bars.shape[0], np.nan)
        if lv == "cross":
            t = entry.trigger
            if not isinstance(t, Compare) or not t.op.startswith("crosses"):
                raise SpecError("level 'cross' needs a crosses_above / crosses_below trigger")
            a, b = self.series(t.left), self.series(t.right)
            d = a - b
            out = np.empty(bars.shape[0])
            for k, i in enumerate(bars):
                i = int(i)
                d0, d1 = float(d[i - 1]), float(d[i])
                tt = d0 / (d0 - d1) if d0 != d1 else 1.0
                out[k] = float(a[i - 1] + tt * (a[i] - a[i - 1]))
            return out
        return self.series(lv)[bars].astype(np.float64)


def _bars(v: int | str, lo: int = 1) -> int:
    if isinstance(v, str):
        raise SpecError(f"unresolved parameter {v}")
    if not lo <= int(v) <= MAX_TREND_BARS:
        raise SpecError(f"candle counts: {lo} to {MAX_TREND_BARS}")
    return int(v)


def _prev(x: FloatArray) -> FloatArray:
    return np.concatenate([[np.nan], x[:-1]])


def _compare(op: str, a: FloatArray, b: FloatArray, pa: FloatArray, pb: FloatArray) -> BoolArray:
    with np.errstate(invalid="ignore"):
        if op == "gt":
            return a > b
        if op == "gte":
            return a >= b
        if op == "lt":
            return a < b
        if op == "lte":
            return a <= b
        d = a - b
        prev = pa - pb
        ok = np.isfinite(d) & np.isfinite(prev)
        if op == "crosses_above":
            return ok & (d > 0) & ~(prev > 0)
        return ok & (d < 0) & ~(prev < 0)
