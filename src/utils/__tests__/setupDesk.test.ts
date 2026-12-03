import { describe, expect, it } from "vite-plus/test";
import type { AnalysisOut, OccurrenceOut, RecordOut, VerificationOut } from "../../api/schema";
import type { ForwardOut, ResearchGroupOut, ResearchOut } from "../../api/schema";
import {
  confirmationSteps,
  pooledRows,
  pooledSample,
  pooledState,
  dataChecks,
  evidenceRows,
  flowRows,
  forwardCases,
  forwardCheck,
  forwardRows,
  forwardSince,
  forwardState,
  forwardVerdict,
  levelRows,
  optionRows,
  outcomeText,
  rangeText,
  setupStatus,
  verdict,
} from "../setupDesk";
import { emptyFlow } from "../flowFeed";

const rec = (wins: number, n: number, low: number, high: number): RecordOut => ({
  n,
  wins,
  low,
  high,
  breakEven: 0.5,
});

const fmt = (v: number) => v.toFixed(1);

function occ(partial: Partial<OccurrenceOut> = {}): OccurrenceOut {
  return {
    pattern: "doubleBottom",
    direction: "long",
    location: "zone",
    time: 0,
    startTime: 0,
    close: 100,
    extreme: 95,
    points: [],
    lines: [],
    score: 5,
    checks: [],
    follow: {
      status: "confirmed",
      level: 101,
      time: 3_600_000,
      close: 102,
      volumeX: 1.8,
      first: true,
      double: true,
    },
    result: { outcome: "reached", bars: 3 },
    ...partial,
  };
}

const verification: VerificationOut = {
  patterns: rec(134, 286, 0.41, 0.53),
  byPattern: { "doubleBottom|long": rec(12, 20, 0.39, 0.78) },
  byScore: [0, 1, 2, 3, 4, 5, 6].map(() => rec(10, 40, 0.1, 0.4)),
  first: rec(46, 107, 0.34, 0.52),
  double: rec(16, 43, 0.24, 0.52),
  baselineLong: rec(1121, 2154, 0.5, 0.54),
  baselineShort: rec(1008, 2154, 0.45, 0.49),
  candles: 2190,
  open: 3,
  horizon: 20,
  moveAtr: 1,
  costPct: 0.0015,
};

describe("verdict", () => {
  it("never calls a small or zero sample anything", () => {
    expect(verdict(rec(0, 0, 0, 1)).text).toBe("not measured yet");
    expect(verdict(rec(20, 25, 0.6, 0.9)).text).toContain("too few");
  });

  it("needs the whole Wilson range above break-even for an edge", () => {
    expect(verdict(rec(70, 100, 0.6, 0.78))).toEqual({
      text: "above break-even after costs",
      tone: "good",
    });
    expect(verdict(rec(30, 100, 0.22, 0.4)).tone).toBe("bad");
    expect(verdict(rec(50, 100, 0.4, 0.6)).text).toBe("no edge shown");
  });

  it("compares with the every-candle control", () => {
    const base = rec(520, 1000, 0.49, 0.55);
    expect(verdict(rec(30, 100, 0.22, 0.4), base).text).toContain("worse than any candle");
    expect(verdict(rec(70, 100, 0.6, 0.78), base).text).toContain("better than any candle");
  });

  it("formats the range", () => {
    expect(rangeText(rec(1, 2, 0.244, 0.516))).toBe("24–52%");
  });
});

describe("evidenceRows", () => {
  it("lists this pattern, its score, 4+, double and the control, in that order", () => {
    const rows = evidenceRows(verification, occ(), "Double bottom", 6);
    expect(rows.map((r) => r.id)).toEqual(["pattern", "score", "first", "double", "baseline"]);
    expect(rows[0]).toMatchObject({ label: "Double bottom ▲", pct: "60%", range: "39–78%" });
    expect(rows[0].verdict).toContain("too few");
    expect(rows[1].label).toBe("Any pattern at 5/6");
    expect(rows[3]).toMatchObject({ pct: "37%", mine: true, tone: "neutral" });
    expect(rows[4]).toMatchObject({ label: "Any candle long", pct: "52%", mine: false });
  });

  it("uses the short control for shorts and an empty record for an unseen pattern", () => {
    const rows = evidenceRows(verification, occ({ direction: "short" }), "Double bottom", 6);
    expect(rows[0]).toMatchObject({ pct: "–", range: "–", verdict: "not measured yet" });
    expect(rows[4].label).toBe("Any candle short");
  });
});

