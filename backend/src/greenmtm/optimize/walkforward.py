"""Walk-forward matrix: does *choosing* a configuration on past data work on the data after it?

The window is cut into ``runs`` rolling segments. In each, every configuration is scored on the
in-sample part (IS) and the top one trades the out-of-sample part (OOS) that follows; the OOS
parts are stitched into one equity curve that no choice ever saw. Doing that for several run
counts x OOS shares gives the matrix (StrategyQuant's "walk-forward matrix"): a stable strategy
passes in most cells, an overfit one in a lucky few.

It works on each configuration's daily equity over the whole window (``day_curve``), so a
configuration's OOS return includes positions it opened just before the segment started: as if
it had been running all along and you switched to it, not a fresh start at the boundary. The
choice itself only ever uses data before the OOS segment.
"""

from __future__ import annotations

import math
from typing import Any, Literal

import numpy as np

from greenmtm.common.series import FloatArray, IntArray
from greenmtm.optimize.portfolio import Book
from greenmtm.optimize.space import Space, neighbours

DAY_MS = 86_400_000
RUNS: tuple[int, ...] = (5, 10, 15, 20)
OOS_PCTS: tuple[int, ...] = (10, 20, 30, 40)
Fitness = Literal["sharpe", "net", "plateau"]
FITNESS: tuple[Fitness, ...] = ("sharpe", "net", "plateau")
MIN_IS_TRADES = 20
MIN_OOS_DAYS = 14
MIN_IS_DAYS = 60
#: A cell passes when the stitched OOS made money, kept at least this share of the IS pace
#: (walk-forward efficiency) and at least this share of its runs were profitable.
PASS_WFE_PCT = 50.0
PASS_RUNS_PCT = 50.0
CURVE_POINTS = 300


