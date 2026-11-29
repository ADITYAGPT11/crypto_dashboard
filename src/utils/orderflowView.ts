/**
 * Display helpers for the Order Flow page (M10). Pure arithmetic on bars the GreenMTM engine
 * sent (and the live forming bar); no rule lives here: signals, levels, imbalances and the
 * confirmation model all come from the engine.
 */
import type { FpBarOut, OrderflowOut } from "../api/schema";
import type { FootprintBar } from "./footprint";

const DAY_MS = 86_400_000;

/** Session (UTC day) CVD as candles: open = CVD before the bar, high/low from the bar's own
 * running-delta extremes, close = CVD after it. */
export interface CvdCandle {
  t: number;
  open: number;
  high: number;
  low: number;
  close: number;
}

export function cvdCandles(bars: readonly FpBarOut[]): CvdCandle[] {
  const out: CvdCandle[] = [];
  let acc = 0;
  let day = -1;
  for (const b of bars) {
    const d = Math.floor(b.t / DAY_MS);
    if (d !== day) {
      acc = 0;
      day = d;
    }
    const open = acc;
    acc += b.delta;
    out.push({ t: b.t, open, high: open + b.dmax, low: open + b.dmin, close: acc });
  }
  return out;
}

/** Cumulative delta of big taker orders only (CVD by size), session reset. */
export function bigCvd(bars: readonly FpBarOut[]): { t: number; value: number }[] {
  let acc = 0;
  let day = -1;
  return bars.map((b) => {
    const d = Math.floor(b.t / DAY_MS);
    if (d !== day) {
      acc = 0;
      day = d;
    }
    acc += b.bigDelta;
    return { t: b.t, value: acc };
  });
}

/** ATAS Cluster Statistic rows, per bar. */
export const STAT_ROWS = [
  "volume",
  "delta",
  "deltaPct",
  "maxDelta",
  "minDelta",
  "trades",
  "sessionDelta",
  "volPerSec",
] as const;
export type StatRow = (typeof STAT_ROWS)[number];
export const STAT_LABEL: Record<StatRow, string> = {
  volume: "Volume",
  delta: "Delta",
  deltaPct: "Delta %",
  maxDelta: "Max Δ",
  minDelta: "Min Δ",
  trades: "Trades",
  sessionDelta: "Session Δ",
  volPerSec: "Vol/sec",
};

export function clusterStats(bars: readonly FpBarOut[]): Record<StatRow, number>[] {
  const cvd = cvdCandles(bars);
  return bars.map((b, i) => ({
    volume: b.volume,
    delta: b.delta,
    deltaPct: b.volume > 0 ? (b.delta / b.volume) * 100 : 0,
    maxDelta: b.dmax,
    minDelta: b.dmin,
    trades: b.trades,
    sessionDelta: cvd[i].close,
    volPerSec: b.volume / Math.max(1, (b.end - b.t) / 1000),
  }));
}

/**
 * The engine's bars brought up to the tick: trades the page saw after the engine's newest
 * trade (`asOf`) are added to the bar they fall in (the forming one, or new ones after it).
 * Price, rows, volume and delta update; imbalances and signals stay the engine's until its next
 * refresh (it flags them once a bar has closed). Time bars only.
 */
export function mergeLiveTrades(
  bars: readonly FpBarOut[],
  trades: readonly { price: number; quantity: number; buyerMaker: boolean; timeStamp: number }[],
  asOf: number,
  step: number,
  intervalMs: number,
): FpBarOut[] {
  const fresh = trades.filter((t) => t.timeStamp > asOf && t.price > 0 && t.quantity > 0);
  if (!fresh.length || !intervalMs || !(step > 0)) return bars as FpBarOut[];
  const out = [...bars];
  const touched = new Map<
    number,
    { bar: FpBarOut; rows: Map<number, [number, number, number]>; run: number }
  >();
  const last = bars[bars.length - 1];
  for (const t of fresh) {
    const open = Math.floor(t.timeStamp / intervalMs) * intervalMs;
    if (last && open < last.t) continue; // older than the engine's newest bar: already in it
    let e = touched.get(open);
    if (!e) {
      const base = last && last.t === open ? last : null;
      const bar: FpBarOut = base
        ? { ...base }
        : {
            t: open,
            end: open + intervalMs,
            o: t.price,
            h: t.price,
            l: t.price,
            c: t.price,
            volume: 0,
            delta: 0,
            dmax: 0,
            dmin: 0,
            trades: 0,
            bigDelta: 0,
            poc: t.price,
            rows: [],
            buyImb: [],
            sellImb: [],
          };
      const rows = new Map<number, [number, number, number]>();
      for (const [p, b, a, n] of bar.rows) rows.set(Math.round(p / step), [b, a, n]);
      e = { bar, rows, run: bar.delta };
      touched.set(open, e);
      if (base) out[out.length - 1] = bar;
      else out.push(bar);
    }
    const b = e.bar;
    const sell = t.buyerMaker;
    b.h = Math.max(b.h, t.price);
    b.l = Math.min(b.l, t.price);
    b.c = t.price;
    b.volume += t.quantity;
    b.delta += sell ? -t.quantity : t.quantity;
    b.trades += 1;
    e.run = b.delta;
    b.dmax = Math.max(b.dmax, e.run);
    b.dmin = Math.min(b.dmin, e.run);
    const k = Math.floor(t.price / step + 1e-9);
    const r = e.rows.get(k) ?? [0, 0, 0];
    if (sell) r[0] += t.quantity;
    else r[1] += t.quantity;
    r[2] += 1;
    e.rows.set(k, r);
  }
  for (const { bar, rows } of touched.values()) {
    let best = -1;
    let pocK = 0;
    bar.rows = [...rows.entries()]
      .sort((x, y) => x[0] - y[0])
      .map(([k, [b, a, n]]) => {
        if (a + b > best) {
          best = a + b;
          pocK = k;
        }
        return [round(k * step, step), b, a, n] as [number, number, number, number];
      });
    bar.poc = round(pocK * step, step);
  }
  out.sort((x, y) => x.t - y.t);
  return out;
}

