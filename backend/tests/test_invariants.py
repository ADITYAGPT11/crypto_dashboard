"""Properties every detector must have, checked on random walks and real candles.

1. No look-ahead: a hit confirmed on candle i is found, identically, with only
   candles 0..i (the way the chart sees it when that candle closes).
2. Scale invariance: multiplying prices by 1000 finds the same hits (thresholds
   are in ATR, not dollars).
3. Determinism: running twice gives the same result.
4. Symmetry: every bearish chart pattern is the bullish rule on the mirrored series.
"""

from __future__ import annotations

from collections.abc import Callable

import pytest

from greenmtm.analysis.candlesticks import detect_candlesticks
from greenmtm.analysis.chart_patterns import BEARISH_TWIN as CHART_TWIN
from greenmtm.analysis.chart_patterns import detect_chart_patterns
from greenmtm.analysis.engine import detect_levels, detect_patterns
from greenmtm.analysis.smc import detect_fvgs, detect_structure
from greenmtm.analysis.sweeps import BEARISH_TWIN as SWEEP_TWIN
from greenmtm.analysis.sweeps import detect_sweeps
from greenmtm.analysis.trendlines import BEARISH_TWIN as LINE_TWIN
from greenmtm.analysis.trendlines import detect_trendline_patterns
from greenmtm.analysis.types import PatternHit
from greenmtm.analysis.zones import detect_zones
from greenmtm.common.series import Series, mirror

from .helpers import random_walk, real_eth_4h

Detector = Callable[[Series], list[PatternHit]]
DETECTORS: dict[str, Detector] = {
    "candlesticks": lambda s: detect_candlesticks(s),
    "chart": lambda s: detect_chart_patterns(s),
    "trendlines": lambda s: detect_trendline_patterns(s),
    "sweeps": lambda s: detect_sweeps(s),
}
SERIES = {f"walk{seed}": random_walk(seed) for seed in (1, 2, 3, 4)}
SERIES["eth4h"] = real_eth_4h().tail(900)


def key(h: PatternHit) -> tuple[str, str, int, float, float, float, int]:
    return (h.pattern, h.direction, h.index, h.entry, h.stop, h.target, h.start)


