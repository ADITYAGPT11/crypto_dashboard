"""One account trading every coin at once: sizing, limits, costs and the equity curve.

Candidates (confirmed setups) arrive in time order; each one is taken if its coin has no open
position and the account's limits leave room (the position shrinks to fit; below the minimum
order it is skipped, and the reason is counted). Exits come from the rule (``analysis/ema_cross``)
and do not depend on the account, so a candidate's exit is computed only once it is taken.

Ordering inside a moment: an exit at a candle's open happens before entries at that open;
an exit inside a candle (stop, target) happens after them.

Costs: fee and slippage per side on the filled notional; funding paid or received at every
funding time strictly between entry and exit (rate x position value, longs pay a positive rate).
Not modelled: liquidation (positions are sized by risk well inside their margin by default),
partial fills, order-book impact beyond the slippage figure.
"""

from __future__ import annotations

import heapq
import math
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Literal

import numpy as np

from greenmtm.analysis.ema_cross import Exit, ExitReason
from greenmtm.common.series import FloatArray, IntArray

Sizing = Literal["risk", "fraction", "notional"]
SkipReason = Literal["coin_busy", "max_positions", "exposure", "open_risk", "margin", "ruined"]


#: Exits that fill at a candle's open (decided on the close before).
AT_OPEN = ("ref", "exit", "time")


class AccountError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class Account:
    capital: float = 1000.0
    sizing: Sizing = "risk"
    #: Risk sizing: % of the sizing base lost if the stop / reference exit is hit (1R).
    risk_pct: float = 1.0
    #: Fraction sizing: position notional as % of the sizing base.
    fraction_pct: float = 20.0
    #: Notional sizing: USD per position.
    notional: float = 200.0
    max_positions: int = 5
    #: Sum of open notional, % of the sizing base.
    max_exposure_pct: float = 300.0
    #: Sum of open risk (1R per position, USD), % of the sizing base.
    max_open_risk_pct: float = 5.0
    leverage: float = 5.0
    #: True: size on the current balance; False: on the starting capital.
    compounding: bool = True
    fee_pct: float = 0.05
    slippage_pct: float = 0.02
    funding: bool = True
    min_notional: float = 5.0

    def __post_init__(self) -> None:
        checks = [
            (self.capital > 0, "capital must be positive"),
            (self.sizing in ("risk", "fraction", "notional"), "sizing: risk, fraction or notional"),
            (0 < self.risk_pct <= 100, "risk per trade: 0-100%"),
            (0 < self.fraction_pct <= 1000, "fraction: 0-1000%"),
            (self.notional > 0, "notional must be positive"),
            (1 <= self.max_positions <= 100, "max positions: 1-100"),
            (0 < self.max_exposure_pct <= 10_000, "max exposure: 0-10000%"),
            (0 < self.max_open_risk_pct <= 100, "max open risk: 0-100%"),
            (1 <= self.leverage <= 125, "leverage: 1-125"),
            (0 <= self.fee_pct < 1, "fee: 0-1% per side"),
            (0 <= self.slippage_pct < 1, "slippage: 0-1% per side"),
            (self.min_notional >= 0, "minimum order must be >= 0"),
        ]
        for ok, msg in checks:
            if not ok:
                raise AccountError(msg)

    def to_json(self) -> dict[str, Any]:
        return {k: getattr(self, k) for k in self.__slots__}  # type: ignore[attr-defined]

    @staticmethod
    def from_json(d: dict[str, Any]) -> Account:
        known = set(Account.__slots__)  # type: ignore[attr-defined]
        try:
            return Account(**{k: v for k, v in d.items() if k in known})
        except TypeError as err:
            raise AccountError(str(err)) from err


@dataclass(frozen=True, slots=True)
class Coin:
    """One coin's candles on the experiment's timeframe, mapped onto the shared time grid."""

    symbol: str
    open_time: IntArray
    open: FloatArray
    close: FloatArray
    #: Index of each candle on the shared grid.
    grid: IntArray
    funding_time: IntArray
    #: Cumulative sum of (price at the funding time x rate / 100), for O(log n) funding sums.
    funding_cum: FloatArray


