import { describe, expect, it } from "vite-plus/test";
import type { OptionWallPointOut } from "../../api/schema";
import { fromSpot, strikeLadder, wallLines, wallSegments } from "../optionWalls";

const M = 60_000;
const pt = (min: number, call: number | null, put: number | null = 90): OptionWallPointOut => ({
  t: min * M,
  spot: 100,
  callWall: call,
  putWall: put,
});

describe("wallSegments", () => {
  it("merges equal snapshots and splits when the wall moves", () => {
    const h = [pt(0, 110), pt(1, 110), pt(2, 120), pt(3, 120)];
    expect(wallSegments(h, "callWall", 100 * M)).toEqual([
      { price: 110, from: 0, to: 2 * M },
      { price: 120, from: 2 * M, to: 4 * M },
    ]);
  });

  it("breaks at a gap (engine off) instead of drawing through it", () => {
    const h = [pt(0, 110), pt(1, 110), pt(30, 110)];
    expect(wallSegments(h, "callWall", 100 * M)).toEqual([
      { price: 110, from: 0, to: 2 * M },
      { price: 110, from: 30 * M, to: 31 * M },
    ]);
  });

  it("skips snapshots with no wall and never runs past `until` (replay)", () => {
    const h = [pt(0, null), pt(1, 110), pt(2, 110), pt(3, 130)];
    expect(wallSegments(h, "callWall", 2.5 * M)).toEqual([{ price: 110, from: M, to: 2.5 * M }]);
  });

  it("builds both walls", () => {
    const w = wallLines([pt(0, 110, 90)], 10 * M);
    expect(w.call[0].price).toBe(110);
    expect(w.put[0].price).toBe(90);
  });
});

describe("strikeLadder", () => {
  const strikes = [
    { strike: 50, callUsd: 9, putUsd: 9 },
    { strike: 95, callUsd: 1, putUsd: 4 },
    { strike: 105, callUsd: 6, putUsd: 0 },
    { strike: 110, callUsd: 0, putUsd: 0 },
  ];
  it("keeps strikes near spot with open interest, high to low", () => {
    const l = strikeLadder(strikes, 100);
    expect(l.rows.map((r) => r.strike)).toEqual([105, 95]);
    expect(l.max).toBe(6);
  });
  it("is empty without a spot", () => {
    expect(strikeLadder(strikes, null).rows).toEqual([]);
  });
});

it("fromSpot", () => {
  expect(fromSpot(104.2, 100)).toBe("+4.2%");
  expect(fromSpot(95, 100)).toBe("−5.0%");
});
