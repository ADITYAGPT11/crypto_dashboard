/**
 * Options call / put walls on the Order Flow page: turning the engine's recorded wall
 * snapshots (`/api/v1/options`, one per minute) into chart segments, and the strike ladder
 * for the Options tab. The wall rule itself lives in the engine (`analysis/options.py`).
 */
import type { OptionStrikeOut, OptionWallPointOut } from "../api/schema";

export type WallExpiry = "all" | "next" | "7d" | "30d";

export const WALL_EXPIRIES: [WallExpiry, string, string][] = [
  ["all", "All", "Every listed expiry"],
  ["next", "Next", "Only the nearest expiry still open"],
  ["7d", "7 d", "Expiring within 7 days"],
  ["30d", "30 d", "Expiring within 30 days"],
];

/** One wall held at `price` from `from` to `to` (ms). */
export interface WallSegment {
  price: number;
  from: number;
  to: number;
}

export interface WallLines {
  call: WallSegment[];
  put: WallSegment[];
}

/**
 * Consecutive snapshots with the same wall merge into one segment; a gap longer than `maxGapMs`
 * (the engine was off) ends it, so a wall is never drawn where nobody saw it. Snapshots after
 * `until` (replay) are left out. The last segment lasts `holdMs` past its snapshot (the next
 * poll), never beyond `until`.
 */
export function wallSegments(
  history: readonly OptionWallPointOut[],
  side: "callWall" | "putWall",
  until: number,
  maxGapMs = 5 * 60_000,
  holdMs = 60_000,
): WallSegment[] {
  const out: WallSegment[] = [];
  let cur: WallSegment | null = null;
  let lastT = -Infinity;
  for (const p of history) {
    if (p.t > until) break;
    const price = p[side] ?? null;
    const gap = p.t - lastT > maxGapMs;
    if (cur && (gap || price !== cur.price)) {
      cur.to = gap ? lastT + holdMs : p.t;
      out.push(cur);
      cur = null;
    }
    if (price !== null && !cur) cur = { price, from: p.t, to: p.t };
    lastT = p.t;
  }
  if (cur) {
    cur.to = Math.min(until, lastT + holdMs);
    out.push(cur);
  }
  return out;
}

export function wallLines(history: readonly OptionWallPointOut[], until: number): WallLines {
  return {
    call: wallSegments(history, "callWall", until),
    put: wallSegments(history, "putWall", until),
  };
}

/** Strikes within ±`band` of spot (fraction), high to low, and the largest side for scaling. */
export function strikeLadder(
  strikes: readonly OptionStrikeOut[],
  spot: number | null | undefined,
  band = 0.2,
): { rows: OptionStrikeOut[]; max: number } {
  if (!spot) return { rows: [], max: 0 };
  const rows = strikes
    .filter((s) => Math.abs(s.strike - spot) <= spot * band && s.callUsd + s.putUsd > 0)
    .sort((a, b) => b.strike - a.strike);
  const max = rows.reduce((m, s) => Math.max(m, s.callUsd, s.putUsd), 0);
  return { rows, max };
}

/** Percent distance from spot, signed ("+4.2%"). */
export function fromSpot(price: number, spot: number): string {
  const d = ((price - spot) / spot) * 100;
  return `${d >= 0 ? "+" : "−"}${Math.abs(d).toFixed(1)}%`;
}
