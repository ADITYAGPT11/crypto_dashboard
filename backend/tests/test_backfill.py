"""Today's missing ticks from REST into the recorder (fake source, no network)."""

from __future__ import annotations

import json
import time
from datetime import UTC, date, datetime

from greenmtm.marketdata.binance import SourceUnavailable
from greenmtm.orderflow.backfill import Job, TickBackfill
from greenmtm.orderflow.recorder import TradeRecorder

DAY = date(2026, 11, 5)
T0 = int(datetime(2026, 11, 5, tzinfo=UTC).timestamp() * 1000)
H = 3_600_000


def live(rec: TradeRecorder, t: int, p: float = 100.0) -> None:
    msg = {"e": "aggTrade", "T": t, "p": str(p), "q": "1", "m": False}
    rec.on_message("AAA-USDT", json.dumps(msg))


class FakeRest:
    """Trades every 10 s from T0; pages of ``page`` by id, like fapi/v1/aggTrades."""

    def __init__(self, page: int = 50, fail_after: int | None = None) -> None:
        self.trades = [(k, T0 + k * 10_000) for k in range(0, 3 * 360)]  # three hours
        self.page = page
        self.calls: list[dict[str, str | int]] = []
        self.fail_after = fail_after

    def __call__(self, params: dict[str, str | int]) -> object:
        self.calls.append(params)
        if self.fail_after is not None and len(self.calls) > self.fail_after:
            raise SourceUnavailable("HTTP 429")
        if "fromId" in params:
            got = [x for x in self.trades if x[0] >= int(params["fromId"])]
        else:
            lo, hi = int(params["startTime"]), int(params["endTime"])
            got = [x for x in self.trades if lo <= x[1] <= hi]
        return [
            {"a": a, "p": "99.5", "q": "2", "T": t, "m": a % 2 == 0} for a, t in got[: self.page]
        ]


def wait(job: Job) -> None:
    deadline = time.time() + 10
    while job.state == "running" and time.time() < deadline:
        time.sleep(0.01)


def test_backfill_fills_before_first_live_trade() -> None:
    rec = TradeRecorder(())
    live(rec, T0 + 2 * H)
    assert rec.gap("AAA-USDT", DAY) == (T0, T0 + 2 * H)
    rest = FakeRest()
    bf = TickBackfill(rec, rest, interval_s=0)
    job = bf.ensure("AAA-USDT", T0, T0 + 2 * H)
    assert job is not None
    wait(job)
    assert job.state == "done" and job.progress == 1.0
    day = rec.day("AAA-USDT", DAY)
    assert day is not None
    # 720 trades in the first two hours + the live one; none at or after the live trade.
    assert rec.days["AAA-USDT"][DAY].count == 721
    assert rec.gap("AAA-USDT", DAY) is None or rec.gap("AAA-USDT", DAY) == (
        T0 + 2 * H - 10_000 + 1,
        T0 + 2 * H,
    )
    # Paged by id after the first time-window call; stays one job per day.
    assert "startTime" in rest.calls[0] and all("fromId" in c for c in rest.calls[1:])
    assert bf.ensure("AAA-USDT", T0, T0 + 2 * H) is job


def test_backfill_failure_keeps_what_arrived_and_resumes_without_duplicates() -> None:
    rec = TradeRecorder(())
    live(rec, T0 + 2 * H)
    bf = TickBackfill(rec, FakeRest(page=10, fail_after=45), interval_s=0)
    job = bf.ensure("AAA-USDT", T0, T0 + 2 * H)
    assert job is not None
    wait(job)
    assert job.state == "failed" and 0 < job.progress < 1
    got = rec.days["AAA-USDT"][DAY].count - 1
    assert 0 < got < 720
    # A retry starts where the recorder's fill stopped.
    gap = rec.gap("AAA-USDT", DAY)
    assert gap is not None and gap[0] > T0
    bf.sink.backfill("AAA-USDT", [(T0, 1.0, 1.0, False)], T0 + 2 * H)  # already covered
    assert rec.days["AAA-USDT"][DAY].count - 1 == got


def test_no_gap_without_live_trades() -> None:
    rec = TradeRecorder(())
    assert rec.gap("AAA-USDT", DAY) is None
    rec.backfill("AAA-USDT", [(T0, 1.0, 1.0, False)], T0 + H)
    assert "AAA-USDT" not in rec.days or DAY not in rec.days["AAA-USDT"]


def test_endpoint_reports_backfill(tmp_path) -> None:  # type: ignore[no-untyped-def]
    from greenmtm.analysis.orderflow import Params
    from greenmtm.api.orderflow_service import OrderflowService

    from .test_orderflow_api import NOW, FakeTicks

    rec = TradeRecorder(())
    live(rec, T0 + 2 * H)
    bf = TickBackfill(rec, FakeRest(), interval_s=0)
    svc = OrderflowService(
        tmp_path / "of", FakeTicks(), rec, history_days=1, now=lambda: NOW, backfill=bf
    )
    out = svc.orderflow("AAA-USDT", "15m", 1, None, None, Params(), "strong")
    assert out.backfill is not None and out.backfill.start == T0 and out.backfill.end == T0 + 2 * H
    wait(bf.jobs["AAA-USDT"])
    out = svc.orderflow("AAA-USDT", "15m", 1, None, None, Params(), "strong")
    assert out.backfill is not None and out.backfill.state == "done"
