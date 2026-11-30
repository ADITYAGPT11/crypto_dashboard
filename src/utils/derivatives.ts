/**
 * Derivatives positioning for the Order Flow page: open interest (how many contracts are open)
 * and liquidations (positions the exchange force-closed). Free, keyless sources: Binance USDⓈ-M
 * first (the same venue as the footprint), OKX swaps as the fallback.
 *
 * Every parser takes raw JSON and returns clean values (or an empty list / null), so a changed
 * or refused response degrades to "unavailable" instead of wrong numbers.
 */
import { parseForceOrder } from "./marketOverview";

export type DerivExchange = "BINANCE" | "OKX";

/** Open interest at one moment, in USD notional. */
export interface OiPoint {
  t: number;
  usd: number;
}

/** One forced close. `side` = the position that was liquidated ("long" = a forced sell). */
export interface Liq {
  t: number;
  price: number;
  usd: number;
  side: "long" | "short";
  ex: DerivExchange;
}

function num(v: unknown): number {
  const n = typeof v === "string" ? Number(v) : typeof v === "number" ? v : Number.NaN;
  return Number.isFinite(n) ? n : Number.NaN;
}

function okxData(raw: unknown): unknown[] {
  const o = raw as { code?: unknown; data?: unknown } | null;
  return o && String(o.code) === "0" && Array.isArray(o.data) ? o.data : [];
}

/** BTC-USDT → BTC-USDT-SWAP */
export function okxSwap(symbol: string): string {
  return `${symbol}-SWAP`;
}

/** Binance `/futures/data/openInterestHist` → ascending OI points. */
export function parseBinanceOiHist(raw: unknown): OiPoint[] {
  if (!Array.isArray(raw)) return [];
  const out: OiPoint[] = [];
  for (const r of raw) {
    const o = r as Record<string, unknown> | null;
    const t = num(o?.timestamp);
    const usd = num(o?.sumOpenInterestValue);
    if (Number.isFinite(t) && Number.isFinite(usd)) out.push({ t, usd });
  }
  return out.sort((a, b) => a.t - b.t);
}

/** OKX `/public/open-interest` (now) → one point. The history endpoint (rubik) sends no CORS
 * header, so a browser builds OKX history from these snapshots. */
export function parseOkxOiNow(raw: unknown): OiPoint | null {
  const o = okxData(raw)[0] as Record<string, unknown> | undefined;
  const t = num(o?.ts);
  const usd = num(o?.oiUsd);
  return Number.isFinite(t) && Number.isFinite(usd) ? { t, usd } : null;
}

/** OKX `/public/instruments` → contract value in base units (BTC-USDT-SWAP: 0.01 BTC). */
export function parseOkxCtVal(raw: unknown): number | null {
  const o = okxData(raw)[0] as Record<string, unknown> | undefined;
  const v = num(o?.ctVal);
  return Number.isFinite(v) && v > 0 ? v : null;
}

/** OKX `/public/liquidation-orders` (filled) → liquidations. `sz` is in contracts. */
export function parseOkxLiquidations(raw: unknown, ctVal: number, instId?: string): Liq[] {
  const out: Liq[] = [];
  for (const g of okxData(raw)) {
    const grp = g as { details?: unknown; instId?: unknown } | null;
    if (instId && grp?.instId !== instId) continue;
    const details = grp?.details;
    if (!Array.isArray(details)) continue;
    for (const d of details) {
      const o = d as Record<string, unknown> | null;
      const t = num(o?.ts ?? o?.time);
      const price = num(o?.bkPx);
      const sz = num(o?.sz);
      if (!Number.isFinite(t) || !Number.isFinite(price) || !Number.isFinite(sz)) continue;
      // posSide is "long"/"short" in hedge mode; "net" falls back to the order side.
      const side =
        o?.posSide === "long" || o?.posSide === "short"
          ? o.posSide
          : o?.side === "sell"
            ? "long"
            : "short";
      out.push({ t, price, usd: sz * ctVal * price, side, ex: "OKX" });
    }
  }
  return out;
}

/** Funding: the rate for the current period in percent, and when it is charged (ms). */
export interface Funding {
  pct: number;
  next: number;
  ex: DerivExchange;
}

