"""Response models. JSON is camelCase for the TypeScript client (``src/api/schema.ts`` is
generated from the OpenAPI document these produce: ``npm run api:types``)."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from greenmtm.strategy.spec import StrategySpec


class Out(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class PointOut(Out):
    time: int
    price: float
    label: str


class LineOut(Out):
    a: PointOut
    b: PointOut
    label: str


class CheckOut(Out):
    """One item of the setup checklist (``analysis/checklist.py``)."""

    id: Literal["location", "rsi", "volume", "vwap", "atr", "supertrend"]
    label: str
    passed: bool
    #: What was observed, e.g. "RSI 63" or "volume 2.1x average".
    detail: str


class RecordOut(Out):
    """A measured record: n resolved, wins (reached / held), Wilson 95% range, break-even rate."""

    n: int
    wins: int
    low: float
    high: float
    break_even: float


class FollowOut(Out):
    """The double confirmation (``analysis/follow_through.py``): 1st = 4+ checks, 2nd = a later
    close beyond the signal candle on 1.5x volume within 10 candles."""

    status: Literal["confirmed", "waiting", "lapsed", "invalid"]
    #: Signal candle high (long) / low (short): the close has to get beyond it.
    level: float
    #: Open time of the candle that confirmed or invalidated, if any.
    time: int | None = None
    close: float | None = None
    volume_x: float | None = None
    first: bool
    double: bool


class OutcomeOut(Out):
    """What happened next (``analysis/verify.py``): 1 ATR its way first (reached) or against
    first (failed); null while open."""

    outcome: Literal["reached", "failed"] | None = None
    bars: int


class VerificationOut(Out):
    """Every pattern on this chart measured against every candle (``analysis/verify.py``).
    ``wins`` = reached 1 ATR its way first; each record's ``break_even`` is after
    ``cost_pct`` round-trip costs."""

    patterns: RecordOut
    #: Key ``pattern|direction``.
    by_pattern: dict[str, RecordOut]
    #: Index = checklist score 0..6.
    by_score: list[RecordOut]
    first: RecordOut
    double: RecordOut
    baseline_long: RecordOut
    baseline_short: RecordOut
    candles: int
    open: int
    horizon: int
    move_atr: float
    #: Round-trip cost assumed (fraction of price).
    cost_pct: float


class ResearchGroupOut(Out):
    """One group of the pooled study (``research/pooled.py``): year 1, year 2 and both."""

    #: ``all``, ``first``, ``double``, ``score:<n>``, ``pattern:<id>|<direction>``,
    #: ``base:long``, ``base:short`` (controls).
    group: str
    y1: RecordOut
    y2: RecordOut
    all: RecordOut
    #: Year-1 one-sided exact binomial p-value vs the after-cost break-even (null = not tested).
    p_y1: float | None = None
    fdr_pass: bool
    verdict: Literal["edge", "inSampleOnly", "below", "tooFew", "noEdge", "control"]


class ResearchOut(Out):
    """The pooled study for one timeframe: every research coin, two years, split in halves."""

    tf: str
    #: ready = a stored study (``running`` may still be refreshing it); missing = none yet.
    state: Literal["ready", "missing"]
    #: Timeframe the background job is working on now, if any.
    running: str | None = None
    error: str | None = None
    #: Rule set the study was computed with, and whether it is the engine's current one.
    ruleset: str | None = None
    current: bool = True
    computed_at: int | None = None
    coins: list[str]
    failed: list[str]
    since: int | None = None
    split_at: int | None = None
    until: int | None = None
    days: int
    cost_pct: float
    move_atr: float
    horizon: int
    fdr_q: float
    min_n: int
    tested: int
    passed: int
    groups: list[ResearchGroupOut]


class ForwardCaseOut(Out):
    """One logged double confirmation (``forward/``), as frozen when its candle closed."""

    id: str
    symbol: str
    tf: str
    pattern: str
    direction: Literal["long", "short"]
    score: int
    signal_time: int
    #: When the follow-through candle closed, and when the engine logged it (lag = the gap).
    closed_at: int
    logged_at: int
    close: float
    level: float
    atr: float
    volume_x: float | None = None
    #: pending = not decided yet; open = neither side within the horizon (not counted).
    outcome: Literal["reached", "failed", "open", "pending"]
    bars: int | None = None
    #: Alert delivery: sent, failed, off (no Telegram set), late (found too late to alert).
    alert: Literal["sent", "failed", "off", "late"] | None = None


class ForwardRecordOut(Out):
    """Forward record of one timeframe vs the pooled backtest's double-confirmed record."""

    tf: str
    forward: RecordOut
    #: Logged but not counted: pending or open.
    other: int
    backtest: RecordOut | None = None
    backtest_verdict: str | None = None
    #: consistent = the backtest's rate is inside the forward Wilson range.
    compare: Literal["tooFew", "consistent", "worse", "better", "noBacktest"]


