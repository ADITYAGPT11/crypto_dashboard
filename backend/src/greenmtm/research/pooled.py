"""The pooled study: the chart's verification over the whole research universe (Phase 3).

Fixed before any result was seen (change = new ``RULESET_VERSION``):

- **Sample:** every coin of the universe (``common/universe.py``), the last ``DAYS`` days of
  closed candles on each pattern timeframe, analysed exactly as the chart does (``analyze``,
  zones on the same timeframe). A coin that fails to load is skipped and named.
- **Measure:** ``analysis/verify.py`` (1 ATR its way first vs against, 20 candles, after-cost
  break-even), per group: every pattern, each pattern + direction, each checklist score, 4+
  checks, double confirmed; controls = every candle long / short.
- **Split:** cases starting before ``split_at`` (the window's midpoint, about one year) are
  **year 1**, the rest **year 2**. Nothing is tuned on either; the split is a replication test.
- **Test:** year 1, one-sided exact binomial: is the reached rate above that group's after-cost
  break-even? Only groups with ``MIN_N`` resolved cases in BOTH years are tested.
  Benjamini-Hochberg at ``FDR_Q`` across every tested group of the timeframe.
- **Verdict:**
  ``edge``: passes FDR in year 1 AND year 2's Wilson low is above its after-cost break-even;
  ``inSampleOnly``: passes in year 1, not in year 2;
  ``below``: the whole sample's Wilson high is under its after-cost break-even;
  ``tooFew``: under ``MIN_N`` in either year; ``noEdge``: anything else.
  Controls get no verdict: they are the yardstick.

A description of the past on these coins, gross of funding; never a forecast.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Literal

from greenmtm.analysis.confirmation import Record
from greenmtm.analysis.engine import analyze
from greenmtm.analysis.verify import COST_PCT, HORIZON, MOVE_ATR, Item, Tallies, Tally, tally
from greenmtm.common.series import Series
from greenmtm.common.timeframes import TF_MS, Timeframe, last_closed_open
from greenmtm.research.stats import benjamini_hochberg, binom_sf

DAYS = 730
MIN_N = 30
FDR_Q = 0.05
CONTROLS = ("base:long", "base:short")

Verdict = Literal["edge", "inSampleOnly", "below", "tooFew", "noEdge", "control"]
#: ``load(symbol, tf, since_ms, now_ms)`` -> closed candles (downloading what is missing).
Loader = Callable[[str, Timeframe, int, int], Series]


@dataclass(frozen=True, slots=True)
class GroupResult:
    group: str
    y1: Record
    y2: Record
    all: Record
    #: Year-1 one-sided p-value against its after-cost break-even (None when not tested).
    p_y1: float | None
    fdr_pass: bool
    verdict: Verdict


@dataclass(frozen=True, slots=True)
class Study:
    tf: Timeframe
    coins: list[str]
    failed: list[str]
    since: int
    split_at: int
    until: int
    days: int
    tested: int
    passed: int
    computed_at: int
    seconds: float
    groups: list[GroupResult] = field(default_factory=list[GroupResult])
    cost_pct: float = COST_PCT
    move_atr: float = MOVE_ATR
    horizon: int = HORIZON
    fdr_q: float = FDR_Q
    min_n: int = MIN_N


def items_of(s: Series) -> list[Item]:
    """What the chart shows on ``s``, as verification items (the same as ``engine.analyze``)."""
    a = analyze(s)
    return [
        Item(
            index=o.hit.index,
            long=o.hit.direction == "long",
            key=f"{o.hit.pattern}|{o.hit.direction}",
            score=o.checklist.score,
            first=o.follow.first,
            double_at=o.follow.index if o.follow.double else None,
        )
        for o in a.occurrences
    ]


def _merge(into: Tallies, part: Tallies) -> None:
    for k, v in part.items():
        into.setdefault(k, Tally()).merge(v)


def verdict_of(y1: Record, y2: Record, whole: Record, fdr_pass: bool) -> Verdict:
    if y1.n < MIN_N or y2.n < MIN_N:
        return "tooFew"
    if fdr_pass:
        return "edge" if y2.low > y2.break_even else "inSampleOnly"
    if whole.high < whole.break_even:
        return "below"
    return "noEdge"


def run(
    load: Loader,
    symbols: list[str],
    tf: Timeframe,
    days: int = DAYS,
    now: int | None = None,
    progress: Callable[[str], None] | None = None,
) -> Study:
    """Run the study on ``tf`` over ``symbols`` (see the module docstring for the rules)."""
    t0 = time.monotonic()
    now = now if now is not None else int(time.time() * 1000)
    until = last_closed_open(now, tf)
    since = until - days * 86_400_000
    since -= since % TF_MS[tf]
    split_at = since + (until - since) // 2
    y1: Tallies = {}
    y2: Tallies = {}
    coins: list[str] = []
    failed: list[str] = []
    for sym in symbols:
        if progress:
            progress(sym)
        try:
            s = load(sym, tf, since, now)
        except Exception:
            failed.append(sym)
            continue
        if len(s) < 200:
            failed.append(sym)
            continue
        (a, b), _ = tally(s, items_of(s), split_at)
        _merge(y1, a)
        _merge(y2, b)
        coins.append(sym)

    names = sorted(set(y1) | set(y2))
    rows: list[tuple[str, Record, Record, Record]] = []
    for g in names:
        whole = Tally()
        whole.merge(y1.get(g, Tally()))
        whole.merge(y2.get(g, Tally()))
        rows.append((g, y1.get(g, Tally()).record(), y2.get(g, Tally()).record(), whole.record()))

    tested = [
        i
        for i, (g, r1, r2, _) in enumerate(rows)
        if g not in CONTROLS and r1.n >= MIN_N and r2.n >= MIN_N
    ]
    pvals = {i: binom_sf(rows[i][1].wins, rows[i][1].n, rows[i][1].break_even) for i in tested}
    passed = benjamini_hochberg([pvals[i] for i in tested], FDR_Q)
    ok = {i for i, p in zip(tested, passed, strict=True) if p}
    groups = [
        GroupResult(
            group=g,
            y1=r1,
            y2=r2,
            all=whole,
            p_y1=pvals.get(i),
            fdr_pass=i in ok,
            verdict="control" if g in CONTROLS else verdict_of(r1, r2, whole, i in ok),
        )
        for i, (g, r1, r2, whole) in enumerate(rows)
    ]
    return Study(
        tf=tf,
        coins=coins,
        failed=failed,
        since=since,
        split_at=split_at,
        until=until,
        days=days,
        tested=len(tested),
        passed=len(ok),
        computed_at=now,
        seconds=round(time.monotonic() - t0, 1),
        groups=groups,
    )
