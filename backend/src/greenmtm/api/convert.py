"""Domain results (indices into a series) to API models (times)."""

from __future__ import annotations

from typing import Any

from greenmtm.analysis.confirmation import Record
from greenmtm.analysis.engine import Analysis, Occurrence
from greenmtm.analysis.types import Point
from greenmtm.analysis.verify import Result, Verification
from greenmtm.api.schemas import (
    CheckOut,
    CoverageOut,
    FollowOut,
    FvgOut,
    LineOut,
    OccurrenceOut,
    OrderBlockOut,
    OutcomeOut,
    PointOut,
    RecordOut,
    StructureOut,
    VerificationOut,
    ZoneOut,
)
from greenmtm.common.series import Series
from greenmtm.marketdata.history import Coverage


def _t(s: Series, i: int | None) -> int | None:
    return None if i is None else int(s.open_time[i])


def _point(s: Series, p: Point) -> PointOut:
    return PointOut(time=int(s.open_time[p.index]), price=p.price, label=p.label)


def record(r: Record) -> RecordOut:
    return RecordOut(n=r.n, wins=r.wins, low=r.low, high=r.high, break_even=r.break_even)


def verification(v: Verification) -> VerificationOut:
    return VerificationOut(
        patterns=record(v.patterns),
        by_pattern={k: record(r) for k, r in v.by_pattern.items()},
        by_score=[record(r) for r in v.by_score],
        first=record(v.first),
        double=record(v.double),
        baseline_long=record(v.baseline_long),
        baseline_short=record(v.baseline_short),
        candles=v.candles,
        open=v.open,
        horizon=v.horizon,
        move_atr=v.move_atr,
        break_even=v.break_even,
    )


def occurrence(s: Series, o: Occurrence, result: Result | None = None) -> OccurrenceOut:
    h = o.hit
    f = o.follow
    return OccurrenceOut(
        pattern=h.pattern,
        direction=h.direction,
        location=o.location,
        time=int(s.open_time[h.index]),
        start_time=int(s.open_time[h.start]),
        close=float(s.close[h.index]),
        extreme=h.extreme,
        points=[_point(s, p) for p in h.points],
        lines=[LineOut(a=_point(s, ln.a), b=_point(s, ln.b), label=ln.label) for ln in h.lines],
        score=o.checklist.score,
        checks=[
            CheckOut.model_validate(
                {"id": c.id, "label": c.label, "passed": c.passed, "detail": c.detail}
            )
            for c in o.checklist.checks
        ],
        follow=FollowOut(
            status=f.status,
            level=f.level,
            time=_t(s, f.index),
            close=f.close,
            volume_x=f.volume_x,
            first=f.first,
            double=f.double,
        ),
        result=OutcomeOut(
            outcome=result.outcome if result else None, bars=result.bars if result else 0
        ),
        formation_volume=o.formation_volume,
    )


def levels(a: Analysis) -> dict[str, Any]:
    s = a.level_series
    lv = a.levels
    return {
        "zones": [
            ZoneOut(
                kind=z.kind,
                low=z.low,
                high=z.high,
                start_time=int(s.open_time[z.start]),
                formed_time=int(s.open_time[z.formed]),
                end_time=_t(s, z.end),
                tests=z.tests,
                held=z.held,
                departure_atr=z.departure_atr,
            )
            for z in lv.zones
        ],
        "order_blocks": [
            OrderBlockOut(
                kind=b.kind,
                low=b.low,
                high=b.high,
                time=int(s.open_time[b.index]),
                formed_time=int(s.open_time[b.formed]),
                end_time=_t(s, b.end),
                mitigated_time=_t(s, b.mitigated),
                broke=b.broke,
            )
            for b in lv.order_blocks
        ],
        "fvgs": [
            FvgOut(
                kind=g.kind,
                low=g.low,
                high=g.high,
                time=int(s.open_time[g.index]),
                formed_time=int(s.open_time[g.formed]),
                filled_time=_t(s, g.filled),
            )
            for g in lv.fvgs
        ],
        "structure": [
            StructureOut(
                kind=b.kind,
                direction=b.direction,
                level=b.level,
                swing_time=int(s.open_time[b.swing_index]),
                time=int(s.open_time[b.index]),
            )
            for b in lv.structure
        ],
    }


def coverage(c: Coverage) -> CoverageOut:
    return CoverageOut(
        first=c.first,
        last=c.last,
        count=c.count,
        expected_last=c.expected_last,
        behind=c.behind,
        gaps=c.gaps,
        rest_ok=c.rest_ok,
    )
