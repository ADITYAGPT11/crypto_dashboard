import { useCallback, useSyncExternalStore } from "react";
import type { ApiResource, ResourceState } from "../services/ApiResource";
import { analysisApi, analysisKey, scannerKey } from "../services/AnalysisApi";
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
import type { WallExpiry } from "../utils/optionWalls";
import type { CandleInterval } from "../types/marketData";

const IDLE: ResourceState<never> = { data: null, error: null, loading: false, updatedAt: null };

/** Subscribe to one key of a resource; `null` key = nothing requested. */
export function useResource<T>(res: ApiResource<T>, key: string | null): ResourceState<T> {
  const subscribe = useCallback(
    (cb: () => void) => (key === null ? () => {} : res.subscribe(key, cb)),
    [res, key],
  );
  const get = useCallback(() => (key === null ? IDLE : res.get(key)), [res, key]);
  return useSyncExternalStore(subscribe, get, get);
}

export function useCatalog(): ResourceState<CatalogOut> {
  return useResource(analysisApi().catalog, "catalog");
}

export function useAnalysis(
  symbol: string | null,
  tf: CandleInterval,
  zoneTf: CandleInterval,
): ResourceState<AnalysisOut> {
  return useResource(analysisApi().analysis, symbol ? analysisKey(symbol, tf, zoneTf) : null);
}

export function useScanner(
  tf: CandleInterval,
  zoneTf: CandleInterval,
  symbols: readonly string[],
): ResourceState<ScannerOut> {
  return useResource(analysisApi().scanner, scannerKey(tf, zoneTf, symbols));
}

/** Order-flow query sent to the engine (see `/api/v1/orderflow`). */
export interface OrderflowQuery {
  bars: "1m" | "5m" | "15m" | "30m" | "1h" | "vol";
  days: number;
  ratio: number;
  stacked: number;
  big: "strong" | "medium" | "weak";
  /** Row size in ticks (null: automatic). */
  rows: number | null;
}

export function orderflowKey(symbol: string, q: OrderflowQuery): string {
  const p = new URLSearchParams({
    bars: q.bars,
    days: String(q.days),
    ratio: String(q.ratio),
    stacked: String(q.stacked),
    big: q.big,
  });
  if (q.rows) p.set("rows", String(q.rows));
  return `${symbol}?${p.toString()}`;
}

export function useOrderflow(
  symbol: string | null,
  q: OrderflowQuery,
): ResourceState<OrderflowOut> {
  return useResource(analysisApi().orderflow, symbol ? orderflowKey(symbol, q) : null);
}

/** Options open interest by strike and the call / put walls (engine, every venue). */
export function useOptions(symbol: string | null, expiry: WallExpiry): ResourceState<OptionsOut> {
  return useResource(analysisApi().options, symbol ? `${symbol}|${expiry}` : null);
}

/** How price behaved at the recorded walls vs other round levels (engine). */
export function useWallRecord(
  symbol: string | null,
  expiry: WallExpiry,
): ResourceState<WallRecordOut> {
  return useResource(analysisApi().wallRecord, symbol ? `${symbol}|${expiry}` : null);
}

/** The pooled study for one timeframe: every research coin, two years, year 1 vs year 2. */
/** The forward log (engine `forward/`): this coin's cases and every timeframe's record. */
export function useForward(symbol: string | null): ResourceState<ForwardOut> {
  return useResource(analysisApi().forward, symbol);
}

/** The $1,000 paper test of the 4h trend rule (engine `forward/paper.py`), every coin. */
export function usePaper(): ResourceState<PaperOut> {
  return useResource(analysisApi().paper, "all");
}

export function useResearch(tf: CandleInterval | null): ResourceState<ResearchOut> {
  return useResource(analysisApi().research, tf);
}
