/**
 * The Setup Desk: one place that puts the chart's selected pattern, its double confirmation,
 * the engine's measurement of it, the levels, multi-venue flow, options walls and a check of
 * every data source side by side.
 *
 * Wording and arithmetic on engine results only: every rule (patterns, checklist, follow-through,
 * verification) lives in `backend/src/greenmtm/analysis/`. Pure functions, tested in
 * `__tests__/setupDesk.test.ts`.
 */
import type {
  AnalysisOut,
  OccurrenceOut,
  OptionsOut,
  RecordOut,
  VerificationOut,
} from "../api/schema";
import { liqTotals, oiChangePct, type Liq } from "./derivatives";
import { totalOi, venueRows, type FlowState } from "./flowFeed";

export type Tone = "good" | "bad" | "neutral" | "warn";

/** Under this many resolved cases a record is "too few" whatever its range. */
export const MIN_N = 30;

const pct0 = (x: number) => `${Math.round(x * 100)}%`;

/** Reached rate of a record (null when nothing resolved). */
export function rate(r: RecordOut): number | null {
  return r.n > 0 ? r.wins / r.n : null;
}

/** "41–53%" (the Wilson 95% range). */
export function rangeText(r: RecordOut): string {
  return `${Math.round(r.low * 100)}–${Math.round(r.high * 100)}%`;
}

/**
 * What a record shows, honestly: under `MIN_N` it is too few; otherwise its Wilson range is
 * above, below or across break-even, and against the every-candle control when given.
 */
export function verdict(r: RecordOut, baseline?: RecordOut | null): { text: string; tone: Tone } {
  if (r.n === 0) return { text: "not measured yet", tone: "neutral" };
  if (r.n < MIN_N) return { text: `too few (n ${r.n} < ${MIN_N})`, tone: "neutral" };
  let text: string;
  let tone: Tone;
  if (r.low > r.breakEven) {
    text = "above break-even (before costs)";
    tone = "good";
  } else if (r.high < r.breakEven) {
    text = "below break-even";
    tone = "bad";
  } else {
    text = "no edge shown";
    tone = "neutral";
  }
  const base = baseline ? rate(baseline) : null;
  if (base !== null && baseline && baseline.n >= MIN_N) {
    if (r.high < base) text += " · worse than any candle";
    else if (r.low > base) text += " · better than any candle";
  }
  return { text, tone };
}

export interface EvidenceRow {
  id: "pattern" | "score" | "first" | "double" | "baseline";
  label: string;
  hint: string;
  record: RecordOut;
  pct: string;
  range: string;
  verdict: string;
  tone: Tone;
  /** The row the selected setup belongs to. */
  mine: boolean;
}

/**
 * The selected setup's measured context, all on this coin and timeframe: its pattern, its
 * checklist score, every 4+ setup, every double confirmation, and any candle (the control).
 */
export function evidenceRows(
  v: VerificationOut,
  occ: OccurrenceOut,
  label: string,
  maxScore: number,
): EvidenceRow[] {
  const long = occ.direction === "long";
  const baseline = long ? v.baselineLong : v.baselineShort;
  const none: RecordOut = { n: 0, wins: 0, low: 0, high: 1, breakEven: v.breakEven };
  const rows: [EvidenceRow["id"], string, string, RecordOut, boolean][] = [
    [
      "pattern",
      `${label} ${long ? "▲" : "▼"}`,
      "Every detection of this pattern and direction on this chart",
      v.byPattern[`${occ.pattern}|${occ.direction}`] ?? none,
      true,
    ],
    [
      "score",
      `Any pattern at ${occ.score}/${maxScore}`,
      "Every pattern with the same checklist score",
      v.byScore[occ.score] ?? none,
      true,
    ],
    ["first", "Any pattern 4+ checks", "The 1st confirmation alone", v.first, occ.follow.first],
    [
      "double",
      "Double confirmed",
      "4+ checks and the follow-through close, measured from the follow-through candle",
      v.double,
      occ.follow.double,
    ],
    [
      "baseline",
      `Any candle ${long ? "long" : "short"}`,
      "The control: the same rule from every candle's close",
      baseline,
      false,
    ],
  ];
  return rows.map(([id, rowLabel, hint, record, mine]) => {
    const r = rate(record);
    const vd = id === "baseline" ? verdict(record) : verdict(record, baseline);
    return {
      id,
      label: rowLabel,
      hint,
      record,
      pct: r === null ? "–" : pct0(r),
      range: record.n ? rangeText(record) : "–",
      verdict: vd.text,
      // The control is the yardstick, not a result: never coloured.
      tone: id === "baseline" ? "neutral" : vd.tone,
      mine,
    };
  });
}

