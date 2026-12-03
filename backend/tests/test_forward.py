"""The forward log (``forward/``): append-only store, detection without look-ahead, outcomes,
the comparison with the backtest, Telegram alerts (no token leaks), the job and the API."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.confirmation import Record
from greenmtm.analysis.engine import analyze
from greenmtm.analysis.verify import HORIZON, first_move, first_moves
from greenmtm.api.app import create_app
from greenmtm.common.series import Series
from greenmtm.common.timeframes import TF_MS, Timeframe
from greenmtm.config import Settings
from greenmtm.forward.alerts import AlertError, Telegram, message
from greenmtm.forward.job import SETTLE_MS, ForwardJob
from greenmtm.forward.store import Alert, Case, ForwardStore, Outcome
from greenmtm.forward.watch import compare, detect, resolve
from greenmtm.research.store import ResearchStore
from greenmtm.store.sqlite import Store

from .helpers import random_walk

T0 = 1_760_000_000_000 - 1_760_000_000_000 % TF_MS["4h"]
TOKEN = "123456:SECRET-token"


def market(seed: int = 7, n: int = 700, tf: Timeframe = "4h") -> Series:
    w = random_walk(seed, n=n, tf=tf)
    return Series("WALK-USDT", tf, w.open_time + T0, w.open, w.high, w.low, w.close, w.volume, None)


def window(s: Series, now: int, limit: int = 500) -> Series:
    """The closed candles of ``s`` at ``now``, the last ``limit`` (the job loads 1500; fewer
    here to keep the test fast)."""
    k = int(np.searchsorted(s.open_time + TF_MS[s.tf], now, side="right"))
    a = max(0, k - limit)
    return Series(
        s.symbol, s.tf, s.open_time[a:k], s.open[a:k], s.high[a:k], s.low[a:k], s.close[a:k],
        s.volume[a:k], None,
    )  # fmt: skip


def case(**kw: object) -> Case:
    base: dict[str, object] = dict(
        id="x", ruleset=RULESET_VERSION, symbol="BTC-USDT", tf="4h", pattern="doubleBottom",
        direction="long", score=5, signal_time=T0, confirmed_time=T0 + TF_MS["4h"],
        closed_at=T0 + 2 * TF_MS["4h"], close=100.0, atr=2.0, level=99.0, volume_x=1.8,
        logged_at=T0 + 2 * TF_MS["4h"] + 30_000,
    )  # fmt: skip
    base.update(kw)
    return Case(**base)  # type: ignore[arg-type]


def test_first_move_matches_the_vectorised_rule() -> None:
    from greenmtm.analysis.indicators import atr

    s = random_walk(3, n=500)
    a = atr(s)
    starts = np.arange(20, 480, dtype=np.int64)
    for long in (True, False):
        for k, r in zip(starts.tolist(), first_moves(s, starts, long), strict=True):
            one = first_move(
                float(s.close[k]),
                float(a[k]),
                long,
                s.high[k + 1 :].tolist(),
                s.low[k + 1 :].tolist(),
            )
            assert (one.outcome, one.bars) == (r.outcome, r.bars)
            assert one.cost_r == pytest.approx(r.cost_r)


def test_store_is_append_only(tmp_path: Path) -> None:
    fs = ForwardStore(Store(tmp_path / "f.sqlite3"))
    c = case()
    assert fs.add(c) is True
    assert fs.add(case(close=1.0)) is False  # same id: the first stays
    assert fs.cases(RULESET_VERSION)[0][0].close == 100.0
    with fs.store.tx() as db, pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db.execute("UPDATE forward_cases SET close = 1")
    with fs.store.tx() as db, pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db.execute("DELETE FROM forward_cases")
    assert fs.resolve(c.id, Outcome("reached", 3, 0.05, 1)) is True
    assert fs.resolve(c.id, Outcome("failed", 1, 0.05, 2)) is False
    with fs.store.tx() as db, pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db.execute("UPDATE forward_outcomes SET outcome = 'failed'")
    assert fs.started(RULESET_VERSION, 5) == 5
    assert fs.started(RULESET_VERSION, 9) == 5  # set once
    t, other = fs.tallies(RULESET_VERSION)["4h"]
    assert (t.n, t.wins, other) == (1, 1, 0)


def test_resolve_uses_frozen_values_and_waits_for_the_horizon() -> None:
    tf: Timeframe = "4h"
    n = 30
    t = T0 + np.arange(n, dtype=np.int64) * TF_MS[tf]
    flat = np.full(n, 100.0)
    s = Series("BTC-USDT", tf, t, flat, flat + 0.5, flat - 0.5, flat, np.ones(n), None)
    c = case(confirmed_time=int(t[2]), close=100.0, atr=2.0)
    assert resolve(window(s, int(t[10]) + TF_MS[tf]), c, 0) is None  # 8 candles: undecided
    o = resolve(s, c, 1)
    assert o is not None and o.outcome == "open" and o.bars == HORIZON
    high = flat.copy() + 0.5
    high[6] = 102.5  # +1 ATR on the 4th candle after
    s2 = Series("BTC-USDT", tf, t, flat, high, flat - 0.5, flat, np.ones(n), None)
    o2 = resolve(s2, c, 1)
    assert o2 is not None and (o2.outcome, o2.bars) == ("reached", 4)
    assert o2.cost_r == pytest.approx(0.0015 * 100 / 2)
    assert resolve(s2, case(direction="short"), 1) is not None


def test_detection_has_no_look_ahead() -> None:
    """What the job logs candle by candle equals what the whole series shows afterwards."""
    s = market()
    tf: Timeframe = "4h"
    started = int(s.open_time[550]) + TF_MS[tf]
    logged: dict[str, Case] = {}
    for k in range(550, len(s)):
        now = int(s.open_time[k]) + TF_MS[tf] + SETTLE_MS
        w = window(s, now)
        for c in detect(w, analyze(w), "WALK-USDT", tf, "r", started, now):
            logged.setdefault(c.id, c)
    end = int(s.open_time[-1]) + TF_MS[tf] + SETTLE_MS
    whole = {
        c.id: c
        for c in detect(window(s, end), analyze(window(s, end)), "WALK-USDT", tf, "r", started, end)
    }
    assert logged, "the fixture should produce double confirmations"
    assert set(logged) == set(whole)
    for k, c in logged.items():
        w = whole[k]
        assert (c.close, c.level, c.closed_at, c.score) == (w.close, w.level, w.closed_at, w.score)
        assert c.atr == pytest.approx(w.atr)
        assert c.lag_ms == SETTLE_MS  # found on the first look after its candle closed


def test_compare_with_the_backtest() -> None:
    back = Record(1000, 520, 0.49, 0.55, 0.54)
    assert compare(Record(10, 5, 0.24, 0.76, 0.54), back) == "tooFew"
    assert compare(Record(40, 21, 0.37, 0.67, 0.54), back) == "consistent"
    assert compare(Record(40, 8, 0.1, 0.35, 0.54), back) == "worse"
    assert compare(Record(40, 34, 0.71, 0.93, 0.54), back) == "better"
    assert compare(Record(40, 21, 0.37, 0.67, 0.54), None) == "noBacktest"


def test_telegram_sends_and_never_leaks_the_token(caplog: pytest.LogCaptureFixture) -> None:
    seen: list[httpx.Request] = []

    def ok(req: httpx.Request) -> httpx.Response:
        seen.append(req)
        return httpx.Response(200, json={"ok": True})

    caplog.set_level(logging.INFO)
    Telegram(TOKEN, "42", httpx.Client(transport=httpx.MockTransport(ok))).send("hi")
    assert seen and seen[0].url.path == f"/bot{TOKEN}/sendMessage"
    assert b"chat_id=42" in seen[0].content
    assert TOKEN not in caplog.text and "SECRET" not in caplog.text

    bad = Telegram(
        TOKEN, "42", httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(401)))
    )
    with pytest.raises(AlertError) as e:
        bad.send("hi")
    assert str(e.value) == "HTTP 401"

    def down(req: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(f"cannot reach {req.url}")

    with pytest.raises(AlertError) as e2:
        Telegram(TOKEN, "42", httpx.Client(transport=httpx.MockTransport(down))).send("hi")
    assert "SECRET" not in str(e2.value) and e2.value.__cause__ is None
    assert "SECRET" not in repr(Settings(telegram_token=TOKEN, telegram_chat="42"))


def test_message_names_the_case_and_both_records() -> None:
    text = message(
        case(), Record(1173, 600, 0.48, 0.54, 0.54), "noEdge", Record(3, 1, 0.06, 0.79, 0.54), 2
    )
    assert "BTC-USDT 4h" in text and "Double bottom" in text and "5/6 checks" in text
    assert "not a trade signal" in text and "51% (48-54%, n 1173)" in text
    assert "1 of 3 reached, 2 not decided (too few to judge)" in text
    assert "verdict: noEdge" in text
    assert "not computed yet" in message(case(), None, None, Record(0, 0, 0, 0, 0.5), 0)


class FakeBot:
    name = "telegram"

    def __init__(self, fail: bool = False) -> None:
        self.sent: list[str] = []
        self.fail = fail

    def send(self, text: str) -> None:
        if self.fail:
            raise AlertError("HTTP 502")
        self.sent.append(text)


def test_job_logs_resolves_and_alerts_as_time_passes(tmp_path: Path) -> None:
    s = market()
    tf: Timeframe = "4h"
    db = Store(tmp_path / "j.sqlite3")
    fs = ForwardStore(db)
    bot = FakeBot()

    def load(sym: str, t: Timeframe, since: int, now: int) -> Series:
        if sym == "BAD-USDT":
            raise RuntimeError("offline")
        w = window(s, now)
        return Series(sym, t, w.open_time, w.open, w.high, w.low, w.close, w.volume, None)

    job = ForwardJob(fs, ResearchStore(db), load, ("WALK-USDT", "BAD-USDT"), (tf,), bot)
    new: list[Case] = []
    for k in range(550, len(s)):
        now = int(s.open_time[k]) + TF_MS[tf] + SETTLE_MS
        assert job.due(tf, now)
        job.tick(now)
        assert not job.due(tf, now + 1000)
        new += [c for c, _, _ in fs.cases(RULESET_VERSION) if c.logged_at == now]
    assert job.state.failed[tf] == ["BAD-USDT"]
    rows = fs.cases(RULESET_VERSION, "WALK-USDT", limit=500)
    assert rows and len(new) == len(rows)
    assert len(bot.sent) == len(rows)  # every case alerted once, on time
    assert all(a is not None and a.status == "sent" for _, _, a in rows)
    end = int(s.open_time[-1])
    for c, o, _ in rows:
        if c.confirmed_time + HORIZON * TF_MS[tf] <= end:
            assert o is not None  # decided once 20 candles passed
    assert "Backtest, double confirmed 4h: not computed yet" in bot.sent[0]


def test_late_cases_are_logged_but_not_alerted_and_failures_retry(tmp_path: Path) -> None:
    db = Store(tmp_path / "l.sqlite3")
    fs = ForwardStore(db)
    bot = FakeBot(fail=True)
    job = ForwardJob(fs, ResearchStore(db), lambda *a: market(), ("X-USDT",), ("4h",), bot)  # type: ignore[arg-type]
    fs.add(case(id="late", logged_at=T0 + 2 * TF_MS["4h"] + 2 * TF_MS["4h"]))
    fs.add(case(id="ok"))
    for i in range(4):
        job.alert(T0 + i)
    got = {c.id: a for c, _, a in fs.cases(RULESET_VERSION)}
    assert got["late"] == Alert("late", 0, None, T0)
    assert got["ok"] is not None and got["ok"].status == "failed" and got["ok"].tries == 3
    assert got["ok"].error == "HTTP 502"
    off = ForwardJob(fs, ResearchStore(db), lambda *a: market(), ("X-USDT",), ("4h",), None)  # type: ignore[arg-type]
    fs.add(case(id="quiet"))
    off.alert(T0)
    assert {c.id: a for c, _, a in fs.cases(RULESET_VERSION)}["quiet"] == Alert("off", 0, None, T0)


def test_api_serves_the_forward_log(tmp_path: Path) -> None:
    settings = Settings(db_path=tmp_path / "a.sqlite3", record_depth=False, record_trades=False)
    client = TestClient(create_app(settings))
    off = client.get("/api/v1/forward").json()
    assert off["running"] is False and off["alerts"] == "off" and off["cases"] == []
    assert [r["tf"] for r in off["records"]] == ["15m", "1h", "4h", "1d"]
    fs = ForwardStore(Store(settings.db_path))
    fs.add(case(id="a"))
    fs.add(case(id="b", symbol="ETH-USDT"))
    fs.resolve("a", Outcome("reached", 2, 0.04, 1))
    got = client.get("/api/v1/forward?symbol=btc-usdt").json()
    assert [c["id"] for c in got["cases"]] == ["a"]
    c = got["cases"][0]
    assert (
        c["outcome"] == "reached" and c["closedAt"] == T0 + 2 * TF_MS["4h"] and c["alert"] is None
    )
    four = next(r for r in got["records"] if r["tf"] == "4h")
    assert four["forward"]["n"] == 1 and four["other"] == 1 and four["compare"] == "noBacktest"
    assert client.get("/api/v1/forward?symbol=nope").status_code == 422
