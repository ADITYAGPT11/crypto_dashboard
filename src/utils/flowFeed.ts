/**
 * The engine's multi-venue flow (`/api/v1/flow/{symbol}` + its push stream) as browser state,
 * and the series the Order Flow page draws from it. Pure functions; `FlowService` owns the
 * socket. Money is USD notional throughout (venues list coins in different units).
 */
import type { FlowLiqOut, FlowMinuteOut, FlowOut, FlowVenueOut } from "../api/schema";
import type { BookSample } from "./liquidityHeatmap";

export type Venue = FlowVenueOut["venue"];
export type Market = FlowMinuteOut["market"];

const MINUTE = 60_000;
const DAY = 86_400_000;

export const VENUE_NAME: Record<string, string> = {
  BINANCE: "Binance",
  OKX: "OKX",
  BYBIT: "Bybit",
  COINBASE: "Coinbase",
  DELTA: "Delta",
};

export interface FlowState {
  base: string;
  /** One-minute buckets keyed `venue|market|t`. */
  minutes: Map<string, FlowMinuteOut>;
  liqs: FlowLiqOut[];
  venues: FlowVenueOut[];
  /** Latest open interest (USD) and funding per venue, from the stream. */
  oi: Map<Venue, { t: number; usd: number }>;
  funding: Map<Venue, { t: number; pct: number; next: number }>;
  /** Exchange event → browser (ms) of recent trades, and engine → browser per frame. */
  lagTotal: number[];
  lagEngine: number[];
  dropped: number;
  /** Newest event time seen (ms). */
  asOf: number;
  /** Every exchange's book added up (engine, once a second): the newest, and the last
   * `BOOK_KEEP_MS` of them for the heatmap's live edge. */
  book: BookSample | null;
  books: BookSample[];
  /** Per exchange: [bids, asks] USD resting within ±1% of the mid, and its book feed. */
  bookNear: Record<string, [number, number]>;
  bookFeeds: Record<string, BookFeed>;
}

export interface BookFeed {
  state: "connecting" | "live" | "down";
  levels: number;
  error: string | null;
}

/** Live book samples kept in the browser; older minutes come from the engine's recording. */
export const BOOK_KEEP_MS = 15 * 60_000;

const key = (venue: string, market: string, t: number) => `${venue}|${market}|${t}`;
const LAG_KEEP = 500;

export function emptyFlow(base: string): FlowState {
  return {
    base,
    minutes: new Map(),
    liqs: [],
    venues: [],
    oi: new Map(),
    funding: new Map(),
    lagTotal: [],
    lagEngine: [],
    dropped: 0,
    asOf: 0,
    book: null,
    books: [],
    bookNear: {},
    bookFeeds: {},
  };
}

/** State from the REST history (one-minute buckets). */
export function fromHistory(h: FlowOut): FlowState {
  const s = emptyFlow(h.base);
  for (const m of h.minutes) s.minutes.set(key(m.venue, m.market, m.t), m);
  s.liqs = [...h.liquidations];
  s.venues = h.venues;
  for (const v of h.venues) {
    if (v.oiUsd !== null && v.oiUsd !== undefined && v.oiT)
      s.oi.set(v.venue, { t: v.oiT, usd: v.oiUsd });
    if (v.fundingPct !== null && v.fundingPct !== undefined)
      s.funding.set(v.venue, { t: h.asOf, pct: v.fundingPct, next: v.nextFunding ?? 0 });
  }
  s.asOf = h.asOf;
  return s;
}

/** A stream frame, as sent by `api/flow_service.py`. */
export type FlowFrame =
  | { k: "ev"; s: number; d: number; e: unknown[][] }
  | { k: "status"; s: number; v: FlowVenueOut[] }
  | {
      k: "book";
      s: number;
      t?: number;
      mid?: number;
      bucket?: number;
      bids?: [number, number][];
      asks?: [number, number][];
      near?: Record<string, [number, number]>;
      feeds: Record<string, BookFeed>;
    };

