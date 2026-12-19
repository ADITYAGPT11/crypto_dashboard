"""Experiments and their results, kept in the engine's SQLite file (survive restarts)."""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass
from typing import Any, Literal

import numpy as np

from greenmtm.common.series import FloatArray
from greenmtm.store.sqlite import Store

Status = Literal["queued", "running", "paused", "cancelled", "done", "failed"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS {p}_experiments (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, created_at INTEGER NOT NULL, status TEXT NOT NULL,
  spec TEXT NOT NULL, total INTEGER NOT NULL, done INTEGER NOT NULL DEFAULT 0,
  fingerprint TEXT, started_at INTEGER, finished_at INTEGER, seconds REAL NOT NULL DEFAULT 0,
  error TEXT
);
CREATE TABLE IF NOT EXISTS {p}_results (
  exp_id TEXT NOT NULL, idx INTEGER NOT NULL, body TEXT NOT NULL,
  PRIMARY KEY (exp_id, idx)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS {p}_curves (
  exp_id TEXT NOT NULL, idx INTEGER NOT NULL, eq BLOB NOT NULL, closed BLOB NOT NULL,
  PRIMARY KEY (exp_id, idx)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS {p}_analyses (
  exp_id TEXT NOT NULL, kind TEXT NOT NULL, status TEXT NOT NULL, params TEXT NOT NULL,
  result TEXT, error TEXT, created_at INTEGER NOT NULL, finished_at INTEGER,
  PRIMARY KEY (exp_id, kind)
) WITHOUT ROWID;
"""


@dataclass(slots=True)
class ExperimentRow:
    id: str
    name: str
    created_at: int
    status: Status
    spec: dict[str, Any]
    total: int
    done: int
    fingerprint: str | None
    started_at: int | None
    finished_at: int | None
    seconds: float
    error: str | None


def _row(r: tuple[Any, ...]) -> ExperimentRow:
    return ExperimentRow(
        id=str(r[0]),
        name=str(r[1]),
        created_at=int(r[2]),
        status=r[3],
        spec=json.loads(r[4]),
        total=int(r[5]),
        done=int(r[6]),
        fingerprint=r[7],
        started_at=r[8],
        finished_at=r[9],
        seconds=float(r[10]),
        error=r[11],
    )


COLS = "id, name, created_at, status, spec, total, done, fingerprint, started_at, finished_at, seconds, error"


class OptStore:
    """``prefix`` names the tables: ``opt`` for the EMA-cross optimizer, ``lab`` for the
    Strategy Lab (same shapes, separate experiments)."""

    def __init__(self, store: Store, prefix: str = "opt") -> None:
        if prefix not in ("opt", "lab"):
            raise ValueError("table prefix: opt or lab")
        self.store = store
        self.p = prefix
        with store.tx() as db:
            db.executescript(SCHEMA.replace("{p}", prefix))

    def create(self, name: str, spec: dict[str, Any], total: int) -> ExperimentRow:
        eid = uuid.uuid4().hex[:12]
        now = int(time.time() * 1000)
        with self.store.tx() as db:
            db.execute(
                f"INSERT INTO {self.p}_experiments (id, name, created_at, status, spec, total) "
                "VALUES (?,?,?,?,?,?)",
                (eid, name, now, "queued", json.dumps(spec), total),
            )
        got = self.get(eid)
        assert got is not None
        return got

    def get(self, eid: str) -> ExperimentRow | None:
        with self.store.tx() as db:
            r = db.execute(
                f"SELECT {COLS} FROM {self.p}_experiments WHERE id = ?", (eid,)
            ).fetchone()
        return _row(r) if r else None

    def all(self) -> list[ExperimentRow]:
        with self.store.tx() as db:
            rows = db.execute(
                f"SELECT {COLS} FROM {self.p}_experiments ORDER BY created_at DESC"
            ).fetchall()
        return [_row(r) for r in rows]

    def update(self, eid: str, **fields: Any) -> None:
        if not fields:
            return
        sets = ", ".join(f"{k} = ?" for k in fields)
        with self.store.tx() as db:
            db.execute(
                f"UPDATE {self.p}_experiments SET {sets} WHERE id = ?", (*fields.values(), eid)
            )

    def delete(self, eid: str) -> None:
        with self.store.tx() as db:
            db.execute(f"DELETE FROM {self.p}_results WHERE exp_id = ?", (eid,))
            db.execute(f"DELETE FROM {self.p}_curves WHERE exp_id = ?", (eid,))
            db.execute(f"DELETE FROM {self.p}_analyses WHERE exp_id = ?", (eid,))
            db.execute(f"DELETE FROM {self.p}_experiments WHERE id = ?", (eid,))

    def put_results(self, eid: str, rows: list[tuple[int, dict[str, float]]]) -> int:
        """Store results; returns the number of configurations done now."""
        with self.store.tx() as db:
            db.executemany(
                f"INSERT OR REPLACE INTO {self.p}_results VALUES (?,?,?)",
                [(eid, i, json.dumps(m, separators=(",", ":"))) for i, m in rows],
            )
            n = int(
                db.execute(
                    f"SELECT COUNT(*) FROM {self.p}_results WHERE exp_id = ?", (eid,)
                ).fetchone()[0]
            )
            db.execute(f"UPDATE {self.p}_experiments SET done = ? WHERE id = ?", (n, eid))
        return n

    def done_indices(self, eid: str) -> set[int]:
        with self.store.tx() as db:
            return {
                int(r[0])
                for r in db.execute(f"SELECT idx FROM {self.p}_results WHERE exp_id = ?", (eid,))
            }

    def results(self, eid: str, total: int) -> dict[str, FloatArray]:
        """Every metric as a column over the whole grid (NaN where not run yet)."""
        with self.store.tx() as db:
            rows = db.execute(
                f"SELECT idx, body FROM {self.p}_results WHERE exp_id = ?", (eid,)
            ).fetchall()
        cols: dict[str, FloatArray] = {}
        for idx, body in rows:
            m: dict[str, float] = json.loads(body)
            for k, v in m.items():
                col = cols.get(k)
                if col is None:
                    col = cols[k] = np.full(total, np.nan)
                col[int(idx)] = v
        return cols

    # -- daily curves (walk-forward) ------------------------------------------------------
    def put_curves(self, eid: str, rows: list[tuple[int, bytes, bytes]]) -> None:
        with self.store.tx() as db:
            db.executemany(
                f"INSERT OR REPLACE INTO {self.p}_curves VALUES (?,?,?,?)",
                [(eid, i, eq, closed) for i, eq, closed in rows],
            )

    def curve_indices(self, eid: str) -> set[int]:
        with self.store.tx() as db:
            return {
                int(r[0])
                for r in db.execute(f"SELECT idx FROM {self.p}_curves WHERE exp_id = ?", (eid,))
            }

    def curves(self, eid: str) -> dict[int, tuple[bytes, bytes]]:
        with self.store.tx() as db:
            return {
                int(r[0]): (bytes(r[1]), bytes(r[2]))
                for r in db.execute(
                    f"SELECT idx, eq, closed FROM {self.p}_curves WHERE exp_id = ?", (eid,)
                )
            }

    # -- analyses (one per kind per experiment) -------------------------------------------
    def put_analysis(self, eid: str, kind: str, status: str, params: dict[str, Any]) -> None:
        with self.store.tx() as db:
            db.execute(
                f"INSERT OR REPLACE INTO {self.p}_analyses (exp_id, kind, status, params, created_at) "
                "VALUES (?,?,?,?,?)",
                (eid, kind, status, json.dumps(params), int(time.time() * 1000)),
            )

    def update_analysis(self, eid: str, kind: str, **fields: Any) -> None:
        if "result" in fields and fields["result"] is not None:
            fields["result"] = json.dumps(fields["result"], separators=(",", ":"))
        sets = ", ".join(f"{k} = ?" for k in fields)
        with self.store.tx() as db:
            db.execute(
                f"UPDATE {self.p}_analyses SET {sets} WHERE exp_id = ? AND kind = ?",
                (*fields.values(), eid, kind),
            )

    def analysis(self, eid: str, kind: str) -> AnalysisRow | None:
        with self.store.tx() as db:
            r = db.execute(
                "SELECT exp_id, kind, status, params, result, error, created_at, finished_at "
                f"FROM {self.p}_analyses WHERE exp_id = ? AND kind = ?",
                (eid, kind),
            ).fetchone()
        return None if r is None else _analysis(r)

    def queued_analyses(self) -> list[AnalysisRow]:
        with self.store.tx() as db:
            rows = db.execute(
                "SELECT exp_id, kind, status, params, result, error, created_at, finished_at "
                f"FROM {self.p}_analyses WHERE status IN ('queued', 'running') ORDER BY created_at"
            ).fetchall()
        return [_analysis(r) for r in rows]


@dataclass(slots=True)
class AnalysisRow:
    exp_id: str
    kind: str
    status: str
    params: dict[str, Any]
    result: dict[str, Any] | None
    error: str | None
    created_at: int
    finished_at: int | None


def _analysis(r: Any) -> AnalysisRow:
    return AnalysisRow(
        str(r[0]),
        str(r[1]),
        str(r[2]),
        json.loads(r[3]),
        json.loads(r[4]) if r[4] else None,
        r[5],
        int(r[6]),
        r[7],
    )
