"""The paper ledger: append-only tables in the engine's SQLite file (``paper.py`` writes them).

``paper_entries`` and ``paper_exits`` refuse UPDATE and DELETE (SQLite triggers): an entry is
written once when its candle closes, its exit once when decided. Only ``paper_alerts``
(delivery status) and ``paper_meta`` (when the test started) change.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from greenmtm.forward.store import MAX_TRIES, Alert
from greenmtm.store.sqlite import Store

AlertKind = Literal["entry", "exit"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS paper_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS paper_entries (
  id TEXT PRIMARY KEY, rule TEXT NOT NULL, seq INTEGER NOT NULL, symbol TEXT NOT NULL,
  direction INTEGER NOT NULL, cross_time INTEGER NOT NULL, entry_time INTEGER NOT NULL,
  closed_at INTEGER NOT NULL, line REAL NOT NULL, atr REAL NOT NULL, price REAL NOT NULL,
  stop REAL NOT NULL, target REAL NOT NULL, equity REAL NOT NULL, qty REAL NOT NULL,
  risk_usd REAL NOT NULL, logged_at INTEGER NOT NULL, UNIQUE (rule, seq)
);
CREATE TABLE IF NOT EXISTS paper_exits (
  id TEXT PRIMARY KEY, exit_time INTEGER NOT NULL, closed_at INTEGER NOT NULL,
  price REAL NOT NULL, reason TEXT NOT NULL, pnl REAL NOT NULL, r REAL NOT NULL,
  equity REAL NOT NULL, logged_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS paper_alerts (
  id TEXT PRIMARY KEY, status TEXT NOT NULL, tries INTEGER NOT NULL, error TEXT,
  at INTEGER NOT NULL
);
CREATE TRIGGER IF NOT EXISTS paper_entries_no_update BEFORE UPDATE ON paper_entries
  BEGIN SELECT RAISE(ABORT, 'the paper ledger is append-only'); END;
CREATE TRIGGER IF NOT EXISTS paper_entries_no_delete BEFORE DELETE ON paper_entries
  BEGIN SELECT RAISE(ABORT, 'the paper ledger is append-only'); END;
CREATE TRIGGER IF NOT EXISTS paper_exits_no_update BEFORE UPDATE ON paper_exits
  BEGIN SELECT RAISE(ABORT, 'the paper ledger is append-only'); END;
CREATE TRIGGER IF NOT EXISTS paper_exits_no_delete BEFORE DELETE ON paper_exits
  BEGIN SELECT RAISE(ABORT, 'the paper ledger is append-only'); END;
"""


@dataclass(frozen=True, slots=True)
class PaperEntry:
    id: str
    rule: str
    #: 1 for the first trade of the test, 2 for the next, ...
    seq: int
    symbol: str
    #: +1 long, -1 short.
    direction: int
    #: Open times of the cross candle and of the entry candle; ``closed_at`` = entry known.
    cross_time: int
    entry_time: int
    closed_at: int
    line: float
    atr: float
    #: Fill (slippage included), stop and 3R target.
    price: float
    stop: float
    target: float
    #: Account equity before the trade, size (coins) and dollars lost at the stop.
    equity: float
    qty: float
    risk_usd: float
    logged_at: int


@dataclass(frozen=True, slots=True)
class PaperExit:
    #: Open time of the candle the trade ended on; ``closed_at`` = exit known.
    exit_time: int
    closed_at: int
    price: float
    reason: str
    #: Dollars after fees and slippage (funding not included), in R, and equity after.
    pnl: float
    r: float
    equity: float
    logged_at: int


Trade = tuple[PaperEntry, PaperExit | None]

_COLS = (
    "e.id, e.rule, e.seq, e.symbol, e.direction, e.cross_time, e.entry_time, e.closed_at, "
    "e.line, e.atr, e.price, e.stop, e.target, e.equity, e.qty, e.risk_usd, e.logged_at, "
    "x.exit_time, x.closed_at, x.price, x.reason, x.pnl, x.r, x.equity, x.logged_at"
)


