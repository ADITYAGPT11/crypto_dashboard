"""FastAPI app: ``/api/v1/...``. Read-only market analysis; no orders, no keys."""

from __future__ import annotations

import contextlib
import logging
from collections.abc import AsyncGenerator, Callable
from typing import Annotated

from fastapi import APIRouter, FastAPI, HTTPException, Query, Response, WebSocket
from fastapi.middleware.gzip import GZipMiddleware

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.options import Expiry
from greenmtm.analysis.orderflow import Params as FlowParams
from greenmtm.api import (
    flow_service,
    forward_service,
    optimize_service,
    options_service,
    research_service,
)
from greenmtm.api.orderflow_service import OrderflowService
from greenmtm.api.schemas import (
    AnalysisOut,
    CandlesOut,
    CatalogOut,
    ConfigOut,
    CountOut,
    DepthColumnOut,
    DepthFeedOut,
    DepthOut,
    ExperimentOut,
    FlowOut,
    ForwardOut,
    HealthOut,
    MonteCarloOut,
    OptimizerOut,
    OptionsOut,
    OrderflowOut,
    ResearchOut,
    ResultsOut,
    ScannerOut,
    SpecIn,
    WalkForwardIn,
    WalkForwardOut,
    WallRecordOut,
)
from greenmtm.api.service import BadRequest, Service, now_ms
from greenmtm.common.series import Series
from greenmtm.common.timeframes import Timeframe, parse_timeframe
from greenmtm.common.universe import is_canonical
from greenmtm.config import Settings
from greenmtm.depth.recorder import DepthRecorder
from greenmtm.feeds.collector import FlowCollector
from greenmtm.feeds.store import FlowStore
from greenmtm.forward.alerts import Telegram
from greenmtm.forward.job import ForwardJob
from greenmtm.forward.store import ForwardStore
from greenmtm.optimize.data import OptData
from greenmtm.optimize.portfolio import AccountError
from greenmtm.optimize.runner import OptimizerRunner
from greenmtm.optimize.space import SpaceError
from greenmtm.optimize.store import OptStore
from greenmtm.options.collector import OptionsCollector
from greenmtm.options.record import WallRecords
from greenmtm.options.store import OptionsStore
from greenmtm.orderflow.backfill import TickBackfill
from greenmtm.orderflow.footprint import BAR_MINUTES, BarType
from greenmtm.orderflow.gapfill import GapFiller
from greenmtm.orderflow.recorder import TradeRecorder
from greenmtm.orderflow.ticks import BinanceTickArchive
from greenmtm.research.job import ResearchJob
from greenmtm.research.store import ResearchStore

log = logging.getLogger(__name__)


def _tf(value: str) -> Timeframe:
    try:
        return parse_timeframe(value)
    except ValueError as err:
        raise HTTPException(422, str(err)) from err


def _symbol(value: str) -> str:
    s = value.upper()
    if not is_canonical(s):
        raise HTTPException(422, "symbol must be BASE-QUOTE, e.g. BTC-USDT")
    return s


