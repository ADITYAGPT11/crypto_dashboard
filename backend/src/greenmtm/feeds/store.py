"""What the venues can't give back later, kept on disk (same SQLite file as candles / depth).

- ``flow_minutes``: per coin, venue and market, one row per minute: buy / sell / big-order USD,
  trade count, close, open interest and funding at the minute's end.
- ``flow_liqs``: every liquidation seen.

Raw ticks are not stored here: Binance's are in its public archive (``orderflow/ticks.py``),
and a minute row keeps what the page and future statistics read.
"""

from __future__ import annotations

import math

from greenmtm.feeds.hub import Minute
from greenmtm.feeds.model import Liquidation, Market, Side, Venue
from greenmtm.store.sqlite import Store

SCHEMA = """
CREATE TABLE IF NOT EXISTS flow_minutes (
  base TEXT NOT NULL, venue TEXT NOT NULL, market TEXT NOT NULL, t INTEGER NOT NULL,
  buy REAL NOT NULL, sell REAL NOT NULL, big_buy REAL NOT NULL, big_sell REAL NOT NULL,
  n INTEGER NOT NULL, close REAL, oi REAL, funding REAL,
  PRIMARY KEY (base, venue, market, t)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS flow_liqs (
  base TEXT NOT NULL, venue TEXT NOT NULL, t INTEGER NOT NULL,
  px REAL NOT NULL, qty REAL NOT NULL, side TEXT NOT NULL, recv INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS flow_liqs_bt ON flow_liqs (base, t);
"""


class FlowStore:
    def __init__(self, store: Store) -> None:
        self.store = store
        with store.tx() as db:
            db.executescript(SCHEMA)

    def put(self, base: str, minutes: list[Minute], liqs: list[Liquidation]) -> None:
        with self.store.tx() as db:
            db.executemany(
                "INSERT OR REPLACE INTO flow_minutes VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                [
                    (
                        base, m.venue, m.market, m.t, m.buy, m.sell, m.big_buy, m.big_sell,
                        m.n, None if math.isnan(m.close) else m.close, m.oi, m.funding,
                    )
                    for m in minutes
                ],
            )  # fmt: skip
            db.executemany(
                "INSERT INTO flow_liqs VALUES (?,?,?,?,?,?,?)",
                [(base, x.venue, x.t, x.px, x.qty, x.side, x.recv) for x in liqs],
            )

    def minutes(self, base: str, since: int) -> list[Minute]:
        with self.store.tx() as db:
            rows = db.execute(
                "SELECT venue, market, t, buy, sell, big_buy, big_sell, n, close, oi, funding "
                "FROM flow_minutes WHERE base = ? AND t >= ? ORDER BY t",
                (base, since),
            ).fetchall()
        out: list[Minute] = []
        for v, mk, t, b, s, bb, bs, n, c, oi, f in rows:
            venue: Venue = v
            market: Market = mk
            out.append(
                Minute(venue, market, t, b, s, bb, bs, n, math.nan if c is None else c, oi, f)
            )
        return out

    def liqs(self, base: str, since: int) -> list[Liquidation]:
        with self.store.tx() as db:
            rows = db.execute(
                "SELECT venue, t, recv, px, qty, side FROM flow_liqs "
                "WHERE base = ? AND t >= ? ORDER BY t",
                (base, since),
            ).fetchall()
        out: list[Liquidation] = []
        for v, t, r, px, q, sd in rows:
            venue: Venue = v
            side: Side = sd
            out.append(Liquidation(venue, base, t, r, px, q, side))
        return out

    def prune(self, before: int) -> None:
        with self.store.tx() as db:
            db.execute("DELETE FROM flow_minutes WHERE t < ?", (before,))
            db.execute("DELETE FROM flow_liqs WHERE t < ?", (before,))