class ForwardOut(Out):
    """The forward log: every double confirmation as it happened, never edited."""

    #: False when the job is off (``GREENMTM_FORWARD=0``).
    running: bool
    ruleset: str
    #: When the log started for this rule set (nothing earlier is logged).
    started_at: int | None = None
    tfs: list[str]
    symbols: list[str]
    #: Per timeframe: last pass (ms) and newest candle seen (open time, ms).
    checked: dict[str, int]
    newest: dict[str, int]
    failed: dict[str, list[str]]
    error: str | None = None
    alerts: Literal["telegram", "off"]
    min_n: int
    records: list[ForwardRecordOut]
    cases: list[ForwardCaseOut]


class OccurrenceOut(Out):
    pattern: str
    direction: Literal["long", "short"]
    location: Literal["confluence", "zone", "orderBlock", "openSpace"]
    #: Open time of the confirmation candle (the pattern exists at its close).
    time: int
    start_time: int
    #: Close of the confirmation candle.
    close: float
    extreme: float
    points: list[PointOut]
    lines: list[LineOut]
    #: Checklist items passed, 0 to ``CatalogOut.max_score`` (an observation, not a probability).
    score: int
    checks: list[CheckOut]
    follow: FollowOut
    result: OutcomeOut
    #: Volume trend while a flag, triangle or wedge formed; information, not a check.
    formation_volume: Literal["falling", "rising"] | None = None


class ZoneOut(Out):
    kind: Literal["demand", "supply"]
    low: float
    high: float
    start_time: int
    formed_time: int
    end_time: int | None
    tests: int
    held: int
    departure_atr: float


class OrderBlockOut(Out):
    kind: Literal["bullish", "bearish"]
    low: float
    high: float
    time: int
    formed_time: int
    end_time: int | None
    mitigated_time: int | None
    broke: float


class FvgOut(Out):
    kind: Literal["bullish", "bearish"]
    low: float
    high: float
    time: int
    formed_time: int
    filled_time: int | None


class StructureOut(Out):
    kind: Literal["bos", "choch"]
    direction: Literal["up", "down"]
    level: float
    swing_time: int
    time: int


class CoverageOut(Out):
    first: int | None
    last: int | None
    count: int
    expected_last: int
    #: Closed candles the source has not delivered yet (0 = up to date).
    behind: int
    gaps: int
    rest_ok: bool


class AnalysisOut(Out):
    symbol: str
    tf: str
    zone_tf: str
    ruleset: str
    coverage: CoverageOut
    zone_coverage: CoverageOut
    occurrences: list[OccurrenceOut]
    zones: list[ZoneOut]
    order_blocks: list[OrderBlockOut]
    fvgs: list[FvgOut]
    structure: list[StructureOut]
    verification: VerificationOut


class ScannerItemOut(Out):
    symbol: str
    occurrence: OccurrenceOut


class ScannerOut(Out):
    ruleset: str
    tf: str
    zone_tf: str
    bars: int
    items: list[ScannerItemOut]
    failed: list[str]


class PatternOut(Out):
    id: str
    label: str
    kind: Literal["chart", "candlestick"]
    bias: Literal["long", "short", "either"]
    source: str
    summary: str


