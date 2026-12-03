"""The forward log: append-only tables in the engine's SQLite file.

``forward_cases`` and ``forward_outcomes`` refuse UPDATE and DELETE (SQLite triggers): a case
is written once when its follow-through candle closes, its outcome once when decided. Only
``forward_alerts`` (delivery status) and ``forward_meta`` (when the log started per rule set)
change.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from greenmtm.analysis.verify import Tally
from greenmtm.store.sqlite import Store

Final = Literal["reached", "failed", "open"]
AlertStatus = Literal["sent", "failed", "off", "late"]
#: Delivery attempts per alert before giving up.
MAX_TRIES = 3

SCHEMA = """
CREATE TABLE IF NOT EXISTS forward_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS forward_cases (
  id TEXT PRIMARY KEY, ruleset TEXT NOT NULL, symbol TEXT NOT NULL, tf TEXT NOT NULL,
  pattern TEXT NOT NULL, direction TEXT NOT NULL, score INTEGER NOT NULL,
  signal_time INTEGER NOT NULL, confirmed_time INTEGER NOT NULL, closed_at INTEGER NOT NULL,
  close REAL NOT NULL, atr REAL NOT NULL, level REAL NOT NULL, volume_x REAL,
  logged_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS forward_cases_recent ON forward_cases (closed_at);
CREATE TABLE IF NOT EXISTS forward_outcomes (
  id TEXT PRIMARY KEY, outcome TEXT NOT NULL, bars INTEGER NOT NULL, cost_r REAL NOT NULL,
  resolved_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS forward_alerts (
  id TEXT PRIMARY KEY, status TEXT NOT NULL, tries INTEGER NOT NULL, error TEXT,
  at INTEGER NOT NULL
);
CREATE TRIGGER IF NOT EXISTS forward_cases_no_update BEFORE UPDATE ON forward_cases
  BEGIN SELECT RAISE(ABORT, 'the forward log is append-only'); END;
CREATE TRIGGER IF NOT EXISTS forward_cases_no_delete BEFORE DELETE ON forward_cases
  BEGIN SELECT RAISE(ABORT, 'the forward log is append-only'); END;
CREATE TRIGGER IF NOT EXISTS forward_outcomes_no_update BEFORE UPDATE ON forward_outcomes
  BEGIN SELECT RAISE(ABORT, 'the forward log is append-only'); END;
CREATE TRIGGER IF NOT EXISTS forward_outcomes_no_delete BEFORE DELETE ON forward_outcomes
  BEGIN SELECT RAISE(ABORT, 'the forward log is append-only'); END;
"""


@dataclass(frozen=True, slots=True)
class Case:
    """One double confirmation, as known when its follow-through candle closed."""

    id: str
    ruleset: str
    symbol: str
    tf: str
    pattern: str
    direction: str
    score: int
    #: Open time of the pattern's signal (confirmation) candle.
    signal_time: int
    #: Open time of the follow-through candle; ``closed_at`` = when it closed.
    confirmed_time: int
    closed_at: int
    close: float
    atr: float
    level: float
    volume_x: float | None
    logged_at: int

    @property
    def long(self) -> bool:
        return self.direction == "long"

    @property
    def lag_ms(self) -> int:
        """From the candle's close to the moment the engine logged it."""
        return self.logged_at - self.closed_at


@dataclass(frozen=True, slots=True)
class Outcome:
    outcome: Final
    bars: int
    cost_r: float
    resolved_at: int


@dataclass(frozen=True, slots=True)
class Alert:
    status: AlertStatus
    tries: int
    error: str | None
    at: int


_CASE_COLS = (
    "c.id, c.ruleset, c.symbol, c.tf, c.pattern, c.direction, c.score, c.signal_time, "
    "c.confirmed_time, c.closed_at, c.close, c.atr, c.level, c.volume_x, c.logged_at"
)


def _case(row: tuple[object, ...]) -> Case:
    v = row
    return Case(
        str(v[0]), str(v[1]), str(v[2]), str(v[3]), str(v[4]), str(v[5]), int(str(v[6])),
        int(str(v[7])), int(str(v[8])), int(str(v[9])), float(str(v[10])), float(str(v[11])),
        float(str(v[12])), None if v[13] is None else float(str(v[13])), int(str(v[14])),
    )  # fmt: skip


class ForwardStore:
    def __init__(self, store: Store) -> None:
        self.store = store
        with store.tx() as db:
            db.executescript(SCHEMA)

    def started(self, ruleset: str, now: int) -> int:
        """When the log started for ``ruleset`` (set on the first call)."""
        key = f"started:{ruleset}"
        with self.store.tx() as db:
            db.execute("INSERT OR IGNORE INTO forward_meta VALUES (?, ?)", (key, str(now)))
            row = db.execute("SELECT value FROM forward_meta WHERE key = ?", (key,)).fetchone()
        return int(row[0])

    def started_at(self, ruleset: str) -> int | None:
        with self.store.tx() as db:
            row = db.execute(
                "SELECT value FROM forward_meta WHERE key = ?", (f"started:{ruleset}",)
            ).fetchone()
        return None if row is None else int(row[0])

    def add(self, c: Case) -> bool:
        """Log ``c`` unless it is already there. True when it is new."""
        with self.store.tx() as db:
            cur = db.execute(
                "INSERT OR IGNORE INTO forward_cases VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (c.id, c.ruleset, c.symbol, c.tf, c.pattern, c.direction, c.score,
                 c.signal_time, c.confirmed_time, c.closed_at, c.close, c.atr, c.level,
                 c.volume_x, c.logged_at),
            )  # fmt: skip
        return cur.rowcount == 1

    def resolve(self, case_id: str, o: Outcome) -> bool:
        with self.store.tx() as db:
            cur = db.execute(
                "INSERT OR IGNORE INTO forward_outcomes VALUES (?,?,?,?,?)",
                (case_id, o.outcome, o.bars, o.cost_r, o.resolved_at),
            )
        return cur.rowcount == 1

    def pending(self, ruleset: str, symbol: str, tf: str) -> list[Case]:
        """Logged cases of one coin and timeframe with no outcome yet."""
        with self.store.tx() as db:
            rows = db.execute(
                f"SELECT {_CASE_COLS} FROM forward_cases c "
                "LEFT JOIN forward_outcomes o ON o.id = c.id "
                "WHERE o.id IS NULL AND c.ruleset = ? AND c.symbol = ? AND c.tf = ? "
                "ORDER BY c.closed_at",
                (ruleset, symbol, tf),
            ).fetchall()
        return [_case(r) for r in rows]

    def cases(
        self, ruleset: str, symbol: str | None = None, limit: int = 30
    ) -> list[tuple[Case, Outcome | None, Alert | None]]:
        """Newest first, with outcome and alert status."""
        where = "c.ruleset = ?" + (" AND c.symbol = ?" if symbol else "")
        args: tuple[object, ...] = (ruleset, symbol) if symbol else (ruleset,)
        with self.store.tx() as db:
            rows = db.execute(
                f"SELECT {_CASE_COLS}, o.outcome, o.bars, o.cost_r, o.resolved_at, "
                "a.status, a.tries, a.error, a.at FROM forward_cases c "
                "LEFT JOIN forward_outcomes o ON o.id = c.id "
                "LEFT JOIN forward_alerts a ON a.id = c.id "
                f"WHERE {where} ORDER BY c.closed_at DESC, c.id LIMIT ?",
                (*args, limit),
            ).fetchall()
        out: list[tuple[Case, Outcome | None, Alert | None]] = []
        for r in rows:
            o = None if r[15] is None else Outcome(r[15], int(r[16]), float(r[17]), int(r[18]))
            a = None if r[19] is None else Alert(r[19], int(r[20]), r[21], int(r[22]))
            out.append((_case(r), o, a))
        return out

    def tallies(self, ruleset: str) -> dict[str, tuple[Tally, int]]:
        """Per timeframe: the resolved tally (reached / failed) and how many are not counted
        (pending, or open after the horizon)."""
        with self.store.tx() as db:
            rows = db.execute(
                "SELECT c.tf, o.outcome, o.cost_r FROM forward_cases c "
                "LEFT JOIN forward_outcomes o ON o.id = c.id WHERE c.ruleset = ?",
                (ruleset,),
            ).fetchall()
        out: dict[str, tuple[Tally, int]] = {}
        for tf, outcome, cost in rows:
            t, other = out.get(tf, (Tally(), 0))
            if outcome in ("reached", "failed"):
                t.n += 1
                t.wins += outcome == "reached"
                t.cost += float(cost)
            else:
                other += 1
            out[tf] = (t, other)
        return out

    def alerts_due(self, ruleset: str) -> list[Case]:
        """Cases never alerted, or whose delivery failed fewer than ``MAX_TRIES`` times."""
        with self.store.tx() as db:
            rows = db.execute(
                f"SELECT {_CASE_COLS} FROM forward_cases c "
                "LEFT JOIN forward_alerts a ON a.id = c.id WHERE c.ruleset = ? AND "
                "(a.id IS NULL OR (a.status = 'failed' AND a.tries < ?)) ORDER BY c.closed_at",
                (ruleset, MAX_TRIES),
            ).fetchall()
        return [_case(r) for r in rows]

    def tries(self, case_id: str) -> int:
        with self.store.tx() as db:
            row = db.execute("SELECT tries FROM forward_alerts WHERE id = ?", (case_id,)).fetchone()
        return 0 if row is None else int(row[0])

    def put_alert(self, case_id: str, a: Alert) -> None:
        with self.store.tx() as db:
            db.execute(
                "INSERT OR REPLACE INTO forward_alerts VALUES (?,?,?,?,?)",
                (case_id, a.status, a.tries, a.error, a.at),
            )