export type StepState = "yes" | "no" | "wait";

export interface Step {
  label: string;
  state: StepState;
  detail: string;
}

const FOLLOW_TEXT: Record<OccurrenceOut["follow"]["status"], string> = {
  confirmed: "closed beyond the signal candle on volume",
  waiting: "waiting for a close beyond the signal candle on 1.5× volume",
  lapsed: "no close beyond it on 1.5× volume within 10 candles",
  invalid: "price closed through the pattern's extreme first",
};

/** The double confirmation as two steps (engine: `analysis/follow_through.py`). */
export function confirmationSteps(
  occ: OccurrenceOut,
  maxScore: number,
  fmt: (v: number) => string,
): Step[] {
  const f = occ.follow;
  const side = occ.direction === "long" ? "above" : "below";
  const second: Step = {
    label: "2nd · Follow-through",
    state: f.status === "confirmed" ? "yes" : f.status === "waiting" ? "wait" : "no",
    detail:
      f.status === "confirmed" && f.close != null
        ? `close ${fmt(f.close)} ${side} ${fmt(f.level)} · ${(f.volumeX ?? 0).toFixed(1)}× volume`
        : `${FOLLOW_TEXT[f.status]} (${side} ${fmt(f.level)})`,
  };
  return [
    {
      label: "1st · Pattern 4+ checks",
      state: f.first ? "yes" : "no",
      detail: `${occ.score}/${maxScore} checks`,
    },
    second,
  ];
}

/** Headline status of the selected setup. */
export function setupStatus(occ: OccurrenceOut): { text: string; tone: Tone } {
  const f = occ.follow;
  if (f.double) return { text: "Double confirmed", tone: "good" };
  if (!f.first) return { text: "Pattern only (under 4 checks)", tone: "neutral" };
  if (f.status === "waiting") return { text: "1st ✓ · waiting for follow-through", tone: "warn" };
  if (f.status === "invalid") return { text: "Invalidated", tone: "bad" };
  return { text: "1st ✓ · no follow-through", tone: "neutral" };
}

/** What happened after this detection (from its confirmation close), as measured. */
export function outcomeText(occ: OccurrenceOut, v: VerificationOut): { text: string; tone: Tone } {
  const atr = `${v.moveAtr} ATR`;
  const n = occ.result.bars;
  const bars = `${n} candle${n === 1 ? "" : "s"}`;
  if (occ.result.outcome === "reached")
    return { text: `Moved ${atr} its way first (${bars})`, tone: "good" };
  if (occ.result.outcome === "failed")
    return { text: `Moved ${atr} against first (${bars})`, tone: "bad" };
  return { text: `Open: neither ${atr} side yet (${v.horizon}-candle window)`, tone: "neutral" };
}

export interface ContextRow {
  label: string;
  value: string;
  tone: Tone;
  hint?: string;
}

const pctFrom = (level: number, ref: number) => {
  const d = ((level - ref) / ref) * 100;
  return `${d >= 0 ? "+" : ""}${d.toFixed(2)}%`;
};

