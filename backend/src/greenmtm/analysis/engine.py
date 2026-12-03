"""``analyze``: the ONE entry point for pattern analysis.

Detects every pattern on a series, places it against zones and order blocks, and scores the
context it formed in with the setup checklist (``checklist.py``). The chart API and the scanner
both call it, so a pattern shows the same checks wherever it appears.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from greenmtm.analysis.candlesticks import detect_candlesticks
from greenmtm.analysis.chart_patterns import detect_chart_patterns
from greenmtm.analysis.checklist import Checklist, checker, formation_volume
from greenmtm.analysis.confirmation import COMPOSITE_SESSIONS, ModelResult
from greenmtm.analysis.confirmation import run as run_model
from greenmtm.analysis.follow_through import FollowThrough, follow_through
from greenmtm.analysis.indicators import atr
from greenmtm.analysis.location import locate
from greenmtm.analysis.orderflow import (
    BigTrade,
    Signal,
    Stack,
    big_trades,
    cell_floors,
    detect,
    failed_auctions,
)
from greenmtm.analysis.orderflow import Params as FlowParams
from greenmtm.analysis.profile import Profile, SessionInfo, composite, naked_pocs, session_infos
from greenmtm.analysis.smc import detect_fvgs, detect_structure
from greenmtm.analysis.sweeps import detect_sweeps
from greenmtm.analysis.trendlines import detect_trendline_patterns
from greenmtm.analysis.types import Levels, Location, PatternHit
from greenmtm.analysis.verify import Item, Verification, verify
from greenmtm.analysis.zones import detect_zones
from greenmtm.common.series import FloatArray, Series, mirror
from greenmtm.orderflow.footprint import Footprint
from greenmtm.orderflow.ticks import DayData


@dataclass(frozen=True, slots=True)
class Occurrence:
    hit: PatternHit
    location: Location
    #: The setup checklist at confirmation (checklist.py): six yes/no facts, score 0-6.
    checklist: Checklist
    #: The double confirmation's second step (follow_through.py).
    follow: FollowThrough
    #: Volume trend while the pattern formed (flags, triangles, wedges); not a check.
    formation_volume: Literal["falling", "rising"] | None = None


@dataclass(frozen=True, slots=True)
class Analysis:
    series: Series
    #: Candles the levels were found on (the pattern series itself, or a higher timeframe).
    level_series: Series
    occurrences: list[Occurrence]
    levels: Levels
    #: What happened after each occurrence, against every candle (verify.py).
    verification: Verification


def detect_patterns(s: Series) -> list[PatternHit]:
    a = atr(s)
    hits = [
        *detect_chart_patterns(s, a),
        *detect_trendline_patterns(s, a),
        *detect_candlesticks(s, a),
        *detect_sweeps(s, a),
    ]
    return sorted(hits, key=lambda h: (h.index, h.pattern))


def detect_levels(s: Series) -> Levels:
    a = atr(s)
    structure, blocks = detect_structure(s)
    return Levels(
        zones=detect_zones(s, a), order_blocks=blocks, fvgs=detect_fvgs(s, a), structure=structure
    )


def analyze(
    s: Series,
    level_series: Series | None = None,
    levels: Levels | None = None,
    hits: list[PatternHit] | None = None,
) -> Analysis:
    """Detect, place and check every pattern on ``s``.

    ``level_series`` gives zones/order blocks from another (equal or higher) timeframe;
    ``levels`` and ``hits`` may be passed when already computed.
    """
    lv_series = level_series if level_series is not None else s
    lv = levels if levels is not None else detect_levels(lv_series)
    a = atr(s)
    found = hits if hits is not None else detect_patterns(s)
    mirrored = mirror(s) if any(h.direction == "short" for h in found) else None
    check = checker(s, mirrored)
    occurrences: list[Occurrence] = []
    for hit in found:
        location = locate(hit, s, float(a[hit.index]), lv_series, lv.zones, lv.order_blocks)
        checklist = check(hit, location)
        occurrences.append(
            Occurrence(
                hit,
                location,
                checklist,
                follow_through(s, hit, checklist.score),
                formation_volume(s, hit),
            )
        )
    items = [
        Item(
            index=o.hit.index,
            long=o.hit.direction == "long",
            key=f"{o.hit.pattern}|{o.hit.direction}",
            score=o.checklist.score,
            first=o.follow.first,
            double_at=o.follow.index if o.follow.double else None,
        )
        for o in occurrences
    ]
    return Analysis(s, lv_series, occurrences, lv, verify(s, items))


# ------------------------------------------------------------------ order flow (M10)


@dataclass(frozen=True, slots=True)
class OrderflowAnalysis:
    fp: Footprint
    sessions: list[SessionInfo]
    composite: Profile | None
    #: (price, session start) of POCs no later bar traded through.
    naked: list[tuple[float, int]]
    signals: list[Signal]
    stacks: list[Stack]
    big_trades: list[BigTrade]
    model: ModelResult
    #: Imbalance volume floor per bar (the trailing 70th percentile of cell sizes).
    floors: FloatArray


def analyze_orderflow(
    fp: Footprint, days: list[DayData], params: FlowParams | None = None, intensity: float = 99.9
) -> OrderflowAnalysis:
    """The ONE entry point for order-flow rules: profiles and state, footprint detectors,
    failed auctions, big trades and the confirmation model, all on the same footprint."""
    params = params or FlowParams()
    infos = session_infos(fp)
    signals, stacks = detect(fp, params)
    signals = sorted(
        [*signals, *failed_auctions(fp, infos)], key=lambda s: (s.known, s.bar, s.kind)
    )
    end = fp.bars[-1].end if fp.bars else 0
    return OrderflowAnalysis(
        fp=fp,
        sessions=infos,
        composite=composite(fp, infos, len(infos), COMPOSITE_SESSIONS),
        naked=naked_pocs(fp, infos, end),
        signals=signals,
        stacks=stacks,
        big_trades=big_trades(fp, days, intensity),
        model=run_model(fp, infos, signals, stacks),
        floors=cell_floors(fp),
    )
