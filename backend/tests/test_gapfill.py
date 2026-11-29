"""Gap candles (display only): spans, aggregation, source fallback, endpoint wiring."""

from __future__ import annotations

import math
import time

from greenmtm.api.orderflow_service import gap_spans
from greenmtm.common.series import Candle
from greenmtm.marketdata.binance import SourceUnavailable
from greenmtm.orderflow.gapfill import GapFiller, aggregate

M = 60_000
H = 3_600_000


def test_gap_spans_leading_inner_trailing() -> None:
    bars = [(17 * H, 17 * H + 5 * M), (17 * H + 5 * M, 17 * H + 10 * M), (18 * H, 18 * H + 5 * M)]
    spans = gap_spans(bars, 0, 19 * H, 5 * M)
    assert spans == [(0, 17 * H), (17 * H + 10 * M, 18 * H), (18 * H + 5 * M, 19 * H)]
    # Bars right up to now: no trailing span; bars before live_from are ignored.
    assert gap_spans([(-H, -H + 5 * M), (0, 5 * M)], 0, 6 * M, 5 * M) == []
    assert gap_spans([], 0, 2 * M, 5 * M) == []


def test_aggregate_taker_delta_and_unknown() -> None:
    mins = [Candle(i * M, 10 + i, 11 + i, 9 + i, 10.5 + i, 2.0, 1.5) for i in range(10)]
    bars = aggregate(mins, 5 * M, lambda t: True)
    assert [t for t, _, _ in bars] == [0, 5 * M]
    _, c, d = bars[0]
    assert (c.open, c.high, c.low, c.close, c.volume) == (10, 15, 9, 14.5, 10.0)
    assert d == 2 * 7.5 - 10  # taker bought 7.5 of 10 → delta +5
    no_taker = [Candle(i * M, 1, 1, 1, 1, 1.0) for i in range(5)]
    assert aggregate(no_taker, 5 * M, lambda t: True)[0][2] is None
    assert aggregate(mins, 5 * M, lambda t: t >= 5 * M)[0][0] == 5 * M
    assert math.isnan(no_taker[0].taker_buy)


class Down:
    def minutes(self, symbol: str, start: int, end: int) -> list[Candle]:
        raise SourceUnavailable("451")


class Okx:
    def __init__(self) -> None:
        self.calls = 0

    def minutes(self, symbol: str, start: int, end: int) -> list[Candle]:
        self.calls += 1
        return [Candle(t, 1, 2, 0.5, 1.5, 3.0) for t in range(start, end, M)]


def test_filler_falls_back_to_okx_and_caches() -> None:
    okx = Okx()
    f = GapFiller(Down(), okx)  # type: ignore[arg-type]
    fill, pending = f.get("SOL-USDT", 0, 10 * M + 123)
    deadline = time.time() + 5
    while fill is None and time.time() < deadline:
        time.sleep(0.02)
        fill, pending = f.get("SOL-USDT", 0, 10 * M + 123)
    assert fill is not None and fill.source == "okx" and not pending
    assert len(fill.candles) == 10
    f.get("SOL-USDT", 0, 10 * M)
    assert okx.calls == 1


def test_endpoint_adds_gap_candles(tmp_path) -> None:  # type: ignore[no-untyped-def]
    from greenmtm.analysis.orderflow import Params
    from greenmtm.api.orderflow_service import OrderflowService

    from .test_orderflow_api import NOW, FakeTicks

    f = GapFiller(Down(), Okx())  # type: ignore[arg-type]
    svc = OrderflowService(
        tmp_path / "of", FakeTicks(), None, history_days=2, now=lambda: NOW, gaps=f
    )
    deadline = time.time() + 30
    out = svc.orderflow("AAA-USDT", "15m", 2, None, None, Params(), "strong")
    while (out.pending or not out.gap_candles) and time.time() < deadline:
        time.sleep(0.1)
        out = svc.orderflow("AAA-USDT", "15m", 2, None, None, Params(), "strong")
    # Today 00:00-06:00 has no ticks (no recorder): 24 quarter-hour candles, OKX (no delta).
    assert out.gap_source == "okx"
    assert len(out.gap_candles) == 24
    assert out.gap_candles[0].t == NOW - 6 * H and out.gap_candles[0].delta is None
    assert all(b.t < NOW - 6 * H for b in out.bars)
    # Volume bars get no fill.
    assert svc.orderflow("AAA-USDT", "vol", 2, None, None, Params(), "strong").gap_candles == []


def test_binance_minutes_one_page() -> None:
    import httpx

    from greenmtm.marketdata.binance import BinanceKlines

    seen: dict[str, str] = {}

    def handler(req: httpx.Request) -> httpx.Response:
        seen.update(dict(req.url.params))
        rows = [[i * M, "1", "2", "0.5", "1.5", "10", 0, "0", 0, "7"] for i in range(3)]
        return httpx.Response(200, json=rows)

    k = BinanceKlines(httpx.Client(transport=httpx.MockTransport(handler)))
    got = k.minutes("SOL-USDT", M, 3 * M)
    assert [c.open_time for c in got] == [M, 2 * M]
    assert got[0].taker_buy == 7
    assert seen["interval"] == "1m" and seen["symbol"] == "SOLUSDT"
