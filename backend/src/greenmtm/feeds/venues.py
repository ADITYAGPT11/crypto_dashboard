"""Where each exchange's public feeds live and how their messages map to ``feeds.model``.

One block per venue: the streams to open (URL, subscribe messages, app-level ping), the REST
polls for what has no stream, and a pure ``parse`` per stream (raw JSON in, events out), so
every mapping is tested against captured messages (``tests/fixtures/feeds``).

Coverage (perpetual = FUT):

| venue    | trades       | liquidations | open interest       | funding        |
| -------- | ------------ | ------------ | ------------------- | -------------- |
| Binance  | spot + perp  | perp stream  | REST poll (10 s)    | markPrice 1 s  |
| OKX      | spot + perp  | stream       | stream              | stream         |
| Bybit    | spot + perp  | stream       | tickers stream      | tickers stream |
| Coinbase | spot (USD)   | no           | no                  | no             |
| Delta    | perp (USD)   | no           | ticker stream       | stream         |

Binance's liquidation stream sends at most one order per second per symbol (its own rule), so
Binance liquidation totals are a floor. Contract sizes: OKX swaps and Delta perps trade in
contracts (x contract value); the others in base units.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from greenmtm.feeds.model import Event, Funding, Liquidation, Market, OpenInterest, Trade, Venue

Parser = Callable[[Any, int], list[Event]]


@dataclass(slots=True)
class Ctx:
    """Per-instrument facts learned at connect time or from the stream itself."""

    #: Contract value in base units (OKX swaps, Delta perps); 0 until known.
    ct_val: float = 0.0
    #: Last known next-funding time (Bybit sends it only on change).
    next_funding: int = 0


@dataclass(slots=True)
class Stream:
    venue: Venue
    name: str
    url: str
    subscribe: list[Any]
    parse: Parser
    #: App-level keep-alive: (message, every seconds); None = protocol pings only.
    ping: tuple[str, float] | None = None
    #: REST call that fills ``ctx`` before the stream is useful: (url, reader).
    prepare: tuple[str, Callable[[Any, Ctx], None]] | None = None
    ctx: Ctx = field(default_factory=Ctx)


@dataclass(slots=True)
class Poll:
    venue: Venue
    name: str
    url: str
    every: float
    parse: Parser


def _f(v: Any) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return math.nan
    return x


def _i(v: Any) -> int:
    x = _f(v)
    return int(x) if math.isfinite(x) else 0


def _ok(*xs: float) -> bool:
    return all(math.isfinite(x) for x in xs)


# ------------------------------------------------------------------------------- Binance


def _binance_parse(base: str, market: Market) -> Parser:
    def parse(msg: Any, recv: int) -> list[Event]:
        d = msg.get("data", msg) if isinstance(msg, dict) else None
        if not isinstance(d, dict):
            return []
        e = d.get("e")
        if e == "aggTrade":
            px, q = _f(d.get("p")), _f(d.get("q"))
            if not _ok(px, q):
                return []
            return [Trade("BINANCE", market, base, _i(d.get("T")), recv, px, q, bool(d.get("m")))]
        if e == "forceOrder":
            o = d.get("o") or {}
            px = _f(o.get("ap")) or _f(o.get("p"))
            q = _f(o.get("z")) or _f(o.get("q"))
            if not _ok(px, q):
                return []
            side = "long" if o.get("S") == "SELL" else "short"
            return [Liquidation("BINANCE", base, _i(o.get("T")), recv, px, q, side)]
        if e == "markPriceUpdate":
            r = _f(d.get("r"))
            if not _ok(r):
                return []
            return [Funding("BINANCE", base, _i(d.get("E")), recv, r * 100, _i(d.get("T")))]
        return []

    return parse


def _binance_oi(base: str) -> Parser:
    def parse(msg: Any, recv: int) -> list[Event]:
        q = _f(msg.get("openInterest")) if isinstance(msg, dict) else math.nan
        if not _ok(q):
            return []
        return [OpenInterest("BINANCE", base, _i(msg.get("time")) or recv, recv, None, q)]

    return parse


def binance(base: str) -> tuple[list[Stream], list[Poll]]:
    s = f"{base}USDT".lower()
    fut = Stream(
        "BINANCE",
        "perp",
        f"wss://fstream.binance.com/market/stream?streams={s}@aggTrade/{s}@forceOrder/{s}@markPrice@1s",
        [],
        _binance_parse(base, "FUT"),
    )
    spot = Stream(
        "BINANCE",
        "spot",
        f"wss://stream.binance.com:9443/stream?streams={s}@aggTrade",
        [],
        _binance_parse(base, "SPOT"),
    )
    oi = Poll(
        "BINANCE",
        "oi",
        f"https://fapi.binance.com/fapi/v1/openInterest?symbol={s.upper()}",
        10.0,
        _binance_oi(base),
    )
    return [fut, spot], [oi]


# ----------------------------------------------------------------------------------- OKX


def _okx_parse(base: str, ctx: Ctx) -> Parser:
    swap, spot = f"{base}-USDT-SWAP", f"{base}-USDT"

    def parse(msg: Any, recv: int) -> list[Event]:
        if not isinstance(msg, dict) or "data" not in msg:
            return []
        ch = (msg.get("arg") or {}).get("channel")
        out: list[Event] = []
        for d in msg.get("data") or []:
            if ch == "trades":
                inst = d.get("instId")
                px, sz = _f(d.get("px")), _f(d.get("sz"))
                if not _ok(px, sz) or inst not in (swap, spot):
                    continue
                if inst == swap:
                    if ctx.ct_val <= 0:
                        continue
                    sz *= ctx.ct_val
                m: Market = "FUT" if inst == swap else "SPOT"
                out.append(
                    Trade("OKX", m, base, _i(d.get("ts")), recv, px, sz, d.get("side") == "sell")
                )
            elif ch == "liquidation-orders":
                if d.get("instId") != swap or ctx.ct_val <= 0:
                    continue
                for x in d.get("details") or []:
                    px, sz = _f(x.get("bkPx")), _f(x.get("sz"))
                    if not _ok(px, sz):
                        continue
                    ps = x.get("posSide")
                    side = (
                        ps
                        if ps in ("long", "short")
                        else ("long" if x.get("side") == "sell" else "short")
                    )
                    out.append(
                        Liquidation("OKX", base, _i(x.get("ts")), recv, px, sz * ctx.ct_val, side)
                    )
            elif ch == "open-interest":
                usd = _f(d.get("oiUsd"))
                if _ok(usd):
                    out.append(OpenInterest("OKX", base, _i(d.get("ts")), recv, usd))
            elif ch == "funding-rate":
                r = _f(d.get("fundingRate"))
                if _ok(r):
                    out.append(
                        Funding(
                            "OKX", base, _i(d.get("ts")), recv, r * 100, _i(d.get("fundingTime"))
                        )
                    )
        return out

    return parse


def _okx_ct(body: Any, ctx: Ctx) -> None:
    rows = body.get("data") if isinstance(body, dict) else None
    v = _f(rows[0].get("ctVal")) if rows else math.nan
    if _ok(v) and v > 0:
        ctx.ct_val = v


def okx(base: str) -> tuple[list[Stream], list[Poll]]:
    ctx = Ctx()
    swap = f"{base}-USDT-SWAP"
    sub = {
        "op": "subscribe",
        "args": [
            {"channel": "trades", "instId": swap},
            {"channel": "trades", "instId": f"{base}-USDT"},
            {"channel": "open-interest", "instId": swap},
            {"channel": "funding-rate", "instId": swap},
            {"channel": "liquidation-orders", "instType": "SWAP"},
        ],
    }
    s = Stream(
        "OKX",
        "public",
        "wss://ws.okx.com/ws/v5/public",
        [sub],
        _okx_parse(base, ctx),
        ping=("ping", 25.0),
        prepare=(
            f"https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId={swap}",
            _okx_ct,
        ),
        ctx=ctx,
    )
    return [s], []


# --------------------------------------------------------------------------------- Bybit


def _bybit_parse(base: str, market: Market, ctx: Ctx) -> Parser:
    def parse(msg: Any, recv: int) -> list[Event]:
        if not isinstance(msg, dict):
            return []
        topic = str(msg.get("topic") or "")
        data = msg.get("data")
        out: list[Event] = []
        if topic.startswith("publicTrade.") and isinstance(data, list):
            for d in data:
                px, v = _f(d.get("p")), _f(d.get("v"))
                if _ok(px, v):
                    out.append(
                        Trade(
                            "BYBIT", market, base, _i(d.get("T")), recv, px, v, d.get("S") == "Sell"
                        )
                    )
        elif topic.startswith("allLiquidation.") and isinstance(data, list):
            for d in data:
                px, v = _f(d.get("p")), _f(d.get("v"))
                if _ok(px, v):
                    # S is the liquidated position's side: "Buy" = a long was closed.
                    side = "long" if d.get("S") == "Buy" else "short"
                    out.append(Liquidation("BYBIT", base, _i(d.get("T")), recv, px, v, side))
        elif topic.startswith("tickers.") and isinstance(data, dict):
            t = _i(msg.get("ts")) or recv
            if "nextFundingTime" in data:
                ctx.next_funding = _i(data.get("nextFundingTime"))
            oi = _f(data.get("openInterestValue"))
            if _ok(oi):
                out.append(OpenInterest("BYBIT", base, t, recv, oi))
            r = _f(data.get("fundingRate"))
            if _ok(r):
                out.append(Funding("BYBIT", base, t, recv, r * 100, ctx.next_funding))
        return out

    return parse


def bybit(base: str) -> tuple[list[Stream], list[Poll]]:
    sym = f"{base}USDT"
    ctx = Ctx()
    lin = Stream(
        "BYBIT",
        "perp",
        "wss://stream.bybit.com/v5/public/linear",
        [
            {
                "op": "subscribe",
                "args": [f"publicTrade.{sym}", f"allLiquidation.{sym}", f"tickers.{sym}"],
            }
        ],
        _bybit_parse(base, "FUT", ctx),
        ping=('{"op":"ping"}', 20.0),
        ctx=ctx,
    )
    spot = Stream(
        "BYBIT",
        "spot",
        "wss://stream.bybit.com/v5/public/spot",
        [{"op": "subscribe", "args": [f"publicTrade.{sym}"]}],
        _bybit_parse(base, "SPOT", Ctx()),
        ping=('{"op":"ping"}', 20.0),
    )
    return [lin, spot], []


# ------------------------------------------------------------------------------ Coinbase


def _iso_ms(s: Any) -> int:
    try:
        return int(datetime.fromisoformat(str(s)).timestamp() * 1000)
    except ValueError:
        return 0


def _coinbase_parse(base: str) -> Parser:
    def parse(msg: Any, recv: int) -> list[Event]:
        # "last_match" repeats a trade from before the subscription: skipped.
        if not isinstance(msg, dict) or msg.get("type") != "match":
            return []
        px, q = _f(msg.get("price")), _f(msg.get("size"))
        if not _ok(px, q):
            return []
        # `side` is the MAKER's side: a resting buy was hit, so the taker sold.
        sell = msg.get("side") == "buy"
        return [Trade("COINBASE", "SPOT", base, _iso_ms(msg.get("time")), recv, px, q, sell)]

    return parse


def coinbase(base: str) -> tuple[list[Stream], list[Poll]]:
    s = Stream(
        "COINBASE",
        "spot",
        "wss://ws-feed.exchange.coinbase.com",
        [{"type": "subscribe", "product_ids": [f"{base}-USD"], "channels": ["matches"]}],
        _coinbase_parse(base),
    )
    return [s], []


# --------------------------------------------------------------------------------- Delta


def _delta_parse(base: str, ctx: Ctx) -> Parser:
    sym = f"{base}USD"

    def parse(msg: Any, recv: int) -> list[Event]:
        if not isinstance(msg, dict) or msg.get("symbol") != sym:
            return []
        kind = msg.get("type")
        if kind == "v2/ticker":
            cv = _f(msg.get("contract_value"))
            if _ok(cv) and cv > 0:
                ctx.ct_val = cv
            usd = _f(msg.get("oi_value_usd"))
            if _ok(usd):
                return [OpenInterest("DELTA", base, _i(msg.get("timestamp")) // 1000, recv, usd)]
            return []
        if kind == "all_trades":
            px, sz = _f(msg.get("price")), _f(msg.get("size"))
            if not _ok(px, sz) or ctx.ct_val <= 0:
                return []
            sell = msg.get("seller_role") == "taker"
            t = _i(msg.get("timestamp")) // 1000
            return [Trade("DELTA", "FUT", base, t, recv, px, sz * ctx.ct_val, sell)]
        if kind == "funding_rate":
            r = _f(msg.get("funding_rate"))
            if not _ok(r):
                return []
            # Delta sends the rate already in percent (unverified against its docs; see STATUS).
            nxt = _i(msg.get("next_funding_realization")) // 1000
            return [Funding("DELTA", base, _i(msg.get("timestamp")) // 1000, recv, r, nxt)]
        return []

    return parse


def _delta_ct(body: Any, ctx: Ctx) -> None:
    res = body.get("result") if isinstance(body, dict) else None
    v = _f(res.get("contract_value")) if isinstance(res, dict) else math.nan
    if _ok(v) and v > 0:
        ctx.ct_val = v


def delta(base: str) -> tuple[list[Stream], list[Poll]]:
    ctx = Ctx()
    sym = f"{base}USD"
    sub = {
        "type": "subscribe",
        "payload": {
            "channels": [
                {"name": "all_trades", "symbols": [sym]},
                {"name": "funding_rate", "symbols": [sym]},
                {"name": "v2/ticker", "symbols": [sym]},
            ]
        },
    }
    s = Stream(
        "DELTA",
        "public",
        "wss://socket.india.delta.exchange",
        [sub],
        _delta_parse(base, ctx),
        prepare=(f"https://api.india.delta.exchange/v2/products/{sym}", _delta_ct),
        ctx=ctx,
    )
    return [s], []


BUILDERS: dict[Venue, Callable[[str], tuple[list[Stream], list[Poll]]]] = {
    "BINANCE": binance,
    "OKX": okx,
    "BYBIT": bybit,
    "COINBASE": coinbase,
    "DELTA": delta,
}
