"""Options call / put walls: the rule, the venue parsers (captured 2026-12-01) and the API."""

from __future__ import annotations

import asyncio
import json
import math
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from greenmtm.analysis.options import DAY_MS, OptionOi, profile, select, spot_estimate, walls
from greenmtm.api.app import create_app
from greenmtm.common.series import Candle
from greenmtm.config import Settings
from greenmtm.options.collector import OptionsCollector
from greenmtm.options.record import WallRecords
from greenmtm.options.store import OptionsStore, WallPoint
from greenmtm.options.venues import NoOptions, bybit, delta, deribit, okx
from greenmtm.store.sqlite import Store

S: dict[str, Any] = json.loads(
    (Path(__file__).parent / "fixtures" / "options" / "samples.json").read_text()
)
NOW = 1_796_200_000_000  # 2026-12-01 ~10:13 UTC
E1 = NOW + DAY_MS
E2 = NOW + 10 * DAY_MS


def oi(strike: float, kind: str, q: float, expiry: int = E1, venue: str = "DERIBIT") -> OptionOi:
    return OptionOi(venue, expiry, strike, kind, q, 100.0)  # type: ignore[arg-type]


# ------------------------------------------------------------------------------ the rule


def test_call_wall_above_spot_and_put_wall_below() -> None:
    rows = [
        oi(90, "C", 50),  # below spot: never the call wall
        oi(110, "C", 30),
        oi(120, "C", 40),
        oi(80, "P", 20),
        oi(95, "P", 25),
        oi(130, "P", 99),  # above spot: never the put wall
    ]
    w = walls(profile(rows), 100)
    assert (w.call_wall, w.call_wall_oi) == (120, 40)
    assert (w.put_wall, w.put_wall_oi) == (95, 25)
    assert (w.call_oi, w.put_oi) == (120, 144)


def test_venues_and_expiries_add_up_per_strike() -> None:
    rows = [oi(110, "C", 10), oi(110, "C", 15, E2, "OKX"), oi(120, "C", 20)]
    assert walls(profile(rows), 100).call_wall == 110


def test_tie_goes_to_the_strike_nearest_spot() -> None:
    rows = [oi(130, "C", 10), oi(110, "C", 10), oi(70, "P", 5), oi(90, "P", 5)]
    w = walls(profile(rows), 100)
    assert (w.call_wall, w.put_wall) == (110, 90)


def test_no_open_interest_means_no_wall() -> None:
    w = walls(profile([oi(110, "C", 0), oi(90, "C", 7)]), 100)
    assert w.call_wall is None and w.put_wall is None


def test_mirrored_book_mirrors_the_walls() -> None:
    """Strikes reflected around spot with calls and puts swapped swap the walls."""
    rows = [oi(104, "C", 3), oi(112, "C", 9), oi(96, "P", 4), oi(85, "P", 6), oi(118, "C", 2)]
    twin = [oi(200 - r.strike, "P" if r.kind == "C" else "C", r.oi) for r in rows]
    w, m = walls(profile(rows), 100), walls(profile(twin), 100)
    assert m.put_wall == 200 - (w.call_wall or 0) and m.call_wall == 200 - (w.put_wall or 0)


def test_expiry_windows_and_expired_options() -> None:
    rows = [oi(110, "C", 1, NOW - 1), oi(110, "C", 2, E1), oi(120, "C", 3, E2)]
    assert [r.oi for r in select(rows, NOW, "all")] == [2, 3]
    assert [r.oi for r in select(rows, NOW, "next")] == [2]
    assert [r.oi for r in select(rows, NOW, "7d")] == [2]
    assert [r.oi for r in select(rows, NOW, "30d")] == [2, 3]


def test_spot_is_the_nearest_expiry_median() -> None:
    rows = [
        OptionOi("DERIBIT", E1, 1, "C", 1, 99.0),
        OptionOi("OKX", E1, 1, "C", 1, 101.0),
        OptionOi("DERIBIT", E2, 1, "C", 1, 150.0),
        OptionOi("DELTA", E1, 1, "C", 1, math.nan),
    ]
    assert spot_estimate(rows) == 100.0
    assert spot_estimate([]) is None


