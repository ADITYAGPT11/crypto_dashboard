#!/usr/bin/env python3
"""Double confirmation for a crypto setup, read from the local GreenMTM engine.

  1st: GreenMTM found a pattern meeting at least 4 of its 6 checks.
  2nd: one of the next 10 candles CLOSES beyond the confirmation candle's high (long) or low
       (short) on at least 1.5x the 20-candle average volume (a wick is not enough), before a
       close through the pattern's extreme.

The rule lives in the engine (backend/src/greenmtm/analysis/follow_through.py); this script
only reads it. Observation only, never a prediction or a trade. Stdlib only.

  python3 confirm.py BTC-USDT                 # 4h, newest qualifying pattern
  python3 confirm.py ETH-USDT --tf 1h --json
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
import urllib.error
import urllib.request
from typing import Any

TF_MS = {"15m": 900_000, "1h": 3_600_000, "4h": 14_400_000, "1d": 86_400_000}


def get(api: str, path: str) -> Any:
    try:
        with urllib.request.urlopen(f"{api}{path}", timeout=60) as r:
            return json.load(r)
    except (urllib.error.URLError, TimeoutError) as err:
        sys.exit(f"GreenMTM engine not reachable at {api} ({err}). Run: npm run api")


def check(api: str, symbol: str, tf: str, min_checks: int) -> dict[str, Any]:
    """Newest pattern with ``min_checks``+ checks and its follow-through, as the engine has it."""
    analysis = get(api, f"/api/v1/analysis/{symbol}?tf={tf}&zoneTf={tf}&limit=600")
    occs = [o for o in analysis["occurrences"] if o["score"] >= min_checks]
    if not occs:
        return {
            "symbol": symbol,
            "tf": tf,
            "status": "none",
            "reason": f"no pattern with {min_checks}+ checks",
        }
    occ = max(occs, key=lambda o: o["time"])
    f = occ["follow"]
    long = occ["direction"] == "long"
    last = analysis["coverage"]["last"] or occ["time"]
    out: dict[str, Any] = {
        "symbol": symbol,
        "tf": tf,
        "pattern": occ["pattern"],
        "direction": occ["direction"],
        "checks": f"{occ['score']}/{len(occ['checks'])}",
        "first": "yes" if f["first"] else "no",
        "level": f["level"],
        "pattern_at": occ["time"] + TF_MS[tf],
        "candles_ago": (last - occ["time"]) // TF_MS[tf],
        "follow": f["status"],
        "ruleset": analysis["ruleset"],
        "record": record(analysis["verification"], long),
    }
    if f["double"]:
        return out | {
            "second": "yes",
            "status": "double",
            "at": f["time"] + TF_MS[tf],
            "close": f["close"],
            "volume_x": round(f["volumeX"], 2),
        }
    reason = {
        "confirmed": "follow-through came, but the pattern has under 4 checks",
        "waiting": f"no close {'above' if long else 'below'} {f['level']} on 1.5x volume yet",
        "lapsed": "no follow-through within 10 candles",
        "invalid": "price closed through the pattern's extreme first",
    }[f["status"]]
    status = "waiting" if f["status"] == "waiting" else "no"
    return out | {"second": "no", "status": status, "reason": reason}


def record(v: dict[str, Any], long: bool) -> str:
    """The engine's measurement of double confirmations on these candles vs any candle."""
    d = v["double"]
    base = v["baselineLong" if long else "baselineShort"]
    if d["n"] == 0:
        return "double confirmations not measured yet on this chart (n 0)"
    pct = lambda r: f"{100 * r['wins'] / r['n']:.0f}%" if r["n"] else "-"  # noqa: E731
    return (
        f"double confirmed reached 1 ATR first {pct(d)} ({100 * d['low']:.0f}-{100 * d['high']:.0f}%,"
        f" n {d['n']}) vs any candle {pct(base)}; break-even 50%"
    )


def utc(ms: int) -> str:
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")


def main() -> None:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("symbol", help="BASE-USDT, e.g. BTC-USDT")
    p.add_argument("--tf", default="4h", choices=list(TF_MS))
    p.add_argument("--min-checks", type=int, default=4, help="pick the newest pattern with this many")
    p.add_argument("--api", default="http://127.0.0.1:8000")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    r = check(a.api, a.symbol.upper(), a.tf, a.min_checks)
    if a.json:
        print(json.dumps(r))
    elif r["status"] == "none":
        print(f"{r['symbol']} {r['tf']}: no setup ({r['reason']})")
    else:
        print(f"{r['symbol']} {r['tf']} · {r['pattern']} {r['direction']} · {r['checks']} checks")
        print(f"  pattern closed {utc(r['pattern_at'])} ({r['candles_ago']} candles ago)")
        print(
            f"  1st {'✓' if r['first'] == 'yes' else '✗'} pattern   "
            f"2nd {'✓' if r['second'] == 'yes' else '…'} close beyond {r['level']}"
        )
        if r["status"] == "double":
            print(
                f"  DOUBLE CONFIRMED at {utc(r['at'])} · close {r['close']} · {r['volume_x']}x vol"
            )
        else:
            print(f"  {'Waiting' if r['status'] == 'waiting' else 'Not confirmed'}: {r['reason']}")
        print(f"  Measured: {r['record']}")
    sys.exit(0 if r["status"] == "double" else 1)


if __name__ == "__main__":
    main()
