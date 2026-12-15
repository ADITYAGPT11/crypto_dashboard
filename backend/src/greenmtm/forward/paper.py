"""The paper test: a $1,000 paper account trading the 4h trend rule live, never executed.

Fixed before the first paper trade (a change = a new ``TEST_ID``, a new test):

- **Rule:** ``analysis/trend_rule.py`` (EMA 7/34 cross, 20° within 10 candles, market entry,
  stop at the line - 0.1 ATR, 3R target, 120-candle limit), on Binance USDⓈ-M perpetual 4h
  candles of ``PAPER_UNIVERSE`` (the 20 coins of the research).
- **Every signal, one open trade per coin:** every entry the rule makes on a coin whose candle
  closed after the test started is taken; a coin's next trade only starts after its last one
  ended, so several coins can be in trades at once. Entries are written in time order (ties by
  coin order) and wait until every coin that loaded has that candle.
- **Size:** risk ``RISK`` (2%) of the closed equity at the stop: ``CAPITAL`` ($1,000) plus every
  trade that ended at or before the entry candle. One trade's notional never exceeds that
  equity; the open trades together can (leverage, as in the backtest).
- **Costs:** 0.05% fee per side, 0.02% slippage on market and stop fills. Funding is not
  included (in the backtest it cost about 0.02R a trade).
- **Stop the test** after ``MAX_TRADES`` (100) trades: no new entry after the 100th; the test
  ends when all 100 have closed.
- **Judged by:** the mean R per trade with its 95% range, against the backtest
  (``BACKTEST``). Edge shown = the range is above 0 after costs; anything else = no edge shown.

Nothing here places an order. The engine only writes down what the rule would have done.
"""

from __future__ import annotations

import logging
import math
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from greenmtm.analysis.trend_rule import PARAMS, RULE_ID, Entry, Params, exit_of, trades
from greenmtm.common.series import Series
from greenmtm.common.timeframes import TF_MS, Timeframe, last_closed_open
from greenmtm.forward.alerts import AlertError, Notifier, price_text
from greenmtm.forward.paper_store import AlertKind, PaperEntry, PaperExit, PaperStore, Trade
from greenmtm.forward.store import Alert

log = logging.getLogger(__name__)

#: This test (the rule and how the account takes its signals). A change = a new test.
TEST_ID = f"{RULE_ID}/every-signal"
TF: Timeframe = "4h"
CAPITAL = 1000.0
RISK = 0.02
MAX_TRADES = 100
#: The 20 coins of the research (CoinGecko top 20 non-stable coins with Binance history).
#: SHIB trades as 1000SHIB on Binance futures.
PAPER_UNIVERSE: tuple[str, ...] = (
    "BTC-USDT", "ETH-USDT", "BNB-USDT", "XRP-USDT", "SOL-USDT", "TRX-USDT", "ZEC-USDT",
    "DOGE-USDT", "LINK-USDT", "ADA-USDT", "XLM-USDT", "BCH-USDT", "NEAR-USDT", "LTC-USDT",
    "AVAX-USDT", "UNI-USDT", "SUI-USDT", "HBAR-USDT", "1000SHIB-USDT", "TAO-USDT",
)  # fmt: skip
#: Candles loaded per coin (EMAs and ATR settle in the first ``PARAMS.warm``).
LIMIT = 1500
SETTLE_MS = 20_000
RECHECK_MS = 10 * 60_000
TICK_S = 15.0


@dataclass(frozen=True, slots=True)
class Backtest:
    label: str
    n: int
    mean: float
    low: float
    high: float


#: The research numbers this test is compared with (every signal, one open trade per coin,
#: 20 coins, Binance spot 4h, fees + slippage + funding, R a trade with 95% range).
BACKTEST: tuple[Backtest, ...] = (
    Backtest("2017-2026", 468, 0.41, 0.26, 0.57),
    Backtest("2022-2026", 334, 0.33, 0.15, 0.51),
)

Loader = Callable[[str, Timeframe, int, int], Series]


def size(equity: float, e: Entry) -> tuple[float, float]:
    """(qty in coins, dollars lost at the stop) for ``e`` at ``RISK`` of ``equity``, notional
    capped at the equity (no leverage)."""
    notional = min(equity * RISK * e.price / e.risk, equity)
    qty = notional / e.price
    return qty, qty * e.risk


def pnl(entry: PaperEntry, exit_price: float, p: Params = PARAMS) -> float:
    """Dollars after fees (slippage is in both prices)."""
    d = entry.direction
    return entry.qty * (d * (exit_price - entry.price) - p.fee * (entry.price + exit_price))


@dataclass(frozen=True, slots=True)
class Stats:
    equity: float
    closed: int
    wins: int
    mean_r: float | None
    low: float | None
    high: float | None
    #: Largest fall from a high of closed equity, as a fraction.
    max_drawdown: float
    verdict: str
    #: Trades open now and the dollars they lose together if every stop is hit.
    open: int
    open_risk: float


def closed_equity(ts: list[Trade], t: int) -> float:
    """``CAPITAL`` plus every trade whose exit candle opened at or before ``t``."""
    return CAPITAL + sum(x.pnl for _, x in ts if x is not None and x.exit_time <= t)


