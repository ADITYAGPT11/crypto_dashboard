"""The order-flow confirmation model (poxisFX): four checks in a fixed order at a real level.

For every bar that touches a context level (coming from above = a long test of support, from
below = a short test of resistance):

1. **Context:** the level is volume-based (yesterday's POC / VAH / VAL, composite POC, HVN, LVN,
   naked POC, initial balance, an unbroken stacked-imbalance zone) and the auction state allows
   the direction (balance: fade either edge; imbalance: only with it).
2. **Arrival:** slow, not forced. Fails when price came in faster than ``FAST_ATR`` ATR per bar
   over the last ``ARRIVAL_BARS`` bars, on heavy volume, or with stacked imbalances pushing into
   the level.
3. **Reaction:** within ``REACTION_BARS`` bars someone defends it: absorption, exhaustion,
   trapped traders, a delta divergence near the level, or a delta shift (two bars in a row with
   delta the trade's way while price holds the level). A bounce alone does not count.
4. **Invalidation:** a stop beyond the level (``STOP_ATR`` ATR past the reaction's extreme), no
   further than ``MAX_RISK_ATR`` ATR from the entry (the reaction bar's close).

Any failure ends it. The record measures what followed fully confirmed setups: did price reach
+1R before the stop (both in one bar counts as a loss), against the same rule on every touch
(the baseline). An observation of the past with its uncertainty, never a forecast.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from greenmtm.analysis.orderflow import Direction, Signal, Stack, atr, trailing_median
from greenmtm.analysis.profile import SessionInfo, accepted_beyond, composite
from greenmtm.orderflow.footprint import Footprint

ARRIVAL_BARS = 6
FAST_ATR = 0.6
HEAVY = 1.5
REACTION_BARS = 3
NEAR_ATR = 0.5
STOP_ATR = 0.25
MAX_RISK_ATR = 1.5
OUTCOME_BARS = 48
COMPOSITE_SESSIONS = 10

LevelKind = Literal[
    "prevPOC", "prevVAH", "prevVAL", "compositePOC", "HVN", "LVN", "nakedPOC", "IBH", "IBL", "stack"
]
LEVEL_LABEL: dict[str, str] = {
    "prevPOC": "yesterday's POC",
    "prevVAH": "yesterday's value area high",
    "prevVAL": "yesterday's value area low",
    "compositePOC": "composite POC",
    "HVN": "high volume node",
    "LVN": "low volume node edge",
    "nakedPOC": "naked POC",
    "IBH": "initial balance high",
    "IBL": "initial balance low",
    "stack": "stacked imbalance zone",
}
Outcome = Literal["win", "loss", "open"]


@dataclass(frozen=True, slots=True)
class Level:
    kind: LevelKind
    price: float


@dataclass(frozen=True, slots=True)
class Check:
    id: Literal["context", "arrival", "reaction", "invalidation"]
    passed: bool
    detail: str


@dataclass(frozen=True, slots=True)
class Confirmation:
    #: The touching bar, and the bar at whose close the model's answer is known.
    bar: int
    known: int
    direction: Direction
    level: Level
    checks: list[Check]
    entry: float | None = None
    stop: float | None = None
    outcome: Outcome | None = None
    #: The reaction window has not finished yet (live edge): the answer may still change.
    waiting: bool = False

    @property
    def score(self) -> int:
        n = 0
        for c in self.checks:
            if not c.passed:
                break
            n += 1
        return n

    @property
    def confirmed(self) -> bool:
        return self.score == 4


@dataclass(frozen=True, slots=True)
class Record:
    n: int
    wins: int
    low: float
    high: float
    break_even: float = 0.5


@dataclass(frozen=True, slots=True)
class ModelResult:
    items: list[Confirmation]
    confirmed: Record
    baseline: Record
    by_level: dict[str, Record] = field(default_factory=dict[str, Record])


def wilson(wins: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    p = wins / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def record(outcomes: Sequence[Outcome | None]) -> Record:
    done = [o for o in outcomes if o in ("win", "loss")]
    w = sum(1 for o in done if o == "win")
    lo, hi = wilson(w, len(done))
    return Record(len(done), w, lo, hi)


def session_levels(
    fp: Footprint, infos: list[SessionInfo], k: int, touched_before: int
) -> list[Level]:
    """The volume-based levels known when session ``k`` trades (nothing from later)."""
    out: list[Level] = []
    if k >= 1 and infos[k - 1].profile.complete:
        p = infos[k - 1].profile
        out += [Level("prevPOC", p.poc), Level("prevVAH", p.vah), Level("prevVAL", p.val)]
    comp = composite(fp, infos, k, COMPOSITE_SESSIONS)
    if comp is not None:
        out.append(Level("compositePOC", comp.poc))
        out += [Level("HVN", x) for x in comp.hvn]
        out += [Level("LVN", x) for x in comp.lvn]
    for s in infos[: max(0, k - 1)]:
        p = s.profile
        if p.complete and not any(
            b.l <= p.poc <= b.h for b in fp.bars if p.end <= b.t < touched_before
        ):
            out.append(Level("nakedPOC", p.poc))
    return out


def _state_allows(state: str, d: Direction) -> tuple[bool, str]:
    if state == "balance":
        return True, "balanced auction: both edges can be faded"
    if state == "imbalanceUp":
        return d == "long", "imbalance up: only longs (buy pullbacks)"
    if state == "imbalanceDown":
        return d == "short", "imbalance down: only shorts (sell rallies)"
    return False, "state unknown (no previous session)"


def run(
    fp: Footprint, infos: list[SessionInfo], signals: list[Signal], stacks: list[Stack]
) -> ModelResult:
    bars = fp.bars
    n = len(bars)
    if n == 0:
        return ModelResult([], record([]), record([]))
    a = atr(fp)
    vol = np.array([b.volume for b in bars])
    med = trailing_median(vol)
    by_known: dict[int, list[Signal]] = {}
    for s in signals:
        if s.kind not in ("stackedImbalance", "failedAuction"):
            by_known.setdefault(s.known, []).append(s)

    items: list[Confirmation] = []
    base: list[Outcome | None] = []
    by_level: dict[str, list[Outcome | None]] = {}
    starts = [s.profile.start for s in infos]

    cache: dict[int, list[Level]] = {}
    for i in range(1, n):
        b, pb = bars[i], bars[i - 1]
        if not math.isfinite(a[i]) or not math.isfinite(med[i]):
            continue
        k = next((j for j in range(len(starts) - 1, -1, -1) if starts[j] <= b.t), 0)
        if k not in cache:
            cache[k] = session_levels(fp, infos, k, starts[k])
        levels = list(cache[k])
        p_ib = infos[k].profile
        if p_ib.ib_high is not None and b.t >= p_ib.start + 3_600_000:
            levels += [Level("IBH", p_ib.ib_high), Level("IBL", p_ib.ib_low or p_ib.low)]
        for st in stacks:
            if st.bar < i - 1 and (st.broken is None or st.broken >= i):
                levels.append(Level("stack", st.high if st.direction == "long" else st.low))
        state = infos[k - 1].state if k >= 1 else "unknown"
        state_now = _developing(fp, infos, k, b.t)
        if state_now:
            state = state_now

        for lv in levels:
            lvl = lv.price
            if not (b.l <= lvl <= b.h):
                continue
            if pb.l > lvl:
                d: Direction = "long"
            elif pb.h < lvl:
                d = "short"
            else:
                continue
            items_c = _evaluate(fp, i, d, lv, state, a, vol, med, by_known, signals)
            items.append(items_c)
            if items_c.waiting:
                continue
            # Baseline: the same 1R rule on every touch (entry at the touch bar's close).
            stop = (b.l - STOP_ATR * a[i]) if d == "long" else (b.h + STOP_ATR * a[i])
            base.append(_outcome(fp, i, d, b.c, stop))
            if items_c.confirmed:
                by_level.setdefault(lv.kind, []).append(items_c.outcome)
    conf: list[Outcome | None] = [c.outcome for c in items if c.confirmed]
    return ModelResult(
        items=items,
        confirmed=record(conf),
        baseline=record(base),
        by_level={k: record(v) for k, v in by_level.items()},
    )


def _developing(fp: Footprint, infos: list[SessionInfo], k: int, t: int) -> str | None:
    """Imbalance when price was accepted beyond yesterday's value earlier in this session
    (bars that closed by ``t`` only); None leaves yesterday's state in place."""
    if k < 1 or not infos[k - 1].profile.complete:
        return None
    prev, start = infos[k - 1].profile, infos[k].profile.start
    if accepted_beyond(fp.bars, prev.vah, True, start, t):
        return "imbalanceUp"
    if accepted_beyond(fp.bars, prev.val, False, start, t):
        return "imbalanceDown"
    return None


