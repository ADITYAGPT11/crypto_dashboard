import { describe, expect, it } from "vite-plus/test";
import {
  autoSides,
  cellOf,
  centreOf,
  groupsAt,
  indexAt,
  sideLayout,
  stackLayout,
  touching,
} from "../cubeStack";

// The default grid: ema 4, tf 3, angle 4, lookback 2, rr 4, atr 1, mult 3, stop 3 = 3,456.
const SHAPE = [4, 3, 4, 2, 4, 1, 3, 3];

describe("all-configurations cube", () => {
  it("spreads the axes over three sides of similar length", () => {
    const sides = autoSides(SHAPE);
    expect(sides).toEqual([0, 1, 2, 1, 0, 2, 2, 1]);
    const st = stackLayout(SHAPE, sides, 0);
    expect(st.sides.map((s) => s.n)).toEqual([16, 18, 12]);
    expect(st.sides.reduce((a, s) => a * s.n, 1)).toBe(3456);
  });

  it("gives every configuration its own small cube and back", () => {
    const st = stackLayout(SHAPE, autoSides(SHAPE), 0.4);
    const seen = new Set<string>();
    for (let i = 0; i < 3456; i++) {
      const g = cellOf(i, SHAPE, st);
      seen.add(g.join(","));
      expect(indexAt(g, SHAPE, st)).toBe(i);
    }
    expect(seen.size).toBe(3456);
  });

  it("opens a gap after each outer group, wider at outer levels", () => {
    // Three axes on one side: 2 × 2 × 2, gap 1.
    const sd = sideLayout([2, 2, 2], [0, 0, 0], 0, 1);
    expect(sd.offset).toEqual([0, 1, 3, 4, 7, 8, 10, 11]);
    expect(sd.length).toBe(12);
    expect(touching(sd, 0)).toBe(true);
    expect(touching(sd, 1)).toBe(false);
    expect(groupsAt(sd, 0)).toEqual([
      { mid: 2.5, value: 0 },
      { mid: 9.5, value: 1 },
    ]);
  });

  it("handles a side with no axis and centres the cube on 0", () => {
    const st = stackLayout([3, 2], [0, 0], 0);
    expect(st.sides[1]).toMatchObject({ n: 1, offset: [0], length: 1 });
    const a = centreOf([0, 0, 0], st);
    const b = centreOf([5, 0, 0], st);
    expect(a[0]).toBeCloseTo(-b[0]);
    expect(Math.max(Math.abs(a[0]), Math.abs(b[0])) + st.unit / 2).toBeCloseTo(0.9);
  });
});