/** Binance `/fapi/v1/premiumIndex?symbol=…` → funding. */
export function parseBinanceFunding(raw: unknown): Funding | null {
  const o = raw as Record<string, unknown> | null;
  const r = num(o?.lastFundingRate);
  return Number.isFinite(r) ? { pct: r * 100, next: num(o?.nextFundingTime), ex: "BINANCE" } : null;
}

/** OKX `/public/funding-rate` → funding. */
export function parseOkxFunding(raw: unknown): Funding | null {
  const o = okxData(raw)[0] as Record<string, unknown> | undefined;
  const r = num(o?.fundingRate);
  return Number.isFinite(r) ? { pct: r * 100, next: num(o?.fundingTime), ex: "OKX" } : null;
}

/** Binance `<symbol>@forceOrder` message → a liquidation, or null. */
export function parseBinanceLiq(raw: unknown): Liq | null {
  const l = parseForceOrder(raw);
  return l ? { t: l.time, price: l.price, usd: l.usd, side: l.side, ex: "BINANCE" } : null;
}

/** New liquidations merged in (deduplicated, ascending), only those at or after `cutoff`. */
export function mergeLiqs(prev: readonly Liq[], add: readonly Liq[], cutoff: number, max = 5000) {
  const seen = new Set<string>();
  const out: Liq[] = [];
  for (const l of [...prev, ...add]) {
    if (l.t < cutoff) continue;
    const k = `${l.ex}|${l.t}|${l.price}|${l.usd}|${l.side}`;
    if (seen.has(k)) continue;
    seen.add(k);
    out.push(l);
  }
  out.sort((a, b) => a.t - b.t);
  return out.length > max ? out.slice(out.length - max) : out;
}

interface Span {
  t: number;
  end: number;
}

/** OI at each bar's close: the newest point at or before the bar's end (no later point). */
export function oiByBar(
  bars: readonly Span[],
  pts: readonly OiPoint[],
): { t: number; value: number }[] {
  const out: { t: number; value: number }[] = [];
  let k = -1;
  for (const b of bars) {
    while (k + 1 < pts.length && pts[k + 1].t <= b.end) k++;
    // A point older than two bars is stale: leave the bar without a value.
    if (k >= 0 && b.end - pts[k].t <= 2 * Math.max(b.end - b.t, 300_000))
      out.push({ t: b.t, value: pts[k].usd });
  }
  return out;
}

/** Liquidations summed per bar and side, at their USD-weighted price (for chart markers). */
export interface LiqBubble {
  /** Bar index into `bars`. */
  i: number;
  side: "long" | "short";
  price: number;
  usd: number;
  n: number;
}

export function liqBubbles(bars: readonly Span[], liqs: readonly Liq[]): LiqBubble[] {
  const acc = new Map<string, LiqBubble & { pv: number }>();
  let i = 0;
  for (const l of [...liqs].sort((a, b) => a.t - b.t)) {
    while (i < bars.length && bars[i].end <= l.t) i++;
    if (i >= bars.length) break;
    if (l.t < bars[i].t) continue;
    const key = `${i}|${l.side}`;
    const cur = acc.get(key) ?? { i, side: l.side, price: 0, usd: 0, n: 0, pv: 0 };
    cur.usd += l.usd;
    cur.pv += l.price * l.usd;
    cur.n += 1;
    acc.set(key, cur);
  }
  return [...acc.values()].map(({ pv, ...b }) => ({ ...b, price: b.usd > 0 ? pv / b.usd : 0 }));
}

/** Percent change of open interest over the last `windowMs` (null without two points). */
export function oiChangePct(pts: readonly OiPoint[], windowMs: number): number | null {
  if (pts.length < 2) return null;
  const last = pts[pts.length - 1];
  let base: OiPoint | null = null;
  for (const p of pts) if (p.t <= last.t - windowMs) base = p;
  if (!base) return null;
  return base.usd > 0 ? ((last.usd - base.usd) / base.usd) * 100 : null;
}

/** Long and short liquidations (USD) at or after `since`. */
export function liqTotals(liqs: readonly Liq[], since: number) {
  let long = 0;
  let short = 0;
  for (const l of liqs) {
    if (l.t < since) continue;
    if (l.side === "long") long += l.usd;
    else short += l.usd;
  }
  return { long, short };
}