export function parseFrame(raw: unknown): FlowFrame | null {
  const o = raw as {
    k?: unknown;
    s?: unknown;
    e?: unknown;
    v?: unknown;
    d?: unknown;
    feeds?: unknown;
  } | null;
  if (!o || typeof o.s !== "number") return null;
  if (o.k === "book" && typeof o.feeds === "object" && o.feeds !== null)
    return o as unknown as FlowFrame;
  if (o.k === "ev" && Array.isArray(o.e))
    return { k: "ev", s: o.s, d: typeof o.d === "number" ? o.d : 0, e: o.e as unknown[][] };
  if (o.k === "status" && Array.isArray(o.v))
    return { k: "status", s: o.s, v: o.v as FlowVenueOut[] };
  return null;
}

function bucketOf(s: FlowState, venue: Venue, market: Market, t: number): FlowMinuteOut {
  const m0 = t - (t % MINUTE);
  const k = key(venue, market, m0);
  let m = s.minutes.get(k);
  if (!m) {
    m = { t: m0, venue, market, buy: 0, sell: 0, bigBuy: 0, bigSell: 0, n: 0 };
    s.minutes.set(k, m);
  }
  return m;
}

function pushLag(xs: number[], v: number) {
  xs.push(v);
  if (xs.length > LAG_KEEP) xs.splice(0, xs.length - LAG_KEEP);
}

/** Apply one frame in place (the service hands out shallow copies to React). Events the engine
 * read at or before `afterRecv` are skipped: they are already in the history it sent. */
export function applyFrame(
  s: FlowState,
  f: FlowFrame,
  now: number,
  afterRecv = 0,
  keepMs = 3 * DAY,
): void {
  if (f.k === "status") {
    s.venues = f.v;
    return;
  }
  if (f.k === "book") {
    s.bookFeeds = f.feeds;
    if (f.mid === undefined || f.bucket === undefined || f.t === undefined) return;
    const sample: BookSample = {
      time: f.t,
      span: 1_000,
      mid: f.mid,
      bucket: f.bucket,
      bids: new Map(f.bids ?? []),
      asks: new Map(f.asks ?? []),
    };
    s.book = sample;
    s.bookNear = f.near ?? {};
    s.books.push(sample);
    const cut = f.t - BOOK_KEEP_MS;
    if (s.books[0].time < cut) s.books = s.books.filter((x) => x.time >= cut);
    return;
  }
  pushLag(s.lagEngine, now - f.s);
  s.dropped = f.d;
  for (const e of f.e) {
    const kind = e[0];
    const recv = (kind === "t" ? e[4] : e[3]) as number;
    if (recv <= afterRecv) continue;
    if (kind === "t") {
      const [, venue, market, t, , px, usd, sell, big] = e as [
        string,
        Venue,
        Market,
        number,
        number,
        number,
        number,
        number,
        number,
      ];
      const m = bucketOf(s, venue, market, t);
      if (sell) {
        m.sell += usd;
        if (big) m.bigSell += usd;
      } else {
        m.buy += usd;
        if (big) m.bigBuy += usd;
      }
      m.n += 1;
      m.close = px;
      if (t > s.asOf) s.asOf = t;
      pushLag(s.lagTotal, now - t);
    } else if (kind === "l") {
      const [, venue, t, , px, usd, side] = e as [
        string,
        Venue,
        number,
        number,
        number,
        number,
        "long" | "short",
      ];
      s.liqs.push({ t, venue, px, usd, side });
    } else if (kind === "o") {
      const [, venue, t, , usd] = e as [string, Venue, number, number, number];
      s.oi.set(venue, { t, usd });
      bucketOf(s, venue, "FUT", t).oi = usd;
    } else if (kind === "f") {
      const [, venue, t, , pct, next] = e as [string, Venue, number, number, number, number];
      s.funding.set(venue, { t, pct, next });
      bucketOf(s, venue, "FUT", t).funding = pct;
    }
  }
  // Bounded memory: drop what is older than the page can show.
  const cut = now - keepMs;
  if (s.liqs.length && s.liqs[0].t < cut) s.liqs = s.liqs.filter((l) => l.t >= cut);
}

/** Median of a list (null when empty). */
export function median(xs: readonly number[]): number | null {
  if (!xs.length) return null;
  const a = [...xs].sort((x, y) => x - y);
  const m = a.length >> 1;
  return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2;
}

interface Span {
  t: number;
  end: number;
}

export interface VenueBar {
  t: number;
  /** Session CVD (UTC day reset), USD: all perpetuals together, all spot markets together. */
  perpCvd: number;
  spotCvd: number;
}

