import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import {
  CandlestickSeries,
  ColorType,
  CrosshairMode,
  LineSeries,
  LineStyle,
  createChart,
  type IChartApi,
  type ISeriesApi,
  type Logical,
  type SeriesType,
  type UTCTimestamp,
} from "lightweight-charts";
import type { ConfirmationOut, FpBarOut, OrderflowOut } from "../../api/schema";
import { bigCvd, clusterStats, compact, cvdCandles } from "../../utils/orderflowView";
import type { BookSample } from "../../utils/liquidityHeatmap";
import type { LiqBubble } from "../../utils/derivatives";
import type { VenueBar } from "../../utils/flowFeed";
import type { WallLines } from "../../utils/optionWalls";
import { clearHeatmap, drawDepthProfile, drawHeatmap } from "../ChartPage/drawHeatmap";
import {
  drawBigTrades,
  drawCandleOnly,
  drawCells,
  drawGaps,
  drawLevels,
  drawLiquidations,
  drawWalls,
  drawModel,
  drawProfile,
  drawSignals,
  drawStacks,
  drawStats,
  SIGNAL_NAME,
  type CellMode,
  type Geo,
  type Hit,
  type Layers,
} from "./drawOrderflow";
import styles from "./OrderFlowPage.module.scss";

const t = (ms: number) => Math.floor(ms / 1000) as UTCTimestamp;
const PERP_C = "#4DD0E1";
const SPOT_C = "#F7C948";
const UPC = "#089981";
const DOWNC = "#F23645";

interface Props {
  symbol: string;
  data: OrderflowOut;
  /** Engine bars plus the live forming bar. */
  bars: FpBarOut[];
  mode: CellMode;
  /** Footprint cells on (when zoomed in enough); off = plain candles. */
  footprint: boolean;
  layers: Layers;
  showCvd: boolean;
  /** All-venue CVD pane (USD, session reset): perps and spot summed over every venue. */
  showVenues: boolean;
  venueCvd: readonly VenueBar[];
  /** Open-interest pane, and its value at each bar's close (USD). */
  showOi: boolean;
  oi: readonly { t: number; value: number }[];
  /** Where open interest comes from (pane title), e.g. "Binance". */
  oiSource: string;
  /** Options call / put walls as recorded by the engine; null = off. */
  walls: WallLines | null;
  /** Liquidation markers per bar; null = off. */
  liqs: readonly LiqBubble[] | null;
  showStats: boolean;
  selected: ConfirmationOut | null;
  /** Bar time of a signal picked in the side panel (highlighted, scrolled to). */
  focusT: number | null;
  /** Changes when the view should jump to the latest bars (symbol / bar type change). */
  fitKey: string;
  /** Bar times filled from exchange candles (no ticks yet) and where they came from. */
  candleOnly: ReadonlySet<number>;
  gapSource: string;
  /** Resting-order samples (Binance + OKX + Delta books) for the heatmap; null = off. */
  heat: readonly BookSample[] | null;
  /** Learn mode: the bar to centre on (engine bar index into `bars`). */
  centerOn?: number | null;
}

