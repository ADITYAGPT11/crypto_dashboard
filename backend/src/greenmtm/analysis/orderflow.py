"""Order-flow detectors on footprint bars (M10). ATAS is the tool reference, poxisFX the method.

Every rule is written once for the bullish side and run on the mirrored footprint for the
bearish twin (``footprint.mirror``: prices negated, buyers and sellers swapped). A signal on
bar i is known at the close of bar ``known`` and uses no bar after it. Thresholds are relative
(ATR, trailing medians, trailing percentiles), never in dollars.

- **Imbalance** (ATAS Bid/Ask imbalance): buyers at row r against sellers one row lower,
  ask(r) ≥ ratio x bid(r - 1); sellers at r against buyers one row higher, bid(r) ≥ ratio x
  ask(r + 1). The bigger side must reach a floor: the trailing 70th percentile of cell sizes.
- **Stacked imbalance:** ≥ ``stacked`` consecutive rows imbalanced the same way in one bar; the
  zone extends right until price trades through it.
- **Absorption** (at a low): a volume spike (≥ 1.5 x trailing median), heavy aggressive selling
  concentrated in the bar's low rows (≥ 25% of the bar, sellers ≥ 1.5 x buyers there), and the
  bar closing in its upper half anyway. **Retest held:** within 24 bars price returns to the
  zone on less volume and closes above it, without a close below it first.
- **Exhaustion** (at a low): a new 20-bar low on a volume spike with sellers aggressive
  (delta ≤ -10% of volume), the close well off the low (≥ 40% of the range), then the next bar
  fails to go lower on less volume. Confirmed by that next bar, never anticipated.
- **Trapped sellers** (delta against the close): delta ≤ -25% of volume yet the close in the top
  30% of the range, on at least median volume.
- **Delta divergence** (at a low): a swing low below the previous one in the same session while
  session CVD at the new low is higher (sellers weaker). Known three bars after the low.
- **Failed auction:** the session opens outside yesterday's value area, then two bars in a row
  close back inside: target the far edge.
- **Big trades:** taker orders at or above the day's 99th percentile size (auto filter, medium),
  placed in the bar (high, low, body, wick).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import pairwise
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from greenmtm.analysis.profile import DAY_MS, SessionInfo
from greenmtm.orderflow.footprint import Footprint, FpBar, mirror
from greenmtm.orderflow.ticks import DayData

F64 = NDArray[np.float64]

SignalKind = Literal[
    "absorption",
    "absorptionRetest",
    "exhaustion",
    "stackedImbalance",
    "trapped",
    "divergence",
    "failedAuction",
]
Direction = Literal["long", "short"]

ATR_N = 14
MED_N = 20
SPIKE = 1.5
CELL_PCT = 70.0
CELL_WINDOW = 30
RETEST_BARS = 24
EXTREME_N = 20
PIVOT_K = 3


@dataclass(frozen=True, slots=True)
class Params:
    #: Imbalance ratio (3.0 = 300%, poxisFX; ATAS's default is 150%).
    ratio: float = 3.0
    #: Consecutive imbalanced rows for a stack.
    stacked: int = 3
    #: Count a zero opposite side as an imbalance (ATAS "Ignore zero values" off).
    count_zero: bool = True


@dataclass(frozen=True, slots=True)
class Signal:
    kind: SignalKind
    direction: Direction
    #: Bar the signal describes, and the bar at whose close it is known.
    bar: int
    known: int
    price: float
    low: float
    high: float
    detail: str


@dataclass(frozen=True, slots=True)
class Stack:
    bar: int
    direction: Direction
    low: float
    high: float
    #: First later bar that traded through the zone, or None while it holds.
    broken: int | None


@dataclass(frozen=True, slots=True)
class BigTrade:
    time: int
    bar: int
    price: float
    qty: float
    direction: Direction
    low: float
    high: float
    where: Literal["high", "low", "body", "upperWick", "lowerWick"]


# ---------------------------------------------------------------------------------- helpers


def atr(fp: Footprint, n: int = ATR_N) -> F64:
    """Wilder ATR of the bars (NaN until n bars)."""
    b = fp.bars
    out = np.full(len(b), np.nan)
    if len(b) <= n:
        return out
    tr = np.array(
        [b[0].h - b[0].l] + [max(x.h - x.l, abs(x.h - p.c), abs(x.l - p.c)) for p, x in pairwise(b)]
    )
    out[n] = tr[1 : n + 1].mean()
    for i in range(n + 1, len(b)):
        out[i] = (out[i - 1] * (n - 1) + tr[i]) / n
    return out


def trailing_median(x: F64, n: int = MED_N) -> F64:
    """Median of the previous n values (NaN until n exist)."""
    out = np.full(len(x), np.nan)
    for i in range(n, len(x)):
        out[i] = float(np.median(x[i - n : i]))
    return out


def cell_floors(fp: Footprint) -> F64:
    """Per bar: the 70th percentile of the bigger side of every non-empty cell over the last
    ``CELL_WINDOW`` bars up to and including it (the imbalance volume filter)."""
    big = [np.maximum(b.bid, b.ask) for b in fp.bars]
    out = np.zeros(len(big))
    for i in range(len(big)):
        win = np.concatenate(big[max(0, i - CELL_WINDOW + 1) : i + 1])
        win = win[win > 0]
        out[i] = float(np.percentile(win, CELL_PCT)) if len(win) else math.inf
    return out


def imbalances(
    b: FpBar, ratio: float, floor: float, count_zero: bool = True
) -> tuple[list[int], list[int]]:
    """(buy rows, sell rows) imbalanced in bar ``b``."""
    bid = dict(zip(b.rows.tolist(), b.bid.tolist(), strict=True))
    ask = dict(zip(b.rows.tolist(), b.ask.tolist(), strict=True))
    buys: list[int] = []
    sells: list[int] = []
    for r in b.rows.tolist():
        a, below = ask[r], bid.get(r - 1, 0.0)
        if a >= floor and a > 0 and (below > 0 or count_zero) and a >= ratio * below:
            buys.append(r)
        s, above = bid[r], ask.get(r + 1, 0.0)
        if s >= floor and s > 0 and (above > 0 or count_zero) and s >= ratio * above:
            sells.append(r)
    return buys, sells


def runs(rows: list[int], n: int) -> list[tuple[int, int]]:
    """Runs of ≥ n consecutive row indices, as (first, last)."""
    out: list[tuple[int, int]] = []
    if not rows:
        return out
    a = p = rows[0]
    for r in [*rows[1:], rows[-1] + 10]:
        if r == p + 1:
            p = r
            continue
        if p - a + 1 >= n:
            out.append((a, p))
        a = p = r
    return out


def session_cvd(fp: Footprint) -> tuple[F64, F64]:
    """Session CVD at each bar's close, and its lowest point inside the bar (minute resolution)."""
    close = np.zeros(len(fp.bars))
    low = np.zeros(len(fp.bars))
    acc, day = 0.0, -1
    for i, b in enumerate(fp.bars):
        d = b.t // DAY_MS
        if d != day:
            acc, day = 0.0, d
        low[i] = acc + b.dmin
        acc += b.delta
        close[i] = acc
    return close, low


