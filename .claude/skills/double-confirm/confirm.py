#!/usr/bin/env python3
"""Double confirmation for a crypto setup, read from the local GreenMTM engine.

  1st: GreenMTM found a pattern meeting at least --min-checks of its 6 checks.
  2nd: a LATER closed candle closes beyond the confirmation candle's high (long) or low (short)
       on at least --vol-x times the 20-candle average volume. A wick through the level is not
       enough; the candle must close beyond it (the trader-entry rule).

Observation only, never a prediction or a trade. Stdlib only.

  python3 confirm.py BTC-USDT                 # 4h, newest qualifying pattern
  python3 confirm.py ETH-USDT --tf 1h --min-checks 5 --json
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


def check(api: str, symbol: str, tf: str, min_checks: int, vol_x: float) -> dict[str, Any]:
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
    candles = get(api, f"/api/v1/candles/{symbol}?tf={tf}&limit=600")["candles"]
    times = [c[0] for c in candles]
    if occ["time"] not in times:
        return {
            "symbol": symbol,
            "tf": tf,
            "status": "none",
            "reason": "confirmation candle not in history",
        }
    i = times.index(occ["time"])
    sig = candles[i]
    long = occ["direction"] == "long"
    level = sig[2] if long else sig[3]
    out: dict[str, Any] = {
        "symbol": symbol,
        "tf": tf,
        "pattern": occ["pattern"],
        "direction": occ["direction"],
        "checks": f"{occ['score']}/{len(occ['checks'])}",
        "first": "yes",
        "level": level,
        "pattern_at": occ["time"] + TF_MS[tf],
        "candles_ago": len(candles) - 1 - i,
    }
    for j in range(i + 1, len(candles)):
        c = candles[j]
        window = [x[5] for x in candles[max(0, j - 20) : j]]
        avg = sum(window) / len(window) if window else 0
        beyond = c[4] > level if long else c[4] < level
        if beyond and avg and c[5] >= vol_x * avg:
            out |= {
                "second": "yes",
                "status": "double",
                "at": c[0] + TF_MS[tf],
                "close": c[4],
                "volume_x": round(c[5] / avg, 2),
            }
            return out
    out |= {
        "second": "no",
        "status": "waiting",
        "reason": f"no close {'above' if long else 'below'} {level} on {vol_x}x volume yet",
    }
    return out


def utc(ms: int) -> str:
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")


def main() -> None:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("symbol", help="BASE-USDT, e.g. BTC-USDT")
    p.add_argument("--tf", default="4h", choices=list(TF_MS))
    p.add_argument("--min-checks", type=int, default=4)
    p.add_argument("--vol-x", type=float, default=1.5)
    p.add_argument("--api", default="http://127.0.0.1:8000")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    r = check(a.api, a.symbol.upper(), a.tf, a.min_checks, a.vol_x)
    if a.json:
        print(json.dumps(r))
    elif r["status"] == "none":
        print(f"{r['symbol']} {r['tf']}: no setup ({r['reason']})")
    else:
        print(f"{r['symbol']} {r['tf']} · {r['pattern']} {r['direction']} · {r['checks']} checks")
        print(f"  pattern closed {utc(r['pattern_at'])} ({r['candles_ago']} candles ago)")
        print(
            f"  1st ✓ pattern   2nd {'✓' if r['second'] == 'yes' else '…'} close beyond {r['level']}"
        )
        if r["status"] == "double":
            print(
                f"  DOUBLE CONFIRMED at {utc(r['at'])} · close {r['close']} · {r['volume_x']}x vol"
            )
        else:
            print(f"  Waiting: {r['reason']}")
    sys.exit(0 if r["status"] == "double" else 1)


if __name__ == "__main__":
    main()
