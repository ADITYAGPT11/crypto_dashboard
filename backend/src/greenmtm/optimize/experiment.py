"""An experiment: the parameter space, the account, the coins and a fixed data window.

Everything that decides a result is in the spec (and its data fingerprint), so the same spec on
the same data gives the same numbers: re-running an experiment is creating a new one from it.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any

from greenmtm.common.universe import RESEARCH_UNIVERSE, is_canonical
from greenmtm.optimize.data import OPT_TF_MS, WARMUP_SLOW_X
from greenmtm.optimize.metrics import DAY_MS, REGIME_DAYS, Window
from greenmtm.optimize.portfolio import Account
from greenmtm.optimize.space import OptTimeframe, Space, SpaceError

#: Bump when the strategy rule, the simulation or a metric changes meaning.
STRATEGY_VERSION = "ema-cross-1"
#: About 10 years; the window is cut to where the archive starts (Binance perps: 2020-01).
MAX_DAYS = 3700
MAX_SYMBOLS = 20


@dataclass(frozen=True, slots=True)
class Spec:
    space: Space
    account: Account
    symbols: tuple[str, ...] = RESEARCH_UNIVERSE
    since: int = 0
    until: int = 0
    #: Share of the window that is in-sample; the rest is out-of-sample.
    is_fraction: float = 0.7
    version: str = STRATEGY_VERSION

    def __post_init__(self) -> None:
        if not self.symbols or len(self.symbols) > MAX_SYMBOLS:
            raise SpaceError(f"pick 1 to {MAX_SYMBOLS} coins")
        if any(not is_canonical(s) for s in self.symbols):
            raise SpaceError("coins are BASE-QUOTE, e.g. BTC-USDT")
        if not self.since < self.until:
            raise SpaceError("the window must end after it starts")
        if (self.until - self.since) / DAY_MS > MAX_DAYS:
            raise SpaceError(f"at most {MAX_DAYS} days")
        if not 0.3 <= self.is_fraction <= 0.9:
            raise SpaceError("in-sample share: 30% to 90%")

    @property
    def window(self) -> Window:
        split = self.since + int((self.until - self.since) * self.is_fraction)
        return Window(self.since, split, self.until)

    def warmup(self, tf: OptTimeframe) -> int:
        """Candles loaded before the window: the slowest EMA settles, the regime is known."""
        slow = max(s for _, s in self.space.ema)
        regime = REGIME_DAYS * DAY_MS // OPT_TF_MS[tf] + 1
        return max(WARMUP_SLOW_X * slow, regime, max(self.space.atr) * 3)

    def to_json(self) -> dict[str, Any]:
        return {
            "space": self.space.to_json(),
            "account": self.account.to_json(),
            "symbols": list(self.symbols),
            "since": self.since,
            "until": self.until,
            "is_fraction": self.is_fraction,
            "version": self.version,
        }

    @staticmethod
    def from_json(d: dict[str, Any]) -> Spec:
        return Spec(
            space=Space.from_json(d["space"]),
            account=Account.from_json(d["account"]),
            symbols=tuple(d["symbols"]),
            since=int(d["since"]),
            until=int(d["until"]),
            is_fraction=float(d.get("is_fraction", 0.7)),
            version=str(d.get("version", STRATEGY_VERSION)),
        )


def default_window(days: int, now_ms: int) -> tuple[int, int]:
    """``days`` whole UTC days ending at yesterday's midnight. Binance publishes a day's archive
    file some hours into the next day, so yesterday may still be missing when an experiment
    starts and arrive before its walk-forward: the day before yesterday is complete everywhere."""
    today = dt.datetime.fromtimestamp(now_ms / 1000, dt.UTC).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    until = int(today.timestamp() * 1000) - DAY_MS
    return until - days * DAY_MS, until