# ------------------------------------------------------------------------- bullish rules


def _bull(fp: Footprint, p: Params) -> tuple[list[Signal], list[Stack]]:
    bars = fp.bars
    n = len(bars)
    vol = np.array([b.volume for b in bars])
    med = trailing_median(vol)
    floors = cell_floors(fp)
    _, cvd_low = session_cvd(fp)
    sig: list[Signal] = []
    stacks: list[Stack] = []
    step = fp.step

    for i, b in enumerate(bars):
        rng = b.h - b.l
        pos = (b.c - b.l) / rng if rng > 0 else 0.5
        v = vol[i]
        spike = bool(np.isfinite(med[i]) and v >= SPIKE * med[i])

        # Stacked buying imbalances.
        buys, _ = imbalances(b, p.ratio, floors[i], p.count_zero)
        for r0, r1 in runs(buys, p.stacked):
            lo, hi = r0 * step, (r1 + 1) * step
            broken = next((j for j in range(i + 1, n) if bars[j].l < lo), None)
            stacks.append(Stack(i, "long", lo, hi, broken))
            sig.append(
                Signal("stackedImbalance", "long", i, i, (lo + hi) / 2, lo, hi, "")
            )  # fmt: skip

        if not np.isfinite(med[i]) or rng <= 0:
            continue

        # Absorption at the low.
        low_cut = b.l + 0.35 * rng
        zone = b.rows * step < low_cut
        if zone.sum() < 2:
            zone[np.argsort(b.rows)[:2]] = True
        zb, za = float(b.bid[zone].sum()), float(b.ask[zone].sum())
        if spike and zb >= 0.25 * v and zb >= SPIKE * za and pos >= 0.5:
            zr = b.rows[zone]
            lo, hi = float(zr.min()) * step, float(zr.max() + 1) * step
            sig.append(
                Signal("absorption", "long", i, i, (lo + hi) / 2, lo, hi, "")
            )  # fmt: skip
            for j in range(i + 1, min(n, i + 1 + RETEST_BARS)):
                x = bars[j]
                if x.c < lo:
                    break
                if j >= i + 2 and x.l <= hi and x.c > hi and vol[j] < v:
                    sig.append(
                        Signal("absorptionRetest", "long", j, j, (lo + hi) / 2, lo, hi, "")
                    )  # fmt: skip
                    break

        # Exhaustion at a new low, confirmed by the next bar.
        if i >= EXTREME_N and i + 1 < n:
            prior_low = min(x.l for x in bars[i - EXTREME_N : i])
            nx = bars[i + 1]
            if (
                b.l < prior_low
                and spike
                and b.delta <= -0.1 * v
                and pos >= 0.4
                and nx.l >= b.l
                and vol[i + 1] < v
            ):
                sig.append(
                    Signal("exhaustion", "long", i, i + 1, b.l, b.l, b.l + 0.25 * rng, "")
                )  # fmt: skip

        # Sellers trapped: aggressive selling, close near the high.
        if v >= med[i] and b.delta <= -0.25 * v and pos >= 0.7:
            sig.append(
                Signal("trapped", "long", i, i, b.c, b.l, b.h, "")
            )  # fmt: skip

    # Delta divergence at swing lows (pivot low, known PIVOT_K bars later).
    lows: list[int] = []
    for j in range(PIVOT_K, n - PIVOT_K):
        lj = bars[j].l
        if all(lj < bars[k].l for k in range(j - PIVOT_K, j + PIVOT_K + 1) if k != j):
            lows.append(j)
    for prev, j in pairwise(lows):
        same_day = bars[prev].t // DAY_MS == bars[j].t // DAY_MS
        if same_day and j - prev <= 40 and bars[j].l < bars[prev].l and cvd_low[j] > cvd_low[prev]:
            sig.append(
                Signal("divergence", "long", j, j + PIVOT_K, bars[j].l, bars[j].l, bars[prev].l, "")
            )  # fmt: skip
    return sig, stacks


