"""Market data for the optimizer: candles per timeframe (30m and 2h built from 15m and 1h),
historical funding rates (Binance's public archive) and a fingerprint of both, so an experiment
can prove it ran on identical data.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import io
import logging
import zipfile
from dataclasses import dataclass

import httpx
import numpy as np

from greenmtm.common.series import FloatArray, IntArray, Series
from greenmtm.common.timeframes import Timeframe, last_closed_open
from greenmtm.common.universe import to_exchange_symbol
from greenmtm.marketdata.history import History
from greenmtm.optimize.space import OptTimeframe
from greenmtm.store.sqlite import Store

log = logging.getLogger(__name__)

OPT_TF_MS: dict[OptTimeframe, int] = {
    "5m": 300_000,
    "15m": 900_000,
    "30m": 1_800_000,
    "1h": 3_600_000,
    "2h": 7_200_000,
    "4h": 14_400_000,
    "1d": 86_400_000,
}
#: Timeframes built from a finer stored one: (source, candles per bar).
RESAMPLED: dict[OptTimeframe, tuple[Timeframe, int]] = {"30m": ("15m", 2), "2h": ("1h", 2)}
FUNDING_ARCHIVE = "https://data.binance.vision/data/futures/um/monthly/fundingRate"
#: Candles loaded before the window so the slowest EMA has settled when trading starts.
WARMUP_SLOW_X = 3
DAY_MS = 86_400_000

FUNDING_SCHEMA = """
CREATE TABLE IF NOT EXISTS opt_funding (
  symbol TEXT NOT NULL, time INTEGER NOT NULL, rate_pct REAL NOT NULL,
  PRIMARY KEY (symbol, time)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS opt_funding_months (
  symbol TEXT NOT NULL, month TEXT NOT NULL, rows INTEGER NOT NULL,
  PRIMARY KEY (symbol, month)
) WITHOUT ROWID;
"""


def base_tf(tf: OptTimeframe) -> Timeframe:
    if tf in RESAMPLED:
        return RESAMPLED[tf][0]
    return tf  # type: ignore[return-value]  # every other optimizer timeframe is stored as is


def resample(s: Series, ms: int, per: int) -> Series:
    """Whole bars of ``ms`` from ``per`` consecutive candles of ``s`` (incomplete bars dropped)."""
    if len(s) == 0:
        return s
    key = s.open_time // ms
    starts = np.flatnonzero(np.concatenate([[True], key[1:] != key[:-1]]))
    counts = np.diff(np.concatenate([starts, [len(s)]]))
    keep = counts == per
    st = starts[keep]
    ends = st + per - 1
    high = np.maximum.reduceat(s.high, starts)[keep]
    low = np.minimum.reduceat(s.low, starts)[keep]
    vol = np.add.reduceat(s.volume, starts)[keep]
    taker = None if s.taker_buy is None else np.add.reduceat(s.taker_buy, starts)[keep]
    tf: Timeframe = s.tf
    return Series(s.symbol, tf, key[st] * ms, s.open[st], high, low, s.close[ends], vol, taker)


@dataclass(frozen=True, slots=True)
class Funding:
    time: IntArray
    rate_pct: FloatArray


class OptData:
    """Reads (and on request downloads) what an experiment needs from the engine's store."""

    def __init__(self, store: Store, history: History | None = None) -> None:
        self.store = store
        self.history = history or History(store)
        with store.tx() as db:
            db.executescript(FUNDING_SCHEMA)

    # -- candles ---------------------------------------------------------------------------
    def ensure(self, symbol: str, tf: OptTimeframe, since: int, until: int, warmup: int) -> None:
        b = base_tf(tf)
        start = since - warmup * OPT_TF_MS[tf]
        self.history.ensure(symbol, b, start, until)

    def candles(self, symbol: str, tf: OptTimeframe, since: int, until: int, warmup: int) -> Series:
        """Closed candles from ``warmup`` bars before ``since`` to the last one closed at ``until``."""
        b = base_tf(tf)
        ms = OPT_TF_MS[tf]
        start = since - warmup * ms
        last = last_closed_open(until, b)
        s = self.store.series(symbol, b, since=start, until=last)
        if tf in RESAMPLED:
            s = resample(s, ms, RESAMPLED[tf][1])
            # A bar is complete only if its last part closed by ``until``.
            s = s.slice(0, int(np.searchsorted(s.open_time, until - ms, side="right")))
        return s

    def first_day(self, symbols: tuple[str, ...], tfs: tuple[OptTimeframe, ...]) -> int | None:
        """The first UTC midnight on which some coin has stored candles on every timeframe
        (None if nothing is stored): the archive starts later than a long requested window."""
        starts: list[int] = []
        for sym in symbols:
            firsts = [self.store.candle_range(sym, base_tf(tf)) for tf in tfs]
            if all(r is not None for r in firsts):
                starts.append(max(r[0] for r in firsts if r is not None))
        if not starts:
            return None
        return -(-min(starts) // DAY_MS) * DAY_MS

    # -- funding ---------------------------------------------------------------------------
    def ensure_funding(
        self, symbol: str, since: int, until: int, client: httpx.Client | None = None
    ) -> None:
        """Download the months of funding rates not stored yet (the current month is retried)."""
        months = _months(since, until)
        this_month = dt.datetime.fromtimestamp(until / 1000, dt.UTC).strftime("%Y-%m")
        with self.store.tx() as db:
            done = {
                str(r[0])
                for r in db.execute(
                    "SELECT month FROM opt_funding_months WHERE symbol = ?", (symbol,)
                )
            }
        todo = [m for m in months if m not in done or m == this_month]
        if not todo:
            return
        own = client is None
        c = client or httpx.Client(
            timeout=20, headers={"User-Agent": "greenmtm-research/0.1"}, follow_redirects=True
        )
        try:
            for m in todo:
                rows = _funding_month(c, symbol, m)
                if rows is None:
                    continue
                with self.store.tx() as db:
                    db.executemany(
                        "INSERT OR REPLACE INTO opt_funding VALUES (?,?,?)",
                        [(symbol, t, r) for t, r in rows],
                    )
                    if m != this_month and rows:
                        db.execute(
                            "INSERT OR REPLACE INTO opt_funding_months VALUES (?,?,?)",
                            (symbol, m, len(rows)),
                        )
        finally:
            if own:
                c.close()

    def funding(self, symbol: str, since: int, until: int) -> Funding:
        with self.store.tx() as db:
            rows = db.execute(
                "SELECT time, rate_pct FROM opt_funding WHERE symbol = ? AND time BETWEEN ? AND ? "
                "ORDER BY time",
                (symbol, since, until),
            ).fetchall()
        return Funding(
            np.array([r[0] for r in rows], dtype=np.int64),
            np.array([r[1] for r in rows], dtype=np.float64),
        )


def _months(since: int, until: int) -> list[str]:
    d = dt.datetime.fromtimestamp(since / 1000, dt.UTC).replace(day=1)
    end = dt.datetime.fromtimestamp(until / 1000, dt.UTC)
    out: list[str] = []
    while d <= end:
        out.append(d.strftime("%Y-%m"))
        d = (d + dt.timedelta(days=32)).replace(day=1)
    return out


def _funding_month(c: httpx.Client, symbol: str, month: str) -> list[tuple[int, float]] | None:
    """One month of funding (time rounded to the hour, rate in percent); None if unpublished."""
    s = to_exchange_symbol(symbol)
    try:
        res = c.get(f"{FUNDING_ARCHIVE}/{s}/{s}-fundingRate-{month}.zip")
    except httpx.HTTPError as err:
        log.info("funding archive unreachable: %s", err)
        return None
    if res.status_code != 200:
        return None
    with zipfile.ZipFile(io.BytesIO(res.content)) as z:
        text = z.read(z.namelist()[0]).decode()
    return parse_funding(text)


def parse_funding(text: str) -> list[tuple[int, float]]:
    out: list[tuple[int, float]] = []
    for line in text.splitlines():
        parts = line.split(",")
        if len(parts) < 3 or not parts[0][:1].isdigit():
            continue  # header
        t = round(int(parts[0]) / 3_600_000) * 3_600_000
        out.append((t, float(parts[2]) * 100.0))
    return out


def fingerprint(parts: list[tuple[str, Series, Funding]]) -> str:
    """SHA-256 over every candle and funding value used (identical data = identical hash)."""
    h = hashlib.sha256()
    for name, s, f in sorted(parts, key=lambda p: p[0]):
        h.update(name.encode())
        for arr in (s.open_time, s.open, s.high, s.low, s.close):
            h.update(np.ascontiguousarray(arr).tobytes())
        h.update(np.ascontiguousarray(f.time).tobytes())
        h.update(np.ascontiguousarray(f.rate_pct).tobytes())
    return h.hexdigest()[:16]