# ------------------------------------------------------------------------- venue parsers


def test_deribit_inverse_and_usdc_rows() -> None:
    rows = deribit("BTC").parse([S["deribit_btc"], S["deribit_usdc"]])
    first = rows[0]
    assert (first.venue, first.strike, first.kind, first.oi) == ("DERIBIT", 80000, "C", 8474.9)
    assert first.expiry == 1_798_185_600_000  # 25 Dec 2026 08:00 UTC
    assert any(r.underlying > 0 for r in rows)
    # BTC_USDC rows join the inverse ones; other coins' USDC rows do not.
    n_usdc = sum(
        1 for x in S["deribit_usdc"]["result"] if x["instrument_name"].startswith("BTC_USDC")
    )
    assert len(rows) == len(S["deribit_btc"]["result"]) + n_usdc


def test_deribit_decimal_strikes_and_usdc_only_coins() -> None:
    src = deribit("XRP")
    assert len(src.calls) == 1  # no inverse book for XRP
    rows = src.parse([S["deribit_usdc"]])
    assert 1.5 in {r.strike for r in rows}
    with pytest.raises(NoOptions):
        deribit("DOGE").parse([S["deribit_usdc"]])


def test_okx_rows_use_coin_open_interest_and_index() -> None:
    rows = okx("BTC").parse([S["okx_btc"], S["okx_index"]])
    r = rows[0]
    assert (r.venue, r.strike, r.kind, r.oi, r.underlying) == ("OKX", 30000, "P", 2318.12, 59893)
    assert r.expiry == 1_806_048_000_000  # 26 Mar 2027 08:00 UTC
    with pytest.raises(NoOptions):
        okx("DOGE").parse([{"code": "51000", "data": [], "msg": "Parameter instFamily error"}, {}])
    with pytest.raises(ValueError, match="OKX"):
        okx("BTC").parse([{"code": "50011", "msg": "Too Many Requests"}, {}])


def test_delta_rows_are_in_coin_and_expire_at_noon() -> None:
    rows = delta("BTC").parse([S["delta_btc"]])
    r = rows[0]
    assert (r.venue, r.strike, r.kind, r.oi) == ("DELTA", 63600, "C", 665.746)
    assert r.expiry == 1_796_299_200_000  # 3 Dec 2026 12:00 UTC
    with pytest.raises(NoOptions):
        delta("DOGE").parse([{"success": True, "result": []}])


def test_bybit_documented_format() -> None:
    """Bybit refuses this sandbox (geo rule): a sample in its documented v5 format."""
    body = {
        "retCode": 0,
        "retMsg": "SUCCESS",
        "result": {
            "category": "option",
            "list": [
                {"symbol": "BTC-25DEC26-70000-C-USDT", "openInterest": "12.5", "underlyingPrice": "60010"},
                {"symbol": "BTC-25DEC26-50000-P", "openInterest": "8", "underlyingPrice": "60010"},
                {"symbol": "ETH-25DEC26-2000-C", "openInterest": "99", "underlyingPrice": "1700"},
            ],
        },
    }  # fmt: skip
    rows = bybit("BTC").parse([body])
    assert [(r.strike, r.kind, r.oi) for r in rows] == [(70000, "C", 12.5), (50000, "P", 8)]
    with pytest.raises(ValueError, match="Bybit"):
        bybit("BTC").parse([{"retCode": 10001, "retMsg": "params error"}])


# --------------------------------------------------------------------- collector and API


def fake_fetch(fail: set[str]) -> Any:
    async def fetch(url: str, q: dict[str, str]) -> Any:
        if any(f in url for f in fail):
            raise ConnectionError("refused")
        if "deribit" in url:
            return S["deribit_usdc"] if q["currency"] == "USDC" else S["deribit_btc"]
        if "index-tickers" in url:
            return S["okx_index"]
        if "okx" in url:
            return S["okx_btc"]
        if "delta" in url:
            return S["delta_btc"]
        return {"retCode": 0, "result": {"list": []}}

    return fetch


