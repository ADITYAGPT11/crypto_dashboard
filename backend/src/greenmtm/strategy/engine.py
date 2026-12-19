"""Runs configurations of a strategy spec on one dataset through the shared account.

Per market and side: one feature book (arrays cached by feature key), one evaluator per feature
set (conditions cached), setups cached per signal key (configurations differing only in exits
share them) and exits cached per (setup, exit settings). The account is ``optimize.portfolio``,
the same one the EMA-cross optimizer uses, so sizing, limits, fees, slippage and funding are
identical by construction.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

import numpy as np

from greenmtm.analysis.ema_cross import Exit
from greenmtm.common.series import FloatArray, IntArray
from greenmtm.optimize import walkforward
from greenmtm.optimize.backtest import Dataset
from greenmtm.optimize.data import OPT_TF_MS
from greenmtm.optimize.metrics import summary
from greenmtm.optimize.portfolio import Account, Book, Candidate, simulate
from greenmtm.strategy.exits import risk_unit, walk
from greenmtm.strategy.features import FeatureBook
from greenmtm.strategy.rules import Evaluator, Setup
from greenmtm.strategy.spec import ParamSpace, SpecError, StrategySpec, canonical

SIDES = {"both": (1, -1), "long": (1,), "short": (-1,)}


@dataclass(frozen=True, slots=True)
class Compiled:
    """One configuration, resolved once: its spec and the keys its caches use."""

    spec: StrategySpec
    signal: str
    #: The exit settings and the features exits read (the ATR, and exit_when's features).
    exits: str
    features: str


class StrategyLab:
    def __init__(self, data: Dataset, account: Account, space: ParamSpace) -> None:
        self.data = data
        self.account = account
        self.space = space
        self.books = [
            {1: FeatureBook(m.s, data.tf, 1), -1: FeatureBook(m.s, data.tf, -1)}
            for m in data.markets
        ]
        self._evals: dict[tuple[int, int, str], Evaluator] = {}
        self._setups: dict[tuple[int, int, str], list[Setup]] = {}
        self._exits: dict[tuple[Any, ...], Exit] = {}
        self._compiled: dict[int, Compiled] = {}

    def compiled(self, index: int) -> Compiled:
        got = self._compiled.get(index)
        if got is None:
            sp = self.space
            r = sp.resolved(index)
            if len(self._compiled) > 8192:
                self._compiled.clear()
            got = self._compiled[index] = Compiled(
                r,
                sp.signal_key(index),
                canonical(
                    [
                        r.exits.model_dump(mode="json"),
                        r.features[r.exits.stop.atr].model_dump(mode="json"),
                        r.model_dump(mode="json", include={"features"})
                        if r.exits.exit_when is not None
                        else None,
                    ]
                ),
                canonical(r.model_dump(mode="json", include={"features"})),
            )
        return got

    def evaluator(self, ci: int, side: int, r: StrategySpec, fk: str) -> Evaluator:
        k = (ci, side, fk)
        ev = self._evals.get(k)
        if ev is None:
            if len(self._evals) > 256:
                self._evals.clear()
            ev = self._evals[k] = Evaluator(self.books[ci][side], r.features)
        return ev

    def candidates(self, index: int) -> list[Candidate]:
        c = self.compiled(index)
        r = c.spec
        if r.timeframe != self.data.tf:
            raise SpecError(
                f"configuration {index} is on {r.timeframe}, the data on {self.data.tf}"
            )
        sig = c.signal
        ex = r.exits
        kind = ex.stop.kind
        mult = float(ex.stop.mult)
        rr = None if ex.target_r is None else float(ex.target_r)
        tb = None if ex.time_bars is None else int(ex.time_bars)
        exit_key = c.exits
        out: list[Candidate] = []
        for ci, m in enumerate(self.data.markets):
            if m.start >= len(m.s):
                continue
            for side in SIDES[r.sides]:
                ev = self.evaluator(ci, side, r, c.features)
                sk = (ci, side, sig)
                sts = self._setups.get(sk)
                if sts is None:
                    if len(self._setups) > 4096:
                        self._setups.clear()
                    sts = self._setups[sk] = ev.setups(r.entry)
                atr = ev.series(ex.stop.atr)
                view = m.views[side]
                mask = ev.full(ex.exit_when) if ex.exit_when is not None else None
                for st in sts:
                    if st.signal_bar < m.start:
                        continue
                    a = float(atr[st.signal_bar])
                    if not np.isfinite(a) or a <= 0:
                        continue
                    entry = float(view.open[st.entry_bar])
                    risk = risk_unit(entry, st.level, a, kind, mult)
                    key = (ci, side, st.entry_bar, st.level, risk, exit_key)

                    def resolve(
                        key: tuple[Any, ...] = key,
                        st: Setup = st,
                        side: int = side,
                        risk: float = risk,
                        atr: FloatArray = atr,
                        mask: Any = mask,
                        ci: int = ci,
                    ) -> Exit:
                        got = self._exits.get(key)
                        if got is None:
                            v = self.data.markets[ci].views[side]
                            e = walk(
                                v,
                                atr,
                                st.entry_bar,
                                st.level,
                                risk,
                                kind,
                                mult,
                                rr,
                                ex.invalidation,
                                mask,
                                tb,
                            )
                            got = Exit(e.bar, side * e.price, e.reason, e.mfe_r, e.mae_r)
                            if len(self._exits) > 500_000:
                                self._exits.clear()
                            self._exits[key] = got
                        return got

                    out.append(
                        Candidate(
                            time=int(m.s.open_time[st.entry_bar]),
                            coin=ci,
                            side=side,
                            entry_bar=st.entry_bar,
                            signal_time=int(m.s.open_time[st.signal_bar]),
                            r=risk,
                            resolve=resolve,
                            regime=m.regimes[st.signal_bar],
                        )
                    )
        return out

    def book(self, index: int, account: Account | None = None) -> Book:
        d = self.data
        return simulate(
            d.coins,
            self.candidates(index),
            account or self.account,
            d.t0,
            d.n_grid,
            OPT_TF_MS[d.tf],
        )

    def run(self, index: int) -> dict[str, float]:
        return summary(self.book(index), self.data.window)

    def run_with_curve(
        self, index: int, days: int
    ) -> tuple[dict[str, float], FloatArray, IntArray]:
        b = self.book(index)
        eq, closed = walkforward.day_curve(b, self.data.window.since, days)
        return summary(b, self.data.window), eq, closed

    def stressed(self, index: int, x: float = 2.0) -> dict[str, float]:
        """The same configuration with fees and slippage multiplied by ``x``."""
        a = self.account
        worse = replace(
            a, fee_pct=min(a.fee_pct * x, 0.99), slippage_pct=min(a.slippage_pct * x, 0.99)
        )
        return summary(self.book(index, worse), self.data.window)
