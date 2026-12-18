/**
 * The "all-configurations cube": every configuration of an experiment as one small cube inside
 * a big one (dimensional stacking). Each side of the big cube (X, Y, Z) carries one or more
 * parameter axes, nested outer → inner, so 8 axes fit in 3 directions and no configuration is
 * hidden behind a fixed layer. Pure geometry; drawing is in `OptimizePage/CubeStack.tsx`.
 */
import { coordsOf, indexOf, type View3D } from "./optimizer";

export type V3 = [number, number, number];
export type Side = 0 | 1 | 2;

/** Corners and faces (outward normals, light shading) of a cube centred on 0, half-size 1. */
export const CORNERS: readonly V3[] = [
  [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
  [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1],
]; // prettier-ignore
export const FACES: readonly { v: readonly number[]; n: V3; shade: number }[] = [
  { v: [0, 1, 2, 3], n: [0, 0, -1], shade: 0.92 },
  { v: [5, 4, 7, 6], n: [0, 0, 1], shade: 0.92 },
  { v: [4, 0, 3, 7], n: [-1, 0, 0], shade: 0.78 },
  { v: [1, 5, 6, 2], n: [1, 0, 0], shade: 0.78 },
  { v: [3, 2, 6, 7], n: [0, 1, 0], shade: 1.08 },
  { v: [4, 5, 1, 0], n: [0, -1, 0], shade: 0.6 },
];

/** True when a face with outward normal ``n`` points at the camera. */
export function facesCamera(n: V3, v: View3D): boolean {
  const z1 = n[0] * Math.sin(v.yaw) + n[2] * Math.cos(v.yaw);
  return n[1] * Math.sin(v.pitch) + z1 * Math.cos(v.pitch) < 0;
}

/** Darken or lighten an `rgb(...)` colour by ``f``. */
export function shade(rgb: string, f: number): string {
  const m = /rgba?\((\d+),\s*(\d+),\s*(\d+)/.exec(rgb);
  if (!m) return rgb;
  const c = [m[1], m[2], m[3]].map((x) => Math.min(255, Math.round(Number(x) * f)));
  return `rgb(${c[0]}, ${c[1]}, ${c[2]})`;
}

/**
 * Put each axis on a side, in axis order, always on the side with the fewest cells so far:
 * the big cube stays close to a cube (default grid: 16 × 18 × 12).
 */
export function autoSides(shape: readonly number[]): Side[] {
  const cells = [1, 1, 1];
  return shape.map((n) => {
    const s = cells.indexOf(Math.min(...cells)) as Side;
    cells[s] *= n;
    return s;
  });
}

export interface SideLayout {
  /** Axis indices on this side, outer → inner. */
  axes: number[];
  sizes: number[];
  /** Small cubes along this side. */
  n: number;
  /** Position of each small cube, in cube widths (gaps between groups included). */
  offset: number[];
  length: number;
}

/** One side: cubes in mixed-radix order, a gap of ``gap`` widths after every group of every
 * outer axis (so an outer boundary gets the gaps of each level it closes: larger). */
export function sideLayout(
  shape: readonly number[],
  sides: readonly Side[],
  side: Side,
  gap: number,
): SideLayout {
  const axes = shape.map((_, k) => k).filter((k) => sides[k] === side);
  const sizes = axes.map((k) => shape[k]);
  const n = sizes.reduce((a, b) => a * b, 1);
  // Cubes per group at each outer level: product of the sizes inside it.
  const per = sizes.slice(0, -1).map((_, l) => sizes.slice(l + 1).reduce((a, b) => a * b, 1));
  const offset = Array.from(
    { length: n },
    (_, i) => i + gap * per.reduce((a, p) => a + Math.floor(i / p), 0),
  );
  return { axes, sizes, n, offset, length: offset[n - 1] + 1 };
}

export interface Stack {
  sides: [SideLayout, SideLayout, SideLayout];
  /** World size of one cube width (the longest side spans [-0.9, 0.9]). */
  unit: number;
}

export function stackLayout(shape: readonly number[], sides: readonly Side[], gap: number): Stack {
  const s = ([0, 1, 2] as const).map((k) => sideLayout(shape, sides, k, gap)) as Stack["sides"];
  return { sides: s, unit: 1.8 / Math.max(...s.map((x) => x.length)) };
}

/** Grid position (small-cube coordinates on X, Y, Z) of configuration ``index``. */
export function cellOf(index: number, shape: readonly number[], st: Stack): V3 {
  const c = coordsOf(index, shape);
  return st.sides.map((sd) =>
    indexOf(
      sd.axes.map((k) => c[k]),
      sd.sizes,
    ),
  ) as V3;
}

/** Configuration index of grid position ``g``. */
export function indexAt(g: V3, shape: readonly number[], st: Stack): number {
  const c = shape.map(() => 0);
  st.sides.forEach((sd, s) => {
    const at = coordsOf(g[s], sd.sizes);
    sd.axes.forEach((k, j) => (c[k] = at[j]));
  });
  return indexOf(c, shape);
}

/** World centre of a small cube (the big cube is centred on 0). */
export function centreOf(g: V3, st: Stack): V3 {
  return st.sides.map((sd, s) => (sd.offset[g[s]] + 0.5 - sd.length / 2) * st.unit) as V3;
}

/** True when cubes ``i`` and ``i + 1`` on a side touch (no group gap between them). */
export function touching(sd: SideLayout, i: number): boolean {
  return i + 1 < sd.n && sd.offset[i + 1] - sd.offset[i] === 1;
}

/** Groups of one nesting level along a side: label position (cube widths) and value index. */
export function groupsAt(sd: SideLayout, level: number): { mid: number; value: number }[] {
  const inner = sd.sizes.slice(level + 1).reduce((a, b) => a * b, 1);
  const out: { mid: number; value: number }[] = [];
  for (let i = 0; i < sd.n; i += inner) {
    const first = sd.offset[i];
    const last = sd.offset[i + inner - 1] + 1;
    out.push({ mid: (first + last) / 2, value: coordsOf(i, sd.sizes)[level] });
  }
  return out;
}