class CatalogOut(Out):
    ruleset: str
    patterns: list[PatternOut]
    #: Number of items in the setup checklist (the score's maximum).
    max_score: int
    timeframes: list[str]
    universe: list[str]


class CandlesOut(Out):
    symbol: str
    tf: str
    #: [open time, open, high, low, close, volume, taker buy volume (null: unknown)], closed
    #: candles, ascending. Taker buy is base volume bought by aggressive buyers (delta, CVD).
    candles: list[tuple[int, float, float, float, float, float, float | None]]
    coverage: CoverageOut


class HealthOut(Out):
    ok: bool
    ruleset: str


class DepthFeedOut(Out):
    state: Literal["connecting", "live", "down"]
    error: str | None
    #: Price levels in the synced book.
    levels: int
    #: When the feed last became live (ms), or null.
    since: int | None


class DepthColumnOut(Out):
    """Average resting notional (quote currency) per price bucket over one minute."""

    #: Minute open time, ms.
    time: int
    bucket: float
    mid: float
    samples: int
    #: [bucket index (price = index x bucket), notional], bids and asks apart.
    bids: list[tuple[int, float]]
    asks: list[tuple[int, float]]


class DepthOut(Out):
    symbol: str
    #: The analysis service is recording this symbol now.
    recording: bool
    #: Every symbol being recorded.
    symbols: list[str]
    retention_days: int
    feeds: dict[str, DepthFeedOut]
    columns: list[DepthColumnOut]


# ------------------------------------------------------------------ order flow (M10)


class FpBarOut(Out):
    """One footprint bar. Rows: [row bottom price, bid (sold), ask (bought), prints]."""

    t: int
    end: int
    o: float
    h: float
    l: float  # noqa: E741
    c: float
    volume: float
    delta: float
    #: Running delta's extremes inside the bar.
    dmax: float
    dmin: float
    trades: int
    #: Delta of big taker orders (top 1% of the day's sizes).
    big_delta: float
    poc: float
    rows: list[tuple[float, float, float, int]]
    #: Row bottoms flagged as buying / selling imbalances (diagonal ratio, volume floor).
    buy_imb: list[float]
    sell_imb: list[float]


class SessionOut(Out):
    start: int
    end: int
    poc: float
    vah: float
    val: float
    high: float
    low: float
    hvn: list[float]
    lvn: list[float]
    ib_high: float | None
    ib_low: float | None
    singles: list[tuple[float, float]]
    complete: bool
    state: Literal["balance", "imbalanceUp", "imbalanceDown", "unknown"]
    reason: str
    #: [row bottom price, volume] for the histogram (sent for the last sessions only).
    rows: list[tuple[float, float]]


class StackOut(Out):
    t: int
    direction: Literal["long", "short"]
    low: float
    high: float
    #: Bar time that traded through the zone, or null while it holds.
    broken: int | None


class FlowSignalOut(Out):
    kind: Literal[
        "absorption",
        "absorptionRetest",
        "exhaustion",
        "stackedImbalance",
        "trapped",
        "divergence",
        "failedAuction",
    ]
    direction: Literal["long", "short"]
    #: Bar the signal describes, and the bar at whose close it is known (open times).
    t: int
    known: int
    price: float
    low: float
    high: float
    detail: str


class BigTradeOut(Out):
    t: int
    price: float
    qty: float
    direction: Literal["long", "short"]
    low: float
    high: float
    where: Literal["high", "low", "body", "upperWick", "lowerWick"]


class ModelCheckOut(Out):
    id: Literal["context", "arrival", "reaction", "invalidation"]
    passed: bool
    detail: str


class ConfirmationOut(Out):
    t: int
    known: int
    direction: Literal["long", "short"]
    level_kind: str
    level_label: str
    level_price: float
    checks: list[ModelCheckOut]
    #: Checks passed in order (0-4); 4 = confirmed.
    score: int
    entry: float | None
    stop: float | None
    outcome: Literal["win", "loss", "open"] | None