@pytest.fixture
def frozen(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("greenmtm.options.collector.now_ms", lambda: NOW)
    monkeypatch.setattr("greenmtm.api.options_service.now_ms", lambda: NOW)


@pytest.mark.usefixtures("frozen")
def test_one_venue_failing_never_blocks_the_others(tmp_path: Path) -> None:
    store = OptionsStore(Store(tmp_path / "o.sqlite3"))
    c = OptionsCollector(store, fetch=fake_fetch({"delta"}))
    asyncio.run(c.poll("BTC"))
    st = {v: s.state for v, s in c.coins["BTC"].venues.items()}
    assert st == {"DERIBIT": "live", "OKX": "live", "BYBIT": "none", "DELTA": "error"}
    assert c.coins["BTC"].spot is not None
    (p,) = store.history("BTC", "all", 0)
    assert p.t == NOW and p.call_wall is not None and p.call_wall >= p.spot


@pytest.mark.usefixtures("frozen")
def test_options_endpoint(tmp_path: Path) -> None:
    settings = Settings(db_path=tmp_path / "a.sqlite3", record_depth=False, record_trades=False)
    col = OptionsCollector(
        OptionsStore(Store(settings.db_path)), fetch=fake_fetch(set()), poll_s=3600
    )
    with TestClient(create_app(settings, options=col)) as client:
        r = client.get("/api/v1/options/BTC-USDT", params={"expiry": "30d"})
        assert r.status_code == 200
        d = r.json()
        assert d["collecting"] and d["coins"] == ["BTC"] and d["expiry"] == "30d"
        assert d["callWall"] >= d["spot"] >= d["putWall"]
        assert d["callWallUsd"] > 0 and d["putCall"] > 0
        assert {v["venue"]: v["state"] for v in d["venues"]}["OKX"] == "live"
        assert d["history"][0]["callWall"] is not None
        assert client.get("/api/v1/options/BTC-USDT?expiry=1y").status_code == 422


def test_options_off(tmp_path: Path) -> None:
    settings = Settings(
        db_path=tmp_path / "b.sqlite3",
        record_depth=False,
        record_trades=False,
        record_options=False,
    )
    assert TestClient(create_app(settings)).get("/api/v1/options/BTC-USDT").status_code == 503


class FakeOkx:
    """1m candles drifting up into the wall and back down (OKX stand-in)."""

    def minutes(self, symbol: str, start: int, end: int) -> list[Candle]:
        out: list[Candle] = []
        t = start - start % 60_000
        while t < end:
            k = (t - start) // 60_000
            px = 100 + 4 * math.sin(k / 40)
            out.append(Candle(t, px, px + 0.6, px - 0.6, px, 1.0))
            t += 60_000
        return out


def test_wall_record_endpoint(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    now = NOW + 2 * DAY_MS
    monkeypatch.setattr("greenmtm.api.options_service.now_ms", lambda: now)
    store = OptionsStore(Store(tmp_path / "r.sqlite3"))
    for t in range(NOW, now, 60_000):
        store.put("BTC", {"all": WallPoint(t, 100, 103, 1, 97, 1, 1, 1)})
    settings = Settings(db_path=tmp_path / "r.sqlite3", record_depth=False, record_trades=False)
    col = OptionsCollector(store, fetch=fake_fetch(set()), poll_s=3600)
    client = TestClient(
        create_app(settings, options=col, wall_records=WallRecords(store, FakeOkx()))
    )
    d = client.get("/api/v1/options/BTC-USDT/record").json()
    assert d["bars"] > 500 and d["since"] == NOW and d["ruleset"]
    assert d["walls"]["n"] > 0 and d["controls"]["n"] > 0
    assert d["walls"]["breakEven"] == 0.5
    assert {x["side"] for x in d["touches"]} == {"call", "put"}
