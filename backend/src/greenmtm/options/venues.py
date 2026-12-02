"""Each venue's public options open interest, mapped to ``analysis.options.OptionOi``.

One block per venue: the REST calls for a coin (all public, no keys) and a pure ``parse``
(the JSON responses in, rows out), tested against captured responses
(``tests/fixtures/options``). Open interest is always converted to **base units**.

| venue   | call(s)                                              | OI unit          | expiry   |
| ------- | ---------------------------------------------------- | ---------------- | -------- |
| Deribit | book summary, BTC / ETH (inverse) + USDC (linear)    | base coin        | 08:00 UTC |
| OKX     | ``public/open-interest`` + ``market/index-tickers``  | ``oiCcy`` = coin | 08:00 UTC |
| Bybit   | ``market/tickers?category=option``                   | base coin        | 08:00 UTC |
| Delta   | ``v2/tickers`` call / put options                    | ``oi`` = coin    | 12:00 UTC |

A venue that lists no options for a coin raises ``NoOptions`` (shown as "none", not an error).
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from greenmtm.analysis.options import Kind, OptionOi, OptionVenue


class NoOptions(Exception):
    """The venue lists no options for this coin."""


Parse = Callable[[list[Any]], list[OptionOi]]


@dataclass(frozen=True, slots=True)
class Source:
    venue: OptionVenue
    #: (url, query) per call, fetched in order; ``parse`` gets the JSON bodies in that order.
    calls: list[tuple[str, dict[str, str]]]
    parse: Parse


MONTHS = {
    m: i + 1
    for i, m in enumerate(
        ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    )
}


def _f(v: Any) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return math.nan


def _ms(y: int, m: int, d: int, hour: int) -> int:
    return int(datetime(y, m, d, hour, tzinfo=UTC).timestamp() * 1000)


def _dmmmyy(s: str, hour: int = 8) -> int | None:
    """``26MAR27`` / ``3DEC26`` (Deribit, Bybit)."""
    m = re.fullmatch(r"(\d{1,2})([A-Z]{3})(\d{2})", s)
    if not m or m.group(2) not in MONTHS:
        return None
    return _ms(2000 + int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)), hour)


def _kind(s: str) -> Kind | None:
    return "C" if s == "C" else "P" if s == "P" else None


# ------------------------------------------------------------------------------- Deribit

DERIBIT = "https://www.deribit.com/api/v2/public/get_book_summary_by_currency"
#: Coins with inverse (coin-settled) options; every other coin is only on the USDC book.
DERIBIT_INVERSE = ("BTC", "ETH")


def _deribit_rows(body: Any, prefix: str) -> list[OptionOi]:
    out: list[OptionOi] = []
    for x in body.get("result") or [] if isinstance(body, dict) else []:
        parts = str(x.get("instrument_name", "")).split("-")
        if len(parts) != 4 or parts[0] != prefix:
            continue
        expiry = _dmmmyy(parts[1])
        kind = _kind(parts[3])
        strike = _f(parts[2].replace("d", "."))
        oi = _f(x.get("open_interest"))
        if expiry is None or kind is None or not math.isfinite(strike) or not math.isfinite(oi):
            continue
        out.append(OptionOi("DERIBIT", expiry, strike, kind, oi, _f(x.get("underlying_price"))))
    return out


def deribit(base: str) -> Source:
    """Deribit: options open interest is in the base coin (its API doc), inverse or linear."""
    calls = [(DERIBIT, {"currency": "USDC", "kind": "option"})]
    if base in DERIBIT_INVERSE:
        calls.insert(0, (DERIBIT, {"currency": base, "kind": "option"}))

    def parse(bodies: list[Any]) -> list[OptionOi]:
        rows = _deribit_rows(bodies[-1], f"{base}_USDC")
        if base in DERIBIT_INVERSE:
            rows = _deribit_rows(bodies[0], base) + rows
        if not rows:
            raise NoOptions(base)
        return rows

    return Source("DERIBIT", calls, parse)


# ----------------------------------------------------------------------------------- OKX

OKX_OI = "https://www.okx.com/api/v5/public/open-interest"
OKX_INDEX = "https://www.okx.com/api/v5/market/index-tickers"


def okx(base: str) -> Source:
    family = f"{base}-USD"

    def parse(bodies: list[Any]) -> list[OptionOi]:
        oi_body, idx_body = bodies
        if not isinstance(oi_body, dict) or oi_body.get("code") != "0":
            msg = oi_body.get("msg") if isinstance(oi_body, dict) else "bad response"
            # 51000 "Parameter instFamily error": OKX lists no options for this coin.
            if isinstance(oi_body, dict) and oi_body.get("code") == "51000":
                raise NoOptions(base)
            raise ValueError(f"OKX: {msg}")
        idx = math.nan
        for x in idx_body.get("data") or [] if isinstance(idx_body, dict) else []:
            idx = _f(x.get("idxPx"))
        out: list[OptionOi] = []
        for x in oi_body.get("data") or []:
            # BTC-USD-261117-54000-C
            parts = str(x.get("instId", "")).split("-")
            if len(parts) != 5 or f"{parts[0]}-{parts[1]}" != family:
                continue
            ymd, strike, kind = parts[2], _f(parts[3]), _kind(parts[4])
            oi = _f(x.get("oiCcy"))
            if len(ymd) != 6 or not ymd.isdigit() or kind is None or not math.isfinite(oi):
                continue
            expiry = _ms(2000 + int(ymd[:2]), int(ymd[2:4]), int(ymd[4:]), 8)
            out.append(OptionOi("OKX", expiry, strike, kind, oi, idx))
        if not out:
            raise NoOptions(base)
        return out

    return Source(
        "OKX",
        [
            (OKX_OI, {"instType": "OPTION", "instFamily": family}),
            (OKX_INDEX, {"instId": family}),
        ],
        parse,
    )


# --------------------------------------------------------------------------------- Bybit

BYBIT = "https://api.bybit.com/v5/market/tickers"


def bybit(base: str) -> Source:
    """Bybit option tickers: ``BTC-26DEC25-100000-C`` (USDC) or with a ``-USDT`` suffix."""

    def parse(bodies: list[Any]) -> list[OptionOi]:
        (body,) = bodies
        if not isinstance(body, dict) or body.get("retCode") != 0:
            raise ValueError(f"Bybit: {body.get('retMsg') if isinstance(body, dict) else body}")
        out: list[OptionOi] = []
        for x in (body.get("result") or {}).get("list") or []:
            parts = str(x.get("symbol", "")).split("-")
            if len(parts) < 4 or parts[0] != base:
                continue
            expiry = _dmmmyy(parts[1])
            kind = _kind(parts[3])
            oi = _f(x.get("openInterest"))
            if expiry is None or kind is None or not math.isfinite(oi):
                continue
            out.append(
                OptionOi("BYBIT", expiry, _f(parts[2]), kind, oi, _f(x.get("underlyingPrice")))
            )
        if not out:
            raise NoOptions(base)
        return out

    return Source("BYBIT", [(BYBIT, {"category": "option", "baseCoin": base})], parse)


# --------------------------------------------------------------------------------- Delta

DELTA = "https://api.india.delta.exchange/v2/tickers"


def delta(base: str) -> Source:
    """Delta Exchange: ``C-BTC-63600-031226`` (DDMMYY); ``oi`` is in the base coin."""

    def parse(bodies: list[Any]) -> list[OptionOi]:
        (body,) = bodies
        if not isinstance(body, dict) or not body.get("success"):
            raise ValueError("Delta: bad response")
        out: list[OptionOi] = []
        for x in body.get("result") or []:
            parts = str(x.get("symbol", "")).split("-")
            if len(parts) != 4 or parts[1] != base:
                continue
            kind = _kind(parts[0])
            dmy = parts[3]
            oi = _f(x.get("oi"))
            if kind is None or len(dmy) != 6 or not dmy.isdigit() or not math.isfinite(oi):
                continue
            expiry = _ms(2000 + int(dmy[4:]), int(dmy[2:4]), int(dmy[:2]), 12)
            spot = _f(x.get("spot_price"))
            out.append(OptionOi("DELTA", expiry, _f(parts[2]), kind, oi, spot))
        if not out:
            raise NoOptions(base)
        return out

    return Source(
        "DELTA",
        [
            (
                DELTA,
                {"contract_types": "call_options,put_options", "underlying_asset_symbols": base},
            )
        ],
        parse,
    )


BUILDERS: dict[OptionVenue, Callable[[str], Source]] = {
    "DERIBIT": deribit,
    "OKX": okx,
    "BYBIT": bybit,
    "DELTA": delta,
}