class GapCandleOut(Out):
    """A candle for an interval with no ticks yet (display only, no footprint, never analysed).
    ``delta`` is the exact taker delta from Binance klines; None when the source has none."""

    t: int
    end: int
    o: float
    h: float
    l: float  # noqa: E741
    c: float
    volume: float
    delta: float | None


class BackfillOut(Out):
    """Today's missing ticks downloading from Binance REST (before the recorder started)."""

    state: Literal["running", "done", "failed"]
    #: Share of [start, end) covered so far (0-1).
    progress: float
    start: int
    end: int
    error: str | None


class OrderflowOut(Out):
    symbol: str
    bar_type: Literal["1m", "5m", "15m", "30m", "1h", "vol"]
    step: float
    tick: float
    bar_volume: float
    ruleset: str
    #: Days in the analysis (ISO dates) and those still downloading from the archive.
    days: list[str]
    pending: list[str]
    #: Today comes from the live recorder (since the service started).
    recording: bool
    bars: list[FpBarOut]
    sessions: list[SessionOut]
    composite: SessionOut | None
    naked_pocs: list[tuple[float, int]]
    stacks: list[StackOut]
    signals: list[FlowSignalOut]
    big_trades: list[BigTradeOut]
    confirmations: list[ConfirmationOut]
    record: RecordOut
    baseline: RecordOut
    by_level: dict[str, RecordOut]
    #: Candles for the hours with no ticks yet (today before the recorder started), their
    #: source, and whether they are still being fetched. Display only.
    gap_candles: list[GapCandleOut] = []
    gap_source: Literal["binance", "okx"] | None = None
    gap_pending: bool = False
    backfill: BackfillOut | None = None
    #: Newest trade in this response (ms): the page adds its own live trades after it.
    as_of: int = 0


# Multi-venue flow (feeds/) ------------------------------------------------------------

FlowVenue = Literal["BINANCE", "OKX", "BYBIT", "COINBASE", "DELTA"]


class FlowFeedOut(Out):
    """One socket or REST poll of a venue (e.g. Bybit "perp")."""

    name: str
    state: Literal["connecting", "live", "down"]
    error: str | None = None
    since: int
    messages: int
    #: When this process last read a message from it (ms), 0 = never.
    last: int


class FlowVenueOut(Out):
    venue: FlowVenue
    feeds: list[FlowFeedOut]
    #: Exchange event time to this engine, ms (median and 95th percentile of recent trades).
    latency_p50: float | None = None
    latency_p95: float | None = None
    oi_usd: float | None = None
    oi_t: int | None = None
    funding_pct: float | None = None
    next_funding: int | None = None
    spot_px: float | None = None
    perp_px: float | None = None


class FlowMinuteOut(Out):
    """Taker flow of one venue and market over one bucket (``step`` minutes), USD notional."""

    t: int
    venue: FlowVenue
    market: Literal["SPOT", "FUT"]
    buy: float
    sell: float
    big_buy: float
    big_sell: float
    n: int
    close: float | None = None
    oi: float | None = None
    funding: float | None = None


class FlowLiqOut(Out):
    t: int
    venue: FlowVenue
    px: float
    usd: float
    #: The position force-closed ("long" = a forced sell).
    side: Literal["long", "short"]


class FlowOut(Out):
    symbol: str
    base: str
    collecting: bool
    coins: list[str]
    step: int
    retention_days: int
    venues: list[FlowVenueOut]
    minutes: list[FlowMinuteOut]
    liquidations: list[FlowLiqOut]
    as_of: int


# Options call / put walls (options/) ---------------------------------------------------

OptionVenueId = Literal["DERIBIT", "OKX", "BYBIT", "DELTA"]


class OptionStrikeOut(Out):
    """Open interest at one strike, every venue and expiry in the window added (USD = base
    units x spot)."""

    strike: float
    call_usd: float
    put_usd: float


class OptionVenueOut(Out):
    venue: OptionVenueId
    #: "none" = the venue lists no options for this coin.
    state: Literal["connecting", "live", "error", "none"]
    error: str | None = None
    #: When its rows were fetched (ms), 0 = never.
    t: int
    #: Listed options with open interest, inside the window.
    instruments: int
    call_usd: float
    put_usd: float


