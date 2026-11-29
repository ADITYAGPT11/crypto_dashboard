import { describe, expect, it } from "vite-plus/test";
import { overlaps } from "../labelPlacement";

const r = (x: number, y: number, w = 60, h = 16) => ({ x, y, w, h });

describe("label placement", () => {
  it("detects overlap with a small gap", () => {
    expect(overlaps(r(0, 0), r(30, 10))).toBe(true);
    expect(overlaps(r(0, 0), r(0, 30))).toBe(false);
    expect(overlaps(r(0, 0), r(61, 0))).toBe(true); // within the 2 px gap
    expect(overlaps(r(0, 0), r(61, 0), 0)).toBe(false);
  });
});
