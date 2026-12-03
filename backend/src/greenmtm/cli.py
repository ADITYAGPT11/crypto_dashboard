"""``greenmtm serve | backfill | research | openapi | ts-types``."""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time

from greenmtm.analysis.confirmation import Record
from greenmtm.common.timeframes import parse_timeframe
from greenmtm.config import Settings


def _cell(r: Record) -> str:
    return f"{100 * r.wins / r.n:4.0f}% n{r.n:<6}" if r.n else "     -     "


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="greenmtm", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("serve", help="run the API")
    bf = sub.add_parser("backfill", help="download history into the store")
    bf.add_argument("tf", nargs="*", default=["1h", "4h", "1d"])
    rs = sub.add_parser(
        "research", help="run the pooled study (every coin, 2 years, year 1 / year 2) and store it"
    )
    rs.add_argument("tf", nargs="*", default=["4h", "1d", "1h", "15m"])
    rs.add_argument("--days", type=int, default=730)
    sub.add_parser("openapi", help="print the OpenAPI document")
    sub.add_parser("ts-types", help="print TypeScript interfaces for the API (src/api/schema.ts)")
    args = p.parse_args(argv)
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    settings = Settings()

    if args.cmd == "serve":
        import uvicorn

        from greenmtm.api.app import create_app

        uvicorn.run(create_app(settings), host=settings.host, port=settings.port)
    elif args.cmd == "backfill":
        from greenmtm.marketdata.history import History
        from greenmtm.store.sqlite import Store

        h = History(Store(settings.db_path))
        now = int(time.time() * 1000)
        for tf in args.tf:
            for symbol in settings.universe:
                c = h.ensure(
                    symbol, parse_timeframe(tf), now - settings.history_days * 86_400_000, now
                )
                print(f"{symbol} {tf}: {c.count} candles, {c.gaps} gaps, {c.behind} behind")
    elif args.cmd == "research":
        from greenmtm.analysis.catalog import RULESET_VERSION
        from greenmtm.research.job import run_tf
        from greenmtm.research.store import ResearchStore
        from greenmtm.store.sqlite import Store

        store = ResearchStore(Store(settings.db_path))
        for tf in args.tf:
            st = run_tf(
                str(settings.db_path), list(settings.universe), parse_timeframe(tf), args.days
            )
            store.put(st, RULESET_VERSION)
            print(
                f"\n{tf}: {len(st.coins)} coins ({', '.join(st.failed) or 'none'} failed), "
                f"{st.days} days, split at {time.strftime('%Y-%m-%d', time.gmtime(st.split_at / 1000))}, "
                f"{st.tested} tested, {st.passed} pass FDR {st.fdr_q} ({st.seconds:.0f}s)"
            )
            print(f"{'group':42} {'year 1':>16} {'year 2':>16} {'BE':>5}  verdict")
            for g in sorted(st.groups, key=lambda g: (g.verdict == "tooFew", g.group)):
                print(
                    f"{g.group:42} {_cell(g.y1):>16} {_cell(g.y2):>16} "
                    f"{100 * g.all.break_even:4.1f}%  {g.verdict}"
                )
    elif args.cmd == "openapi":
        from greenmtm.api.app import create_app

        app = create_app(Settings(record_depth=False))
        json.dump(app.openapi(), sys.stdout, indent=1, sort_keys=True)
        sys.stdout.write("\n")
    elif args.cmd == "ts-types":
        from greenmtm.api.app import create_app
        from greenmtm.api.ts_types import generate

        sys.stdout.write(generate(create_app(Settings(record_depth=False)).openapi()))


if __name__ == "__main__":
    main()
