/**
 * "Reads": the standard uses of order flow, each turned into one plain observation of what the
 * data shows now. Wording and arithmetic only: every pattern (absorption, stacks, value area,
 * state) comes from the GreenMTM engine; this file never detects anything itself. These are
 * observations, not signals or forecasts.
 */
import type { FpBarOut, OrderflowOut } from "../api/schema";
import type { BookSample } from "./liquidityHeatmap";
import { liqTotals, oiChangePct, type Funding, type Liq, type OiPoint } from "./derivatives";
import { compact } from "./orderflowView";
import { nowSummary } from "./orderflowGuide";

export type ReadId =
  | "aggression"
  | "absorption"
  | "imbalance"
  | "value"
  | "liquidity"
  | "bigPlayers"
  | "positioning";

export interface Read {
  id: ReadId;
  /** The standard tool that answers it. */
  tool: string;
  /** The question traders ask of that tool. */
  question: string;
  /** What the data shows now (one sentence). */
  now: string;
  tone: "up" | "down" | "flat";
  /** How traders usually read it (textbook), shown under the observation. */
  how: string;
  /** Bar time to jump to on the chart, if the read points at one. */
  focusT?: number;
}

export interface ReadsInput {
  data: OrderflowOut;
  bars: readonly FpBarOut[];
  price: number | null;
  book: BookSample | null;
  oi: readonly OiPoint[];
  liqs: readonly Liq[];
  funding: Funding | null;
  /** Last hour's taker flow summed over every venue (engine `feeds/`), null while loading. */
  venues: VenueTotals | null;
}

export interface MarketTotal {
  delta: number;
  volume: number;
  /** Venues that traded in the window. */
  venues: number;
}
export interface VenueTotals {
  perp: MarketTotal;
  spot: MarketTotal;
}

const HOUR = 3_600_000;

const pct = (x: number) => `${x >= 0 ? "+" : ""}${x.toFixed(2)}%`;
const tone = (x: number): Read["tone"] => (x > 0 ? "up" : x < 0 ? "down" : "flat");

function fmtPrice(p: number, step: number): string {
  const d = step > 0 ? Math.max(0, Math.min(10, -Math.floor(Math.log10(step)) + 1)) : 2;
  return p.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
}

/** Bars of the last hour (by the newest bar's close). */
function lastHour(bars: readonly FpBarOut[]): FpBarOut[] {
  if (!bars.length) return [];
  const end = bars[bars.length - 1].end;
  return bars.filter((b) => b.end > end - HOUR);
}

const share = (t: MarketTotal) => Math.round(((t.volume + t.delta) / 2 / t.volume) * 100);
const usd = (x: number) => `${x < 0 ? "−" : "+"}$${compact(Math.abs(x))}`;

/** All venues: perps and spot, and whether they agree (spot-led vs leverage-led moves). */
function allVenues(v: VenueTotals | null): string {
  if (!v || (v.perp.volume <= 0 && v.spot.volume <= 0)) return "";
  const bits: string[] = [];
  if (v.perp.volume > 0)
    bits.push(`perps Δ ${usd(v.perp.delta)} (buys ${share(v.perp)}%, ${v.perp.venues} venues)`);
  if (v.spot.volume > 0)
    bits.push(`spot Δ ${usd(v.spot.delta)} (buys ${share(v.spot)}%, ${v.spot.venues} venues)`);
  const both = v.perp.volume > 0 && v.spot.volume > 0 && v.perp.delta !== 0 && v.spot.delta !== 0;
  const agree = both
    ? Math.sign(v.perp.delta) === Math.sign(v.spot.delta)
      ? " Spot and perps agree."
      : " Spot and perps disagree."
    : "";
  return ` All venues: ${bits.join(", ")}.${agree}`;
}

function aggression(bars: readonly FpBarOut[], venues: VenueTotals | null): Read {
  const base = {
    id: "aggression" as const,
    tool: "Delta / CVD",
    question: "Who is hitting market orders, buyers or sellers?",
    how: "Delta = market buys − market sells. When price and delta disagree (heavy selling but price holds), the aggressors are being absorbed. A move bought on spot is usually read as sturdier than one driven by leveraged perps.",
  };
  const h = lastHour(bars);
  const vol = h.reduce((s, b) => s + b.volume, 0);
  if (!h.length || vol <= 0) return { ...base, now: "No trades in the last hour.", tone: "flat" };
  const delta = h.reduce((s, b) => s + b.delta, 0);
  const move = ((h[h.length - 1].c - h[0].o) / h[0].o) * 100;
  const buyShare = (vol + delta) / 2 / vol;
  const disagree = Math.abs(move) >= 0.05 && delta !== 0 && Math.sign(delta) !== Math.sign(move);
  return {
    ...base,
    now:
      `Last hour, Binance perp: market buys ${Math.round(buyShare * 100)}% of volume (Δ ${delta >= 0 ? "+" : ""}${compact(delta)}), price ${pct(move)}.` +
      (disagree ? " Price and delta disagree." : "") +
      allVenues(venues),
    tone: disagree ? "flat" : tone(delta),
  };
}

