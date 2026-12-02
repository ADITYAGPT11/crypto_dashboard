"""The options call / put wall endpoint (``/api/v1/options/{symbol}``)."""

from __future__ import annotations

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.confirmation import Record
from greenmtm.analysis.options import Expiry, profile, select, walls
from greenmtm.api.schemas import (
    OptionsOut,
    OptionStrikeOut,
    OptionVenueOut,
    OptionWallPointOut,
    RecordOut,
    WallRecordOut,
    WallTouchOut,
)
from greenmtm.options.collector import Coin, OptionsCollector, now_ms
from greenmtm.options.record import WallRecords

FIRST_POLL_S = 20.0


async def options(c: OptionsCollector, symbol: str, expiry: Expiry, minutes: int) -> OptionsOut:
    base = symbol.split("-")[0]
    collecting = c.ensure(base)
    await c.first(base, FIRST_POLL_S)
    coin = c.coins.get(base) or Coin()
    now = now_ms()
    rows = coin.rows(now)
    live = select(rows, now, "all")
    kept = select(rows, now, expiry)
    spot = coin.spot
    strikes = profile(kept)
    w = walls(strikes, spot) if spot is not None else None
    usd = spot or 0.0
    history = (
        [
            OptionWallPointOut(t=p.t, spot=p.spot, call_wall=p.call_wall, put_wall=p.put_wall)
            for p in c.store.history(base, expiry, now - minutes * 60_000)
        ]
        if c.store
        else []
    )
    venues: list[OptionVenueOut] = []
    for v, s in coin.venues.items():
        mine = [r for r in kept if r.venue == v] if now - s.t <= 600_000 else []
        venues.append(
            OptionVenueOut(
                venue=v,
                state=s.state,
                error=s.error,
                t=s.t,
                instruments=len(mine),
                call_usd=sum(r.oi for r in mine if r.kind == "C") * usd,
                put_usd=sum(r.oi for r in mine if r.kind == "P") * usd,
            )
        )
    return OptionsOut(
        symbol=symbol,
        base=base,
        collecting=collecting,
        coins=c.collected(),
        expiry=expiry,
        t=coin.t or None,
        spot=spot,
        next_expiry=min((r.expiry for r in live), default=None),
        expiries=len({r.expiry for r in live}),
        call_wall=w.call_wall if w else None,
        call_wall_usd=(w.call_wall_oi if w else 0.0) * usd,
        put_wall=w.put_wall if w else None,
        put_wall_usd=(w.put_wall_oi if w else 0.0) * usd,
        call_usd=(w.call_oi if w else 0.0) * usd,
        put_usd=(w.put_oi if w else 0.0) * usd,
        put_call=(w.put_oi / w.call_oi) if w and w.call_oi > 0 else None,
        strikes=[
            OptionStrikeOut(strike=s.strike, call_usd=s.call_oi * usd, put_usd=s.put_oi * usd)
            for s in strikes
        ],
        venues=venues,
        history=history,
        poll_s=c.poll_s,
    )


def _rec(r: Record) -> RecordOut:
    return RecordOut(n=r.n, wins=r.wins, low=r.low, high=r.high, break_even=r.break_even)


async def wall_record(recs: WallRecords, symbol: str, expiry: Expiry) -> WallRecordOut:
    base = symbol.split("-")[0]
    rec, since, until = await recs.get(symbol, base, expiry, now_ms())
    at = [x for x in rec.touches if x.wall][::-1][:50]
    return WallRecordOut(
        symbol=symbol,
        expiry=expiry,
        walls=_rec(rec.walls),
        controls=_rec(rec.controls),
        call=_rec(rec.call),
        put=_rec(rec.put),
        open=rec.open,
        bars=rec.bars,
        since=since or None,
        until=until or None,
        touches=[
            WallTouchOut(t=x.t, side=x.side, level=x.level, wall=x.wall, outcome=x.outcome)
            for x in at
        ],
        ruleset=RULESET_VERSION,
    )
