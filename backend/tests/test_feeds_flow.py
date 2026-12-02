"""Hub aggregation, the collector's socket loop (fake sockets), the store and the flow API."""

from __future__ import annotations

import asyncio
import contextlib
import json
import math
from collections.abc import AsyncGenerator, AsyncIterator
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from greenmtm.api.app import create_app
from greenmtm.api.flow_service import bucket
from greenmtm.config import Settings
from greenmtm.feeds.collector import FlowCollector
from greenmtm.feeds.hub import MINUTE, SIZE_EVERY, Hub, Minute
from greenmtm.feeds.model import Funding, Liquidation, OpenInterest, Trade
from greenmtm.feeds.store import FlowStore
from greenmtm.store.sqlite import Store

T0 = 1_796_000_000_000 - 1_796_000_000_000 % MINUTE


def trade(
    t: int, usd: float, sell: bool = False, venue: Any = "BYBIT", market: Any = "FUT"
) -> Trade:
    return Trade(venue, market, "BTC", t, t + 30, 100.0, usd / 100.0, sell)


def test_hub_minutes_split_by_venue_market_and_side() -> None:
    h = Hub()
    h.publish(trade(T0 + 1, 1000))
    h.publish(trade(T0 + 2, 400, sell=True))
    h.publish(trade(T0 + 3, 50, venue="OKX", market="SPOT"))
    h.publish(trade(T0 + MINUTE + 1, 10))  # rolls Bybit perp into a new minute
    ms = h.minutes("BTC", 0)
    first = next(m for m in ms if m.venue == "BYBIT" and m.t == T0)
    assert (first.buy, first.sell, first.n) == (1000, 400, 2)
    assert any(m.venue == "OKX" and m.market == "SPOT" and m.buy == 50 for m in ms)
    taken, _ = h.drain("BTC")
    assert [m.t for m in taken] == [T0]  # only closed minutes go to the store
    assert h.drain("BTC") == ([], [])


def test_big_orders_are_the_top_one_percent_of_recent_sizes() -> None:
    h = Hub()
    for k in range(SIZE_EVERY):
        h.publish(trade(T0 + k, 10 + k % 7))
    h.publish(trade(T0 + SIZE_EVERY, 10_000))
    m = h.coin("BTC").current[("BYBIT", "FUT")]
    assert m.big_buy == 10_000


def test_open_interest_in_base_units_is_valued_at_the_last_price() -> None:
    h = Hub()
    h.publish(OpenInterest("BINANCE", "BTC", T0, T0, None, 5.0))  # no price yet: skipped
    assert "BINANCE" not in h.coin("BTC").oi
    h.publish(trade(T0 + 1, 100, venue="BINANCE"))
    h.publish(OpenInterest("BINANCE", "BTC", T0 + 2, T0 + 2, None, 5.0))
    assert h.coin("BTC").oi["BINANCE"] == (T0 + 2, 500.0)
    h.publish(Funding("BINANCE", "BTC", T0 + 3, T0 + 3, 0.01, T0 + 9))
    m = h.coin("BTC").current[("BINANCE", "FUT")]
    assert (m.oi, m.funding) == (500.0, 0.01)


def test_latency_and_slow_subscribers_never_block() -> None:
    async def go() -> None:
        h = Hub()
        s = h.subscribe("BTC")
        maxsize = s.queue.maxsize
        for k in range(maxsize + 5):
            h.publish(trade(T0 + k, 1))
        assert s.dropped == 5 and s.queue.qsize() == maxsize
        lat = h.latency("BTC", "BYBIT")
        assert lat == (30.0, 30.0)
        h.publish(Liquidation("OKX", "BTC", T0, T0 + 5, 100, 2, "long"))
        h.unsubscribe("BTC", s)
        assert not h.coin("BTC").subs

    asyncio.run(go())


def test_bucket_sums_and_keeps_last_values() -> None:
    t5 = T0 - T0 % (5 * MINUTE)
    rows = [
        Minute("BYBIT", "FUT", t5, 1, 2, 0, 0, 1, 100.0, 10.0, 0.01),
        Minute("BYBIT", "FUT", t5 + MINUTE, 3, 4, 1, 0, 2, 101.0, None, None),
        Minute("OKX", "FUT", t5 + MINUTE, 5, 0, 0, 0, 1, 99.0, None, None),
    ]
    b, okx = bucket(rows, 5)
    assert (b.t, b.venue, b.buy, b.sell, b.big_buy, b.n) == (t5, "BYBIT", 4, 6, 1, 3)
    assert (b.close, b.oi, b.funding) == (101.0, 10.0, 0.01)
    assert (okx.venue, okx.buy) == ("OKX", 5)
    assert len(bucket(rows, 1)) == 3


def test_store_round_trip(tmp_path: Path) -> None:
    fs = FlowStore(Store(tmp_path / "f.sqlite3"))
    m = Minute("OKX", "SPOT", T0, 1, 2, 0, 0, 3, 99.0, None, None)
    liq = Liquidation("BYBIT", "BTC", T0, T0 + 1, 100.0, 0.5, "short")
    fs.put("BTC", [m], [liq])
    fs.put("BTC", [m], [])  # same minute again: replaced, not doubled
    assert fs.minutes("BTC", 0) == [m]
    assert fs.liqs("BTC", 0) == [liq]
    fs.prune(T0 + 1)
    assert fs.minutes("BTC", 0) == [] and fs.liqs("BTC", 0) == []


