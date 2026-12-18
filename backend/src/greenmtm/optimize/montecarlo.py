"""Monte Carlo tests of one configuration: how much of its result depends on the exact order and
set of its trades, and on costs.

Each trade becomes a return on the equity it was opened with (``pnl / equity at entry``), and the
trades are compounded one after another. That ignores overlap between concurrent positions, so
the paths are an approximation of the account, labelled as such. Every test is seeded, so the
same configuration on the same data gives the same figures.

Tests (StrategyQuant / Build Alpha style):

* ``shuffle``: same trades, random order. The final return is unchanged; the drawdown is not.
* ``resample``: draw the same number of trades with replacement (bootstrap).
* ``skip``: each trade missed with probability ``SKIP_P`` (fills you don't get).
* ``costs``: fees and slippage doubled, then shuffled.
* ``combined``: resample + skip + double costs: a rough worst case.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from greenmtm.common.series import FloatArray
from greenmtm.optimize.portfolio import Account, Book

SIMS = 1000
SKIP_P = 0.1
RUIN_DD_PCT = 50.0
PCTS = (5, 25, 50, 75, 95)
FAN_POINTS = 120
TESTS: tuple[tuple[str, str], ...] = (
    ("shuffle", "Shuffle trade order"),
    ("resample", "Resample trades (bootstrap)"),
    ("skip", f"Skip {SKIP_P:.0%} of trades"),
    ("costs", "Double fees and slippage"),
    ("combined", "Resample + skip + double costs"),
)


@dataclass(frozen=True, slots=True)
class TradeReturns:
    ret: FloatArray  # return on equity of each trade, in closing order
    extra_cost: FloatArray  # one more round of fees and slippage, on the same equity


def trade_returns(book: Book, account: Account) -> TradeReturns:
    trades = sorted(book.trades, key=lambda t: (t.exit_time, t.entry_time))
    if not trades:
        return TradeReturns(np.zeros(0), np.zeros(0))
    eq = book.equity
    at = np.array(
        [eq[t.entry_bar - 1] if 0 < t.entry_bar <= eq.shape[0] else book.capital for t in trades]
    )
    at = np.where(at > 0, at, book.capital)
    pnl = np.array([t.pnl for t in trades])
    extra = np.array([t.fees + 2 * t.notional * account.slippage_pct / 100 for t in trades])
    return TradeReturns(pnl / at, extra / at)


def _paths(r: FloatArray, capital: float) -> FloatArray:
    """Equity after each trade for every simulated sequence (rows), starting at ``capital``."""
    g = np.clip(1 + r, 1e-9, None)
    return capital * np.cumprod(g, axis=1)


def _max_dd_pct(paths: FloatArray, capital: float) -> FloatArray:
    full = np.concatenate([np.full((paths.shape[0], 1), capital), paths], axis=1)
    peak = np.maximum.accumulate(full, axis=1)
    return ((1 - full / peak).max(axis=1)) * 100


def _sequences(test: str, tr: TradeReturns, sims: int, rng: np.random.Generator) -> FloatArray:
    n = tr.ret.shape[0]
    r = tr.ret - tr.extra_cost if test in ("costs", "combined") else tr.ret
    if test in ("resample", "combined"):
        out = r[rng.integers(0, n, size=(sims, n))]
    elif test == "skip":
        out = np.tile(r, (sims, 1))  # order kept: only the missed trades differ
    else:
        out = rng.permuted(np.tile(r, (sims, 1)), axis=1)
    if test in ("skip", "combined"):
        out = np.where(rng.random(out.shape) < SKIP_P, 0.0, out)
    return out


def _pct(x: FloatArray) -> dict[str, float]:
    return {f"p{p}": float(np.percentile(x, p)) for p in PCTS}


def run(tr: TradeReturns, capital: float, sims: int = SIMS, seed: int = 7) -> dict[str, Any]:
    """Every test's percentiles of final return and max drawdown, loss and ruin odds, and the
    equity fan (5-95% bands by trade number) of the bootstrap."""
    n = int(tr.ret.shape[0])
    base_path = _paths(tr.ret[None, :], capital) if n else np.full((1, 1), capital)
    base = {
        "net_pct": float(base_path[0, -1] / capital - 1) * 100 if n else 0.0,
        "max_dd_pct": float(_max_dd_pct(base_path, capital)[0]) if n else 0.0,
    }
    out: dict[str, Any] = {"trades": n, "sims": sims, "seed": seed, "base": base, "tests": []}
    if n < 2:
        out["fan"] = {"x": [], "bands": {}}
        return out
    rng = np.random.default_rng(seed)
    fan: dict[str, list[float]] = {}
    xs: list[int] = []
    for key, label in TESTS:
        paths = _paths(_sequences(key, tr, sims, rng), capital)
        net = (paths[:, -1] / capital - 1) * 100
        dd = _max_dd_pct(paths, capital)
        out["tests"].append(
            {
                "key": key,
                "label": label,
                "net_pct": _pct(net),
                "max_dd_pct": _pct(dd),
                "p_loss": float((net < 0).mean() * 100),
                "p_ruin": float((dd >= RUIN_DD_PCT).mean() * 100),
            }
        )
        if key == "resample":
            pick = np.unique(np.linspace(0, n - 1, min(n, FAN_POINTS)).round().astype(int))
            xs = [int(i) + 1 for i in pick]
            fan = {
                f"p{p}": np.percentile(paths[:, pick], p, axis=0).round(2).tolist() for p in PCTS
            }
            fan["base"] = base_path[0, pick].round(2).tolist()
    out["fan"] = {"x": xs, "bands": fan}
    return out