def stats(ts: list[Trade]) -> Stats:
    done = sorted(
        ((e, x) for e, x in ts if x is not None), key=lambda t: (t[1].exit_time, t[0].seq)
    )
    rs = [x.r for _, x in done]
    eq = [CAPITAL]
    for _, x in done:
        eq.append(eq[-1] + x.pnl)
    peak, dd = eq[0], 0.0
    for v in eq:
        peak = max(peak, v)
        dd = max(dd, 1 - v / peak)
    n = len(rs)
    mean = sum(rs) / n if n else None
    low = high = None
    if n >= 2 and mean is not None:
        sd = math.sqrt(sum((r - mean) ** 2 for r in rs) / (n - 1))
        low, high = mean - 1.96 * sd / math.sqrt(n), mean + 1.96 * sd / math.sqrt(n)
    if n < 30:
        verdict = "tooFew"
    elif low is not None and low > 0:
        verdict = "edge"
    else:
        verdict = "noEdge"
    still = [e for e, x in ts if x is None]
    return Stats(
        eq[-1], n, sum(r > 0 for r in rs), mean, low, high, dd, verdict,
        len(still), sum(e.risk_usd for e in still),
    )  # fmt: skip


def message(kind: AlertKind, t: Trade, st: Stats) -> str:
    e, x = t
    side = "LONG" if e.direction > 0 else "SHORT"
    head = f"GreenMTM · PAPER trade #{e.seq} of {MAX_TRADES} (not executed, no order placed)"
    if kind == "entry" or x is None:
        when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(e.closed_at / 1000))
        body = [
            f"Opened {side} {e.symbol} 4h at {price_text(e.price)} · {when}",
            f"Stop {price_text(e.stop)} · target (3R) {price_text(e.target)} · "
            f"closes by itself after {PARAMS.max_bars} candles",
            f"Size {e.qty:.6g} coins (${e.qty * e.price:,.2f}), risk ${e.risk_usd:,.2f} = "
            f"{100 * RISK:.0f}% of ${e.equity:,.2f}",
        ]
    else:
        when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(x.closed_at / 1000))
        body = [
            f"Closed {side} {e.symbol} at {price_text(x.price)} ({x.reason}) · {when}",
            f"Result {x.r:+.2f}R = ${x.pnl:+,.2f} · account ${x.equity:,.2f}",
        ]
    rec = (
        f"Paper record: {st.closed} closed, mean {st.mean_r:+.2f}R"
        + (
            f" [{st.low:+.2f}, {st.high:+.2f}]"
            if st.low is not None and st.high is not None
            else ""
        )
        if st.mean_r is not None
        else "Paper record: no closed trade yet"
    )
    b = BACKTEST[0]
    return "\n".join(
        [head, *body, rec, f"Backtest: {b.mean:+.2f}R [{b.low:+.2f}, {b.high:+.2f}], n {b.n}"]
    )


@dataclass(slots=True)
class PaperState:
    checked: int = 0
    seen: int = 0
    #: Newest 4h candle any coin had on the last pass, and the oldest "newest" (the laggard).
    newest: int = 0
    oldest: int = 0
    failed: list[str] = field(default_factory=list[str])
    error: str | None = None


