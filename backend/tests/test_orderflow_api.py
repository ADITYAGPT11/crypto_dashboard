"""The order-flow endpoint end to end on synthetic ticks (no network)."""

from __future__ import annotations

import time
from datetime import UTC, date, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from greenmtm.api.app import create_app
from greenmtm.analysis.orderflow import Params
from greenmtm.api.orderflow_service import OrderflowService
from greenmtm.config import Settings
from greenmtm.orderflow.ticks import Trades

from .test_orderflow import synthetic_trades

NOW = int(datetime(2026, 11, 5, 6, tzinfo=UTC).timestamp() * 1000)


class FakeTicks:
    def __init__(self) -> None:
        self.calls: list[date] = []

    def day(self, symbol: str, day: date) -> Trades | None:
        self.calls.append(day)
        return synthetic_trades(day, day.day)


def test_orderflow_endpoint(tmp_path: Path) -> None:
    ticks = FakeTicks()
    flow = OrderflowService(tmp_path / "of", ticks, None, history_days=3, now=lambda: NOW)
    settings = Settings(db_path=tmp_path / "t.sqlite3", record_depth=False, record_trades=False)
    client = TestClient(create_app(settings, orderflow=flow))

    body = client.get("/api/v1/orderflow/AAA-USDT", params={"bars": "15m", "days": 2}).json()
    deadline = time.time() + 30
    while body["pending"] and time.time() < deadline:
        time.sleep(0.2)
        body = client.get("/api/v1/orderflow/AAA-USDT", params={"bars": "15m", "days": 2}).json()
    assert body["pending"] == []
    assert body["days"] == ["2026-11-02", "2026-11-03", "2026-11-04"]
    # Today has no recorder here, so the view is yesterday (2 days shown = yesterday + today).
    assert len(body["bars"]) == 96
    bar = body["bars"][0]
    assert {"t", "o", "h", "l", "c", "rows", "buyImb", "sellImb", "delta"} <= set(bar)
    assert all(len(r) == 4 for r in bar["rows"])
    assert body["sessions"] and body["sessions"][-1]["poc"] > 0
    assert body["record"]["breakEven"] == 0.5
    for c in body["confirmations"]:
        assert c["checks"][0]["id"] == "context"
    # Cached days are not fetched again.
    calls = len(ticks.calls)
    client.get("/api/v1/orderflow/AAA-USDT", params={"bars": "5m", "days": 1})
    assert len(ticks.calls) == calls


def test_orderflow_rejects_bad_bars(tmp_path: Path) -> None:
    flow = OrderflowService(tmp_path / "of", FakeTicks(), None, history_days=1, now=lambda: NOW)
    settings = Settings(db_path=tmp_path / "t.sqlite3", record_depth=False, record_trades=False)
    client = TestClient(create_app(settings, orderflow=flow))
    assert client.get("/api/v1/orderflow/AAA-USDT", params={"bars": "7m"}).status_code == 422


def test_days_on_screen_download_first(tmp_path: Path) -> None:
    ticks = FakeTicks()
    # One download at a time, so the order is the submission order.
    flow = OrderflowService(
        tmp_path / "of", ticks, None, history_days=5, now=lambda: NOW, workers=1
    )
    flow.orderflow("AAA-USDT", "15m", 2, None, None, Params(), "strong")
    deadline = time.time() + 30
    while len(ticks.calls) < 5 and time.time() < deadline:
        time.sleep(0.1)
    assert ticks.calls[0] == date(2026, 11, 4)  # yesterday first
    assert ticks.calls == sorted(ticks.calls, reverse=True)
