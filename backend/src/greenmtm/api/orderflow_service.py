"""The order-flow endpoint's work (M10): load tick days, run ``engine.analyze_orderflow``,
convert. Archive days download in the background; the response lists the days still pending
so the page can show progress and ask again."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.confirmation import LEVEL_LABEL, Record
from greenmtm.analysis.engine import OrderflowAnalysis, analyze_orderflow
from greenmtm.analysis.orderflow import Params, imbalances
from greenmtm.analysis.profile import Profile, SessionInfo
from greenmtm.api.schemas import (
    BackfillOut,
    BigTradeOut,
    ConfirmationOut,
    FlowSignalOut,
    FpBarOut,
    GapCandleOut,
    ModelCheckOut,
    OrderflowOut,
    RecordOut,
    SessionOut,
    StackOut,
)
from greenmtm.marketdata.binance import SourceUnavailable
from greenmtm.orderflow.backfill import TickBackfill
from greenmtm.orderflow.footprint import BAR_MINUTES, BarType, Footprint, build
from greenmtm.orderflow.gapfill import GapFiller, aggregate
from greenmtm.orderflow.recorder import TradeRecorder
from greenmtm.orderflow.ticks import DayCache, DayData, TickSource

DAY_MS = 86_400_000
CACHE_S = 15.0
RETRY_S = 300.0
#: Sessions whose histogram rows are sent (the chart draws the latest two).
HISTOGRAM_SESSIONS = 2
#: Model rows sent: every confirmed one in view plus the latest touches.
LATEST_TOUCHES = 40

INTENSITY = {"strong": 99.9, "medium": 99.0, "weak": 98.0}


def _r(x: float, step: float) -> float:
    d = max(0, min(10, -int(np.floor(np.log10(step))) + 2)) if step > 0 else 8
    return round(float(x), d)


class OrderflowService:
    def __init__(
        self,
        root: Path,
        source: TickSource,
        recorder: TradeRecorder | None,
        history_days: int = 12,
        now: Callable[[], int] = lambda: int(time.time() * 1000),
        workers: int = 2,
        gaps: GapFiller | None = None,
        backfill: TickBackfill | None = None,
    ) -> None:
        #: Today's missing ticks from Binance REST into the recorder; None = off.
        self.backfill = backfill
        #: Candles for tick-less hours (display only); None = no fill (tests, offline).
        self.gaps = gaps
        self.cache = DayCache(root, source)
        self.recorder = recorder
        self.history_days = history_days
        self._now = now
        self._pool = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="ticks")
        self._pending: set[tuple[str, date]] = set()
        self._failed: dict[tuple[str, date], float] = {}
        self._unpublished: dict[tuple[str, date], float] = {}
        self._lock = threading.Lock()
        self._results: OrderedDict[tuple[Any, ...], tuple[float, OrderflowOut]] = OrderedDict()

    # Days ------------------------------------------------------------------------------

    def _fetch(self, symbol: str, day: date) -> None:
        key = (symbol, day)
        try:
            got = self.cache.get(symbol, day)
            if got is None:
                with self._lock:
                    self._unpublished[key] = time.monotonic()
        except SourceUnavailable:
            with self._lock:
                self._failed[key] = time.monotonic()
        except Exception:
            with self._lock:
                self._failed[key] = time.monotonic()
        finally:
            with self._lock:
                self._pending.discard(key)

    def _day(self, symbol: str, day: date, today: date) -> tuple[DayData | None, bool]:
        """(day data, still pending). Today and unpublished days come from the recorder."""
        key = (symbol, day)
        if day < today:
            hit = self.cache.cached(symbol, day)
            if hit is not None:
                return hit, False
            with self._lock:
                recent_fail = time.monotonic() - self._failed.get(key, -1e9) < RETRY_S
                unpublished = time.monotonic() - self._unpublished.get(key, -1e9) < RETRY_S
                if not recent_fail and not unpublished and key not in self._pending:
                    self._pending.add(key)
                    self._pool.submit(self._fetch, symbol, day)
                pending = key in self._pending
            if not unpublished:
                return None, pending
        rec = self.recorder.day(symbol, day) if self.recorder else None
        return rec, False

    # Endpoint --------------------------------------------------------------------------

    def orderflow(
        self,
        symbol: str,
        bar_type: BarType,
        show_days: int,
        mult: int | None,
        bar_volume: float | None,
        params: Params,
        intensity: str,
    ) -> OrderflowOut:
        now = self._now()
        today = datetime.fromtimestamp(now / 1000, UTC).date()
        recording = bool(self.recorder and self.recorder.ensure(symbol))
        bf = self._backfill(symbol, today)
        wanted = [today - timedelta(days=k) for k in range(self.history_days, -1, -1)]
        loaded: list[DayData] = []
        pending: list[str] = []
        # Newest first, so the days on screen download before the older ones (composite, record).
        for d in reversed(wanted):
            data, is_pending = self._day(symbol, d, today)
            if data is not None:
                loaded.append(data)
            elif is_pending:
                pending.append(d.isoformat())
        loaded.sort(key=lambda x: x.day)
        pending.sort()
        key = (symbol, bar_type, show_days, mult, bar_volume, params, intensity,
               tuple((d.day, len(d.minute), d.complete) for d in loaded), tuple(pending))  # fmt: skip
        with self._lock:
            hit = self._results.get(key)
        if hit is not None:
            return self._fill(symbol, bar_type, hit[1], loaded, today, now, show_days, bf)
        fp = build(loaded, bar_type, mult, bar_volume)
        a = analyze_orderflow(fp, loaded, params, INTENSITY.get(intensity, 99.9))
        out = self._convert(
            symbol, bar_type, a, loaded, pending, recording, show_days, today, params
        )
        with self._lock:
            self._results[key] = (time.monotonic(), out)
            while len(self._results) > 32:
                self._results.popitem(last=False)
        return self._fill(symbol, bar_type, out, loaded, today, now, show_days, bf)

    def _backfill(self, symbol: str, today: date) -> BackfillOut | None:
        if self.backfill is None or self.recorder is None:
            return None
        job = None
        for start, end in self.recorder.holes(symbol, today, self._now()):
            job = self.backfill.ensure(symbol, start, end)
            if job is not None and job.state == "running":
                break
        job = self.backfill.jobs.get(symbol)
        if job is None or _day_of(job.start) != today:
            return None
        return BackfillOut(
            state=job.state,
            progress=round(job.progress, 4),
            start=job.start,
            end=job.end,
            error=job.error,
        )

    # Gap candles -----------------------------------------------------------------------

    def _fill(
        self,
        symbol: str,
        bar_type: BarType,
        out: OrderflowOut,
        days: list[DayData],
        today: date,
        now: int,
        show_days: int,
        bf: BackfillOut | None = None,
    ) -> OrderflowOut:
        """Add candles for the tick-less hours after the last complete archive day (time bars
        only). Display only: the analysis above never sees them."""
        out = out.model_copy(update={"backfill": bf}) if bf else out
        if self.gaps is None or bar_type not in BAR_MINUTES:
            return out
        bar_ms = BAR_MINUTES[bar_type] * 60_000
        today_ms = int(datetime(today.year, today.month, today.day, tzinfo=UTC).timestamp()) * 1000
        done = [d for d in days if d.complete]
        live_from = max(today_ms - DAY_MS, done[-1].start + DAY_MS) if done else today_ms
        live_from = max(live_from, today_ms - (show_days - 1) * DAY_MS)
        holes = gap_spans([(b.t, b.end) for b in out.bars], live_from, now, bar_ms)
        if not holes:
            return out
        fill, pending = self.gaps.get(symbol, holes[0][0], holes[-1][1])
        if fill is None:
            return out.model_copy(update={"gap_pending": pending})

        def inside(t: int) -> bool:
            return any(a <= t < b for a, b in holes)

        candles = [
            GapCandleOut(
                t=t,
                end=t + bar_ms,
                o=c.open,
                h=c.high,
                l=c.low,
                c=c.close,
                volume=round(c.volume, 6),
                delta=None if d is None else round(d, 6),
            )
            for t, c, d in aggregate(fill.candles, bar_ms, inside)
        ]
        return out.model_copy(
            update={"gap_candles": candles, "gap_source": fill.source, "gap_pending": pending}
        )

    # Conversion ------------------------------------------------------------------------

    def _convert(
        self,
        symbol: str,
        bar_type: BarType,
        a: OrderflowAnalysis,
        days: list[DayData],
        pending: list[str],
        recording: bool,
        show_days: int,
        today: date,
        params: Params,
    ) -> OrderflowOut:
        fp = a.fp
        st = fp.step
        start_ms = int(datetime(today.year, today.month, today.day, tzinfo=UTC).timestamp()) * 1000
        cut = start_ms - (show_days - 1) * DAY_MS
        shown = [i for i, b in enumerate(fp.bars) if b.t >= cut]
        first = shown[0] if shown else len(fp.bars)
        t_of = [b.t for b in fp.bars]

        bars = [self._bar(fp, i, a.floors[i], params) for i in shown]
        sessions = [
            self._session(s, st, with_rows=k >= len(a.sessions) - HISTOGRAM_SESSIONS)
            for k, s in enumerate(a.sessions)
            if s.profile.end > cut - DAY_MS
        ]
        comp = (
            self._session(SessionInfo(a.composite, "unknown", "composite"), st, with_rows=True)
            if a.composite
            else None
        )
        stacks = [
            StackOut(
                t=t_of[s.bar],
                direction=s.direction,
                low=_r(s.low, st),
                high=_r(s.high, st),
                broken=t_of[s.broken] if s.broken is not None else None,
            )
            for s in a.stacks
            if s.bar >= first or s.broken is None or s.broken >= first
        ]
        signals = [
            FlowSignalOut(
                kind=s.kind,
                direction=s.direction,
                t=t_of[s.bar],
                known=t_of[min(s.known, len(t_of) - 1)],
                price=_r(s.price, st),
                low=_r(s.low, st),
                high=_r(s.high, st),
                detail=s.detail,
            )
            for s in a.signals
            if s.known >= first and s.known < len(t_of)
        ]
        bigs = [
            BigTradeOut(
                t=b.time,
                price=_r(b.price, st),
                qty=round(b.qty, 6),
                direction=b.direction,
                low=_r(b.low, st),
                high=_r(b.high, st),
                where=b.where,
            )
            for b in a.big_trades
            if b.bar >= first
        ]
        items = [c for c in a.model.items if c.bar >= first]
        keep = [c for c in items if c.confirmed] + items[-LATEST_TOUCHES:]
        seen: set[int] = set()
        confs: list[ConfirmationOut] = []
        for c in sorted(keep, key=lambda c: (c.bar, c.level.kind)):
            if id(c) in seen:
                continue
            seen.add(id(c))
            confs.append(
                ConfirmationOut(
                    t=t_of[c.bar],
                    known=t_of[min(c.known, len(t_of) - 1)],
                    direction=c.direction,
                    level_kind=c.level.kind,
                    level_label=LEVEL_LABEL[c.level.kind],
                    level_price=_r(c.level.price, st),
                    checks=[
                        ModelCheckOut(id=k.id, passed=k.passed, detail=k.detail) for k in c.checks
                    ],
                    score=c.score,
                    entry=None if c.entry is None else _r(c.entry, st),
                    stop=None if c.stop is None else _r(c.stop, st),
                    outcome=c.outcome,
                )
            )
        live = [d.last_time for d in days if not d.complete and d.last_time]
        return OrderflowOut(
            as_of=max(live) if live else (bars[-1].end if bars else 0),
            symbol=symbol,
            bar_type=bar_type,
            step=st,
            tick=fp.tick,
            bar_volume=fp.bar_volume,
            ruleset=RULESET_VERSION,
            days=[d.day.isoformat() for d in days],
            pending=pending,
            recording=recording,
            bars=bars,
            sessions=sessions,
            composite=comp,
            naked_pocs=[(_r(p, st), t) for p, t in a.naked],
            stacks=stacks,
            signals=signals,
            big_trades=bigs,
            confirmations=confs,
            record=_rec(a.model.confirmed),
            baseline=_rec(a.model.baseline),
            by_level={k: _rec(v) for k, v in a.model.by_level.items()},
        )

    def _bar(self, fp: Footprint, i: int, floor: float, params: Params) -> FpBarOut:
        b = fp.bars[i]
        st = fp.step
        buys, sells = imbalances(b, params.ratio, floor, params.count_zero)
        return FpBarOut(
            t=b.t, end=b.end, o=b.o, h=b.h, l=b.l, c=b.c,
            volume=round(b.volume, 6), delta=round(b.delta, 6), dmax=round(b.dmax, 6),
            dmin=round(b.dmin, 6), trades=b.n_trades, big_delta=round(b.big_delta, 6),
            poc=_r(fp.price(b.poc_row), st),
            rows=[
                (_r(r * st, st), round(float(x), 6), round(float(y), 6), int(n))
                for r, x, y, n in zip(b.rows.tolist(), b.bid, b.ask, b.trades, strict=True)
            ],
            buy_imb=[_r(r * st, st) for r in buys],
            sell_imb=[_r(r * st, st) for r in sells],
        )  # fmt: skip

    @staticmethod
    def _session(s: SessionInfo, st: float, with_rows: bool) -> SessionOut:
        p: Profile = s.profile
        return SessionOut(
            start=p.start, end=p.end, poc=_r(p.poc, st), vah=_r(p.vah, st), val=_r(p.val, st),
            high=p.high, low=p.low, hvn=[_r(x, st) for x in p.hvn], lvn=[_r(x, st) for x in p.lvn],
            ib_high=p.ib_high, ib_low=p.ib_low,
            singles=[(_r(a, st), _r(b, st)) for a, b in p.singles], complete=p.complete,
            state=s.state, reason=s.reason,
            rows=[(_r(r * st, st), round(float(v), 6)) for r, v in zip(p.rows.tolist(), p.vol, strict=True) if v > 0]
            if with_rows else [],
        )  # fmt: skip


def _day_of(ms: int) -> date:
    return datetime.fromtimestamp(ms / 1000, UTC).date()


def gap_spans(
    bars: list[tuple[int, int]], live_from: int, now: int, bar_ms: int
) -> list[tuple[int, int]]:
    """[start, end) spans after ``live_from`` with no bar: before the first bar, between bars
    more than a bar apart, and up to now when no bar is that recent."""
    if now - live_from < bar_ms:
        return []
    out: list[tuple[int, int]] = []
    prev = live_from
    for t, end in bars:
        if end <= live_from:
            continue
        if t - prev >= bar_ms:
            out.append((prev, t))
        prev = max(prev, end)
    if now - prev >= 2 * bar_ms:
        out.append((prev, now))
    return out


def _rec(r: Record) -> RecordOut:
    return RecordOut(
        n=r.n, wins=r.wins, low=round(r.low, 4), high=round(r.high, 4), break_even=r.break_even
    )
