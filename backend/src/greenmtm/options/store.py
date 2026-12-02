"""Call / put wall snapshots kept on disk (same SQLite file as candles / depth / flow).

Venues publish open interest by strike only as it is now, so the wall's history exists only if
the engine records it: one row per coin, expiry window and poll (``options/collector.py``).
"""

from __future__ import annotations

from dataclasses import dataclass

from greenmtm.analysis.options import Expiry
from greenmtm.store.sqlite import Store

SCHEMA = """
CREATE TABLE IF NOT EXISTS option_walls (
  base TEXT NOT NULL, expiry TEXT NOT NULL, t INTEGER NOT NULL, spot REAL NOT NULL,
  call_wall REAL, call_wall_oi REAL NOT NULL, put_wall REAL, put_wall_oi REAL NOT NULL,
  call_oi REAL NOT NULL, put_oi REAL NOT NULL,
  PRIMARY KEY (base, expiry, t)
) WITHOUT ROWID;
"""


@dataclass(frozen=True, slots=True)
class WallPoint:
    t: int
    spot: float
    call_wall: float | None
    call_wall_oi: float
    put_wall: float | None
    put_wall_oi: float
    call_oi: float
    put_oi: float


class OptionsStore:
    def __init__(self, store: Store) -> None:
        self.store = store
        with store.tx() as db:
            db.executescript(SCHEMA)

    def put(self, base: str, points: dict[Expiry, WallPoint]) -> None:
        with self.store.tx() as db:
            db.executemany(
                "INSERT OR REPLACE INTO option_walls VALUES (?,?,?,?,?,?,?,?,?,?)",
                [
                    (
                        base, e, p.t, p.spot, p.call_wall, p.call_wall_oi, p.put_wall,
                        p.put_wall_oi, p.call_oi, p.put_oi,
                    )
                    for e, p in points.items()
                ],
            )  # fmt: skip

    def history(self, base: str, expiry: Expiry, since: int) -> list[WallPoint]:
        with self.store.tx() as db:
            rows = db.execute(
                "SELECT t, spot, call_wall, call_wall_oi, put_wall, put_wall_oi, call_oi, put_oi "
                "FROM option_walls WHERE base = ? AND expiry = ? AND t >= ? ORDER BY t",
                (base, expiry, since),
            ).fetchall()
        return [WallPoint(*r) for r in rows]

    def prune(self, before: int) -> None:
        with self.store.tx() as db:
            db.execute("DELETE FROM option_walls WHERE t < ?", (before,))