def sample[T](items: list[T], k: int = 25) -> list[T]:
    step = max(1, len(items) // k)
    return items[::step]


@pytest.mark.parametrize("series", SERIES.values(), ids=SERIES.keys())
@pytest.mark.parametrize("detector", DETECTORS.values(), ids=DETECTORS.keys())
def test_no_look_ahead(detector: Detector, series: Series) -> None:
    hits = detector(series)
    for h in sample(hits):
        prefix = {key(p) for p in detector(series.head(h.index + 1))}
        assert key(h) in prefix, f"{h.pattern} at {h.index} needs later candles"


@pytest.mark.parametrize("series", SERIES.values(), ids=SERIES.keys())
@pytest.mark.parametrize("detector", DETECTORS.values(), ids=DETECTORS.keys())
def test_scale_invariant_and_deterministic(detector: Detector, series: Series) -> None:
    base = detector(series)
    assert [key(h) for h in base] == [key(h) for h in detector(series)]
    scaled = detector(series.scaled(1000.0))
    assert [(h.pattern, h.index) for h in scaled] == [(h.pattern, h.index) for h in base]
    for a, b in zip(base, scaled, strict=True):
        assert b.entry == pytest.approx(a.entry * 1000, rel=1e-9)
        assert b.stop == pytest.approx(a.stop * 1000, rel=1e-9)
        assert b.target == pytest.approx(a.target * 1000, rel=1e-9)


@pytest.mark.parametrize("series", SERIES.values(), ids=SERIES.keys())
def test_bearish_patterns_are_mirrored_bullish_ones(series: Series) -> None:
    twins = {**CHART_TWIN, **LINE_TWIN, **SWEEP_TWIN}
    flipped = mirror(series)

    def both(s: Series) -> list[PatternHit]:
        return [*detect_chart_patterns(s), *detect_trendline_patterns(s), *detect_sweeps(s)]

    bull = {(h.pattern, h.index) for h in both(series) if h.direction == "long"}
    bear_on_mirror = {
        (next(k for k, v in twins.items() if v == h.pattern), h.index)
        for h in both(flipped)
        if h.direction == "short"
    }
    assert bull == bear_on_mirror


@pytest.mark.parametrize("series", SERIES.values(), ids=SERIES.keys())
def test_labels_name_the_part_they_sit_on(series: Series) -> None:
    """Mirrored (bearish) hits are relabelled: a 'Top' is above the 'Trough', 'Upper' above 'Lower'."""
    hits = [*detect_chart_patterns(series), *detect_trendline_patterns(series)]
    assert {h.direction for h in hits} == {"long", "short"}
    for h in hits:
        at = {p.label: p.price for p in h.points if p.label}
        at |= {ln.label: ln.a.price for ln in h.lines}
        for high, low in (
            ("Top 1", "Trough"),
            ("Top 2", "Trough"),
            ("Peak", "Bottom 1"),
            ("Peak", "Bottom 2"),
            ("Upper", "Lower"),
            ("Flag high", "Flag low"),
            ("Top", "Pole"),
            ("Pole", "Bottom"),
            ("Left rim", "Cup low"),
            ("Right rim", "Handle low"),
            ("Cup high", "Left rim"),
            ("Handle high", "Right rim"),
        ):
            if high in at and low in at:
                assert at[high] >= at[low], (h.pattern, high, low)
        if h.direction == "short":
            assert (
                not {
                    "Bottom 1",
                    "Bottom 2",
                    "Bottom 3",
                    "Peak",
                    "Top",
                    "Cup low",
                    "Handle low",
                    "Swing low",
                }
                & at.keys()
            ), h.pattern


@pytest.mark.parametrize("series", SERIES.values(), ids=SERIES.keys())
def test_levels_known_when_formed(series: Series) -> None:
    """A zone / block / gap formed on candle f exists, with the same edges, at f's close."""
    lv = detect_levels(series)
    for z in sample(lv.zones):
        early = detect_zones(series.head(z.formed + 1))
        assert any(
            (e.kind, e.low, e.high, e.formed) == (z.kind, z.low, z.high, z.formed) for e in early
        )
    for b in sample(lv.order_blocks):
        _, early_blocks = detect_structure(series.head(b.formed + 1))
        assert any(
            (e.kind, e.low, e.high, e.formed) == (b.kind, b.low, b.high, b.formed)
            for e in early_blocks
        )
    for g in sample(lv.fvgs):
        early_gaps = detect_fvgs(series.head(g.formed + 1))
        assert any((e.kind, e.low, e.high) == (g.kind, g.low, g.high) for e in early_gaps)


@pytest.mark.parametrize("series", SERIES.values(), ids=SERIES.keys())
@pytest.mark.parametrize("detector", DETECTORS.values(), ids=DETECTORS.keys())
def test_plan_is_ordered_stop_entry_target(detector: Detector, series: Series) -> None:
    """Every setup risks something and still has its target ahead (none already passed)."""
    for h in detector(series):
        if h.direction == "long":
            assert h.stop < h.entry < h.target, (h.pattern, h.index)
        else:
            assert h.target < h.entry < h.stop, (h.pattern, h.index)


def test_every_pattern_in_the_catalogue_can_fire() -> None:
    """Guards against a rule that silently never triggers on real data."""
    from greenmtm.analysis.catalog import PATTERN_IDS

    seen: set[str] = set()
    for s in [real_eth_4h(), *(random_walk(seed, 3000) for seed in range(5, 12))]:
        seen |= {h.pattern for h in detect_patterns(s)}
    missing = set(PATTERN_IDS) - seen
    assert not missing, f"never fired: {sorted(missing)}"
