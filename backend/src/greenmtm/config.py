"""Settings from environment variables. Market data is public; the only secret is the optional
Telegram bot token (environment only, never in git, never in ``repr`` or the API)."""

from __future__ import annotations

import contextlib
import os
from dataclasses import dataclass, field
from pathlib import Path

from greenmtm.common.timeframes import Timeframe, parse_timeframe
from greenmtm.common.universe import RESEARCH_UNIVERSE, is_canonical


def _universe() -> tuple[str, ...]:
    raw = os.environ.get("GREENMTM_UNIVERSE", "")
    picked = tuple(s.strip().upper() for s in raw.split(",") if s.strip())
    return tuple(s for s in picked if is_canonical(s)) or RESEARCH_UNIVERSE


def _forward_tfs() -> tuple[Timeframe, ...]:
    raw = os.environ.get("GREENMTM_FORWARD_TFS", "15m,1h,4h,1d")
    out: list[Timeframe] = []
    for part in raw.split(","):
        with contextlib.suppress(ValueError):
            out.append(parse_timeframe(part.strip()))
    return tuple(dict.fromkeys(out))


def _depth_symbols() -> tuple[str, ...]:
    raw = os.environ.get("GREENMTM_DEPTH_SYMBOLS", "BTC-USDT,ETH-USDT")
    picked = tuple(s.strip().upper() for s in raw.split(",") if s.strip())
    return tuple(s for s in picked if is_canonical(s))


@dataclass(frozen=True, slots=True)
class Settings:
    db_path: Path = field(
        default_factory=lambda: Path(os.environ.get("GREENMTM_DB", "data/greenmtm.sqlite3"))
    )
    #: Days of history ``greenmtm backfill`` downloads.
    history_days: int = field(
        default_factory=lambda: int(os.environ.get("GREENMTM_HISTORY_DAYS", "730"))
    )
    universe: tuple[str, ...] = field(default_factory=_universe)
    #: Record order-book depth (heatmap history) inside the API process.
    record_depth: bool = field(
        default_factory=lambda: os.environ.get("GREENMTM_DEPTH_RECORD", "1") != "0"
    )
    #: Symbols recorded from the start (the chart can add a few more while it runs).
    depth_symbols: tuple[str, ...] = field(default_factory=_depth_symbols)
    #: Days of depth history kept.
    depth_days: int = field(default_factory=lambda: int(os.environ.get("GREENMTM_DEPTH_DAYS", "7")))
    #: Record live taker trades (today's footprint) inside the API process.
    record_trades: bool = field(
        default_factory=lambda: os.environ.get("GREENMTM_TRADES_RECORD", "1") != "0"
    )
    #: Days of tick history the order-flow analysis loads (composite profile + record).
    orderflow_days: int = field(
        default_factory=lambda: int(os.environ.get("GREENMTM_ORDERFLOW_DAYS", "12"))
    )
    host: str = field(default_factory=lambda: os.environ.get("GREENMTM_HOST", "127.0.0.1"))
    port: int = field(default_factory=lambda: int(os.environ.get("GREENMTM_PORT", "8000")))
    #: Collect every venue's public trades, liquidations, OI and funding (feeds/) in the API.
    record_flow: bool = field(
        default_factory=lambda: os.environ.get("GREENMTM_FLOW_RECORD", "1") != "0"
    )
    #: Days of per-minute venue flow and liquidations kept.
    flow_days: int = field(default_factory=lambda: int(os.environ.get("GREENMTM_FLOW_DAYS", "30")))
    #: Keep the pooled study (research/) fresh in the background of the API.
    research: bool = field(default_factory=lambda: os.environ.get("GREENMTM_RESEARCH", "1") != "0")
    #: Days of candles the pooled study covers (split in two halves).
    research_days: int = field(
        default_factory=lambda: int(os.environ.get("GREENMTM_RESEARCH_DAYS", "730"))
    )
    #: Poll every venue's options open interest (call / put walls, options/) in the API.
    record_options: bool = field(
        default_factory=lambda: os.environ.get("GREENMTM_OPTIONS_RECORD", "1") != "0"
    )
    #: Days of call / put wall snapshots kept.
    options_days: int = field(
        default_factory=lambda: int(os.environ.get("GREENMTM_OPTIONS_DAYS", "30"))
    )
    #: Log every double confirmation as it happens (forward/), inside the API process.
    forward: bool = field(default_factory=lambda: os.environ.get("GREENMTM_FORWARD", "1") != "0")
    #: Timeframes the forward log watches (every coin of ``universe``).
    forward_tfs: tuple[Timeframe, ...] = field(default_factory=_forward_tfs)
    #: Telegram bot token and chat id for alerts; both unset = alerts off. Secret: env only.
    telegram_token: str = field(
        default_factory=lambda: os.environ.get("GREENMTM_TELEGRAM_TOKEN", ""), repr=False
    )
    telegram_chat: str = field(
        default_factory=lambda: os.environ.get("GREENMTM_TELEGRAM_CHAT", ""), repr=False
    )
    #: Run optimizer experiments (optimize/) in the background of the API.
    optimize: bool = field(default_factory=lambda: os.environ.get("GREENMTM_OPTIMIZE", "1") != "0")
    #: Worker processes for optimizer backtests (0 = CPU count - 1).
    optimize_workers: int = field(
        default_factory=lambda: int(os.environ.get("GREENMTM_OPTIMIZE_WORKERS", "0"))
    )
