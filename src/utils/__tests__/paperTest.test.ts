import { describe, expect, it } from "vite-plus/test";
import type { PaperOut, PaperTradeOut } from "../../api/schema";
import {
  openTrades,
  paperCheck,
  paperSince,
  paperState,
  paperSummary,
  paperTrades,
  paperVerdict,
  priceText,
} from "../paperTest";
import { dataChecks } from "../setupDesk";

const H4 = 4 * 3_600_000;
const NOW = Date.UTC(2026, 11, 15, 13, 0);

function trade(over: Partial<PaperTradeOut> = {}): PaperTradeOut {
  return {
    seq: 1,
    symbol: "BTC-USDT",
    direction: "long",
    entryTime: NOW - 10 * H4,
    closedAt: NOW - 9 * H4,
    loggedAt: NOW - 9 * H4 + 20_000,
    price: 61480,
    stop: 59000,
    target: 68920,
    equity: 1000,
    qty: 0.008,
    riskUsd: 19.84,
    exitClosedAt: null,
    exitPrice: null,
    exitReason: null,
    pnl: null,
    r: null,
    bars: 9,
    ...over,
  };
}

function paper(over: Partial<PaperOut> = {}): PaperOut {
  return {
    running: true,
    rule: "trend4h-v1",
    ruleText: "4h · EMA 7/34 cross",
    startedAt: Date.UTC(2026, 11, 15, 12, 0),
    symbols: Array.from({ length: 20 }, (_, i) => `C${i}-USDT`),
    capital: 1000,
    risk: 0.02,
    maxTrades: 100,
    equity: 1000,
    closed: 0,
    wins: 0,
    openTrades: 0,
    openRisk: 0,
    meanR: null,
    low: null,
    high: null,
    maxDrawdown: 0,
    verdict: "tooFew",
    finished: false,
    backtest: [{ label: "2017-2026", n: 468, mean: 0.41, low: 0.26, high: 0.57 }],
    trades: [],
    checked: NOW - 60_000,
    newest: NOW - 2 * H4,
    oldest: NOW - 2 * H4,
    failed: [],
    error: null,
    alerts: "off",
    ...over,
  };
}

describe("paper test", () => {
  it("formats prices like the engine's alerts", () => {
    expect(priceText(61480)).toBe("61480");
    expect(priceText(3512.44)).toBe("3512.4");
    expect(priceText(0.0000123)).toBe("0.000012300");
  });

  it("summarises the account and the backtest it is compared with", () => {
    const rows = paperSummary(
      paper({
        equity: 1058.2,
        closed: 31,
        wins: 12,
        meanR: 0.12,
        low: -0.2,
        high: 0.44,
        verdict: "noEdge",
        maxDrawdown: 0.08,
        openTrades: 3,
        openRisk: 63.5,
        trades: [trade()],
      }),
    );
    expect(rows[0]).toMatchObject({ label: "Account", value: "$1,058.20 (+5.8%)", tone: "good" });
    expect(rows[1].value).toBe("31 of 100 closed · 3 open");
    expect(rows[2]).toMatchObject({ label: "At risk now", value: "$63.50 (6%)" });
    expect(rows[3].value).toBe("+0.12R [−0.20R, +0.44R]");
    expect(rows[4].value).toBe("8%");
    expect(rows[5]).toMatchObject({
      label: "Backtest 2017-2026",
      value: "+0.41R [+0.26R, +0.57R] n 468",
    });
    expect(paperSummary(paper())[2].value).toBe("nothing open");
  });

  it("never states more than n allows", () => {
    expect(paperVerdict(paper({ closed: 5 })).text).toBe("too few to judge (n 5 < 30)");
    expect(paperVerdict(paper({ closed: 40, verdict: "noEdge" })).text).toContain("no edge shown");
    const done = paperVerdict(paper({ closed: 100, verdict: "edge", finished: true }));
    expect(done).toEqual({
      text: "Test finished (100 trades): edge shown: the 95% range is above 0 after costs",
      tone: "good",
    });
  });

  it("lists open and closed trades, newest first", () => {
    const closed = trade({
      seq: 1,
      exitClosedAt: NOW - 3 * H4,
      exitPrice: 68920,
      exitReason: "target",
      pnl: 59.1,
      r: 2.98,
      bars: 6,
    });
    const open = trade({ seq: 2, symbol: "ETH-USDT", direction: "short", price: 3512.44, bars: 2 });
    const p = paper({ trades: [open, closed] });
    expect(openTrades(p).map((t) => t.seq)).toEqual([2]);
    const rows = paperTrades(p);
    expect(rows[0]).toMatchObject({ text: "#2 ▼ ETH", result: "open · 2/120" });
    expect(rows[1]).toMatchObject({
      text: "#1 ▲ BTC · target",
      result: "+2.98R +$59.10",
      tone: "good",
    });
    expect(rows[1].title).toContain("61480 → 68920, closed at the target");
    expect(rows[0].title).toContain("Open at 3512.4");
  });

  it("says why there is nothing yet", () => {
    expect(paperState(null, "HTTP 500")).toBe("Engine: HTTP 500");
    expect(paperState(paper({ running: false }), null)).toContain("GREENMTM_PAPER=0");
    expect(paperState(paper(), null)).toBeNull();
    expect(paperSince(paper())).toBe("since 2026-12-15 12:00 UTC · trend4h-v1 · 20 coins");
  });

  it("checks the job in the data check", () => {
    expect(paperCheck(paper(), null, NOW)).toMatchObject({ state: "ok" });
    expect(paperCheck(paper({ running: false }), null, NOW)?.state).toBe("warn");
    expect(paperCheck(paper({ oldest: NOW - 12 * H4 }), null, NOW)?.detail).toContain("behind");
    expect(paperCheck(paper({ failed: ["TAO-USDT"] }), null, NOW)?.detail).toContain(
      "1 coins failing",
    );
    expect(paperCheck(paper({ checked: NOW - 3_600_000 }), null, NOW)?.state).toBe("bad");
    expect(paperCheck(null, "offline", NOW)).toMatchObject({ state: "bad" });
    const rows = dataChecks({
      now: NOW,
      candleSource: "x",
      candles: 10,
      analysis: null,
      analysisError: null,
      liveSource: null,
      liveAt: 0,
      flow: null,
      flowError: null,
      options: null,
      optionsError: null,
      paper: paper(),
    });
    expect(rows.map((r) => r.label)).toContain("Paper test");
  });
});
