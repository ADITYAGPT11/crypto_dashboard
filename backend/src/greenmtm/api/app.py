"""FastAPI app: ``/api/v1/...``. Read-only market analysis; no orders, no keys."""

from __future__ import annotations

import contextlib
import logging
from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import APIRouter, FastAPI, HTTPException, Query
from fastapi.middleware.gzip import GZipMiddleware

from greenmtm.analysis.catalog import RULESET_VERSION
from greenmtm.analysis.orderflow import Params as FlowParams
from greenmtm.api.orderflow_service import OrderflowService
from greenmtm.api.schemas import (
    AnalysisOut,
    CandlesOut,
    CatalogOut,
    DepthColumnOut,
    DepthFeedOut,
    DepthOut,
    HealthOut,
    OrderflowOut,
    ScannerOut,
)
from greenmtm.api.service import BadRequest, Service, now_ms
from greenmtm.common.timeframes import Timeframe, parse_timeframe
from greenmtm.common.universe import is_canonical
from greenmtm.config import Settings
from greenmtm.depth.recorder import DepthRecorder
from greenmtm.orderflow.backfill import TickBackfill
from greenmtm.orderflow.footprint import BAR_MINUTES, BarType
from greenmtm.orderflow.gapfill import GapFiller
from greenmtm.orderflow.recorder import TradeRecorder
from greenmtm.orderflow.ticks import BinanceTickArchive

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

    @contextlib.asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
        if depth:
            await depth.start()
        if flow.recorder:
            await flow.recorder.start()
        try:
            yield
        finally:
            if depth:
                await depth.stop()
            if flow.recorder:
                await flow.recorder.stop()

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

    app.include_router(r)
    return app
