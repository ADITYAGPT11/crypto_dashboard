"""Volume profiles and the auction state (M10, poxisFX's context layer).

Session = one UTC day (crypto trades 24/7). For each session: POC, value area (70%, built out
from the POC one row at a time, the larger neighbour first), high and low volume nodes (a row
with more / less volume than every row within ``sensitivity`` rows, as ATAS's Peaks & Valleys),
initial balance (first hour) and TPO single prints (30-minute brackets).

Composite = the last N completed sessions together. Naked POC = a completed session's POC that
no later bar has traded through.

State (balance vs imbalance), per session against the one before: value areas overlapping
by half or more and the POC moving less than half a value area ⇒ balance; otherwise imbalance
toward the POC's move. Inside the current session, price accepted beyond yesterday's value
(time and volume, not distance) also makes it imbalance.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from greenmtm.orderflow.footprint import Footprint, FpBar

DAY_MS = 86_400_000
VALUE_AREA = 0.70
NODE_SENSITIVITY = 10
IB_MS = 3_600_000
TPO_MS = 1_800_000
#: Single-print runs shorter than this many rows are ignored (noise).
SINGLES_MIN_ROWS = 3
#: Acceptance beyond a value edge: this long and this share of the volume since crossing.
ACCEPT_MS = 1_800_000
ACCEPT_SHARE = 0.2

F64 = NDArray[np.float64]
I64 = NDArray[np.int64]

State = Literal["balance", "imbalanceUp", "imbalanceDown", "unknown"]


@dataclass(frozen=True, slots=True)
class Profile:
    start: int
    end: int
    rows: I64
    vol: F64
    poc: float
    vah: float
    val: float
    high: float
    low: float
    hvn: list[float] = field(default_factory=list[float])
    lvn: list[float] = field(default_factory=list[float])
    ib_high: float | None = None
    ib_low: float | None = None
    singles: list[tuple[float, float]] = field(default_factory=list[tuple[float, float]])
    complete: bool = True

    @property
    def width(self) -> float:
        return max(self.vah - self.val, 1e-12)


def profile_of(
    bars: list[FpBar], step: float, start: int, end: int, complete: bool
) -> Profile | None:
    """Profile of ``bars`` (all inside ``[start, end)``)."""
    if not bars:
        return None
    rows = np.concatenate([b.rows for b in bars])
    vol = np.concatenate([b.bid + b.ask for b in bars])
    u, inv = np.unique(rows, return_inverse=True)
    v = np.bincount(inv, weights=vol, minlength=len(u))
    # Dense rows between low and high (empty rows count: they are the gaps).
    dense = np.arange(int(u[0]), int(u[-1]) + 1, dtype=np.int64)
    dv = np.zeros(len(dense))
    dv[u - u[0]] = v
    p, lo, hi = value_area(dv)
    hvn, lvn = nodes(dv)
    ib = [b for b in bars if b.t < start + IB_MS]
    ib_done = bool(ib) and (bars[-1].end >= start + IB_MS)
    return Profile(
        start=start,
        end=end,
        rows=dense,
        vol=dv,
        poc=(dense[p] + 0.5) * step,
        vah=(dense[hi] + 1) * step,
        val=dense[lo] * step,
        high=max(b.h for b in bars),
        low=min(b.l for b in bars),
        hvn=[(dense[i] + 0.5) * step for i in hvn],
        lvn=[(dense[i] + 0.5) * step for i in lvn],
        ib_high=max(b.h for b in ib) if ib_done else None,
        ib_low=min(b.l for b in ib) if ib_done else None,
        singles=single_prints(bars, step, start),
        complete=complete,
    )


def value_area(v: F64, pct: float = VALUE_AREA) -> tuple[int, int, int]:
    """(POC, low, high) row positions of the value area."""
    p = int(np.argmax(v))
    lo = hi = p
    total = float(v.sum())
    acc = float(v[p])
    while acc < pct * total and (lo > 0 or hi < len(v) - 1):
        up = float(v[hi + 1]) if hi < len(v) - 1 else -1.0
        dn = float(v[lo - 1]) if lo > 0 else -1.0
        if up >= dn:
            hi += 1
            acc += up
        else:
            lo -= 1
            acc += dn
    return p, lo, hi


def nodes(v: F64, sensitivity: int = NODE_SENSITIVITY) -> tuple[list[int], list[int]]:
    """Peaks (HVN) and valleys (LVN): strictly above / below every row within ``sensitivity``
    rows (as ATAS's Peaks & Valleys; edges excluded)."""
    if len(v) < 2 * sensitivity + 1:
        return [], []
    s = v
    hvn: list[int] = []
    lvn: list[int] = []
    for i in range(sensitivity, len(s) - sensitivity):
        win = np.r_[s[i - sensitivity : i], s[i + 1 : i + sensitivity + 1]]
        if s[i] > win.max():
            hvn.append(i)
        elif s[i] < win.min():
            lvn.append(i)
    return hvn, lvn


def single_prints(bars: list[FpBar], step: float, start: int) -> list[tuple[float, float]]:
    """Price runs touched by exactly one 30-minute bracket (TPO single prints)."""
    counts: dict[int, set[int]] = {}
    for b in bars:
        k = (b.t - start) // TPO_MS
        for r in b.rows.tolist():
            counts.setdefault(r, set()).add(int(k))
    if not counts:
        return []
    rows = sorted(counts)
    out: list[tuple[float, float]] = []
    run: list[int] = []
    for r in [*rows, rows[-1] + 2]:
        single = r in counts and len(counts[r]) == 1
        if single and (not run or r == run[-1] + 1):
            run.append(r)
            continue
        if len(run) >= SINGLES_MIN_ROWS:
            out.append((run[0] * step, (run[-1] + 1) * step))
        run = [r] if single else []
    return out


def sessions(fp: Footprint) -> list[tuple[int, list[int]]]:
    """(session start, bar indices) per UTC day, ascending."""
    out: dict[int, list[int]] = {}
    for i, b in enumerate(fp.bars):
        out.setdefault(b.t - b.t % DAY_MS, []).append(i)
    return sorted(out.items())


@dataclass(frozen=True, slots=True)
class SessionInfo:
    profile: Profile
    #: The state at the session's close (completed) or now (current), and why.
    state: State
    reason: str


def classify(prev: Profile | None, cur: Profile) -> tuple[State, str]:
    if prev is None:
        return "unknown", "no previous session"
    ov = max(0.0, min(cur.vah, prev.vah) - max(cur.val, prev.val))
    overlap = ov / min(cur.width, prev.width)
    shift = (cur.poc - prev.poc) / prev.width
    if overlap >= 0.5 and abs(shift) <= 0.5:
        return "balance", f"value overlaps {overlap:.0%}, POC moved {shift:+.2f} value areas"
    state: State = "imbalanceUp" if shift > 0 else "imbalanceDown"
    return state, f"value overlaps {overlap:.0%}, POC moved {shift:+.2f} value areas"


def accepted_beyond(
    bars: list[FpBar], level: float, above: bool, since: int, now: int | None = None
) -> bool:
    """Price traded beyond ``level`` for ``ACCEPT_MS`` and built ``ACCEPT_SHARE`` of the volume
    there (acceptance, not a touch). ``since`` and ``now`` bound the bars looked at."""
    sel = [b for b in bars if b.t >= since and (now is None or b.end <= now)]
    if not sel:
        return False
    beyond = [b for b in sel if (b.l > level if above else b.h < level)]
    if not beyond:
        return False
    span = sum(b.end - b.t for b in beyond)
    share = sum(b.volume for b in beyond) / max(sum(b.volume for b in sel), 1e-12)
    return span >= ACCEPT_MS and share >= ACCEPT_SHARE


def session_infos(fp: Footprint) -> list[SessionInfo]:
    """Every session's profile and state; the last one may be incomplete (still trading)."""
    out: list[SessionInfo] = []
    ses = sessions(fp)
    for k, (start, idx) in enumerate(ses):
        bars = [fp.bars[i] for i in idx]
        complete = k < len(ses) - 1 or bars[-1].end >= start + DAY_MS
        prof = profile_of(bars, fp.step, start, start + DAY_MS, complete)
        if prof is None:
            continue
        prev = out[-1].profile if out else None
        if complete:
            state, why = classify(prev, prof)
        else:
            state, why = developing_state(prev, bars, start)
        out.append(SessionInfo(prof, state, why))
    return out


def developing_state(prev: Profile | None, bars: list[FpBar], start: int) -> tuple[State, str]:
    if prev is None:
        return "unknown", "no previous session"
    if accepted_beyond(bars, prev.vah, True, start):
        return "imbalanceUp", "accepted above yesterday's value area high"
    if accepted_beyond(bars, prev.val, False, start):
        return "imbalanceDown", "accepted below yesterday's value area low"
    return "balance", "trading inside yesterday's value, no acceptance beyond it"


def composite(fp: Footprint, infos: list[SessionInfo], upto: int, n: int = 10) -> Profile | None:
    """Composite of the ``n`` completed sessions before index ``upto`` in ``infos``."""
    done = [s.profile for s in infos[:upto] if s.profile.complete][-n:]
    if not done:
        return None
    bars = [b for b in fp.bars if done[0].start <= b.t < done[-1].end]
    return profile_of(bars, fp.step, done[0].start, done[-1].end, True)


def naked_pocs(fp: Footprint, infos: list[SessionInfo], before: int) -> list[tuple[float, int]]:
    """(POC, session start) of completed sessions no bar before ``before`` (ms) traded through."""
    out: list[tuple[float, int]] = []
    for s in infos:
        p = s.profile
        if not p.complete or p.end > before:
            continue
        hit = any(b.l <= p.poc <= b.h for b in fp.bars if p.end <= b.t and b.end <= before)
        if not hit:
            out.append((p.poc, p.start))
    return out
