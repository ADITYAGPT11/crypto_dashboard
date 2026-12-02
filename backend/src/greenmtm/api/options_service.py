"""The options call / put wall endpoint (``/api/v1/options/{symbol}``)."""

from __future__ import annotations

from greenmtm.analysis.options import Expiry, profile, select, walls
from greenmtm.api.schemas import OptionsOut, OptionStrikeOut, OptionVenueOut, OptionWallPointOut
from greenmtm.options.collector import Coin, OptionsCollector, now_ms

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