function absorption(d: OrderflowOut, bars: readonly FpBarOut[]): Read {
  const base = {
    id: "absorption" as const,
    tool: "Footprint",
    question: "Is someone absorbing the push, or is it running out?",
    how: "Absorption: heavy market orders at a price that will not give way. Exhaustion: the push fades row by row at the extreme. Only meaningful at a real level.",
  };
  const kinds = new Set(["absorption", "absorptionRetest", "exhaustion", "trapped"]);
  const recent = bars.length ? bars[Math.max(0, bars.length - 24)].t : 0;
  const s = [...d.signals]
    .filter((x) => kinds.has(x.kind) && x.t >= recent)
    .sort((a, b) => b.known - a.known)[0];
  if (!s)
    return {
      ...base,
      now: "No absorption, exhaustion or trapped traders in the last 24 bars.",
      tone: "flat",
    };
  const name = {
    absorption: "Absorption",
    absorptionRetest: "Absorption retest held",
    exhaustion: "Exhaustion",
    trapped: "Trapped traders",
  }[s.kind as "absorption" | "absorptionRetest" | "exhaustion" | "trapped"];
  const side = s.direction === "long" ? "buyers defending" : "sellers defending";
  const ago = bars.length - 1 - bars.findIndex((b) => b.t === s.t);
  return {
    ...base,
    now: `${name} (${side}) at ${fmtPrice(s.price, d.step)}, ${ago} bar${ago === 1 ? "" : "s"} ago: ${s.detail}`,
    tone: s.direction === "long" ? "up" : "down",
    focusT: s.t,
  };
}

function imbalance(d: OrderflowOut, price: number | null): Read {
  const base = {
    id: "imbalance" as const,
    tool: "Footprint (imbalances)",
    question: "Where did one side overwhelm the other?",
    how: "3+ prices in a row where one side traded 3× the other. Unbroken zones often act as support / resistance on return; a breakout without them tends to drift.",
  };
  const open = d.stacks.filter((s) => s.broken === null);
  if (price === null || !open.length)
    return { ...base, now: "No unbroken stacked imbalance zone.", tone: "flat" };
  const below = open
    .filter((s) => s.direction === "long" && s.high <= price)
    .sort((a, b) => b.high - a.high)[0];
  const above = open
    .filter((s) => s.direction === "short" && s.low >= price)
    .sort((a, b) => a.low - b.low)[0];
  const part = (s: (typeof open)[number], word: string) =>
    `${word} ${fmtPrice(s.low, d.step)}–${fmtPrice(s.high, d.step)} (${pct((((s.low + s.high) / 2 - price) / price) * 100)})`;
  const bits = [
    below && part(below, "buyers' zone below at"),
    above && part(above, "sellers' zone above at"),
  ].filter(Boolean);
  if (!bits.length)
    return {
      ...base,
      now: "Unbroken zones exist, but none on the defending side of price.",
      tone: "flat",
    };
  const near =
    below && above ? (price - below.high < above.low - price ? below : above) : (below ?? above)!;
  return {
    ...base,
    now: `Nearest unbroken: ${bits.join("; ")}.`,
    tone: below && !above ? "up" : above && !below ? "down" : "flat",
    focusT: near.t,
  };
}

function value(d: OrderflowOut, price: number | null): Read {
  const s = nowSummary(d, price);
  return {
    id: "value",
    tool: "Volume profile",
    question: "Where did the market agree on value?",
    now:
      s.headline +
      (s.nearest
        ? `. Nearest: ${s.nearest.label} ${fmtPrice(s.nearest.price, d.step)} (${pct(s.nearest.distPct)}).`
        : "."),
    tone: s.tone,
    how: "POC = busiest price; value area = 70% of volume. Inside value the edges tend to turn price; outside, watch whether price is accepted (time + volume) or rejected back in.",
  };
}

