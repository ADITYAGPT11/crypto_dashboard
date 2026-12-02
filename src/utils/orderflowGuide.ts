/**
 * Plain-English helpers for the Order Flow page (value read, legend, 4/4 tab) and the Chart's
 * ⚡ Flow panel.
 * Display only: every level, signal and model answer comes from the GreenMTM engine; this file
 * words them and picks which to show. No rule lives here.
 */
import type { ConfirmationOut, FpBarOut, GapCandleOut, OrderflowOut } from "../api/schema";

/** One line per thing drawn on the chart, for the legend and its hover tips. */
export const LINE_HELP = {
  pPOC: "Yesterday's POC: the price where the most volume traded yesterday. Price often returns to it.",
  pVAH: "Yesterday's value area high: 70% of yesterday's volume traded between this and the low.",
  pVAL: "Yesterday's value area low: the bottom edge of where yesterday's volume traded.",
  dPOC: "Today's developing POC: today's busiest price so far (it moves).",
  dVAH: "Today's developing value area high (moves during the day).",
  dVAL: "Today's developing value area low (moves during the day).",
  IBH: "Initial balance high: the top of the first hour of the day.",
  IBL: "Initial balance low: the bottom of the first hour of the day.",
  cPOC: "Composite POC: the busiest price over all loaded days (about two weeks).",
  nPOC: "Naked POC: an old day's busiest price that price has not revisited yet.",
  HVN: "High volume node: a price the market accepted (lots traded). Price slows here.",
  LVN: "Low volume node: a thin price the market rejected. Price moves fast through it.",
  CALL: "Call wall: the strike at or above price with the most call open interest (Deribit, OKX, Bybit, Delta added up). Often read as resistance, because dealers who hedge those calls sell into a rally. Who is long or short the options cannot be seen: an estimate, not a forecast.",
  PUT: "Put wall: the strike at or below price with the most put open interest (every options venue added up). Often read as support, because dealer hedging buys the dip there. An estimate, not a forecast; a broken wall can speed the move up.",
} as const;

export const SIGNAL_HELP: Record<string, string> = {
  A: "Absorption: heavy selling (or buying) hit the level but price did not move. Someone big is soaking it up.",
  R: "Retest held: price came back to an absorption level and it held again.",
  E: "Exhaustion: the push ran out of buyers (or sellers) at the extreme of the bar.",
  T: "Trapped traders: aggressive orders at the bar's end, then price went the other way.",
  D: "Delta divergence: new high (or low) in price but buying (or selling) pressure fell.",
  F: "Failed auction: price poked beyond the bar's range and got no follow-through.",
};

export const STEP_HELP = {
  context: {
    title: "Context",
    plain:
      "Is the market in balance (ranging) or imbalance (trending)? In balance we fade the edges back toward the POC; in imbalance we only trade with the move.",
  },
  arrival: {
    title: "Arrival",
    plain:
      "How did price reach the level? A slow, tired arrival can turn; a fast, forced arrival (big volume, stacked imbalances into it) usually breaks through.",
  },
  reaction: {
    title: "Reaction",
    plain:
      "At the level, does someone defend it? We need absorption, exhaustion or a delta shift: a plain bounce is not a reaction.",
  },
  invalidation: {
    title: "Invalidation",
    plain:
      "Where are we wrong? The stop goes just beyond the level's extreme. If that stop is too far away, there is no trade.",
  },
} as const;

export type StepId = keyof typeof STEP_HELP;
export const STEP_ORDER: StepId[] = ["context", "arrival", "reaction", "invalidation"];

/** Gap candles as footprint bars without cells, merged in time order with the engine's bars.
 * Engine bars win where both exist. */
export function withGapCandles(
  bars: readonly FpBarOut[],
  gaps: readonly GapCandleOut[],
): { bars: FpBarOut[]; candleOnly: Set<number> } {
  if (!gaps.length) return { bars: [...bars], candleOnly: new Set() };
  const have = new Set(bars.map((b) => b.t));
  const extra: FpBarOut[] = gaps
    .filter((g) => !have.has(g.t))
    .map((g) => ({
      t: g.t,
      end: g.end,
      o: g.o,
      h: g.h,
      l: g.l,
      c: g.c,
      volume: g.volume,
      delta: g.delta ?? 0,
      dmax: Math.max(0, g.delta ?? 0),
      dmin: Math.min(0, g.delta ?? 0),
      trades: 0,
      bigDelta: 0,
      poc: g.c,
      rows: [],
      buyImb: [],
      sellImb: [],
    }));
  return {
    bars: [...bars, ...extra].sort((a, b) => a.t - b.t),
    candleOnly: new Set(extra.map((b) => b.t)),
  };
}

