import type { FlowOut } from "../api/schema";
import { API_BASE, apiGet } from "../api/client";
import { BaseWebSocketClient } from "../websocket/BaseWebSocketClient";
import {
  applyFrame,
  emptyFlow,
  fromHistory,
  parseFrame,
  type FlowFrame,
  type FlowState,
} from "../utils/flowFeed";

export type FlowConn = "loading" | "live" | "reconnecting" | "offline";

export interface FlowSnapshot {
  symbol: string;
  conn: FlowConn;
  /** Mutable, shared: read it during render; `version` changes whenever it does. */
  flow: FlowState;
  version: number;
  error: string | null;
}

/** History loaded on connect: three days of one-minute buckets (the page shows up to five). */
const HISTORY_MIN = 3 * 1440;
/** React sees at most this many updates a second; frames are applied as they arrive. */
const NOTIFY_MS = 250;

type Loader = (symbol: string) => Promise<FlowOut>;

const defaultLoader: Loader = (symbol) =>
  apiGet<FlowOut>(`/flow/${symbol}`, { minutes: HISTORY_MIN, step: 1 });

function streamUrl(symbol: string): string {
  const loc = typeof window !== "undefined" ? window.location : null;
  const proto = loc?.protocol === "https:" ? "wss" : "ws";
  return `${proto}://${loc?.host ?? "localhost:3000"}${API_BASE}/flow/${symbol}/stream`;
}

class Entry {
  snap: FlowSnapshot;
  listeners = new Set<() => void>();
  private ws: BaseWebSocketClient | null = null;
  private buffer: FlowFrame[] = [];
  private loading = false;
  private historyAsOf = 0;
  private timer: ReturnType<typeof setTimeout> | null = null;
  private dirty = false;

  constructor(
    readonly symbol: string,
    private load: Loader,
    private openStream: boolean,
    private now: () => number,
  ) {
    this.snap = {
      symbol,
      conn: "loading",
      flow: emptyFlow(symbol.split("-")[0]),
      version: 0,
      error: null,
    };
  }

  start() {
    if (this.openStream) {
      const ws = new BaseWebSocketClient(streamUrl(this.symbol), { autoReconnect: true });
      this.ws = ws;
      // Every (re)connect reloads history, so a gap while disconnected is filled by the engine.
      ws.on("open", () => void this.reload());
      ws.on("close", () =>
        this.patch({ conn: ws.failedReconnects >= 3 ? "offline" : "reconnecting" }),
      );
      ws.on("message", (raw) => this.onFrame(raw));
      ws.connect().catch(() => this.patch({ conn: "offline" }));
    } else void this.reload();
  }

  stop() {
    this.ws?.close();
    this.ws = null;
    if (this.timer) clearTimeout(this.timer);
    this.timer = null;
  }

  /** History first; frames that arrive meanwhile wait, then apply only what is newer. */
  async reload() {
    if (this.loading) return;
    this.loading = true;
    this.buffer = [];
    try {
      const h = await this.load(this.symbol);
      const flow = fromHistory(h);
      // The live book is not part of the history: keep what the stream already sent.
      const old = this.snap.flow;
      flow.book = old.book;
      flow.books = old.books;
      flow.bookNear = old.bookNear;
      flow.bookFeeds = old.bookFeeds;
      this.historyAsOf = h.asOf;
      const now = this.now();
      for (const f of this.buffer) applyFrame(flow, f, now, this.historyAsOf);
      this.buffer = [];
      this.loading = false;
      this.patch({ flow, conn: this.ws || !this.openStream ? "live" : "offline", error: null });
    } catch (err) {
      this.loading = false;
      this.patch({ conn: "offline", error: err instanceof Error ? err.message : String(err) });
    }
  }

  onFrame(raw: unknown) {
    const f = parseFrame(raw);
    if (!f) return;
    if (this.loading) {
      this.buffer.push(f);
      return;
    }
    applyFrame(this.snap.flow, f, this.now(), this.historyAsOf);
    this.dirty = true;
    if (!this.timer)
      this.timer = setTimeout(() => {
        this.timer = null;
        if (this.dirty) {
          this.dirty = false;
          this.patch({});
        }
      }, NOTIFY_MS);
  }

  private patch(x: Partial<FlowSnapshot>) {
    this.snap = { ...this.snap, ...x, version: this.snap.version + 1 };
    for (const l of this.listeners) l();
  }
}

/**
 * Every venue's flow for one coin from the GreenMTM engine: history over REST, then the
 * engine's push stream (no polling). The engine collects 24/7; the browser only displays.
 */
export class FlowService {
  private static instance: FlowService | null = null;
  private entries = new Map<string, Entry>();

  constructor(
    private load: Loader = defaultLoader,
    private openStream = true,
    private now: () => number = Date.now,
  ) {}

  static getInstance(): FlowService {
    if (!FlowService.instance) FlowService.instance = new FlowService();
    return FlowService.instance;
  }

  static resetInstance() {
    FlowService.instance?.stopAll();
    FlowService.instance = null;
  }

  private entry(symbol: string): Entry {
    let e = this.entries.get(symbol);
    if (!e) {
      e = new Entry(symbol, this.load, this.openStream, this.now);
      this.entries.set(symbol, e);
    }
    return e;
  }

  getSnapshot(symbol: string): FlowSnapshot {
    return this.entry(symbol).snap;
  }

  /** Feed one stream frame (tests; the socket calls the same path). */
  receive(symbol: string, raw: unknown) {
    this.entry(symbol).onFrame(raw);
  }

  async reload(symbol: string) {
    await this.entry(symbol).reload();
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
