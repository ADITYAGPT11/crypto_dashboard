"""``/api/v1/optimize/...``: experiments, their results with robustness, one configuration in
full, and exports. The figures come from ``optimize/``; this module only shapes them."""

from __future__ import annotations

import csv
import io
import json
import math
import threading
import time
from collections import OrderedDict
from typing import Any

import numpy as np

from greenmtm.api.schemas import (
    AccountOut,
    AxisOut,
    ConfigOut,
    CountOut,
    ExperimentOut,
    GroupOut,
    McStatOut,
    McTestOut,
    MetricOut,
    MonteCarloOut,
    MonthOut,
    NeighbourOut,
    OptimizerOut,
    ResultsOut,
    SpecIn,
    SpecOut,
    TradeOut,
    WalkForwardIn,
    WalkForwardOut,
    WfCellOut,
    WfSegmentOut,
)
from greenmtm.common.series import FloatArray
from greenmtm.common.universe import RESEARCH_UNIVERSE
from greenmtm.optimize import montecarlo, robustness, walkforward
from greenmtm.optimize.backtest import Lab
from greenmtm.optimize.experiment import Spec, default_window
from greenmtm.optimize.metrics import detail
from greenmtm.optimize.portfolio import Account, AccountError
from greenmtm.optimize.robustness import expected_max_sharpe
from greenmtm.optimize.runner import OptimizerRunner, load_dataset
from greenmtm.optimize.space import (
    AXES,
    DIMENSION,
    MAX_COMBINATIONS,
    OPT_TIMEFRAMES,
    Axis,
    Space,
    SpaceError,
)
from greenmtm.optimize.store import ExperimentRow

AXIS_LABEL: dict[Axis, str] = {
    "ema": "EMA pair",
    "tf": "Timeframe",
    "angle": "Angle threshold",
    "angle_lb": "Angle lookback",
    "rr": "R:R target",
    "atr": "ATR period",
    "mult": "ATR multiplier",
    "stop": "Stop model",
}

#: (key, label, better, unit): what the page can colour, rank and show.
METRICS: tuple[tuple[str, str, str, str], ...] = (
    ("net_pct", "Net profit", "high", "%"),
    ("net", "Net profit", "high", "$"),
    ("pf", "Profit factor", "high", ""),
    ("win_rate", "Win rate", "high", "%"),
    ("max_dd_pct", "Max drawdown", "low", "%"),
    ("expectancy", "Expectancy", "high", "$"),
    ("expectancy_r", "Expectancy", "high", "R"),
    ("sharpe", "Sharpe ratio", "high", ""),
    ("trades", "Trades", "high", ""),
    ("robust", "Robustness score", "high", ""),
    ("dsr", "Deflated Sharpe", "high", "%"),
    ("is_net_pct", "In-sample net", "high", "%"),
    ("oos_net_pct", "Out-of-sample net", "high", "%"),
    ("nb_profitable_pct", "Profitable neighbours", "high", "%"),
    ("nb_median", "Median neighbour net", "high", "%"),
    ("nb_dispersion", "Neighbour dispersion", "low", "%"),
    ("nb_worst_dd", "Worst neighbour drawdown", "low", "%"),
    ("regimes_ok", "Profitable regimes", "high", "%"),
    ("cagr_pct", "CAGR", "high", "%"),
    ("exposure_avg_pct", "Average exposure", "low", "%"),
    ("fees", "Fees paid", "low", "$"),
    ("funding", "Funding", "high", "$"),
)


class NotFound(Exception):
    pass


def axes_out(space: Space) -> list[AxisOut]:
    return [
        AxisOut(id=a, dimension=DIMENSION[a], label=AXIS_LABEL[a], values=space.labels(a))
        for a in AXES
    ]


def spec_from_in(body: SpecIn, now: int) -> Spec:
    space = Space(
        ema=tuple(body.ema),
        tf=tuple(body.tf),
        angle=tuple(body.angle),
        angle_lb=tuple(body.angle_lb),
        rr=tuple(body.rr),
        atr=tuple(body.atr),
        mult=tuple(body.mult),
        stop=tuple(body.stop),
        window=body.window,
    )
    account = Account.from_json(body.account.model_dump())
    if body.since is not None and body.until is not None:
        since, until = body.since, body.until
    else:
        since, until = default_window(body.days, now)
    return Spec(
        space=space,
        account=account,
        symbols=tuple(dict.fromkeys(s.upper() for s in body.symbols)),
        since=since,
        until=until,
        is_fraction=body.is_fraction,
    )


