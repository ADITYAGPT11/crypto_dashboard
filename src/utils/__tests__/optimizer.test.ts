import { describe, expect, it } from "vite-plus/test";
import {
  colorOf,
  coordsOf,
  countCombinations,
  fmtMetric,
  goodness,
  indexOf,
  neighbourIndices,
  parseNumbers,
  parsePairs,
  parseTargets,
  project,
  scaleFor,
  slice,
} from "../optimizer";

describe("range inputs", () => {
  it("reads lists and start:stop:step ranges", () => {
    expect(parseNumbers("15, 25,35")).toEqual({ ok: true, values: [15, 25, 35] });
    expect(parseNumbers("15:45:10")).toEqual({ ok: true, values: [15, 25, 35, 45] });
    expect(parseNumbers("1:2:0.5")).toEqual({ ok: true, values: [1, 1.5, 2] });
    expect(parseNumbers("3, 3, 5")).toEqual({ ok: true, values: [3, 5] });
    expect(parseNumbers("a").ok).toBe(false);
    expect(parseNumbers("10:1:1").ok).toBe(false);
    expect(parseNumbers("1.5", { int: true }).ok).toBe(false);
    expect(parseNumbers("").ok).toBe(false);
  });

  it("reads EMA pairs and refuses fast >= slow", () => {
    expect(parsePairs("9/21, 20 / 50")).toEqual({
      ok: true,
      values: [
        [9, 21],
        [20, 50],
      ],
    });
    expect(parsePairs("21/9").ok).toBe(false);
    expect(parsePairs("9-21").ok).toBe(false);
  });

  it("reads R:R targets with none", () => {
    expect(parseTargets("1.5, 2, none")).toEqual({ ok: true, values: [1.5, 2, null] });
    expect(parseTargets("none")).toEqual({ ok: true, values: [null] });
  });

  it("counts every combination", () => {
    expect(countCombinations([4, 4, 4, 2, 4, 1, 3, 3])).toBe(4608);
  });
});

describe("grid", () => {
  const shape = [2, 3, 4];
  it("round-trips coordinates (last axis fastest, as the engine)", () => {
    for (let i = 0; i < 24; i++) expect(indexOf(coordsOf(i, shape), shape)).toBe(i);
    expect(coordsOf(5, shape)).toEqual([0, 1, 1]);
  });

  it("finds one-step neighbours", () => {
    const n = neighbourIndices(indexOf([0, 1, 1], shape), shape);
    expect(n.map((i) => coordsOf(i, shape))).toEqual([
      [1, 1, 1],
      [0, 0, 1],
      [0, 2, 1],
      [0, 1, 0],
      [0, 1, 2],
    ]);
  });

  it("slices with fixed, best and median layers", () => {
    // value = index, so the best over the last axis is its last position.
    const values = Array.from({ length: 24 }, (_, i) => i);
    const fixed = slice(values, shape, [0, 1], [0, 0, 2], "high");
    expect(fixed.map((c) => c.value)).toEqual([2, 6, 10, 14, 18, 22]);
    const best = slice(values, shape, [0, 1], [0, 0, "best"], "high");
    expect(best.map((c) => c.value)).toEqual([3, 7, 11, 15, 19, 23]);
    const low = slice(values, shape, [0, 1], [0, 0, "best"], "low");
    expect(low[0]).toEqual({ value: 0, index: 0, at: [0, 0] });
    const med = slice(values, shape, [0, 1], [0, 0, "median"], "high");
    expect(med[0].value).toBe(1.5);
  });

  it("leaves cells not run yet empty", () => {
    const values = Array.from({ length: 24 }, (_, i) => (i < 12 ? i : null));
    const cells = slice(values, shape, [0, 1], [0, 0, "best"], "high");
    expect(Number.isNaN(cells[5].value)).toBe(true);
  });
});

describe("colour", () => {
  it("diverges around zero for signed metrics", () => {
    const s = scaleFor("net_pct", "high", [-10, 0, 30]);
    expect(s.diverging).toBe(true);
    expect(s.min).toBe(-s.max);
    expect(colorOf(0, s)).toBe("rgb(58, 66, 78)");
    expect(colorOf(s.max, s)).toBe("rgb(86, 211, 100)");
    expect(colorOf(s.min, s)).toBe("rgb(244, 112, 103)");
  });

  it("turns lower-is-better metrics around", () => {
    const s = scaleFor("max_dd_pct", "low", [5, 10, 20, 40]);
    expect(goodness(s.min, s)).toBe(1);
    expect(goodness(s.max, s)).toBe(0);
  });
});

describe("3D projection", () => {
  it("puts the centre in the middle and nearer points bigger", () => {
    const v = { yaw: 0, pitch: 0, zoom: 1 };
    const c = project([0, 0, 0], v, 400, 300);
    expect(c.x).toBe(200);
    expect(c.y).toBe(150);
    expect(project([0, 0, -1], v, 400, 300).s).toBeGreaterThan(project([0, 0, 1], v, 400, 300).s);
  });
});

describe("format", () => {
  it("formats by unit", () => {
    expect(fmtMetric(12.345, "%")).toBe("12.3%");
    expect(fmtMetric(-5, "%")).toBe("−5.0%");
    expect(fmtMetric(-1234.5, "$")).toBe("−$1,235");
    expect(fmtMetric(null, "%")).toBe("–");
  });
});
