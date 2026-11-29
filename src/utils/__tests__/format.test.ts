import { describe, expect, it } from "vite-plus/test";
import { monthDay, price, shortDate } from "../format";

describe("dates", () => {
  const t = Date.UTC(2026, 10, 22, 14, 15);
  it("formats compact UTC dates", () => {
    expect(monthDay(t)).toBe("Nov 22");
    expect(monthDay(t, true)).toBe("Nov 22 14:15");
    expect(monthDay(Date.UTC(2026, 0, 3, 4, 5), true)).toBe("Jan 3 04:05");
    expect(shortDate(t)).toBe("2026-11-22");
  });
});

describe("price for tiny coins", () => {
  it("keeps significant digits instead of rounding to zero", () => {
    expect(price(0.0000033704)).toBe("0.000003370");
    expect(price(0.5123)).toBe("0.51230");
    expect(price(59107.1)).toBe("59,107");
  });
});