def distinct(space: Space) -> int:
    return len({space.config(i).effective for i in range(space.total)})


def spec_out(d: dict[str, Any]) -> SpecOut:
    s = d["space"]
    return SpecOut(
        ema=[(int(p[0]), int(p[1])) for p in s["ema"]],
        tf=s["tf"],
        angle=s["angle"],
        angle_lb=s["angle_lb"],
        rr=s["rr"],
        atr=s["atr"],
        mult=s["mult"],
        stop=s["stop"],
        window=s["window"],
        account=AccountOut(**d["account"]),
        symbols=d["symbols"],
        since=d["since"],
        until=d["until"],
        is_fraction=d["is_fraction"],
        version=d["version"],
    )


def experiment_out(runner: OptimizerRunner, row: ExperimentRow) -> ExperimentOut:
    p = runner.progress.get(row.id) if row.status == "running" else None
    return ExperimentOut(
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
        spec=spec_out(row.spec),
    )


def overview(runner: OptimizerRunner, now: int) -> OptimizerOut:
    since, until = default_window(365, now)
    d = Spec(Space(), Account(), RESEARCH_UNIVERSE, since, until).to_json()
    return OptimizerOut(
        defaults=spec_out(d),
        universe=list(RESEARCH_UNIVERSE),
        timeframes=list(OPT_TIMEFRAMES),
        max_combinations=MAX_COMBINATIONS,
        workers=runner.workers,
        experiments=[experiment_out(runner, r) for r in runner.store.all()],
    )


def count(body: SpecIn) -> CountOut:
    spec = spec_from_in(body, int(time.time() * 1000))
    return CountOut(
        total=spec.space.total, distinct=distinct(spec.space), axes=axes_out(spec.space)
    )


def create(runner: OptimizerRunner, body: SpecIn) -> ExperimentOut:
    spec = spec_from_in(body, int(time.time() * 1000))
    name = body.name.strip()[:80] or default_name(spec)
    return experiment_out(runner, runner.submit(spec, name))


def default_name(spec: Spec) -> str:
    return f"EMA cross · {', '.join(spec.space.tf)} · {len(spec.symbols)} coins · {spec.space.total:,} configs"


def get_row(runner: OptimizerRunner, eid: str) -> ExperimentRow:
    row = runner.store.get(eid)
    if row is None:
        raise NotFound(f"no experiment {eid}")
    return row


# -- results ------------------------------------------------------------------------------------

_lock = threading.Lock()
_analysed: OrderedDict[tuple[str, int], tuple[dict[str, FloatArray], float, int]] = OrderedDict()
_labs: OrderedDict[tuple[str, str], Lab] = OrderedDict()


def _columns(
    runner: OptimizerRunner, row: ExperimentRow
) -> tuple[dict[str, FloatArray], float, int]:
    """Stored figures plus robustness, cached until more results arrive."""
    key = (row.id, row.done)
    with _lock:
        got = _analysed.get(key)
    if got is not None:
        return got
    spec = Spec.from_json(row.spec)
    cols = runner.store.results(row.id, row.total)
    trials = distinct(spec.space)
    luck = 0.0
    if cols:
        cols.update(robustness.analyse(spec.space, cols))
        sr = cols["sr_daily"]
        ok = np.isfinite(sr) & (cols["trades"] > 0)
        if ok.sum() > 1:
            luck = expected_max_sharpe(trials, float(np.var(sr[ok], ddof=1))) * math.sqrt(365)
    out = (cols, luck, trials)
    with _lock:
        _analysed[key] = out
        while len(_analysed) > 4:
            _analysed.popitem(last=False)
    return out


def _clean(v: FloatArray) -> list[float | None]:
    return [None if not math.isfinite(x) else round(float(x), 4) for x in v]


def _rank(col: FloatArray | None, n: int = 25) -> list[int]:
    if col is None:
        return []
    ok = np.flatnonzero(np.isfinite(col))
    order = ok[np.argsort(-col[ok], kind="stable")]
    return [int(i) for i in order[:n]]