/** Nearest intact levels around `price` and the last structure break (engine levels). */
export function levelRows(a: AnalysisOut, price: number, fmt: (v: number) => string): ContextRow[] {
  type L = { name: string; low: number; high: number; support: boolean };
  const levels: L[] = [
    ...a.zones
      .filter((z) => z.endTime === null)
      .map((z) => ({
        name: z.kind === "demand" ? "Demand zone" : "Supply zone",
        low: z.low,
        high: z.high,
        support: z.kind === "demand",
      })),
    ...a.orderBlocks
      .filter((b) => b.endTime === null)
      .map((b) => ({
        name: b.kind === "bullish" ? "Bullish OB" : "Bearish OB",
        low: b.low,
        high: b.high,
        support: b.kind === "bullish",
      })),
  ];
  const out: ContextRow[] = [];
  const inside = levels.filter((l) => l.low <= price && price <= l.high);
  for (const l of inside.slice(0, 2))
    out.push({
      label: "Inside",
      value: `${l.name} ${fmt(l.low)}–${fmt(l.high)}`,
      tone: l.support ? "good" : "bad",
    });
  const above = levels.filter((l) => l.low > price).sort((x, y) => x.low - y.low)[0];
  const below = levels.filter((l) => l.high < price).sort((x, y) => y.high - x.high)[0];
  if (above)
    out.push({
      label: "Above",
      value: `${above.name} ${fmt(above.low)} (${pctFrom(above.low, price)})`,
      tone: above.support ? "neutral" : "bad",
    });
  if (below)
    out.push({
      label: "Below",
      value: `${below.name} ${fmt(below.high)} (${pctFrom(below.high, price)})`,
      tone: below.support ? "good" : "neutral",
    });
  const s = a.structure[a.structure.length - 1];
  if (s)
    out.push({
      label: "Structure",
      value: `${s.kind === "bos" ? "BOS" : "CHoCH"} ${s.direction} at ${fmt(s.level)}`,
      tone: s.direction === "up" ? "good" : "bad",
      hint: "Last close beyond a swing: BOS continues the trend, CHoCH reverses it",
    });
  return out;
}

const usd = (v: number) => {
  const a = Math.abs(v);
  const s =
    a >= 1e9
      ? `${(a / 1e9).toFixed(2)}B`
      : a >= 1e6
        ? `${(a / 1e6).toFixed(1)}M`
        : a >= 1e3
          ? `${(a / 1e3).toFixed(0)}K`
          : a.toFixed(0);
  return `${v < 0 ? "−" : v > 0 ? "+" : ""}$${s}`;
};

const HOUR = 3_600_000;

/** Last hour of every venue's flow (engine `feeds/`): observations, never a signal. */
export function flowRows(flow: FlowState): ContextRow[] {
  if (flow.asOf === 0) return [];
  const until = flow.asOf;
  const { perp, spot } = venueRows(flow.minutes.values(), until);
  const out: ContextRow[] = [];
  if (perp.venues)
    out.push({
      label: "Perp Δ 1h",
      value: `${usd(perp.delta)} · ${perp.venues} venue${perp.venues === 1 ? "" : "s"}`,
      tone: perp.delta > 0 ? "good" : perp.delta < 0 ? "bad" : "neutral",
      hint: "Aggressive buys minus sells on every perpetual venue, last hour (USD)",
    });
  if (spot.venues)
    out.push({
      label: "Spot Δ 1h",
      value: `${usd(spot.delta)} · ${spot.venues} venue${spot.venues === 1 ? "" : "s"}`,
      tone: spot.delta > 0 ? "good" : spot.delta < 0 ? "bad" : "neutral",
    });
  const pts = totalOi(flow.minutes.values());
  const nv = pts.length ? pts[pts.length - 1].venues : 0;
  const oi = oiChangePct(
    pts.filter((p) => p.venues === nv),
    HOUR,
  );
  if (oi !== null)
    out.push({
      label: "OI 1h",
      value: `${oi >= 0 ? "+" : ""}${oi.toFixed(2)}% · ${nv} venue${nv === 1 ? "" : "s"}`,
      tone: "neutral",
      hint: "Open interest summed over every venue that reports it",
    });
  const fs = [...flow.funding.values()].map((f) => f.pct);
  if (fs.length) {
    const m = fs.reduce((s, x) => s + x, 0) / fs.length;
    out.push({
      label: "Funding",
      value: `${m >= 0 ? "+" : ""}${m.toFixed(4)}% avg · ${fs.length} venue${fs.length === 1 ? "" : "s"}`,
      tone: Math.abs(m) >= 0.05 ? "warn" : "neutral",
      hint: "Mean current funding rate per period; positive = longs pay shorts",
    });
  }
  const liqs: Liq[] = flow.liqs.map((l) => ({
    t: l.t,
    price: l.px,
    usd: l.usd,
    side: l.side,
    ex: l.venue,
  }));
  const lq = liqTotals(liqs, until - HOUR);
  if (lq.long + lq.short > 0)
    out.push({
      label: "Liqs 1h",
      value: `longs ${usd(lq.long).replace("+", "")} · shorts ${usd(lq.short).replace("+", "")}`,
      tone: "neutral",
      hint: "Forced closes reported by the venues (Binance reports at most one a second)",
    });
  return out;
}