def fmt(x: float, step: float) -> str:
    """A price with the row size's decimals."""
    d = max(0, min(10, -math.floor(math.log10(step)) + 1)) if step > 0 else 2
    return f"{x:,.{d}f}"


def describe(s: Signal, fp: Footprint, p: Params) -> str:
    """One plain sentence about a signal, from the real (not mirrored) bars."""
    long = s.direction == "long"
    b = fp.bars[s.bar]
    lo, hi, st = fmt(s.low, fp.step), fmt(s.high, fp.step), fp.step
    rng = max(b.h - b.l, 1e-12)
    match s.kind:
        case "stackedImbalance":
            n = round((s.high - s.low) / st)
            side = "bought" if long else "sold"
            return f"{n} rows in a row {side} ≥ {p.ratio:g}:1 against the row {'below' if long else 'above'}"
        case "absorption":
            sel = (b.rows * st >= s.low - 1e-9) & ((b.rows + 1) * st <= s.high + 1e-9)
            x = float((b.bid if long else b.ask)[sel].sum())
            what = "sold into the bid" if long else "bought from the offer"
            return (
                f"{x:,.0f} {what} at {lo}-{hi} ({x / max(b.volume, 1e-12):.0%} of the bar), "
                f"price still closed {fmt(b.c, st)}; delta {b.delta:+,.0f}"
            )
        case "absorptionRetest":
            return f"back at the absorption zone {lo}-{hi} on lighter volume, and it held"
        case "exhaustion":
            ext = "low" if long else "high"
            return (
                f"new {EXTREME_N}-bar {ext} on a volume spike, delta {b.delta:+,.0f}, closed away "
                f"from the {ext}; the next bar did not extend, on less volume"
            )
        case "trapped":
            pos = (b.c - b.l) / rng
            who = "sellers" if long else "buyers"
            return f"delta {b.delta:+,.0f} ({b.delta / max(b.volume, 1e-12):+.0%}) but closed at {pos:.0%} of the range: {who} trapped"
        case "divergence":
            return (
                f"{'lower low' if long else 'higher high'} ({fmt(s.price, st)}) while session CVD "
                f"made a {'higher low' if long else 'lower high'}: the push is weaker"
            )
        case "failedAuction":
            return s.detail


