"""``/api/v1/lab/...``: the Strategy Lab. Templates, the feature registry, the search-cost meter,
experiments (with a server-sent progress stream), ranked results, 2-D slices, the robustness
verdicts and one configuration in full. The figures come from ``strategy/``."""

from __future__ import annotations

import math
import threading
import time
from collections import OrderedDict
from collections.abc import Iterator
from typing import Any

import numpy as np

from greenmtm.api.schemas import (
    AccountOut,
    FeatureArgOut,
    FeatureTypeOut,
    GroupOut,
    LabConfigOut,
    LabCountOut,
    LabExperimentOut,
    LabOut,
    LabParamOut,
    LabResultsOut,
    LabRobustnessOut,
    LabRowOut,
    LabRunIn,
    LabSliceOut,
    McStatOut,
    McTestOut,
    MonthOut,
    QuestionOut,
    RobustnessOut,
    TemplateOut,
    TradeOut,
)
from greenmtm.common.series import FloatArray
from greenmtm.common.universe import RESEARCH_UNIVERSE
from greenmtm.optimize import montecarlo
from greenmtm.optimize.experiment import default_window
from greenmtm.optimize.metrics import DAY_MS, detail
from greenmtm.optimize.portfolio import Account
from greenmtm.optimize.robustness import expected_max_sharpe
from greenmtm.optimize.space import OPT_TIMEFRAMES
from greenmtm.optimize.store import ExperimentRow
from greenmtm.strategy.engine import StrategyLab
from greenmtm.strategy.experiment import Experiment, Search, load, plan
from greenmtm.strategy.features import REGISTRY
from greenmtm.strategy.runner import ROBUSTNESS, StrategyRunner
from greenmtm.strategy.spec import MAX_COMBINATIONS, PRICES, ParamSpace, SpecError, label
from greenmtm.strategy.templates import TEMPLATES

TERMINAL = ("done", "failed", "cancelled", "paused")
SORTS = ("sharpe", "net_pct", "plateau", "pf", "max_dd_pct", "oos_net_pct", "trades")
ROW_LIMIT = 500


class NotFound(Exception):
    pass


# -- overview + count ---------------------------------------------------------------------------


def _params(sp: ParamSpace) -> list[LabParamOut]:
    return [
        LabParamOut(
            name=n,
            label=sp.spec.params[n].label or n,
            values=sp.labels(n),
            numeric=all(isinstance(v, (int, float)) for v in sp.values[k]),
        )
        for k, n in enumerate(sp.names)
    ]


def experiment_out(runner: StrategyRunner, row: ExperimentRow) -> LabExperimentOut:
    p = runner.progress.get(row.id) if row.status == "running" else None
    job = runner.store.analysis(row.id, ROBUSTNESS)
    d = row.spec
    return LabExperimentOut(
        id=row.id,
        name=row.name,
        created_at=row.created_at,
        status=row.status,
        total=row.total,
        done=row.done,
        fingerprint=row.fingerprint,
        started_at=row.started_at,
        finished_at=row.finished_at,
        seconds=row.seconds,
        error=row.error,
        phase=p.phase if p else None,
        message=p.message if p else None,
        rate=p.rate if p else None,
        eta_s=p.eta_s if p else None,
        robustness=job.status if job else "none",  # type: ignore[arg-type]
        strategy=str(d["spec"].get("name", "")),
        question=str(d.get("question") or d["spec"].get("id", "")),
        method=str((d.get("search") or {}).get("method", "grid")),
        symbols=list(d["symbols"]),
        since=int(d["since"]),
        until=int(d["until"]),
        config=d,
    )


def overview(runner: StrategyRunner) -> LabOut:
    return LabOut(
        templates=[
            TemplateOut(
                id=k, name=t.name, description=t.description, spec=t.model_dump(mode="json")
            )
            for k, t in TEMPLATES.items()
        ],
        features=[
            FeatureTypeOut(
                type=t.name,
                label=t.label,
                args=[
                    FeatureArgOut(name=n, kind=a.kind, default=a.default, lo=a.lo, hi=a.hi)  # type: ignore[arg-type]
                    for n, a in t.args.items()
                ],
                outputs=list(t.outputs),
                price=t.price,
            )
            for t in REGISTRY.values()
        ],
        prices=list(PRICES),
        universe=list(RESEARCH_UNIVERSE),
        timeframes=list(OPT_TIMEFRAMES),
        defaults=AccountOut(**Account().to_json()),
        max_combinations=MAX_COMBINATIONS,
        workers=runner.workers,
        experiments=[experiment_out(runner, r) for r in runner.store.all()],
        questions=[QuestionOut(id=q, trials=n) for q, n in runner.ledger.questions()],
    )