@dataclass(frozen=True, slots=True)
class Candidate:
    time: int  # entry: open time of the entry candle
    coin: int
    side: int
    entry_bar: int
    signal_time: int
    r: float  # 1R in price units
    resolve: Callable[[], Exit]
    regime: str = ""


@dataclass(slots=True)
class Trade:
    coin: int
    side: int
    signal_time: int
    entry_time: int
    exit_time: int
    entry_px: float
    exit_px: float
    qty: float
    notional: float
    risk_usd: float
    pnl: float  # net of fees and funding
    fees: float
    funding: float
    reason: ExitReason
    r_mult: float
    mfe_r: float
    mae_r: float
    regime: str
    entry_bar: int
    exit_bar: int


@dataclass(slots=True)
class Book:
    """Everything the simulation produced."""

    trades: list[Trade]
    skipped: dict[str, int]
    t0: int
    tf_ms: int
    equity: FloatArray  # at every grid candle's close
    balance: FloatArray
    positions: FloatArray  # open positions at each close
    exposure: FloatArray  # open notional at each close
    margin: FloatArray  # margin in use at each close
    ruined: bool = False
    capital: float = 1000.0
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass(order=True, slots=True)
class _Open:
    key: int
    seq: int
    coin: int = field(compare=False)
    trade: Trade = field(compare=False)
    margin: float = field(compare=False)


def _exit_key(ex: Exit, open_time: IntArray, tf_ms: int) -> int:
    t = int(open_time[ex.bar])
    if ex.reason in AT_OPEN:
        return t  # at the open
    if ex.reason == "end":
        return t + tf_ms
    return t + tf_ms // 2  # inside the candle


def simulate(
    coins: list[Coin],
    candidates: list[Candidate],
    account: Account,
    t0: int,
    n_grid: int,
    tf_ms: int,
) -> Book:
    a = account
    cands = sorted(candidates, key=lambda c: (c.time, c.coin, c.side))
    balance = a.capital
    open_heap: list[_Open] = []
    busy: set[int] = set()
    open_notional = 0.0
    open_risk = 0.0
    used_margin = 0.0
    trades: list[Trade] = []
    skipped: dict[str, int] = {}
    seq = 0
    ruined = False
    fee = a.fee_pct / 100
    slip = a.slippage_pct / 100

    for c in cands:
        # Exits up to and including this open.
        while open_heap and open_heap[0].key <= c.time:
            o = heapq.heappop(open_heap)
            balance += (
                o.trade.pnl + o.trade.notional * fee
            )  # pnl counts the entry fee paid at entry
            busy.discard(o.coin)
            open_notional -= o.trade.notional
            open_risk -= o.trade.risk_usd
            used_margin -= o.margin
        if balance <= 0:
            ruined = True
            skipped["ruined"] = skipped.get("ruined", 0) + 1
            continue
        if c.coin in busy:
            skipped["coin_busy"] = skipped.get("coin_busy", 0) + 1
            continue
        if len(busy) >= a.max_positions:
            skipped["max_positions"] = skipped.get("max_positions", 0) + 1
            continue
        coin = coins[c.coin]
        raw = float(coin.open[c.entry_bar])
        fill = raw * (1 + c.side * slip)
        base = balance if a.compounding else a.capital
        if a.sizing == "risk":
            qty = base * a.risk_pct / 100 / c.r
        elif a.sizing == "fraction":
            qty = base * a.fraction_pct / 100 / fill
        else:
            qty = a.notional / fill
        limits = {
            "exposure": (a.max_exposure_pct / 100 * base - open_notional) / fill,
            "open_risk": (a.max_open_risk_pct / 100 * base - open_risk) / c.r,
            "margin": (balance - used_margin) * a.leverage / fill,
        }
        bound = ""
        for name, cap in limits.items():
            if cap < qty:
                qty, bound = cap, name
        if qty * fill < max(a.min_notional, 1e-9):
            key = bound or "margin"
            skipped[key] = skipped.get(key, 0) + 1
            continue
        ex = c.resolve()
        exit_fill = ex.price * (1 - c.side * slip)
        notional = qty * fill
        entry_fee = notional * fee
        exit_fee = qty * exit_fill * fee
        gross = c.side * qty * (exit_fill - fill)
        exit_t = int(coin.open_time[ex.bar])
        key = _exit_key(ex, coin.open_time, tf_ms)
        funding = 0.0
        if a.funding and coin.funding_time.shape[0]:
            i0 = int(np.searchsorted(coin.funding_time, c.time, side="right"))
            i1 = int(np.searchsorted(coin.funding_time, key, side="left"))
            if i1 > i0:
                total = float(coin.funding_cum[i1 - 1] - (coin.funding_cum[i0 - 1] if i0 else 0.0))
                funding = -c.side * qty * total
        risk_usd = qty * c.r
        pnl = gross - entry_fee - exit_fee + funding
        tr = Trade(
            coin=c.coin,
            side=c.side,
            signal_time=c.signal_time,
            entry_time=c.time,
            exit_time=exit_t,
            entry_px=fill,
            exit_px=exit_fill,
            qty=qty,
            notional=notional,
            risk_usd=risk_usd,
            pnl=pnl,
            fees=entry_fee + exit_fee,
            funding=funding,
            reason=ex.reason,
            r_mult=pnl / risk_usd if risk_usd > 0 else 0.0,
            mfe_r=ex.mfe_r,
            mae_r=ex.mae_r,
            regime=c.regime,
            entry_bar=c.entry_bar,
            exit_bar=ex.bar,
        )
        balance -= entry_fee
        margin = notional / a.leverage
        busy.add(c.coin)
        open_notional += notional
        open_risk += risk_usd
        used_margin += margin
        seq += 1
        heapq.heappush(open_heap, _Open(key, seq, c.coin, tr, margin))
        trades.append(tr)
    return _curves(coins, trades, skipped, a, t0, n_grid, tf_ms, ruined)