def detect(fp: Footprint, p: Params | None = None) -> tuple[list[Signal], list[Stack]]:
    """Bullish rules on the footprint, bearish twins from the mirrored footprint."""
    p = p or Params()
    bull, bstacks = _bull(fp, p)
    bear_m, sstacks_m = _bull(mirror(fp), p)
    bear = [Signal(s.kind, "short", s.bar, s.known, -s.price, -s.high, -s.low, "") for s in bear_m]
    sstacks = [Stack(s.bar, "short", -s.high, -s.low, s.broken) for s in sstacks_m]
    sig = sorted([*bull, *bear], key=lambda s: (s.known, s.bar, s.kind, s.direction))
    sig = [
        Signal(s.kind, s.direction, s.bar, s.known, s.price, s.low, s.high, describe(s, fp, p))
        for s in sig
    ]
    return sig, sorted([*bstacks, *sstacks], key=lambda s: (s.bar, s.low))


# --------------------------------------------------------------------- profile-based rules


def failed_auctions(fp: Footprint, infos: list[SessionInfo]) -> list[Signal]:
    """Open outside yesterday's value, two closes back inside ⇒ target the far edge."""
    out: list[Signal] = []
    for k in range(1, len(infos)):
        prev, cur = infos[k - 1].profile, infos[k].profile
        if not prev.complete:
            continue
        idx = [i for i, b in enumerate(fp.bars) if cur.start <= b.t < cur.end]
        if len(idx) < 3:
            continue
        open_ = fp.bars[idx[0]].o
        above = open_ > prev.vah
        below = open_ < prev.val
        if not (above or below):
            continue
        for a_, b_ in pairwise(idx):
            ca, cb = fp.bars[a_].c, fp.bars[b_].c
            inside = prev.val <= ca <= prev.vah and prev.val <= cb <= prev.vah
            if inside:
                d: Direction = "short" if above else "long"
                edge = prev.vah if above else prev.val
                far = prev.val if above else prev.vah
                out.append(
                    Signal("failedAuction", d, a_, b_, edge, min(edge, far), max(edge, far),
                           f"opened {'above' if above else 'below'} yesterday's value "
                           f"({open_:g}), back inside for two closes: far edge {far:g}")
                )  # fmt: skip
                break
    return out


def big_trades(fp: Footprint, days: list[DayData], intensity: float = 99.0) -> list[BigTrade]:
    """Big taker orders (≥ the day's ``intensity`` percentile; 99 = medium) placed in their bar."""
    out: list[BigTrade] = []
    if not fp.bars:
        return out
    starts = np.array([b.t for b in fp.bars])
    for d in days:
        if len(d.g_qty) == 0:
            continue
        thr = d.g_p99 if intensity == 99.0 else float(np.percentile(d.g_qty, min(intensity, 100.0)))
        sel = d.g_qty >= thr
        for t, pr, q, s, lo, hi in zip(
            d.g_time[sel],
            d.g_price[sel],
            d.g_qty[sel],
            d.g_sell[sel],
            d.g_low[sel],
            d.g_high[sel],
            strict=True,
        ):
            i = int(np.searchsorted(starts, t, side="right")) - 1
            if i < 0 or t >= fp.bars[i].end:
                continue
            b = fp.bars[i]
            body_hi, body_lo = max(b.o, b.c), min(b.o, b.c)
            tol = 0.1 * (b.h - b.l)
            where: Literal["high", "low", "body", "upperWick", "lowerWick"]
            if pr >= b.h - tol:
                where = "high"
            elif pr <= b.l + tol:
                where = "low"
            elif pr > body_hi:
                where = "upperWick"
            elif pr < body_lo:
                where = "lowerWick"
            else:
                where = "body"
            out.append(
                BigTrade(
                    int(t),
                    i,
                    float(pr),
                    float(q),
                    "short" if s else "long",
                    float(lo),
                    float(hi),
                    where,
                )
            )
    return out