describe("double confirmation wording", () => {
  it("shows both steps", () => {
    const [a, b] = confirmationSteps(occ(), 6, fmt);
    expect(a).toMatchObject({ state: "yes", detail: "5/6 checks" });
    expect(b.state).toBe("yes");
    expect(b.detail).toBe("close 102.0 above 101.0 · 1.8× volume");
    expect(setupStatus(occ()).text).toBe("Double confirmed");
  });

  it("waits, lapses and invalidates", () => {
    const waiting = occ({
      score: 4,
      follow: { status: "waiting", level: 101, first: true, double: false },
    });
    expect(confirmationSteps(waiting, 6, fmt)[1].state).toBe("wait");
    expect(setupStatus(waiting).tone).toBe("warn");
    const invalid = occ({ follow: { status: "invalid", level: 99, first: true, double: false } });
    expect(setupStatus(invalid).text).toBe("Invalidated");
    const weak = occ({
      score: 3,
      follow: { status: "confirmed", level: 101, first: false, double: false },
    });
    expect(confirmationSteps(weak, 6, fmt)[0].state).toBe("no");
    expect(setupStatus(weak).text).toContain("under 4 checks");
  });

  it("says what happened afterwards", () => {
    expect(outcomeText(occ(), verification)).toEqual({
      text: "Moved 1 ATR its way first (3 candles)",
      tone: "good",
    });
    expect(outcomeText(occ({ result: { outcome: null, bars: 20 } }), verification).text).toContain(
      "Open",
    );
  });
});

describe("levelRows", () => {
  const a = {
    zones: [
      { kind: "demand", low: 90, high: 95, endTime: null },
      { kind: "supply", low: 110, high: 112, endTime: null },
      { kind: "supply", low: 104, high: 105, endTime: 1 },
    ],
    orderBlocks: [{ kind: "bullish", low: 99, high: 101, endTime: null }],
    structure: [{ kind: "bos", direction: "up", level: 98, swingTime: 0, time: 0 }],
  } as unknown as AnalysisOut;

  it("finds the nearest intact levels around price and the last break", () => {
    const rows = levelRows(a, 100, fmt);
    expect(rows.map((r) => r.label)).toEqual(["Inside", "Above", "Below", "Structure"]);
    expect(rows[0].value).toBe("Bullish OB 99.0–101.0");
    expect(rows[1].value).toBe("Supply zone 110.0 (+10.00%)");
    expect(rows[2].value).toBe("Demand zone 95.0 (-5.00%)");
    expect(rows[3].value).toBe("BOS up at 98.0");
  });
});

describe("flow and options", () => {
  it("is empty before the engine sends anything", () => {
    expect(flowRows(emptyFlow("BTC"))).toEqual([]);
  });

  it("sums the last hour across venues", () => {
    const f = emptyFlow("BTC");
    f.asOf = 10 * 60_000;
    const m = (venue: "OKX" | "BYBIT", market: "FUT" | "SPOT", buy: number, sell: number) => ({
      t: 60_000,
      venue,
      market,
      buy,
      sell,
      bigBuy: 0,
      bigSell: 0,
      n: 1,
    });
    f.minutes.set("a", m("OKX", "FUT", 3e6, 1e6));
    f.minutes.set("b", m("BYBIT", "FUT", 1e6, 2e6));
    f.minutes.set("c", m("OKX", "SPOT", 0, 5e5));
    f.funding.set("OKX", { t: 0, pct: 0.01, next: 0 });
    const rows = flowRows(f);
    expect(rows[0]).toMatchObject({ label: "Perp Δ 1h", value: "+$1.0M · 2 venues", tone: "good" });
    expect(rows[1]).toMatchObject({ label: "Spot Δ 1h", value: "−$500K · 1 venue", tone: "bad" });
    expect(rows.find((r) => r.label === "Funding")?.value).toBe("+0.0100% avg · 1 venue");
  });

  it("places the walls against price", () => {
    const o = {
      t: 1,
      callWall: 110,
      putWall: 90,
      putCall: 0.84,
    } as unknown as Parameters<typeof optionRows>[0];
    expect(optionRows(o, 100, fmt).map((r) => r.value)).toEqual([
      "110.0 (+10.00%)",
      "90.0 (-10.00%)",
      "0.84",
    ]);
    expect(optionRows(null, 100, fmt)).toEqual([]);
  });
});

