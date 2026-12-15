"""The $1,000 paper test (``forward/paper.py``): every signal with one open trade per coin,
append-only ledger, 2% risk sizing, the stop after ``MAX_TRADES``, live passes equal one late
pass, alerts, the API."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from greenmtm.analysis.trend_rule import PARAMS, trades
from greenmtm.api.app import create_app
from greenmtm.common.series import Series
from greenmtm.common.timeframes import TF_MS, Timeframe
from greenmtm.config import Settings
from greenmtm.forward import paper
from greenmtm.forward.alerts import AlertError
from greenmtm.forward.paper import CAPITAL, RISK, PaperJob, closed_equity, stats
from greenmtm.forward.paper_store import PaperExit, PaperStore
from greenmtm.store.sqlite import Store

H4 = TF_MS["4h"]
T0 = 1_700_000_000_000 // H4 * H4
N = 2000
COINS = tuple(f"C{i}-USDT" for i in range(6))
START = T0 + 1300 * H4


def trendy(seed: int, symbol: str) -> Series:
    """Trending stretches of 15 to 45 candles, so the rule trades often."""
    rng = np.random.default_rng(seed)
    seg = rng.integers(15, 45, N)
    drift = np.concatenate(
        [np.full(k, rng.choice([-1, 1]) * rng.uniform(0.004, 0.012)) for k in seg]
    )[:N]
    close = 100 * np.exp(np.cumsum(drift + rng.normal(0, 0.01, N)))
    open_ = np.r_[100.0, close[:-1]]
    span = np.abs(rng.normal(0, 0.006, N)) * close
    t = T0 + np.arange(N, dtype=np.int64) * H4
    return Series(
        symbol, "4h", t, open_, np.maximum(open_, close) + span, np.minimum(open_, close) - span,
        close, np.ones(N), None,
    )  # fmt: skip


MARKET = {sym: trendy(i, sym) for i, sym in enumerate(COINS)}


def load(sym: str, tf: Timeframe, since: int, now: int) -> Series:
    """Closed candles at ``now``, from the start (fixed windows keep the EMAs identical)."""
    s = MARKET[sym]
    k = int(np.searchsorted(s.open_time + H4, now, side="right"))
    return s.head(k)


class FakeBot:
    name = "telegram"

    def __init__(self, fail: bool = False) -> None:
        self.sent: list[str] = []
        self.fail = fail

    def send(self, text: str) -> None:
        if self.fail:
            raise AlertError("HTTP 502")
        self.sent.append(text)


def job(tmp_path: Path, name: str = "a", bot: FakeBot | None = None) -> PaperJob:
    j = PaperJob(PaperStore(Store(tmp_path / f"{name}.sqlite3")), load, COINS, bot)
    j.store.started(j.rule, START)
    return j


def live(j: PaperJob, end: int = N, step: int = 3) -> None:
    """A pass shortly after every ``step``-th candle close, from START to candle ``end``."""
    for k in range(1300, end, step):
        j.check(T0 + (k + 1) * H4 + 20_000)


@pytest.fixture(scope="module")
def ran(tmp_path_factory: pytest.TempPathFactory) -> PaperJob:
    j = job(tmp_path_factory.mktemp("paper"), bot=FakeBot())
    live(j)
    return j


def test_every_signal_one_trade_per_coin(ran: PaperJob) -> None:
    ts = ran.store.trades(ran.rule)
    assert [e.seq for e, _ in ts] == list(range(1, len(ts) + 1))
    assert [e.entry_time for e, _ in ts] == sorted(e.entry_time for e, _ in ts)
    # exactly the rule's own trades on each coin whose entry candle closed after the start
    for sym in COINS:
        want = [
            (int(MARKET[sym].open_time[e.index]), e.direction)
            for e, _ in trades(MARKET[sym])
            if MARKET[sym].close_time(e.index) >= START
        ]
        got = [(e.entry_time, e.direction) for e, _ in ts if e.symbol == sym]
        assert got == want
    # never two open on one coin; several coins at once
    overlap = 0
    for e, x in ts:
        assert e.closed_at >= START
        end = x.exit_time if x else 2**62
        for f, _ in ts:
            if f is not e and e.entry_time < f.entry_time < end:
                assert f.symbol != e.symbol
                overlap += 1
        if x is not None:
            assert 0 < x.exit_time - e.entry_time <= PARAMS.max_bars * H4
    assert len(ts) >= 8 and overlap > 0


def test_sizing_and_money_add_up(ran: PaperJob) -> None:
    ts = ran.store.trades(ran.rule)
    for e, x in ts:
        assert e.equity == pytest.approx(closed_equity(ts, e.entry_time))
        assert e.qty * e.price <= e.equity * (1 + 1e-9)
        assert e.risk_usd == pytest.approx(min(e.equity * RISK, e.qty * abs(e.price - e.stop)))
        if x is not None:
            assert x.pnl == pytest.approx(x.r * e.risk_usd)
    st = stats(ts)
    assert st.equity == pytest.approx(CAPITAL + sum(x.pnl for _, x in ts if x is not None))
    assert st.open == sum(x is None for _, x in ts)
    assert 0 <= st.max_drawdown < 1


def test_live_passes_equal_one_late_pass(ran: PaperJob, tmp_path: Path) -> None:
    """Looking every few candles or once at the end gives the same ledger (no look-ahead,
    nothing depends on when the engine looked)."""
    late = job(tmp_path, "late")
    late.check(T0 + N * H4 + 20_000)

    def strip(j: PaperJob) -> list[tuple[object, ...]]:
        return [
            (e.symbol, e.entry_time, e.price, e.qty, x and (x.exit_time, x.price, x.reason))
            for e, x in j.store.trades(j.rule)
        ]

    assert strip(late) == strip(ran)


def test_ledger_is_append_only(ran: PaperJob) -> None:
    with ran.store.store.tx() as db, pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db.execute("UPDATE paper_entries SET price = 1")
    with ran.store.store.tx() as db, pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db.execute("DELETE FROM paper_exits")
    e, x = ran.store.trades(ran.rule)[0]
    assert x is not None
    assert not ran.store.add_exit(e.id, PaperExit(0, 0, 1.0, "stop", 0.0, 0.0, 0.0, 0))


def test_stops_after_max_trades(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(paper, "MAX_TRADES", 3)
    j = job(tmp_path)
    live(j)
    ts = j.store.trades(j.rule)
    assert len(ts) == 3 and all(x is not None for _, x in ts)


def test_alerts_say_paper_and_not_executed(ran: PaperJob) -> None:
    bot = ran.notifier
    assert isinstance(bot, FakeBot)
    ts = ran.store.trades(ran.rule)
    closed = sum(x is not None for _, x in ts)
    status = [
        a.status
        for e, x in ts
        for kind in (("entry", "exit") if x else ("entry",))
        if (a := ran.store.alert(kind, e.id)) is not None
    ]
    assert len(status) == len(ts) + closed
    # a pass every 3 candles finds some events more than a candle late: logged, not sent
    assert set(status) <= {"sent", "late"} and len(bot.sent) == status.count("sent") > 0
    assert all("PAPER" in m and "not executed" in m for m in bot.sent)
    assert any("Opened" in m for m in bot.sent) and any("Closed" in m for m in bot.sent)
    assert ran.store.alerts_due(ran.rule) == []


def test_late_and_failed_alerts(tmp_path: Path) -> None:
    late = job(tmp_path, "late", FakeBot())
    late.check(T0 + N * H4 + 20_000)
    assert late.store.trades(late.rule)
    assert isinstance(late.notifier, FakeBot) and late.notifier.sent == []
    e = late.store.trades(late.rule)[0][0]
    got = late.store.alert("entry", e.id)
    assert got is not None and got.status == "late"

    down = job(tmp_path, "down", FakeBot(fail=True))
    live(down, end=1600)
    first = down.store.trades(down.rule)[0][0]
    a = down.store.alert("entry", first.id)
    assert a is not None and a.status in ("failed", "late")


def test_api(ran: PaperJob, tmp_path: Path) -> None:
    settings = Settings(db_path=tmp_path / "api.sqlite3", record_depth=False, record_trades=False)
    off = TestClient(create_app(settings)).get("/api/v1/paper").json()
    assert off["running"] is False and off["trades"] == [] and off["equity"] == CAPITAL
    assert off["verdict"] == "tooFew" and off["maxTrades"] == 100 and len(off["symbols"]) == 20
    on = TestClient(create_app(settings, paper_job=ran)).get("/api/v1/paper").json()
    ts = ran.store.trades(ran.rule)
    assert on["running"] is True and len(on["trades"]) == len(ts)
    assert on["trades"][0]["seq"] == len(ts)
    assert on["closed"] == sum(x is not None for _, x in ts)
    assert on["alerts"] == "telegram" and "EMA 7/34" in on["ruleText"]
