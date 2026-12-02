/**
 * Positioning helpers for the Order Flow chart and Reads: open interest and liquidations
 * (collected by the GreenMTM engine from every venue, `feeds/`), aligned to the chart's bars.
 * Pure functions; the browser no longer parses exchange messages itself.
 */
import type { FlowVenueOut } from "../api/schema";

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
  ex: FlowVenueOut["venue"];
}

/** Funding across venues: the mean rate (percent per period) and how many venues report. */
export interface Funding {
  pct: number;
  venues: number;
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
