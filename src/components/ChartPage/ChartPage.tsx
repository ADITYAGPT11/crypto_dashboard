import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { DrawingKind } from "lightweight-charts-drawing";
import { useNavigate, useParams } from "react-router-dom";
import type { CandleInterval } from "../../types/marketData";
import type { AnalysisOut } from "../../api/schema";
import { useHistories } from "../../custom-hooks/useHistories";
import { researchUniverse } from "../../custom-hooks/useUniverseCandles";
import { useAnalysis, useCatalog } from "../../custom-hooks/useAnalysisApi";
import { useUniverseCandles } from "../../custom-hooks/useUniverseCandles";
import { latestPatterns, MIN_CHECKS, viewTfFor } from "../../utils/patternList";
import { loadWatchlist, saveWatchlist } from "../../utils/watchlistStorage";
import { price } from "../../utils/format";
import {
  loadDetection,
  saveDetection,
  pickedKeys,
  pickKey,
  type DetectionConfig,
} from "../../utils/detectionConfig";
import { TF_MS, toViewLevels, toViewPattern, type ViewPattern } from "../../utils/timeframeMapping";
import PriceChart, { type ChartHandle, type IndicatorAction, type Layers } from "./PriceChart";
import ChartToolbar from "./ChartToolbar";
import DrawingToolbar from "./DrawingToolbar";
import IndicatorsDialog from "./IndicatorsDialog";
import IndicatorSettings from "./IndicatorSettings";
import OverlaySettingsDialog from "./OverlaySettingsDialog";
import {
  keyLevels,
  OVERLAYS_STORAGE_KEY,
  parseOverlays,
  type OverlaySettings,
} from "../../utils/overlaySettings";
import LiquidityPanel from "./LiquidityPanel";
import { Modal } from "./Modal";
import { useLiveCandle } from "../../custom-hooks/useLiveCandle";
import { useLiquidity } from "../../custom-hooks/useLiquidity";
import { useBigTrades } from "../../custom-hooks/useBigTrades";
import { useFootprint } from "../../custom-hooks/useFootprint";
import { autoStep } from "../../utils/footprint";
import { formatCompactUsd } from "../../utils/priceUtils";
import { liquidityPools, mergeSamples } from "../../utils/liquidityHeatmap";
import { useDepthHistory } from "../../custom-hooks/useDepthHistory";
import {
  CHART_PREFS_STORAGE_KEY,
  pricePrecision,
  type SidePanelId,
  loadJson,
  parseChartPrefs,
  saveJson,
  type ChartPrefs,
} from "../../utils/chartDisplay";
import {
  INDICATORS_STORAGE_KEY,
  newInstance,
  parseInstances,
  type IndicatorId,
  type IndicatorInstance,
} from "../../utils/indicatorRegistry";
import DetectionSettings, { detectionSummary } from "./DetectionSettings";
import PatternRows, { type Found } from "./PatternRows";
import WatchlistPanel from "./WatchlistPanel";
import FlowPanel from "../FlowPanel";
import SetupDesk from "../SetupDesk";
import type { ConfirmationOut } from "../../api/schema";
import { useOrderflow, type OrderflowQuery } from "../../custom-hooks/useAnalysisApi";
import { useLiveTrades } from "../../custom-hooks/useLiveTrades";
import { mergeLiveTrades, toFootprintBars } from "../../utils/orderflowView";
import { flowLines } from "../../utils/orderflowGuide";
import RangeBar from "./RangeBar";
import SymbolSearch from "../../common-components/SymbolSearch";
import styles from "./ChartPage.module.scss";

const foundId = (f: Found) => `${f.tf}-${f.occ.pattern}-${f.occ.direction}-${f.occ.time}`;

/** Intervals the engine's order flow serves as footprint bars. */
const FLOW_TFS: ReadonlySet<string> = new Set(["1m", "5m", "15m", "30m", "1h"]);
const FLOW_QUERY: OrderflowQuery = {
  bars: "1h",
  days: 2,
  ratio: 3,
  stacked: 3,
  big: "strong",
  rows: null,
};

