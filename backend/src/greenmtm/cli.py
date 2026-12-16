"""``greenmtm serve | backfill | research | forward | optimize | openapi | ts-types``."""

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


def _forward(settings: Settings, check: bool, test_alert: bool) -> None:
    from greenmtm.analysis.catalog import RULESET_VERSION
    from greenmtm.common.series import Series
    from greenmtm.common.timeframes import Timeframe
    from greenmtm.forward.alerts import AlertError, Telegram
    from greenmtm.forward.job import ForwardJob
    from greenmtm.forward.store import ForwardStore
    from greenmtm.forward.watch import compare
    from greenmtm.marketdata.history import History
    from greenmtm.research.store import ResearchStore
    from greenmtm.store.sqlite import Store

    db = Store(settings.db_path)
    history = History(db)
    tg = (
        Telegram(settings.telegram_token, settings.telegram_chat)
        if settings.telegram_token and settings.telegram_chat
        else None
    )
    if test_alert:
        if tg is None:
            sys.exit("Telegram is off: set GREENMTM_TELEGRAM_TOKEN and GREENMTM_TELEGRAM_CHAT")
        try:
            tg.send("GreenMTM test message: alerts reach this chat.")
        except AlertError as err:
            sys.exit(f"Telegram failed: {err}")
        print("sent")
        return

    def load(sym: str, tf: Timeframe, since: int, now: int) -> Series:
        history.ensure(sym, tf, since, now)
        return history.load(sym, tf, since, now)

    store = ForwardStore(db)
    job = ForwardJob(store, ResearchStore(db), load, settings.universe, settings.forward_tfs, tg)
    if check:
        now = int(time.time() * 1000)
        for tf in settings.forward_tfs:
            new = job.check(tf, now)
            print(f"{tf}: {len(new)} new, failed: {', '.join(job.state.failed[tf]) or 'none'}")
    started = store.started_at(RULESET_VERSION)
    since = time.strftime("%Y-%m-%d %H:%M", time.gmtime(started / 1000)) if started else "never"
    print(
        f"\nforward log {RULESET_VERSION}, started {since} UTC, alerts {tg.name if tg else 'off'}"
    )
    tallies = store.tallies(RULESET_VERSION)
    print(f"{'tf':4} {'forward':>16} {'backtest':>16}  compare")
    for tf in settings.forward_tfs:
        t, other = tallies.get(tf, (None, 0))
        fwd = t.record() if t else Record(0, 0, 0.0, 0.0, 0.5)
        back, _ = job.backtest(tf)
        print(
            f"{tf:4} {_cell(fwd):>16} {_cell(back) if back else '-':>16}  {compare(fwd, back)}"
            f"{f' ({other} not counted)' if other else ''}"
        )
    for c, o, a in store.cases(RULESET_VERSION, limit=20):
        when = time.strftime("%m-%d %H:%M", time.gmtime(c.closed_at / 1000))
        print(
            f"{when} {c.symbol:10} {c.tf:4} {c.pattern:22} {c.direction:5} "
            f"{o.outcome if o else 'pending':8} alert {a.status if a else '-'}"
        )


def _optimize(settings: Settings, args: argparse.Namespace) -> None:
    """Run (or list) optimizer experiments in the foreground, sharing the API's store."""
    from greenmtm.api.optimize_service import results
    from greenmtm.optimize.data import OptData
    from greenmtm.optimize.experiment import Spec, default_window
    from greenmtm.optimize.portfolio import Account
    from greenmtm.optimize.runner import OptimizerRunner
    from greenmtm.optimize.space import Space
    from greenmtm.optimize.store import OptStore
    from greenmtm.store.sqlite import Store

    db = Store(settings.db_path)
    runner = OptimizerRunner(
        OptStore(db),
        OptData(db),
        settings.db_path,
        args.workers or settings.optimize_workers or None,
    )
    if args.list:
        for r in runner.store.all():
            print(f"{r.id}  {r.status:9} {r.done:>7,}/{r.total:<7,} {r.name}")
        return
    row = runner.store.get(args.resume) if args.resume else None
    if row is None:
        since, until = default_window(args.days, int(time.time() * 1000))
        space = Space(tf=tuple(args.tf.split(","))) if args.tf else Space()  # type: ignore[arg-type]
        spec = Spec(space, Account(), settings.universe, since, until)
        row = runner.submit(spec, f"CLI · {', '.join(space.tf)} · {space.total:,} configs")
        print(f"experiment {row.id}: {row.total:,} configurations")
    runner.run(row)
    got = runner.store.get(row.id)
    assert got is not None
    print(f"{got.status}: {got.done:,}/{got.total:,} in {got.seconds:.0f}s, data {got.fingerprint}")
    res = results(runner, got.id)
    cols = res.columns
    spec2 = Spec.from_json(got.spec)
    for title, idx in (("best net", res.best[:10]), ("most robust", res.robust[:10])):
        print(f"\n{title}:")
        for i in idx:
            c = spec2.space.config(i)
            print(
                f"  {i:>6} net {cols['net_pct'][i]:>8.1f}%  dd {cols['max_dd_pct'][i]:5.1f}%  "
                f"pf {cols['pf'][i]:5.2f}  n {cols['trades'][i]:>5.0f}  oos {cols['oos_net_pct'][i]:>7.1f}%  "
                f"robust {cols['robust'][i]:5.1f}  {c.describe()}"
            )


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
    fw = sub.add_parser("forward", help="print the forward log (every double confirmation)")
    fw.add_argument("--check", action="store_true", help="run one pass on every timeframe now")
    fw.add_argument(
        "--test-alert", action="store_true", help="send a test message to the Telegram chat"
    )
    op = sub.add_parser("optimize", help="run a strategy optimizer experiment in the foreground")
    op.add_argument("--days", type=int, default=365)
    op.add_argument("--tf", default="", help="timeframes, e.g. 1h,4h (default: the form's)")
    op.add_argument("--workers", type=int, default=0)
    op.add_argument("--resume", default="", help="experiment id to resume")
    op.add_argument("--list", action="store_true", help="list stored experiments")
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
    elif args.cmd == "forward":
        _forward(settings, check=args.check, test_alert=args.test_alert)
    elif args.cmd == "optimize":
        _optimize(settings, args)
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
