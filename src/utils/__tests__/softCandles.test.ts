import { describe, expect, it } from "vite-plus/test";
import { softCandleGeometry, softDetail } from "../softCandles";

// Up candle: close (y=40) above open (y=60).
const up = { x: 100, open: 60, high: 30, low: 70, close: 40 };

describe("softDetail", () => {
  it("drops effects as candles get thinner", () => {
    expect(softDetail(3)).toBe("flat");
    expect(softDetail(5)).toBe("depth");
    expect(softDetail(12)).toBe("full");
  });
});

describe("softCandleGeometry", () => {
  it("places the body between open and close, centred on x", () => {
    const g = softCandleGeometry(up, 20, 1);
    expect(g.up).toBe(true);
    expect(g.body).toEqual({ left: 94, top: 40, width: 12, height: 20 });
    expect(g.wick.top).toBe(30);
    expect(g.wick.top + g.wick.height).toBe(70);
  });

  it("marks a candle closing lower as down", () => {
    expect(softCandleGeometry({ ...up, open: 40, close: 60 }, 20, 1).up).toBe(false);
  });

  it("casts the shadow back-right only when zoomed in", () => {
    const near = softCandleGeometry(up, 20, 1);
    expect(near.shadow).not.toBeNull();
    expect(near.shadow!.left).toBeGreaterThan(near.body.left);
    expect(near.shadow!.top).toBeGreaterThan(near.body.top);
    const mid = softCandleGeometry(up, 5, 1);
    expect(mid.shadow).toBeNull();
    expect(mid.depth).toBeGreaterThan(0);
  });

  it("draws plain flat candles when zoomed far out", () => {
    const g = softCandleGeometry(up, 3, 1);
    expect(g).toMatchObject({ depth: 0, radius: 0, shadow: null });
    expect(g.body.width).toBeGreaterThanOrEqual(1);
  });

  it("keeps a doji visible and scales with the pixel ratio", () => {
    const doji = softCandleGeometry({ ...up, open: 50, close: 50 }, 40, 2);
    expect(doji.body.height).toBeGreaterThanOrEqual(4);
    expect(doji.depth).toBeLessThanOrEqual(8);
    expect(doji.radius).toBeLessThanOrEqual(doji.body.height / 2);
  });
});