class OptionWallPointOut(Out):
    """One recorded snapshot of the walls (the engine polls once a minute)."""

    t: int
    spot: float
    call_wall: float | None = None
    put_wall: float | None = None


class OptionsOut(Out):
    symbol: str
    base: str
    collecting: bool
    coins: list[str]
    expiry: Literal["all", "next", "7d", "30d"]
    #: Snapshot time (ms); null until the first poll finishes.
    t: int | None = None
    #: Median underlying of the nearest expiry, across venues.
    spot: float | None = None
    #: The nearest open expiry (ms) and how many expiries are listed.
    next_expiry: int | None = None
    expiries: int
    call_wall: float | None = None
    call_wall_usd: float
    put_wall: float | None = None
    put_wall_usd: float
    call_usd: float
    put_usd: float
    #: Put / call open interest (null when there is no call open interest).
    put_call: float | None = None
    strikes: list[OptionStrikeOut]
    venues: list[OptionVenueOut]
    history: list[OptionWallPointOut]
    poll_s: float


class WallTouchOut(Out):
    t: int
    side: Literal["call", "put"]
    level: float
    #: The options wall (true) or another round level (the control).
    wall: bool
    #: Held = moved 1 ATR back away first; broke = 1 ATR through first; null = unresolved.
    outcome: Literal["held", "broke"] | None = None


class WallRecordOut(Out):
    """How price behaved at the walls (``analysis/wall_record.py``). ``wins`` = held."""

    symbol: str
    expiry: Literal["all", "next", "7d", "30d"]
    walls: RecordOut
    controls: RecordOut
    call: RecordOut
    put: RecordOut
    #: Unresolved wall touches (still open or neither side reached within the horizon).
    open: int
    #: 5m bars measured (a fresh wall snapshot known), and the span covered (ms).
    bars: int
    since: int | None = None
    until: int | None = None
    #: The newest wall touches, newest first (at most 50).
    touches: list[WallTouchOut]
    ruleset: str


# -- Strategy optimizer (``optimize/``) ---------------------------------------------------------


class In(BaseModel):
    """Request bodies: camelCase JSON, unknown fields refused."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


class AccountIn(In):
    capital: float = 1000.0
    sizing: Literal["risk", "fraction", "notional"] = "risk"
    risk_pct: float = 1.0
    fraction_pct: float = 20.0
    notional: float = 200.0
    max_positions: int = 5
    max_exposure_pct: float = 300.0
    max_open_risk_pct: float = 5.0
    leverage: float = 5.0
    compounding: bool = True
    fee_pct: float = 0.05
    slippage_pct: float = 0.02
    funding: bool = True
    min_notional: float = 5.0


class SpecIn(In):
    """An experiment to run: the parameter ranges, the account, the coins and the window."""

    name: str = ""
    ema: list[tuple[int, int]]
    tf: list[Literal["5m", "15m", "30m", "1h", "2h", "4h", "1d"]]
    angle: list[float]
    angle_lb: list[int]
    rr: list[float | None]
    atr: list[int]
    mult: list[float]
    stop: list[Literal["ref", "atr", "trail"]]
    window: int = 10
    account: AccountIn
    symbols: list[str]
    #: Whole UTC days ending at yesterday's midnight (ignored when since and until are given).
    days: int = 365
    since: int | None = None
    until: int | None = None
    is_fraction: float = 0.7


class AccountOut(Out):
    capital: float
    sizing: Literal["risk", "fraction", "notional"]
    risk_pct: float
    fraction_pct: float
    notional: float
    max_positions: int
    max_exposure_pct: float
    max_open_risk_pct: float
    leverage: float
    compounding: bool
    fee_pct: float
    slippage_pct: float
    funding: bool
    min_notional: float


class SpecOut(Out):
    ema: list[tuple[int, int]]
    tf: list[str]
    angle: list[float]
    angle_lb: list[int]
    rr: list[float | None]
    atr: list[int]
    mult: list[float]
    stop: list[str]
    window: int
    account: AccountOut
    symbols: list[str]
    since: int
    until: int
    is_fraction: float
    version: str


class AxisOut(Out):
    """One axis of the grid: its id, the dimension it belongs to and its value labels."""

    id: Literal["ema", "tf", "angle", "angle_lb", "rr", "atr", "mult", "stop"]
    dimension: str
    label: str
    values: list[str]


class CountOut(Out):
    total: int
    #: Distinct tests (identical configurations run once).
    distinct: int
    axes: list[AxisOut]


class ExperimentOut(Out):
    id: str
    name: str
    created_at: int
    status: Literal["queued", "running", "paused", "cancelled", "done", "failed"]
    total: int
    done: int
    fingerprint: str | None = None
    started_at: int | None = None
    finished_at: int | None = None
    seconds: float
    error: str | None = None
    #: Live progress while running: data = downloading / checking data, running = testing.
    phase: str | None = None
    message: str | None = None
    rate: float | None = None
    eta_s: float | None = None
    spec: SpecOut


class OptimizerOut(Out):
    """Defaults for the setup form, the limits and every experiment (newest first)."""

    defaults: SpecOut
    universe: list[str]
    timeframes: list[str]
    max_combinations: int
    workers: int
    experiments: list[ExperimentOut]


class MetricOut(Out):
    key: str
    label: str
    #: Which way is better (colour scales and rankings follow it).
    better: Literal["high", "low"]
    unit: str


class ResultsOut(Out):
    """Every configuration's figures as columns in grid order (null = not run yet)."""

    id: str
    total: int
    done: int
    distinct: int
    axes: list[AxisOut]
    metrics: list[MetricOut]
    columns: dict[str, list[float | None]]
    #: Indices ranked by net profit (30+ trades) and by robustness score (top 25 each).
    best: list[int]
    robust: list[int]
    min_trades: int
    #: Sharpe a lucky best of this many trials would show (annualised), for the deflated Sharpe.
    luck_sharpe: float


