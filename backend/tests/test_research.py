"""The pooled study (``research/``): statistics, the split, verdicts, storage, job and API."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.confirmation import Record
from greenmtm.api.app import create_app
from greenmtm.common.series import Series
from greenmtm.common.timeframes import TF_MS, Timeframe
from greenmtm.config import Settings
from greenmtm.research.job import ResearchJob
from greenmtm.research.pooled import MIN_N, Study, run, verdict_of
from greenmtm.research.stats import benjamini_hochberg, binom_sf
from greenmtm.research.store import ResearchStore
from greenmtm.store.sqlite import Store

from .helpers import random_walk

NOW = 1_794_400_000_000  # 2026-11-10


def test_binomial_tail_matches_a_direct_sum() -> None:
    for k, n, p in ((0, 10, 0.5), (7, 10, 0.5), (10, 10, 0.5), (60, 100, 0.55), (3, 5, 0.9)):
        direct = sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))
        assert abs(binom_sf(k, n, p) - direct) < 1e-12
    assert binom_sf(11, 10, 0.5) == 0.0
    assert binom_sf(5_200, 10_000, 0.5) < 1e-4  # large n stays finite and small


def test_benjamini_hochberg_step_up() -> None:
    # Sorted: .001 .008 .039 .041 .042 .06 ; q .05, m 6 → thresholds .0083 .0167 .025 .033 .042 .05
    p = [0.039, 0.001, 0.06, 0.008, 0.041, 0.042]
    assert benjamini_hochberg(p, 0.05) == [False, True, False, True, False, False]
    assert benjamini_hochberg([0.01, 0.02, 0.03], 0.05) == [True, True, True]
    assert benjamini_hochberg([0.5, 0.9], 0.05) == [False, False]
    assert benjamini_hochberg([], 0.05) == []


def rec(wins: int, n: int, low: float, high: float, be: float = 0.54) -> Record:
    return Record(n, wins, low, high, be)


def test_verdicts() -> None:
    good, bad = rec(70, 100, 0.6, 0.78), rec(40, 100, 0.31, 0.5)
    assert verdict_of(good, good, good, True) == "edge"
    assert verdict_of(good, bad, good, True) == "inSampleOnly"
    assert verdict_of(bad, bad, rec(80, 200, 0.33, 0.47), False) == "below"
    flat = rec(50, 100, 0.4, 0.6)
    assert verdict_of(flat, flat, flat, False) == "noEdge"
    assert verdict_of(rec(5, MIN_N - 1, 0.1, 0.3), good, good, True) == "tooFew"


def walk_loader(sym: str, tf: Timeframe, since: int, now: int) -> Series:
    """The test fixture's walk: trending stretches (drift held for 50 candles)."""
    if sym == "BAD-USDT":
        raise RuntimeError("offline")
    n = (now - since) // TF_MS[tf]
    w = random_walk(sum(map(ord, sym)), n=int(n), tf=tf)
    shift = since - int(w.open_time[0])
    return Series(sym, tf, w.open_time + shift, w.open, w.high, w.low, w.close, w.volume, None)


def iid_loader(sym: str, tf: Timeframe, since: int, now: int) -> Series:
    """A pure random walk: independent returns, nothing to find."""
    n = int((now - since) // TF_MS[tf])
    rng = np.random.default_rng(sum(map(ord, sym)))
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    open_ = np.concatenate([[100.0], close[:-1]])
    wick = np.abs(rng.normal(0, 0.004, (2, n))) * close
    high = np.maximum(open_, close) + wick[0]
    low = np.minimum(open_, close) - wick[1]
    t = since + np.arange(n, dtype=np.int64) * TF_MS[tf]
    vol = rng.lognormal(5, 0.5, n)
    return Series(sym, tf, t, open_, high, low, close, vol, None)


def study() -> Study:
    return run(walk_loader, ["AAA-USDT", "BBB-USDT", "BAD-USDT"], "4h", days=400, now=NOW)


def test_pooled_study_on_random_walks() -> None:
    st = study()
    assert st.coins == ["AAA-USDT", "BBB-USDT"] and st.failed == ["BAD-USDT"]
    assert st.since < st.split_at < st.until
    g = {x.group: x for x in st.groups}
    assert {"all", "base:long", "base:short"} <= set(g)
    for x in st.groups:
        assert x.all.n == x.y1.n + x.y2.n and x.all.wins == x.y1.wins + x.y2.wins
        assert 0.5 < x.all.break_even < 0.75  # costs always raise it above 50%
    assert g["base:long"].verdict == "control" and g["base:long"].p_y1 is None
    assert st.tested == sum(1 for x in st.groups if x.p_y1 is not None)
    assert st.passed == sum(x.fdr_pass for x in st.groups)
    # The fixture trends in stretches, so follow-through has something real to catch: the study
    # finds it in year 1 and it holds in year 2.
    assert g["double"].verdict == "edge"


def test_a_pure_random_walk_shows_no_edge() -> None:
    syms = [f"C{i}-USDT" for i in range(6)]
    st = run(iid_loader, syms, "4h", days=600, now=NOW)
    assert st.tested > 5
    assert not any(x.verdict == "edge" for x in st.groups)


def test_store_round_trip_and_job(tmp_path: Path) -> None:
    store = ResearchStore(Store(tmp_path / "r.sqlite3"))
    calls: list[Timeframe] = []

    def runner(_db: str, symbols: list[str], tf: Timeframe, days: int) -> Study:
        calls.append(tf)
        return run(walk_loader, symbols, tf, days, now=NOW)

    job = ResearchJob(store, tmp_path / "r.sqlite3", ("AAA-USDT",), days=200, runner=runner)
    assert job.due("4h", NOW)
    st = job.run_once("4h")
    got = store.get("4h")
    assert got is not None and got[1] == RULESET_VERSION
    assert got[0] == st
    assert not job.due("4h", NOW) and calls == ["4h"]
    assert job.state.running is None


def test_api_serves_the_stored_study(tmp_path: Path) -> None:
    settings = Settings(db_path=tmp_path / "a.sqlite3", record_depth=False, record_trades=False)
    app = create_app(settings)
    client = TestClient(app)
    missing = client.get("/api/v1/research?tf=4h").json()
    assert missing["state"] == "missing" and missing["groups"] == []
    ResearchStore(Store(settings.db_path)).put(study(), RULESET_VERSION)
    got = client.get("/api/v1/research?tf=4h").json()
    assert got["state"] == "ready" and got["current"] is True
    assert got["coins"] == ["AAA-USDT", "BBB-USDT"] and got["costPct"] == 0.0015
    first = got["groups"][0]
    assert {"group", "y1", "y2", "all", "fdrPass", "verdict"} <= set(first)
    assert client.get("/api/v1/research?tf=7m").status_code == 422
