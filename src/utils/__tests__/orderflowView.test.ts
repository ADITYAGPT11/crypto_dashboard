import { describe, expect, it } from "vite-plus/test";
import type { FpBarOut, OrderflowOut } from "../../api/schema";
import {
  bigCvd,
  clusterStats,
  compact,
  cvdCandles,
  groupTape,
  liveBar,
  replaySlice,
  tapeSpeed,
} from "../orderflowView";

const DAY = 86_400_000;
const bar = (t: number, delta: number, extra: Partial<FpBarOut> = {}): FpBarOut => ({
  t,
  end: t + 300_000,
  o: 1,
  h: 2,
  l: 0.5,
  c: 1.5,
  volume: 100,
  delta,
  dmax: Math.max(0, delta) + 5,
  dmin: Math.min(0, delta) - 5,
  trades: 10,
  bigDelta: delta / 2,
  poc: 1,
  rows: [],
  buyImb: [],
  sellImb: [],
  ...extra,
});

describe("cvdCandles", () => {
  it("accumulates delta and resets at each UTC day", () => {
    const c = cvdCandles([bar(DAY - 600_000, 10), bar(DAY - 300_000, -4), bar(DAY, 7)]);
    expect(c.map((x) => [x.open, x.close])).toEqual([
      [0, 10],
      [10, 6],
      [0, 7],
    ]);
    expect(c[1].low).toBe(10 - 4 - 5);
    expect(bigCvd([bar(0, 10), bar(300_000, 4)]).map((x) => x.value)).toEqual([5, 7]);
  });
});

describe("clusterStats", () => {
  it("gives delta share, session delta and volume per second", () => {
    const s = clusterStats([bar(0, 10), bar(300_000, -30)]);
    expect(s[1].deltaPct).toBe(-30);
    expect(s[1].sessionDelta).toBe(-20);
    expect(s[0].volPerSec).toBeCloseTo(100 / 300);
  });
});

describe("liveBar", () => {
  const live = {
    openTime: 600_000,
    rows: new Map([
      [101, { bid: 1, ask: 3 }],
      [100, { bid: 2, ask: 0 }],
    ]),
    volume: 6,
    delta: 0,
    poc: 101,
  };
  it("shapes the forming bar like the engine's, rows ascending", () => {
    const b = liveBar(live, bar(300_000, 1), 0.5, 300_000, { o: 50, h: 51, l: 50, c: 50.5 });
    expect(b?.rows.map((r) => r[0])).toEqual([50, 50.5]);
    expect(b?.end).toBe(900_000);
    expect(b?.buyImb).toEqual([]);
  });
  it("is dropped when the engine already has that bar", () => {
    expect(liveBar(live, bar(600_000, 1), 0.5, 300_000, { o: 1, h: 1, l: 1, c: 1 })).toBeNull();
  });
});

describe("replaySlice", () => {
  const data = {
    bars: [bar(0, 1), bar(300_000, 1), bar(600_000, 1)],
    sessions: [
      {
        start: 0,
        end: DAY,
        poc: 1,
        vah: 2,
        val: 0.5,
        hvn: [1],
        lvn: [],
        ibHigh: 2,
        ibLow: 1,
        singles: [],
        rows: [[1, 5]],
        complete: true,
      },
    ],
    composite: { poc: 1 },
    stacks: [{ t: 0, direction: "long", low: 1, high: 2, broken: 600_000 }],
    signals: [
      {
        kind: "absorption",
        direction: "long",
        t: 0,
        known: 300_000,
        price: 1,
        low: 1,
        high: 1,
        detail: "",
      },
      {
        kind: "exhaustion",
        direction: "long",
        t: 300_000,
        known: 600_000,
        price: 1,
        low: 1,
        high: 1,
        detail: "",
      },
    ],
    bigTrades: [],
    confirmations: [],
    nakedPocs: [],
  } as unknown as OrderflowOut;
  it("shows only what was known at that bar's close", () => {
    const r = replaySlice(data, 1);
    expect(r.bars).toHaveLength(2);
    expect(r.signals.map((s) => s.kind)).toEqual(["absorption"]);
    expect(r.stacks[0].broken).toBeNull();
    // Levels of the session still trading, and anything computed over later days, are hidden.
    expect(r.sessions[0].complete).toBe(false);
    expect(Number.isNaN(r.sessions[0].poc)).toBe(true);
    expect(r.sessions[0].ibHigh).toBeNull();
    expect(r.composite).toBeNull();
  });
});

describe("tape", () => {
  const t = (ts: number, price: number, q: number, sell: boolean) => ({
    timeStamp: ts,
    price,
    quantity: q,
    buyerMaker: sell,
  });
  it("merges one taker order's fills (same ms and side), newest first", () => {
    const g = groupTape([t(1, 10, 1, false), t(1, 11, 3, false), t(2, 9, 1, true)]);
    expect(g).toHaveLength(2);
    expect(g[1].qty).toBe(4);
    expect(g[1].price).toBeCloseTo(10.75);
    expect([g[1].low, g[1].high, g[1].fills]).toEqual([10, 11, 2]);
    const s = tapeSpeed(g, 5, 10_000);
    expect(s.perSec).toBeCloseTo(0.2);
    expect(s.buyShare).toBeCloseTo(0.8);
  });
});

describe("compact", () => {
  it("shortens big numbers and keeps small ones readable", () => {
    expect(compact(1234)).toBe("1.2K");
    expect(compact(45_600)).toBe("46K");
    expect(compact(3_200_000)).toBe("3.2M");
    expect(compact(0.456)).toBe("0.46");
    expect(compact(12.34)).toBe("12.3");
  });
});