def results(runner: OptimizerRunner, eid: str) -> ResultsOut:
    row = get_row(runner, eid)
    spec = Spec.from_json(row.spec)
    cols, luck, trials = _columns(runner, row)
    keep = {m[0] for m in METRICS} | {
        "win_rate", "wr_low", "wr_high", "long_net", "short_net", "long_n", "short_n",
        "oos_pf", "is_pf", "oos_trades", "is_trades", "bull_net", "bear_net", "range_net",
        "nb_count", "nb_mean",
    } | {f"sens_{a}" for a in AXES}  # fmt: skip
    traded = cols.get("trades")
    best = cols.get("net_pct")
    if best is not None and traded is not None:
        # Rank only configurations with enough trades (all of them if none has).
        enough = traded >= robustness.MIN_TRADES
        best = np.where(enough if enough.any() else traded > 0, best, np.nan)
    return ResultsOut(
        id=row.id,
        total=row.total,
        done=row.done,
        distinct=trials,
        axes=axes_out(spec.space),
        metrics=[MetricOut(key=k, label=lb, better=b, unit=u) for k, lb, b, u in METRICS],  # type: ignore[arg-type]
        columns={k: _clean(v) for k, v in cols.items() if k in keep},
        best=_rank(best),
        robust=_rank(cols.get("robust")),
        min_trades=robustness.MIN_TRADES,
        luck_sharpe=luck,
    )


def _lab(runner: OptimizerRunner, row: ExperimentRow, spec: Spec, tf: str) -> Lab:
    key = (row.id, tf)
    with _lock:
        lab = _labs.get(key)
    if lab is None:
        ds = load_dataset(runner.data, spec, spec.space.tf[spec.space.tf.index(tf)])  # type: ignore[arg-type]
        lab = Lab(ds, spec.account)
        with _lock:
            _labs[key] = lab
            while len(_labs) > 3:
                _labs.popitem(last=False)
    return lab


def config(runner: OptimizerRunner, eid: str, index: int) -> ConfigOut:
    row = get_row(runner, eid)
    spec = Spec.from_json(row.spec)
    if not 0 <= index < spec.space.total:
        raise NotFound(f"no configuration {index}")
    cfg = spec.space.config(index)
    lab = _lab(runner, row, spec, cfg.tf)
    book = lab.book(cfg)
    d = detail(book, spec.window, list(spec.symbols))
    cols, _, _ = _columns(runner, row)
    figures: dict[str, float | None] = {
        k: (float(v[index]) if math.isfinite(v[index]) else None) for k, v in cols.items()
    }
    if not cols:
        from greenmtm.optimize.metrics import summary

        figures = {k: float(v) for k, v in summary(book, spec.window).items()}  # type: ignore[misc]
    c = spec.space.coords(index)
    return ConfigOut(
        index=index,
        label=cfg.describe(),
        values={a: spec.space.labels(a)[c[k]] for k, a in enumerate(AXES)},
        figures=figures,
        neighbours=[NeighbourOut(**n) for n in robustness.neighbourhood(spec.space, index, cols)]
        if cols
        else [],
        times=d["times"],
        equity=d["equity"],
        drawdown=d["drawdown"],
        positions=d["positions"],
        margin_pct=d["margin_pct"],
        exposure_pct=d["exposure_pct"],
        months=[MonthOut(**m) for m in d["months"]],
        coins=[GroupOut(**g) for g in d["coins"]],
        sides=[GroupOut(**g) for g in d["sides"]],
        regimes=[GroupOut(**g) for g in d["regimes"]],
        reasons=d["reasons"],
        skipped=d["skipped"],
        trades=[TradeOut(**t) for t in d["trades"]],
        trades_total=d["trades_total"],
        split=d["split"],
    )


# -- export -------------------------------------------------------------------------------------


def export(runner: OptimizerRunner, eid: str, fmt: str) -> tuple[bytes, str, str]:
    """(body, media type, file name): every configuration's parameters and figures."""
    row = get_row(runner, eid)
    spec = Spec.from_json(row.spec)
    cols, _, _ = _columns(runner, row)
    keys = sorted(cols)
    rows: list[dict[str, Any]] = []
    for i in range(spec.space.total):
        c = spec.space.coords(i)
        r: dict[str, Any] = {"index": i}
        r.update({a: spec.space.labels(a)[c[k]] for k, a in enumerate(AXES)})
        r.update(
            {k: (round(float(cols[k][i]), 6) if math.isfinite(cols[k][i]) else None) for k in keys}
        )
        rows.append(r)
    stem = f"optimizer-{row.id}"
    if fmt == "csv":
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=["index", *AXES, *keys])
        w.writeheader()
        w.writerows(rows)
        return buf.getvalue().encode(), "text/csv", f"{stem}.csv"
    body = {
        "experiment": {
            "id": row.id,
            "name": row.name,
            "created_at": row.created_at,
            "status": row.status,
            "fingerprint": row.fingerprint,
            "total": row.total,
            "done": row.done,
        },
        "spec": row.spec,
        "results": rows,
    }
    return json.dumps(body).encode(), "application/json", f"{stem}.json"