def create_app(
    settings: Settings | None = None,
    service: Service | None = None,
    recorder: DepthRecorder | None = None,
    orderflow: OrderflowService | None = None,
    collector: FlowCollector | None = None,
    options: OptionsCollector | None = None,
    wall_records: WallRecords | None = None,
    research: ResearchJob | None = None,
    forward_job: ForwardJob | None = None,
    optimizer: OptimizerRunner | None = None,
) -> FastAPI:
    settings = settings or Settings()
    svc = service or Service(settings)
    depth = recorder
    if depth is None and settings.record_depth:
        depth = DepthRecorder(svc.store, settings.depth_symbols, retention_days=settings.depth_days)
    flow = orderflow
    if flow is None:
        trades = (
            TradeRecorder(settings.depth_symbols, store=settings.db_path.parent / "trades")
            if settings.record_trades
            else None
        )
        backfill = TickBackfill(trades) if trades else None
        flow = OrderflowService(
            settings.db_path.parent / "orderflow",
            BinanceTickArchive(),
            trades,
            history_days=settings.orderflow_days,
            gaps=GapFiller(),
            backfill=backfill,
        )

    feeds = collector
    if feeds is None and settings.record_flow:
        bases = tuple(dict.fromkeys(s.split("-")[0] for s in settings.depth_symbols))
        feeds = FlowCollector(FlowStore(svc.store), bases, retention_days=settings.flow_days)

    opts = options
    if opts is None and settings.record_options:
        bases = tuple(dict.fromkeys(s.split("-")[0] for s in settings.depth_symbols))
        opts = OptionsCollector(
            OptionsStore(svc.store), bases, retention_days=settings.options_days
        )
    records = wall_records
    if records is None and opts is not None and opts.store is not None:
        records = WallRecords(opts.store)

    studies = research.store if research is not None else ResearchStore(svc.store)
    job = research
    if job is None and settings.research:
        job = ResearchJob(studies, settings.db_path, settings.universe, settings.research_days)

    fwd_store = forward_job.store if forward_job is not None else ForwardStore(svc.store)
    fwd = forward_job
    if fwd is None and settings.forward:

        def load(sym: str, t: Timeframe, since: int, now: int) -> Series:
            svc.history.ensure(sym, t, since, now)
            return svc.history.load(sym, t, since, now)

        telegram = (
            Telegram(settings.telegram_token, settings.telegram_chat)
            if settings.telegram_token and settings.telegram_chat
            else None
        )
        fwd = ForwardJob(
            fwd_store, studies, load, settings.universe, settings.forward_tfs, telegram
        )

    opt = optimizer or OptimizerRunner(
        OptStore(svc.store),
        OptData(svc.store, svc.history),
        settings.db_path,
        settings.optimize_workers or None,
    )

    @contextlib.asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
        if settings.optimize and optimizer is None:
            opt.start()
        if job and research is None:
            job.start()
        if fwd and forward_job is None:
            fwd.start()
        if depth:
            await depth.start()
        if flow.recorder:
            await flow.recorder.start()
        if feeds:
            await feeds.start()
        if opts:
            await opts.start()
        try:
            yield
        finally:
            if depth:
                await depth.stop()
            if flow.recorder:
                await flow.recorder.stop()
            if feeds:
                await feeds.stop()
            if opts:
                await opts.stop()
            if job:
                job.stop()
            if fwd:
                fwd.stop()
            opt.stop()

    app = FastAPI(
        title="GreenMTM analysis API",
        version="0.1.0",
        description="Pattern detection, demand/supply zones, order blocks and a setup checklist. "
        "Read-only: no orders, no predictions; a human decides.",
        lifespan=lifespan,
    )
    app.add_middleware(GZipMiddleware, minimum_size=4096)
    r = APIRouter(prefix="/api/v1")

    @r.get("/health")
    def health() -> HealthOut:
        return HealthOut(ok=True, ruleset=RULESET_VERSION)

    @r.get("/patterns")
    def patterns() -> CatalogOut:
        return svc.catalog()

    @r.get("/depth/{symbol}")
    def depth_history(
        symbol: str, minutes: Annotated[int, Query(ge=1, le=7 * 1440)] = 360
    ) -> DepthOut:
        """Recorded order-book depth (one column per minute) for the heatmap.

        Asking for a symbol that is not recorded yet starts recording it (a few at most).
        """
        sym = _symbol(symbol)
        recording = depth.ensure(sym) if depth else False
        books = depth.books.get(sym) if depth else None
        cols = svc.store.depth(sym, now_ms() - minutes * 60_000)
        return DepthOut(
            symbol=sym,
            recording=recording,
            symbols=depth.recorded() if depth else [],
            retention_days=settings.depth_days,
            feeds={
                ex: DepthFeedOut(state=f.state, error=f.error, levels=f.levels, since=f.since)
                for ex, f in (books.feeds.items() if books else [])
            },
            columns=[
                DepthColumnOut(
                    time=c.time,
                    bucket=c.bucket,
                    mid=c.mid,
                    samples=c.samples,
                    bids=sorted(c.bids.items()),
                    asks=sorted(c.asks.items()),
                )
                for c in cols
            ],
        )

    @r.get("/candles/{symbol}")
    def candles(
        symbol: str, tf: str = "4h", limit: Annotated[int, Query(ge=50, le=5000)] = 3000
    ) -> CandlesOut:
        return svc.candles(_symbol(symbol), _tf(tf), limit)

    @r.get("/analysis/{symbol}")
    def analysis(
        symbol: str,
        tf: str = "4h",
        zone_tf: Annotated[str | None, Query(alias="zoneTf")] = None,
        limit: Annotated[int, Query(ge=100, le=5000)] = 3000,
    ) -> AnalysisOut:
        t = _tf(tf)
        try:
            return svc.analysis(_symbol(symbol), t, _tf(zone_tf) if zone_tf else t, limit)
        except BadRequest as err:
            raise HTTPException(422, str(err)) from err

    @r.get("/orderflow/{symbol}")
    def orderflow_route(
        symbol: str,
        bars: str = "5m",
        days: Annotated[int, Query(ge=1, le=5)] = 2,
        rows: Annotated[int | None, Query(ge=1, le=100_000)] = None,
        volume: Annotated[float | None, Query(gt=0)] = None,
        ratio: Annotated[float, Query(ge=1.1, le=10)] = 3.0,
        stacked: Annotated[int, Query(ge=2, le=10)] = 3,
        zeros: bool = True,
        big: str = "strong",
    ) -> OrderflowOut:
        if bars not in (*BAR_MINUTES, "vol"):
            raise HTTPException(422, "bars must be 1m, 5m, 15m, 30m, 1h or vol")
        bar_type: BarType = bars  # type: ignore[assignment]
        return flow.orderflow(
            _symbol(symbol), bar_type, days, rows, volume,
            FlowParams(ratio=ratio, stacked=stacked, count_zero=zeros), big,
        )  # fmt: skip

    @r.get("/flow/{symbol}")
    async def flow_history(
        symbol: str,
        minutes: Annotated[int, Query(ge=1, le=30 * 1440)] = 1440,
        step: Annotated[int, Query(ge=1, le=240)] = 1,
    ) -> FlowOut:
        """Every venue's taker flow per bucket (USD), open interest, funding, liquidations and
        feed health for one coin. Asking for a coin not collected yet starts collecting it."""
        if feeds is None:
            raise HTTPException(503, "multi-venue flow is off (GREENMTM_FLOW_RECORD=0)")
        return await flow_service.history(feeds, _symbol(symbol), minutes, step, settings.flow_days)

    @r.get("/options/{symbol}")
    async def options_route(
        symbol: str,
        expiry: Expiry = "all",
        minutes: Annotated[int, Query(ge=1, le=30 * 1440)] = 2880,
    ) -> OptionsOut:
        """Options open interest by strike from every venue (Deribit, OKX, Bybit, Delta), the
        call wall and put wall, and the walls' recorded history. Asking for a coin not polled
        yet starts polling it (the first answer waits for that poll, up to 20 s)."""
        if opts is None:
            raise HTTPException(503, "options walls are off (GREENMTM_OPTIONS_RECORD=0)")
        return await options_service.options(opts, _symbol(symbol), expiry, minutes)

    @r.get("/options/{symbol}/record")
    async def options_record(symbol: str, expiry: Expiry = "all") -> WallRecordOut:
        """How price behaved at the recorded walls: held (1 ATR back first) vs broke (1 ATR
        through first) against every other round level, 5m bars (``analysis/wall_record.py``).
        Recomputed at most every 5 minutes."""
        if records is None:
            raise HTTPException(503, "options walls are off (GREENMTM_OPTIONS_RECORD=0)")
        return await options_service.wall_record(records, _symbol(symbol), expiry)

    @r.get("/research")
    def research_route(tf: str = "4h") -> ResearchOut:
        """The pooled study: every research coin, two years, year 1 vs year 2, after costs."""
        return research_service.research(studies, job, _tf(tf))

    @r.get("/forward")
    def forward_route(symbol: str | None = None) -> ForwardOut:
        """The forward log: every double confirmation logged as it happened (never edited),
        its outcome, and each timeframe's forward record vs the pooled backtest."""
        tfs = fwd.tfs if fwd else settings.forward_tfs
        return forward_service.forward(fwd_store, fwd, tfs, _symbol(symbol) if symbol else None)

    @r.get("/scanner")
    def scanner(
        tf: str = "4h",
        zone_tf: Annotated[str | None, Query(alias="zoneTf")] = None,
        symbols: str = "",
        bars: Annotated[int, Query(ge=1, le=20)] = 3,
    ) -> ScannerOut:
        t = _tf(tf)
        extra = [_symbol(s) for s in symbols.split(",") if s.strip()][:30]
        universe = list(dict.fromkeys([*extra, *settings.universe]))
        try:
            return svc.scanner(t, _tf(zone_tf) if zone_tf else t, universe, bars)
        except BadRequest as err:
            raise HTTPException(422, str(err)) from err

    # -- strategy optimizer --------------------------------------------------------------

    def _opt_call[T](fn: Callable[[], T]) -> T:
        try:
            return fn()
        except optimize_service.NotFound as err:
            raise HTTPException(404, str(err)) from err
        except (SpaceError, AccountError) as err:
            raise HTTPException(422, str(err)) from err

    @r.get("/optimize")
    def optimize_overview() -> OptimizerOut:
        """Form defaults, limits and every experiment with its progress."""
        return optimize_service.overview(opt, now_ms())

    @r.post("/optimize/count")
    def optimize_count(body: SpecIn) -> CountOut:
        """How many configurations a spec makes (and how many distinct tests), before running."""
        return _opt_call(lambda: optimize_service.count(body))

    @r.post("/optimize/experiments")
    def optimize_create(body: SpecIn) -> ExperimentOut:
        """Queue an experiment: every combination of the ranges, on a fixed data window."""
        return _opt_call(lambda: optimize_service.create(opt, body))

    @r.get("/optimize/experiments/{eid}")
    def optimize_get(eid: str) -> ExperimentOut:
        return _opt_call(
            lambda: optimize_service.experiment_out(opt, optimize_service.get_row(opt, eid))
        )

    @r.get("/optimize/experiments/{eid}/walkforward")
    def optimize_walkforward(eid: str) -> WalkForwardOut:
        """The walk-forward matrix of an experiment (status none until it is started)."""
        return _opt_call(lambda: optimize_service.walkforward_out(opt, eid))

    @r.post("/optimize/experiments/{eid}/walkforward")
    def optimize_walkforward_start(eid: str, body: WalkForwardIn) -> WalkForwardOut:
        """Queue the walk-forward matrix: choose on each in-sample part, trade the next part."""
        return _opt_call(lambda: optimize_service.start_walkforward(opt, eid, body))

    @r.get("/optimize/experiments/{eid}/montecarlo/{index}")
    def optimize_montecarlo(eid: str, index: int, sims: int = 1000) -> MonteCarloOut:
        """Monte Carlo tests of one configuration's trades (seeded: reproducible)."""
        return _opt_call(lambda: optimize_service.montecarlo_out(opt, eid, index, sims))

    @r.post("/optimize/experiments/{eid}/{action}")
    def optimize_action(eid: str, action: str) -> ExperimentOut:
        """pause | resume | cancel | rerun (a new experiment with the identical spec)."""
        if action == "rerun":
            return _opt_call(lambda: optimize_service.rerun(opt, eid))
        if action not in ("pause", "resume", "cancel"):
            raise HTTPException(422, "action must be pause, resume, cancel or rerun")
        if opt.store.get(eid) is None:
            raise HTTPException(404, f"no experiment {eid}")
        getattr(opt, action)(eid)
        return optimize_service.experiment_out(opt, optimize_service.get_row(opt, eid))

    @r.delete("/optimize/experiments/{eid}")
    def optimize_delete(eid: str) -> dict[str, bool]:
        if opt.store.get(eid) is None:
            raise HTTPException(404, f"no experiment {eid}")
        opt.delete(eid)
        return {"ok": True}

    @r.get("/optimize/experiments/{eid}/results")
    def optimize_results(eid: str) -> ResultsOut:
        """Every configuration's figures and robustness as columns in grid order."""
        return _opt_call(lambda: optimize_service.results(opt, eid))

    @r.get("/optimize/experiments/{eid}/config/{index}")
    def optimize_config(eid: str, index: int) -> ConfigOut:
        """One configuration re-run in full: equity, drawdown, months, coins, trades."""
        return _opt_call(lambda: optimize_service.config(opt, eid, index))

    @r.get("/optimize/experiments/{eid}/export")
    def optimize_export(eid: str, format: str = "csv") -> Response:
        if format not in ("csv", "json"):
            raise HTTPException(422, "format must be csv or json")
        body, media, name = _opt_call(lambda: optimize_service.export(opt, eid, format))
        return Response(
            body,
            media_type=media,
            headers={"Content-Disposition": f'attachment; filename="{name}"'},
        )

    app.include_router(r)

    @app.websocket("/api/v1/flow/{symbol}/stream")
    async def flow_stream(ws: WebSocket, symbol: str) -> None:
        """Live push of every venue's events for one coin (see ``api/flow_service.py``)."""
        if feeds is None or not is_canonical(symbol.upper()):
            await ws.close(code=1008)
            return
        await flow_service.stream(ws, feeds, symbol.upper(), depth)

    return app
