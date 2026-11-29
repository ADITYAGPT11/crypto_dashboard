import type { Candle, CandleInterval } from "../types/marketData";
import type { CandlesOut } from "../api/schema";
import { apiGet } from "../api/client";
import { INTERVAL_TO_MS, normalizeHistory } from "../utils/candleUtils";
import { fetchOkxHistory } from "../adapters/OkxAdapter";

/**
 * Deep candle history for analysis (patterns, zones, setup statistics).
 *
 * Fetched in the browser from Binance USDⓈ-M futures public REST (no key), paged
 * backwards, cached per symbol × interval for the session. When Binance is not
 * reachable from the browser, the analysis service's stored candles (`/api/v1/candles`,
 * the same exchange's klines) are used instead, so the chart still shows what the
 * patterns were found on. Coins Binance has no perp for (PEPE is `1000PEPE` there, spot-only
 * listings) come from OKX: its perp, else its spot market.
 */

/** Where a history came from (the chart's legend says so). */
export type HistorySource = "BINANCE" | "OKX" | "OKX SPOT";

export const INTERVAL_MS: Record<CandleInterval, number> = INTERVAL_TO_MS;

const PAGE_LIMIT = 1500; // Binance futures maximum per request
const DEFAULT_PAGES = 2; // ≈ 3000 candles: ~500 days of 4h
const FETCH_TIMEOUT_MS = 15_000;

export interface History {
  symbol: string;
  interval: CandleInterval;
  /** Closed candles only, ascending. */
  candles: Candle[];
  fetchedAt: number;
  source: HistorySource;
}

type Fetcher = (url: string) => Promise<unknown>;

/** Binance kline row: open time, o, h, l, c, volume, close time, quote volume, trades, taker buy base volume, … */
type BinanceKlineRow = [
  number,
  string,
  string,
  string,
  string,
  string,
  number?,
  string?,
  number?,
  string?,
];
/** Candles from another source when Binance fails (null = no fallback). */
export type Fallback = (
  symbol: string,
  interval: CandleInterval,
  limit: number,
) => Promise<Candle[]>;

const BACKEND_TFS: readonly CandleInterval[] = ["15m", "1h", "4h", "1d"];

/** Tried in order when Binance fails; the first with candles wins. */
export interface SourcedFallback {
  source: HistorySource;
  fetch: Fallback;
}

const OKX_LIMIT = 1440; // OKX's recent-candles endpoint serves about this many rows

export const DEFAULT_FALLBACKS: readonly SourcedFallback[] = [
  { source: "BINANCE", fetch: (s, tf, limit) => backendFallback(s, tf, limit) },
  {
    source: "OKX",
    fetch: (s, tf, limit) => fetchOkxHistory(s, tf, "SWAP", Math.min(limit, OKX_LIMIT)),
  },
  {
    source: "OKX SPOT",
    fetch: (s, tf, limit) => fetchOkxHistory(s, tf, "SPOT", Math.min(limit, OKX_LIMIT)),
  },
];

export const backendFallback: Fallback = async (symbol, interval, limit) => {
  if (!BACKEND_TFS.includes(interval)) throw new Error(`no stored ${interval} history`);
  const body = await apiGet<CandlesOut>(`/candles/${symbol}`, {
    tf: interval,
    limit: Math.min(limit, 5000),
  });
  return body.candles.map(([openTime, open, high, low, close, volume, takerBuy]) => ({
    openTime,
    open,
    high,
    low,
    close,
    volume,
    ...(takerBuy != null ? { takerBuyVolume: takerBuy } : {}),
  }));
};

const defaultFetcher: Fetcher = async (url) => {
  const res = await fetch(url, { signal: AbortSignal.timeout(FETCH_TIMEOUT_MS) });
  if (!res.ok) throw new Error(`Binance history HTTP ${res.status}`);
  return res.json();
};

export function toBinanceSymbol(symbol: string): string {
  return symbol.replace("-", "").toUpperCase();
}

export class HistoryService {
  private static instance: HistoryService | null = null;
  private cache = new Map<string, Promise<History>>();
  private fetchedAt = new Map<string, number>();

  constructor(
    private fetcher: Fetcher = defaultFetcher,
    private now: () => number = Date.now,
    private fallbacks: readonly SourcedFallback[] = [],
  ) {}

  static getInstance(): HistoryService {
    if (!HistoryService.instance)
      HistoryService.instance = new HistoryService(defaultFetcher, Date.now, DEFAULT_FALLBACKS);
    return HistoryService.instance;
  }

