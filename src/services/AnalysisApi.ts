/**
 * The backend's analysis and scanner as shared, auto-refreshing resources (one singleton
 * set; `resetAnalysisApi()` in tests).
 *
 * - analysis: refetched just after each candle of its timeframe closes, so new
 *   patterns appear as live candles complete;
 * - scanner: after each candle close; catalogue: once;
 * - options (call / put walls): after each engine poll (once a minute); their record every
 *   5 minutes (the engine recomputes it no more often);
 * - research (pooled study): every minute while the engine is computing it, else hourly.
 */
import type {
  AnalysisOut,
  CatalogOut,
  ForwardOut,
  PaperOut,
  OptionsOut,
  OrderflowOut,
  ResearchOut,
  ScannerOut,
  WallRecordOut,
} from "../api/schema";
import { apiGet } from "../api/client";
import type { CandleInterval } from "../types/marketData";
import { setCatalog } from "../utils/patternLabels";
import { ApiResource } from "./ApiResource";
import { nextClose } from "./HistoryService";

/** Candles analysed for the chart (matches HistoryService's ~3000 preloaded candles). */
export const CHART_LIMIT = 3000;
const AFTER_CLOSE_MS = 4_000;

const untilNextClose = (tf: CandleInterval, now: number) =>
  nextClose(now, tf) - now + AFTER_CLOSE_MS;

export function analysisKey(symbol: string, tf: CandleInterval, zoneTf: CandleInterval) {
  return `${symbol}|${tf}|${zoneTf}`;
}
export function scannerKey(tf: CandleInterval, zoneTf: CandleInterval, symbols: readonly string[]) {
  return `${tf}|${zoneTf}|${symbols.join(",")}`;
}

function createResources() {
  return {
    catalog: new ApiResource<CatalogOut>({
      fetch: async () => {
        const c = await apiGet<CatalogOut>("/patterns");
        setCatalog(c);
        return c;
      },
    }),
    analysis: new ApiResource<AnalysisOut>({
      fetch: (key) => {
        const [symbol, tf, zoneTf] = key.split("|");
        return apiGet<AnalysisOut>(`/analysis/${symbol}`, { tf, zoneTf, limit: CHART_LIMIT });
      },
      refreshIn: (_d, key, now) => untilNextClose(key.split("|")[1] as CandleInterval, now),
    }),
    // Order flow (M10): key = "SYMBOL?query". Every 3 s while archive days download, then
    // every 20 s (today's trades are recorded live by the engine).
    orderflow: new ApiResource<OrderflowOut>({
      fetch: (key) => {
        const [symbol, query] = key.split("?");
        return apiGet<OrderflowOut>(
          `/orderflow/${symbol}`,
          Object.fromEntries(new URLSearchParams(query)),
        );
      },
      refreshIn: (d) =>
        d.pending.length || d.gapPending ? 3_000 : d.backfill?.state === "running" ? 5_000 : 20_000,
    }),
    // Options walls: key = "SYMBOL|expiry"; the engine polls the venues once a minute.
    options: new ApiResource<OptionsOut>({
      fetch: (key) => {
        const [symbol, expiry] = key.split("|");
        return apiGet<OptionsOut>(`/options/${symbol}`, { expiry, minutes: 5 * 1440 });
      },
      refreshIn: (d) => d.pollS * 1000,
    }),
    wallRecord: new ApiResource<WallRecordOut>({
      fetch: (key) => {
        const [symbol, expiry] = key.split("|");
        return apiGet<WallRecordOut>(`/options/${symbol}/record`, { expiry });
      },
      refreshIn: () => 300_000,
    }),
    research: new ApiResource<ResearchOut>({
      fetch: (tf) => apiGet<ResearchOut>("/research", { tf }),
      refreshIn: (d) => (d.state === "missing" || d.running || !d.current ? 60_000 : 3_600_000),
    }),
    // Forward log: key = symbol ("" = every coin); the job looks after each candle close.
    forward: new ApiResource<ForwardOut>({
      fetch: (symbol) => apiGet<ForwardOut>("/forward", symbol ? { symbol } : {}),
      refreshIn: () => 60_000,
    }),
    // The $1,000 paper test of the 4h trend rule (one ledger for every chart; key "all").
    paper: new ApiResource<PaperOut>({
      fetch: () => apiGet<PaperOut>("/paper"),
      refreshIn: () => 60_000,
    }),
    scanner: new ApiResource<ScannerOut>({
      fetch: (key) => {
        const [tf, zoneTf, symbols] = key.split("|");
        return apiGet<ScannerOut>("/scanner", { tf, zoneTf, symbols, bars: 3 });
      },
      refreshIn: (_d, key, now) => untilNextClose(key.split("|")[0] as CandleInterval, now),
    }),
  };
}

let resources: ReturnType<typeof createResources> | null = null;

export function analysisApi() {
  resources ??= createResources();
  return resources;
}

export function resetAnalysisApi() {
  resources = null;
  setCatalog(null);
}
