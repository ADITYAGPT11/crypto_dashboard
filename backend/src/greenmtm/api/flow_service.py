"""The multi-venue flow endpoints: history (REST) and the live push stream (WebSocket).

Stream frames (JSON text), sent as soon as events arrive, never on a timer:

- ``{"k": "ev", "s": sent_ms, "d": dropped, "e": [...]}``: everything queued since the last
  frame (one event when quiet, a batch under load). Each event is a compact array:
  trade ``["t", venue, market, t, recv, px, usd, sell, big]``, liquidation
  ``["l", venue, t, recv, px, usd, side]``, open interest ``["o", venue, t, recv, usd]``,
  funding ``["f", venue, t, recv, pct, next]``.
- ``{"k": "status", "s": sent_ms, "v": [FlowVenueOut...]}``: every 2 s (feed states, latency).
"""

from __future__ import annotations

import asyncio
import math
from typing import Any

import orjson
from fastapi import WebSocket, WebSocketDisconnect

from greenmtm.api.schemas import FlowFeedOut, FlowLiqOut, FlowMinuteOut, FlowOut, FlowVenueOut
from greenmtm.feeds.collector import FlowCollector, now_ms
from greenmtm.feeds.hub import Minute
from greenmtm.feeds.model import VENUES

STATUS_S = 2.0
BATCH_MAX = 5_000


def venue_status(c: FlowCollector, base: str) -> list[FlowVenueOut]:
    coin = c.hub.coin(base)
    out: list[FlowVenueOut] = []
    for v in VENUES:
        feeds = [f for f in c.feeds.get(base, []) if f.venue == v]
        if not feeds:
            continue
        lat = c.hub.latency(base, v)
        oi = coin.oi.get(v)
        fu = coin.funding.get(v)
        spot = coin.last.get((v, "SPOT"))
        perp = coin.last.get((v, "FUT"))
        out.append(
            FlowVenueOut(
                venue=v,
                feeds=[
                    FlowFeedOut(
                        name=f.name, state=f.state, error=f.error, since=f.since,
                        messages=f.messages, last=f.last,
                    )
                    for f in feeds
                ],
                latency_p50=lat[0] if lat else None,
                latency_p95=lat[1] if lat else None,
                oi_usd=oi[1] if oi else None,
                oi_t=oi[0] if oi else None,
                funding_pct=fu.pct if fu else None,
                next_funding=fu.next if fu and fu.next else None,
                spot_px=spot[1] if spot else None,
                perp_px=perp[1] if perp else None,
            )
        )  # fmt: skip
    return out


def bucket(rows: list[Minute], step: int) -> list[FlowMinuteOut]:
    """Minutes summed into ``step``-minute buckets per venue and market (close / OI / funding:
    the last known value in the bucket)."""
    ms = step * 60_000
    acc: dict[tuple[str, str, int], FlowMinuteOut] = {}
    for m in sorted(rows, key=lambda r: r.t):
        t = m.t - m.t % ms
        k = (m.venue, m.market, t)
        b = acc.get(k)
        if b is None:
            b = acc[k] = FlowMinuteOut(
                t=t, venue=m.venue, market=m.market, buy=0, sell=0, big_buy=0, big_sell=0, n=0
            )
        b.buy += m.buy
        b.sell += m.sell
        b.big_buy += m.big_buy
        b.big_sell += m.big_sell
        b.n += m.n
        if not math.isnan(m.close):
            b.close = m.close
        if m.oi is not None:
            b.oi = m.oi
        if m.funding is not None:
            b.funding = m.funding
    return sorted(acc.values(), key=lambda b: (b.t, b.venue, b.market))


async def history(c: FlowCollector, symbol: str, minutes: int, step: int, days: int) -> FlowOut:
    base = symbol.split("-")[0]
    collecting = c.ensure(base)
    since = now_ms() - minutes * 60_000
    stored: list[Minute] = []
    liqs = list(c.hub.coin(base).liqs)
    if c.store:
        stored = await asyncio.to_thread(c.store.minutes, base, since)
        stored_liqs = await asyncio.to_thread(c.store.liqs, base, since)
        seen = {(x.venue, x.t, x.px, x.qty) for x in liqs}
        liqs = [x for x in stored_liqs if (x.venue, x.t, x.px, x.qty) not in seen] + liqs
    # Memory wins over the store for the same minute (it may be newer than the last write).
    merged = {(m.venue, m.market, m.t): m for m in stored}
    for m in c.hub.minutes(base, since):
        merged[(m.venue, m.market, m.t)] = m
    return FlowOut(
        symbol=symbol,
        base=base,
        collecting=collecting,
        coins=c.collected(),
        step=step,
        retention_days=days,
        venues=venue_status(c, base),
        minutes=bucket(list(merged.values()), step),
        liquidations=[
            FlowLiqOut(t=x.t, venue=x.venue, px=x.px, usd=x.usd, side=x.side)
            for x in sorted(liqs, key=lambda x: x.t)
            if x.t >= since
        ],
        as_of=now_ms(),
    )


def _status_frame(c: FlowCollector, base: str) -> str:
    v = [x.model_dump(by_alias=True) for x in venue_status(c, base)]
    return orjson.dumps({"k": "status", "s": now_ms(), "v": v}).decode()


async def stream(ws: WebSocket, c: FlowCollector, symbol: str) -> None:
    await ws.accept()
    base = symbol.split("-")[0]
    c.ensure(base)
    sub = c.hub.subscribe(base)
    q = sub.queue
    try:
        await ws.send_text(_status_frame(c, base))
        next_status = asyncio.get_running_loop().time() + STATUS_S
        while True:
            wait = max(0.0, next_status - asyncio.get_running_loop().time())
            try:
                first = await asyncio.wait_for(q.get(), wait)
            except TimeoutError:
                await ws.send_text(_status_frame(c, base))
                next_status = asyncio.get_running_loop().time() + STATUS_S
                continue
            batch: list[Any] = [first]
            while len(batch) < BATCH_MAX:
                try:
                    batch.append(q.get_nowait())
                except asyncio.QueueEmpty:
                    break
            await ws.send_text(
                orjson.dumps({"k": "ev", "s": now_ms(), "d": sub.dropped, "e": batch}).decode()
            )
            if asyncio.get_running_loop().time() >= next_status:
                await ws.send_text(_status_frame(c, base))
                next_status = asyncio.get_running_loop().time() + STATUS_S
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        c.hub.unsubscribe(base, sub)
