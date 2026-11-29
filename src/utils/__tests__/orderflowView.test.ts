import { describe, expect, it } from "vite-plus/test";
import type { FpBarOut, OrderflowOut } from "../../api/schema";
import {
  bigCvd,
  clusterStats,
  compact,
  cvdCandles,
  groupTape,
  mergeLiveTrades,
  toFootprintBars,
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

describe("mergeLiveTrades", () => {
  const tr = (t: number, price: number, q: number, sell: boolean) => ({
    timeStamp: t,
    price,
    quantity: q,
    buyerMaker: sell,
  });
  it("adds trades after asOf to the forming bar and opens new bars", () => {
    const forming = bar(300_000, 10, { rows: [[1, 2, 3, 4]], h: 2, l: 0.5, c: 1.5 });
    const out = mergeLiveTrades(
      [bar(0, 1), forming],
      [
        tr(310_000, 9, 9, false),
        tr(320_000, 2.5, 2, false),
        tr(330_000, 1, 1, true),
        tr(610_000, 3, 4, true),
      ],
      315_000,
      0.5,
      300_000,
    );
    expect(out.map((b) => b.t)).toEqual([0, 300_000, 600_000]);
    const f = out[1];
    expect([f.h, f.c, f.volume, f.delta, f.trades]).toEqual([2.5, 1, 103, 11, 12]);
    expect(f.rows.map((r) => r[0])).toEqual([1, 2.5]);
    expect(f.rows[0]).toEqual([1, 3, 3, 5]);
    expect(forming.c).toBe(1.5); // input untouched
    expect(out[2]).toMatchObject({ o: 3, c: 3, delta: -4, volume: 4, end: 900_000 });
  });
  it("returns the same array when nothing is newer than asOf", () => {
    const bars = [bar(0, 1)];
    expect(mergeLiveTrades(bars, [tr(10, 1, 1, false)], 100, 0.5, 300_000)).toBe(bars);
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

describe("toFootprintBars", () => {
  it("maps engine rows to row indexes", () => {
    const [f] = toFootprintBars([bar(0, 1, { rows: [[1.5, 2, 3, 4]], poc: 1.5 })], 0.5);
    expect(f.openTime).toBe(0);
    expect(f.rows.get(3)).toEqual({ bid: 2, ask: 3 });
    expect(f.poc).toBe(3);
  });
});
