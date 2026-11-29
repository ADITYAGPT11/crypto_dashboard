import { useEffect, useRef, useState, type ReactNode } from "react";
import type { CandleInterval } from "../../types/marketData";
import {
  CHART_TYPES,
  TF_GROUPS,
  tfLabel,
  tfLongLabel,
  type ChartType,
  type ScaleMode,
} from "../../utils/chartDisplay";
import type { Layers } from "./PriceChart";
import type { LiveSource } from "../../utils/liveCandle";
import { LIVE_STALE_MS } from "../../utils/liveCandle";
import { useNow } from "../../custom-hooks/useNow";

import { Icon } from "./icons";
import styles from "./ChartPage.module.scss";

/** Open state for a popover that closes on outside click or Escape. */
function usePopover() {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const close = (e: MouseEvent | KeyboardEvent) => {
      if (
        e instanceof KeyboardEvent ? e.key === "Escape" : !ref.current?.contains(e.target as Node)
      )
        setOpen(false);
    };
    document.addEventListener("mousedown", close);
    document.addEventListener("keydown", close);
    return () => {
      document.removeEventListener("mousedown", close);
      document.removeEventListener("keydown", close);
    };
  }, [open]);
  return { open, setOpen, ref };
}

/** Layers that are switched on and off (not settings such as the heatmap contrast). */
type LayerFlag = { [K in keyof Layers]: Layers[K] extends boolean ? K : never }[keyof Layers];

const LAYERS: [LayerFlag, string][] = [
  ["pattern", "Patterns"],
  ["zones", "Demand / supply zones"],
  ["orderBlocks", "Order blocks"],
  ["fvg", "Fair value gaps"],
  ["vp", "Volume profile"],
  ["heatmap", "Liquidity heatmap"],
  ["bigTrades", "Big trades (live)"],
  ["footprint", "Footprint (live)"],
];

interface Props {
  symbol: string;
  /** Opens the symbol search. */
  onSearch: () => void;
  lastPrice: string | null;
  /** Where the forming candle comes from, and its last tick (null: none yet). */
  liveSource: LiveSource | null;
  liveAt: number | null;
  viewTf: CandleInterval;
  onTf: (tf: CandleInterval) => void;
  favorites: CandleInterval[];
  onToggleFavorite: (tf: CandleInterval) => void;
  chartType: ChartType;
  onChartType: (t: ChartType) => void;
  onIndicators: () => void;
  layers: Layers;
  onLayer: (k: LayerFlag) => void;
  onDisplaySettings: () => void;
  /** Patterns button text (e.g. "Patterns · 2 TF · 14 on") and its popover's content. */
  patternsLabel: string;
  patterns: ReactNode;
  scale: ScaleMode;
  onScale: (m: ScaleMode) => void;
  onScreenshot: () => void;
  onFullscreen: () => void;
}

/** Live-tick status: which exchange draws the forming candle, or that nothing arrives. */
function LiveBadge({ source, at }: { source: LiveSource | null; at: number | null }) {
  const now = useNow(5_000);
  const fresh = at !== null && now - at <= LIVE_STALE_MS;
  const text = !source || !fresh ? "No live ticks" : source === "BINANCE" ? "Live" : "Live · OKX";
  const title = !source
    ? "No live candle has arrived from Binance or OKX yet. The chart shows closed candles; check that this network can reach fstream.binance.com / ws.okx.com."
    : !fresh
      ? `Last live tick ${Math.round((now - (at ?? now)) / 1000)} s ago: the exchange stream is not delivering.`
      : source === "BINANCE"
        ? "Forming candle from Binance's kline stream."
        : "Binance's stream is silent, so the forming candle comes from OKX (prices can differ slightly).";
  return (
    <span
      className={`${styles.liveBadge} ${fresh ? (source === "BINANCE" ? styles.liveOn : styles.liveAlt) : styles.liveOff}`}
      title={title}
      role="status"
    >
      <span aria-hidden="true">●</span> {text}
    </span>
  );
}

