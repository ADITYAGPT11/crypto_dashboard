"""Venue parsers against messages captured from the live public feeds (2026-11-30)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from greenmtm.feeds.model import Funding, Liquidation, OpenInterest, Trade
from greenmtm.feeds.venues import BUILDERS, Stream, binance, bybit, coinbase, delta, okx

SAMPLES: dict[str, list[Any]] = json.loads(
    (Path(__file__).parent / "fixtures" / "feeds" / "samples.json").read_text()
)
R = 1_796_051_800_000


def run(s: Stream, msgs: list[Any]) -> list[Any]:
    out: list[Any] = []
    for m in msgs:
        out += s.parse(m, R)
    return out


def test_binance_perp_trade_liquidation_and_funding() -> None:
    s = binance("BTC")[0][0]
    agg = {
        "stream": "btcusdt@aggTrade",
        "data": {
            "e": "aggTrade",
            "E": 1,
            "s": "BTCUSDT",
            "p": "58841.50",
            "q": "0.164",
            "T": 7,
            "m": True,
        },
    }
    (t,) = s.parse(agg, R)
    assert t == Trade("BINANCE", "FUT", "BTC", 7, R, 58841.5, 0.164, True)
    ev = run(s, SAMPLES["binance_fut"])
    f = [e for e in ev if isinstance(e, Funding)]
    assert f and f[0].pct == 0.002848 * 1 and f[0].next == 1796054400000
    liq = {
        "data": {
            "e": "forceOrder",
            "o": {"s": "BTCUSDT", "S": "SELL", "ap": "100", "z": "2", "T": 5},
        }
    }
    assert s.parse(liq, R) == [Liquidation("BINANCE", "BTC", 5, R, 100.0, 2.0, "long")]


def test_binance_oi_poll_is_valued_later() -> None:
    p = binance("BTC")[1][0]
    (oi,) = p.parse({"openInterest": "10659.5", "symbol": "BTCUSDT", "time": 9}, R)
    assert oi == OpenInterest("BINANCE", "BTC", 9, R, None, 10659.5)
    assert p.parse({"code": 0, "msg": "restricted"}, R) == []


def test_okx_contracts_become_base_units() -> None:
    s = okx("BTC")[0][0]
    assert s.prepare is not None
    s.prepare[1]({"code": "0", "data": [{"ctVal": "0.01"}]}, s.ctx)
    ev = run(s, SAMPLES["okx"])
    trades = [e for e in ev if isinstance(e, Trade)]
    perp = next(e for e in trades if e.market == "FUT")
    spot = next(e for e in trades if e.market == "SPOT")
    raw_sz = next(
        float(d["sz"])
        for m in SAMPLES["okx"]
        if m.get("arg", {}).get("instId") == "BTC-USDT-SWAP" and "data" in m
        for d in m["data"]
        if m["arg"]["channel"] == "trades"
    )
    assert abs(perp.qty - raw_sz * 0.01) < 1e-12
    assert spot.qty < 1
    assert any(isinstance(e, OpenInterest) and e.usd and e.usd > 1e9 for e in ev)
    assert any(isinstance(e, Funding) and abs(e.pct - 0.00426683289983) < 1e-12 for e in ev)
    liq = {
        "arg": {"channel": "liquidation-orders", "instType": "SWAP"},
        "data": [
            {
                "instId": "BTC-USDT-SWAP",
                "details": [{"posSide": "short", "bkPx": "100", "sz": "3", "ts": "4"}],
            },
            {
                "instId": "ETH-USDT-SWAP",
                "details": [{"posSide": "long", "bkPx": "1", "sz": "1", "ts": "4"}],
            },
        ],
    }
    assert s.parse(liq, R) == [Liquidation("OKX", "BTC", 4, R, 100.0, 0.03, "short")]


def test_okx_skips_swap_trades_until_contract_value_known() -> None:
    s = okx("BTC")[0][0]
    ev = run(s, SAMPLES["okx"])
    assert all(e.market == "SPOT" for e in ev if isinstance(e, Trade))


def test_bybit_trades_tickers_and_liquidations() -> None:
    lin, spot = bybit("BTC")[0]
    ev = run(lin, SAMPLES["bybit_linear"])
    t = next(e for e in ev if isinstance(e, Trade))
    assert t.market == "FUT" and t.sell and t.qty == 0.02
    oi = next(e for e in ev if isinstance(e, OpenInterest))
    assert oi.usd and oi.usd > 1e9
    f = next(e for e in ev if isinstance(e, Funding))
    assert f.next > 0
    st = run(spot, SAMPLES["bybit_spot"])
    assert st and all(isinstance(e, Trade) and e.market == "SPOT" for e in st)
    liq = {
        "topic": "allLiquidation.BTCUSDT",
        "data": [{"T": 3, "s": "BTCUSDT", "S": "Buy", "v": "0.5", "p": "100"}],
    }
    assert lin.parse(liq, R) == [Liquidation("BYBIT", "BTC", 3, R, 100.0, 0.5, "long")]


def test_coinbase_side_is_the_makers() -> None:
    s = coinbase("BTC")[0][0]
    ev = run(s, SAMPLES["coinbase"])
    raw = [m for m in SAMPLES["coinbase"] if m.get("type") == "match"]
    assert len(ev) == len(raw)
    for e, m in zip(ev, raw, strict=True):
        assert isinstance(e, Trade)
        assert e.sell == (m["side"] == "buy")
        assert e.t > 1_700_000_000_000


def test_delta_contracts_microseconds_and_percent_funding() -> None:
    s = delta("BTC")[0][0]
    assert s.prepare is not None
    s.prepare[1]({"result": {"contract_value": "0.001"}}, s.ctx)
    ev = run(s, SAMPLES["delta"])
    t = next(e for e in ev if isinstance(e, Trade))
    raw = next(m for m in SAMPLES["delta"] if m.get("type") == "all_trades")
    assert abs(t.qty - raw["size"] * 0.001) < 1e-12
    assert t.t == raw["timestamp"] // 1000
    assert t.sell == (raw["seller_role"] == "taker")
    f = next(e for e in ev if isinstance(e, Funding))
    assert abs(f.pct - 0.0015297219486202288) < 1e-15
    assert any(isinstance(e, OpenInterest) and e.usd for e in ev)


def test_every_venue_builds_streams_for_a_base() -> None:
    for venue, build in BUILDERS.items():
        streams, _ = build("ETH")
        assert streams and all(s.venue == venue for s in streams)
        assert all(s.url.startswith("wss://") for s in streams)


def test_garbage_never_raises() -> None:
    junk: list[Any] = [
        None,
        "pong",
        3,
        [],
        {},
        {"data": None},
        {"topic": "publicTrade.X", "data": [{}]},
    ]
    for venue, build in BUILDERS.items():
        streams, polls = build("BTC")
        for x in [*streams, *polls]:
            for j in junk:
                assert x.parse(j, R) == [], (venue, j)
