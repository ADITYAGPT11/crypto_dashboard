"""Backtest configurations on a fixed data set, with every indicator computed once.

``Dataset`` holds one experiment's candles and funding per timeframe; ``Lab`` keeps the caches
(EMAs, ATR, angles, crosses, exits) and runs one configuration at a time through the rule
(``analysis/ema_cross``) and the account (``portfolio``). The runner gives each worker process
whole indicator groups (timeframe x EMA pair x ATR period), so the caches are hit hard.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from greenmtm.analysis import ema_cross as rule
from greenmtm.analysis.indicators import atr as atr_of
from greenmtm.analysis.indicators import ema as ema_of
from greenmtm.common.series import FloatArray, Series
from greenmtm.optimize.data import OPT_TF_MS, Funding
from greenmtm.optimize.metrics import Window, regime_labels, summary
from greenmtm.optimize.portfolio import (
    Account,
    Book,
    Candidate,
    Coin,
    funding_cum,
    grid_of,
    simulate,
)
from greenmtm.optimize.space import Config, OptTimeframe


@dataclass(slots=True)
class Market:
    """One coin on one timeframe (warm-up candles included) and its indicator cache."""

    symbol: str
    s: Series
    start: int  # first candle whose close may signal (open time >= the window's start)
    funding: Funding
    views: dict[int, rule.View] = field(default_factory=dict)
    regimes: list[str] = field(default_factory=list)
    _ema: dict[int, FloatArray] = field(default_factory=dict)
    _atr: dict[int, FloatArray] = field(default_factory=dict)
    _angle: dict[tuple[int, int, int], FloatArray] = field(default_factory=dict)
    _cross: dict[tuple[int, int], list[rule.Cross]] = field(default_factory=dict)

    def ema(self, p: int) -> FloatArray:
        if p not in self._ema:
            self._ema[p] = ema_of(self.s.close, p)
        return self._ema[p]

    def atr(self, p: int) -> FloatArray:
        if p not in self._atr:
            self._atr[p] = atr_of(self.s, p)
        return self._atr[p]

    def angle(self, fast: int, lb: int, atr_p: int) -> FloatArray:
        k = (fast, lb, atr_p)
        if k not in self._angle:
            self._angle[k] = rule.angle(self.ema(fast), self.atr(atr_p), lb)
        return self._angle[k]

    def crosses(self, fast: int, slow: int) -> list[rule.Cross]:
        k = (fast, slow)
        if k not in self._cross:
            self._cross[k] = rule.crosses(self.ema(fast), self.ema(slow))
        return self._cross[k]


@dataclass(slots=True)
class Dataset:
    """Every coin of an experiment on one timeframe."""

    tf: OptTimeframe
    window: Window
    markets: list[Market]
    t0: int
    n_grid: int
    coins: list[Coin]

    @staticmethod
    def build(
        tf: OptTimeframe, window: Window, series: list[tuple[str, Series, Funding]]
    ) -> Dataset:
        ms = OPT_TF_MS[tf]
        markets: list[Market] = []
        for sym, s, f in series:
            start = int(np.searchsorted(s.open_time, window.since, side="left"))
            m = Market(sym, s, start, f)
            m.views = rule.views(s)
            m.regimes = regime_labels(s.close, ms)
            markets.append(m)
        firsts = [int(m.s.open_time[m.start]) for m in markets if m.start < len(m.s)]
        lasts = [int(m.s.open_time[-1]) for m in markets if len(m.s)]
        t0 = min(firsts) if firsts else window.since
        t_last = max(lasts) if lasts else t0
        n_grid = max(0, (t_last - t0) // ms + 1)
        coins: list[Coin] = []
        for m in markets:
            # Candles before t0 (warm-up) map below 0; they never hold a position.
            g = grid_of(m.s.open_time, t0, ms)
            coins.append(
                Coin(
                    m.symbol,
                    m.s.open_time,
                    m.s.open,
                    m.s.close,
                    g,
                    m.funding.time,
                    funding_cum(m.funding.time, m.funding.rate_pct, m.s.open_time, m.s.open),
                )
            )
        return Dataset(tf, window, markets, t0, n_grid, coins)


class Lab:
    """Runs configurations of one dataset; exits are cached across configurations."""

    def __init__(self, data: Dataset, account: Account) -> None:
        self.data = data
        self.account = account
        self._exits: dict[tuple[Any, ...], rule.Exit] = {}

    def reset_exits(self) -> None:
        """Forget cached exits (they are only reused within one indicator group)."""
        self._exits.clear()

    def candidates(self, cfg: Config) -> list[Candidate]:
        out: list[Candidate] = []
        for ci, m in enumerate(self.data.markets):
            if m.start >= len(m.s):
                continue
            fast, slow = m.ema(cfg.fast), m.ema(cfg.slow)
            xs = m.crosses(cfg.fast, cfg.slow)
            ang = m.angle(cfg.fast, cfg.angle_lb, cfg.atr)
            atr = m.atr(cfg.atr)
            for st in rule.confirm(xs, fast, slow, m.s.close, ang, cfg.angle, cfg.window):
                if st.signal_bar < m.start:
                    continue
                a = float(atr[st.signal_bar])
                if not np.isfinite(a) or a <= 0:
                    continue
                entry = float(m.s.open[st.entry_bar])
                r = rule.risk_unit(entry, st.ref, st.side, a, cfg.stop, cfg.mult)
                out.append(
                    Candidate(
                        time=int(m.s.open_time[st.entry_bar]),
                        coin=ci,
                        side=st.side,
                        entry_bar=st.entry_bar,
                        signal_time=int(m.s.open_time[st.signal_bar]),
                        r=r,
                        resolve=self._resolver(ci, m, st, r, cfg),
                        regime=m.regimes[st.signal_bar],
                    )
                )
        return out

    def _resolver(
        self, ci: int, m: Market, st: rule.Setup, r: float, cfg: Config
    ) -> Callable[[], rule.Exit]:
        mult = cfg.mult if cfg.stop != "ref" else 0.0
        key = (ci, cfg.fast, cfg.slow, st.cross, st.entry_bar, cfg.atr, cfg.stop, mult, cfg.rr)

        def resolve() -> rule.Exit:
            got = self._exits.get(key)
            if got is None:
                got = rule.exit_trade(
                    m.views[st.side], m.atr(cfg.atr), st.entry_bar, st.side, st.ref, r,
                    cfg.stop, cfg.mult, cfg.rr,
                )  # fmt: skip
                self._exits[key] = got
            return got

        return resolve

    def book(self, cfg: Config) -> Book:
        d = self.data
        return simulate(
            d.coins, self.candidates(cfg), self.account, d.t0, d.n_grid, OPT_TF_MS[d.tf]
        )

    def run(self, cfg: Config) -> dict[str, float]:
        return summary(self.book(cfg), self.data.window)
