"""The latest pooled study per timeframe, kept in the engine's SQLite file."""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any, cast

from greenmtm.analysis.confirmation import Record
from greenmtm.common.timeframes import Timeframe
from greenmtm.research.pooled import GroupResult, Study
from greenmtm.store.sqlite import Store

SCHEMA = """
CREATE TABLE IF NOT EXISTS research_studies (
  tf TEXT PRIMARY KEY, ruleset TEXT NOT NULL, computed_at INTEGER NOT NULL, body TEXT NOT NULL
);
"""


def _record(d: dict[str, Any]) -> Record:
    return Record(
        int(d["n"]), int(d["wins"]), float(d["low"]), float(d["high"]), float(d["break_even"])
    )


def from_json(body: str) -> Study:
    d = cast(dict[str, Any], json.loads(body))
    groups = [
        GroupResult(
            group=g["group"],
            y1=_record(g["y1"]),
            y2=_record(g["y2"]),
            all=_record(g["all"]),
            p_y1=g["p_y1"],
            fdr_pass=bool(g["fdr_pass"]),
            verdict=g["verdict"],
        )
        for g in d.pop("groups")
    ]
    return Study(**d, groups=groups)


class ResearchStore:
    def __init__(self, store: Store) -> None:
        self.store = store
        with store.tx() as db:
            db.executescript(SCHEMA)

    def put(self, study: Study, ruleset: str) -> None:
        with self.store.tx() as db:
            db.execute(
                "INSERT OR REPLACE INTO research_studies VALUES (?,?,?,?)",
                (study.tf, ruleset, study.computed_at, json.dumps(asdict(study))),
            )

    def get(self, tf: Timeframe) -> tuple[Study, str] | None:
        """The stored study and the rule set it was computed with."""
        with self.store.tx() as db:
            row = db.execute(
                "SELECT ruleset, body FROM research_studies WHERE tf = ?", (tf,)
            ).fetchone()
        if row is None:
            return None
        return from_json(str(row[1])), str(row[0])