/** Perp and spot CVD across every venue, aligned to the chart's bars (minutes inside each
 * bar; a minute counts for the bar it starts in). Session reset at 00:00 UTC. */
export function venueCvdByBar(bars: readonly Span[], minutes: Iterable<FlowMinuteOut>): VenueBar[] {
  const perp = new Map<number, number>();
  const spot = new Map<number, number>();
  for (const m of minutes) {
    const d = m.buy - m.sell;
    const into = m.market === "FUT" ? perp : spot;
    into.set(m.t, (into.get(m.t) ?? 0) + d);
  }
  const out: VenueBar[] = [];
  let p = 0;
  let sp = 0;
  let day = -1;
  for (const b of bars) {
    const dd = Math.floor(b.t / DAY);
    if (dd !== day) {
      p = sp = 0;
      day = dd;
    }
    for (let t = b.t - (b.t % MINUTE); t < b.end; t += MINUTE) {
      p += perp.get(t) ?? 0;
      sp += spot.get(t) ?? 0;
    }
    out.push({ t: b.t, perpCvd: p, spotCvd: sp });
  }
  return out;
}

/** Total open interest (USD) over time: each venue's last value carried forward, summed.
 * One point per minute that any venue reported. Venues with no value yet count as 0, so the
 * total can step up when a venue first reports: `venues` says how many were in each point. */
export function totalOi(
  minutes: Iterable<FlowMinuteOut>,
): { t: number; usd: number; venues: number }[] {
  const rows = [...minutes].filter(
    (m) => m.market === "FUT" && m.oi !== null && m.oi !== undefined,
  );
  rows.sort((a, b) => a.t - b.t);
  const last = new Map<string, number>();
  const out: { t: number; usd: number; venues: number }[] = [];
  for (let i = 0; i < rows.length; i++) {
    last.set(rows[i].venue, rows[i].oi as number);
    if (i + 1 < rows.length && rows[i + 1].t === rows[i].t) continue;
    let sum = 0;
    for (const v of last.values()) sum += v;
    out.push({ t: rows[i].t, usd: sum, venues: last.size });
  }
  return out;
}

export interface VenueRow {
  venue: Venue;
  market: Market;
  /** Last hour (by the newest minute), USD. */
  delta: number;
  volume: number;
  buyShare: number | null;
  bigDelta: number;
  price: number | null;
}

/** Last-hour taker flow per venue and market, plus totals per market ("ALL"). */
export function venueRows(minutes: Iterable<FlowMinuteOut>, until: number, windowMs = 3_600_000) {
  const acc = new Map<string, VenueRow & { lastT: number }>();
  for (const m of minutes) {
    if (m.t < until - windowMs || m.t >= until) continue;
    const k = `${m.venue}|${m.market}`;
    const r = acc.get(k) ?? {
      venue: m.venue,
      market: m.market,
      delta: 0,
      volume: 0,
      buyShare: null,
      bigDelta: 0,
      price: null,
      lastT: -1,
    };
    r.delta += m.buy - m.sell;
    r.volume += m.buy + m.sell;
    r.bigDelta += m.bigBuy - m.bigSell;
    if (m.t > r.lastT && m.close !== null && m.close !== undefined) {
      r.price = m.close;
      r.lastT = m.t;
    }
    acc.set(k, r);
  }
  const rows: VenueRow[] = [...acc.values()].map((r) => ({
    venue: r.venue,
    market: r.market,
    delta: r.delta,
    volume: r.volume,
    bigDelta: r.bigDelta,
    price: r.price,
    buyShare: r.volume > 0 ? (r.volume + r.delta) / 2 / r.volume : null,
  }));
  const total = (market: Market) => {
    const xs = rows.filter((r) => r.market === market);
    const delta = xs.reduce((s, r) => s + r.delta, 0);
    const volume = xs.reduce((s, r) => s + r.volume, 0);
    return {
      market,
      delta,
      volume,
      bigDelta: xs.reduce((s, r) => s + r.bigDelta, 0),
      buyShare: volume > 0 ? (volume + delta) / 2 / volume : null,
      venues: xs.length,
    };
  };
  return { rows, perp: total("FUT"), spot: total("SPOT") };
}
