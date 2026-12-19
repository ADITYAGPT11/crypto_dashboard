"""The robustness layer: tests that read the results cube of any strategy, never its rule.

The cube is each distinct configuration's daily equity over the window plus its figures. On it:

- **Deflated Sharpe** (Bailey & Lopez de Prado 2014): the best Sharpe against the best expected
  from N skill-less tries, for N = this run, the ledger (every try on the question) and an
  effective N (correlated tries collapsed: N_eff = rho + (1 - rho) M, rho the mean correlation).
- **PBO via CSCV** (Bailey, Borwein, Lopez de Prado & Zhu): split the days into S blocks; for every
  half of them, pick the in-sample best and see where it ranks on the other half. PBO is how often
  it lands in the bottom half.
- **Hansen's SPA** (consistent p-value, stationary bootstrap): does *any* configuration beat a
  benchmark (cash, an equal-weight buy-and-hold of the coins) once the search is accounted for?
- **Walk-forward** (``optimize.walkforward``): choose on each in-sample part, trade the next.
- **Plateau**: the best configuration's neighbours (one step on one parameter); a spike that its
  neighbours don't share, or a best on the edge of the grid, is flagged.
- **Cost stress** (run by the caller): the best configuration with fees and slippage doubled.

Every figure is an observation on this data with its sample size; none is a probability of
future profit. The verdict lines say so in plain words.
"""

from __future__ import annotations

import itertools
import math
from typing import Any

import numpy as np

from greenmtm.common.series import FloatArray, IntArray
from greenmtm.optimize import walkforward
from greenmtm.optimize.robustness import MIN_TRADES, expected_max_sharpe, psr
from greenmtm.strategy.spec import ParamSpace

SQRT365 = math.sqrt(365)
PBO_BLOCKS = 16
PBO_MIN_BLOCK_DAYS = 10
SPA_REPS = 1000
SPA_BLOCK = 10
CORR_SAMPLE = 400
SEED = 11


def daily_returns(eq: FloatArray, capital: float) -> FloatArray:
    full = np.concatenate([np.full((eq.shape[0], 1), capital), eq], axis=1)
    full = np.clip(full, capital * 1e-6, None)
    return full[:, 1:] / full[:, :-1] - 1


# -- deflated Sharpe ---------------------------------------------------------------------------


def effective_trials(r: FloatArray, rng: np.random.Generator) -> tuple[float, float]:
    """(mean pairwise correlation, effective number of independent trials)."""
    m = r.shape[0]
    if m < 2:
        return 1.0, float(m)
    keep = np.flatnonzero(r.std(axis=1) > 0)
    if keep.shape[0] < 2:
        return 1.0, 1.0
    if keep.shape[0] > CORR_SAMPLE:
        keep = np.sort(rng.choice(keep, CORR_SAMPLE, replace=False))
    c: FloatArray = np.asarray(np.corrcoef(r[keep]), dtype=np.float64)
    k = int(c.shape[0])
    rho = float((c.sum() - k) / (k * (k - 1)))
    rho = min(max(rho, 0.0), 1.0)
    return rho, max(1.0, rho + (1 - rho) * m)


