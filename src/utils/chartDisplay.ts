/**
 * Display helpers for the TradingView-style chart: Heikin-Ashi candles,
 * timeframe labels and groups, and the per-browser chart preferences
 * (favourite timeframes, chart type, price scale mode).
 */
import type { Candle, CandleInterval } from "../types/marketData";
import { CANDLE_INTERVALS } from "../types/marketData";

/**
 * Heikin-Ashi: close = OHLC average; open = midpoint of the previous HA candle
 * (first: midpoint of its own open/close); high/low include the HA open/close.
 * Display only: patterns and statistics always use the real candles.
 */
export function heikinAshi(candles: readonly Candle[]): Candle[] {
  const out: Candle[] = [];
  for (const [i, c] of candles.entries()) {
    const close = (c.open + c.high + c.low + c.close) / 4;
    const open = i === 0 ? (c.open + c.close) / 2 : (out[i - 1].open + out[i - 1].close) / 2;
    out.push({
      ...c,
      open,
      close,
      high: Math.max(c.high, open, close),
      low: Math.min(c.low, open, close),
    });
  }
  return out;
}

/** TradingView-style labels: 1m, 15m, 1h, 4h, D, 3D, W. */
export function tfLabel(tf: CandleInterval): string {
  if (tf === "1d") return "D";
  if (tf === "3d") return "3D";
  if (tf === "1w") return "W";
  return tf;
}

/** Long form for menus: "15 minutes", "4 hours", "1 day", "1 week". */
export function tfLongLabel(tf: CandleInterval): string {
  const n = Number.parseInt(tf, 10);
  const unit = tf.slice(String(n).length);
  const word = { m: "minute", h: "hour", d: "day", w: "week" }[unit] ?? unit;
  return `${n} ${word}${n === 1 ? "" : "s"}`;
}

export const TF_GROUPS: { label: string; tfs: CandleInterval[] }[] = [
  { label: "Minutes", tfs: ["1m", "3m", "5m", "15m", "30m"] },
  { label: "Hours", tfs: ["1h", "2h", "4h", "6h", "8h", "12h"] },
  { label: "Days", tfs: ["1d", "3d", "1w"] },
];

export type ChartType = "candles" | "hollow" | "soft3d" | "heikinAshi" | "bars" | "line" | "area";
export const CHART_TYPES: { id: ChartType; label: string }[] = [
  { id: "candles", label: "Candles" },
  { id: "hollow", label: "Hollow candles" },
  { id: "soft3d", label: "3D candles" },
  { id: "heikinAshi", label: "Heikin Ashi" },
  { id: "bars", label: "Bars" },
  { id: "line", label: "Line" },
  { id: "area", label: "Area" },
];

export type ScaleMode = "normal" | "log" | "percent";

export interface ChartPrefs {
  favorites: CandleInterval[];
  chartType: ChartType;
  scale: ScaleMode;
  /** Last viewed interval, kept across coins and reloads (as TradingView does). */
  viewTf: CandleInterval;
  /** Right-hand column open. */
  sidebar: boolean;
  /** Which tab the right-hand column shows: 🧭 Setup Desk, ⚡ Order Flow or the watchlist. */
  panel: SidePanelId;
}

export type SidePanelId = "desk" | "flow" | "watchlist";
const SIDE_PANELS: readonly SidePanelId[] = ["desk", "flow", "watchlist"];

export const DEFAULT_CHART_PREFS: ChartPrefs = {
  favorites: ["15m", "1h", "4h", "1d"],
  chartType: "candles",
  scale: "normal",
  viewTf: "4h",
  sidebar: true,
  panel: "desk",
};

export const CHART_PREFS_STORAGE_KEY = "chart:prefs";

export function parseChartPrefs(value: unknown): ChartPrefs {
  const v = (typeof value === "object" && value !== null ? value : {}) as Record<string, unknown>;
  const favs = Array.isArray(v.favorites)
    ? CANDLE_INTERVALS.filter((tf) => (v.favorites as unknown[]).includes(tf))
    : DEFAULT_CHART_PREFS.favorites;
  return {
    favorites: favs,
    chartType: CHART_TYPES.find((t) => t.id === v.chartType)?.id ?? DEFAULT_CHART_PREFS.chartType,
    scale: (["normal", "log", "percent"] as const).find((m) => m === v.scale) ?? "normal",
    viewTf: CANDLE_INTERVALS.find((tf) => tf === v.viewTf) ?? DEFAULT_CHART_PREFS.viewTf,
    sidebar: typeof v.sidebar === "boolean" ? v.sidebar : true,
    panel: SIDE_PANELS.find((x) => x === v.panel) ?? "desk",
  };
}

export function loadJson<T>(key: string, parse: (v: unknown) => T): T {
  try {
    const raw = localStorage.getItem(key);
    return parse(raw ? JSON.parse(raw) : null);
  } catch {
    return parse(null);
  }
}

export function saveJson(key: string, value: unknown): void {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // storage blocked: preferences last for this session only
  }
}

/** Decimals in one exchange price (`59107.1` → 1, `1.2e-7` → 8); float noise trimmed. */
function decimalsOf(x: number): number {
  if (!Number.isFinite(x) || x === 0) return 0;
  const s = Number(x.toPrecision(12)).toString();
  const exp = /e-(\d+)$/.exec(s);
  if (exp) {
    const mant = s.slice(0, s.indexOf("e")).split(".")[1] ?? "";
    return Number(exp[1]) + mant.length;
  }
  return (s.split(".")[1] ?? "").length;
}

/**
 * Price decimals of a coin, read from its candles (exchange prices come in tick-size steps, so
 * the most decimals seen is the tick): BTC 1, ETH 2, PEPE 7. Falls back to the price's size.
 */
export function pricePrecision(candles: readonly Candle[]): number {
  let d = 0;
  for (const c of candles.slice(-300))
    d = Math.max(d, decimalsOf(c.open), decimalsOf(c.close), decimalsOf(c.high), decimalsOf(c.low));
  if (d > 0 || candles.length === 0) return Math.min(d, 10);
  const p = candles[candles.length - 1].close;
  return p >= 1 ? 2 : Math.min(10, Math.ceil(-Math.log10(p)) + 3);
}

/** TradingView's date-range buttons: each picks an interval and how much time to show. */
export type RangeId = "1D" | "5D" | "1M" | "3M" | "6M" | "YTD" | "1Y" | "All";
export const RANGES: { id: RangeId; tf: CandleInterval; days: number | null; title: string }[] = [
  { id: "1D", tf: "1m", days: 1, title: "1 day in 1 minute intervals" },
  { id: "5D", tf: "5m", days: 5, title: "5 days in 5 minute intervals" },
  { id: "1M", tf: "30m", days: 30, title: "1 month in 30 minute intervals" },
  { id: "3M", tf: "1h", days: 91, title: "3 months in 1 hour intervals" },
  { id: "6M", tf: "2h", days: 182, title: "6 months in 2 hour intervals" },
  { id: "YTD", tf: "1d", days: null, title: "Year to date in 1 day intervals" },
  { id: "1Y", tf: "1d", days: 365, title: "1 year in 1 day intervals" },
  { id: "All", tf: "1w", days: Infinity, title: "All data in 1 week intervals" },
];

/** Start time (ms) of a range ending `now`; YTD = 1 January (UTC) of this year. */
export function rangeStart(id: RangeId, now: number): number {
  const r = RANGES.find((x) => x.id === id)!;
  if (r.days === null) return Date.UTC(new Date(now).getUTCFullYear(), 0, 1);
  return r.days === Infinity ? 0 : now - r.days * 86_400_000;
}
