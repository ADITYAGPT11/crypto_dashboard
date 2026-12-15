/**
 * The $1,000 paper test of the 4h trend rule (engine `forward/paper.py`): wording and arithmetic
 * on the engine's ledger only. The rule, the sizing and every trade live in the engine; nothing
 * here places an order. Pure functions, tested in `__tests__/paperTest.test.ts`.
 */
import type { PaperOut, PaperTradeOut } from "../api/schema";
import type { ContextRow, DataCheck, Tone } from "./setupDesk";

const H4 = 4 * 3_600_000;
const MIN_N = 30;

const usd = (x: number) =>
  `${x < 0 ? "−" : ""}$${Math.abs(x).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const signedUsd = (x: number) => (x >= 0 ? `+${usd(x)}` : usd(x));
const rText = (x: number) => `${x >= 0 ? "+" : "−"}${Math.abs(x).toFixed(2)}R`;

/** Five significant digits, never scientific (61480, 3512.4, 0.0000123). */
export function priceText(x: number): string {
  if (!Number.isFinite(x) || x === 0) return String(x);
  const digits = Math.max(0, 4 - Math.floor(Math.log10(Math.abs(x))));
  return x.toFixed(Math.min(digits, 12));
}

const utc = (ms: number) => {
  const d = new Date(ms).toISOString();
  return `${d.slice(5, 10)} ${d.slice(11, 16)}`;
};

const ago = (ms: number) =>
  ms < 90_000
    ? `${Math.max(0, Math.round(ms / 1000))} s ago`
    : ms < 2 * 3_600_000
      ? `${Math.round(ms / 60_000)} min ago`
      : `${Math.round(ms / 3_600_000)} h ago`;

/** The open trades (at most one per coin), newest first. */
export function openTrades(p: PaperOut): PaperTradeOut[] {
  return p.trades.filter((t) => t.exitClosedAt == null);
}

/** Account, progress, record and the backtest it is compared with. */
export function paperSummary(p: PaperOut): ContextRow[] {
  const change = p.equity / p.capital - 1;
  const rows: ContextRow[] = [
    {
      label: "Account",
      value: `${usd(p.equity)} (${change >= 0 ? "+" : "−"}${Math.abs(change * 100).toFixed(1)}%)`,
      tone: change > 0 ? "good" : change < 0 ? "bad" : "neutral",
      hint: `Started with ${usd(p.capital)}; closed trades only, open ones are not marked`,
    },
    {
      label: "Trades",
      value: `${p.closed} of ${p.maxTrades} closed${p.openTrades ? ` · ${p.openTrades} open` : ""}`,
      tone: "neutral",
      hint: `${p.wins} won · no new trade after the ${p.maxTrades}th; the test ends when all have closed`,
    },
    {
      label: "At risk now",
      value: p.openTrades
        ? `${usd(p.openRisk)} (${Math.round((p.openRisk / p.equity) * 100)}%)`
        : "nothing open",
      tone: p.openRisk / p.equity >= 0.2 ? "warn" : "neutral",
      hint: "Lost together if every open trade hits its stop; at most one trade per coin",
    },
    {
      label: "Mean a trade",
      value:
        p.meanR == null
          ? "–"
          : `${rText(p.meanR)}` +
            (p.low != null && p.high != null ? ` [${rText(p.low)}, ${rText(p.high)}]` : ""),
      tone: p.verdict === "edge" ? "good" : "neutral",
      hint: "After fees and slippage, funding not included; 95% range",
    },
    {
      label: "Worst fall",
      value: `${Math.round(p.maxDrawdown * 100)}%`,
      tone: p.maxDrawdown >= 0.25 ? "bad" : "neutral",
      hint: "Largest fall of the closed-trade account from a high",
    },
  ];
  for (const b of p.backtest)
    rows.push({
      label: `Backtest ${b.label}`,
      value: `${rText(b.mean)} [${rText(b.low)}, ${rText(b.high)}] n ${b.n}`,
      tone: "neutral",
      hint: `${b.label} · 20 coins, Binance spot 4h, every signal with one open trade per coin, after fees, slippage and funding`,
    });
  return rows;
}

/** The verdict line, never stronger than its n allows. */
export function paperVerdict(p: PaperOut): { text: string; tone: Tone } {
  const pre = p.finished ? `Test finished (${p.maxTrades} trades): ` : "";
  if (p.verdict === "tooFew")
    return { text: `${pre}too few to judge (n ${p.closed} < ${MIN_N})`, tone: "neutral" };
  if (p.verdict === "edge")
    return { text: `${pre}edge shown: the 95% range is above 0 after costs`, tone: "good" };
  return { text: `${pre}no edge shown: the 95% range includes 0`, tone: "neutral" };
}

export interface PaperTradeRow {
  key: string;
  when: string;
  text: string;
  result: string;
  tone: Tone;
  title: string;
}

/** The newest paper trades, one line each (times in UTC, when the entry candle closed). */
export function paperTrades(p: PaperOut, limit = 6): PaperTradeRow[] {
  return p.trades.slice(0, limit).map((t) => {
    const arrow = t.direction === "long" ? "▲" : "▼";
    const head = `#${t.seq} ${arrow} ${t.symbol.replace("-USDT", "")}`;
    const size =
      `${t.qty.toPrecision(4)} coins (${usd(t.qty * t.price)}), risk ${usd(t.riskUsd)} of ` +
      usd(t.equity);
    if (t.exitClosedAt == null || t.r == null || t.pnl == null)
      return {
        key: `${t.seq}`,
        when: utc(t.closedAt),
        text: head,
        result: `open · ${t.bars ?? 0}/120`,
        tone: "neutral",
        title:
          `Open at ${priceText(t.price)} · stop ${priceText(t.stop)} · target ` +
          `${priceText(t.target)} · ${size}`,
      };
    return {
      key: `${t.seq}`,
      when: utc(t.closedAt),
      text: `${head} · ${t.exitReason ?? "closed"}`,
      result: `${rText(t.r)} ${signedUsd(t.pnl)}`,
      tone: t.pnl > 0 ? "good" : "bad",
      title:
        `${priceText(t.price)} → ${priceText(t.exitPrice ?? 0)}, closed at the ` +
        `${t.exitReason ?? "?"} ${utc(t.exitClosedAt)} UTC after ${t.bars ?? "?"} candles · ` +
        `stop ${priceText(t.stop)} · target ${priceText(t.target)} · ${size}`,
    };
  });
}

