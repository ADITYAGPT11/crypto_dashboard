import { describe, expect, it } from "vite-plus/test";
import { liqBubbles, liqTotals, oiByBar, oiChangePct, type Liq } from "../derivatives";

const M5 = 300_000;

describe("open interest helpers", () => {
  it("aligns OI to bar closes without using a later point, and drops stale points", () => {
    const bars = [0, 1, 2, 3, 20].map((k) => ({ t: k * M5, end: (k + 1) * M5 }));
    const pts = [
      { t: M5, usd: 10 },
      { t: 2 * M5 + 1, usd: 20 },
      { t: 3 * M5, usd: 30 },
    ];
    expect(oiByBar(bars, pts)).toEqual([
      { t: 0, value: 10 },
      { t: M5, value: 10 },
      { t: 2 * M5, value: 30 },
      { t: 3 * M5, value: 30 },
    ]);
  });
  it("measures the change over a window", () => {
    const pts = [0, 6, 12].map((k) => ({ t: k * 10 * 60_000, usd: 100 + k }));
    expect(oiChangePct(pts, 3_600_000)).toBeCloseTo(((112 - 106) / 106) * 100, 10);
    expect(oiChangePct(pts.slice(0, 1), 3_600_000)).toBeNull();
  });
});

describe("liquidation helpers", () => {
  it("sums per bar and side at a USD-weighted price, and totals by side", () => {
    const bars = [0, 1].map((k) => ({ t: k * M5, end: (k + 1) * M5 }));
    const liqs: Liq[] = [
      { t: 1, price: 100, usd: 1, side: "long", ex: "OKX" },
      { t: 2, price: 110, usd: 3, side: "long", ex: "BYBIT" },
      { t: M5 + 1, price: 120, usd: 2, side: "short", ex: "OKX" },
      { t: 5 * M5, price: 1, usd: 9, side: "short", ex: "BINANCE" },
    ];
    expect(liqBubbles(bars, liqs)).toEqual([
      { i: 0, side: "long", price: 107.5, usd: 4, n: 2 },
      { i: 1, side: "short", price: 120, usd: 2, n: 1 },
    ]);
    expect(liqTotals(liqs, 2)).toEqual({ long: 3, short: 11 });
  });
});
