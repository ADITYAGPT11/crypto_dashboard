"""One generic structure for every exchange's public market data (M10 multi-venue feeds).

Adapters (``feeds/parse.py``) turn each exchange's messages into these events at the boundary,
so nothing downstream knows an exchange's native fields:

- quantities in **base units** (contracts are multiplied by the contract value),
- money in **USD notional** (price x base quantity; USDT and USDC count as USD),
- times in **ms**: ``t`` = the exchange's own event time, ``recv`` = when this process read it,
- funding in **percent** per funding period.

Comparing venues uses USD notional, never base quantity, so a venue that lists a coin in
1000s (Binance ``1000PEPE``) still sums correctly.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Venue = Literal["BINANCE", "OKX", "BYBIT", "COINBASE", "DELTA"]
Market = Literal["SPOT", "FUT"]
Side = Literal["long", "short"]

VENUES: tuple[Venue, ...] = ("BINANCE", "OKX", "BYBIT", "COINBASE", "DELTA")


@dataclass(frozen=True, slots=True)
class Trade:
    venue: Venue
    market: Market
    base: str
    t: int
    recv: int
    px: float
    qty: float
    #: The aggressor (taker) sold, i.e. hit the bid.
    sell: bool

    @property
    def usd(self) -> float:
        return self.px * self.qty


@dataclass(frozen=True, slots=True)
class Liquidation:
    venue: Venue
    base: str
    t: int
    recv: int
    px: float
    qty: float
    #: The position that was force-closed ("long" = a forced sell).
    side: Side

    @property
    def usd(self) -> float:
        return self.px * self.qty


@dataclass(frozen=True, slots=True)
class OpenInterest:
    venue: Venue
    base: str
    t: int
    recv: int
    #: USD notional when the venue sends it; otherwise None and ``qty`` (base) is set, and the
    #: hub values it at the venue's last trade price.
    usd: float | None
    qty: float | None = None


@dataclass(frozen=True, slots=True)
class Funding:
    venue: Venue
    base: str
    t: int
    recv: int
    pct: float
    #: When the current rate is charged (ms), 0 when unknown.
    next: int


Event = Trade | Liquidation | OpenInterest | Funding