describe("dataChecks", () => {
  const base = {
    now: 1_000_000,
    candleSource: "BINANCE",
    candles: 500,
    analysis: null,
    analysisError: null,
    liveSource: "BINANCE",
    liveAt: 995_000,
    flow: null,
    flowError: null,
    options: null,
    optionsError: null,
  };

  it("flags missing, stale and erroring sources", () => {
    expect(dataChecks(base).map((c) => [c.label, c.state])).toEqual([
      ["Candles", "ok"],
      ["Engine", "warn"],
      ["Live price", "ok"],
    ]);
    const bad = dataChecks({ ...base, candles: 0, analysisError: "offline", liveAt: 0 });
    expect(bad.map((c) => c.state)).toEqual(["bad", "bad", "bad"]);
  });

  it("reads the engine's coverage and the flow venues", () => {
    const analysis = {
      ruleset: "2026.12-r17",
      tf: "4h",
      coverage: { behind: 2, gaps: 0 },
      verification: { candles: 2190 },
    } as unknown as AnalysisOut;
    const flow = emptyFlow("BTC");
    flow.asOf = 990_000;
    flow.venues = [
      { venue: "OKX", feeds: [{ name: "perp", state: "live", since: 0, messages: 1, last: 0 }] },
      { venue: "BYBIT", feeds: [{ name: "perp", state: "down", since: 0, messages: 0, last: 0 }] },
    ];
    const rows = dataChecks({ ...base, analysis, flow });
    expect(rows[1]).toMatchObject({
      state: "warn",
      detail: "2026.12-r17 · 2190 4h candles · 2 behind",
    });
    expect(rows[3]).toMatchObject({
      label: "Flow",
      state: "warn",
      detail: "1/2 venues live · 10 s ago",
    });
  });
});

describe("pooled study", () => {
  const g = (
    group: string,
    verdict: ResearchGroupOut["verdict"],
    y1: RecordOut,
    y2: RecordOut,
  ): ResearchGroupOut => ({
    group,
    y1,
    y2,
    all: rec(y1.wins + y2.wins, y1.n + y2.n, 0.4, 0.6),
    pY1: verdict === "control" ? null : 0.2,
    fdrPass: verdict === "edge",
    verdict,
  });
  const study: ResearchOut = {
    tf: "4h",
    state: "ready",
    current: true,
    ruleset: "2026.12-r18",
    coins: ["BTC-USDT", "ETH-USDT"],
    failed: [],
    since: Date.UTC(2024, 11, 3),
    splitAt: Date.UTC(2025, 11, 3),
    until: Date.UTC(2026, 11, 3),
    days: 730,
    costPct: 0.0015,
    moveAtr: 1,
    horizon: 20,
    fdrQ: 0.05,
    minN: 30,
    tested: 40,
    passed: 1,
    groups: [
      g("pattern:doubleBottom|long", "noEdge", rec(52, 100, 0.42, 0.62), rec(49, 100, 0.39, 0.59)),
      g("score:5", "below", rec(40, 100, 0.31, 0.5), rec(41, 100, 0.32, 0.51)),
      g("first", "noEdge", rec(500, 1000, 0.47, 0.53), rec(510, 1000, 0.48, 0.54)),
      g("double", "edge", rec(70, 100, 0.6, 0.78), rec(65, 100, 0.55, 0.74)),
      g("base:long", "control", rec(5000, 10000, 0.49, 0.51), rec(5000, 10000, 0.49, 0.51)),
    ],
  };

  it("finds the setup's groups and words each verdict", () => {
    const rows = pooledRows(study, occ(), "Double bottom");
    expect(rows.map((r) => [r.id, r.y1, r.y2, r.tone])).toEqual([
      ["pattern", "52% ·100", "49% ·100", "neutral"],
      ["score", "40% ·100", "41% ·100", "bad"],
      ["first", "50% ·1000", "51% ·1000", "neutral"],
      ["double", "70% ·100", "65% ·100", "good"],
      ["baseline", "50% ·10000", "50% ·10000", "neutral"],
    ]);
    expect(rows[3].verdict).toContain("held in year 2");
    expect(rows[0].title).toContain("year-1 p 0.200");
    expect(rows[0].be).toBe("50%");
  });

  it("says when a group never occurred", () => {
    const rows = pooledRows(study, occ({ pattern: "bullFlag" }), "Bull flag");
    expect(rows[0]).toMatchObject({ y1: "–", verdict: "not seen in the sample" });
  });

  it("names the sample, the split, costs and FDR", () => {
    expect(pooledSample(study)).toBe(
      "2 coins · 2024-12-03 → 2026-12-03 · split 2025-12-03 · costs 0.15% round trip · " +
        "FDR q 0.05: 1 of 40 groups pass year 1",
    );
  });

  it("explains a missing or stale study", () => {
    expect(pooledState(null, "offline")).toBe("Engine: offline");
    const missing = { ...study, state: "missing" as const, running: "4h" };
    expect(pooledState(missing, null)).toContain("Computing (4h now)");
    expect(pooledState({ ...study, current: false }, null)).toContain("recomputing");
    expect(pooledState(study, null)).toBeNull();
  });
});

