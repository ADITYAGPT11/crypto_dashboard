"""The trial ledger: every configuration ever tested on a research question, append-only.

The bar a best result must clear (the deflated Sharpe's luck benchmark) rises with the number of
tries, and tries made in earlier experiments, on other templates or with a smarter search still
count. The ledger keeps that number honest across sessions: a row per distinct test (its
effective configuration hash) per data fingerprint, never edited or deleted, even when the
experiment that produced it is.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass

import numpy as np

from greenmtm.common.series import FloatArray
from greenmtm.store.sqlite import Store

SCHEMA = """
CREATE TABLE IF NOT EXISTS lab_ledger (
  question TEXT NOT NULL, trial TEXT NOT NULL, data_fp TEXT NOT NULL, spec_hash TEXT NOT NULL,
  exp_id TEXT NOT NULL, method TEXT NOT NULL, sr_daily REAL NOT NULL, sharpe REAL NOT NULL,
  trades INTEGER NOT NULL, at INTEGER NOT NULL,
  PRIMARY KEY (question, trial, data_fp)
) WITHOUT ROWID;
CREATE TRIGGER IF NOT EXISTS lab_ledger_no_update BEFORE UPDATE ON lab_ledger
  BEGIN SELECT RAISE(ABORT, 'the trial ledger is append-only'); END;
CREATE TRIGGER IF NOT EXISTS lab_ledger_no_delete BEFORE DELETE ON lab_ledger
  BEGIN SELECT RAISE(ABORT, 'the trial ledger is append-only'); END;
"""


def trial_id(effective: str) -> str:
    return hashlib.sha256(effective.encode()).hexdigest()[:20]


@dataclass(frozen=True, slots=True)
class Trial:
    trial: str
    sr_daily: float
    sharpe: float
    trades: int


@dataclass(frozen=True, slots=True)
class QuestionStats:
    question: str
    trials: int
    experiments: int
    first_at: int | None
    sr_daily: FloatArray  # every trial's daily Sharpe (for the variance of the luck benchmark)


class Ledger:
    def __init__(self, store: Store) -> None:
        self.store = store
        with store.tx() as db:
            db.executescript(SCHEMA)

    def record(
        self,
        question: str,
        data_fp: str,
        spec_hash: str,
        exp_id: str,
        method: str,
        rows: list[Trial],
    ) -> None:
        """Add trials (a trial already recorded for this question and data is not counted twice)."""
        now = int(time.time() * 1000)
        with self.store.tx() as db:
            db.executemany(
                "INSERT OR IGNORE INTO lab_ledger VALUES (?,?,?,?,?,?,?,?,?,?)",
                [
                    (
                        question,
                        t.trial,
                        data_fp,
                        spec_hash,
                        exp_id,
                        method,
                        t.sr_daily,
                        t.sharpe,
                        t.trades,
                        now,
                    )
                    for t in rows
                ],
            )

    def stats(self, question: str) -> QuestionStats:
        with self.store.tx() as db:
            rows = db.execute(
                "SELECT sr_daily, trades, exp_id, at FROM lab_ledger WHERE question = ?",
                (question,),
            ).fetchall()
        sr = np.array([float(r[0]) for r in rows if int(r[1]) > 0])
        return QuestionStats(
            question,
            len(rows),
            len({str(r[2]) for r in rows}),
            min((int(r[3]) for r in rows), default=None),
            sr,
        )

    def questions(self) -> list[tuple[str, int]]:
        with self.store.tx() as db:
            return [
                (str(r[0]), int(r[1]))
                for r in db.execute(
                    "SELECT question, COUNT(*) FROM lab_ledger GROUP BY question ORDER BY 2 DESC"
                )
            ]
