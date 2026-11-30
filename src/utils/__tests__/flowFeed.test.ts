import { describe, expect, it } from "vite-plus/test";
import type { FlowMinuteOut, FlowOut } from "../../api/schema";
import {
  applyFrame,
  fromHistory,
  median,
  parseFrame,
  totalOi,
  venueCvdByBar,
  venueRows,
} from "../flowFeed";
import { FlowService } from "../../services/FlowService";

const MIN = 60_000;
const DAY = 86_400_000;
const T0 = 20_000 * DAY; // a UTC midnight

const minute = (x: Partial<FlowMinuteOut>): FlowMinuteOut => ({
  t: T0,
  venue: "BYBIT",
  market: "FUT",
  buy: 0,
  sell: 0,
  bigBuy: 0,
  bigSell: 0,
  n: 0,
  ...x,
});

const history = (x: Partial<FlowOut> = {}): FlowOut => ({
  symbol: "BTC-USDT",
  base: "BTC",
  collecting: true,
  coins: ["BTC"],
  step: 1,
  retentionDays: 30,
  venues: [
    {
      venue: "OKX",
      feeds: [],
      oiUsd: 5e9,
      oiT: T0,
      fundingPct: 0.01,
      nextFunding: T0 + 8 * 3_600_000,
    },
  ],
  minutes: [minute({ buy: 100, sell: 40, n: 3, close: 10 })],
  liquidations: [],
  asOf: T0 + 30_000,
  ...x,
});

describe("flow state", () => {
  it("loads history and applies pushed trades, liquidations, OI and funding", () => {
    const s = fromHistory(history());
    expect(s.oi.get("OKX")).toEqual({ t: T0, usd: 5e9 });
    const f = parseFrame({
      k: "ev",
      s: T0 + 40_000,
      d: 0,
      e: [
        ["t", "BYBIT", "FUT", T0 + 35_000, T0 + 35_020, 11, 50, 1, 1],
        ["t", "BYBIT", "FUT", T0 + 10_000, T0 + 10_020, 9, 999, 0, 0], // already in history
        ["l", "OKX", T0 + 36_000, T0 + 36_010, 10, 2_000, "long"],
        ["o", "BYBIT", T0 + 37_000, T0 + 37_010, 4e9],
        ["f", "BYBIT", T0 + 38_000, T0 + 38_010, 0.005, T0 + DAY],
      ],
    });
    expect(f?.k).toBe("ev");
    applyFrame(s, f!, T0 + 40_050, T0 + 30_000);
    const m = s.minutes.get(`BYBIT|FUT|${T0}`)!;
    expect([m.buy, m.sell, m.bigSell, m.n, m.close]).toEqual([100, 90, 50, 4, 11]);
    expect(s.liqs).toEqual([{ t: T0 + 36_000, venue: "OKX", px: 10, usd: 2_000, side: "long" }]);
    expect(m.oi).toBe(4e9);
    expect(s.funding.get("BYBIT")?.pct).toBe(0.005);
    expect(s.lagEngine).toEqual([50]);
    expect(s.lagTotal).toEqual([5_050]);
    expect(parseFrame({ k: "status", s: 1, v: [] })?.k).toBe("status");
    expect(parseFrame({ nope: 1 })).toBeNull();
  });

  it("keeps the newest combined book and a short live history of them", () => {
    const s = fromHistory(history());
    const frame = (t: number) =>
      parseFrame({
        k: "book",
        s: t,
        t,
        mid: 100,
        bucket: 0.5,
        bids: [[199, 1_000]],
        asks: [[201, 2_000]],
        near: { BYBIT: [1_000, 2_000] },
        feeds: { BYBIT: { state: "live", levels: 2000, error: null } },
      })!;
    applyFrame(s, frame(T0), T0);
    expect(s.book).toMatchObject({ time: T0, mid: 100, bucket: 0.5, span: 1_000 });
    expect(s.book?.bids.get(199)).toBe(1_000);
    expect(s.bookNear.BYBIT).toEqual([1_000, 2_000]);
    applyFrame(s, frame(T0 + 16 * MIN), T0 + 16 * MIN);
    expect(s.books.map((b) => b.time)).toEqual([T0 + 16 * MIN]); // older than 15 min dropped
    // A frame without a book (nothing synced yet) still updates the feed states.
    applyFrame(
      s,
      parseFrame({ k: "book", s: 1, feeds: { OKX: { state: "down", levels: 0, error: "x" } } })!,
      1,
    );
    expect(s.bookFeeds.OKX.state).toBe("down");
    expect(s.book?.time).toBe(T0 + 16 * MIN);
  });

  it("sums perp and spot CVD across venues per bar, with a session reset", () => {
    const bars = [0, 1, 2].map((k) => ({ t: T0 - 5 * MIN + k * 5 * MIN, end: T0 + k * 5 * MIN }));
    const ms = [
      minute({ t: T0 - 5 * MIN, buy: 10, sell: 0 }), // yesterday
      minute({ t: T0, buy: 30, sell: 10 }),
      minute({ t: T0 + MIN, venue: "OKX", buy: 5, sell: 0 }),
      minute({ t: T0 + 2 * MIN, market: "SPOT", venue: "COINBASE", buy: 0, sell: 7 }),
      minute({ t: T0 + 5 * MIN, buy: 1, sell: 0 }),
    ];
    expect(venueCvdByBar(bars, ms)).toEqual([
      { t: T0 - 5 * MIN, perpCvd: 10, spotCvd: 0 },
      { t: T0, perpCvd: 25, spotCvd: -7 },
      { t: T0 + 5 * MIN, perpCvd: 26, spotCvd: -7 },
    ]);
  });

  it("totals open interest with each venue carried forward", () => {
    const ms = [
      minute({ t: T0, venue: "OKX", oi: 100 }),
      minute({ t: T0, venue: "BYBIT", oi: 50 }),
      minute({ t: T0 + MIN, venue: "OKX", oi: 110 }),
      minute({ t: T0 + MIN, market: "SPOT", venue: "COINBASE", oi: 9 }),
    ];
    expect(totalOi(ms)).toEqual([
      { t: T0, usd: 150, venues: 2 },
      { t: T0 + MIN, usd: 160, venues: 2 },
    ]);
  });

  it("summarises the last hour per venue and per market", () => {
    const ms = [
      minute({ t: T0, buy: 60, sell: 40, bigBuy: 20, close: 1 }),
      minute({ t: T0 + MIN, buy: 10, sell: 0, close: 2 }),
      minute({ t: T0, venue: "COINBASE", market: "SPOT", buy: 0, sell: 5 }),
      minute({ t: T0 - 2 * 3_600_000, buy: 1e9 }), // outside the window
    ];
    const r = venueRows(ms, T0 + 2 * MIN);
    const bybit = r.rows.find((x) => x.venue === "BYBIT")!;
    expect([bybit.delta, bybit.volume, bybit.bigDelta, bybit.price]).toEqual([30, 110, 20, 2]);
    expect(bybit.buyShare).toBeCloseTo(70 / 110, 12);
    expect(r.perp).toMatchObject({ delta: 30, volume: 110, venues: 1 });
    expect(r.spot).toMatchObject({ delta: -5, buyShare: 0, venues: 1 });
  });

  it("median", () => {
    expect(median([3, 1, 2])).toBe(2);
    expect(median([4, 1, 2, 3])).toBe(2.5);
    expect(median([])).toBeNull();
  });
});