class GroupOut(Out):
    name: str
    trades: int
    net: float
    win_rate: float
    wr_low: float
    wr_high: float
    pf: float
    expectancy_r: float


class MonthOut(Out):
    month: str
    ret_pct: float
    pnl: float
    trades: int


class TradeOut(Out):
    coin: str
    side: Literal["long", "short"]
    signal_time: int
    entry_time: int
    exit_time: int
    entry: float
    exit: float
    qty: float
    notional: float
    pnl: float
    fees: float
    funding: float
    r: float
    mfe_r: float
    mae_r: float
    reason: Literal["ref", "stop", "trail", "target", "end", "exit", "time"]
    regime: str


class NeighbourOut(Out):
    index: int
    axis: str
    value: str
    net_pct: float | None = None
    max_dd_pct: float | None = None
    pf: float | None = None
    trades: float | None = None
    robust: float | None = None


class ConfigOut(Out):
    """One configuration in full: its figures, robustness, neighbours and the simulated account."""

    index: int
    label: str
    values: dict[str, str]
    figures: dict[str, float | None]
    neighbours: list[NeighbourOut]
    times: list[int]
    equity: list[float]
    drawdown: list[float]
    positions: list[float]
    margin_pct: list[float]
    exposure_pct: list[float]
    months: list[MonthOut]
    coins: list[GroupOut]
    sides: list[GroupOut]
    regimes: list[GroupOut]
    reasons: dict[str, int]
    skipped: dict[str, int]
    trades: list[TradeOut]
    trades_total: int
    split: int


# -- walk-forward matrix + Monte Carlo (optimize/walkforward.py, optimize/montecarlo.py) ----------


class WalkForwardIn(In):
    """``fitness`` picks the configuration on each in-sample part: best Sharpe, best return, or
    best median Sharpe of itself and its neighbours (plateau)."""

    fitness: Literal["sharpe", "net", "plateau"] = "sharpe"
    runs: list[int] | None = None
    oos_pcts: list[int] | None = None
    min_trades: int = 20