def deflated(best: dict[str, float], var: float, trials: dict[str, float]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for name, n in trials.items():
        sr0 = expected_max_sharpe(max(2, round(n)), var) if n >= 2 else 0.0
        p = psr(best["sr_daily"], sr0, best["days"], best["skew"], best["kurt"])
        out.append(
            {
                "basis": name,
                "trials": n,
                "sr0": sr0 * SQRT365,
                "dsr": None if math.isnan(p) else p,
            }
        )
    return out


# -- PBO / CSCV -------------------------------------------------------------------------------


def pbo(r: FloatArray, blocks: int = PBO_BLOCKS) -> dict[str, Any] | None:
    """``r``: configurations x days. None when there are too few days or configurations."""
    keep = np.flatnonzero(r.std(axis=1) > 0)
    d = r.shape[1]
    s = blocks
    while s >= 4 and d // s < PBO_MIN_BLOCK_DAYS:
        s -= 2
    if keep.shape[0] < 2 or s < 4:
        return None
    x = r[keep]
    edges = np.linspace(0, d, s + 1).round().astype(int)
    s1 = np.stack([x[:, a:b].sum(axis=1) for a, b in itertools.pairwise(edges)])  # S x N
    s2 = np.stack([(x[:, a:b] ** 2).sum(axis=1) for a, b in itertools.pairwise(edges)])
    ln = np.diff(edges).astype(np.float64)
    combos = np.array(list(itertools.combinations(range(s), s // 2)), dtype=np.int64)
    mask = np.zeros((combos.shape[0], s))
    np.put_along_axis(mask, combos, 1.0, axis=1)
    logits: list[FloatArray] = []
    oos_best: list[FloatArray] = []
    n = x.shape[0]
    for a in range(0, mask.shape[0], 1024):
        m = mask[a : a + 1024]
        is_sr = _sharpe(m @ s1, m @ s2, m @ ln)
        oos_sr = _sharpe((1 - m) @ s1, (1 - m) @ s2, (1 - m) @ ln)
        pick = np.argmax(is_sr, axis=1)
        chosen = oos_sr[np.arange(m.shape[0]), pick]
        rank = (oos_sr < chosen[:, None]).sum(axis=1) + 1  # 1 = worst
        w = rank / (n + 1)
        logits.append(np.log(w / (1 - w)))
        oos_best.append(chosen)
    lg = np.concatenate(logits)
    ob = np.concatenate(oos_best)
    return {
        "pbo": float((lg <= 0).mean()),
        "blocks": s,
        "combinations": int(lg.shape[0]),
        "configs": int(n),
        "median_rank_pct": float(np.median(1 / (1 + np.exp(-lg))) * 100),
        "oos_loss_pct": float((ob < 0).mean() * 100),
    }


def _sharpe(s1: FloatArray, s2: FloatArray, n: FloatArray) -> FloatArray:
    nn = n[:, None]
    mean = s1 / nn
    var = (s2 - s1 * s1 / nn) / np.maximum(nn - 1, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.where(var > 0, mean / np.sqrt(np.maximum(var, 0)), 0.0)
    return out


# -- Hansen SPA ---------------------------------------------------------------------------------


def stationary_indices(d: int, reps: int, block: int, rng: np.random.Generator) -> IntArray:
    """Politis & Romano stationary bootstrap: ``reps`` x ``d`` day indices."""
    p = 1 / block
    idx = np.empty((reps, d), dtype=np.int64)
    idx[:, 0] = rng.integers(0, d, reps)
    jump = rng.random((reps, d)) < p
    fresh = rng.integers(0, d, (reps, d))
    for t in range(1, d):
        idx[:, t] = np.where(jump[:, t], fresh[:, t], (idx[:, t - 1] + 1) % d)
    return idx


def spa(
    r: FloatArray, bench: FloatArray, rng: np.random.Generator, reps: int = SPA_REPS
) -> dict[str, Any] | None:
    """Hansen (2005) consistent SPA p-value: H0 = no configuration beats ``bench``."""
    d = r.shape[1]
    if d < 30 or r.shape[0] == 0:
        return None
    diff = r - bench[None, :]
    keep = np.flatnonzero(diff.std(axis=1) > 0)
    if keep.shape[0] == 0:
        return None
    diff = diff[keep]
    mean = diff.mean(axis=1)
    idx = stationary_indices(d, reps, SPA_BLOCK, rng)
    counts = np.zeros((reps, d))
    for b in range(reps):
        counts[b] = np.bincount(idx[b], minlength=d)
    boot = counts @ diff.T / d  # reps x K
    omega = np.sqrt(d) * boot.std(axis=0, ddof=1)
    ok = omega > 0
    if not ok.any():
        return None
    mean, boot, omega = mean[ok], boot[:, ok], omega[ok]
    t_obs = max(0.0, float(np.max(np.sqrt(d) * mean / omega)))
    thr = -np.sqrt(omega**2 / d * 2 * math.log(math.log(d)))
    g = np.where(mean >= thr, mean, 0.0)
    t_star = np.maximum(0.0, np.max(np.sqrt(d) * (boot - g[None, :]) / omega[None, :], axis=1))
    best = int(np.argmax(mean / omega))
    return {
        "p_value": float((t_star > t_obs).mean()),
        "statistic": t_obs,
        "configs": int(mean.shape[0]),
        "reps": reps,
        "best_excess_ann_pct": float(mean[best] * 365 * 100),
        "beating": int((mean > 0).sum()),
    }


def basket_returns(closes: list[FloatArray]) -> FloatArray:
    """Equal-weight buy-and-hold of the coins, rebalanced daily: the mean coin's daily return."""
    if not closes:
        return np.zeros(0)
    rs = []
    for c in closes:
        with np.errstate(invalid="ignore", divide="ignore"):
            prev = np.concatenate([[np.nan], c[:-1]])
            rs.append(c / prev - 1)
    m = np.stack(rs)
    ok = np.isfinite(m)
    n = ok.sum(axis=0)
    out = np.where(ok, m, 0.0).sum(axis=0) / np.maximum(n, 1)
    return np.where(n > 0, out, 0.0)


# -- plateau ------------------------------------------------------------------------------------


def neighbour_rows(space: ParamSpace, reps: list[int], rep_of: dict[int, int]) -> IntArray:
    """Each representative's neighbours, as rows of the reps list, padded with -1."""
    row = {rep: k for k, rep in enumerate(reps)}
    lists: list[list[int]] = []
    for rep in reps:
        nbs = space.neighbours(rep, effective=lambda j: str(rep_of.get(j, -1 - j)))
        lists.append(sorted({row[rep_of[j]] for j in nbs if j in rep_of and rep_of[j] in row}))
    width = max((len(x) for x in lists), default=1)
    out = np.full((len(reps), max(width, 1)), -1, dtype=np.int64)
    for k, x in enumerate(lists):
        out[k, : len(x)] = x
    return out


def plateau(
    space: ParamSpace, reps: list[int], sharpe: FloatArray, nb: IntArray, best_row: int
) -> dict[str, Any]:
    vals = np.where(nb >= 0, sharpe[np.clip(nb, 0, None)], np.nan)
    with np.errstate(all="ignore"):
        score = np.nanmedian(np.concatenate([sharpe[:, None], vals], axis=1), axis=1)
        nb_med = np.nanmedian(vals, axis=1) if vals.shape[1] else np.full(len(reps), np.nan)
    plat_row = int(np.nanargmax(np.where(np.isfinite(score), score, -np.inf)))
    c = space.coords(reps[best_row])
    edges: list[str] = []
    for k, (name, size) in enumerate(zip(space.names, space.shape, strict=True)):
        vals_k = space.values[k]
        numeric = all(isinstance(v, (int, float)) for v in vals_k)
        if size >= 3 and numeric and c[k] in (0, size - 1):
            edges.append(name)
    nbm = nb_med[best_row]
    return {
        "best_row": best_row,
        "plateau_row": plat_row,
        "best_sharpe": float(sharpe[best_row]),
        "best_neighbour_median": None if not np.isfinite(nbm) else float(nbm),
        "plateau_sharpe": float(score[plat_row]),
        "neighbours": int((nb[best_row] >= 0).sum()),
        "edges": edges,
        "scores": score,
    }


# -- the suite ----------------------------------------------------------------------------------


def pick_best(metrics: list[dict[str, float]]) -> int:
    """The highest Sharpe among configurations with enough trades to judge (else any)."""
    trades = np.array([x["trades"] for x in metrics])
    sharpe = np.array([x["sharpe"] for x in metrics])
    pool = np.flatnonzero(trades >= MIN_TRADES)
    if pool.shape[0] == 0:
        pool = np.flatnonzero(trades > 0) if (trades > 0).any() else np.arange(len(metrics))
    return int(pool[np.argmax(sharpe[pool])])


def suite(
    space: ParamSpace,
    reps: list[int],
    rep_of: dict[int, int],
    metrics: list[dict[str, float]],
    eq: FloatArray,
    closed: IntArray,
    days: IntArray,
    capital: float,
    ledger_trials: int,
    ledger_sr: FloatArray,
    basket: FloatArray | None,
    stress: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Every test on the cube; ``metrics[k]`` / ``eq[k]`` belong to ``reps[k]``."""
    rng = np.random.default_rng(SEED)
    r = daily_returns(eq, capital)
    trades = np.array([x["trades"] for x in metrics])
    sharpe = np.array([x["sharpe"] for x in metrics])
    sr_d = np.array([x["sr_daily"] for x in metrics])
    traded = trades > 0
    best_row = pick_best(metrics)
    best = metrics[best_row]
    # The spread of Sharpe across tries: over every try on the question when the ledger has more.
    pool = ledger_sr if ledger_sr.shape[0] > traded.sum() else sr_d[traded]
    var = float(np.var(pool, ddof=1)) if pool.shape[0] > 1 else 0.0
    rho, n_eff = effective_trials(r[traded] if traded.any() else r, rng)
    run_trials = int(traded.sum())
    trials = {
        "this run": float(run_trials),
        "ledger": float(max(ledger_trials, run_trials)),
        "effective": n_eff,
    }
    dsr = deflated(best, var, trials)

    nb = neighbour_rows(space, reps, rep_of)
    pl = plateau(space, reps, sharpe, nb, best_row)
    scores = pl.pop("scores")

    p = pbo(r[traded]) if traded.sum() >= 2 else None
    spa_cash = spa(r[traded], np.zeros(r.shape[1]), rng) if traded.any() else None
    spa_basket = (
        spa(r[traded], basket, rng)
        if basket is not None and basket.shape[0] == r.shape[1] and traded.any()
        else None
    )
    wf = walkforward.matrix(eq, closed, days, capital, None, "sharpe")
    wf.pop("cells", None)

    out: dict[str, Any] = {
        "best_index": reps[best_row],
        "plateau_index": reps[pl["plateau_row"]],
        "best": {
            k: best[k]
            for k in (
                "sharpe",
                "net_pct",
                "max_dd_pct",
                "trades",
                "is_net_pct",
                "oos_net_pct",
                "pf",
                "win_rate",
            )
        },
        "trials": {
            "run": run_trials,
            "ledger": max(ledger_trials, run_trials),
            "effective": n_eff,
            "mean_correlation": rho,
            "sharpe_variance": var,
        },
        "dsr": dsr,
        "pbo": p,
        "spa_cash": spa_cash,
        "spa_basket": spa_basket,
        "walkforward": {
            k: wf[k] for k in ("passed", "tested", "fitness", "pass_wfe_pct", "pass_runs_pct")
        },
        "plateau": {k: v for k, v in pl.items() if k not in ("best_row", "plateau_row")},
        "stress": stress,
        "plateau_scores": [None if not np.isfinite(x) else float(x) for x in scores],
    }
    out["verdicts"] = verdicts(out, best)
    out["edge"] = all(
        v["status"] == "pass" for v in out["verdicts"] if v["key"] in ("luck", "pbo", "spa", "wf")
    )
    return out


def _f(x: float, d: int = 2) -> str:
    return f"{x:,.{d}f}"


def verdicts(o: dict[str, Any], best: dict[str, float]) -> list[dict[str, str]]:
    v: list[dict[str, str]] = []
    led = next(x for x in o["dsr"] if x["basis"] == "ledger")
    n = int(o["trials"]["ledger"])
    sr = best["sharpe"]
    if led["dsr"] is None or n < 2:
        v.append(
            _line("luck", "info", "Luck line", "Too few tries with trades to set a luck line.")
        )
    else:
        above = sr > led["sr0"]
        status = "pass" if led["dsr"] >= 95 else "warn" if above else "fail"
        where = "above" if above else "below"
        v.append(
            _line(
                "luck",
                status,
                "Luck line",
                f"Best Sharpe {_f(sr)}. Across {n:,} tries on this question, the best result from "
                f"luck alone would typically be {_f(led['sr0'])}, so this result is {where} the "
                f"luck line (deflated Sharpe {led['dsr']:.0f}%). "
                + ("" if status == "pass" else "No evidence of an edge."),
            )
        )
    p = o["pbo"]
    if p is None:
        v.append(_line("pbo", "info", "Overfitting (PBO)", "Too few days or configurations."))
    else:
        status = "pass" if p["pbo"] < 0.2 else "warn" if p["pbo"] < 0.5 else "fail"
        v.append(
            _line(
                "pbo",
                status,
                "Overfitting (PBO)",
                f"PBO {p['pbo']:.2f}: in {p['pbo'] * 100:.0f}% of {p['combinations']:,} splits of "
                f"the days, the in-sample winner landed in the bottom half out of sample "
                f"(its out-of-sample Sharpe was negative in {p['oos_loss_pct']:.0f}%).",
            )
        )
    sc, sb = o["spa_cash"], o["spa_basket"]
    if sc is None:
        v.append(_line("spa", "info", "Beats cash / buy-and-hold?", "Not enough data."))
    else:
        ok_c = sc["p_value"] < 0.05
        ok_b = sb is not None and sb["p_value"] < 0.05
        status = "pass" if ok_c and (sb is None or ok_b) else "fail"
        txt = f"Against cash: p = {sc['p_value']:.2f} ({'yes' if ok_c else 'no'})"
        if sb is not None:
            txt += f"; against buy-and-hold of the coins: p = {sb['p_value']:.2f} ({'yes' if ok_b else 'no'})"
        v.append(
            _line(
                "spa",
                status,
                "Beats cash / buy-and-hold?",
                "Does any configuration beat the benchmark once the whole search is counted "
                f"(Hansen SPA)? {txt}.",
            )
        )
    wf = o["walkforward"]
    if not wf["tested"]:
        v.append(_line("wf", "info", "Walk-forward", "The window is too short for walk-forward."))
    else:
        share = wf["passed"] / wf["tested"]
        status = "pass" if share >= 0.5 else "warn" if wf["passed"] else "fail"
        v.append(
            _line(
                "wf",
                status,
                "Walk-forward",
                f"Re-optimising on past data picked a configuration that held up out of sample in "
                f"{wf['passed']} of {wf['tested']} walk-forward settings.",
            )
        )
    pl = o["plateau"]
    notes: list[str] = []
    nbm = pl["best_neighbour_median"]
    spike = nbm is not None and (nbm <= 0 < pl["best_sharpe"] or pl["best_sharpe"] - nbm > 0.5)
    if nbm is not None:
        notes.append(f"its {pl['neighbours']} neighbours have a median Sharpe of {_f(nbm)}")
    if pl["edges"]:
        notes.append(f"it sits on the edge of the grid on {', '.join(pl['edges'])}: widen it")
    v.append(
        _line(
            "plateau",
            "warn" if spike or pl["edges"] else "pass",
            "Plateau or spike?",
            f"Best Sharpe {_f(pl['best_sharpe'])}; "
            + ("; ".join(notes) if notes else "no neighbours to compare")
            + (". A spike its neighbours don't share is usually luck." if spike else "."),
        )
    )
    st = o["stress"]
    if st is not None:
        ok = st["net_pct"] > 0 and st["sharpe"] > 0
        v.append(
            _line(
                "costs",
                "pass" if ok else "fail",
                "Double costs",
                f"With fees and slippage doubled the best configuration makes {_f(st['net_pct'], 1)}% "
                f"(Sharpe {_f(st['sharpe'])}).",
            )
        )
    tr = int(best["trades"])
    v.append(
        _line(
            "sample",
            "pass" if tr >= 100 else "warn" if tr >= MIN_TRADES else "fail",
            "Sample size",
            f"The best configuration traded {tr:,} times; in sample {best['is_net_pct']:.1f}%, out "
            f"of sample {best['oos_net_pct']:.1f}%.",
        )
    )
    v.append(
        _line(
            "survivorship",
            "info",
            "Survivor-only coins",
            "The coins were picked today, so delisted coins are missing; for single-coin timing "
            "rules the damage is usually small, for rotation it can be decisive.",
        )
    )
    return v


def _line(key: str, status: str, title: str, text: str) -> dict[str, str]:
    return {"key": key, "status": status, "title": title, "text": text.strip()}