export interface NowSummary {
  /** Headline, e.g. "Balance: price is inside yesterday's value". */
  headline: string;
  tone: "up" | "down" | "flat";
  /** What it means for a beginner. */
  hint: string;
  /** Closest of yesterday's three lines. */
  nearest: { label: string; price: number; distPct: number } | null;
}

/** Where price sits against yesterday's value area, worded for a beginner. */
export function nowSummary(d: OrderflowOut, price: number | null): NowSummary {
  const done = [...d.sessions].reverse().find((s) => s.complete && Number.isFinite(s.poc));
  const cur = d.sessions[d.sessions.length - 1];
  const state = cur?.state ?? "unknown";
  if (!done || price === null)
    return {
      headline: "Waiting for a full day of data",
      tone: "flat",
      hint: "Yesterday's value area appears once a complete day has loaded.",
      nearest: null,
    };
  const lines = [
    { label: "yesterday's POC", price: done.poc },
    { label: "yesterday's value high", price: done.vah },
    { label: "yesterday's value low", price: done.val },
  ];
  const nearest = lines
    .map((l) => ({ ...l, distPct: ((price - l.price) / l.price) * 100 }))
    .sort((a, b) => Math.abs(a.distPct) - Math.abs(b.distPct))[0];
  const where =
    price > done.vah
      ? "above"
      : price < done.val
        ? "below"
        : ("inside" as "above" | "below" | "inside");
  const stateWord =
    state === "balance"
      ? "Balance"
      : state === "imbalanceUp"
        ? "Imbalance up"
        : state === "imbalanceDown"
          ? "Imbalance down"
          : "Unclear";
  const headline = `${stateWord}: price is ${where} yesterday's value`;
  const hint =
    state === "imbalanceUp"
      ? "Buyers are in control. Only look for longs on pullbacks to a line; don't fade the move."
      : state === "imbalanceDown"
        ? "Sellers are in control. Only look for shorts on pullbacks to a line; don't fade the move."
        : where === "inside"
          ? "Ranging. Edges (value high / low) tend to turn back toward the POC. Wait for price to reach one."
          : `Price left yesterday's value (${where}). Watch whether it is accepted out there or comes back inside.`;
  return {
    headline,
    tone: state === "imbalanceUp" ? "up" : state === "imbalanceDown" ? "down" : "flat",
    hint,
    nearest,
  };
}

/** The newest level test (any score): the "latest test" card. */
export function latestTest(confs: readonly ConfirmationOut[]): ConfirmationOut | null {
  let best: ConfirmationOut | null = null;
  for (const c of confs) if (!best || c.t > best.t) best = c;
  return best;
}

/** One-line plain verdict for a level test. */
export function testVerdict(c: ConfirmationOut): string {
  if (c.score === 4)
    return c.outcome === "win"
      ? "All four steps passed. It reached +1R before the stop."
      : c.outcome === "loss"
        ? "All four steps passed. The stop was hit first (−1R)."
        : "All four steps passed. Setup is open.";
  const fail = c.checks.find((k) => !k.passed);
  if (!fail) return `${c.score}/4 so far.`;
  if (fail.detail.startsWith("waiting"))
    return `Waiting at ${STEP_HELP[fail.id].title}: ${fail.detail}.`;
  return `Stopped at ${STEP_HELP[fail.id].title} (${c.score}/4): no setup. ${fail.detail}.`;
}

/** A horizontal line for the pattern chart's Order Flow layer. */
export interface FlowLine {
  price: number;
  label: string;
  /** "r,g,b". */
  rgb: string;
  dash: number[];
}

/** Yesterday's POC / value high / value low, and the picked setup's level, entry and stop. */
export function flowLines(d: OrderflowOut, picked: ConfirmationOut | null): FlowLine[] {
  const done = [...d.sessions].reverse().find((s) => s.complete && Number.isFinite(s.poc));
  const out: FlowLine[] = done
    ? [
        { price: done.vah, label: "Yesterday's value high", rgb: "41,98,255", dash: [6, 3] },
        { price: done.poc, label: "Yesterday's POC", rgb: "240,163,94", dash: [] },
        { price: done.val, label: "Yesterday's value low", rgb: "41,98,255", dash: [6, 3] },
      ]
    : [];
  if (picked) {
    out.push({
      price: picked.levelPrice,
      label: `Tested: ${picked.levelLabel}`,
      rgb: "255,255,255",
      dash: [4, 4],
    });
    if (picked.entry !== null)
      out.push({ price: picked.entry, label: "4/4 entry", rgb: "209,212,220", dash: [] });
    if (picked.stop !== null)
      out.push({ price: picked.stop, label: "4/4 stop", rgb: "242,54,69", dash: [3, 3] });
  }
  return out;
}
