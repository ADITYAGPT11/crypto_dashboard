"""``/api/v1/research``: the stored pooled study for one timeframe, plus the job's state."""

from __future__ import annotations

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.confirmation import Record
from greenmtm.analysis.verify import COST_PCT, HORIZON, MOVE_ATR
from greenmtm.api.schemas import RecordOut, ResearchGroupOut, ResearchOut
from greenmtm.common.timeframes import Timeframe
from greenmtm.research.job import ResearchJob
from greenmtm.research.pooled import DAYS, FDR_Q, MIN_N
from greenmtm.research.store import ResearchStore


def _rec(r: Record) -> RecordOut:
    return RecordOut(n=r.n, wins=r.wins, low=r.low, high=r.high, break_even=r.break_even)


def research(store: ResearchStore, job: ResearchJob | None, tf: Timeframe) -> ResearchOut:
    running = job.state.running if job else None
    error = job.state.error if job else None
    got = store.get(tf)
    if got is None:
        return ResearchOut(
            tf=tf, state="missing", running=running, error=error, coins=[], failed=[],
            days=job.days if job else DAYS, cost_pct=COST_PCT, move_atr=MOVE_ATR,
            horizon=HORIZON, fdr_q=FDR_Q, min_n=MIN_N, tested=0, passed=0, groups=[],
        )  # fmt: skip
    st, ruleset = got
    return ResearchOut(
        tf=tf,
        state="ready",
        running=running,
        error=error,
        ruleset=ruleset,
        current=ruleset == RULESET_VERSION,
        computed_at=st.computed_at,
        coins=st.coins,
        failed=st.failed,
        since=st.since,
        split_at=st.split_at,
        until=st.until,
        days=st.days,
        cost_pct=st.cost_pct,
        move_atr=st.move_atr,
        horizon=st.horizon,
        fdr_q=st.fdr_q,
        min_n=st.min_n,
        tested=st.tested,
        passed=st.passed,
        groups=[
            ResearchGroupOut(
                group=g.group,
                y1=_rec(g.y1),
                y2=_rec(g.y2),
                all=_rec(g.all),
                p_y1=g.p_y1,
                fdr_pass=g.fdr_pass,
                verdict=g.verdict,
            )
            for g in st.groups
        ],
    )