def experiment_from_in(body: LabRunIn, now: int) -> Experiment:
    if body.since is not None and body.until is not None:
        since, until = body.since, body.until
    else:
        since, until = default_window(body.days, now)
    return Experiment(
        spec=body.spec,
        account=Account.from_json(body.account.model_dump()),
        symbols=tuple(dict.fromkeys(s.upper() for s in body.symbols)),
        since=since,
        until=until,
        is_fraction=body.is_fraction,
        search=Search(body.search.method, body.search.samples, body.search.seed),
        question=body.question.strip()[:80],
    )


def count(runner: StrategyRunner, body: LabRunIn) -> LabCountOut:
    exp = experiment_from_in(body, int(time.time() * 1000))
    sp = exp.space
    pl = plan(exp)
    led = runner.ledger.stats(exp.topic)
    to_run = len(pl.members)
    after = led.trials + to_run
    days = max((exp.until - exp.since) // DAY_MS, 2)
    var = float(np.var(led.sr_daily, ddof=1)) if led.sr_daily.shape[0] > 30 else 1.0 / days
    luck = expected_max_sharpe(after, var) * math.sqrt(365)
    distinct = (
        len({sp.effective(i) for i in sp.all_valid()}) if exp.search.method == "random" else to_run
    )
    return LabCountOut(
        total=sp.total,
        valid=pl.valid,
        distinct=distinct,
        to_run=to_run,
        params=_params(sp),
        timeframes=list(exp.timeframes()),
        ledger_trials=led.trials,
        trials_after=after,
        luck_sharpe=luck,
        question=exp.topic,
    )


def create(runner: StrategyRunner, body: LabRunIn) -> LabExperimentOut:
    exp = experiment_from_in(body, int(time.time() * 1000))
    name = body.name.strip()[:80] or f"{exp.spec.name} · {exp.search.method}"
    return experiment_out(runner, runner.submit_experiment(exp, name))


def rerun(runner: StrategyRunner, eid: str) -> LabExperimentOut:
    row = get_row(runner, eid)
    exp = Experiment.from_json(row.spec)
    return experiment_out(runner, runner.submit_experiment(exp, f"{row.name} (re-run)"))


def get_row(runner: StrategyRunner, eid: str) -> ExperimentRow:
    row = runner.store.get(eid)
    if row is None:
        raise NotFound(f"no experiment {eid}")
    return row


def events(runner: StrategyRunner, eid: str, interval: float = 0.5) -> Iterator[str]:
    """Server-sent events: the experiment as JSON on every change, until it stops running and its
    robustness suite is no longer queued or running."""
    last = ""
    idle = 0
    while True:
        row = runner.store.get(eid)
        if row is None:
            yield 'event: error\ndata: {"detail": "not found"}\n\n'
            return
        body = experiment_out(runner, row).model_dump_json(by_alias=True)
        if body != last:
            yield f"event: progress\ndata: {body}\n\n"
            last = body
            idle = 0
        else:
            idle += 1
            if idle * interval >= 15:
                yield ": keep-alive\n\n"
                idle = 0
        job = runner.store.analysis(eid, ROBUSTNESS)
        busy = job is not None and job.status in ("queued", "running")
        # A finished grid queues its robustness suite: wait for that too.
        if row.status in TERMINAL and not busy and (row.status != "done" or job is not None):
            yield f"event: done\ndata: {body}\n\n"
            return
        time.sleep(interval)


# -- results ------------------------------------------------------------------------------------

_lock = threading.Lock()
_cubes: OrderedDict[tuple[str, int], tuple[Experiment, dict[str, FloatArray]]] = OrderedDict()
_labs: OrderedDict[tuple[str, str], StrategyLab] = OrderedDict()


def _cube(runner: StrategyRunner, row: ExperimentRow) -> tuple[Experiment, dict[str, FloatArray]]:
    key = (row.id, row.done)
    with _lock:
        got = _cubes.get(key)
    if got is not None:
        return got
    exp = Experiment.from_json(row.spec)
    cols = runner.store.results(row.id, exp.space.total)
    job = runner.store.analysis(row.id, ROBUSTNESS)
    if job and job.result and "plateau_scores" in job.result:
        pl = plan(exp)
        scores = job.result["plateau_scores"]
        col = np.full(exp.space.total, np.nan)
        reps = [i for i in pl.members if i in runner.store.curve_indices(row.id)]
        for k, rep in enumerate(reps[: len(scores)]):
            v = scores[k]
            for j in pl.members[rep]:
                col[j] = np.nan if v is None else v
        cols["plateau"] = col
    with _lock:
        _cubes[key] = (exp, cols)
        while len(_cubes) > 4:
            _cubes.popitem(last=False)
    return exp, cols


def _num(x: float) -> float:
    return float(x) if math.isfinite(x) else 0.0


def results(
    runner: StrategyRunner, eid: str, sort: str = "sharpe", limit: int = 100, offset: int = 0
) -> LabResultsOut:
    if sort not in SORTS:
        raise SpecError(f"sort by one of {', '.join(SORTS)}")
    row = get_row(runner, eid)
    exp, cols = _cube(runner, row)
    sp = exp.space
    pl = plan(exp)
    key = cols.get(sort)
    reps = [i for i in pl.members if key is not None and math.isfinite(key[i])]
    low = sort == "max_dd_pct"
    reps.sort(key=lambda i: (cols[sort][i] if low else -cols[sort][i], i))
    page = reps[offset : offset + max(1, min(limit, ROW_LIMIT))]
    out: list[LabRowOut] = []
    for i in page:
        a = sp.assignment(i)
        pl_col = cols.get("plateau")
        out.append(
            LabRowOut(
                index=i,
                label=sp.describe(i),
                values=[label(v) for v in a.values()],
                copies=len(pl.members[i]),
                sharpe=_num(cols["sharpe"][i]),
                net_pct=_num(cols["net_pct"][i]),
                max_dd_pct=_num(cols["max_dd_pct"][i]),
                pf=_num(cols["pf"][i]),
                trades=_num(cols["trades"][i]),
                win_rate=_num(cols["win_rate"][i]),
                oos_net_pct=_num(cols["oos_net_pct"][i]),
                plateau=None
                if pl_col is None or not math.isfinite(pl_col[i])
                else float(pl_col[i]),
            )
        )
    return LabResultsOut(
        id=row.id,
        total=row.total,
        done=row.done,
        tests=len(reps),
        params=_params(sp),
        sort=sort,
        rows=out,
    )


def slice_out(
    runner: StrategyRunner, eid: str, x: str, y: str, metric: str, agg: str
) -> LabSliceOut:
    """``metric`` over two parameters; every other parameter reduced by ``agg``."""
    row = get_row(runner, eid)
    exp, cols = _cube(runner, row)
    sp = exp.space
    if x not in sp.names or y not in sp.names or x == y:
        raise SpecError("pick two different parameters")
    if metric not in cols:
        raise SpecError(f"no metric {metric!r}")
    if agg not in ("median", "max", "mean"):
        raise SpecError("agg: median, max or mean")
    grid = cols[metric].reshape(sp.shape)
    kx, ky = sp.names.index(x), sp.names.index(y)
    g = np.moveaxis(grid, (kx, ky), (0, 1)).reshape(sp.shape[kx], sp.shape[ky], -1)
    with np.errstate(all="ignore"):
        import warnings

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            red = {"median": np.nanmedian, "max": np.nanmax, "mean": np.nanmean}[agg](g, axis=2)
    params = {p.name: p for p in _params(sp)}
    best = None
    if np.isfinite(cols[metric]).any():
        v = np.where(np.isfinite(cols[metric]), cols[metric], -np.inf)
        best = int(
            np.argmin(np.where(np.isfinite(cols[metric]), cols[metric], np.inf))
            if metric == "max_dd_pct"
            else np.argmax(v)
        )
    return LabSliceOut(
        x=params[x],
        y=params[y],
        metric=metric,
        agg=agg,  # type: ignore[arg-type]
        cells=[[None if not math.isfinite(float(c)) else float(c) for c in r] for r in red],
        best_index=best,
    )


def robustness_out(runner: StrategyRunner, eid: str) -> LabRobustnessOut:
    row = get_row(runner, eid)
    job = runner.store.analysis(eid, ROBUSTNESS)
    if job is None:
        return LabRobustnessOut(status="none")
    if job.status != "done" or job.result is None:
        return LabRobustnessOut(status=job.status, error=job.error)  # type: ignore[arg-type]
    exp = Experiment.from_json(row.spec)
    r = dict(job.result)
    r.pop("plateau_scores", None)
    r["best_label"] = exp.space.describe(int(r["best_index"]))
    r["plateau_label"] = exp.space.describe(int(r["plateau_index"]))
    if r.get("stress"):
        r["stress"] = {k: r["stress"][k] for k in ("net_pct", "sharpe", "max_dd_pct", "trades")}
    return LabRobustnessOut(status="done", result=RobustnessOut.model_validate(r))


def _lab(runner: StrategyRunner, row: ExperimentRow, exp: Experiment, tf: str) -> StrategyLab:
    key = (row.id, tf)
    with _lock:
        lab = _labs.get(key)
    if lab is None:
        lab = StrategyLab(load(runner.data, exp, tf), exp.account, exp.space)  # type: ignore[arg-type]
        with _lock:
            _labs[key] = lab
            while len(_labs) > 3:
                _labs.popitem(last=False)
    return lab


def config(runner: StrategyRunner, eid: str, index: int) -> LabConfigOut:
    row = get_row(runner, eid)
    exp, cols = _cube(runner, row)
    sp = exp.space
    if not 0 <= index < sp.total or not sp.valid(index):
        raise NotFound(f"no configuration {index}")
    lab = _lab(runner, row, exp, sp.timeframe(index))
    book = lab.book(index)
    d = detail(book, exp.window, list(exp.symbols))
    mc = montecarlo.run(montecarlo.trade_returns(book, exp.account), exp.account.capital, 1000)
    figures: dict[str, float | None] = {
        k: (float(v[index]) if math.isfinite(v[index]) else None) for k, v in cols.items()
    }
    return LabConfigOut(
        index=index,
        label=sp.describe(index),
        values={n: label(v) for n, v in sp.assignment(index).items()},
        figures=figures,
        stressed=lab.stressed(index),
        times=d["times"],
        equity=d["equity"],
        drawdown=d["drawdown"],
        months=[MonthOut(**m) for m in d["months"]],
        coins=[GroupOut(**g) for g in d["coins"]],
        sides=[GroupOut(**g) for g in d["sides"]],
        regimes=[GroupOut(**g) for g in d["regimes"]],
        reasons=d["reasons"],
        skipped=d["skipped"],
        trades=[TradeOut(**t) for t in d["trades"][-300:]],
        trades_total=d["trades_total"],
        split=d["split"],
        monte_carlo=[
            McTestOut(
                key=t["key"],
                label=t["label"],
                net_pct=McStatOut(**t["net_pct"]),
                max_dd_pct=McStatOut(**t["max_dd_pct"]),
                p_loss=t["p_loss"],
                p_ruin=t["p_ruin"],
            )
            for t in mc["tests"]
        ],
    )


def export(runner: StrategyRunner, eid: str) -> dict[str, Any]:
    row = get_row(runner, eid)
    exp, cols = _cube(runner, row)
    sp = exp.space
    rows: list[dict[str, Any]] = []
    for i in plan(exp).members:
        r: dict[str, Any] = {"index": i, **{n: label(v) for n, v in sp.assignment(i).items()}}
        r.update(
            {k: (round(float(c[i]), 6) if math.isfinite(c[i]) else None) for k, c in cols.items()}
        )
        rows.append(r)
    job = runner.store.analysis(eid, ROBUSTNESS)
    return {"experiment": row.spec, "rows": rows, "robustness": job.result if job else None}