def _outcome(fp: Footprint, k: int, d: Direction, entry: float, stop: float) -> Outcome:
    risk = abs(entry - stop)
    if risk <= 0:
        return "open"
    target = entry + risk if d == "long" else entry - risk
    for j in range(k + 1, min(len(fp.bars), k + 1 + OUTCOME_BARS)):
        x = fp.bars[j]
        hit_stop = x.l <= stop if d == "long" else x.h >= stop
        hit_tgt = x.h >= target if d == "long" else x.l <= target
        if hit_stop:
            return "loss"
        if hit_tgt:
            return "win"
    return "open"


def _evaluate(
    fp: Footprint,
    i: int,
    d: Direction,
    lv: Level,
    state: str,
    a: np.ndarray,
    vol: np.ndarray,
    med: np.ndarray,
    by_known: dict[int, list[Signal]],
    signals: list[Signal],
) -> Confirmation:
    bars = fp.bars
    lvl = lv.price
    label = LEVEL_LABEL[lv.kind]
    checks: list[Check] = []
    # 1 Context.
    ok, why = _state_allows(state, d)
    checks.append(Check("context", ok, f"{label} at {lvl:,.6g}; {why}"))
    # 2 Arrival.
    j0 = max(0, i - ARRIVAL_BARS)
    dist = (bars[j0].c - lvl) if d == "long" else (lvl - bars[j0].c)
    speed = dist / max(i - j0, 1) / a[i]
    heavy = float(np.mean(vol[max(0, i - 3) : i])) / med[i] if med[i] > 0 else 0.0
    against = [
        s
        for s in signals
        if s.kind == "stackedImbalance"
        and i - 3 <= s.bar <= i
        and s.direction == ("short" if d == "long" else "long")
    ]
    fast = speed > FAST_ATR or heavy > HEAVY or bool(against)
    why2 = f"{speed:.2f} ATR per bar over {i - j0} bars, volume {heavy:.1f}x normal" + (
        f", {len(against)} stacked imbalance(s) pushing into it" if against else ""
    )
    checks.append(
        Check("arrival", not fast, ("fast, forced arrival: " if fast else "slow arrival: ") + why2)
    )
    # 3 Reaction.
    react: Signal | None = None
    k_end = min(len(bars) - 1, i + REACTION_BARS)
    for k in range(i, k_end + 1):
        for s in by_known.get(k, []):
            if s.direction == d and abs(s.price - lvl) <= NEAR_ATR * a[i]:
                react = s
                break
        if react:
            break
    shift_k: int | None = None
    if react is None:
        for k in range(i + 1, k_end + 1):
            hold = (
                bars[k].l >= lvl - NEAR_ATR * a[i]
                if d == "long"
                else bars[k].h <= lvl + NEAR_ATR * a[i]
            )
            same = all(
                (bars[x].delta > 0) if d == "long" else (bars[x].delta < 0) for x in (k - 1, k)
            )
            if hold and same and k - 1 >= i:
                shift_k = k
                break
    if react is not None:
        k = react.known
        checks.append(Check("reaction", True, f"{react.kind} at the level: {react.detail}"))
    elif shift_k is not None:
        k = shift_k
        checks.append(
            Check(
                "reaction",
                True,
                "delta shift: two bars of delta the trade's way while the level held",
            )
        )
    elif i + REACTION_BARS > len(bars) - 1:
        # The window is still open: say so instead of failing early (no look-ahead either way).
        left = i + REACTION_BARS - (len(bars) - 1)
        checks.append(Check("reaction", False, f"waiting: {left} more bar(s) to see a defence"))
        return Confirmation(i, len(bars) - 1, d, lv, checks, waiting=True)
    else:
        k = k_end
        checks.append(
            Check(
                "reaction",
                False,
                f"no absorption, exhaustion or delta shift within {REACTION_BARS} bars",
            )
        )
    # 4 Invalidation.
    entry = bars[k].c
    ext = min(x.l for x in bars[i : k + 1]) if d == "long" else max(x.h for x in bars[i : k + 1])
    stop = ext - STOP_ATR * a[k] if d == "long" else ext + STOP_ATR * a[k]
    risk = (entry - stop) if d == "long" else (stop - entry)
    ok4 = 0 < risk <= MAX_RISK_ATR * a[k]
    checks.append(
        Check("invalidation", ok4,
              f"stop {stop:,.6g} beyond the level, risk {risk / a[k]:.2f} ATR"
              + ("" if ok4 else f" (limit {MAX_RISK_ATR} ATR)"))
    )  # fmt: skip
    c = Confirmation(i, k, d, lv, checks)
    if c.confirmed:
        return Confirmation(i, k, d, lv, checks, entry, stop, _outcome(fp, k, d, entry, stop))
    return c
