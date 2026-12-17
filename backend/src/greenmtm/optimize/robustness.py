"""Robustness: is a configuration part of a stable region, or an isolated lucky cell?

For every configuration, over its **neighbours** (one step along one axis; identical tests such
as another ATR multiplier under the reference-level stop are left out):

- share of profitable neighbours, mean and median neighbour return, dispersion (standard
  deviation of the neighbourhood's returns, itself included), the worst neighbour drawdown,
- sensitivity per axis: mean absolute change of return for one step along that axis,

and on its own: in-sample vs out-of-sample (the window's split), the trend regimes it made money
in, and the **deflated Sharpe ratio** (Bailey & Lopez de Prado 2014): the probability that its
Sharpe beats the best Sharpe expected from this many trials by luck alone.

The **robustness score** (0-100) weighs these; it is a ranking aid, not a probability:

====  =========================================================================
30    share of profitable neighbours
20    out-of-sample: profitable after a profitable in-sample (half if only OOS)
15    neighbourhood stability: median neighbour return / dispersion, clipped
15    trend regimes with 5+ trades that were profitable
10    itself profitable
10    sample size: trades / 100, capped at 1
====  =========================================================================

and the total is scaled by trades / 30 below 30 trades (a handful of trades is no zone).
"""

from __future__ import annotations

import math
from statistics import NormalDist
from typing import Any

import numpy as np

from greenmtm.common.series import FloatArray
from greenmtm.optimize.space import AXES, Space

WEIGHTS = {"neighbours": 30, "oos": 20, "stability": 15, "regimes": 15, "self": 10, "sample": 10}
REGIME_MIN_TRADES = 5
SAMPLE_FULL = 100
#: Below this many trades the score shrinks in proportion (and rankings leave it out).
MIN_TRADES = 30
_N = NormalDist()
EULER = 0.5772156649015329


def _shifted(a: FloatArray, axis: int, d: int) -> FloatArray:
    """``out[i] = a[i + d]`` along ``axis``; NaN past the edge."""
    out = np.full_like(a, np.nan)
    src = [slice(None)] * a.ndim
    dst = [slice(None)] * a.ndim
    if d > 0:
        src[axis], dst[axis] = slice(d, None), slice(None, -d)
    else:
        src[axis], dst[axis] = slice(None, d), slice(-d, None)
    out[tuple(dst)] = a[tuple(src)]
    return out


def _same_test_mask(space: Space, axis: int) -> FloatArray | None:
    """True where a step along ``axis`` gives the identical test (ATR multiplier, ref stop)."""
    if AXES[axis] != "mult" or "ref" not in space.stop:
        return None
    k = AXES.index("stop")
    ref = space.stop.index("ref")
    shape = [1] * len(space.shape)
    shape[k] = space.shape[k]
    m = (np.arange(space.shape[k]) == ref).reshape(shape)
    return np.broadcast_to(m, space.shape)


