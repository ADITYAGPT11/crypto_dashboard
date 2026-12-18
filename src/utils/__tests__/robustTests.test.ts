import { describe, expect, it } from "vite-plus/test";
import { bandPoints, defaultCell, nearestIndex, wfVerdict } from "../robustTests";

describe("defaultCell", () => {
  it("prefers a passing cell over a bigger failing one", () => {
    const cells = [
      [{ netPct: 90, passed: false }, null],
      [
        { netPct: 10, passed: true },
        { netPct: 20, passed: true },
      ],
    ];
    expect(defaultCell(cells)).toEqual([1, 1]);
  });
  it("falls back to the best cell, and null when empty", () => {
    expect(
      defaultCell([
        [
          { netPct: -5, passed: false },
          { netPct: 3, passed: false },
        ],
      ]),
    ).toEqual([0, 1]);
    expect(defaultCell([[null]])).toBeNull();
  });
});

describe("wfVerdict", () => {
  it("reads the share of passing cells", () => {
    expect(wfVerdict(0, 16).verdict).toBe("none");
    expect(wfVerdict(2, 16).verdict).toBe("few");
    expect(wfVerdict(9, 16).verdict).toBe("some");
    expect(wfVerdict(14, 16).verdict).toBe("most");
    expect(wfVerdict(0, 0).text).toMatch(/enough data/);
    expect(wfVerdict(2, 16).text).toMatch(/^2 of 16 cells pass/);
  });
});

describe("bandPoints", () => {
  it("goes along the top and back along the bottom", () => {
    const id = (v: number) => v;
    expect(bandPoints([0, 1], [1, 2], [3, 4], id, id)).toBe("0.0,3.0 1.0,4.0 1.0,2.0 0.0,1.0");
  });
});

describe("nearestIndex", () => {
  it("finds the closest x", () => {
    const xs = [1, 5, 10, 20];
    expect(nearestIndex(xs, 0)).toBe(0);
    expect(nearestIndex(xs, 6)).toBe(1);
    expect(nearestIndex(xs, 8)).toBe(2);
    expect(nearestIndex(xs, 99)).toBe(3);
  });
});