class WfSegmentOut(Out):
    is_from: int
    is_to: int
    oos_from: int
    oos_to: int
    #: The configuration chosen on the in-sample part (null: none traded enough).
    index: int | None = None
    label: str | None = None
    is_sharpe: float
    is_net_pct: float
    oos_net_pct: float
    oos_trades: int


class WfCellOut(Out):
    runs: int
    oos_pct: int
    is_days: int
    oos_days: int
    net_pct: float
    cagr_pct: float
    max_dd_pct: float
    sharpe: float
    #: Out-of-sample pace as % of the in-sample pace (annualised); null when IS lost.
    wfe_pct: float | None = None
    profitable_runs_pct: float
    trades: float
    #: A typical qualifying configuration over the same out-of-sample parts.
    base_net_pct: float
    passed: bool
    segments: list[WfSegmentOut]
    curve_times: list[int]
    curve_equity: list[float]


class WalkForwardOut(Out):
    status: Literal["none", "queued", "running", "done", "failed"]
    message: str = ""
    error: str | None = None
    fitness: str | None = None
    runs: list[int] = []
    oos_pcts: list[int] = []
    min_trades: int = 20
    pass_wfe_pct: float = 50.0
    pass_runs_pct: float = 50.0
    #: Rows = runs, columns = OOS shares; null = segments too short to test.
    cells: list[list[WfCellOut | None]] = []
    passed: int = 0
    tested: int = 0
    finished_at: int | None = None


class McStatOut(Out):
    p5: float
    p25: float
    p50: float
    p75: float
    p95: float


class McTestOut(Out):
    key: str
    label: str
    net_pct: McStatOut
    max_dd_pct: McStatOut
    #: Share of simulations that lost money / hit the ruin drawdown.
    p_loss: float
    p_ruin: float


class MonteCarloOut(Out):
    """Trades compounded one after another (concurrent positions ignored): an approximation."""

    index: int
    trades: int
    sims: int
    seed: int
    skip_pct: float
    ruin_dd_pct: float
    base_net_pct: float
    base_max_dd_pct: float
    tests: list[McTestOut]
    #: Equity percentiles by trade number for the bootstrap (keys p5 … p95 and base).
    fan_x: list[int]
    fan: dict[str, list[float]]


# -- Strategy Lab (strategy/) -------------------------------------------------------------------


class SearchIn(In):
    method: Literal["grid", "random"] = "grid"
    samples: int = 500
    seed: int = 7


class LabRunIn(In):
    """A strategy spec to run (``strategy/spec.py``: snake_case, as stored) with the account,
    coins, window and search."""

    name: str = ""
    spec: StrategySpec
    account: AccountIn = AccountIn()
    symbols: list[str]
    days: int = 365
    since: int | None = None
    until: int | None = None
    is_fraction: float = 0.7
    search: SearchIn = SearchIn()
    #: The research question the trials count towards (default: the spec's id).
    question: str = ""


class FeatureArgOut(Out):
    name: str
    kind: Literal["int", "float", "source", "feature"]
    default: float | str | None = None
    lo: float
    hi: float


class FeatureTypeOut(Out):
    type: str
    label: str
    args: list[FeatureArgOut]
    outputs: list[str]
    price: bool


class TemplateOut(Out):
    id: str
    name: str
    description: str
    #: The template's StrategySpec (snake_case JSON).
    spec: dict[str, Any]


class LabParamOut(Out):
    name: str
    label: str
    values: list[str]
    numeric: bool


class LabCountOut(Out):
    total: int
    valid: int
    distinct: int
    #: Distinct tests this search will run (all of them for a grid).
    to_run: int
    params: list[LabParamOut]
    timeframes: list[str]
    #: Tries already in the ledger for this question, and the count after this run.
    ledger_trials: int
    trials_after: int
    #: Roughly the best annualised Sharpe luck alone gives after this many tries (an estimate
    #: before running: Sharpe variance assumed 1 / days unless the ledger has a measured one).
    luck_sharpe: float
    question: str