/** Nearest options walls (engine `options/`, every venue, all expiries). */
export function optionRows(o: OptionsOut | null, price: number, fmt: (v: number) => string) {
  const out: ContextRow[] = [];
  if (!o || o.t == null) return out;
  if (o.callWall != null)
    out.push({
      label: "Call wall",
      value: `${fmt(o.callWall)} (${pctFrom(o.callWall, price)})`,
      tone: "neutral",
      hint: "Most call open interest at or above spot",
    });
  if (o.putWall != null)
    out.push({
      label: "Put wall",
      value: `${fmt(o.putWall)} (${pctFrom(o.putWall, price)})`,
      tone: "neutral",
      hint: "Most put open interest at or below spot",
    });
  if (o.putCall != null)
    out.push({ label: "Put / call", value: o.putCall.toFixed(2), tone: "neutral" });
  return out;
}

export type CheckState = "ok" | "warn" | "bad";

export interface DataCheck {
  label: string;
  state: CheckState;
  detail: string;
}

export interface DataInput {
  now: number;
  /** Candles drawn: their source label and count. */
  candleSource: string | null;
  candles: number;
  /** The selected analysis (null while loading). */
  analysis: AnalysisOut | null;
  analysisError: string | null;
  /** Live price feed and when it last ticked (ms; 0 = never). */
  liveSource: string | null;
  liveAt: number;
  flow: FlowState | null;
  flowError: string | null;
  options: OptionsOut | null;
  optionsError: string | null;
}

const ago = (ms: number) =>
  ms < 90_000
    ? `${Math.max(0, Math.round(ms / 1000))} s ago`
    : ms < 2 * HOUR
      ? `${Math.round(ms / 60_000)} min ago`
      : `${Math.round(ms / HOUR)} h ago`;

/** Is every number on screen from a live, current source? One row per source. */
export function dataChecks(x: DataInput): DataCheck[] {
  const out: DataCheck[] = [];
  out.push(
    x.candles > 0
      ? { label: "Candles", state: "ok", detail: `${x.candles} · ${x.candleSource ?? "source?"}` }
      : { label: "Candles", state: "bad", detail: "none loaded" },
  );
  if (x.analysisError) out.push({ label: "Engine", state: "bad", detail: x.analysisError });
  else if (!x.analysis) out.push({ label: "Engine", state: "warn", detail: "analysing…" });
  else {
    const c = x.analysis.coverage;
    out.push({
      label: "Engine",
      state: c.behind > 0 || c.gaps > 0 ? "warn" : "ok",
      detail:
        `${x.analysis.ruleset} · ${x.analysis.verification.candles} ${x.analysis.tf} candles` +
        (c.behind > 0 ? ` · ${c.behind} behind` : "") +
        (c.gaps > 0 ? ` · ${c.gaps} gaps` : ""),
    });
  }
  const liveAge = x.liveAt ? x.now - x.liveAt : Infinity;
  out.push({
    label: "Live price",
    state: liveAge < 60_000 ? "ok" : liveAge < 5 * 60_000 ? "warn" : "bad",
    detail: x.liveAt ? `${x.liveSource ?? "feed"} · ${ago(liveAge)}` : "no tick yet",
  });
  if (x.flowError && !x.flow?.asOf) out.push({ label: "Flow", state: "bad", detail: x.flowError });
  else if (x.flow) {
    const live = x.flow.venues.filter((v) => v.feeds.some((f) => f.state === "live")).length;
    const age = x.flow.asOf ? x.now - x.flow.asOf : Infinity;
    out.push({
      label: "Flow",
      state: live === 0 || age > 5 * 60_000 ? "bad" : live < x.flow.venues.length ? "warn" : "ok",
      detail: `${live}/${x.flow.venues.length} venues live · ${x.flow.asOf ? ago(age) : "no data"}`,
    });
  }
  if (x.optionsError) out.push({ label: "Options", state: "warn", detail: x.optionsError });
  else if (x.options) {
    const age = x.options.t ? x.now - x.options.t : Infinity;
    out.push({
      label: "Options",
      state: !x.options.t ? "warn" : age > 10 * 60_000 ? "warn" : "ok",
      detail: x.options.t
        ? `walls ${ago(age)}`
        : x.options.collecting
          ? "first poll running"
          : "no options listed",
    });
  }
  return out;
}