/** TradingView-style top toolbar. */
const ChartToolbar: React.FC<Props> = (p) => {
  const { open: tfOpen, setOpen: setTfOpen, ref: tfRef } = usePopover();
  const { open: typeOpen, setOpen: setTypeOpen, ref: typeRef } = usePopover();
  const { open: layerOpen, setOpen: setLayerOpen, ref: layerRef } = usePopover();
  const { open: patOpen, setOpen: setPatOpen, ref: patRef } = usePopover();
  const favs = p.favorites.includes(p.viewTf) ? p.favorites : [...p.favorites, p.viewTf];
  const ordered = TF_GROUPS.flatMap((g) => g.tfs).filter((tf) => favs.includes(tf));

  return (
    <div className={styles.tvBar} role="toolbar" aria-label="Chart controls">
      <button
        type="button"
        className={styles.symbol}
        onClick={p.onSearch}
        title="Search coins (or just start typing)"
        aria-label={`Symbol ${p.symbol}: search`}
      >
        <svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true">
          <circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" strokeWidth="2" />
          <path d="M20 20l-4-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
        </svg>
        {p.symbol}
      </button>
      {p.lastPrice && <span className={styles.lastPx}>{p.lastPrice}</span>}
      <LiveBadge source={p.liveSource} at={p.liveAt} />
      <span className={styles.sep} aria-hidden="true" />

      <div className={styles.tfGroup} role="group" aria-label="Timeframe">
        {ordered.map((tf) => (
          <button
            key={tf}
            type="button"
            className={styles.tbBtn}
            aria-pressed={tf === p.viewTf}
            title={tfLongLabel(tf)}
            onClick={() => p.onTf(tf)}
          >
            {tfLabel(tf)}
          </button>
        ))}
        <div className={styles.dd} ref={tfRef}>
          <button
            type="button"
            className={styles.tbBtn}
            aria-expanded={tfOpen}
            aria-label="All timeframes"
            onClick={() => setTfOpen((o) => !o)}
          >
            <Icon name="chevron" size={14} />
          </button>
          {tfOpen && (
            <div className={styles.menu} role="menu">
              {TF_GROUPS.map((g) => (
                <div key={g.label}>
                  <div className={styles.menuHead}>{g.label}</div>
                  {g.tfs.map((tf) => (
                    <div key={tf} className={styles.menuRow}>
                      <button
                        type="button"
                        role="menuitemradio"
                        aria-checked={tf === p.viewTf}
                        className={styles.menuItem}
                        onClick={() => {
                          p.onTf(tf);
                          setTfOpen(false);
                        }}
                      >
                        {tfLongLabel(tf)}
                      </button>
                      <button
                        type="button"
                        className={styles.star}
                        aria-pressed={p.favorites.includes(tf)}
                        aria-label={`${p.favorites.includes(tf) ? "Remove" : "Add"} ${tfLongLabel(tf)} ${p.favorites.includes(tf) ? "from" : "to"} favourites`}
                        onClick={() => p.onToggleFavorite(tf)}
                      >
                        <Icon name="star" size={14} filled={p.favorites.includes(tf)} />
                      </button>
                    </div>
                  ))}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
      <span className={styles.sep} aria-hidden="true" />

      <div className={styles.dd} ref={typeRef}>
        <button
          type="button"
          className={styles.tbBtn}
          aria-expanded={typeOpen}
          aria-label={`Chart type: ${CHART_TYPES.find((t) => t.id === p.chartType)?.label}`}
          onClick={() => setTypeOpen((o) => !o)}
        >
          <Icon name={p.chartType} />
        </button>
        {typeOpen && (
          <div className={styles.menu} role="menu">
            {CHART_TYPES.map((t) => (
              <button
                key={t.id}
                type="button"
                role="menuitemradio"
                aria-checked={t.id === p.chartType}
                className={styles.menuItem}
                onClick={() => {
                  p.onChartType(t.id);
                  setTypeOpen(false);
                }}
              >
                <Icon name={t.id} /> {t.label}
              </button>
            ))}
          </div>
        )}
      </div>
      <button type="button" className={styles.tbBtn} onClick={p.onIndicators}>
        <Icon name="fx" /> Indicators
      </button>
      <span className={styles.sep} aria-hidden="true" />

      <div className={styles.dd} ref={layerRef}>
        <button
          type="button"
          className={styles.tbBtn}
          aria-expanded={layerOpen}
          onClick={() => setLayerOpen((o) => !o)}
        >
          Overlays <Icon name="chevron" size={14} />
        </button>
        {layerOpen && (
          <div className={styles.menu} role="menu">
            {LAYERS.map(([k, label]) => (
              <button
                key={k}
                type="button"
                role="menuitemcheckbox"
                aria-checked={p.layers[k]}
                className={styles.menuItem}
                onClick={() => p.onLayer(k)}
              >
                <span className={styles.check} aria-hidden="true">
                  {p.layers[k] ? "✓" : ""}
                </span>
                {label}
              </button>
            ))}
            <button
              type="button"
              role="menuitem"
              className={styles.menuItem}
              onClick={() => {
                setLayerOpen(false);
                p.onDisplaySettings();
              }}
            >
              <span className={styles.check} aria-hidden="true" />
              Display settings…
            </button>
          </div>
        )}
      </div>

      <div className={styles.dd} ref={patRef}>
        <button
          type="button"
          className={`${styles.tbBtn} ${styles.patBtn}`}
          aria-expanded={patOpen}
          aria-haspopup="dialog"
          onClick={() => setPatOpen((o) => !o)}
        >
          <Icon name="sliders" size={16} /> {p.patternsLabel} <Icon name="chevron" size={14} />
        </button>
        {patOpen && (
          <div className={styles.patPop} role="dialog" aria-label="Pattern settings">
            {p.patterns}
          </div>
        )}
      </div>

      <span className={styles.grow} />
      <div className={styles.tfGroup} role="group" aria-label="Price scale">
        <button
          type="button"
          className={styles.tbBtn}
          aria-pressed={p.scale === "percent"}
          title="Percent scale"
          onClick={() => p.onScale(p.scale === "percent" ? "normal" : "percent")}
        >
          %
        </button>
        <button
          type="button"
          className={styles.tbBtn}
          aria-pressed={p.scale === "log"}
          title="Logarithmic scale"
          onClick={() => p.onScale(p.scale === "log" ? "normal" : "log")}
        >
          log
        </button>
      </div>
      <button
        type="button"
        className={styles.tbBtn}
        aria-label="Take a snapshot"
        onClick={p.onScreenshot}
      >
        <Icon name="camera" />
      </button>
      <button
        type="button"
        className={styles.tbBtn}
        aria-label="Fullscreen"
        onClick={p.onFullscreen}
      >
        <Icon name="fullscreen" />
      </button>
    </div>
  );
};

export default ChartToolbar;
