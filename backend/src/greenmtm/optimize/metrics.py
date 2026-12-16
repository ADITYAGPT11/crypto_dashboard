"""Performance of one simulated account: the figures every configuration is ranked by, and the
detail the page shows for one configuration (curves, months, coins, sides, trades).

Every rate comes with its sample size; win rates carry a Wilson 95% range. Sharpe is on daily
returns of the marked-to-market equity, annualised with sqrt(365) (crypto trades every day).
"""

from __future__ import annotations

import datetime as dt
import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from greenmtm.analysis.confirmation import wilson
from greenmtm.common.series import FloatArray, IntArray
from greenmtm.optimize.portfolio import Book, Trade

DAY_MS = 86_400_000
REGIMES = ("bull", "bear", "range")
#: Trend regime of a coin at a signal: its change over the last 30 days beyond +-10%.
REGIME_DAYS = 30
REGIME_PCT = 10.0


def regime_labels(close: FloatArray, tf_ms: int) -> list[str]:
    """Per candle: ``bull`` / ``bear`` / ``range`` from closes up to that candle only."""
    lb = max(1, round(REGIME_DAYS * DAY_MS / tf_ms))
    out = ["range"] * close.shape[0]
    if close.shape[0] <= lb:
        return out
    ch = (close[lb:] / close[:-lb] - 1) * 100
    for k, v in enumerate(ch):
        if v > REGIME_PCT:
            out[k + lb] = "bull"
        elif v < -REGIME_PCT:
            out[k + lb] = "bear"
    return out


@dataclass(frozen=True, slots=True)
class Window:
    since: int
    split: int  # in-sample before, out-of-sample from here
    until: int


def _pf(pnls: list[float]) -> float:
    gp = sum(p for p in pnls if p > 0)
    gl = -sum(p for p in pnls if p < 0)
    if gl == 0:
        return 99.0 if gp > 0 else 0.0
    return min(99.0, gp / gl)


def _dd(eq: FloatArray) -> float:
    """Maximum drawdown in % of the running peak."""
    if eq.shape[0] == 0:
        return 0.0
    peak = np.maximum.accumulate(eq)
    with np.errstate(invalid="ignore", divide="ignore"):
        dd = np.where(peak > 0, (peak - eq) / peak, 1.0)
    return float(np.nanmax(dd) * 100)


def daily(book: Book) -> tuple[IntArray, FloatArray]:
    """Day-end times and equity (the last close of each UTC day)."""
    n = book.equity.shape[0]
    if n == 0:
        return np.zeros(0, dtype=np.int64), np.zeros(0)
    t = book.t0 + np.arange(n, dtype=np.int64) * book.tf_ms + book.tf_ms  # close times
    day = (t - 1) // DAY_MS
    last = np.flatnonzero(np.concatenate([day[1:] != day[:-1], [True]]))
    return (day[last] + 1) * DAY_MS, book.equity[last]


def _sharpe(eq_days: FloatArray, capital: float) -> tuple[float, float, float, float, int]:
    """(annualised Sharpe, daily Sharpe, skew, kurtosis, days)."""
    if eq_days.shape[0] < 3:
        return 0.0, 0.0, 0.0, 3.0, int(eq_days.shape[0])
    prev = np.concatenate([[capital], eq_days[:-1]])
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.where(prev > 0, eq_days / prev - 1, 0.0)
    sd = float(r.std(ddof=1))
    if sd == 0 or not math.isfinite(sd):
        return 0.0, 0.0, 0.0, 3.0, int(r.shape[0])
    m = float(r.mean())
    z = (r - m) / sd
    skew = float((z**3).mean())
    kurt = float((z**4).mean())
    return m / sd * math.sqrt(365), m / sd, skew, kurt, int(r.shape[0])


def _at(book: Book, t: int) -> float:
    """Equity at the last close before ``t`` (the capital before the first candle)."""
    i = (t - book.t0) // book.tf_ms - 1
    if i < 0:
        return book.capital
    return float(book.equity[min(int(i), book.equity.shape[0] - 1)])