def rerun(runner: OptimizerRunner, eid: str) -> ExperimentOut:
    """The same spec (same window, same settings) as a new experiment."""
    row = get_row(runner, eid)
    spec = Spec.from_json(row.spec)
    new = runner.submit(spec, f"{row.name} (re-run)"[:80])
    return experiment_out(runner, new)


__all__ = ["AccountError", "NotFound", "SpaceError"]


# -- walk-forward matrix + Monte Carlo ------------------------------------------------------------


def walkforward_out(runner: OptimizerRunner, eid: str) -> WalkForwardOut:
    row = get_row(runner, eid)
    job = runner.store.analysis(eid, "walkforward")
    if job is None:
        return WalkForwardOut(status="none")
    prog = runner.progress.get(f"{eid}:walkforward")
    out = WalkForwardOut(
        status=job.status,  # type: ignore[arg-type]
        message=prog.message if prog and job.status == "running" else "",
        error=job.error,
        fitness=job.params.get("fitness"),
        finished_at=job.finished_at,
    )
    res = job.result
    if job.status != "done" or res is None:
        return out
    space = Spec.from_json(row.spec).space

    def seg(sg: dict[str, Any]) -> WfSegmentOut:
        i = sg["index"]
        return WfSegmentOut(**sg, label=space.config(i).describe() if i is not None else None)

    def cell(c: dict[str, Any] | None) -> WfCellOut | None:
        if c is None:
            return None
        fields: dict[str, Any] = {**c, "segments": [seg(sg) for sg in c["segments"]]}
        return WfCellOut.model_validate(fields)

    return out.model_copy(
        update={
            "runs": res["runs"],
            "oos_pcts": res["oos_pcts"],
            "min_trades": res["min_trades"],
            "pass_wfe_pct": res["pass_wfe_pct"],
            "pass_runs_pct": res["pass_runs_pct"],
            "cells": [[cell(c) for c in r] for r in res["cells"]],
            "passed": res["passed"],
            "tested": res["tested"],
        }
    )


def start_walkforward(runner: OptimizerRunner, eid: str, body: WalkForwardIn) -> WalkForwardOut:
    row = get_row(runner, eid)
    if row.status != "done":
        raise SpaceError("run the experiment to the end first")
    runs = body.runs or list(walkforward.RUNS)
    oos = body.oos_pcts or list(walkforward.OOS_PCTS)
    if not (1 <= len(runs) <= 8 and all(2 <= n <= 40 for n in runs)):
        raise SpaceError("runs: 1 to 8 values, each 2 to 40")
    if not (1 <= len(oos) <= 8 and all(5 <= p <= 60 for p in oos)):
        raise SpaceError("out-of-sample shares: 1 to 8 values, each 5% to 60%")
    if not 1 <= body.min_trades <= 500:
        raise SpaceError("minimum in-sample trades: 1 to 500")
    runner.submit_walkforward(
        eid,
        {
            "fitness": body.fitness,
            "runs": sorted(set(runs)),
            "oos_pcts": sorted(set(oos)),
            "min_trades": body.min_trades,
        },
    )
    return walkforward_out(runner, eid)


def montecarlo_out(runner: OptimizerRunner, eid: str, index: int, sims: int) -> MonteCarloOut:
    row = get_row(runner, eid)
    spec = Spec.from_json(row.spec)
    if not 0 <= index < spec.space.total:
        raise NotFound(f"no configuration {index}")
    if not 100 <= sims <= 5000:
        raise SpaceError("simulations: 100 to 5,000")
    cfg = spec.space.config(index)
    book = _lab(runner, row, spec, cfg.tf).book(cfg)
    res = montecarlo.run(montecarlo.trade_returns(book, spec.account), spec.account.capital, sims)
    return MonteCarloOut(
        index=index,
        trades=res["trades"],
        sims=res["sims"],
        seed=res["seed"],
        skip_pct=montecarlo.SKIP_P * 100,
        ruin_dd_pct=montecarlo.RUIN_DD_PCT,
        base_net_pct=res["base"]["net_pct"],
        base_max_dd_pct=res["base"]["max_dd_pct"],
        tests=[
            McTestOut(
                key=t["key"],
                label=t["label"],
                net_pct=McStatOut(**t["net_pct"]),
                max_dd_pct=McStatOut(**t["max_dd_pct"]),
                p_loss=t["p_loss"],
                p_ruin=t["p_ruin"],
            )
            for t in res["tests"]
        ],
        fan_x=res["fan"]["x"],
        fan=res["fan"]["bands"],
    )