def _trade(v: tuple[object, ...]) -> Trade:
    e = PaperEntry(
        str(v[0]), str(v[1]), int(str(v[2])), str(v[3]), int(str(v[4])), int(str(v[5])),
        int(str(v[6])), int(str(v[7])), float(str(v[8])), float(str(v[9])), float(str(v[10])),
        float(str(v[11])), float(str(v[12])), float(str(v[13])), float(str(v[14])),
        float(str(v[15])), int(str(v[16])),
    )  # fmt: skip
    if v[17] is None:
        return e, None
    x = PaperExit(
        int(str(v[17])), int(str(v[18])), float(str(v[19])), str(v[20]), float(str(v[21])),
        float(str(v[22])), float(str(v[23])), int(str(v[24])),
    )  # fmt: skip
    return e, x


class PaperStore:
    def __init__(self, store: Store) -> None:
        self.store = store
        with store.tx() as db:
            db.executescript(SCHEMA)

    def started(self, rule: str, now: int) -> int:
        """When the test of ``rule`` started (set on the first call)."""
        key = f"started:{rule}"
        with self.store.tx() as db:
            db.execute("INSERT OR IGNORE INTO paper_meta VALUES (?, ?)", (key, str(now)))
            row = db.execute("SELECT value FROM paper_meta WHERE key = ?", (key,)).fetchone()
        return int(row[0])

    def started_at(self, rule: str) -> int | None:
        with self.store.tx() as db:
            row = db.execute(
                "SELECT value FROM paper_meta WHERE key = ?", (f"started:{rule}",)
            ).fetchone()
        return None if row is None else int(row[0])

    def add_entry(self, e: PaperEntry) -> bool:
        with self.store.tx() as db:
            cur = db.execute(
                "INSERT OR IGNORE INTO paper_entries VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (e.id, e.rule, e.seq, e.symbol, e.direction, e.cross_time, e.entry_time,
                 e.closed_at, e.line, e.atr, e.price, e.stop, e.target, e.equity, e.qty,
                 e.risk_usd, e.logged_at),
            )  # fmt: skip
        return cur.rowcount == 1

    def add_exit(self, entry_id: str, x: PaperExit) -> bool:
        with self.store.tx() as db:
            cur = db.execute(
                "INSERT OR IGNORE INTO paper_exits VALUES (?,?,?,?,?,?,?,?,?)",
                (entry_id, x.exit_time, x.closed_at, x.price, x.reason, x.pnl, x.r, x.equity,
                 x.logged_at),
            )  # fmt: skip
        return cur.rowcount == 1

    def trades(self, rule: str) -> list[Trade]:
        """Every trade of the test, oldest first."""
        with self.store.tx() as db:
            rows = db.execute(
                f"SELECT {_COLS} FROM paper_entries e LEFT JOIN paper_exits x ON x.id = e.id "
                "WHERE e.rule = ? ORDER BY e.seq",
                (rule,),
            ).fetchall()
        return [_trade(r) for r in rows]

    def alerts_due(self, rule: str) -> list[tuple[AlertKind, Trade]]:
        """Entries and exits never alerted, or whose delivery failed fewer than ``MAX_TRIES``."""
        with self.store.tx() as db:
            sent = {
                str(r[0]): (str(r[1]), int(r[2]))
                for r in db.execute("SELECT id, status, tries FROM paper_alerts").fetchall()
            }
        due: list[tuple[AlertKind, Trade]] = []
        for t in self.trades(rule):
            kinds: list[AlertKind] = ["entry"] if t[1] is None else ["entry", "exit"]
            for kind in kinds:
                got = sent.get(f"{kind}|{t[0].id}")
                if got is None or (got[0] == "failed" and got[1] < MAX_TRIES):
                    due.append((kind, t))
        return due

    def alert(self, kind: AlertKind, entry_id: str) -> Alert | None:
        with self.store.tx() as db:
            r = db.execute(
                "SELECT status, tries, error, at FROM paper_alerts WHERE id = ?",
                (f"{kind}|{entry_id}",),
            ).fetchone()
        return None if r is None else Alert(r[0], int(r[1]), r[2], int(r[3]))

    def put_alert(self, kind: AlertKind, entry_id: str, a: Alert) -> None:
        with self.store.tx() as db:
            db.execute(
                "INSERT OR REPLACE INTO paper_alerts VALUES (?,?,?,?,?)",
                (f"{kind}|{entry_id}", a.status, a.tries, a.error, a.at),
            )