class LabExperimentOut(Out):
    id: str
    name: str
    created_at: int
    status: Literal["queued", "running", "paused", "cancelled", "done", "failed"]
    total: int
    done: int
    fingerprint: str | None = None
    started_at: int | None = None
    finished_at: int | None = None
    seconds: float
    error: str | None = None
    phase: str | None = None
    message: str | None = None
    rate: float | None = None
    eta_s: float | None = None
    robustness: Literal["none", "queued", "running", "done", "failed"] = "none"
    strategy: str
    question: str
    method: str
    symbols: list[str]
    since: int
    until: int
    #: The experiment's StrategySpec, account and search (snake_case JSON, as stored).
    config: dict[str, Any]


class QuestionOut(Out):
    id: str
    trials: int


class LabOut(Out):
    templates: list[TemplateOut]
    features: list[FeatureTypeOut]
    prices: list[str]
    universe: list[str]
    timeframes: list[str]
    defaults: AccountOut
    max_combinations: int
    workers: int
    experiments: list[LabExperimentOut]
    questions: list[QuestionOut]


class LabRowOut(Out):
    index: int
    label: str
    values: list[str]
    #: Grid cells sharing this test (identical configurations).
    copies: int
    sharpe: float
    net_pct: float
    max_dd_pct: float
    pf: float
    trades: float
    win_rate: float
    oos_net_pct: float
    plateau: float | None = None


class LabResultsOut(Out):
    id: str
    total: int
    done: int
    tests: int
    params: list[LabParamOut]
    sort: str
    rows: list[LabRowOut]


class LabSliceOut(Out):
    x: LabParamOut
    y: LabParamOut
    metric: str
    agg: Literal["median", "max", "mean"]
    #: cells[x][y]; null = not run (or invalid).
    cells: list[list[float | None]]
    best_index: int | None = None


class VerdictOut(Out):
    key: str
    status: Literal["pass", "warn", "fail", "info"]
    title: str
    text: str


class DsrOut(Out):
    basis: str
    trials: float
    sr0: float
    dsr: float | None = None


class TrialsOut(Out):
    run: int
    ledger: int
    effective: float
    mean_correlation: float
    sharpe_variance: float


class PboOut(Out):
    pbo: float
    blocks: int
    combinations: int
    configs: int
    median_rank_pct: float
    oos_loss_pct: float


class SpaOut(Out):
    p_value: float
    statistic: float
    configs: int
    reps: int
    best_excess_ann_pct: float
    beating: int


class LabWfOut(Out):
    passed: int
    tested: int
    fitness: str
    pass_wfe_pct: float
    pass_runs_pct: float


class PlateauOut(Out):
    best_sharpe: float
    best_neighbour_median: float | None = None
    plateau_sharpe: float
    neighbours: int
    edges: list[str]


class StressOut(Out):
    net_pct: float
    sharpe: float
    max_dd_pct: float
    trades: float


class LabQuestionOut(Out):
    id: str
    trials: int
    experiments: int
    since: int | None = None


class RobustnessOut(Out):
    best_index: int
    best_label: str
    plateau_index: int
    plateau_label: str
    best: dict[str, float]
    trials: TrialsOut
    dsr: list[DsrOut]
    pbo: PboOut | None = None
    spa_cash: SpaOut | None = None
    spa_basket: SpaOut | None = None
    walkforward: LabWfOut
    plateau: PlateauOut
    stress: StressOut | None = None
    verdicts: list[VerdictOut]
    edge: bool
    question: LabQuestionOut
    seconds: float


class LabRobustnessOut(Out):
    status: Literal["none", "queued", "running", "done", "failed"]
    error: str | None = None
    result: RobustnessOut | None = None


class LabConfigOut(Out):
    index: int
    label: str
    values: dict[str, str]
    figures: dict[str, float | None]
    stressed: dict[str, float]
    times: list[int]
    equity: list[float]
    drawdown: list[float]
    months: list[MonthOut]
    coins: list[GroupOut]
    sides: list[GroupOut]
    regimes: list[GroupOut]
    reasons: dict[str, int]
    skipped: dict[str, int]
    trades: list[TradeOut]
    trades_total: int
    split: int
    monte_carlo: list[McTestOut]
