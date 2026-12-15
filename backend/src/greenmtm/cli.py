"""``greenmtm serve | backfill | research | forward | paper | openapi | ts-types``."""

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


def _paper(settings: Settings, check: bool) -> None:
    from greenmtm.api.paper_service import RULE_TEXT
    from greenmtm.common.series import Series
    from greenmtm.common.timeframes import Timeframe
    from greenmtm.forward.alerts import Telegram
    from greenmtm.forward.paper import BACKTEST, CAPITAL, MAX_TRADES, PaperJob, stats
    from greenmtm.forward.paper_store import PaperStore
    from greenmtm.marketdata.history import History
    from greenmtm.store.sqlite import Store

    db = Store(settings.db_path)
    history = History(db)
    tg = (
        Telegram(settings.telegram_token, settings.telegram_chat)
        if settings.telegram_token and settings.telegram_chat
        else None
    )

    def load(sym: str, tf: Timeframe, since: int, now: int) -> Series:
        history.ensure(sym, tf, since, now)
        return history.load(sym, tf, since, now)

    job = PaperJob(PaperStore(db), load, notifier=tg)
    if check:
        done = job.check(int(time.time() * 1000))
        print(
            f"{len(done)} new: {', '.join(done) or 'none'}; failed: {', '.join(job.state.failed) or 'none'}"
        )
    ts = job.store.trades(job.rule)
    st = stats(ts)
    started = job.store.started_at(job.rule)
    since = time.strftime("%Y-%m-%d %H:%M", time.gmtime(started / 1000)) if started else "never"
    print(
        f"\npaper test {job.rule} ({RULE_TEXT}), started {since} UTC, alerts {tg.name if tg else 'off'}"
    )
    rec = (
        f"mean {st.mean_r:+.2f}R"
        + (
            f" [{st.low:+.2f}, {st.high:+.2f}]"
            if st.low is not None and st.high is not None
            else ""
        )
        if st.mean_r is not None
        else "no closed trade"
    )
    print(
        f"account ${st.equity:,.2f} (from ${CAPITAL:,.0f}), {st.closed} of {MAX_TRADES} closed, "
        f"{st.wins} won, {st.open} open (${st.open_risk:,.2f} at risk), {rec}, "
        f"worst fall {100 * st.max_drawdown:.0f}%, verdict {st.verdict}"
    )
    for b in BACKTEST:
        print(f"backtest {b.label}: {b.mean:+.2f}R [{b.low:+.2f}, {b.high:+.2f}], n {b.n}")
    for e, x in reversed(ts[-20:]):
        when = time.strftime("%m-%d %H:%M", time.gmtime(e.closed_at / 1000))
        side = "long " if e.direction > 0 else "short"
        res = f"{x.reason:6} {x.r:+.2f}R ${x.pnl:+,.2f}" if x else "open"
        print(f"#{e.seq:<3} {when} {e.symbol:14} {side} {e.price:<12.6g} {res}")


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
    pp = sub.add_parser("paper", help="print the $1,000 paper test of the 4h trend rule")
    pp.add_argument("--check", action="store_true", help="run one pass now")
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
    elif args.cmd == "paper":
        _paper(settings, check=args.check)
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