/** ATAS-style cluster chart: footprints over a price pane, CVD candles and cluster statistics. */
const FootprintChart: React.FC<Props> = (p) => {
  const boxRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const mainRef = useRef<ISeriesApi<SeriesType> | null>(null);
  const cvdRef = useRef<ISeriesApi<SeriesType> | null>(null);
  const bigRef = useRef<ISeriesApi<SeriesType> | null>(null);
  const statsRef = useRef<ISeriesApi<SeriesType> | null>(null);
  const oiRef = useRef<ISeriesApi<SeriesType> | null>(null);
  const perpRef = useRef<ISeriesApi<SeriesType> | null>(null);
  const spotRef = useRef<ISeriesApi<SeriesType> | null>(null);
  /** Title per lower pane ("OI" is completed with its source when drawn). */
  const paneTitles = useRef<string[]>([]);
  const drawRef = useRef<() => void>(() => {});
  const fittedRef = useRef("");
  const [hover, setHover] = useState<number | null>(null);
  const hitsRef = useRef<Hit[]>([]);
  const heatRef = useRef<HTMLCanvasElement>(null);
  const prevBarsRef = useRef<readonly FpBarOut[]>([]);
  const cellsRef = useRef<boolean | null>(null);
  const [tip, setTip] = useState<{ x: number; y: number; text: string } | null>(null);

  const decimals = useMemo(
    () => Math.max(0, Math.min(10, -Math.floor(Math.log10(p.data.step || 1)) + 1)),
    [p.data.step],
  );
  const barIndex = useMemo(() => new Map(p.bars.map((b, i) => [b.t, i])), [p.bars]);
  const stats = useMemo(() => clusterStats(p.bars), [p.bars]);

  // Create the chart once (TradingView dark theme).
  useEffect(() => {
    const box = boxRef.current;
    if (!box) return;
    const chart = createChart(box, {
      autoSize: true,
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#B2B5BE",
        fontFamily: "-apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, sans-serif",
        fontSize: 12,
        attributionLogo: false,
        panes: { separatorColor: "#2A2E39", separatorHoverColor: "rgba(41,98,255,0.3)" },
      },
      grid: {
        vertLines: { color: "rgba(42,46,57,0.5)" },
        horzLines: { color: "rgba(42,46,57,0.5)" },
      },
      rightPriceScale: { borderColor: "#2A2E39" },
      timeScale: { borderColor: "#2A2E39", timeVisible: true, rightOffset: 4, barSpacing: 70 },
      crosshair: {
        mode: CrosshairMode.Normal,
        vertLine: { color: "#9598A1", style: LineStyle.Dashed, labelBackgroundColor: "#363A45" },
        horzLine: { color: "#9598A1", style: LineStyle.Dashed, labelBackgroundColor: "#363A45" },
      },
    });
    chartRef.current = chart;
    mainRef.current = chart.addSeries(CandlestickSeries, {
      upColor: UPC,
      downColor: DOWNC,
      wickUpColor: UPC,
      wickDownColor: DOWNC,
      borderVisible: false,
    });
    // Paint the overlay in the chart's own update cycle, so it never lags a rescale.
    let painting = false;
    mainRef.current.attachPrimitive({
      updateAllViews: () => {
        if (painting) return;
        painting = true;
        try {
          drawRef.current();
        } finally {
          painting = false;
        }
      },
      paneViews: () => [],
    });
    // Panes are built once (the page remounts the chart when they are switched on or off).
    let pane = 1;
    if (p.showCvd) {
      cvdRef.current = chart.addSeries(
        CandlestickSeries,
        {
          upColor: UPC,
          downColor: DOWNC,
          wickUpColor: UPC,
          wickDownColor: DOWNC,
          borderVisible: false,
          priceFormat: { type: "volume" },
        },
        pane,
      );
      bigRef.current = chart.addSeries(
        LineSeries,
        {
          color: "#F0A35E",
          lineWidth: 2,
          priceLineVisible: false,
          priceFormat: { type: "volume" },
        },
        pane,
      );
      paneTitles.current[pane] = "Delta / CVD · session reset · orange = big orders only";
      pane++;
    }
    if (p.showVenues) {
      const usd = { type: "custom" as const, formatter: (v: number) => `$${compact(v)}` };
      perpRef.current = chart.addSeries(
        LineSeries,
        { color: PERP_C, lineWidth: 2, priceLineVisible: false, priceFormat: usd },
        pane,
      );
      spotRef.current = chart.addSeries(
        LineSeries,
        { color: SPOT_C, lineWidth: 2, priceLineVisible: false, priceFormat: usd },
        pane,
      );
      paneTitles.current[pane] = "VENUES";
      pane++;
    }
    if (p.showOi) {
      oiRef.current = chart.addSeries(
        LineSeries,
        {
          color: "#5B9CF6",
          lineWidth: 2,
          priceLineVisible: false,
          priceFormat: { type: "custom", formatter: (v: number) => `$${compact(v)}` },
        },
        pane,
      );
      paneTitles.current[pane] = "OI";
      pane++;
    }
    if (p.showStats) {
      statsRef.current = chart.addSeries(
        LineSeries,
        {
          color: "rgba(0,0,0,0)",
          lineVisible: false,
          priceLineVisible: false,
          lastValueVisible: false,
          crosshairMarkerVisible: false,
          // The table has no price axis of its own: blank labels (hiding the axis in one pane
          // breaks the chart's layout).
          priceFormat: { type: "custom", formatter: () => "" },
        },
        pane,
      );
    }
    const panes = chart.panes();
    panes.forEach((x, i) =>
      x.setStretchFactor(i === 0 ? 5 : i === pane && p.showStats ? 1.7 : 1.3),
    );
    const redraw = () => drawRef.current();
    chart.timeScale().subscribeVisibleLogicalRangeChange(redraw);
    chart.subscribeCrosshairMove((param) => {
      setHover(param.logical === undefined ? null : Math.round(param.logical));
      const pt = param.point;
      const hit = pt
        ? hitsRef.current.find((h) => pt.x >= h.x0 && pt.x <= h.x1 && pt.y >= h.y0 && pt.y <= h.y1)
        : undefined;
      setTip(
        hit && pt
          ? {
              x: Math.max(0, Math.min(pt.x + 14, (boxRef.current?.clientWidth ?? 600) - 290)),
              y: pt.y,
              text: hit.text,
            }
          : null,
      );
    });
    const ro = new ResizeObserver(() => requestAnimationFrame(redraw));
    ro.observe(box);
    return () => {
      ro.disconnect();
      chart.timeScale().unsubscribeVisibleLogicalRangeChange(redraw);
      chart.remove();
      chartRef.current = null;
      cvdRef.current = bigRef.current = statsRef.current = oiRef.current = null;
      perpRef.current = spotRef.current = null;
    };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  function setData() {
    const bars = p.bars;
    const prev = prevBarsRef.current;
    prevBarsRef.current = bars;
    mainRef.current?.applyOptions({
      priceFormat: { type: "price", precision: decimals, minMove: 10 ** -decimals },
    });
    const cvd = cvdCandles(bars);
    const big = bigCvd(bars);
    const cv = (k: number) => ({
      time: t(cvd[k].t),
      open: cvd[k].open,
      high: cvd[k].high,
      low: cvd[k].low,
      close: cvd[k].close,
    });
    // Tick updates touch only the tail: update those bars instead of resetting the chart.
    let from = -1;
    if (prev.length && bars.length >= prev.length && bars[0] === prev[0]) {
      from = prev.length - 1;
      while (from > 0 && bars[from - 1] !== prev[from - 1]) from--;
      if (from < prev.length - 3) from = -1;
    }
    if (from >= 0) {
      for (let k = from; k < bars.length; k++) {
        const b = bars[k];
        mainRef.current?.update({ time: t(b.t), open: b.o, high: b.h, low: b.l, close: b.c });
        cvdRef.current?.update(cv(k));
        bigRef.current?.update({ time: t(big[k].t), value: big[k].value });
        statsRef.current?.update({ time: t(b.t), value: 0 });
      }
      return;
    }
    mainRef.current?.setData(
      bars.map((b) => ({ time: t(b.t), open: b.o, high: b.h, low: b.l, close: b.c })),
    );
    cvdRef.current?.setData(cvd.map((_, k) => cv(k)));
    bigRef.current?.setData(big.map((c) => ({ time: t(c.t), value: c.value })));
    statsRef.current?.setData(bars.map((b) => ({ time: t(b.t), value: 0 })));
  }

  useEffect(() => {
    setData();
    const chart = chartRef.current;
    if (chart && p.bars.length && fittedRef.current !== p.fitKey) {
      fittedRef.current = p.fitKey;
      chart.priceScale("right", 0).applyOptions({ autoScale: true });
      chart
        .timeScale()
        .setVisibleLogicalRange({ from: Math.max(0, p.bars.length - 36), to: p.bars.length + 2 });
    }
    requestAnimationFrame(() => drawRef.current());
  }, [p.bars, decimals, p.fitKey]); // eslint-disable-line react-hooks/exhaustive-deps

  // All-venue CVD: recomputed per stream update (a few hundred bars), set whole.
  useEffect(() => {
    perpRef.current?.setData(p.venueCvd.map((x) => ({ time: t(x.t), value: x.perpCvd })));
    spotRef.current?.setData(p.venueCvd.map((x) => ({ time: t(x.t), value: x.spotCvd })));
  }, [p.venueCvd]);

  // Open interest changes every few minutes: set it whole (a few hundred points).
  useEffect(() => {
    oiRef.current?.setData(p.oi.map((x) => ({ time: t(x.t), value: x.value })));
    requestAnimationFrame(() => drawRef.current());
  }, [p.oi]);

  // Learn mode: keep the lesson's bar in view.
  useEffect(() => {
    const chart = chartRef.current;
    if (!chart || p.centerOn === null || p.centerOn === undefined) return;
    chart.timeScale().setVisibleLogicalRange({ from: p.centerOn - 22, to: p.centerOn + 8 });
  }, [p.centerOn]);

  // Jump to a picked signal / confirmation.
  useEffect(() => {
    const chart = chartRef.current;
    const tt = p.focusT ?? p.selected?.t ?? null;
    if (!chart || tt === null) return;
    const i = barIndex.get(tt);
    if (i === undefined) return;
    const r = chart.timeScale().getVisibleLogicalRange();
    const span = r ? r.to - r.from : 36;
    chart.timeScale().setVisibleLogicalRange({ from: i - span * 0.6, to: i + span * 0.4 });
  }, [p.focusT, p.selected]); // eslint-disable-line react-hooks/exhaustive-deps

  function draw() {
    const chart = chartRef.current;
    const main = mainRef.current;
    const canvas = canvasRef.current;
    const box = boxRef.current;
    if (!chart || !main || !canvas || !box) return;
    const dpr = window.devicePixelRatio || 1;
    const w = box.clientWidth;
    const h = box.clientHeight;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      canvas.style.width = `${w}px`;
      canvas.style.height = `${h}px`;
    }
    const g = canvas.getContext("2d");
    if (!g) return;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, w, h);
    const ts = chart.timeScale();
    const range = ts.getVisibleLogicalRange();
    if (!range) return;
    const panes = chart.panes();
    const mainH = panes[0].getHeight();
    const plotW = w - chart.priceScale("right", 0).width();
    const from = Math.floor(range.from) - 1;
    const to = Math.ceil(range.to) + 1;
    const barW = ts.options().barSpacing;
    const geo: Geo = {
      g,
      x: (i) => ts.logicalToCoordinate(i as Logical),
      y: (price) => main.priceToCoordinate(price),
      barW,
      plotW,
      top: 0,
      bottom: mainH,
      from,
      to,
      step: p.data.step,
      decimals,
      hits: [],
    };
    g.save();
    g.beginPath();
    g.rect(0, 0, plotW, mainH);
    g.clip();
    const heat = p.heat && p.heat.length ? p.heat : null;
    if (heat && heatRef.current) {
      const bars = p.bars;
      const xAt = (time: number) => {
        if (!bars.length || time < bars[0].t) return null;
        let lo = 0;
        let hi = bars.length - 1;
        while (lo < hi) {
          const m = (lo + hi + 1) >> 1;
          if (bars[m].t <= time) lo = m;
          else hi = m - 1;
        }
        const b = bars[lo];
        const f = Math.min(1, (time - b.t) / Math.max(1, b.end - b.t));
        const l = lo - 0.5 + f;
        const i0 = Math.floor(l);
        const a = ts.logicalToCoordinate(i0 as Logical);
        const c = ts.logicalToCoordinate((i0 + 1) as Logical);
        return a === null ? null : c === null ? a : a + (c - a) * (l - i0);
      };
      drawHeatmap(heatRef.current, heat, xAt, geo.y, plotW, mainH, "normal");
    } else clearHeatmap(heatRef.current);
    drawCandleOnly(geo, p.bars, p.candleOnly, p.gapSource);
    if (p.layers.stacks) drawStacks(geo, p.data, barIndex);
    const cells = p.footprint ? drawCells(geo, p.bars, p.mode) : false;
    // Candles step back while the cells carry the price.
    if (cellsRef.current !== cells) {
      cellsRef.current = cells;
      main.applyOptions(
        cells
          ? {
              upColor: "rgba(0,0,0,0)",
              downColor: "rgba(0,0,0,0)",
              wickUpColor: "rgba(0,0,0,0)",
              wickDownColor: "rgba(0,0,0,0)",
            }
          : { upColor: UPC, downColor: DOWNC, wickUpColor: UPC, wickDownColor: DOWNC },
      );
    }
    if (p.layers.levels) drawLevels(geo, p.data, p.bars, p.layers);
    if (p.walls) drawWalls(geo, p.bars, p.walls);
    if (p.layers.profile) drawProfile(geo, p.data.sessions[p.data.sessions.length - 1]);
    if (p.layers.bigTrades) drawBigTrades(geo, p.data, p.bars, barIndex);
    if (p.liqs) drawLiquidations(geo, p.liqs);
    if (p.layers.signals) drawSignals(geo, p.data.signals, barIndex, p.bars, p.focusT);
    if (p.layers.model) drawModel(geo, p.data.confirmations, barIndex, p.selected);
    if (heat) drawDepthProfile(g, heat[heat.length - 1], geo.y, plotW, mainH);
    // Time bars: any hole longer than a bar; volume bars: ten minutes with no trade at all.
    drawGaps(
      geo,
      p.bars,
      p.data.barType === "vol" ? 600_000 : (p.bars[0] ? p.bars[0].end - p.bars[0].t : 60_000) + 1,
    );
    g.restore();
    hitsRef.current = geo.hits;
    // Lower panes have no legend of their own: a title at their top left.
    let paneTop = 0;
    panes.forEach((pn, k) => {
      const raw = paneTitles.current[k];
      if (k > 0 && raw) {
        g.font = "11px -apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, sans-serif";
        g.fillStyle = "#9598A1";
        g.textAlign = "left";
        g.textBaseline = "top";
        if (raw === "VENUES") {
          // Coloured key: which line is which.
          let x = 8;
          for (const [text, color] of [
            ["Δ all venues (USD, session) · ", "#9598A1"],
            ["perps", PERP_C],
            [" · ", "#9598A1"],
            ["spot", SPOT_C],
          ] as const) {
            g.fillStyle = color;
            g.fillText(text, x, paneTop + 6);
            x += g.measureText(text).width;
          }
        } else {
          const title =
            raw === "OI"
              ? `Open interest (USD)${p.oiSource ? ` · ${p.oiSource}` : " · waiting for venues"}`
              : raw;
          g.fillText(title, 8, paneTop + 6);
        }
      }
      paneTop += pn.getHeight() + 1;
    });
    if (p.showStats && statsRef.current) {
      const idx = panes.length - 1;
      let top = 0;
      for (let i = 0; i < idx; i++) top += panes[i].getHeight() + 1;
      drawStats(g, stats, geo.x, barW, from, to, top, panes[idx].getHeight(), plotW);
    }
  }

  useLayoutEffect(() => {
    drawRef.current = draw;
  });
  useEffect(() => {
    requestAnimationFrame(() => drawRef.current());
  }, [
    p.mode,
    p.footprint,
    p.layers,
    p.selected,
    p.focusT,
    p.data,
    p.candleOnly,
    p.heat,
    p.liqs,
    p.walls,
  ]);

  const n = p.bars.length;
  const i = hover !== null && hover >= 0 && hover < n ? hover : n - 1;
  const bar = p.bars[i];
  const here = bar && p.layers.signals ? p.data.signals.filter((s) => s.t === bar.t) : [];
  const fmt = (v: number) => v.toFixed(decimals);
  return (
    <div className={styles.chartArea}>
      <canvas ref={heatRef} className={styles.heat} aria-hidden="true" />
      <div ref={boxRef} className={styles.chartBox} />
      <canvas ref={canvasRef} className={styles.overlay} aria-hidden="true" />
      {tip && (
        <div
          className={styles.tip}
          role="tooltip"
          style={{
            left: tip.x,
            top: tip.y + 14,
          }}
        >
          {tip.text}
        </div>
      )}
      {bar && (
        <div className={styles.legend}>
          <div>
            <b>{p.symbol.replace("-", "")}</b> ·{" "}
            {p.data.barType === "vol" ? `Vol ${compact(p.data.barVolume)}` : p.data.barType} ·
            BINANCE · row {p.data.step}
            <span className={bar.c >= bar.o ? styles.up : styles.down}>
              {" "}
              O{fmt(bar.o)} H{fmt(bar.h)} L{fmt(bar.l)} C{fmt(bar.c)}
            </span>
          </div>
          {p.candleOnly.has(bar.t) ? (
            <div className={styles.legendSub}>
              Candles only ({p.gapSource}) · Vol {compact(bar.volume)}
              {p.gapSource.startsWith("Binance")
                ? ` · Δ ${compact(bar.delta)}`
                : " · delta unknown"}{" "}
              · no footprint yet
            </div>
          ) : (
            <div className={styles.legendSub}>
              Vol {compact(bar.volume)} · Δ{" "}
              <span className={bar.delta >= 0 ? styles.up : styles.down}>
                {bar.delta >= 0 ? "+" : ""}
                {compact(bar.delta)}
              </span>{" "}
              · POC {fmt(bar.poc)} · {bar.trades.toLocaleString("en-US")} trades
            </div>
          )}
          {here.map((s) => (
            <div key={`${s.kind}${s.direction}`} className={styles.legendSig}>
              <b className={s.direction === "long" ? styles.up : styles.down}>
                {s.direction === "long" ? "▲" : "▼"} {SIGNAL_NAME[s.kind]}
              </b>{" "}
              {s.detail}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default FootprintChart;