function round(x: number, step: number): number {
  const d = Math.max(0, Math.min(10, -Math.floor(Math.log10(step)) + 2));
  return Number(x.toFixed(d));
}

/** Everything known at the close of bar `idx` (replay): later bars, signals, zones breaks and
 * model answers are cut; the developing session's levels are hidden. */
export function replaySlice(d: OrderflowOut, idx: number): OrderflowOut {
  const bars = d.bars.slice(0, idx + 1);
  const now = bars.length ? bars[bars.length - 1].t : 0;
  const nowEnd = bars.length ? bars[bars.length - 1].end : 0;
  return {
    ...d,
    bars,
    // A session still trading at the replay time: its POC / value area / nodes are not known
    // yet (the engine's are final), so they are hidden; the initial balance once it has closed.
    sessions: d.sessions
      .filter((s) => s.start <= now)
      .map((s) =>
        s.end > nowEnd
          ? {
              ...s,
              complete: false,
              poc: NaN,
              vah: NaN,
              val: NaN,
              hvn: [],
              lvn: [],
              singles: [],
              rows: [],
              ibHigh: s.start + 3_600_000 <= nowEnd ? s.ibHigh : null,
              ibLow: s.start + 3_600_000 <= nowEnd ? s.ibLow : null,
            }
          : s,
      ),
    // Composite and naked POCs are computed over every loaded day: hidden in replay.
    composite: null,
    stacks: d.stacks
      .filter((s) => s.t <= now)
      .map((s) => (s.broken !== null && s.broken > now ? { ...s, broken: null } : s)),
    signals: d.signals.filter((s) => s.known <= now),
    bigTrades: d.bigTrades.filter((b) => b.t < nowEnd),
    confirmations: d.confirmations
      .filter((c) => c.known <= now)
      .map((c) => (c.outcome !== null ? { ...c, outcome: "open" as const } : c)),
    nakedPocs: [],
  };
}

/** Prints of one taker order (same millisecond and side) merged, newest first: Smart Tape. */
export interface TapeOrder {
  time: number;
  price: number;
  low: number;
  high: number;
  qty: number;
  sell: boolean;
  fills: number;
}

export function groupTape(
  trades: readonly { price: number; quantity: number; buyerMaker: boolean; timeStamp: number }[],
): TapeOrder[] {
  const out: TapeOrder[] = [];
  for (const t of trades) {
    const last = out[out.length - 1];
    if (last && last.time === t.timeStamp && last.sell === t.buyerMaker) {
      const q = last.qty + t.quantity;
      last.price = (last.price * last.qty + t.price * t.quantity) / q;
      last.qty = q;
      last.low = Math.min(last.low, t.price);
      last.high = Math.max(last.high, t.price);
      last.fills++;
    } else {
      out.push({
        time: t.timeStamp,
        price: t.price,
        low: t.price,
        high: t.price,
        qty: t.quantity,
        sell: t.buyerMaker,
        fills: 1,
      });
    }
  }
  return out.reverse();
}

/** Tape speed over the last `windowMs`: orders and base volume per second, and the share bought. */
export function tapeSpeed(
  orders: readonly TapeOrder[],
  now: number,
  windowMs = 10_000,
): { perSec: number; volPerSec: number; buyShare: number } {
  let n = 0;
  let v = 0;
  let buy = 0;
  for (const o of orders) {
    if (now - o.time > windowMs) break;
    n++;
    v += o.qty;
    if (!o.sell) buy += o.qty;
  }
  const s = windowMs / 1000;
  return { perSec: n / s, volPerSec: v / s, buyShare: v > 0 ? buy / v : 0.5 };
}

/** Compact number for footprint cells: 1234 → "1.2K", 0.456 → "0.46". */
export function compact(x: number): string {
  const a = Math.abs(x);
  if (a >= 1e9) return `${(x / 1e9).toFixed(1)}B`;
  if (a >= 1e6) return `${(x / 1e6).toFixed(1)}M`;
  if (a >= 1e4) return `${(x / 1e3).toFixed(0)}K`;
  if (a >= 1e3) return `${(x / 1e3).toFixed(1)}K`;
  if (a >= 100) return x.toFixed(0);
  if (a >= 10) return x.toFixed(1);
  if (a >= 1) return x.toFixed(2);
  if (a === 0) return "0";
  return x.toPrecision(2);
}

/** Engine footprint bars in the chart's footprint shape (row index = price / step). */
export function toFootprintBars(bars: readonly FpBarOut[], step: number): FootprintBar[] {
  return bars.map((b) => {
    const rows = new Map<number, { bid: number; ask: number }>();
    for (const [p, bid, ask] of b.rows) rows.set(Math.round(p / step), { bid, ask });
    return {
      openTime: b.t,
      rows,
      volume: b.volume,
      delta: b.delta,
      poc: Math.round(b.poc / step),
    };
  });
}
