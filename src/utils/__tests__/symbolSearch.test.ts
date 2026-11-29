import { describe, expect, it } from "vite-plus/test";
import {
  groupListings,
  highlight,
  parseQuery,
  placeholderRows,
  searchSymbols,
  type Listing,
} from "../symbolSearch";

const ALL = { exchange: "ALL", market: "ALL" } as const;

const listings: Listing[] = [
  { symbol: "BTC-USDT", exchange: "OKX", market: "SPOT" },
  { symbol: "BTC-USDT", exchange: "BINANCE", market: "FUT" },
  { symbol: "BTC-USDT", exchange: "BINANCE", market: "SPOT" },
  { symbol: "BTC-USDT", exchange: "DELTA", market: "FUT" },
  { symbol: "BTCDOM-USDT", exchange: "BINANCE", market: "FUT" },
  { symbol: "WBTC-USDT", exchange: "BINANCE", market: "SPOT" },
  { symbol: "SOL-USDT", exchange: "BINANCE", market: "FUT" },
  { symbol: "SOL-USDT", exchange: "BINANCE", market: "FUT" },
  { symbol: "ZZZ-USDT", exchange: "OKX", market: "SPOT" },
];
const rows = groupListings(listings);
const syms = (r: { symbol: string }[]) => r.map((x) => x.symbol);

describe("parseQuery", () => {
  it.each([
    ["btc", "BTC", null],
    ["BTCUSDT", "BTC", null],
    ["btc/usdt", "BTC", null],
    ["BTC-USDT", "BTC", null],
    ["BTCUSDT.P", "BTC", null],
    ["binance:btcusdt", "BTC", "BINANCE"],
    ["okx:sol", "SOL", "OKX"],
    ["usdt", "USDT", null],
  ])("%s → %s", (raw, ticker, exchange) => {
    const q = parseQuery(raw);
    expect(q.ticker).toBe(ticker);
    expect(q.exchange).toBe(exchange);
  });
});

describe("groupListings", () => {
  it("one row per coin, duplicates dropped, perp before spot per exchange", () => {
    const btc = rows.find((r) => r.symbol === "BTC-USDT")!;
    expect(btc.name).toBe("Bitcoin");
    expect(btc.listings).toEqual([
      { exchange: "BINANCE", market: "FUT" },
      { exchange: "BINANCE", market: "SPOT" },
      { exchange: "OKX", market: "SPOT" },
      { exchange: "DELTA", market: "FUT" },
    ]);
    expect(rows.find((r) => r.symbol === "SOL-USDT")!.listings).toHaveLength(1);
  });
});

describe("searchSymbols", () => {
  it("exact ticker first, then prefix, then contains", () => {
    expect(syms(searchSymbols(rows, "btc", ALL))).toEqual(["BTC-USDT", "BTCDOM-USDT", "WBTC-USDT"]);
  });
  it("finds coins by name", () => {
    expect(syms(searchSymbols(rows, "bitcoin", ALL))).toEqual(["BTC-USDT"]);
    expect(syms(searchSymbols(rows, "Sol", ALL))[0]).toBe("SOL-USDT");
  });
  it("filters by exchange and market, keeping only matching listings", () => {
    const okx = searchSymbols(rows, "btc", { exchange: "OKX", market: "ALL" });
    expect(syms(okx)).toEqual(["BTC-USDT"]);
    expect(okx[0].listings).toEqual([{ exchange: "OKX", market: "SPOT" }]);
    expect(syms(searchSymbols(rows, "btc", { exchange: "ALL", market: "SPOT" }))).toEqual([
      "BTC-USDT",
      "WBTC-USDT",
    ]);
  });
  it("an exchange prefix in the query overrides the filter", () => {
    expect(syms(searchSymbols(rows, "delta:btc", ALL))).toEqual(["BTC-USDT"]);
  });
  it("empty query lists popular coins only", () => {
    expect(syms(searchSymbols(rows, "", ALL))).toEqual(["BTC-USDT", "SOL-USDT"]);
  });
  it("no match gives no rows", () => {
    expect(searchSymbols(rows, "qqqq", ALL)).toEqual([]);
  });
  it("placeholder rows (no listings) match only without filters", () => {
    const ph = placeholderRows(["ETH-USDT"]);
    expect(syms(searchSymbols(ph, "eth", ALL))).toEqual(["ETH-USDT"]);
    expect(searchSymbols(ph, "eth", { exchange: "BINANCE", market: "ALL" })).toEqual([]);
  });
});

describe("highlight", () => {
  it("marks the typed ticker inside the base", () => {
    expect(highlight("WBTC-USDT", "btc")).toEqual([1, 4]);
    expect(highlight("BTC-USDT", "bitcoin")).toBeNull();
    expect(highlight("BTC-USDT", "")).toBeNull();
  });
});
