"""A Strategy Lab experiment: a strategy spec, the account, the coins, a fixed data window and how
the parameter space is searched. Same spec + same data = same numbers."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from typing import Any, Literal

from greenmtm.common.universe import RESEARCH_UNIVERSE, is_canonical
from greenmtm.optimize.backtest import Dataset
from greenmtm.optimize.data import OPT_TF_MS, OptData
from greenmtm.optimize.experiment import MAX_DAYS, MAX_SYMBOLS
from greenmtm.optimize.metrics import DAY_MS, REGIME_DAYS, Window
from greenmtm.optimize.portfolio import Account
from greenmtm.optimize.space import OptTimeframe
from greenmtm.strategy.features import REGISTRY, args_of, feature_lengths, operand_ok, tf_ms
from greenmtm.strategy.rules import operands
from greenmtm.strategy.spec import (
    LEVEL,
    PRICES,
    STOP_KINDS,
    Compare,
    Condition,
    ParamSpace,
    SpecError,
    StrategySpec,
    space_of,
)

#: Bump when the rule compiler, the simulation or a metric changes meaning.
ENGINE_VERSION = "lab-1"
MAX_RANDOM = 50_000
WARMUP_X = 3


@dataclass(frozen=True, slots=True)
class Search:
    """``grid``: every distinct configuration. ``random``: ``samples`` of them (seeded). A random
    search tests fewer configurations; it does not lower the bar for the best one, which is set
    by every configuration tested on this question (the ledger)."""

    method: Literal["grid", "random"] = "grid"
    samples: int = 500
    seed: int = 7

    def to_json(self) -> dict[str, Any]:
        return {"method": self.method, "samples": self.samples, "seed": self.seed}


@dataclass(frozen=True, slots=True)
class Experiment:
    spec: StrategySpec
    account: Account
    symbols: tuple[str, ...] = RESEARCH_UNIVERSE
    since: int = 0
    until: int = 0
    is_fraction: float = 0.7
    search: Search = field(default_factory=Search)
    #: The research question this run's trials count towards (default: the spec's id).
    question: str = ""
    engine: str = ENGINE_VERSION

    def __post_init__(self) -> None:
        if not self.symbols or len(self.symbols) > MAX_SYMBOLS:
            raise SpecError(f"pick 1 to {MAX_SYMBOLS} coins")
        if any(not is_canonical(s) for s in self.symbols):
            raise SpecError("coins are BASE-QUOTE, e.g. BTC-USDT")
        if not self.since < self.until:
            raise SpecError("the window must end after it starts")
        if (self.until - self.since) / DAY_MS > MAX_DAYS:
            raise SpecError(f"at most {MAX_DAYS} days")
        if not 0.3 <= self.is_fraction <= 0.9:
            raise SpecError("in-sample share: 30% to 90%")
        if self.search.method not in ("grid", "random"):
            raise SpecError("search: grid or random")
        if self.search.method == "random" and not 1 <= self.search.samples <= MAX_RANDOM:
            raise SpecError(f"random search: 1 to {MAX_RANDOM:,} samples")
        check(self.space)

    @property
    def space(self) -> ParamSpace:
        # Parameter order defines the grid's index: never sort these keys.
        return space_of(json.dumps(self.spec.model_dump(mode="json"), separators=(",", ":")))

    @property
    def topic(self) -> str:
        return self.question or self.spec.id

    @property
    def window(self) -> Window:
        split = self.since + int((self.until - self.since) * self.is_fraction)
        return Window(self.since, split, self.until)

    def timeframes(self) -> tuple[OptTimeframe, ...]:
        sp = self.space
        tf = self.spec.timeframe
        if tf.startswith("$"):
            vals = sp.values[sp.names.index(tf[1:])]
            return tuple(str(v) for v in vals)  # type: ignore[misc]
        return (tf,)  # type: ignore[return-value]

    def warmup(self, tf: OptTimeframe) -> int:
        """Candles before the window: the longest lookback settles, the regime is known."""
        longest = 1.0
        htf = 1
        for f in self.spec.features.values():
            longest = max([longest, *feature_lengths(f)])
            if f.on and f.on in OPT_TF_MS:
                htf = max(htf, OPT_TF_MS[f.on] // OPT_TF_MS[tf])  # type: ignore[index]
        for p in self.spec.params.values():
            for v in p.expand():
                nums = v if isinstance(v, list) else [v]
                longest = max([longest, *(float(x) for x in nums if isinstance(x, (int, float)))])
        regime = REGIME_DAYS * DAY_MS // OPT_TF_MS[tf] + 1
        return int(max(WARMUP_X * min(longest, 1000) * htf, regime, 50))

    def to_json(self) -> dict[str, Any]:
        return {
            "spec": self.spec.model_dump(mode="json"),
            "account": self.account.to_json(),
            "symbols": list(self.symbols),
            "since": self.since,
            "until": self.until,
            "is_fraction": self.is_fraction,
            "search": self.search.to_json(),
            "question": self.question,
            "engine": self.engine,
        }

    @staticmethod
    def from_json(d: dict[str, Any]) -> Experiment:
        from greenmtm.strategy.spec import parse

        s = d.get("search") or {}
        return Experiment(
            spec=parse(d["spec"]),
            account=Account.from_json(d["account"]),
            symbols=tuple(d["symbols"]),
            since=int(d["since"]),
            until=int(d["until"]),
            is_fraction=float(d.get("is_fraction", 0.7)),
            search=Search(
                s.get("method", "grid"), int(s.get("samples", 500)), int(s.get("seed", 7))
            ),
            question=str(d.get("question", "")),
            engine=str(d.get("engine", ENGINE_VERSION)),
        )


# -- checks -----------------------------------------------------------------------------------


def check(space: ParamSpace) -> None:
    """Check the spec as written, then every value of every parameter once (resolved with the
    first value of the others), so a bad value fails before anything runs."""
    spec = space.spec
    for name in spec.features:
        if name in PRICES or name == LEVEL or not name.isidentifier():
            raise SpecError(f"feature name {name!r}: pick another (not a price field)")
    if not any(space.valid(i) for i in _sample(space)) and next(space.all_valid(), None) is None:
        raise SpecError("no combination passes the constraints")
    for i in _sample(space):
        if space.valid(i):
            check_resolved(space.resolved(i))


def _sample(space: ParamSpace) -> list[int]:
    out = {0}
    for k, size in enumerate(space.shape):
        for v in range(size):
            c = [0] * len(space.shape)
            c[k] = v
            out.add(space.index(tuple(c)))
    return sorted(out)


def check_resolved(r: StrategySpec) -> None:
    base = tf_ms(r.timeframe)
    for name, f in r.features.items():
        a = args_of(f)
        t = REGISTRY[f.type]
        for k, arg in t.args.items():
            if arg.kind == "feature" and a[k] not in r.features:
                raise SpecError(f"{name}.{k}: no feature named {a[k]!r}")
        if f.on is not None:
            ms = tf_ms(f.on)
            if ms <= base or ms % base:
                raise SpecError(f"{name}: 'on: {f.on}' must be a whole multiple of {r.timeframe}")
    _acyclic(r)
    e = r.entry
    for c, where, level_ok in (
        (e.trigger, "entry.trigger", False),
        (e.confirm, "entry.confirm", True),
        (e.cancel, "entry.cancel", True),
        (r.exits.exit_when, "exits.exit_when", False),
    ):
        if c is not None:
            _operands(c, r, where, level_ok)
    if isinstance(e.window, str) or not 0 <= e.window <= 50:
        raise SpecError("entry.window: 0 to 50 candles")
    if e.level == "cross":
        if not isinstance(e.trigger, Compare) or not e.trigger.op.startswith("crosses"):
            raise SpecError("level 'cross' needs a crosses_above / crosses_below trigger")
    elif e.level is not None and not _operand_ok(e.level, r):
        raise SpecError(f"entry.level: {e.level!r} is not a price field or feature")
    st = r.exits.stop
    if st.kind not in STOP_KINDS:
        raise SpecError(f"stop: one of {', '.join(STOP_KINDS)}")
    if isinstance(st.mult, str) or not 0.1 <= st.mult <= 20:
        raise SpecError("stop multiplier: 0.1 to 20")
    if st.atr not in r.features or r.features[st.atr].type != "atr":
        raise SpecError(f"stop.atr: {st.atr!r} must name an ATR feature")
    if st.kind == "ref" and e.level is None:
        raise SpecError("the 'ref' stop needs an entry level")
    t = r.exits.target_r
    if t is not None and (isinstance(t, str) or not 0.2 <= t <= 20):
        raise SpecError("target: 0.2 to 20 R (or none)")
    tb = r.exits.time_bars
    if tb is not None and (isinstance(tb, str) or not 1 <= tb <= 10_000):
        raise SpecError("time stop: 1 to 10,000 candles (or none)")


def _operand_ok(o: float | str, r: StrategySpec) -> bool:
    return not isinstance(o, str) or operand_ok(o, r.features)


def _operands(c: Condition, r: StrategySpec, where: str, level_ok: bool) -> None:
    for o in operands(c):
        if o == LEVEL:
            if not level_ok:
                raise SpecError(f"{where}: 'level' only works in entry.confirm / entry.cancel")
            if r.entry.level is None:
                raise SpecError(f"{where} uses 'level' but the entry sets none")
            continue
        if isinstance(o, str) and o.startswith("$"):
            raise SpecError(f"{where}: unresolved parameter {o}")
        if not _operand_ok(o, r):
            raise SpecError(f"{where}: {o!r} is neither a price field nor a feature")


def _acyclic(r: StrategySpec) -> None:
    state: dict[str, int] = {}

    def visit(name: str) -> None:
        if state.get(name) == 1:
            raise SpecError(f"feature {name!r} depends on itself")
        if state.get(name) == 2:
            return
        state[name] = 1
        f = r.features[name]
        a = args_of(f)
        for k, arg in REGISTRY[f.type].args.items():
            if arg.kind == "feature":
                visit(str(a[k]))
        state[name] = 2

    for n in r.features:
        visit(n)


# -- the plan ---------------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Plan:
    """What runs: one representative per distinct test, and which grid cells share its result."""

    members: dict[int, list[int]]  # representative -> every valid index with the same test
    valid: int

    @property
    def reps(self) -> list[int]:
        return list(self.members)


def plan(exp: Experiment) -> Plan:
    import numpy as np

    sp = exp.space
    by: dict[str, list[int]] = {}
    valid = 0
    for i in sp.all_valid():
        valid += 1
        by.setdefault(sp.effective(i), []).append(i)
    members = {m[0]: m for m in by.values()}
    if exp.search.method == "random" and exp.search.samples < len(members):
        reps = sorted(members)
        rng = np.random.default_rng(exp.search.seed)
        pick = sorted(int(x) for x in rng.choice(len(reps), exp.search.samples, replace=False))
        members = {reps[k]: members[reps[k]] for k in pick}
    return Plan(members, valid)


def expected_trials(exp: Experiment) -> int:
    return len(plan(exp).members)


def load(data: OptData, exp: Experiment, tf: OptTimeframe) -> Dataset:
    w = exp.window
    parts = []
    for sym in exp.symbols:
        s = data.candles(sym, tf, w.since, w.until, exp.warmup(tf))
        f = data.funding(sym, w.since, w.until)
        parts.append((sym, s, f))
    return Dataset.build(tf, w, parts)


def days_in(exp: Experiment) -> int:
    return max(0, math.floor((exp.until - exp.since) / DAY_MS))