describe("forward log", () => {
  const H4 = 4 * 3_600_000;
  const now = 100 * H4 + 60_000;
  const rec = (wins: number, n: number, low = 0, high = 1) => ({
    n,
    wins,
    low,
    high,
    breakEven: 0.54,
  });
  const f = {
    running: true,
    ruleset: "2026.12-r18",
    startedAt: Date.UTC(2026, 11, 3, 14, 20),
    tfs: ["1h", "4h"],
    symbols: ["BTC-USDT", "ETH-USDT"],
    checked: { "1h": now - 30_000, "4h": now - 60_000 },
    newest: { "1h": now - 60_000 - 3_600_000, "4h": 97 * H4 },
    failed: { "1h": [], "4h": [] },
    error: null,
    alerts: "off",
    minN: 30,
    records: [
      {
        tf: "1h",
        forward: rec(0, 0),
        other: 2,
        backtest: rec(500, 1000, 0.47, 0.53),
        compare: "tooFew",
      },
      {
        tf: "4h",
        forward: rec(12, 40, 0.16, 0.45),
        other: 0,
        backtest: rec(520, 1000, 0.49, 0.55),
        compare: "worse",
      },
    ],
    cases: [
      {
        id: "a",
        symbol: "BTC-USDT",
        tf: "4h",
        pattern: "doubleBottom",
        direction: "long",
        score: 5,
        signalTime: 0,
        closedAt: Date.UTC(2026, 11, 3, 16),
        loggedAt: Date.UTC(2026, 11, 3, 16) + 20_000,
        close: 61480,
        level: 61200,
        atr: 900,
        volumeX: 1.8,
        outcome: "reached",
        bars: 3,
        alert: "off",
      },
    ],
  } as unknown as ForwardOut;

  it("rows per timeframe, with the backtest beside the forward range", () => {
    const rows = forwardRows(f, "4h");
    expect(rows.map((r) => [r.tf, r.hit, r.n, r.backtest, r.mine, r.tone])).toEqual([
      ["1h", "–", "0 +2", "50%", false, "neutral"],
      ["4h", "30%", "40", "52%", true, "bad"],
    ]);
    expect(rows[0].title).toContain("2 logged, not counted yet");
  });

  it("never says more than n allows", () => {
    expect(forwardVerdict(f, "1h").text).toBe("too few to judge (n 0 < 30) · 2 not decided");
    expect(forwardVerdict(f, "4h")).toEqual({
      text: "worse than the backtest (n 40)",
      tone: "bad",
    });
    expect(forwardVerdict(f, "1d").text).toBe("1d is not watched");
  });

  it("lists cases in UTC with their outcome", () => {
    const [c] = forwardCases(f, () => "Double bottom");
    expect(c).toMatchObject({ when: "12-03 16:00", mark: "✓", tone: "good" });
    expect(c.text).toBe("4h ▲ Double bottom · 5/6");
    expect(c.title).toContain("logged 20 s after the close");
    expect(forwardSince(f)).toBe("since 2026-12-03 14:20 UTC · 2026.12-r18");
  });

  it("states and data-check row", () => {
    expect(forwardState(null, "offline")).toBe("Engine: offline");
    expect(forwardState({ ...f, running: false, cases: [] }, null)).toMatch(/^Off/);
    expect(forwardState(f, null)).toBeNull();
    expect(forwardCheck(f, null, now)).toEqual({
      label: "Forward log",
      state: "warn",
      detail: "checked 30 s ago · alerts off · candles behind on 4h",
    });
    expect(forwardCheck({ ...f, newest: { "1h": now, "4h": now } }, null, now)?.state).toBe("ok");
    expect(forwardCheck(f, null, now + 3_600_000)?.state).toBe("bad");
    expect(forwardCheck(null, null, now)).toBeNull();
  });
});