def _curves(
    coins: list[Coin],
    trades: list[Trade],
    skipped: dict[str, int],
    a: Account,
    t0: int,
    n: int,
    tf_ms: int,
    ruined: bool,
) -> Book:
    fee = a.fee_pct / 100
    bal_delta = np.zeros(n + 1)
    unreal = np.zeros(n)
    pos = np.zeros(n)
    expo = np.zeros(n)
    marg = np.zeros(n)
    for tr in trades:
        coin = coins[tr.coin]
        g = coin.grid
        entry_fee = tr.notional * fee
        ge = int(g[tr.entry_bar])
        gx = int(g[tr.exit_bar])
        bal_delta[ge] -= entry_fee
        bal_delta[gx] += tr.pnl + entry_fee
        # Open at the closes of candles entry_bar .. exit_bar - 1 (an exit at the open of
        # exit_bar or inside it is done before its close); "end" exits at the last close.
        lo, hi = tr.entry_bar, tr.exit_bar
        if lo < hi:
            idx = g[lo:hi]
            unreal[idx] += tr.side * tr.qty * (coin.close[lo:hi] - tr.entry_px)
            pos[idx] += 1
            expo[idx] += tr.qty * coin.close[lo:hi]
            marg[idx] += tr.notional / a.leverage
    balance = a.capital + np.cumsum(bal_delta)[:n]
    equity = balance + unreal
    return Book(
        trades=trades,
        skipped=skipped,
        t0=t0,
        tf_ms=tf_ms,
        equity=equity,
        balance=balance,
        positions=pos,
        exposure=expo,
        margin=marg,
        ruined=ruined or bool((equity <= 0).any()),
        capital=a.capital,
    )


def grid_of(open_time: IntArray, t0: int, tf_ms: int) -> IntArray:
    return ((open_time - t0) // tf_ms).astype(np.int64)


def funding_cum(
    time: IntArray, rate_pct: FloatArray, open_time: IntArray, open_: FloatArray
) -> FloatArray:
    """Cumulative (price x rate) at each funding time; price = the open of the candle then."""
    if time.shape[0] == 0 or open_time.shape[0] == 0:
        return np.zeros(time.shape[0])
    i = np.clip(np.searchsorted(open_time, time, side="right") - 1, 0, open_time.shape[0] - 1)
    return np.cumsum(open_[i] * rate_pct / 100)


def nan_safe(x: float) -> float:
    return x if math.isfinite(x) else 0.0