class FakeSocket:
    def __init__(self, frames: list[str]) -> None:
        self.frames = frames
        self.sent: list[str] = []

    async def send(self, message: str) -> None:
        self.sent.append(message)

    def __aiter__(self) -> AsyncIterator[str]:
        async def gen() -> AsyncIterator[str]:
            for f in self.frames:
                yield f
            await asyncio.sleep(3600)

        return gen()


def test_collector_reads_frames_into_the_hub_and_resubscribes() -> None:
    bybit_trade = json.dumps(
        {
            "topic": "publicTrade.BTCUSDT",
            "data": [{"T": T0, "s": "BTCUSDT", "S": "Buy", "v": "0.5", "p": "100"}],
        }
    )
    sockets: list[FakeSocket] = []

    @contextlib.asynccontextmanager
    async def connect(url: str) -> AsyncGenerator[FakeSocket]:
        s = FakeSocket([bybit_trade, "pong", "not json"] if "linear" in url else [])
        sockets.append(s)
        yield s

    async def go() -> None:
        c = FlowCollector(None, ("BTC",), venues=("BYBIT",), connect=connect)
        await c.start()
        await asyncio.sleep(0.05)
        m = c.hub.coin("BTC").current[("BYBIT", "FUT")]
        assert m.buy == 50.0
        assert all(s.sent and "subscribe" in s.sent[0] for s in sockets)
        assert {f.state for f in c.feeds["BTC"]} == {"live"}
        assert c.ensure("ETH") and c.collected() == ["BTC", "ETH"]
        await c.stop()

    asyncio.run(go())


def test_flow_api_history_and_stream(tmp_path: Path) -> None:
    settings = Settings(db_path=tmp_path / "a.sqlite3", record_depth=False, record_trades=False)
    col = FlowCollector(None, (), venues=("BYBIT",))
    col._running = True  # pyright: ignore[reportPrivateUsage]  (no sockets in this test)
    col.ensure = lambda base: True  # type: ignore[method-assign]
    col.hub.publish(trade(T0 + 1, 1000))
    col.hub.publish(Liquidation("BYBIT", "BTC", T0 + 2, T0 + 3, 100, 2, "long"))
    client = TestClient(create_app(settings, collector=col))
    r = client.get("/api/v1/flow/BTC-USDT", params={"minutes": 30 * 1440})
    assert r.status_code == 200
    body = r.json()
    assert body["base"] == "BTC"
    assert body["minutes"][0]["buy"] == 1000 and body["minutes"][0]["bigBuy"] == 0
    assert body["liquidations"][0] == {
        "t": T0 + 2,
        "venue": "BYBIT",
        "px": 100,
        "usd": 200,
        "side": "long",
    }
    with client.websocket_connect("/api/v1/flow/BTC-USDT/stream") as ws:
        first = json.loads(ws.receive_text())
        assert first["k"] == "status"  # no book recorder in this app: status comes first
        col.hub.publish(trade(T0 + 5, 10, sell=True))
        ev = json.loads(ws.receive_text())
        assert ev["k"] == "ev" and ev["e"][0][:4] == ["t", "BYBIT", "FUT", T0 + 5]
        assert ev["e"][0][7] == 1


def test_flow_stream_pushes_the_combined_live_book(tmp_path: Path) -> None:
    from greenmtm.depth.books import BybitBookMsg, CoinbaseBookMsg
    from greenmtm.depth.recorder import DepthRecorder, SymbolBooks

    settings = Settings(db_path=tmp_path / "b.sqlite3", record_depth=False, record_trades=False)
    store = Store(settings.db_path)
    rec = DepthRecorder(store, ())
    b = rec.books["BTC-USDT"] = SymbolBooks()
    b.bybit.handle(BybitBookMsg("snapshot", 1, [(99.5, 2.0)], [(100.5, 1.0)]))
    b.coinbase.handle(CoinbaseBookMsg("snapshot", [(99.5, 1.0)], [(100.5, 3.0)]))
    b.feeds["BYBIT"].set("live")
    b.feeds["COINBASE"].set("live")
    col = FlowCollector(None, (), venues=("BYBIT",))
    col.ensure = lambda base: True  # type: ignore[method-assign]
    client = TestClient(create_app(settings, recorder=rec, collector=col))
    with client.websocket_connect("/api/v1/flow/BTC-USDT/stream") as ws:
        book = json.loads(ws.receive_text())
        assert book["k"] == "book" and book["mid"] == 100.0
        k = math.floor(99.5 / book["bucket"])
        assert dict((int(x), v) for x, v in book["bids"])[k] == 3 * 99.5
        assert book["near"]["COINBASE"] == [99.5, 3 * 100.5]
        assert book["feeds"]["BYBIT"]["state"] == "live"
        assert book["feeds"]["BINANCE"]["state"] == "connecting"
        assert json.loads(ws.receive_text())["k"] == "status"