class PaperJob:
    def __init__(
        self,
        store: PaperStore,
        load: Loader,
        symbols: tuple[str, ...] = PAPER_UNIVERSE,
        notifier: Notifier | None = None,
        params: Params = PARAMS,
        rule: str = TEST_ID,
    ) -> None:
        self.store = store
        self.load = load
        self.symbols = symbols
        self.notifier = notifier
        self.params = params
        self.rule = rule
        self.state = PaperState()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def check(self, now: int) -> list[str]:
        """One pass: load every coin, close the open trades that ended, open every new signal.
        Returns what happened ("entry <id>", "exit <id>")."""
        started = self.store.started(self.rule, now)
        since = last_closed_open(now, TF) - (LIMIT - 1) * TF_MS[TF]
        series: dict[str, Series] = {}
        failed: list[str] = []
        for sym in self.symbols:
            try:
                s = self.load(sym, TF, since, now)
                if len(s) == 0:
                    raise ValueError("no candles")
                series[sym] = s
            except Exception:
                failed.append(sym)
                log.exception("paper %s failed", sym)
        newest = [int(s.open_time[-1]) for s in series.values()]
        self.state.failed = failed
        self.state.newest = max(newest, default=0)
        self.state.oldest = min(newest, default=0)
        done = self._advance(series, started, now)
        self.state.checked = int(time.time() * 1000)
        self.alert(now)
        return done

    def _advance(self, series: dict[str, Series], started: int, now: int) -> list[str]:
        done: list[str] = []
        ts = self.store.trades(self.rule)
        # 1. close what ended, oldest exit first
        ended: list[tuple[PaperEntry, PaperExit]] = []
        for e, x in ts:
            if x is None:
                got = self._exit(series.get(e.symbol), e, ts, now)
                if got is not None:
                    ended.append((e, got))
        for e, x in sorted(ended, key=lambda t: (t[1].exit_time, t[0].seq)):
            self._close(e, x, done)
        ts = self.store.trades(self.rule)
        # 2. open every new signal, in time order; an open trade whose coin did not load
        #    could end before them, so wait for it
        if any(x is None and e.symbol not in series for e, x in ts):
            return done
        horizon = min((int(s.open_time[-1]) for s in series.values()), default=0)
        taken = {(e.symbol, e.entry_time) for e, _ in ts}
        busy_until: dict[str, int] = {}
        for e, x in ts:
            busy_until[e.symbol] = max(busy_until.get(e.symbol, 0), x.exit_time if x else 2**62)
        cands: list[tuple[int, int, str, Entry]] = []
        for rank, sym in enumerate(self.symbols):
            s = series.get(sym)
            if s is None:
                continue
            for en, _ in trades(s, self.params):
                t = int(s.open_time[en.index])
                if s.close_time(en.index) < started or t > horizon or (sym, t) in taken:
                    continue
                if t < busy_until.get(sym, 0):
                    continue
                cands.append((t, rank, sym, en))
        for t, _, sym, en in sorted(cands, key=lambda c: (c[0], c[1])):
            ts = self.store.trades(self.rule)
            if len(ts) >= MAX_TRADES:
                break
            s = series[sym]
            equity = closed_equity(ts, t)
            qty, risk_usd = size(equity, en)
            seq = len(ts) + 1
            entry = PaperEntry(
                id=f"{self.rule}|{seq}|{sym}|{t}",
                rule=self.rule, seq=seq, symbol=sym, direction=en.direction,
                cross_time=int(s.open_time[en.cross_index]), entry_time=t,
                closed_at=s.close_time(en.index), line=en.line, atr=en.atr, price=en.price,
                stop=en.stop, target=en.target, equity=equity, qty=qty, risk_usd=risk_usd,
                logged_at=now,
            )  # fmt: skip
            if not self.store.add_entry(entry):
                continue
            log.info("paper: opened %s", entry.id)
            done.append(f"entry {entry.id}")
            # found late: it may have ended already (later entries must see its result)
            x = self._exit(s, entry, self.store.trades(self.rule), now)
            if x is not None:
                self._close(entry, x, done)
        return done

    def _close(self, e: PaperEntry, x: PaperExit, done: list[str]) -> None:
        if self.store.add_exit(e.id, x):
            log.info("paper: closed %s %s", e.id, x.reason)
            done.append(f"exit {e.id}")

    def _exit(self, s: Series | None, e: PaperEntry, ts: list[Trade], now: int) -> PaperExit | None:
        if s is None:
            return None
        k0 = next((i for i in range(len(s)) if int(s.open_time[i]) == e.entry_time), None)
        if k0 is None:
            return None
        x = exit_of(s, k0, e.direction, e.stop, e.target, self.params)
        if x is None:
            return None
        money = pnl(e, x.price, self.params)
        t = int(s.open_time[x.index])
        return PaperExit(
            exit_time=t, closed_at=s.close_time(x.index), price=x.price, reason=x.reason,
            pnl=money, r=money / e.risk_usd, equity=closed_equity(ts, t) + money, logged_at=now,
        )  # fmt: skip

    def alert(self, now: int) -> None:
        """Send every alert due. One found more than a candle after its close is logged but
        not sent (``late``): it would arrive after the moment it describes."""
        due = self.store.alerts_due(self.rule)
        if not due:
            return
        st = stats(self.store.trades(self.rule))
        for kind, t in due:
            e, x = t
            ev = x if kind == "exit" and x is not None else e
            closed_at, logged_at = ev.closed_at, ev.logged_at
            if self.notifier is None:
                self.store.put_alert(kind, e.id, Alert("off", 0, None, now))
                continue
            if logged_at - closed_at > TF_MS[TF]:
                self.store.put_alert(kind, e.id, Alert("late", 0, None, now))
                continue
            prev = self.store.alert(kind, e.id)
            tries = (prev.tries if prev else 0) + 1
            try:
                self.notifier.send(message(kind, t, st))
                self.store.put_alert(kind, e.id, Alert("sent", tries, None, now))
            except AlertError as err:
                self.store.put_alert(kind, e.id, Alert("failed", tries, str(err), now))
                log.warning("paper alert %s %s failed: %s", kind, e.id, err)

    def due(self, now: int) -> bool:
        expect = last_closed_open(now - SETTLE_MS, TF)
        return self.state.seen != expect or now - self.state.checked >= RECHECK_MS

    def tick(self, now: int) -> None:
        if self._stop.is_set() or not self.due(now):
            return
        self.state.seen = last_closed_open(now - SETTLE_MS, TF)
        try:
            self.check(now)
            self.state.error = None
        except Exception as err:  # keep the API up whatever happens here
            self.state.error = type(err).__name__
            log.exception("paper pass failed")

    def _loop(self) -> None:
        while not self._stop.is_set():
            self.tick(int(time.time() * 1000))
            self._stop.wait(TICK_S)

    def start(self) -> None:
        if self._thread is None:
            self._thread = threading.Thread(target=self._loop, name="paper", daemon=True)
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()
