"""Frozen real history: any rule change shows up here as a reviewed diff.

If this fails after an intended rule change, bump ``RULESET_VERSION`` and
regenerate the snapshot: ``uv run python -m tests.test_golden``.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.confirmation import Record
from greenmtm.analysis.engine import analyze

from .helpers import real_eth_4h

SNAPSHOT = Path(__file__).parent / "fixtures" / "golden_eth_4h.json"


def snapshot() -> dict[str, object]:
    a = analyze(real_eth_4h())
    hits = Counter(f"{o.hit.pattern}|{o.location}" for o in a.occurrences)
    scores = Counter(f"{o.hit.direction}|score={o.checklist.score}" for o in a.occurrences)
    checks = Counter(c.id for o in a.occurrences for c in o.checklist.checks if c.passed)
    lv = a.levels
    follow = Counter(f"{o.follow.status}|double={o.follow.double}" for o in a.occurrences)
    v = a.verification

    def rec(r: Record) -> str:
        return f"{r.wins}/{r.n}"

    return {
        "ruleset": RULESET_VERSION,
        "candles": len(a.series),
        "hits": dict(sorted(hits.items())),
        "scores": dict(sorted(scores.items())),
        "checksPassed": dict(sorted(checks.items())),
        "zones": len(lv.zones),
        "orderBlocks": len(lv.order_blocks),
        "fvgs": len(lv.fvgs),
        "structureBreaks": len(lv.structure),
        "follow": dict(sorted(follow.items())),
        "verify": {
            "patterns": rec(v.patterns),
            "first": rec(v.first),
            "double": rec(v.double),
            "baselineLong": rec(v.baseline_long),
            "baselineShort": rec(v.baseline_short),
            "byScore": [rec(r) for r in v.by_score],
            "open": v.open,
            "doubleBreakEven": round(v.double.break_even, 4),
        },
    }


def test_matches_golden_snapshot() -> None:
    assert json.loads(SNAPSHOT.read_text()) == snapshot()


if __name__ == "__main__":
    SNAPSHOT.write_text(json.dumps(snapshot(), indent=1) + "\n")
