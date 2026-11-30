import { describe, expect, it } from "vite-plus/test";
import type { FpBarOut, OrderflowOut, SessionOut } from "../../api/schema";
import { flowReads, oiReading, type ReadsInput } from "../orderflowReads";

const M5 = 300_000;
const bar = (k: number, x: Partial<FpBarOut> = {}): FpBarOut => ({
  t: k * M5,
  end: (k + 1) * M5,
  o: 100,
  h: 101,
  l: 99,
  c: 100,
  volume: 100,
  delta: 0,
  dmax: 0,
  dmin: 0,
  trades: 1,
  bigDelta: 0,
  poc: 100,
  rows: [],
  buyImb: [],
  sellImb: [],
  ...x,
});
const session = (s: Partial<SessionOut>): SessionOut => ({
  start: 0,
  end: 1,
  poc: 100,
  vah: 110,
  val: 90,
  high: 120,
  low: 80,
  hvn: [],
  lvn: [],
  ibHigh: null,
  ibLow: null,
  singles: [],
  complete: true,
  state: "balance",
  reason: "",
  rows: [],
  ...s,
});
const data = (x: Partial<OrderflowOut> = {}) =>
  ({
    step: 0.1,
    sessions: [session({}), session({ complete: false })],
    signals: [],
    stacks: [],
    bigTrades: [],
    ...x,
  }) as unknown as OrderflowOut;

const input = (x: Partial<ReadsInput> = {}): ReadsInput => ({
  data: data(),
  bars: Array.from({ length: 30 }, (_, k) => bar(k)),
  price: 100,
  book: null,
  oi: [],
  liqs: [],
  funding: null,
  venues: null,
  ...x,
});
const read = (x: ReadsInput, id: string) => flowReads(x).find((r) => r.id === id)!;

describe("flowReads", () => {
  it("returns the seven standard uses, context (value) first", () => {
    expect(flowReads(input()).map((r) => r.id)).toEqual([
      "value",
      "aggression",
      "absorption",
      "imbalance",
      "liquidity",
      "bigPlayers",
      "positioning",
    ]);
  });

  it("aggression: last hour's buy share and delta, and flags price/delta disagreement", () => {
    const bars = Array.from({ length: 30 }, (_, k) =>
      bar(k, k >= 18 ? { delta: -20, o: 100 - (k - 18) * 0.1, c: 100 - (k - 17) * 0.1 } : {}),
    );
    const r = read(input({ bars }), "aggression");
    expect(r.now).toContain("market buys 40%");
    expect(r.tone).toBe("down");
    const up = bars.map((b, k) => (k >= 18 ? { ...b, o: 100, c: 101 } : b));
    const r2 = read(input({ bars: up }), "aggression");
    expect(r2.now).toContain("disagree");
    expect(r2.tone).toBe("flat");
  });

  it("absorption: quotes the engine's newest signal and points at its bar", () => {
    const bars = Array.from({ length: 30 }, (_, k) => bar(k));
    const sig = {
      kind: "absorption" as const,
      direction: "long" as const,
      t: 27 * M5,
      known: 27 * M5,
      price: 99.5,
      low: 99,
      high: 100,
      detail: "engine words",
    };
    const r = read(input({ bars, data: data({ signals: [sig] }) }), "absorption");
    expect(r.now).toContain("Absorption (buyers defending) at 99.50, 2 bars ago: engine words");
    expect(r.focusT).toBe(27 * M5);
    expect(read(input(), "absorption").tone).toBe("flat");
  });

  it("imbalance: nearest unbroken zones on the defending side only", () => {
    const stacks = [
      { t: 1, direction: "long" as const, low: 95, high: 96, broken: null },
      { t: 2, direction: "long" as const, low: 97, high: 98, broken: 5 },
      { t: 3, direction: "short" as const, low: 103, high: 104, broken: null },
    ];
    const r = read(input({ data: data({ stacks }) }), "imbalance");
    expect(r.now).toContain("buyers' zone below at 95.00–96.00");
    expect(r.now).toContain("sellers' zone above at 103.00–104.00");
    expect(r.focusT).toBe(3);
  });

  it("liquidity: biggest resting order within 1% on each side", () => {
    const book = {
      time: 0,
      mid: 100,
      bucket: 0.5,
      bids: new Map([
        [199, 5_000],
        [198, 9_000],
        [190, 99_000],
      ]),
      asks: new Map([[201, 7_000]]),
    };
    const r = read(input({ book }), "liquidity");
    expect(r.now).toContain("bid $9");
    expect(r.now).toContain("at 99.0");
    expect(r.now).toContain("ask $7");
    expect(r.tone).toBe("up");
  });

  it("positioning: price × OI textbook case, funding and liquidations", () => {
    const bars = Array.from({ length: 30 }, (_, k) => bar(k, k >= 18 ? { o: 100, c: 101 } : {}));
    const end = bars[29].end;
    const oi = [
      { t: end - 3_600_000, usd: 100 },
      { t: end, usd: 110 },
    ];
    const liqs = [
      { t: end - 60_000, price: 100, usd: 5_000, side: "short" as const, ex: "OKX" as const },
    ];
    const r = read(input({ bars, oi, liqs, funding: { pct: 0.01, venues: 4 } }), "positioning");
    expect(r.now).toContain("OI all venues +10.00%");
    expect(r.now).toContain("new positions opening with the rise");
    expect(r.now).toContain("funding avg +0.0100% (4 venues)");
    expect(r.now).toContain("shorts $5");
    expect(r.tone).toBe("up");
  });
});

describe("all venues", () => {
  it("adds perps and spot across venues and says whether they agree", () => {
    const venues = {
      perp: { delta: -2_000_000, volume: 10_000_000, venues: 4 },
      spot: { delta: 500_000, volume: 2_000_000, venues: 3 },
    };
    const r = read(input({ venues }), "aggression");
    expect(r.now).toContain("All venues: perps Δ −$2");
    expect(r.now).toContain("(buys 40%, 4 venues)");
    expect(r.now).toContain("spot Δ +$500");
    expect(r.now).toContain("Spot and perps disagree.");
    expect(read(input(), "aggression").now).not.toContain("All venues");
  });
});

describe("oiReading", () => {
  it("covers the four textbook cases", () => {
    expect(oiReading(1, 1)).toContain("opening with the rise");
    expect(oiReading(1, -1)).toContain("shorts closing");
    expect(oiReading(-1, 1)).toContain("opening with the drop");
    expect(oiReading(-1, -1)).toContain("longs closing");
  });
});
