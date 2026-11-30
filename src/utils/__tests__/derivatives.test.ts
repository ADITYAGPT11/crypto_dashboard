import { describe, expect, it } from "vite-plus/test";
import {
  liqBubbles,
  liqTotals,
  mergeLiqs,
  oiByBar,
  oiChangePct,
  parseBinanceFunding,
  parseBinanceLiq,
  parseBinanceOiHist,
  parseOkxCtVal,
  parseOkxFunding,
  parseOkxLiquidations,
  parseOkxOiNow,
  type Liq,
} from "../derivatives";
import { DerivativesService } from "../../services/DerivativesService";

const M5 = 300_000;
const okx = (data: unknown) => ({ code: "0", msg: "", data });

describe("open interest parsers", () => {
  it("reads Binance history in USD, ascending", () => {
    const raw = [
      { timestamp: 2 * M5, sumOpenInterestValue: "200" },
      { timestamp: M5, sumOpenInterestValue: "100" },
      { timestamp: "x" },
    ];
    expect(parseBinanceOiHist(raw)).toEqual([
      { t: M5, usd: 100 },
      { t: 2 * M5, usd: 200 },
    ]);
    expect(parseBinanceOiHist({ code: 0, msg: "restricted" })).toEqual([]);
  });
  it("reads an OKX open-interest snapshot in USD", () => {
    const raw = okx([{ instId: "BTC-USDT-SWAP", oi: "3", oiUsd: "1800", ts: "600000" }]);
    expect(parseOkxOiNow(raw)).toEqual({ t: 2 * M5, usd: 1800 });
    expect(parseOkxOiNow({ code: "50011", data: [] })).toBeNull();
  });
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

describe("liquidations", () => {
  it("reads OKX details with contract value and side, filtered by instrument", () => {
    const raw = okx([
      {
        instId: "BTC-USDT-SWAP",
        details: [
          { posSide: "long", side: "sell", bkPx: "100", sz: "2", ts: "5" },
          { posSide: "net", side: "buy", bkPx: "110", sz: "1", ts: "6" },
        ],
      },
      { instId: "BTC-USDC-SWAP", details: [{ posSide: "long", bkPx: "1", sz: "1", ts: "7" }] },
    ]);
    expect(parseOkxLiquidations(raw, 0.01, "BTC-USDT-SWAP")).toEqual([
      { t: 5, price: 100, usd: 2, side: "long", ex: "OKX" },
      { t: 6, price: 110, usd: 1.1, side: "short", ex: "OKX" },
    ]);
    expect(parseOkxCtVal(okx([{ ctVal: "0.01" }]))).toBe(0.01);
    expect(parseOkxCtVal(okx([]))).toBeNull();
  });
  it("reads a Binance forceOrder (SELL = a long liquidated)", () => {
    const l = parseBinanceLiq({ o: { s: "BTCUSDT", S: "SELL", ap: "100", z: "3", T: 9 } });
    expect(l).toEqual({ t: 9, price: 100, usd: 300, side: "long", ex: "BINANCE" });
  });
  it("merges without duplicates and drops old ones", () => {
    const a: Liq = { t: 10, price: 1, usd: 5, side: "long", ex: "OKX" };
    const b: Liq = { ...a, t: 20 };
    const old: Liq = { ...a, t: 1 };
    expect(mergeLiqs([a], [a, b, old], 5)).toEqual([a, b]);
  });
  it("sums per bar and side at a USD-weighted price, and totals by side", () => {
    const bars = [0, 1].map((k) => ({ t: k * M5, end: (k + 1) * M5 }));
    const liqs: Liq[] = [
      { t: 1, price: 100, usd: 1, side: "long", ex: "OKX" },
      { t: 2, price: 110, usd: 3, side: "long", ex: "BINANCE" },
      { t: M5 + 1, price: 120, usd: 2, side: "short", ex: "OKX" },
      { t: 5 * M5, price: 1, usd: 9, side: "short", ex: "OKX" },
    ];
    expect(liqBubbles(bars, liqs)).toEqual([
      { i: 0, side: "long", price: 107.5, usd: 4, n: 2 },
      { i: 1, side: "short", price: 120, usd: 2, n: 1 },
    ]);
    expect(liqTotals(liqs, 2)).toEqual({ long: 3, short: 11 });
  });
});

describe("funding parsers", () => {
  it("reads Binance and OKX funding in percent", () => {
    expect(parseBinanceFunding({ lastFundingRate: "0.0001", nextFundingTime: 8 })).toEqual({
      pct: 0.01,
      next: 8,
      ex: "BINANCE",
    });
    expect(parseOkxFunding(okx([{ fundingRate: "-0.0002", fundingTime: "9" }]))).toEqual({
      pct: -0.02,
      next: 9,
      ex: "OKX",
    });
    expect(parseBinanceFunding({ code: 0 })).toBeNull();
  });
});

describe("DerivativesService", () => {
  it("falls back to OKX when Binance refuses, each source on its own", async () => {
    let oiTs = 0;
    const fetcher = async (url: string) => {
      if (url.includes("binance")) throw new Error("HTTP 451");
      if (url.includes("open-interest-history")) throw new Error("no CORS header");
      if (url.includes("public/open-interest"))
        return okx([{ ts: String(oiTs), oiUsd: String(100 + oiTs) }]);
      if (url.includes("funding-rate")) return okx([{ fundingRate: "0.0001", fundingTime: "1" }]);
      if (url.includes("instruments")) return okx([{ ctVal: "0.01" }]);
      if (url.includes("liquidation-orders"))
        return okx([
          {
            instId: "BTC-USDT-SWAP",
            details: [{ posSide: "short", bkPx: "100", sz: "10", ts: "50" }],
          },
        ]);
      throw new Error("unexpected");
    };
    const svc = new DerivativesService(fetcher, () => 100, false);
    await svc.refresh("BTC-USDT");
    const s = svc.getSnapshot("BTC-USDT");
    expect(s.oi).toMatchObject({ state: "ok", ex: "OKX" });
    expect(s.oi.points).toEqual([{ t: 0, usd: 100 }]);
    // Each poll adds a snapshot: OKX history is built while the page is open.
    oiTs = M5;
    await svc.refresh("BTC-USDT");
    expect(svc.getSnapshot("BTC-USDT").oi.points.map((p) => p.usd)).toEqual([100, 100 + M5]);
    expect(s.funding).toMatchObject({ ex: "OKX" });
    expect(s.funding?.pct).toBeCloseTo(0.01, 12);
    expect(s.liqs.list).toEqual([{ t: 50, price: 100, usd: 10, side: "short", ex: "OKX" }]);
    expect(s.liqs.feeds.OKX).toBe("live");
  });

  it("marks open interest unavailable when every source fails", async () => {
    const svc = new DerivativesService(
      async () => {
        throw new Error("down");
      },
      () => 1,
      false,
    );
    await svc.refresh("ETH-USDT");
    const s = svc.getSnapshot("ETH-USDT");
    expect(s.oi.state).toBe("unavailable");
    expect(s.funding).toBeNull();
    expect(s.liqs.feeds.OKX).toBe("down");
  });
});