def analyse(space: Space, metrics: dict[str, FloatArray]) -> dict[str, FloatArray]:
    """Per-configuration robustness columns (flat, in grid order; NaN where not run yet)."""
    shape = space.shape
    net = metrics["net_pct"].reshape(shape)
    dd = metrics["max_dd_pct"].reshape(shape)
    nb_net: list[FloatArray] = []
    nb_dd: list[FloatArray] = []
    sens: dict[str, FloatArray] = {}
    for k, axis in enumerate(AXES):
        same = _same_test_mask(space, k)
        deltas: list[FloatArray] = []
        for d in (-1, 1):
            if shape[k] <= 1:
                continue
            a = _shifted(net, k, d)
            b = _shifted(dd, k, d)
            if same is not None:
                a = np.where(same, np.nan, a)
                b = np.where(same, np.nan, b)
            nb_net.append(a)
            nb_dd.append(b)
            deltas.append(np.abs(a - net))
        if deltas:
            st = np.stack(deltas)
            cnt = np.isfinite(st).sum(axis=0)
            sens[axis] = np.where(cnt > 0, np.nansum(st, axis=0) / np.maximum(cnt, 1), np.nan)
        else:
            sens[axis] = np.full(shape, np.nan)
    if nb_net:
        nn = np.stack(nb_net)
        nd = np.stack(nb_dd)
    else:
        nn = np.full((1, *shape), np.nan)
        nd = np.full((1, *shape), np.nan)
    count = np.isfinite(nn).sum(axis=0).astype(np.float64)
    has = count > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        prof = np.where(has, (nn > 0).sum(axis=0) / np.maximum(count, 1) * 100, np.nan)
        mean = np.where(has, np.nansum(nn, axis=0) / np.maximum(count, 1), np.nan)
        med = _nanmedian(nn)
        with_self = np.concatenate([nn, net[None]], axis=0)
        cnt2 = np.isfinite(with_self).sum(axis=0)
        m2 = np.nansum(with_self, axis=0) / np.maximum(cnt2, 1)
        var = np.nansum((with_self - m2) ** 2, axis=0) / np.maximum(cnt2 - 1, 1)
        disp = np.where(cnt2 > 1, np.sqrt(var), np.nan)
        worst = np.where(has, _nanmax(nd), np.nan)

    # Own figures.
    is_net = metrics["is_net_pct"].reshape(shape)
    oos_net = metrics["oos_net_pct"].reshape(shape)
    oos = np.where((oos_net > 0) & (is_net > 0), 1.0, np.where(oos_net > 0, 0.5, 0.0))
    reg_ok = np.zeros(shape)
    reg_n = np.zeros(shape)
    for r in ("bull", "bear", "range"):
        n = metrics[f"{r}_n"].reshape(shape)
        v = metrics[f"{r}_net"].reshape(shape)
        q = n >= REGIME_MIN_TRADES
        reg_n += q
        reg_ok += q & (v > 0)
    regimes = np.where(reg_n > 0, reg_ok / np.maximum(reg_n, 1), 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        stab = np.clip(np.nan_to_num(med / np.where(disp > 0, disp, np.nan), nan=0.0), -1, 1)
    stability = (stab + 1) / 2
    trades = metrics["trades"].reshape(shape)
    sample = np.clip(trades / SAMPLE_FULL, 0, 1)
    self_ok = (net > 0).astype(np.float64)
    nprof = np.nan_to_num(prof, nan=0.0) / 100
    w = WEIGHTS
    score = (
        w["neighbours"] * nprof
        + w["oos"] * oos
        + w["stability"] * stability
        + w["regimes"] * regimes
        + w["self"] * self_ok
        + w["sample"] * sample
    )
    score = score * np.clip(trades / MIN_TRADES, 0, 1)
    score = np.where(np.isfinite(net), score, np.nan)
    out: dict[str, FloatArray] = {
        "nb_count": count,
        "nb_profitable_pct": prof,
        "nb_mean": mean,
        "nb_median": med,
        "nb_dispersion": disp,
        "nb_worst_dd": worst,
        "regimes_ok": regimes * 100,
        "robust": score,
        "dsr": deflated_sharpe(space, metrics).reshape(shape),
    }
    for axis, v in sens.items():
        out[f"sens_{axis}"] = v
    return {k: v.reshape(-1) for k, v in out.items()}


def _nanmedian(a: FloatArray) -> FloatArray:
    ok = np.isfinite(a)
    s = np.sort(np.where(ok, a, np.inf), axis=0)
    n = ok.sum(axis=0)
    lo = np.clip((n - 1) // 2, 0, a.shape[0] - 1)
    hi = np.clip(n // 2, 0, a.shape[0] - 1)
    v_lo = np.take_along_axis(s, lo[None], axis=0)[0]
    v_hi = np.take_along_axis(s, hi[None], axis=0)[0]
    return np.where(n > 0, (v_lo + v_hi) / 2, np.nan)


def _nanmax(a: FloatArray) -> FloatArray:
    return np.max(np.where(np.isfinite(a), a, -np.inf), axis=0)


def expected_max_sharpe(n_trials: int, var: float) -> float:
    """Expected maximum of ``n_trials`` Sharpe estimates with zero true Sharpe (daily units)."""
    if n_trials < 2 or var <= 0:
        return 0.0
    a = _N.inv_cdf(1 - 1 / n_trials)
    b = _N.inv_cdf(1 - 1 / (n_trials * math.e))
    return math.sqrt(var) * ((1 - EULER) * a + EULER * b)


def deflated_sharpe(space: Space, metrics: dict[str, FloatArray]) -> FloatArray:
    """Probability (0-100) that each daily Sharpe beats the luck benchmark of this many trials."""
    sr = metrics["sr_daily"]
    ok = np.isfinite(sr) & (metrics["trades"] > 0)
    trials = (
        len({space.config(int(i)).effective for i in np.flatnonzero(ok)})
        if ok.sum() < 50_000
        else int(ok.sum())
    )
    var = float(np.var(sr[ok], ddof=1)) if ok.sum() > 1 else 0.0
    sr0 = expected_max_sharpe(trials, var)
    out = np.full(sr.shape[0], np.nan)
    for i in np.flatnonzero(ok):
        out[i] = psr(float(sr[i]), sr0, float(metrics["days"][i]), float(metrics["skew"][i]),
                     float(metrics["kurt"][i]))  # fmt: skip
    return out


def psr(sr: float, sr0: float, n: float, skew: float, kurt: float) -> float:
    """Probabilistic Sharpe ratio, in percent."""
    if n < 3:
        return float("nan")
    den = 1 - skew * sr + (kurt - 1) / 4 * sr * sr
    if den <= 0:
        return float("nan")
    return _N.cdf((sr - sr0) * math.sqrt(n - 1) / math.sqrt(den)) * 100


def neighbourhood(space: Space, index: int, columns: dict[str, FloatArray]) -> list[dict[str, Any]]:
    """The neighbours of one configuration with their main figures (the page's list)."""
    from greenmtm.optimize.space import neighbours

    c = space.coords(index)
    out: list[dict[str, Any]] = []
    for j in neighbours(space, index):
        cj = space.coords(j)
        k = next(i for i in range(len(c)) if c[i] != cj[i])
        out.append(
            {
                "index": j,
                "axis": AXES[k],
                "value": space.labels(AXES[k])[cj[k]],
                **{
                    m: _f(columns[m][j])
                    for m in ("net_pct", "max_dd_pct", "pf", "trades", "robust")
                    if m in columns
                },
            }
        )
    return out


def _f(x: float) -> float | None:
    return float(x) if math.isfinite(x) else None
