import { isLeveragedToken } from "../utils/symbolUtils";
import { QUOTE, type Listing, type SearchExchange } from "../utils/symbolSearch";
import type { MarketType } from "../types/marketData";

/**
 * Every USDT instrument on Binance, OKX and Delta (spot and perpetual), for the symbol search.
 * Public REST lists only, fetched once per page load. Each source fails on its own: one
 * exchange being unreachable never hides the others.
 */
type Source = { exchange: SearchExchange; market: MarketType; fetch: () => Promise<string[]> };

const FETCH_TIMEOUT_MS = 10_000;

async function getJson<T>(url: string): Promise<T> {
  const res = await fetch(url, { signal: AbortSignal.timeout(FETCH_TIMEOUT_MS) });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return (await res.json()) as T;
}

interface BinanceInfo {
  symbols: { status: string; baseAsset: string; quoteAsset: string; contractType?: string }[];
}
interface OkxInstruments {
  data: { state: string; baseCcy?: string; quoteCcy?: string; settleCcy?: string; uly?: string }[];
}
interface DeltaProducts {
  result: { state: string; contract_type: string; underlying_asset?: { symbol: string } }[];
}

const binance = (url: string, perp: boolean) => async () =>
  (await getJson<BinanceInfo>(url)).symbols
    .filter(
      (s) =>
        s.status === "TRADING" &&
        s.quoteAsset === QUOTE &&
        (!perp || s.contractType === "PERPETUAL"),
    )
    .map((s) => s.baseAsset);

const SOURCES: Source[] = [
  {
    exchange: "BINANCE",
    market: "FUT",
    fetch: binance("https://fapi.binance.com/fapi/v1/exchangeInfo", true),
  },
  {
    exchange: "BINANCE",
    market: "SPOT",
    fetch: binance("https://api.binance.com/api/v3/exchangeInfo", false),
  },
  {
    exchange: "OKX",
    market: "FUT",
    fetch: async () =>
      (
        await getJson<OkxInstruments>("https://www.okx.com/api/v5/public/instruments?instType=SWAP")
      ).data
        .filter((i) => i.state === "live" && i.settleCcy === QUOTE && i.uly)
        .map((i) => i.uly!.split("-")[0]),
  },
  {
    exchange: "OKX",
    market: "SPOT",
    fetch: async () =>
      (
        await getJson<OkxInstruments>("https://www.okx.com/api/v5/public/instruments?instType=SPOT")
      ).data
        .filter((i) => i.state === "live" && i.quoteCcy === QUOTE && i.baseCcy)
        .map((i) => i.baseCcy!),
  },
  {
    // Delta's USD-quoted perps are BASE-USDT in this app (see DeltaExchangeAdapter).
    exchange: "DELTA",
    market: "FUT",
    fetch: async () =>
      (
        await getJson<DeltaProducts>(
          "https://api.india.delta.exchange/v2/products?contract_types=perpetual_futures",
        )
      ).result
        .filter((p) => p.state === "live" && p.contract_type === "perpetual_futures")
        .flatMap((p) => (p.underlying_asset ? [p.underlying_asset.symbol] : [])),
  },
];

export type SourceState = "loading" | "ok" | "failed";

export class SymbolService {
  private static instance: SymbolService | null = null;
  private listings: Listing[] = [];
  private states = new Map<string, SourceState>();
  private listeners = new Set<() => void>();
  private started = false;

  static getInstance(): SymbolService {
    SymbolService.instance ??= new SymbolService();
    return SymbolService.instance;
  }

  static resetInstance(): void {
    SymbolService.instance = null;
  }

  /** Listen for list updates (one per source as it lands). Returns the unsubscribe fn. */
  subscribe(fn: () => void): () => void {
    this.listeners.add(fn);
    this.load();
    return () => this.listeners.delete(fn);
  }

  getListings(): readonly Listing[] {
    return this.listings;
  }

  /** `BINANCE FUT` → state, for the "couldn't load" note. */
  getStates(): ReadonlyMap<string, SourceState> {
    return this.states;
  }

  private load() {
    if (this.started) return;
    this.started = true;
    for (const src of SOURCES) {
      const key = `${src.exchange} ${src.market}`;
      this.states.set(key, "loading");
      src
        .fetch()
        .then((bases) => {
          const set = new Set(bases);
          const added: Listing[] = [...set]
            .filter((b) => /^[A-Z0-9]+$/.test(b) && !isLeveragedToken(b, set))
            .map((b) => ({ symbol: `${b}-${QUOTE}`, exchange: src.exchange, market: src.market }));
          this.listings = [...this.listings, ...added];
          this.states.set(key, "ok");
        })
        .catch(() => this.states.set(key, "failed"))
        .finally(() => this.listeners.forEach((fn) => fn()));
    }
  }
}