function liquidity(book: BookSample | null, price: number | null): Read {
  const base = {
    id: "liquidity" as const,
    tool: "Order book / heatmap",
    question: "Where are limit orders waiting?",
    how: "Large resting orders can stop price, get eaten (breakout) or be pulled before price arrives. They can be spoofed: what traded matters more than what is shown.",
  };
  if (!book || price === null)
    return { ...base, now: "Connecting to the order books…", tone: "flat" };
  const lo = price * 0.99;
  const hi = price * 1.01;
  let bid: [number, number] | null = null;
  let ask: [number, number] | null = null;
  for (const [k, usd] of book.bids) {
    const p = k * book.bucket;
    if (p >= lo && p <= price && (!bid || usd > bid[1])) bid = [p, usd];
  }
  for (const [k, usd] of book.asks) {
    const p = k * book.bucket;
    if (p <= hi && p >= price && (!ask || usd > ask[1])) ask = [p, usd];
  }
  if (!bid && !ask) return { ...base, now: "No resting orders within 1% of price.", tone: "flat" };
  const d = (p: number) => pct(((p - price) / price) * 100);
  const bits = [
    bid && `bid $${compact(bid[1])} at ${fmtPrice(bid[0], book.bucket)} (${d(bid[0])})`,
    ask && `ask $${compact(ask[1])} at ${fmtPrice(ask[0], book.bucket)} (${d(ask[0])})`,
  ].filter(Boolean);
  const t = bid && ask ? tone(bid[1] - ask[1]) : "flat";
  return { ...base, now: `Biggest within 1%: ${bits.join(" · ")}.`, tone: t };
}

function bigPlayers(d: OrderflowOut, bars: readonly FpBarOut[]): Read {
  const base = {
    id: "bigPlayers" as const,
    tool: "Time & sales (big prints)",
    question: "Are large orders hitting, and which way?",
    how: "Big market orders show urgency. Their owner can't be identified, and a big buy into a wall that holds is absorption, not strength.",
  };
  const from = bars.length ? bars[bars.length - 1].end - HOUR : 0;
  const h = d.bigTrades.filter((b) => b.t >= from);
  if (!h.length) return { ...base, now: "No big orders in the last hour.", tone: "flat" };
  const buys = h.filter((b) => b.direction === "long");
  const sells = h.filter((b) => b.direction === "short");
  const q = (xs: typeof h) => compact(xs.reduce((s, b) => s + b.qty, 0));
  const newest = [...h].sort((a, b) => b.t - a.t)[0];
  return {
    ...base,
    now: `Last hour: ${buys.length} big buy${buys.length === 1 ? "" : "s"} (${q(buys)}) vs ${sells.length} big sell${sells.length === 1 ? "" : "s"} (${q(sells)}).`,
    tone: tone(buys.reduce((s, b) => s + b.qty, 0) - sells.reduce((s, b) => s + b.qty, 0)),
    focusT: bars.find((b) => b.t <= newest.t && newest.t < b.end)?.t,
  };
}

/** The textbook price × open-interest reading (four cases). */
export function oiReading(priceChg: number, oiChg: number): string {
  if (priceChg >= 0 && oiChg >= 0) return "price ↑ OI ↑: new positions opening with the rise";
  if (priceChg >= 0) return "price ↑ OI ↓: the rise is shorts closing, not new buying";
  if (oiChg >= 0) return "price ↓ OI ↑: new positions opening with the drop";
  return "price ↓ OI ↓: longs closing or being liquidated";
}

function positioning(
  bars: readonly FpBarOut[],
  oi: readonly OiPoint[],
  liqs: readonly Liq[],
  funding: Funding | null,
): Read {
  const base = {
    id: "positioning" as const,
    tool: "Open interest · funding · liquidations",
    question: "Are positions opening or closing, and who is forced out?",
    how: "Rising OI = new money; falling OI = positions closing. Positive funding = longs pay shorts (crowded long). Liquidation bursts are forced orders and often mark exhaustion.",
  };
  const h = lastHour(bars);
  const oiChg = oiChangePct(oi, HOUR);
  const parts: string[] = [];
  let t: Read["tone"] = "flat";
  if (h.length && oiChg !== null) {
    const move = ((h[h.length - 1].c - h[0].o) / h[0].o) * 100;
    parts.push(`1h: price ${pct(move)}, OI all venues ${pct(oiChg)} (${oiReading(move, oiChg)})`);
    t = oiChg >= 0 ? tone(move) : "flat";
  } else parts.push("Open interest loading or unavailable");
  if (funding)
    parts.push(
      `funding avg ${funding.pct >= 0 ? "+" : ""}${funding.pct.toFixed(4)}% (${funding.venues} venues)`,
    );
  const end = bars.length ? bars[bars.length - 1].end : 0;
  const l = liqTotals(liqs, end - HOUR);
  if (l.long + l.short > 0)
    parts.push(`liquidated 1h: longs $${compact(l.long)}, shorts $${compact(l.short)}`);
  return { ...base, now: `${parts.join(" · ")}.`, tone: t };
}

/** All seven reads, in the order a trader usually checks them (context first). */
export function flowReads(x: ReadsInput): Read[] {
  return [
    value(x.data, x.price),
    aggression(x.bars, x.venues),
    absorption(x.data, x.bars),
    imbalance(x.data, x.price),
    liquidity(x.book, x.price),
    bigPlayers(x.data, x.bars),
    positioning(x.bars, x.oi, x.liqs, x.funding),
  ];
}
