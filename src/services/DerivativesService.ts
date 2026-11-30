import { BaseWebSocketClient } from "../websocket/BaseWebSocketClient";
import { toWire } from "../utils/marketOverview";
import {
  mergeLiqs,
  okxSwap,
  parseBinanceFunding,
  parseBinanceLiq,
  parseBinanceOiHist,
  parseOkxCtVal,
  parseOkxFunding,
  parseOkxLiquidations,
  parseOkxOiNow,
  type DerivExchange,
  type Funding,
  type Liq,
  type OiPoint,
} from "../utils/derivatives";

export type FeedState = "connecting" | "live" | "down";

export interface Derivatives {
  symbol: string;
  oi: { state: "loading" | "ok" | "unavailable"; ex: DerivExchange | null; points: OiPoint[] };
  funding: Funding | null;
  liqs: { list: Liq[]; feeds: Record<DerivExchange, FeedState> };
}

type Fetcher = (url: string) => Promise<unknown>;

const FAPI = "https://fapi.binance.com";
const OKX = "https://www.okx.com";
const EVERY = { oi: 60_000, funding: 60_000, liqs: 20_000 };
/** OI history kept: two days of 5-minute points. */
const OI_POINTS = 576;
const LIQ_KEEP_MS = 3 * 86_400_000;

const defaultFetcher: Fetcher = async (url) => {
  const res = await fetch(url, { signal: AbortSignal.timeout(10_000) });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
};

function initial(symbol: string): Derivatives {
  return {
    symbol,
    oi: { state: "loading", ex: null, points: [] },
    funding: null,
    liqs: { list: [], feeds: { BINANCE: "connecting", OKX: "connecting" } },
  };
}

class Entry {
  snap: Derivatives;
  listeners = new Set<() => void>();
  private timers: ReturnType<typeof setInterval>[] = [];
  private ws: BaseWebSocketClient | null = null;
  private ctVal: number | null = null;
  private stopped = false;

  constructor(
    readonly symbol: string,
    private fetcher: Fetcher,
    private now: () => number,
    private openStream: boolean,
  ) {
    this.snap = initial(symbol);
  }

  start() {
    this.stopped = false;
    const every = (ms: number, fn: () => Promise<void>) => {
      void fn();
      this.timers.push(setInterval(() => void fn(), ms));
    };
    every(EVERY.oi, () => this.refreshOi());
    every(EVERY.funding, () => this.refreshFunding());
    every(EVERY.liqs, () => this.refreshOkxLiqs());
    if (this.openStream) this.connectBinanceLiqs();
  }

  stop() {
    this.stopped = true;
    for (const t of this.timers) clearInterval(t);
    this.timers = [];
    this.ws?.close();
    this.ws = null;
  }

  private update(patch: Partial<Derivatives>) {
    if (this.stopped) return;
    this.snap = { ...this.snap, ...patch };
    for (const l of this.listeners) l();
  }

  /** Binance (same venue as the footprint) first; OKX swaps when Binance refuses. */
  async refreshOi() {
    const prev = this.snap.oi;
    const merge = (pts: OiPoint[]) => {
      const m = new Map(prev.points.map((p) => [p.t, p]));
      for (const p of pts) m.set(p.t, p);
      return [...m.values()].sort((a, b) => a.t - b.t).slice(-OI_POINTS);
    };
    if (prev.ex !== "OKX") {
      try {
        const pts = parseBinanceOiHist(
          await this.fetcher(
            `${FAPI}/futures/data/openInterestHist?symbol=${toWire(this.symbol)}&period=5m&limit=500`,
          ),
        );
        if (pts.length) {
          this.update({ oi: { state: "ok", ex: "BINANCE", points: merge(pts) } });
          return;
        }
      } catch {
        // fall through to OKX
      }
    }
    try {
      // OKX's history endpoint sends no CORS header: snapshots of "now", collected while open.
      const pt = parseOkxOiNow(
        await this.fetcher(
          `${OKX}/api/v5/public/open-interest?instType=SWAP&instId=${okxSwap(this.symbol)}`,
        ),
      );
      if (pt) {
        this.update({ oi: { state: "ok", ex: "OKX", points: merge([pt]) } });
        return;
      }
    } catch {
      // unavailable below
    }
    this.update({ oi: { ...prev, state: prev.points.length ? "ok" : "unavailable" } });
  }