def summary(book: Book, w: Window) -> dict[str, float]:
    """The figures stored for every configuration (all floats, JSON-safe)."""
    tr = book.trades
    pnls = [t.pnl for t in tr]
    wins = sum(1 for p in pnls if p > 0)
    n = len(tr)
    lo, hi = wilson(wins, n) if n else (0.0, 0.0)
    final = float(book.equity[-1]) if book.equity.shape[0] else book.capital
    net = final - book.capital
    days_t, eq_days = daily(book)
    sharpe, sr_d, skew, kurt, ndays = _sharpe(eq_days, book.capital)
    years = max((w.until - w.since) / (365 * DAY_MS), 1e-9)
    growth = final / book.capital
    cagr = (growth ** (1 / years) - 1) * 100 if growth > 0 else -100.0
    avg_win = float(np.mean([p for p in pnls if p > 0])) if wins else 0.0
    avg_loss = float(np.mean([p for p in pnls if p <= 0])) if n - wins else 0.0
    eq_split = _at(book, w.split)
    is_tr = [t for t in tr if t.entry_time < w.split]
    oos_tr = [t for t in tr if t.entry_time >= w.split]
    k_split = max(0, min(book.equity.shape[0], (w.split - book.t0) // book.tf_ms))
    out: dict[str, float] = {
        "net": net,
        "net_pct": net / book.capital * 100,
        "cagr_pct": cagr,
        "pf": _pf(pnls),
        "trades": float(n),
        "wins": float(wins),
        "win_rate": wins / n * 100 if n else 0.0,
        "wr_low": lo * 100,
        "wr_high": hi * 100,
        "expectancy": net / n if n else 0.0,
        "expectancy_r": float(np.mean([t.r_mult for t in tr])) if n else 0.0,
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "max_dd_pct": _dd(np.concatenate([[book.capital], book.equity])),
        "sharpe": sharpe,
        "sr_daily": sr_d,
        "skew": skew,
        "kurt": kurt,
        "days": float(ndays),
        "fees": sum(t.fees for t in tr),
        "funding": sum(t.funding for t in tr),
        "exposure_avg_pct": float(np.mean(book.exposure / np.maximum(book.equity, 1e-9)) * 100)
        if book.equity.shape[0]
        else 0.0,
        "positions_max": float(book.positions.max()) if book.positions.shape[0] else 0.0,
        "skipped": float(sum(book.skipped.values())),
        "ruined": 1.0 if book.ruined else 0.0,
        "is_net_pct": (eq_split / book.capital - 1) * 100,
        "oos_net_pct": (final / eq_split - 1) * 100 if eq_split > 0 else -100.0,
        "is_pf": _pf([t.pnl for t in is_tr]),
        "oos_pf": _pf([t.pnl for t in oos_tr]),
        "is_trades": float(len(is_tr)),
        "oos_trades": float(len(oos_tr)),
        "is_dd_pct": _dd(np.concatenate([[book.capital], book.equity[:k_split]])),
        "oos_dd_pct": _dd(book.equity[k_split:]) if k_split < book.equity.shape[0] else 0.0,
    }
    for side, name in ((1, "long"), (-1, "short")):
        s = [t.pnl for t in tr if t.side == side]
        out[f"{name}_n"] = float(len(s))
        out[f"{name}_net"] = sum(s)
        out[f"{name}_wr"] = sum(1 for p in s if p > 0) / len(s) * 100 if s else 0.0
    for reg in REGIMES:
        s = [t.pnl for t in tr if t.regime == reg]
        out[f"{reg}_n"] = float(len(s))
        out[f"{reg}_net"] = sum(s)
    del days_t
    return {k: (float(v) if math.isfinite(v) else 0.0) for k, v in out.items()}


# -- detail of one configuration ------------------------------------------------------------


def _month(t: int) -> str:
    return dt.datetime.fromtimestamp(t / 1000, dt.UTC).strftime("%Y-%m")


def downsample(
    times: FloatArray, values: list[FloatArray], points: int = 1500
) -> tuple[list[int], list[list[float]]]:
    n = times.shape[0]
    step = max(1, math.ceil(n / points))
    idx = np.arange(0, n, step)
    if n and idx[-1] != n - 1:
        idx = np.concatenate([idx, [n - 1]])
    return [int(t) for t in times[idx]], [[round(float(x), 4) for x in v[idx]] for v in values]


def detail(book: Book, w: Window, symbols: list[str]) -> dict[str, Any]:
    n = book.equity.shape[0]
    times = book.t0 + np.arange(n, dtype=np.int64) * book.tf_ms + book.tf_ms
    peak = np.maximum.accumulate(np.concatenate([[book.capital], book.equity]))[1:]
    dd = np.where(peak > 0, (book.equity - peak) / peak * 100, 0.0)
    util = np.where(book.equity > 0, book.margin / np.maximum(book.equity, 1e-9) * 100, 0.0)
    expo = np.where(book.equity > 0, book.exposure / np.maximum(book.equity, 1e-9) * 100, 0.0)
    t_out, (eq, ddv, pos, ut, ex) = downsample(
        times.astype(np.float64), [book.equity, dd, book.positions, util, expo]
    )
    # Months: equity change from the previous month end, plus trades closed in the month.
    months: dict[str, dict[str, float]] = {}
    day_t, day_eq = daily(book)
    prev = book.capital
    for t, e in zip(day_t, day_eq, strict=True):
        m = _month(int(t) - 1)
        row = months.setdefault(m, {"start": prev, "end": prev, "trades": 0.0, "pnl": 0.0})
        row["end"] = float(e)
        prev = float(e)
    for tr in book.trades:
        m = _month(tr.exit_time)
        if m in months:
            months[m]["trades"] += 1
            months[m]["pnl"] += tr.pnl
    by_coin: list[dict[str, Any]] = []
    for i, sym in enumerate(symbols):
        s = [t for t in book.trades if t.coin == i]
        by_coin.append(_group(sym, s))
    sides = [
        _group(name, [t for t in book.trades if t.side == side])
        for side, name in ((1, "long"), (-1, "short"))
    ]
    regimes = [_group(r, [t for t in book.trades if t.regime == r]) for r in REGIMES]
    reasons: dict[str, int] = {}
    for t in book.trades:
        reasons[t.reason] = reasons.get(t.reason, 0) + 1
    return {
        "times": t_out,
        "equity": eq,
        "drawdown": ddv,
        "positions": pos,
        "margin_pct": ut,
        "exposure_pct": ex,
        "months": [
            {
                "month": m,
                "ret_pct": (r["end"] / r["start"] - 1) * 100 if r["start"] > 0 else 0.0,
                "pnl": r["pnl"],
                "trades": int(r["trades"]),
            }
            for m, r in sorted(months.items())
        ],
        "coins": by_coin,
        "sides": sides,
        "regimes": regimes,
        "reasons": reasons,
        "skipped": book.skipped,
        "trades": [_trade(t, symbols) for t in book.trades[-2000:]],
        "trades_total": len(book.trades),
        "split": w.split,
    }


def _group(name: str, tr: list[Trade]) -> dict[str, Any]:
    pnls = [t.pnl for t in tr]
    wins = sum(1 for p in pnls if p > 0)
    lo, hi = wilson(wins, len(tr)) if tr else (0.0, 0.0)
    return {
        "name": name,
        "trades": len(tr),
        "net": sum(pnls),
        "win_rate": wins / len(tr) * 100 if tr else 0.0,
        "wr_low": lo * 100,
        "wr_high": hi * 100,
        "pf": _pf(pnls),
        "expectancy_r": float(np.mean([t.r_mult for t in tr])) if tr else 0.0,
    }


def _trade(t: Trade, symbols: list[str]) -> dict[str, Any]:
    return {
        "coin": symbols[t.coin],
        "side": "long" if t.side > 0 else "short",
        "signal_time": t.signal_time,
        "entry_time": t.entry_time,
        "exit_time": t.exit_time,
        "entry": t.entry_px,
        "exit": t.exit_px,
        "qty": t.qty,
        "notional": t.notional,
        "pnl": t.pnl,
        "fees": t.fees,
        "funding": t.funding,
        "r": t.r_mult,
        "mfe_r": t.mfe_r,
        "mae_r": t.mae_r,
        "reason": t.reason,
        "regime": t.regime,
    }
