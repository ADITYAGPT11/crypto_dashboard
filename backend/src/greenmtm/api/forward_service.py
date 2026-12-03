"""``/api/v1/forward``: the forward log, its record per timeframe and the job's state."""

from __future__ import annotations

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.confirmation import Record
from greenmtm.api.schemas import ForwardCaseOut, ForwardOut, ForwardRecordOut, RecordOut
from greenmtm.forward.job import ForwardJob
from greenmtm.forward.store import ForwardStore
from greenmtm.forward.watch import MIN_N, compare


def _rec(r: Record) -> RecordOut:
    return RecordOut(n=r.n, wins=r.wins, low=r.low, high=r.high, break_even=r.break_even)


def forward(
    store: ForwardStore, job: ForwardJob | None, tfs: tuple[str, ...], symbol: str | None
) -> ForwardOut:
    tallies = store.tallies(RULESET_VERSION)
    records: list[ForwardRecordOut] = []
    for tf in tfs:
        t, other = tallies.get(tf, (None, 0))
        fwd = t.record() if t else Record(0, 0, 0.0, 0.0, 0.5)
        back, verdict = job.backtest(tf) if job else (None, None)
        records.append(
            ForwardRecordOut(
                tf=tf,
                forward=_rec(fwd),
                other=other,
                backtest=_rec(back) if back else None,
                backtest_verdict=verdict,
                compare=compare(fwd, back),
            )
        )
    cases = [
        ForwardCaseOut(
            id=c.id,
            symbol=c.symbol,
            tf=c.tf,
            pattern=c.pattern,
            direction="long" if c.long else "short",
            score=c.score,
            signal_time=c.signal_time,
            closed_at=c.closed_at,
            logged_at=c.logged_at,
            close=c.close,
            level=c.level,
            atr=c.atr,
            volume_x=c.volume_x,
            outcome=o.outcome if o else "pending",
            bars=o.bars if o else None,
            alert=a.status if a else None,
        )
        for c, o, a in store.cases(RULESET_VERSION, symbol)
    ]
    st = job.state if job else None
    return ForwardOut(
        running=job is not None,
        ruleset=RULESET_VERSION,
        started_at=store.started_at(RULESET_VERSION),
        tfs=list(tfs),
        symbols=list(job.symbols) if job else [],
        checked=dict(st.checked) if st else {},
        newest=dict(st.newest) if st else {},
        failed={k: list(v) for k, v in st.failed.items()} if st else {},
        error=st.error if st else None,
        alerts="telegram" if job and job.notifier else "off",
        min_n=MIN_N,
        records=records,
        cases=cases,
    )