  async refreshFunding() {
    try {
      const f = parseBinanceFunding(
        await this.fetcher(`${FAPI}/fapi/v1/premiumIndex?symbol=${toWire(this.symbol)}`),
      );
      if (f) return this.update({ funding: f });
    } catch {
      // fall through to OKX
    }
    try {
      const f = parseOkxFunding(
        await this.fetcher(`${OKX}/api/v5/public/funding-rate?instId=${okxSwap(this.symbol)}`),
      );
      if (f) this.update({ funding: f });
    } catch {
      // keep the last value
    }
  }

  async refreshOkxLiqs() {
    const inst = okxSwap(this.symbol);
    const setFeed = (s: FeedState) =>
      this.update({ liqs: { ...this.snap.liqs, feeds: { ...this.snap.liqs.feeds, OKX: s } } });
    try {
      if (this.ctVal === null)
        this.ctVal = parseOkxCtVal(
          await this.fetcher(`${OKX}/api/v5/public/instruments?instType=SWAP&instId=${inst}`),
        );
      if (this.ctVal === null) return setFeed("down");
      const add = parseOkxLiquidations(
        await this.fetcher(
          `${OKX}/api/v5/public/liquidation-orders?instType=SWAP&instFamily=${this.symbol}&state=filled&limit=100`,
        ),
        this.ctVal,
        inst,
      );
      this.addLiqs(add);
      setFeed("live");
    } catch {
      setFeed("down");
    }
  }

  addLiqs(add: readonly Liq[]) {
    if (!add.length) return;
    const list = mergeLiqs(this.snap.liqs.list, add, this.now() - LIQ_KEEP_MS);
    this.update({ liqs: { ...this.snap.liqs, list } });
  }

  private connectBinanceLiqs() {
    const ws = new BaseWebSocketClient(
      `wss://fstream.binance.com/market/ws/${toWire(this.symbol).toLowerCase()}@forceOrder`,
      { autoReconnect: true },
    );
    this.ws = ws;
    const setFeed = (s: FeedState) =>
      this.update({ liqs: { ...this.snap.liqs, feeds: { ...this.snap.liqs.feeds, BINANCE: s } } });
    ws.on("open", () => setFeed("live"));
    ws.on("close", () => setFeed(ws.failedReconnects >= 3 ? "down" : "connecting"));
    ws.on("message", (msg) => {
      const l = parseBinanceLiq(msg);
      if (l) this.addLiqs([l]);
    });
    ws.connect().catch(() => setFeed("down"));
  }
}

/**
 * Open interest, funding and liquidations for one symbol at a time per subscriber, polled only
 * while someone is subscribed. Binance first, OKX as the fallback; each source fails on its own.
 * Binance's liquidation stream sends at most one order per second per symbol (its own
 * snapshot rule), so totals are a floor, not the full count.
 */
export class DerivativesService {
  private static instance: DerivativesService | null = null;
  private entries = new Map<string, Entry>();

  constructor(
    private fetcher: Fetcher = defaultFetcher,
    private now: () => number = Date.now,
    private openStream = true,
  ) {}

  static getInstance(): DerivativesService {
    if (!DerivativesService.instance) DerivativesService.instance = new DerivativesService();
    return DerivativesService.instance;
  }

  static resetInstance() {
    DerivativesService.instance?.stopAll();
    DerivativesService.instance = null;
  }

  private entry(symbol: string): Entry {
    let e = this.entries.get(symbol);
    if (!e) {
      e = new Entry(symbol, this.fetcher, this.now, this.openStream);
      this.entries.set(symbol, e);
    }
    return e;
  }

  getSnapshot(symbol: string): Derivatives {
    return this.entry(symbol).snap;
  }

  /** Read every polled source once (tests; the timers call the same functions). */
  async refresh(symbol: string): Promise<void> {
    const e = this.entry(symbol);
    await Promise.all([e.refreshOi(), e.refreshFunding(), e.refreshOkxLiqs()]);
  }

  subscribe(symbol: string, listener: () => void): () => void {
    const e = this.entry(symbol);
    e.listeners.add(listener);
    if (e.listeners.size === 1) e.start();
    return () => {
      e.listeners.delete(listener);
      if (e.listeners.size === 0) {
        e.stop();
        this.entries.delete(symbol);
      }
    };
  }

  private stopAll() {
    for (const e of this.entries.values()) e.stop();
    this.entries.clear();
  }
}
