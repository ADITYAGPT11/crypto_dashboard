"""What is new, how each case ended, and how the forward record compares (Phase 4).

Fixed before the first forward case (change = new ``RULESET_VERSION``):

- **Logged:** every double confirmation (``follow_through.py``) on the watched coins and
  timeframes whose follow-through candle closed AFTER the log started for this rule set.
  Earlier ones are history (the pooled study covers them). Values are frozen at logging: the
  close, ATR(14) and level of the follow-through candle.
- **Outcome:** the verification rule (``verify.first_move``): 1 ATR its way before 1 ATR
  against within 20 candles from that close; a candle doing both = failed; neither = open (not
  counted). Written once, from candles that closed after the case.
- **Compared with the backtest:** the pooled study's "double confirmed" record on the same
  timeframe (both years). ``consistent`` = the backtest's hit rate lies inside the forward
  Wilson 95% range; ``worse`` / ``better`` = outside it; ``tooFew`` under 30 resolved.
"""

from __future__ import annotations

from typing import Literal

import numpy as np

from greenmtm.analysis.confirmation import Record
from greenmtm.analysis.engine import Analysis
from greenmtm.analysis.indicators import atr
from greenmtm.analysis.verify import HORIZON, first_move
from greenmtm.common.series import Series
from greenmtm.common.timeframes import TF_MS, Timeframe
from greenmtm.forward.store import Case, Outcome

MIN_N = 30
Compare = Literal["tooFew", "consistent", "worse", "better", "noBacktest"]


def detect(
    s: Series, a: Analysis, symbol: str, tf: Timeframe, ruleset: str, started_at: int, now: int
) -> list[Case]:
    """Double confirmations on ``s`` whose follow-through candle closed at or after
    ``started_at`` (``a`` = ``analyze(s)``)."""
    out: list[Case] = []
    atrs = atr(s)
    for o in a.occurrences:
        f = o.follow
        if not f.double or f.index is None:
            continue
        j = f.index
        closed_at = int(s.open_time[j]) + TF_MS[tf]
        a_j = float(atrs[j])
        if closed_at < started_at or closed_at > now or not np.isfinite(a_j) or a_j <= 0:
            continue
        signal_time = int(s.open_time[o.hit.index])
        out.append(
            Case(
                id=f"{ruleset}|{symbol}|{tf}|{o.hit.pattern}|{o.hit.direction}|{signal_time}",
                ruleset=ruleset,
                symbol=symbol,
                tf=tf,
                pattern=o.hit.pattern,
                direction=o.hit.direction,
                score=o.checklist.score,
                signal_time=signal_time,
                confirmed_time=int(s.open_time[j]),
                closed_at=closed_at,
                close=float(s.close[j]),
                atr=a_j,
                level=f.level,
                volume_x=f.volume_x,
                logged_at=now,
            )
        )
    return out


def resolve(s: Series, c: Case, now: int) -> Outcome | None:
    """``c``'s outcome from the candles of ``s`` after its follow-through candle, or None
    while undecided (fewer than ``HORIZON`` candles and neither side reached)."""
    k = int(np.searchsorted(s.open_time, c.confirmed_time))
    if k >= len(s) or int(s.open_time[k]) != c.confirmed_time:
        return None
    highs = s.high[k + 1 :].tolist()
    lows = s.low[k + 1 :].tolist()
    r = first_move(c.close, c.atr, c.long, highs, lows)
    if r.outcome is not None:
        return Outcome(r.outcome, r.bars, r.cost_r, now)
    if r.bars >= HORIZON:
        return Outcome("open", r.bars, r.cost_r, now)
    return None


def compare(forward: Record, backtest: Record | None) -> Compare:
    if backtest is None or backtest.n == 0:
        return "noBacktest"
    if forward.n < MIN_N:
        return "tooFew"
    rate = backtest.wins / backtest.n
    if rate < forward.low:
        return "better"
    if rate > forward.high:
        return "worse"
    return "consistent"