describe("FlowService", () => {
  it("buffers frames while history loads and applies only newer ones", async () => {
    let release: (h: FlowOut) => void = () => {};
    const svc = new FlowService(
      () => new Promise<FlowOut>((r) => (release = r)),
      false,
      () => T0 + 60_000,
    );
    const snap0 = svc.getSnapshot("BTC-USDT");
    expect(snap0.conn).toBe("loading");
    const p = svc.reload("BTC-USDT");
    svc.receive("BTC-USDT", {
      k: "ev",
      s: T0 + 50_000,
      d: 0,
      e: [
        ["t", "BYBIT", "FUT", T0 + 20_000, T0 + 20_000, 10, 7, 0, 0], // before asOf: in history
        ["t", "BYBIT", "FUT", T0 + 45_000, T0 + 45_000, 10, 3, 0, 0],
      ],
    });
    release(history());
    await p;
    const s = svc.getSnapshot("BTC-USDT");
    expect(s.conn).toBe("live");
    expect(s.flow.minutes.get(`BYBIT|FUT|${T0}`)?.buy).toBe(103);
    expect(s.version).toBeGreaterThan(snap0.version);
  });

  it("goes offline with the error when the engine can't be reached", async () => {
    const svc = new FlowService(() => Promise.reject(new Error("engine down")), false);
    await svc.reload("ETH-USDT");
    expect(svc.getSnapshot("ETH-USDT")).toMatchObject({ conn: "offline", error: "engine down" });
  });
});
