"""A strategy as data: features, an entry rule tree, exits and the parameters to search.

Any value in the spec may be a parameter reference, ``"$name"`` (or ``"$name[k]"`` for the k-th
item of a linked value such as an EMA pair ``[9, 21]``). ``params`` lists each parameter's
values; the grid is every combination, filtered by ``constraints`` (``"fast < slow"``).

A spec is written for the **long** side only. The short side runs the same rule on the mirrored
market (prices negated, highs and lows swapped: ``common.series.mirror``), so every feature,
comparison and level is mirrored without a second rule.

Configuration ``i`` is the mixed-radix number of its parameter positions (last parameter fastest),
like ``optimize.space``: a result needs no stored coordinates and the grid is an N-d array.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Callable, Iterator
from functools import lru_cache
from typing import Annotated, Any, Literal, cast

from pydantic import BaseModel, ConfigDict, Field, ValidationError

#: Price fields every rule can read (in the mirrored market for the short side).
PRICES = ("open", "high", "low", "close", "volume", "hl2", "hlc3")
LEVEL = "level"
STOP_KINDS = ("ref", "atr", "trail", "none")
MAX_COMBINATIONS = 200_000
MAX_VALUES = 200
_NAME = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
_REF = re.compile(r"^\$([a-z][a-z0-9_]*)(?:\[(\d)\])?$")


class SpecError(ValueError):
    """The spec is not a valid strategy (the message says what to change)."""


class _M(BaseModel):
    model_config = ConfigDict(extra="forbid")


Value = float | str | list[float] | None
Operand = float | str


class RangeDef(_M):
    min: float
    max: float
    step: float


class ParamDef(_M):
    """The values one parameter takes: a list, or a range (min..max by step)."""

    values: list[Value] = Field(default_factory=lambda: cast(list[Value], []))
    range: RangeDef | None = None
    label: str = ""

    def expand(self) -> list[Value]:
        if self.range is None:
            return list(self.values)
        r = self.range
        if r.step <= 0 or r.max < r.min:
            raise SpecError("a range needs step > 0 and max >= min")
        n = math.floor((r.max - r.min) / r.step + 1e-9) + 1
        if n > MAX_VALUES:
            raise SpecError(f"a range of {n} values; at most {MAX_VALUES}")
        return [round(r.min + k * r.step, 10) for k in range(n)]


class FeatureSpec(_M):
    """One indicator: its type, arguments (numbers, sources, other features) and optionally a
    higher timeframe it is computed on (``on``; its last *closed* candle is used)."""

    type: str
    args: dict[str, float | str] = Field(default_factory=lambda: cast(dict[str, float | str], {}))
    on: str | None = None


class Compare(_M):
    op: Literal["gt", "gte", "lt", "lte", "crosses_above", "crosses_below"]
    left: Operand
    right: Operand


class Trend(_M):
    """``arg`` rose (fell) on each of the last ``bars`` candles."""

    op: Literal["rising", "falling"]
    arg: Operand
    bars: int | str = 1


class Group(_M):
    op: Literal["all", "any"]
    of: list[Condition]


class Not(_M):
    op: Literal["not"]
    cond: Condition


Condition = Annotated[Compare | Trend | Group | Not, Field(discriminator="op")]


class EntrySpec(_M):
    """Entry = ``trigger`` on a candle's close, then (optionally) ``confirm`` on that candle or one
    of the ``window`` after it, unless ``cancel`` comes first; the position opens at the next
    candle's open. ``level`` is a price fixed at the trigger: ``"cross"`` (where the trigger's two
    lines crossed) or an operand's value on the trigger candle. ``cancel`` / ``confirm`` may
    compare against ``"level"``."""

    trigger: Condition
    confirm: Condition | None = None
    cancel: Condition | None = None
    window: int | str = 10
    level: Operand | None = None


class StopSpec(_M):
    """``ref``: no intrabar stop, R = entry - level (at least 0.1 ATR); ``atr``: fixed stop
    ``mult`` x ATR away; ``trail``: chandelier trail ``mult`` x ATR below the highest high;
    ``none``: no stop (R = ``mult`` x ATR, for sizing only)."""

    kind: str = "atr"
    mult: float | str = 2.0
    atr: str = "atr"


class ExitSpec(_M):
    stop: StopSpec = Field(default_factory=StopSpec)
    #: Target in R (None: no target).
    target_r: float | str | None = None
    #: A close beyond the entry's level exits at the next open.
    invalidation: bool = True
    #: Exit at the open ``time_bars`` candles after the entry (None: no time stop).
    time_bars: int | str | None = None
    #: A close on which this is true exits at the next open.
    exit_when: Condition | None = None


class StrategySpec(_M):
    id: str
    version: int = 1
    name: str
    description: str = ""
    sides: Literal["both", "long", "short"] = "both"
    timeframe: str
    params: dict[str, ParamDef] = Field(default_factory=lambda: cast(dict[str, ParamDef], {}))
    constraints: list[str] = Field(default_factory=lambda: cast(list[str], []))
    features: dict[str, FeatureSpec]
    entry: EntrySpec
    exits: ExitSpec = Field(default_factory=ExitSpec)


Group.model_rebuild()
Not.model_rebuild()
EntrySpec.model_rebuild()
ExitSpec.model_rebuild()
StrategySpec.model_rebuild()


def parse(d: dict[str, Any]) -> StrategySpec:
    try:
        return StrategySpec.model_validate(d)
    except ValidationError as err:
        first = err.errors()[0]
        where = ".".join(str(x) for x in first["loc"])
        raise SpecError(f"{where}: {first['msg']}") from err


def canonical(x: Any) -> str:
    return json.dumps(x, sort_keys=True, separators=(",", ":"))


def spec_hash(spec: StrategySpec) -> str:
    return hashlib.sha256(canonical(spec.model_dump(mode="json")).encode()).hexdigest()[:16]


# -- references -----------------------------------------------------------------------------


def _walk(x: Any, fn: Callable[[str], Any]) -> Any:
    if isinstance(x, str):
        return fn(x)
    if isinstance(x, dict):
        return {k: _walk(v, fn) for k, v in cast(dict[str, Any], x).items()}
    if isinstance(x, list):
        return [_walk(v, fn) for v in cast(list[Any], x)]
    return x


def refs(spec: StrategySpec) -> set[str]:
    """Every parameter the spec refers to."""
    found: set[str] = set()

    def see(s: str) -> str:
        m = _REF.match(s)
        if m:
            found.add(m.group(1))
        return s

    body = spec.model_dump(mode="json", exclude={"params", "constraints"})
    _walk(body, see)
    return found


def substitute(body: dict[str, Any], values: dict[str, Value]) -> dict[str, Any]:
    def sub(s: str) -> Any:
        m = _REF.match(s)
        if not m:
            return s
        v = values[m.group(1)]
        if m.group(2) is not None:
            if not isinstance(v, list):
                raise SpecError(f"${m.group(1)} is not a list, so {s} means nothing")
            k = int(m.group(2))
            if k >= len(v):
                raise SpecError(f"{s}: ${m.group(1)} has {len(v)} items")
            return v[k]
        return v

    return cast(dict[str, Any], _walk(body, sub))


# -- constraints ------------------------------------------------------------------------------

_OPS: dict[str, Callable[[float, float], bool]] = {
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
}
_TERM = re.compile(r"^([a-z][a-z0-9_]*)(?:\[(\d)\])?$")
Constraint = Callable[[dict[str, Value]], bool]


def compile_constraint(text: str, names: set[str]) -> Constraint:
    """``"a < b"``, ``"ema[0] * 3 <= ema[1]"``: two terms (a parameter, ``name[k]`` or a number,
    optionally ``* number``) and one comparison. No other syntax (nothing is ``eval``-ed)."""
    parts = text.split()
    op_at = [k for k, p in enumerate(parts) if p in _OPS]
    if len(op_at) != 1:
        raise SpecError(f"constraint {text!r}: write it as 'a < b'")
    k = op_at[0]
    left = _term(parts[:k], names, text)
    right = _term(parts[k + 1 :], names, text)
    cmp = _OPS[parts[k]]

    def check(v: dict[str, Value]) -> bool:
        a, b = left(v), right(v)
        if a is None or b is None:
            return True  # a missing value (e.g. "no target") is not constrained
        return cmp(a, b)

    return check


def _term(
    tokens: list[str], names: set[str], text: str
) -> Callable[[dict[str, Value]], float | None]:
    scale = 1.0
    if len(tokens) == 3 and tokens[1] == "*":
        try:
            scale = float(tokens[2])
        except ValueError as err:
            raise SpecError(f"constraint {text!r}: '* {tokens[2]}' is not a number") from err
        tokens = tokens[:1]
    if len(tokens) != 1:
        raise SpecError(f"constraint {text!r}: write it as 'a < b'")
    tok = tokens[0]
    try:
        const = float(tok)
        return lambda _v: const * scale
    except ValueError:
        pass
    m = _TERM.match(tok)
    if not m or m.group(1) not in names:
        raise SpecError(f"constraint {text!r}: {tok} is not a parameter")
    name, idx = m.group(1), m.group(2)

    def get(v: dict[str, Value]) -> float | None:
        x = v[name]
        if idx is not None:
            x = x[int(idx)] if isinstance(x, list) and int(idx) < len(x) else None
        if isinstance(x, (int, float)):
            return float(x) * scale
        return None

    return get


# -- the parameter space ------------------------------------------------------------------------


def label(v: Value) -> str:
    if v is None:
        return "none"
    if isinstance(v, list):
        return "/".join(f"{x:g}" for x in v)
    if isinstance(v, float):
        return f"{v:g}"
    return str(v)


class ParamSpace:
    """Every combination of the parameters, with validity, identity and neighbours."""

    def __init__(self, spec: StrategySpec) -> None:
        self.spec = spec
        self.names: tuple[str, ...] = tuple(spec.params)
        for n in self.names:
            if not _NAME.match(n):
                raise SpecError(f"parameter {n!r}: lowercase letters, digits and _ (max 32)")
        vals: list[tuple[Value, ...]] = []
        for n in self.names:
            v = spec.params[n].expand()
            if not v:
                raise SpecError(f"${n}: give at least one value")
            if len(v) > MAX_VALUES:
                raise SpecError(f"${n}: at most {MAX_VALUES} values")
            if len({canonical(x) for x in v}) != len(v):
                raise SpecError(f"${n}: values repeat")
            vals.append(tuple(v))
        self.values: tuple[tuple[Value, ...], ...] = tuple(vals)
        self.shape: tuple[int, ...] = tuple(len(v) for v in vals)
        self.total = math.prod(self.shape) if self.shape else 1
        if self.total > MAX_COMBINATIONS:
            raise SpecError(
                f"{self.total:,} combinations; the limit is {MAX_COMBINATIONS:,}: narrow a range"
            )
        used = refs(spec)
        unknown = used - set(self.names)
        if unknown:
            raise SpecError(f"unknown parameter ${sorted(unknown)[0]}")
        unused = set(self.names) - used
        if unused:
            raise SpecError(f"${sorted(unused)[0]} is never used in the rule")
        self.constraints = [compile_constraint(c, set(self.names)) for c in spec.constraints]
        self._body = spec.model_dump(mode="json", exclude={"params", "constraints"})
        self._resolved: dict[int, StrategySpec] = {}

    # geometry --------------------------------------------------------------------------
    def coords(self, index: int) -> tuple[int, ...]:
        out: list[int] = []
        for size in reversed(self.shape):
            out.append(index % size)
            index //= size
        return tuple(reversed(out))

    def index(self, coords: tuple[int, ...]) -> int:
        i = 0
        for c, size in zip(coords, self.shape, strict=True):
            i = i * size + c
        return i

    def assignment(self, index: int) -> dict[str, Value]:
        c = self.coords(index)
        return {n: self.values[k][c[k]] for k, n in enumerate(self.names)}

    def valid(self, index: int) -> bool:
        a = self.assignment(index)
        return all(c(a) for c in self.constraints)

    def labels(self, name: str) -> list[str]:
        return [label(v) for v in self.values[self.names.index(name)]]

    # identity --------------------------------------------------------------------------
    def resolved(self, index: int) -> StrategySpec:
        got = self._resolved.get(index)
        if got is None:
            body = substitute(self._body, self.assignment(index))
            got = parse({**body, "params": {}, "constraints": []})
            if len(self._resolved) > 4096:
                self._resolved.clear()
            self._resolved[index] = got
        return got

    def effective(self, index: int) -> str:
        """What the backtest depends on; equal for identical tests (another ATR multiplier under
        the reference-level stop, say), which then run once."""
        r = self.resolved(index).model_dump(
            mode="json", exclude={"id", "name", "description", "version"}
        )
        stop = r["exits"]["stop"]
        if stop["kind"] == "ref":
            stop["mult"] = 0.0
        return canonical(r)

    def signal_key(self, index: int) -> str:
        """Everything the entries depend on (configurations differing only in exits share it)."""
        r = self.resolved(index)
        return canonical(
            [r.timeframe, r.sides, r.model_dump(mode="json", include={"features", "entry"})]
        )

    def timeframe(self, index: int) -> str:
        return self.resolved(index).timeframe

    def describe(self, index: int) -> str:
        a = self.assignment(index)
        return " · ".join(f"{n} {label(v)}" for n, v in a.items()) or self.spec.name

    # neighbours ------------------------------------------------------------------------
    def neighbours(self, index: int, effective: Callable[[int], str] | None = None) -> list[int]:
        """Valid configurations one step away along one parameter, other than identical tests."""
        eff = effective or self.effective
        c = self.coords(index)
        me = eff(index)
        out: list[int] = []
        for k, size in enumerate(self.shape):
            for d in (-1, 1):
                v = c[k] + d
                if 0 <= v < size:
                    j = self.index((*c[:k], v, *c[k + 1 :]))
                    if self.valid(j) and eff(j) != me:
                        out.append(j)
        return out

    def all_valid(self) -> Iterator[int]:
        for i in range(self.total):
            if self.valid(i):
                yield i


@lru_cache(maxsize=8)
def space_of(spec_json: str) -> ParamSpace:
    """A space per spec (workers parse the same spec for every chunk)."""
    return ParamSpace(parse(json.loads(spec_json)))