def n_days(since: int, until: int) -> int:
    return max(0, (until - since) // DAY_MS)


def day_curve(book: Book, since: int, days: int) -> tuple[FloatArray, IntArray]:
    """Equity at the end of each UTC day of the window and trades closed that day."""
    ends = since + (np.arange(days, dtype=np.int64) + 1) * DAY_MS
    n = book.equity.shape[0]
    if n == 0:
        return np.full(days, book.capital), np.zeros(days, dtype=np.int64)
    closes_t = book.t0 + (np.arange(n, dtype=np.int64) + 1) * book.tf_ms
    i = np.searchsorted(closes_t, ends, side="right") - 1
    eq = np.where(i >= 0, book.equity[np.clip(i, 0, n - 1)], book.capital)
    exits = np.array([t.exit_time for t in book.trades], dtype=np.int64)
    d = np.clip((exits - since) // DAY_MS, 0, max(days - 1, 0)) if exits.size else exits
    closed = np.bincount(d, minlength=days)[:days] if exits.size else np.zeros(days, np.int64)
    return eq.astype(np.float64), closed.astype(np.int64)


def windows(days: int, runs: int, oos_pct: int) -> list[tuple[int, int, int, int]]:
    """Rolling (is_from, is_to, oos_from, oos_to) day indices; [] if the segments are too short."""
    p = oos_pct / 100
    oos = int(days / (runs + (1 - p) / p))
    ins = days - runs * oos
    if oos < MIN_OOS_DAYS or ins < MIN_IS_DAYS:
        return []
    return [(k * oos, k * oos + ins, k * oos + ins, (k + 1) * oos + ins) for k in range(runs)]


class Stats:
    """Prefix sums of daily log returns and closed trades, per configuration (rows)."""

    def __init__(self, eq: FloatArray, closed: IntArray, capital: float) -> None:
        full = np.concatenate([np.full((eq.shape[0], 1), capital), eq], axis=1)
        full = np.clip(full, capital * 1e-6, None)  # a ruined account stays ruined, not -inf
        self.r = np.diff(np.log(full), axis=1)
        zero = np.zeros((eq.shape[0], 1))
        self.s1 = np.concatenate([zero, np.cumsum(self.r, axis=1)], axis=1)
        self.s2 = np.concatenate([zero, np.cumsum(self.r**2, axis=1)], axis=1)
        self.tr: FloatArray = np.concatenate([zero, np.cumsum(closed, axis=1)], axis=1).astype(
            np.float64
        )

    def log_ret(self, a: int, b: int) -> FloatArray:
        return self.s1[:, b] - self.s1[:, a]

    def trades(self, a: int, b: int) -> FloatArray:
        return self.tr[:, b] - self.tr[:, a]

    def sharpe(self, a: int, b: int) -> FloatArray:
        n = b - a
        m = self.log_ret(a, b) / n
        var = (self.s2[:, b] - self.s2[:, a]) / n - m**2
        sd = np.sqrt(np.clip(var * n / max(n - 1, 1), 0, None))
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(sd > 0, m / sd * math.sqrt(365), 0.0)


def neighbour_table(space: Space) -> IntArray:
    """Each configuration's neighbours (one step on one axis), padded with -1."""
    rows = [neighbours(space, i) for i in range(space.total)]
    width = max((len(r) for r in rows), default=0)
    out = np.full((space.total, max(width, 1)), -1, dtype=np.int64)
    for i, r in enumerate(rows):
        out[i, : len(r)] = r
    return out


def scores(
    st: Stats, a: int, b: int, fitness: Fitness, nb: IntArray | None, min_trades: int
) -> FloatArray:
    """In-sample score of every configuration (-inf when it traded too little to judge)."""
    if fitness == "net":
        s = st.log_ret(a, b)
    else:
        s = st.sharpe(a, b)
        if fitness == "plateau" and nb is not None:
            # The median of itself and its neighbours: a lone spike scores like its surroundings.
            vals = np.where(nb >= 0, s[np.clip(nb, 0, None)], np.nan)
            s = np.nanmedian(np.concatenate([s[:, None], vals], axis=1), axis=1)
    return np.where(st.trades(a, b) >= min_trades, s, -np.inf)


def cell(
    st: Stats,
    days: IntArray,
    capital: float,
    runs: int,
    oos_pct: int,
    fitness: Fitness,
    nb: IntArray | None,
    min_trades: int,
) -> dict[str, Any] | None:
    w = windows(days.shape[0], runs, oos_pct)
    if not w:
        return None
    segs: list[dict[str, Any]] = []
    oos_r: list[FloatArray] = []
    is_ann: list[float] = []
    base_log = 0.0
    trades = 0.0
    for ia, ib, oa, ob in w:
        sc = scores(st, ia, ib, fitness, nb, min_trades)
        ok = np.isfinite(sc)
        # Baseline: a typical qualifying configuration instead of the chosen one.
        base_log += float(np.median(st.log_ret(oa, ob)[ok])) if ok.any() else 0.0
        if not ok.any():
            oos_r.append(np.zeros(ob - oa))  # nothing qualified: stay flat
            segs.append(_seg(days, ia, ib, oa, ob, None, 0.0, 0.0, 0.0, 0))
            continue
        i = int(np.argmax(sc))
        r_is = float(st.log_ret(ia, ib)[i])
        is_ann.append(r_is / (ib - ia) * 365)
        r_oos = st.r[i, oa:ob]
        oos_r.append(r_oos)
        n_tr = int(st.trades(oa, ob)[i])
        trades += n_tr
        segs.append(
            _seg(
                days, ia, ib, oa, ob, i, float(st.sharpe(ia, ib)[i]), r_is, float(r_oos.sum()), n_tr
            )
        )
    r = np.concatenate(oos_r)
    total = float(r.sum())
    path = capital * np.exp(np.cumsum(r))
    peak = np.maximum.accumulate(np.concatenate([[capital], path]))
    dd = float((1 - np.concatenate([[capital], path]) / peak).max() * 100)
    oos_ann = total / r.shape[0] * 365
    is_mean = float(np.mean(is_ann)) if is_ann else 0.0
    wfe = oos_ann / is_mean * 100 if is_mean > 0 else None
    prof = float(np.mean([s["oos_net_pct"] > 0 for s in segs]) * 100)
    sd = float(r.std(ddof=1)) if r.shape[0] > 1 else 0.0
    net = (math.exp(total) - 1) * 100
    first = w[0][2]
    pick = np.unique(
        np.linspace(0, r.shape[0] - 1, min(r.shape[0], CURVE_POINTS)).round().astype(int)
    )
    return {
        "runs": runs,
        "oos_pct": oos_pct,
        "is_days": w[0][1] - w[0][0],
        "oos_days": w[0][3] - w[0][2],
        "net_pct": net,
        "cagr_pct": (math.exp(oos_ann) - 1) * 100,
        "max_dd_pct": dd,
        "sharpe": float(r.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
        "wfe_pct": wfe,
        "profitable_runs_pct": prof,
        "trades": trades,
        "base_net_pct": (math.exp(base_log) - 1) * 100,
        "passed": bool(
            net > 0 and wfe is not None and wfe >= PASS_WFE_PCT and prof >= PASS_RUNS_PCT
        ),
        "segments": segs,
        "curve_times": [int(days[first + int(k)]) for k in pick],
        "curve_equity": [round(float(path[int(k)]), 2) for k in pick],
    }


def _seg(
    days: IntArray,
    ia: int,
    ib: int,
    oa: int,
    ob: int,
    index: int | None,
    is_sharpe: float,
    is_log: float,
    oos_log: float,
    oos_trades: int,
) -> dict[str, Any]:
    start = int(days[0]) - DAY_MS
    return {
        "is_from": start + ia * DAY_MS,
        "is_to": start + ib * DAY_MS,
        "oos_from": start + oa * DAY_MS,
        "oos_to": start + ob * DAY_MS,
        "index": index,
        "is_sharpe": is_sharpe,
        "is_net_pct": (math.exp(is_log) - 1) * 100,
        "oos_net_pct": (math.exp(oos_log) - 1) * 100,
        "oos_trades": oos_trades,
    }


def matrix(
    eq: FloatArray,
    closed: IntArray,
    days: IntArray,
    capital: float,
    space: Space | None,
    fitness: Fitness = "sharpe",
    runs: tuple[int, ...] = RUNS,
    oos_pcts: tuple[int, ...] = OOS_PCTS,
    min_trades: int = MIN_IS_TRADES,
    nb_table: IntArray | None = None,
) -> dict[str, Any]:
    """Every (runs x OOS share) cell; ``eq`` / ``closed`` are configurations x days. The plateau
    fitness needs neighbours: ``nb_table`` (padded with -1) or else ``space``'s."""
    st = Stats(eq, closed, capital)
    nb = None
    if fitness == "plateau":
        nb = nb_table if nb_table is not None else neighbour_table(space) if space else None
    cells = [
        [cell(st, days, capital, n, p, fitness, nb, min_trades) for p in oos_pcts] for n in runs
    ]
    done = [c for row in cells for c in row if c is not None]
    return {
        "fitness": fitness,
        "runs": list(runs),
        "oos_pcts": list(oos_pcts),
        "min_trades": min_trades,
        "pass_wfe_pct": PASS_WFE_PCT,
        "pass_runs_pct": PASS_RUNS_PCT,
        "cells": cells,
        "passed": sum(c["passed"] for c in done),
        "tested": len(done),
    }