  static resetInstance() {
    HistoryService.instance = null;
  }

  /**
   * Cached until a newer candle has closed, then fetched again so scans and
   * alerts see it. A failed load is evicted so the next call retries.
   */
  load(symbol: string, interval: CandleInterval, pages = DEFAULT_PAGES): Promise<History> {
    const key = `${symbol}|${interval}|${pages}`;
    const hit = this.cache.get(key);
    const fetchedAt = this.fetchedAt.get(key);
    const stale = fetchedAt != null && nextClose(fetchedAt, interval) <= this.now();
    if (hit && !stale) return hit;
    this.fetchedAt.delete(key);
    const p = this.fetchPages(symbol, interval, pages)
      .catch(async (err: unknown) => {
        for (const fb of this.fallbacks) {
          try {
            const candles = await fb.fetch(symbol, interval, pages * PAGE_LIMIT);
            const cutoff = this.now();
            const closed = candles.filter((c) => c.openTime + INTERVAL_MS[interval] <= cutoff);
            if (closed.length > 0)
              return { symbol, interval, candles: closed, fetchedAt: cutoff, source: fb.source };
          } catch {
            // next source
          }
        }
        throw err; // report the exchange's error, not the fallbacks'
      })
      .then(
        (h) => {
          this.fetchedAt.set(key, h.fetchedAt);
          return h;
        },
        (err: unknown) => {
          this.cache.delete(key);
          throw err;
        },
      );
    this.cache.set(key, p);
    return p;
  }

  private async fetchPages(
    symbol: string,
    interval: CandleInterval,
    pages: number,
  ): Promise<History> {
    let all: Candle[] = [];
    let endTime: number | undefined;
    for (let page = 0; page < pages; page++) {
      const url =
        `https://fapi.binance.com/fapi/v1/klines?symbol=${toBinanceSymbol(symbol)}` +
        `&interval=${interval}&limit=${PAGE_LIMIT}${endTime != null ? `&endTime=${endTime}` : ""}`;
      const rows = (await this.fetcher(url)) as unknown[];
      const batch = normalizeHistory(
        (Array.isArray(rows) ? rows : []).map((r) => {
          const row = r as BinanceKlineRow;
          return {
            openTime: row[0],
            open: parseFloat(row[1]),
            high: parseFloat(row[2]),
            low: parseFloat(row[3]),
            close: parseFloat(row[4]),
            volume: parseFloat(row[5]),
            takerBuyVolume: row[9] != null ? parseFloat(row[9]) : undefined,
          };
        }),
      );
      if (batch.length === 0) break;
      all = mergeAscending(batch, all);
      if (batch.length < PAGE_LIMIT) break;
      endTime = batch[0].openTime - 1;
    }
    const cutoff = this.now();
    const closed = all.filter((c) => c.openTime + INTERVAL_MS[interval] <= cutoff);
    return { symbol, interval, candles: closed, fetchedAt: cutoff, source: "BINANCE" };
  }
}

/** Weekly candles open on Monday 00:00 UTC; the Unix epoch was a Thursday. */
const WEEK_OFFSET_MS = 4 * 86_400_000;

/** Close time of the candle that was forming at `time` (the next close after it). */
export function nextClose(time: number, interval: CandleInterval): number {
  const ms = INTERVAL_MS[interval];
  const off = interval === "1w" ? WEEK_OFFSET_MS : 0;
  return Math.floor((time - off) / ms) * ms + ms + off;
}

/** Merge two ascending candle lists, dropping duplicate open times. */
function mergeAscending(older: Candle[], newer: Candle[]): Candle[] {
  const seen = new Set<number>();
  const out: Candle[] = [];
  for (const c of [...older, ...newer]) {
    if (seen.has(c.openTime)) continue;
    seen.add(c.openTime);
    out.push(c);
  }
  return out.sort((a, b) => a.openTime - b.openTime);
}

/**
 * Coins every setup is pooled across, in addition to the user's watchlist.
 * Liquid Binance USDⓈ-M perpetuals with long histories.
 */
export const RESEARCH_UNIVERSE: readonly string[] = [
  "BTC-USDT",
  "ETH-USDT",
  "SOL-USDT",
  "XRP-USDT",
  "BNB-USDT",
  "DOGE-USDT",
  "ADA-USDT",
  "AVAX-USDT",
  "LINK-USDT",
  "LTC-USDT",
];
