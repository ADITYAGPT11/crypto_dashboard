/**
 * Pure helpers for the Strategy Optimizer page: parsing range inputs, counting combinations,
 * grid coordinates, slicing the N-d result grid into 2D / 3D views, colour scales and the 3D
 * projection. Every figure comes from the engine (`backend/src/greenmtm/optimize/`); nothing
 * here computes a backtest.
 */

/** Axis ids in grid order (last axis fastest), as the engine defines them. */
export const AXES = ["ema", "tf", "angle", "angle_lb", "rr", "atr", "mult", "stop"] as const;
export type AxisId = (typeof AXES)[number];

// -- range inputs -----------------------------------------------------------------------------

export type Parsed<T> = { ok: true; values: T[] } | { ok: false; error: string };

/** Numbers: "15, 25, 35" or a range "15:45:10" (start:stop:step, stop included). */
export function parseNumbers(text: string, opts: { int?: boolean } = {}): Parsed<number> {
  const out: number[] = [];
  for (const raw of text.split(",")) {
    const part = raw.trim();
    if (!part) continue;
    if (part.includes(":")) {
      const [a, b, s] = part.split(":").map((x) => Number(x.trim()));
      const step = s ?? 1;
      if (![a, b, step].every(Number.isFinite) || step <= 0 || b < a)
        return { ok: false, error: `“${part}”: use start:stop:step` };
      const n = Math.floor((b - a) / step + 1e-9) + 1;
      if (n > 200) return { ok: false, error: `“${part}” makes ${n} values` };
      for (let i = 0; i < n; i++) out.push(round(a + i * step));
    } else {
      const v = Number(part);
      if (!Number.isFinite(v)) return { ok: false, error: `“${part}” is not a number` };
      out.push(v);
    }
  }
  if (opts.int && out.some((v) => !Number.isInteger(v)))
    return { ok: false, error: "whole numbers only" };
  return dedupe(out);
}

/** EMA pairs: "9/21, 20/50". */
export function parsePairs(text: string): Parsed<[number, number]> {
  const out: [number, number][] = [];
  for (const raw of text.split(",")) {
    const part = raw.trim();
    if (!part) continue;
    const m = /^(\d+)\s*\/\s*(\d+)$/.exec(part);
    if (!m) return { ok: false, error: `“${part}”: write fast/slow, e.g. 9/21` };
    const f = Number(m[1]);
    const s = Number(m[2]);
    if (f >= s) return { ok: false, error: `${part}: fast must be below slow` };
    out.push([f, s]);
  }
  if (!out.length) return { ok: false, error: "add at least one pair" };
  const seen = new Set<string>();
  return { ok: true, values: out.filter((p) => !seen.has(p.join("/")) && seen.add(p.join("/"))) };
}

/** R:R targets: "1.5, 2, 3, none". */
export function parseTargets(text: string): Parsed<number | null> {
  const parts = text.split(",").map((p) => p.trim().toLowerCase());
  const none = parts.some((p) => p === "none" || p === "-");
  const rest = parts.filter((p) => p && p !== "none" && p !== "-");
  if (!rest.length)
    return none ? { ok: true, values: [null] } : { ok: false, error: "add a target or none" };
  const nums = parseNumbers(rest.join(","));
  if (!nums.ok) return nums;
  const values: (number | null)[] = [...nums.values];
  if (none) values.push(null);
  return values.length ? { ok: true, values } : { ok: false, error: "add a target or none" };
}

function round(x: number): number {
  return Math.round(x * 1e6) / 1e6;
}

function dedupe(xs: number[]): Parsed<number> {
  const values = [...new Set(xs)];
  return values.length ? { ok: true, values } : { ok: false, error: "add at least one value" };
}

/** Every combination of the axis lists. */
export function countCombinations(sizes: readonly number[]): number {
  return sizes.reduce((a, b) => a * b, 1);
}

// -- grid coordinates -------------------------------------------------------------------------

export function coordsOf(index: number, shape: readonly number[]): number[] {
  const out = Array.from({ length: shape.length }, () => 0);
  for (let k = shape.length - 1; k >= 0; k--) {
    out[k] = index % shape[k];
    index = Math.floor(index / shape[k]);
  }
  return out;
}

export function indexOf(coords: readonly number[], shape: readonly number[]): number {
  let i = 0;
  for (let k = 0; k < shape.length; k++) i = i * shape[k] + coords[k];
  return i;
}

