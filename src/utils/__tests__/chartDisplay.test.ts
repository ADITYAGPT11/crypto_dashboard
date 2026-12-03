import { describe, expect, it } from "vite-plus/test";
import type { Candle } from "../../types/marketData";
import {
  heikinAshi,
  parseChartPrefs,
  tfLabel,
  tfLongLabel,
  DEFAULT_CHART_PREFS,
  pricePrecision,
  rangeStart,
} from "../chartDisplay";

const c = (open: number, high: number, low: number, close: number): Candle => ({
  openTime: 0,
  open,
  high,
  low,
  close,
  volume: 1,
});

describe("heikinAshi", () => {
  it("averages prices and chains opens", () => {
    const ha = heikinAshi([c(10, 14, 8, 12), c(12, 15, 11, 14)]);
    expect(ha[0].close).toBe(11);
    expect(ha[0].open).toBe(11);
    expect(ha[1].open).toBe(11); // midpoint of previous HA open/close
    expect(ha[1].close).toBe(13);
    expect(ha[1].high).toBe(15);
    expect(ha[1].low).toBe(11);
  });
});

describe("timeframe labels", () => {
  it("uses TradingView's short and long names", () => {
    expect(tfLabel("1d")).toBe("D");
    expect(tfLabel("1w")).toBe("W");
    expect(tfLabel("15m")).toBe("15m");
    expect(tfLongLabel("15m")).toBe("15 minutes");
    expect(tfLongLabel("1h")).toBe("1 hour");
    expect(tfLongLabel("1w")).toBe("1 week");
  });
});

describe("parseChartPrefs", () => {
  it("keeps valid values and falls back otherwise", () => {
    expect(
      parseChartPrefs({ favorites: ["1h", "7m", "1d"], chartType: "area", scale: "log" }),
    ).toMatchObject({
      favorites: ["1h", "1d"],
      chartType: "area",
      scale: "log",
    });
    expect(parseChartPrefs(null)).toEqual(DEFAULT_CHART_PREFS);
    expect(parseChartPrefs({ panel: "flow" }).panel).toBe("flow");
    expect(parseChartPrefs({ panel: "x" }).panel).toBe("desk");
    expect(parseChartPrefs({ flow: true }).panel).toBe("desk");
  });
});

describe("pricePrecision", () => {
  const k = (close: number): Candle => ({
    openTime: 0,
    open: close,
    high: close,
    low: close,
    close,
    volume: 1,
  });
  it("reads the tick from exchange prices", () => {
    expect(pricePrecision([k(59107.1), k(59100), k(59111.3)])).toBe(1);
    expect(pricePrecision([k(1647.25), k(1650.1)])).toBe(2);
    expect(pricePrecision([k(0.0000123), k(0.0000121)])).toBe(7);
    expect(pricePrecision([k(1.2e-7)])).toBe(8);
  });
  it("ignores float noise and falls back for whole numbers", () => {
    expect(pricePrecision([k(0.1 + 0.2)])).toBe(1);
    expect(pricePrecision([k(60000)])).toBe(2);
    expect(pricePrecision([])).toBe(0);
  });
});

describe("ranges", () => {
  it("YTD starts on 1 January UTC, 5D five days back, All at zero", () => {
    const now = Date.UTC(2026, 10, 29, 12);
    expect(rangeStart("YTD", now)).toBe(Date.UTC(2026, 0, 1));
    expect(rangeStart("5D", now)).toBe(now - 5 * 86_400_000);
    expect(rangeStart("All", now)).toBe(0);
  });
});

describe("chart prefs", () => {
  it("remembers interval and panels, with safe defaults", () => {
    expect(parseChartPrefs({ viewTf: "1h", sidebar: false })).toMatchObject({
      viewTf: "1h",
      sidebar: false,
    });
    expect(parseChartPrefs({ viewTf: "7x" }).viewTf).toBe("4h");
  });
});
