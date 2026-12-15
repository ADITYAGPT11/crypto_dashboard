"""Server-side alerts for double confirmations (Phase 4), Telegram only for now.

The bot token and chat id come from the environment (``GREENMTM_TELEGRAM_TOKEN``,
``GREENMTM_TELEGRAM_CHAT``), never from git, the API or the page. The token is part of
Telegram's URL, so it is redacted from httpx's request log and never put in an error.

Every message names the case, the pooled backtest's record for it, the forward record so far
and says plainly that it is an observation, not a trade signal.
"""

from __future__ import annotations

import logging
import math
import re
import time
from typing import Protocol

import httpx

from greenmtm.analysis.catalog import CATALOG
from greenmtm.analysis.confirmation import Record
from greenmtm.forward.store import Case

_LABELS = {p.id: p.label for p in CATALOG}
_BOT = re.compile(r"/bot[^/\s]+/")


class _Redact(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        if "/bot" in msg:
            record.msg = _BOT.sub("/bot<redacted>/", msg)
            record.args = None
        return True


logging.getLogger("httpx").addFilter(_Redact())


class AlertError(Exception):
    """Delivery failed. The text never contains the token."""


class Notifier(Protocol):
    @property
    def name(self) -> str: ...

    def send(self, text: str) -> None: ...


class Telegram:
    name = "telegram"

    def __init__(self, token: str, chat: str, client: httpx.Client | None = None) -> None:
        self._token = token
        self._chat = chat
        self._client = client or httpx.Client(timeout=10)

    def send(self, text: str) -> None:
        url = f"https://api.telegram.org/bot{self._token}/sendMessage"
        try:
            r = self._client.post(
                url, data={"chat_id": self._chat, "text": text, "disable_web_page_preview": "true"}
            )
        except httpx.HTTPError as err:
            raise AlertError(type(err).__name__) from None
        if r.status_code != 200:
            raise AlertError(f"HTTP {r.status_code}")


def _pct(r: Record) -> str:
    return f"{100 * r.wins / r.n:.0f}% ({100 * r.low:.0f}-{100 * r.high:.0f}%, n {r.n})"


def price_text(x: float) -> str:
    """Five significant digits, never scientific (61480, 3512.4, 0.000012300)."""
    if x == 0 or not math.isfinite(x):
        return f"{x:g}"
    return f"{x:.{max(0, 4 - math.floor(math.log10(abs(x))))}f}"


def message(
    c: Case, backtest: Record | None, verdict: str | None, forward: Record, other: int
) -> str:
    arrow = "▲" if c.long else "▼"
    side = "above" if c.long else "below"
    when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(c.closed_at / 1000))
    vol = f" on {c.volume_x:.1f}x volume" if c.volume_x else ""
    lines = [
        "GreenMTM · double confirmation (an observation, not a trade signal)",
        f"{c.symbol} {c.tf} · {arrow} {_LABELS.get(c.pattern, c.pattern)} ({c.direction})"
        f" · {c.score}/6 checks",
        f"Closed {price_text(c.close)} {side} {price_text(c.level)}{vol} · {when}",
    ]
    if backtest is not None and backtest.n:
        lines.append(
            f"Backtest, double confirmed {c.tf} (pooled, 10 coins, 2 years): {_pct(backtest)};"
            f" break-even after costs {100 * backtest.break_even:.0f}%"
            + (f"; verdict: {verdict}" if verdict else "")
        )
    else:
        lines.append(f"Backtest, double confirmed {c.tf}: not computed yet")
    pend = f", {other} not decided" if other else ""
    lines.append(
        f"Forward log, double confirmed {c.tf}: {forward.wins} of {forward.n} reached{pend}"
        + (" (too few to judge)" if forward.n < 30 else "")
    )
    lines.append("Rule: 1 ATR its way before 1 ATR against, within 20 candles. No edge measured.")
    return "\n".join(lines)