/** Configurations one step away along one axis. */
export function neighbourIndices(index: number, shape: readonly number[]): number[] {
  const c = coordsOf(index, shape);
  const out: number[] = [];
  for (let k = 0; k < shape.length; k++)
    for (const d of [-1, 1]) {
      const v = c[k] + d;
      if (v >= 0 && v < shape[k])
        out.push(indexOf([...c.slice(0, k), v, ...c.slice(k + 1)], shape));
    }
  return out;
}

// -- slicing the grid ---------------------------------------------------------------------------

/** How an axis that is not drawn is reduced: a fixed position, the best or the median. */
export type Fix = number | "best" | "median";

export interface Cell {
  /** Value shown (NaN = not run yet). */
  value: number;
  /** Configuration the cell stands for (for "median": the one closest to the median). */
  index: number;
  /** Positions on the drawn axes. */
  at: number[];
}

/**
 * Cells of a view drawing ``drawn`` axes, every other axis reduced by ``fix``.
 * ``better`` decides which value "best" picks.
 */
export function slice(
  values: readonly (number | null)[],
  shape: readonly number[],
  drawn: readonly number[],
  fix: readonly Fix[],
  better: "high" | "low",
): Cell[] {
  const free = shape
    .map((_, k) => k)
    .filter((k) => !drawn.includes(k) && typeof fix[k] !== "number");
  const cells: Cell[] = [];
  const drawnSizes = drawn.map((k) => shape[k]);
  const freeSizes = free.map((k) => shape[k]);
  const nDrawn = countCombinations(drawnSizes);
  const nFree = countCombinations(freeSizes);
  const base = shape.map((_, k) => (typeof fix[k] === "number" ? (fix[k] as number) : 0));
  for (let d = 0; d < nDrawn; d++) {
    const at = coordsOf(d, drawnSizes);
    const c = [...base];
    drawn.forEach((k, j) => (c[k] = at[j]));
    const got: { v: number; i: number }[] = [];
    for (let f = 0; f < nFree; f++) {
      const fc = coordsOf(f, freeSizes);
      free.forEach((k, j) => (c[k] = fc[j]));
      const i = indexOf(c, shape);
      const v = values[i];
      if (v !== null && v !== undefined && Number.isFinite(v)) got.push({ v, i });
    }
    if (!got.length) {
      free.forEach((k) => (c[k] = 0));
      cells.push({ value: NaN, index: indexOf(c, shape), at });
      continue;
    }
    const reduceMode = free.length ? (fix[free[0]] as "best" | "median") : "best";
    const mode = free.some((k) => fix[k] === "median") ? "median" : reduceMode;
    if (mode === "median") {
      const sorted = [...got].sort((a, b) => a.v - b.v);
      const mid = sorted.length / 2;
      const med =
        sorted.length % 2 ? sorted[Math.floor(mid)].v : (sorted[mid - 1].v + sorted[mid].v) / 2;
      const near = sorted.reduce((a, b) => (Math.abs(b.v - med) < Math.abs(a.v - med) ? b : a));
      cells.push({ value: med, index: near.i, at });
    } else {
      const pick = got.reduce((a, b) => ((better === "high" ? b.v > a.v : b.v < a.v) ? b : a));
      cells.push({ value: pick.v, index: pick.i, at });
    }
  }
  return cells;
}

// -- colour -----------------------------------------------------------------------------------

export interface Scale {
  min: number;
  max: number;
  /** Signed metric (profit, return): red below zero, grey at zero, green above. */
  diverging: boolean;
  better: "high" | "low";
}

const SIGNED = new Set([
  "net_pct",
  "net",
  "expectancy",
  "expectancy_r",
  "sharpe",
  "is_net_pct",
  "oos_net_pct",
  "nb_median",
  "cagr_pct",
  "funding",
]);

export function scaleFor(metric: string, better: "high" | "low", values: readonly number[]): Scale {
  const ok = values.filter(Number.isFinite).sort((a, b) => a - b);
  if (!ok.length) return { min: 0, max: 1, diverging: SIGNED.has(metric), better };
  // Clip the colour range at the 2nd / 98th percentile so one outlier does not wash out the rest.
  const q = (p: number) =>
    ok[Math.min(ok.length - 1, Math.max(0, Math.round(p * (ok.length - 1))))];
  const min = q(0.02);
  let max = q(0.98);
  if (metric === "pf") max = Math.min(max, 4);
  if (SIGNED.has(metric)) {
    const m = Math.max(Math.abs(min), Math.abs(max)) || 1;
    return { min: -m, max: m, diverging: true, better };
  }
  if (min === max) max = min + 1;
  return { min, max, diverging: false, better };
}

