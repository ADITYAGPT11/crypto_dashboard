"""``/api/v1/paper``: the $1,000 paper test of the 4h trend rule, its record and the job's state."""

from __future__ import annotations

from typing import Literal, cast

from greenmtm.analysis.trend_rule import PARAMS
from greenmtm.api.schemas import PaperBacktestOut, PaperOut, PaperTradeOut
from greenmtm.common.timeframes import TF_MS
from greenmtm.forward.paper import (
    BACKTEST,
    CAPITAL,
    MAX_TRADES,
    PAPER_UNIVERSE,
    RISK,
    TEST_ID,
    TF,
    PaperJob,
    stats,
)
from greenmtm.forward.paper_store import PaperStore

RULE_TEXT = (
    f"4h · EMA {PARAMS.fast}/{PARAMS.slow} cross · {PARAMS.angle_deg:g}° within "
    f"{PARAMS.window} candles · market entry · stop line - {PARAMS.stop_pad_atr:g} ATR · "
    f"{PARAMS.rr:g}R target · out after {PARAMS.max_bars} candles"
)


def paper(store: PaperStore, job: PaperJob | None, now: int) -> PaperOut:
    rule = job.rule if job else TEST_ID
    ts = store.trades(rule)
    st = stats(ts)
    last_closed = (now // TF_MS[TF]) * TF_MS[TF]
    out: list[PaperTradeOut] = []
    for e, x in reversed(ts):
        end = x.exit_time if x else last_closed - TF_MS[TF]
        out.append(
            PaperTradeOut(
                seq=e.seq,
                symbol=e.symbol,
                direction="long" if e.direction > 0 else "short",
                entry_time=e.entry_time,
                closed_at=e.closed_at,
                logged_at=e.logged_at,
                price=e.price,
                stop=e.stop,
                target=e.target,
                equity=e.equity,
                qty=e.qty,
                risk_usd=e.risk_usd,
                exit_closed_at=x.closed_at if x else None,
                exit_price=x.price if x else None,
                exit_reason=cast(Literal["stop", "target", "time"], x.reason) if x else None,
                pnl=x.pnl if x else None,
                r=x.r if x else None,
                bars=max(0, (end - e.entry_time) // TF_MS[TF]),
            )
        )
    state = job.state if job else None
    return PaperOut(
        running=job is not None,
        rule=rule,
        rule_text=RULE_TEXT,
        started_at=store.started_at(rule),
        symbols=list(job.symbols if job else PAPER_UNIVERSE),
        capital=CAPITAL,
        risk=RISK,
        max_trades=MAX_TRADES,
        equity=st.equity,
        closed=st.closed,
        wins=st.wins,
        open_trades=st.open,
        open_risk=st.open_risk,
        mean_r=st.mean_r,
        low=st.low,
        high=st.high,
        max_drawdown=st.max_drawdown,
        verdict=cast(Literal["tooFew", "edge", "noEdge"], st.verdict),
        finished=st.closed >= MAX_TRADES,
        backtest=[
            PaperBacktestOut(label=b.label, n=b.n, mean=b.mean, low=b.low, high=b.high)
            for b in BACKTEST
        ],
        trades=out,
        checked=state.checked or None if state else None,
        newest=state.newest or None if state else None,
        oldest=state.oldest or None if state else None,
        failed=list(state.failed) if state else [],
        error=state.error if state else None,
        alerts="telegram" if job and job.notifier else "off",
    )