/** Why there is nothing to read yet, or null. */
export function paperState(p: PaperOut | null, error: string | null): string | null {
  if (!p) return error ? `Engine: ${error}` : "Loading…";
  if (!p.running && !p.trades.length)
    return "Off: the engine runs it unless GREENMTM_PAPER=0. No paper trade yet.";
  return null;
}

/** "since 2026-12-15 14:20 UTC · trend4h-v1 · 20 coins". */
export function paperSince(p: PaperOut): string {
  const when =
    p.startedAt != null
      ? `since ${new Date(p.startedAt).toISOString().slice(0, 16).replace("T", " ")} UTC`
      : "not started";
  return `${when} · ${p.rule} · ${p.symbols.length} coins`;
}

/** The paper test's row in the data check: is the job running and are its candles current? */
export function paperCheck(
  p: PaperOut | null,
  error: string | null,
  now: number,
): DataCheck | null {
  const label = "Paper test";
  if (error && !p) return { label, state: "bad", detail: error };
  if (!p) return null;
  if (!p.running) return { label, state: "warn", detail: "off (GREENMTM_PAPER=0)" };
  if (!p.checked) return { label, state: "warn", detail: "first pass running" };
  const age = now - p.checked;
  const lastClosed = Math.floor(now / H4) * H4 - H4;
  const behind = p.oldest != null && lastClosed - p.oldest > H4;
  const bits = [`checked ${ago(age)}`, `alerts ${p.alerts === "telegram" ? "Telegram" : "off"}`];
  if (behind) bits.push(`4h candles behind (oldest ${utc(p.oldest ?? 0)} UTC)`);
  if (p.failed.length) bits.push(`${p.failed.length} coins failing`);
  if (p.error) bits.push(p.error);
  return {
    label,
    state: age > 20 * 60_000 || p.error ? "bad" : behind || p.failed.length ? "warn" : "ok",
    detail: bits.join(" · "),
  };
}