const DOWN: [number, number, number] = [244, 112, 103]; // --t-down
const MID: [number, number, number] = [58, 66, 78]; // neutral grey
const UP: [number, number, number] = [86, 211, 100]; // --t-up
const SEQ_LO: [number, number, number] = [26, 40, 60];
const SEQ_HI: [number, number, number] = [124, 186, 255]; // lighter --t-signal

function mix(a: readonly number[], b: readonly number[], t: number): string {
  const c = a.map((x, i) => Math.round(x + (b[i] - x) * t));
  return `rgb(${c[0]}, ${c[1]}, ${c[2]})`;
}

/** Colour of a value; "good" is green / bright whichever way the metric is better. */
export function colorOf(v: number, s: Scale): string {
  if (!Number.isFinite(v)) return "rgba(255,255,255,0.04)";
  const t = Math.max(0, Math.min(1, (v - s.min) / (s.max - s.min)));
  const g = s.better === "high" ? t : 1 - t;
  if (s.diverging) return g < 0.5 ? mix(DOWN, MID, g * 2) : mix(MID, UP, (g - 0.5) * 2);
  return mix(SEQ_LO, SEQ_HI, g);
}

/** Readable text colour on a cell colour from ``colorOf`` (dark ink on light cells). */
export function inkOn(rgb: string): string {
  const m = /(\d+),\s*(\d+),\s*(\d+)/.exec(rgb);
  if (!m) return "#e6edf3";
  const lum = 0.2126 * Number(m[1]) + 0.7152 * Number(m[2]) + 0.0722 * Number(m[3]);
  return lum > 120 ? "#0b0f14" : "#e6edf3";
}

/** 0..1 "goodness" of a value on its scale (used for cube size / opacity in 3D). */
export function goodness(v: number, s: Scale): number {
  if (!Number.isFinite(v)) return 0;
  const t = Math.max(0, Math.min(1, (v - s.min) / (s.max - s.min)));
  return s.better === "high" ? t : 1 - t;
}

// -- 3D ---------------------------------------------------------------------------------------

export interface View3D {
  yaw: number;
  pitch: number;
  zoom: number;
}

/** Rotate (yaw about the vertical, then pitch) and perspective-project a point in [-1, 1]^3. */
export function project(
  p: readonly [number, number, number],
  v: View3D,
  w: number,
  h: number,
): { x: number; y: number; z: number; s: number } {
  const [x0, y0, z0] = p;
  const cy = Math.cos(v.yaw);
  const sy = Math.sin(v.yaw);
  const x1 = x0 * cy - z0 * sy;
  const z1 = x0 * sy + z0 * cy;
  const cp = Math.cos(v.pitch);
  const sp = Math.sin(v.pitch);
  const y2 = y0 * cp - z1 * sp;
  const z2 = y0 * sp + z1 * cp;
  const dist = 4;
  const s = (dist / (dist + z2)) * v.zoom * Math.min(w, h) * 0.3;
  return { x: w / 2 + x1 * s, y: h / 2 - y2 * s, z: z2, s };
}

// -- formatting -------------------------------------------------------------------------------

export function fmtMetric(v: number | null | undefined, unit: string, digits = 1): string {
  if (v === null || v === undefined || !Number.isFinite(v)) return "–";
  if (unit === "$")
    return `${v < 0 ? "−" : ""}$${Math.abs(v).toLocaleString("en-US", { maximumFractionDigits: 0 })}`;
  const n =
    Math.abs(v) >= 1000
      ? v.toLocaleString("en-US", { maximumFractionDigits: 0 })
      : v.toFixed(digits);
  return `${n.replace("-", "−")}${unit === "%" ? "%" : unit === "R" ? "R" : ""}`;
}

export function fmtDuration(seconds: number | null | undefined): string {
  if (seconds === null || seconds === undefined || !Number.isFinite(seconds)) return "–";
  if (seconds < 60) return `${Math.round(seconds)} s`;
  if (seconds < 3600) return `${Math.round(seconds / 60)} min`;
  return `${(seconds / 3600).toFixed(1)} h`;
}