const ChartPage: React.FC = () => {
  const params = useParams();
  const navigate = useNavigate();
  const universe = useMemo(() => researchUniverse(), []);
  const symbol = (params.symbol ?? universe[0] ?? "BTC-USDT").toUpperCase();
  // Symbol search: null closed, else the text it opens with (a key typed on the page).
  const [search, setSearch] = useState<string | null>(null);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement | null;
      // Alt+R: auto-scale and back to the latest bar, as on TradingView.
      if (e.altKey && e.code === "KeyR") {
        e.preventDefault();
        chartHandle.current?.reset();
        return;
      }
      if (e.ctrlKey || e.metaKey || e.altKey || e.key.length !== 1 || !/[a-z0-9]/i.test(e.key))
        return;
      if (t?.closest("input, textarea, select, [contenteditable], [role=dialog]")) return;
      e.preventDefault();
      setSearch(e.key);
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, []);

  const [config, setConfigState] = useState<DetectionConfig>(() => loadDetection());
  const setConfig = (cfg: DetectionConfig) => {
    setConfigState(cfg);
    saveDetection(cfg);
  };
  const [attempt, setAttempt] = useState(0);
  const [overlays, setOverlaysState] = useState<OverlaySettings>(() =>
    loadJson(OVERLAYS_STORAGE_KEY, parseOverlays),
  );
  const setOverlays = (next: OverlaySettings) => {
    setOverlaysState(next);
    saveJson(OVERLAYS_STORAGE_KEY, next);
  };
  const layers: Layers = overlays;
  const [prefs, setPrefsState] = useState<ChartPrefs>(() =>
    loadJson(CHART_PREFS_STORAGE_KEY, parseChartPrefs),
  );
  /** Change some prefs, based on the latest saved state (safe for several in one click). */
  const patchPrefs = (patch: Partial<ChartPrefs>) =>
    setPrefsState((prev) => {
      const next = { ...prev, ...patch };
      saveJson(CHART_PREFS_STORAGE_KEY, next);
      return next;
    });
  // The interval is remembered across coins and reloads, as on TradingView.
  const viewTf = prefs.viewTf;
  // Date-range button picked (TradingView's 1D … All): show from this time once loaded.
  const [rangeFrom, setRangeFrom] = useState<number | null>(null);
  const setViewTf = (tf: CandleInterval) => {
    setRangeFrom(null);
    patchPrefs({ viewTf: tf });
  };
  const [indicators, setIndicatorsState] = useState<IndicatorInstance[]>(() =>
    loadJson(INDICATORS_STORAGE_KEY, parseInstances),
  );
  const setIndicators = (next: IndicatorInstance[]) => {
    setIndicatorsState(next);
    saveJson(INDICATORS_STORAGE_KEY, next);
  };
  const [dialog, setDialog] = useState<
    { kind: "indicators" } | { kind: "overlays" } | { kind: "settings"; uid: string } | null
  >(null);
  const [tool, setTool] = useState<DrawingKind | null>(null);
  const [magnet, setMagnet] = useState(false);
  const [drawingsVisible, setDrawingsVisible] = useState(true);
  const chartHandle = useRef<ChartHandle | null>(null);
  const chartCardRef = useRef<HTMLDivElement>(null);
  const onIndicator = (uid: string, action: IndicatorAction) => {
    if (action === "settings") setDialog({ kind: "settings", uid });
    else if (action === "remove") setIndicators(indicators.filter((i) => i.uid !== uid));
    else setIndicators(indicators.map((i) => (i.uid === uid ? { ...i, visible: !i.visible } : i)));
  };
  const addIndicator = (id: IndicatorId) =>
    setIndicators([...indicators, newInstance(id, `${id}-${Date.now().toString(36)}`)]);
  const screenshot = () => {
    const url = chartHandle.current?.screenshot();
    if (!url) return;
    const a = document.createElement("a");
    a.href = url;
    a.download = `${symbol}-${viewTf}-${new Date().toISOString().slice(0, 16).replace(":", "")}.png`;
    a.click();
  };

  // The Dashboard's watchlist, in the right-hand panel (1h candles for the 24 h change).
  const [watchlist, setWatchlistState] = useState<string[]>(() => loadWatchlist());
  const setWatchlist = (next: string[]) => {
    setWatchlistState(next);
    saveWatchlist(next);
  };
  const [adding, setAdding] = useState(false);
  // The patterns list (and liquidity pools) open over the chart, like the search.
  const [sheet, setSheet] = useState<"patterns" | "settings" | "liquidity" | null>(null);
  // The workspace fills the window below the top bar exactly (no page scrollbar).
  const tvRef = useRef<HTMLElement>(null);
  useLayoutEffect(() => {
    const nav = document.querySelector("header");
    const fit = () => {
      const top = nav ? nav.getBoundingClientRect().height : 0;
      tvRef.current?.style.setProperty("--nav-h", `${Math.round(top)}px`);
    };
    fit();
    const ro = nav ? new ResizeObserver(fit) : null;
    if (nav) ro?.observe(nav);
    return () => ro?.disconnect();
  }, []);
  const watchCandles = useUniverseCandles(watchlist, "1h").candles;

  // The open pattern row (`pattern|direction`); its newest detection is drawn.
  const [openId, setOpenId] = useState<string | null>(null);
  // Bumped on every click, so picking the same pattern again scrolls back to it.
  const [focus, setFocus] = useState<{ id: string; n: number } | null>(null);

  // The rule set lives in the backend: patterns, zones and order blocks per detection timeframe.
  const catalog = useCatalog().data;
  const patternTfs = config.tfs;
  // Zones and order blocks come from the pattern's own timeframe.
  const a15m = useAnalysis(patternTfs.includes("15m") ? symbol : null, "15m", "15m");
  const a1h = useAnalysis(patternTfs.includes("1h") ? symbol : null, "1h", "1h");
  const a4h = useAnalysis(patternTfs.includes("4h") ? symbol : null, "4h", "4h");
  const a1d = useAnalysis(patternTfs.includes("1d") ? symbol : null, "1d", "1d");
  const analyses = useMemo(() => {
    const out = new Map<CandleInterval, AnalysisOut>();
    if (a15m.data) out.set("15m", a15m.data);
    if (a1h.data) out.set("1h", a1h.data);
    if (a4h.data) out.set("4h", a4h.data);
    if (a1d.data) out.set("1d", a1d.data);
    return out;
  }, [a15m.data, a1h.data, a4h.data, a1d.data]);
  const analysisError = [a15m, a1h, a4h, a1d].find((a) => a.error)?.error ?? null;
  const analysisLoading = [a15m, a1h, a4h, a1d].some((a) => a.loading && !a.data);

  const found: Found[] = useMemo(() => {
    const out: Found[] = [];
    const visible = pickedKeys(config, catalog); // the patterns picked in the Patterns panel
    for (const [tf, a] of analyses) {
      for (const occ of a.occurrences) {
        if (!visible.has(pickKey(occ.pattern, occ.direction))) continue;
        out.push({
          occ: { ...occ, symbol },
          pattern: occ.pattern,
          direction: occ.direction,
          tf,
          zoneTf: a.zoneTf as CandleInterval,
          closeTime: occ.time + TF_MS[tf],
        });
      }
    }
    return out.sort((x, y) => y.closeTime - x.closeTime);
  }, [analyses, catalog, config, symbol]);

  // The list and the chart: the last 10 detections meeting at least 3 of 6 checks.
  const recent = useMemo(() => latestPatterns(found), [found]);
  const selected = recent.find((f) => foundId(f) === openId) ?? recent[0] ?? null;
  const selTf = selected?.tf ?? patternTfs[0] ?? "4h";
  const selZoneTf = selected?.zoneTf ?? selTf;
  const selAnalysis = analyses.get(selTf) ?? analyses.values().next().value ?? null;

  const needed = useMemo(() => [viewTf], [viewTf]);
  const hist = useHistories(symbol, needed, attempt);
  const view = hist.get(viewTf)!;
  const liveFeed = useLiveCandle(symbol, viewTf);
  const live = liveFeed.candle;
  const candles = view.candles;

  // Everything drawn on the chart, mapped onto the view timeframe by time.
  const viewSelected: ViewPattern | null = useMemo(
    () =>
      selected && candles.length ? toViewPattern(selected.occ, selected.tf, candles, viewTf) : null,
    [selected, candles, viewTf],
  );
  const levelTf = (selAnalysis?.zoneTf ?? selZoneTf) as CandleInterval;
  // Only the key levels are drawn (Overlays → Display settings); every level still
  // counts for the setups' locations.
  const lastClose = candles.length ? candles[candles.length - 1].close : null;
  const shown = useMemo(
    () => (selAnalysis && lastClose !== null ? keyLevels(selAnalysis, lastClose, overlays) : null),
    [selAnalysis, lastClose, overlays],
  );
  const viewLevels = useMemo(
    () => (shown && candles.length ? toViewLevels(shown, levelTf, candles, viewTf) : []),
    [shown, levelTf, candles, viewTf],
  );

  const behind = selAnalysis?.coverage.behind ?? 0;

  // Order-book liquidity (only while the heatmap layer is on: no sockets otherwise).
  const depthHistory = useDepthHistory(layers.heatmap ? symbol : null);
  const liquidity = useLiquidity(layers.heatmap ? symbol : null);
  // Big taker orders (only while the layer is on).
  const bigTrades = useBigTrades(layers.bigTrades ? symbol : null);
  // Order flow from the GreenMTM engine: the ⚡ panel, yesterday's value area on the chart, and
  // the footprint with history (1m–1h). Other intervals use the panel's 1h analysis and the
  // browser's live-only footprint.
  const engineTf = FLOW_TFS.has(viewTf);
  const flowOpen = prefs.sidebar && prefs.panel === "flow";
  const flowRes = useOrderflow(flowOpen || layers.footprint ? symbol : null, {
    ...FLOW_QUERY,
    bars: engineTf ? (viewTf as OrderflowQuery["bars"]) : "1h",
  });
  const flowData = flowRes.data && flowRes.data.symbol === symbol ? flowRes.data : null;
  const [picked, setPicked] = useState<{ symbol: string; c: ConfirmationOut } | null>(null);
  const pickedHere = picked && picked.symbol === symbol ? picked.c : null;
  const engineFp = layers.footprint && engineTf && flowData !== null;
  const flowTrades = useLiveTrades(engineFp ? symbol : null, flowData?.asOf ?? 0);
  // Footprint rows sized from recent candles (about 12 rows per typical candle).
  const footprintStep = useMemo(() => autoStep(view.candles), [view.candles]);
  const liveFootprint = useFootprint(
    layers.footprint && !engineFp ? symbol : null,
    TF_MS[viewTf],
    footprintStep,
  );
  const footprint = useMemo(() => {
    if (!engineFp || !flowData) return liveFootprint;
    const merged = mergeLiveTrades(
      flowData.bars,
      flowTrades,
      flowData.asOf ?? 0,
      flowData.step,
      TF_MS[viewTf],
    );
    return {
      bars: toFootprintBars(merged, flowData.step),
      step: flowData.step,
      trades: merged.reduce((n, b) => n + b.trades, 0),
    };
  }, [engineFp, flowData, flowTrades, liveFootprint, viewTf]);
  const lines = useMemo(
    () => (flowOpen && flowData ? flowLines(flowData, pickedHere) : null),
    [flowOpen, flowData, pickedHere],
  );
  // Recorded history (analysis service) followed by this tab's live samples.
  const depthSamples = useMemo(
    () => mergeSamples(depthHistory.samples, liquidity.samples),
    [depthHistory.samples, liquidity.samples],
  );
  const heatmap = layers.heatmap ? depthSamples : null;
  const pools = useMemo(() => liquidityPools(depthSamples), [depthSamples]);

  const last = candles[candles.length - 1];
  const days =
    candles.length > 1
      ? Math.round((candles[candles.length - 1].openTime - candles[0].openTime) / 86_400_000)
      : 0;
  const retry = () => setAttempt((a) => a + 1);
  // The toolbar's last price in the coin's own decimals, like the chart's axis.
  const precision = useMemo(() => pricePrecision(candles), [candles]);
  const fixedPrice = (v: number) => v.toFixed(precision);
  const isNow = (f: Found) =>
    (analyses.get(f.tf)?.coverage.last ?? 0) - f.occ.time < 3 * TF_MS[f.tf];
  /** Open the right-hand column on `panel`, or close it when that tab is already showing. */
  const togglePanel = (panel: SidePanelId) =>
    patchPrefs(
      prefs.sidebar && prefs.panel === panel ? { sidebar: false } : { sidebar: true, panel },
    );
  const deskAnalysis = selected ? (analyses.get(selected.tf) ?? null) : selAnalysis;

  return (
    <main className={styles.tv} ref={tvRef}>
      <div className={styles.chartCard} ref={chartCardRef}>
        <ChartToolbar
          symbol={symbol}
          onSearch={() => setSearch("")}
          lastPrice={live ? fixedPrice(live.close) : last ? fixedPrice(last.close) : null}
          liveSource={liveFeed.source}
          liveAt={liveFeed.at}
          viewTf={viewTf}
          onTf={setViewTf}
          favorites={prefs.favorites}
          onToggleFavorite={(tf) =>
            patchPrefs({
              favorites: prefs.favorites.includes(tf)
                ? prefs.favorites.filter((f) => f !== tf)
                : [...prefs.favorites, tf],
            })
          }
          chartType={prefs.chartType}
          onChartType={(chartType) => patchPrefs({ chartType })}
          onIndicators={() => setDialog({ kind: "indicators" })}
          layers={layers}
          onLayer={(k) => setOverlays({ ...overlays, [k]: !overlays[k] })}
          onDisplaySettings={() => setDialog({ kind: "overlays" })}
          patternCount={recent.length}
          patternsSummary={detectionSummary(config, catalog ?? null)}
          onPatterns={() => setSheet("patterns")}
          onScreenshot={screenshot}
          flowOn={flowOpen}
          onOrderflow={() => togglePanel("flow")}
          deskOn={prefs.sidebar && prefs.panel === "desk"}
          onDesk={() => togglePanel("desk")}
          onFullscreen={() => void chartCardRef.current?.requestFullscreen?.()}
        />
        <div className={styles.tvBody}>
          <div className={styles.chartWithTools}>
            <DrawingToolbar
              tool={tool}
              onTool={setTool}
              magnet={magnet}
              onMagnet={() => setMagnet((m) => !m)}
              visible={drawingsVisible}
              onVisible={() => setDrawingsVisible((v) => !v)}
              onClear={() => chartHandle.current?.clearDrawings()}
            />
            <PriceChart
              symbol={symbol}
              candles={candles}
              loading={view.loading}
              source={view.source}
              rangeFrom={rangeFrom}
              viewTf={viewTf}
              live={live}
              chartType={prefs.chartType}
              scale={prefs.scale}
              indicators={indicators}
              onIndicator={onIndicator}
              levels={viewLevels}
              heatmap={heatmap}
              bigTrades={layers.bigTrades ? bigTrades : null}
              footprint={layers.footprint ? footprint : null}
              flowLines={lines}
              selected={viewSelected}
              focusKey={focus ? `${focus.id}#${focus.n}` : null}
              layers={layers}
              tool={tool}
              onToolChange={setTool}
              magnet={magnet}
              drawingsVisible={drawingsVisible}
              handleRef={chartHandle}
            />
            {view.error && (
              <div className={styles.chartError} role="alert">
                <span>
                  Couldn&apos;t load {symbol}: {view.error}. Binance&apos;s public API (or the
                  GreenMTM engine) must be reachable.
                </span>
                <button type="button" className={styles.btn} onClick={retry}>
                  Try again
                </button>
              </div>
            )}
          </div>
          {prefs.sidebar && (
            <div className={styles.rail}>
              <div className={styles.railTabs} role="tablist" aria-label="Side panel">
                {(
                  [
                    [
                      "desk",
                      "🧭 Desk",
                      "Setup Desk: the selected pattern, its double confirmation, what was measured, levels, flow, options and a data check",
                    ],
                    [
                      "flow",
                      "⚡ Flow",
                      "Order flow: what's happening now, the latest level test, 4/4 setups, tape and DOM",
                    ],
                    ["watchlist", "☰ Watchlist", "Your coins: last price and 24 h change"],
                  ] as const
                ).map(([id, label, title]) => (
                  <button
                    key={id}
                    type="button"
                    role="tab"
                    aria-selected={prefs.panel === id}
                    title={title}
                    onClick={() => patchPrefs({ panel: id })}
                  >
                    {label}
                  </button>
                ))}
                <button
                  type="button"
                  className={styles.railClose}
                  aria-label="Close side panel"
                  onClick={() => patchPrefs({ sidebar: false })}
                >
                  ✕
                </button>
              </div>
              {prefs.panel === "desk" && (
                <SetupDesk
                  symbol={symbol}
                  setup={
                    selected
                      ? { occ: selected.occ, tf: selected.tf, closeTime: selected.closeTime }
                      : null
                  }
                  analysis={deskAnalysis}
                  analysisError={analysisError}
                  loading={analysisLoading}
                  maxScore={catalog?.maxScore ?? 6}
                  price={live ? live.close : (last?.close ?? null)}
                  fmt={fixedPrice}
                  candles={candles.length}
                  candleSource={view.source}
                  liveSource={liveFeed.source}
                  liveAt={liveFeed.at}
                  onPatterns={() => setSheet("patterns")}
                />
              )}
              {prefs.panel === "flow" && (
                <FlowPanel
                  symbol={symbol}
                  data={flowData}
                  error={flowRes.error}
                  price={live ? live.close : (last?.close ?? null)}
                  picked={pickedHere}
                  onPick={(c) => setPicked(c ? { symbol, c } : null)}
                  footprint={layers.footprint}
                  onFootprint={() => setOverlays({ ...overlays, footprint: !overlays.footprint })}
                  onClose={() => patchPrefs({ sidebar: false })}
                />
              )}
              {prefs.panel === "watchlist" && (
                <WatchlistPanel
                  symbols={watchlist}
                  current={symbol}
                  candles={watchCandles}
                  onAdd={() => setAdding(true)}
                  onRemove={(s) => setWatchlist(watchlist.filter((x) => x !== s))}
                />
              )}
            </div>
          )}
        </div>
        <RangeBar
          viewTf={viewTf}
          onRange={(r) => {
            patchPrefs({ viewTf: r.tf });
            setRangeFrom(r.from);
          }}
          status={
            analysisError ??
            (behind > 0
              ? `Analysis ${behind} closed ${selTf} candle${behind === 1 ? "" : "s"} behind (Binance archive)`
              : candles.length > 0
                ? `${candles.length.toLocaleString("en-US")} bars · ${days} days`
                : null)
          }
          statusWarn={analysisError !== null || behind > 0}
          scale={prefs.scale}
          onScale={(scale) => patchPrefs({ scale })}
          onReset={() => chartHandle.current?.reset()}
          sidebar={prefs.sidebar && prefs.panel === "watchlist"}
          onSidebar={() => togglePanel("watchlist")}
        />
      </div>

      {sheet && (
        <Modal
          title={`Patterns · ${symbol}`}
          onClose={() => setSheet(null)}
          width={860}
          footer={
            <div className={styles.legend} aria-hidden="true">
              <span>
                <i style={{ background: "rgba(86,211,100,.35)" }} />
                Demand zone
              </span>
              <span>
                <i style={{ background: "rgba(244,112,103,.35)" }} />
                Supply zone
              </span>
              <span>
                <i style={{ border: "1px dashed #4C9AFF" }} />
                Order block
              </span>
              <span>
                <i style={{ background: "rgba(76,154,255,.5)" }} />
                Volume by price
              </span>
              {layers.heatmap && (
                <span title="Resting limit orders on Binance + OKX + Delta perpetuals added together (±2% of the price), one column per snapshot; brightest = the largest few percent on screen (Display settings → heatmap contrast). Bars at the right edge: the current book, bids green, asks red.">
                  <i
                    style={{
                      background:
                        "linear-gradient(90deg,#0c1648,#1634a0,#008cd2,#00c8aa,#5ad746,#f5e132,#fa8c1e,#eb3223,#fff5e6)",
                    }}
                  />
                  Resting liquidity (order book), thin → thick
                </span>
              )}
              {layers.footprint && (
                <span title="Volume by price inside each candle from Binance perpetual trades since this page opened: aggressive sells (left) × aggressive buys (right). Zoom in for numbers. Coloured edge or text = 3× diagonal imbalance; amber box = most traded row.">
                  <i
                    style={{
                      background: "linear-gradient(90deg,rgba(244,112,103,.6),rgba(86,211,100,.6))",
                    }}
                  />
                  Footprint: sells × buys per {price(footprintStep)} row
                  {footprint.trades === 0 ? " (waiting for trades…)" : ""}
                </span>
              )}
              {layers.bigTrades && (
                <span title="Binance perpetual taker orders in the top 1% by size of recent prints, since this page opened. One order split across many fills counts once.">
                  <i style={{ background: "rgba(86,211,100,.5)", borderRadius: "50%" }} />
                  <i style={{ background: "rgba(244,112,103,.5)", borderRadius: "50%" }} />
                  {bigTrades.threshold
                    ? `Big trades ≥ ${formatCompactUsd(bigTrades.threshold)} (bought / sold)`
                    : "Big trades: measuring typical size…"}
                </span>
              )}
            </div>
          }
        >
          <div className={styles.sheetTabs} role="tablist">
            <button
              type="button"
              role="tab"
              aria-selected={sheet === "patterns"}
              onClick={() => setSheet("patterns")}
            >
              Last 10
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={sheet === "settings"}
              onClick={() => setSheet("settings")}
            >
              Settings · {detectionSummary(config, catalog ?? null)}
            </button>
            {layers.heatmap && (
              <button
                type="button"
                role="tab"
                aria-selected={sheet === "liquidity"}
                onClick={() => setSheet("liquidity")}
              >
                Liquidity
              </button>
            )}
          </div>
          {sheet === "settings" ? (
            <DetectionSettings config={config} onChange={setConfig} catalog={catalog ?? null} />
          ) : null}
          {sheet === "settings" ? null : sheet === "liquidity" && layers.heatmap ? (
            <LiquidityPanel
              liquidity={liquidity}
              pools={pools}
              history={depthHistory}
              since={depthSamples[0]?.time}
            />
          ) : (
            <PatternRows
              bare
              symbol={symbol}
              items={recent}
              idOf={foundId}
              openId={selected ? foundId(selected) : null}
              onOpen={(f) => {
                // A pattern from a lower timeframe than the chart's: show it on its own timeframe
                // (once, on this click; the user can switch back).
                setViewTf(viewTfFor(f.tf, viewTf, TF_MS));
                setOpenId(foundId(f));
                setFocus((p) => ({ id: foundId(f), n: (p?.n ?? 0) + 1 }));
                setSheet(null);
              }}
              isNow={isNow}
              ruleset={catalog?.ruleset ?? null}
              loading={analysisLoading && analyses.size === 0}
              empty={
                catalog && patternTfs.length === 0
                  ? "No timeframe picked: open the Settings tab."
                  : `No pattern with ${MIN_CHECKS} or more of 6 checks on the picked timeframes in this history.`
              }
            />
          )}
        </Modal>
      )}
      {adding && (
        <SymbolSearch
          title="Add to watchlist"
          added={watchlist}
          onPick={(sym) => !watchlist.includes(sym) && setWatchlist([...watchlist, sym])}
          onClose={() => setAdding(false)}
        />
      )}
      {search !== null && (
        <SymbolSearch
          title="Search coins"
          initial={search}
          onPick={(sym) => navigate(`/chart/${sym}`)}
          onClose={() => setSearch(null)}
        />
      )}
      {dialog?.kind === "overlays" && (
        <OverlaySettingsDialog
          value={overlays}
          onChange={setOverlays}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog?.kind === "indicators" && (
        <IndicatorsDialog
          onAdd={addIndicator}
          onClose={() => setDialog(null)}
          counts={indicators.reduce<Record<string, number>>(
            (m, i) => ({ ...m, [i.id]: (m[i.id] ?? 0) + 1 }),
            {},
          )}
        />
      )}
      {dialog?.kind === "settings" &&
        (() => {
          const inst = indicators.find((i) => i.uid === dialog.uid);
          return inst ? (
            <IndicatorSettings
              inst={inst}
              onSave={(next) =>
                setIndicators(indicators.map((i) => (i.uid === next.uid ? next : i)))
              }
              onClose={() => setDialog(null)}
            />
          ) : null;
        })()}
    </main>
  );
};

export default ChartPage;
