import { describe, expect, it } from "vite-plus/test";
import type { ConfirmationOut, FpBarOut, OrderflowOut, SessionOut } from "../../api/schema";
import {
  flowLines,
  latestTest,
  lessonSteps,
  nowSummary,
  pickLesson,
  testVerdict,
  withGapCandles,
} from "../orderflowGuide";

const M5 = 300_000;
const bar = (t: number): FpBarOut => ({
  t,
  end: t + M5,
  o: 1,
  h: 2,
  l: 0.5,
  c: 1.5,
  volume: 100,
  delta: 3,
  dmax: 5,
  dmin: -1,
  trades: 10,
  bigDelta: 0,
  poc: 1,
  rows: [[1, 2, 3, 4]],
  buyImb: [],
  sellImb: [],
});

const conf = (t: number, score: number, extra: Partial<ConfirmationOut> = {}): ConfirmationOut => ({
  t,
  known: t + 2 * M5,
  direction: "long",
  levelKind: "prevVAL",
  levelLabel: "yesterday's value area low",
  levelPrice: 100,
  checks: (["context", "arrival", "reaction", "invalidation"] as const).map((id, i) => ({
    id,
    passed: i < score,
    detail: `${id} detail`,
  })),
  score,
  entry: score === 4 ? 101 : null,
  stop: score === 4 ? 99 : null,
  outcome: score === 4 ? "win" : null,
  ...extra,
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

describe("withGapCandles", () => {
  it("merges candles in time order, marks them, and lets engine bars win", () => {
    const g = { t: 0, end: M5, o: 1, h: 2, l: 0, c: 1, volume: 5, delta: null };
    const r = withGapCandles([bar(M5), bar(2 * M5)], [g, { ...g, t: M5, delta: 4 }]);
    expect(r.bars.map((b) => b.t)).toEqual([0, M5, 2 * M5]);
    expect([...r.candleOnly]).toEqual([0]);
    expect(r.bars[0].rows).toEqual([]);
    expect(r.bars[0].delta).toBe(0);
  });
});

describe("nowSummary", () => {
  const d = (state: SessionOut["state"]) =>
    ({ sessions: [session({}), session({ complete: false, state })] }) as unknown as OrderflowOut;
  it("words balance inside value and finds the nearest line", () => {
    const s = nowSummary(d("balance"), 108);
    expect(s.headline).toBe("Balance: price is inside yesterday's value");
    expect(s.nearest?.label).toBe("yesterday's value high");
    expect(s.tone).toBe("flat");
  });
  it("says only trade with the move in imbalance", () => {
    const s = nowSummary(d("imbalanceDown"), 85);
    expect(s.headline).toContain("below");
    expect(s.hint).toContain("shorts");
    expect(s.tone).toBe("down");
  });
  it("waits without a complete day", () => {
    const x = { sessions: [session({ complete: false })] } as unknown as OrderflowOut;
    expect(nowSummary(x, 100).nearest).toBeNull();
  });
});

describe("tests and lessons", () => {
  it("latestTest and testVerdict", () => {
    const a = conf(M5, 1);
    const b = conf(5 * M5, 4);
    expect(latestTest([a, b])).toBe(b);
    expect(testVerdict(b)).toContain("+1R");
    expect(testVerdict(a)).toContain("Stopped at Arrival (1/4)");
    const waiting = conf(M5, 2, {
      checks: [
        { id: "context", passed: true, detail: "" },
        { id: "arrival", passed: true, detail: "" },
        { id: "reaction", passed: false, detail: "waiting: 2 more bar(s)" },
      ],
    });
    expect(testVerdict(waiting)).toContain("Waiting at Reaction");
  });
  it("pickLesson prefers a resolved 4/4 at yesterday's lines, else the furthest touch", () => {
    const lvn = conf(9 * M5, 4, { levelKind: "LVN" });
    const prev = conf(3 * M5, 4);
    expect(pickLesson([lvn, prev])).toBe(prev);
    expect(pickLesson([lvn])).toBe(lvn);
    const a = conf(M5, 2);
    const b = conf(2 * M5, 3);
    expect(pickLesson([a, b])).toBe(b);
    expect(pickLesson([])).toBeNull();
  });
  it("lessonSteps walk forward in time and never before the touch for later steps", () => {
    const bars = Array.from({ length: 40 }, (_, i) => bar(i * M5));
    const c = conf(10 * M5, 4);
    const steps = lessonSteps(c, bars);
    expect(steps.map((s) => s.id)).toEqual([
      "intro",
      "context",
      "arrival",
      "reaction",
      "invalidation",
      "outcome",
    ]);
    const at = steps.map((s) => s.bar);
    expect(at).toEqual([...at].sort((x, y) => x - y));
    expect(steps.find((s) => s.id === "reaction")?.bar).toBe(12);
    expect(steps[steps.length - 1].bar).toBeLessThan(40);
  });
});

describe("flowLines", () => {
  it("draws yesterday's three lines and the picked setup", () => {
    const d = { sessions: [session({}), session({ complete: false })] } as unknown as OrderflowOut;
    expect(flowLines(d, null).map((l) => l.price)).toEqual([110, 100, 90]);
    const c = conf(M5, 4);
    expect(flowLines(d, c).map((l) => l.label)).toContain("4/4 stop");
    expect(flowLines({ sessions: [] } as unknown as OrderflowOut, null)).toEqual([]);
  });
});
