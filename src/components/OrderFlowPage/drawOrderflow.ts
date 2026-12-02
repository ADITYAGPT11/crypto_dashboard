/**
 * Canvas drawing for the Order Flow chart (ATAS-style): footprint cells, imbalances, bar POCs,
 * stacked zones, session levels, options call / put walls, volume profile, signals, big trades,
 * model marks and the cluster-statistics table. Geometry comes from the chart (x per bar, y per price); this file
 * only paints what the engine sent.
 */
import type {
  ConfirmationOut,
  FpBarOut,
  FlowSignalOut,
  OrderflowOut,
  SessionOut,
} from "../../api/schema";
import { compact, STAT_LABEL, STAT_ROWS, type StatRow } from "../../utils/orderflowView";
import { LINE_HELP, SIGNAL_HELP } from "../../utils/orderflowGuide";
import type { LiqBubble } from "../../utils/derivatives";
import type { WallLines } from "../../utils/optionWalls";

export type CellMode = "bidask" | "delta" | "volume" | "profile";

export interface Layers {
  levels: boolean;
  nodes: boolean;
  signals: boolean;
  stacks: boolean;
  bigTrades: boolean;
  profile: boolean;
  model: boolean;
  /** Today's developing levels, initial balance, composite and naked POCs (Pro). */
  extraLevels: boolean;
  /** Plain words on the lines ("Yesterday's POC" instead of "pPOC"): Simple mode. */
  plainLabels: boolean;
}

/** Something drawn that explains itself on hover (a box in chart pixels). */
export interface Hit {
  x0: number;
  x1: number;
  y0: number;
  y1: number;
  text: string;
}

export const UP = "8,153,129";
export const DOWN = "242,54,69";
const AMBER = "240,163,94";
const BLUE = "41,98,255";
const VIOLET = "164,135,242";
const TEXT = "#d1d4dc";
const FONT = "10px -apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, sans-serif";

export interface Geo {
  g: CanvasRenderingContext2D;
  /** x centre of bar i (null when off screen). */
  x: (i: number) => number | null;
  y: (price: number) => number | null;
  barW: number;
  plotW: number;
  top: number;
  bottom: number;
  from: number;
  to: number;
  step: number;
  decimals: number;
  /** Hover targets collected while drawing. */
  hits: Hit[];
}

const PLAIN: Record<string, string> = {
  pPOC: "Yesterday's POC",
  pVAH: "Yesterday's value high",
  pVAL: "Yesterday's value low",
};

const SIGNAL_LETTER: Record<FlowSignalOut["kind"], string> = {
  absorption: "A",
  absorptionRetest: "R",
  exhaustion: "E",
  stackedImbalance: "S",
  trapped: "T",
  divergence: "D",
  failedAuction: "F",
};
export const SIGNAL_NAME: Record<FlowSignalOut["kind"], string> = {
  absorption: "Absorption",
  absorptionRetest: "Absorption retest held",
  exhaustion: "Exhaustion",
  stackedImbalance: "Stacked imbalance",
  trapped: "Trapped traders",
  divergence: "Delta divergence",
  failedAuction: "Failed auction",
};

function px(v: number): number {
  return Math.round(v) + 0.5;
}

/** Footprint cells of the visible bars; returns true when cells were drawn (zoomed in enough). */
export function drawCells(geo: Geo, bars: readonly FpBarOut[], mode: CellMode): boolean {
  const { g, x, y, barW, step } = geo;
  const y0 = y(0) ?? 0;
  const y1 = y(step) ?? 0;
  const rowH = Math.abs(y0 - y1);
  const cellW = barW * 0.86;
  if (cellW < 16 || rowH < 3) return false;
  // Scale: largest cell in view.
  let maxV = 0;
  let maxD = 0;
  for (let i = Math.max(0, geo.from); i <= Math.min(bars.length - 1, geo.to); i++)
    for (const [, b, a] of bars[i].rows) {
      maxV = Math.max(maxV, a + b, mode === "bidask" ? Math.max(a, b) * 2 : 0);
      maxD = Math.max(maxD, Math.abs(a - b));
    }
  g.save();
  g.font = FONT;
  g.textBaseline = "middle";
  const textOK = rowH >= 9.5;
  for (let i = Math.max(0, geo.from); i <= Math.min(bars.length - 1, geo.to); i++) {
    const bar = bars[i];
    const cx = x(i);
    if (cx === null) continue;
    const left = cx - cellW / 2 + 5;
    const w = cellW - 5;
    const up = bar.c >= bar.o;
    if (!bar.rows.length) {
      // Candle-only bar (no ticks yet): a plain, muted candle.
      const [yo, yc, yh, yl] = [y(bar.o), y(bar.c), y(bar.h), y(bar.l)];
      if (yo !== null && yc !== null && yh !== null && yl !== null) {
        g.fillStyle = `rgba(${up ? UP : DOWN},0.75)`;
        const bw = Math.max(3, Math.min(14, barW * 0.5));
        g.fillRect(Math.round(cx) - 0.5, yh, 1, yl - yh);
        g.fillRect(cx - bw / 2, Math.min(yo, yc), bw, Math.max(1, Math.abs(yc - yo)));
      }
      continue;
    }
    // Thin candle at the left edge of the cell column.
    const yo = y(bar.o);
    const yc = y(bar.c);
    const yh = y(bar.h);
    const yl = y(bar.l);
    if (yo !== null && yc !== null && yh !== null && yl !== null) {
      g.fillStyle = `rgb(${up ? UP : DOWN})`;
      g.fillRect(cx - cellW / 2 + 1.5, yh, 1, yl - yh);
      g.fillRect(cx - cellW / 2, Math.min(yo, yc), 4, Math.max(1, Math.abs(yc - yo)));
    }
    const buy = new Set(bar.buyImb);
    const sell = new Set(bar.sellImb);
    for (const [p, b, a] of bar.rows) {
      const ty = y(p + step);
      const by = y(p);
      if (ty === null || by === null) continue;
      const top = Math.min(ty, by);
      const h = Math.max(1, Math.abs(by - ty) - (rowH > 6 ? 1 : 0));
      const v = a + b;
      const d = a - b;
      if (mode === "bidask") {
        const half = w / 2;
        g.fillStyle = `rgba(${DOWN},${0.08 + 0.55 * Math.min(1, b / (maxV / 2 || 1))})`;
        g.fillRect(left, top, half - 0.5, h);
        g.fillStyle = `rgba(${UP},${0.08 + 0.55 * Math.min(1, a / (maxV / 2 || 1))})`;
        g.fillRect(left + half + 0.5, top, half - 0.5, h);
        if (sell.has(p)) {
          g.strokeStyle = `rgb(${DOWN})`;
          g.lineWidth = 1.2;
          g.strokeRect(left + 0.5, top + 0.5, half - 1.5, h - 1);
        }
        if (buy.has(p)) {
          g.strokeStyle = "rgb(38,224,184)";
          g.lineWidth = 1.2;
          g.strokeRect(left + half + 1, top + 0.5, half - 1.5, h - 1);
        }
        if (textOK && w >= 56) {
          g.textAlign = "right";
          g.fillStyle = sell.has(p) ? "#ff8a95" : TEXT;
          g.font = sell.has(p) ? `bold ${FONT}` : FONT;
          g.fillText(compact(b), left + half - 3, top + h / 2);
          g.textAlign = "left";
          g.fillStyle = buy.has(p) ? "#5ff0cc" : TEXT;
          g.font = buy.has(p) ? `bold ${FONT}` : FONT;
          g.fillText(compact(a), left + half + 3, top + h / 2);
          g.font = FONT;
        }
      } else if (mode === "delta") {
        const k = Math.min(1, Math.abs(d) / (maxD || 1));
        g.fillStyle = `rgba(${d >= 0 ? UP : DOWN},${0.1 + 0.7 * k})`;
        g.fillRect(left, top, w, h);
        if (textOK && w >= 30) {
          g.textAlign = "center";
          g.fillStyle = TEXT;
          g.fillText(`${d > 0 ? "+" : ""}${compact(d)}`, left + w / 2, top + h / 2);
        }
      } else if (mode === "volume") {
        const k = Math.min(1, v / (maxV || 1));
        g.fillStyle = `rgba(${BLUE},${0.08 + 0.75 * k})`;
        g.fillRect(left, top, w, h);
        if (textOK && w >= 30) {
          g.textAlign = "center";
          g.fillStyle = TEXT;
          g.fillText(compact(v), left + w / 2, top + h / 2);
        }
      } else {
        const len = (w * v) / (maxV || 1);
        g.fillStyle = `rgba(${d >= 0 ? UP : DOWN},0.55)`;
        g.fillRect(left, top, Math.max(1, len), h);
      }
      if (mode !== "bidask" && (buy.has(p) || sell.has(p))) {
        g.strokeStyle = buy.has(p) ? "rgb(38,224,184)" : `rgb(${DOWN})`;
        g.lineWidth = 1.2;
        g.strokeRect(left + 0.5, top + 0.5, w - 1, h - 1);
      }
    }
    // Bar POC.
    const pt = y(bar.poc + step);
    const pb = y(bar.poc);
    if (pt !== null && pb !== null) {
      g.strokeStyle = `rgba(${AMBER},0.95)`;
      g.lineWidth = 1.2;
      g.strokeRect(px(left), px(Math.min(pt, pb)), w, Math.abs(pb - pt));
    }
    // Bar outline in its direction's colour.
    if (yh !== null && yl !== null) {
      g.strokeStyle = `rgba(${up ? UP : DOWN},0.35)`;
      g.lineWidth = 1;
      const ht = y(Math.floor(bar.h / step + 1e-9) * step + step) ?? yh;
      const hb = y(Math.floor(bar.l / step + 1e-9) * step) ?? yl;
      g.strokeRect(px(left - 1), px(ht), w + 2, hb - ht);
    }
  }
  g.restore();
  return true;
}

/** Stacked-imbalance zones from their bar to the bar that broke them (or the right edge). */
export function drawStacks(geo: Geo, d: OrderflowOut, barIndex: Map<number, number>): void {
  const { g, x, y, plotW } = geo;
  g.save();
  g.font = FONT;
  for (const s of d.stacks) {
    const i = barIndex.get(s.t);
    if (i === undefined || i > geo.to) continue;
    const j = s.broken !== null ? (barIndex.get(s.broken) ?? null) : null;
    if (j !== null && j < geo.from) continue;
    const x0 = x(i) ?? -10;
    const x1 = j !== null ? (x(j) ?? plotW) : plotW;
    const yt = y(s.high);
    const yb = y(s.low);
    if (yt === null || yb === null) continue;
    const rgb = s.direction === "long" ? UP : DOWN;
    g.fillStyle = `rgba(${rgb},${s.broken === null ? 0.14 : 0.07})`;
    g.fillRect(x0, yt, x1 - x0, yb - yt);
    g.strokeStyle = `rgba(${rgb},0.5)`;
    g.setLineDash([3, 3]);
    g.strokeRect(px(x0), px(yt), x1 - x0, yb - yt);
    g.setLineDash([]);
  }
  g.restore();
}

interface LevelLine {
  price: number;
  from: number;
  to: number;
  label: string;
  rgb: string;
  dash: number[];
  width: number;
}

/** Session levels: previous session POC / VAH / VAL across the next session, the developing
 * session's (faint), composite POC, naked POCs, initial balance, nodes. */
export function drawLevels(
  geo: Geo,
  d: OrderflowOut,
  bars: readonly FpBarOut[],
  layers: Layers,
): void {
  const { g, x, y, plotW } = geo;
  const lines: LevelLine[] = [];
  const idxAt = (t: number) => {
    let lo = 0;
    let hi = bars.length - 1;
    while (lo < hi) {
      const m = (lo + hi) >> 1;
      if (bars[m].t < t) lo = m + 1;
      else hi = m;
    }
    return lo;
  };
  const sessions = d.sessions;
  for (let k = 0; k < sessions.length; k++) {
    const s: SessionOut = sessions[k];
    const next = sessions[k + 1];
    if (s.complete && next) {
      const a = idxAt(next.start);
      const b = idxAt(next.end) - 1;
      lines.push(
        { price: s.poc, from: a, to: b, label: "pPOC", rgb: AMBER, dash: [], width: 1.5 },
        { price: s.vah, from: a, to: b, label: "pVAH", rgb: BLUE, dash: [6, 3], width: 1.2 },
        { price: s.val, from: a, to: b, label: "pVAL", rgb: BLUE, dash: [6, 3], width: 1.2 },
      );
    }
    if (!s.complete && layers.extraLevels) {
      const a = idxAt(s.start);
      lines.push(
        {
          price: s.poc,
          from: a,
          to: bars.length - 1,
          label: "dPOC",
          rgb: AMBER,
          dash: [2, 3],
          width: 1,
        },
        {
          price: s.vah,
          from: a,
          to: bars.length - 1,
          label: "dVAH",
          rgb: BLUE,
          dash: [2, 3],
          width: 1,
        },
        {
          price: s.val,
          from: a,
          to: bars.length - 1,
          label: "dVAL",
          rgb: BLUE,
          dash: [2, 3],
          width: 1,
        },
      );
    }
    if (s.ibHigh !== null && s.ibLow !== null && layers.extraLevels) {
      const a = idxAt(s.start);
      const b = Math.min(bars.length - 1, idxAt(s.end) - 1);
      lines.push(
        {
          price: s.ibHigh,
          from: a,
          to: b,
          label: "IBH",
          rgb: "149,152,161",
          dash: [1, 3],
          width: 1,
        },
        {
          price: s.ibLow,
          from: a,
          to: b,
          label: "IBL",
          rgb: "149,152,161",
          dash: [1, 3],
          width: 1,
        },
      );
    }
  }
  if (d.composite && layers.extraLevels) {
    lines.push({
      price: d.composite.poc,
      from: 0,
      to: bars.length - 1,
      label: "cPOC",
      rgb: VIOLET,
      dash: [],
      width: 2,
    });
    if (layers.nodes) {
      for (const p of d.composite.hvn)
        lines.push({
          price: p,
          from: 0,
          to: bars.length - 1,
          label: "HVN",
          rgb: VIOLET,
          dash: [1, 4],
          width: 1,
        });
      for (const p of d.composite.lvn)
        lines.push({
          price: p,
          from: 0,
          to: bars.length - 1,
          label: "LVN",
          rgb: "236,108,139",
          dash: [1, 4],
          width: 1,
        });
    }
  }
  if (layers.extraLevels)
    for (const [p, start] of d.nakedPocs)
      lines.push({
        price: p,
        from: idxAt(start + 86_400_000),
        to: bars.length - 1,
        label: "nPOC",
        rgb: AMBER,
        dash: [8, 4],
        width: 1,
      });

  g.save();
  g.font = FONT;
  g.textBaseline = "middle";
  const placed: number[] = [];
  for (const l of lines) {
    if (!Number.isFinite(l.price) || l.to < geo.from || l.from > geo.to) continue;
    const yy = y(l.price);
    if (yy === null || yy < geo.top || yy > geo.bottom) continue;
    const x0 = Math.max(0, x(Math.max(l.from, geo.from)) ?? 0) - geo.barW / 2;
    const x1 =
      l.to >= bars.length - 1 ? plotW : (x(Math.min(l.to, geo.to)) ?? plotW) + geo.barW / 2;
    g.strokeStyle = `rgba(${l.rgb},0.85)`;
    g.lineWidth = l.width;
    g.setLineDash(l.dash);
    g.beginPath();
    g.moveTo(Math.max(0, x0), px(yy));
    g.lineTo(x1, px(yy));
    g.stroke();
    g.setLineDash([]);
    const help = LINE_HELP[l.label as keyof typeof LINE_HELP];
    if (help)
      geo.hits.push({
        x0: Math.max(0, x0),
        x1,
        y0: yy - 4,
        y1: yy + 4,
        text: `${help} (${l.price.toFixed(geo.decimals)})`,
      });
    if (!placed.some((p) => Math.abs(p - yy) < 11)) {
      placed.push(yy);
      const name = layers.plainLabels ? (PLAIN[l.label] ?? l.label) : l.label;
      const text = `${name} ${l.price.toFixed(geo.decimals)}`;
      const tw = g.measureText(text).width + 8;
      const lx = Math.min(x1, plotW) - tw - 96;
      g.fillStyle = "rgba(19,23,34,0.85)";
      g.fillRect(lx, yy - 7, tw, 14);
      g.fillStyle = `rgb(${l.rgb})`;
      g.fillText(text, lx + 4, yy);
    }
  }
  g.restore();
}

/** Options call wall (green) and put wall (red) where the engine saw them, as step lines over
 * the bars; the newest one carries a label at the right edge. */
export function drawWalls(geo: Geo, bars: readonly FpBarOut[], walls: WallLines): void {
  const { g, x, y, plotW } = geo;
  if (!bars.length) return;
  const last = bars.length - 1;
  // Bar index holding time t (the bar whose span contains it, else the nearest).
  const idxAt = (t: number) => {
    let lo = 0;
    let hi = last;
    while (lo < hi) {
      const m = (lo + hi + 1) >> 1;
      if (bars[m].t <= t) lo = m;
      else hi = m - 1;
    }
    return lo;
  };
  const edge = { top: 0, bottom: 0 };
  g.save();
  g.font = FONT;
  g.textBaseline = "middle";
  for (const [segs, rgb, name, help] of [
    [walls.call, UP, "Call wall", LINE_HELP.CALL],
    [walls.put, DOWN, "Put wall", LINE_HELP.PUT],
  ] as const) {
    segs.forEach((s, k) => {
      const a = idxAt(s.from);
      const b = idxAt(s.to);
      if (b < geo.from || a > geo.to || s.to < bars[0].t) return;
      const newest = k === segs.length - 1;
      const yy = y(s.price);
      if (yy === null || yy < geo.top || yy > geo.bottom) {
        // Off screen: the current wall stays visible as a tag on the edge it lies beyond.
        if (newest && b >= last) {
          const close = bars[last].c;
          const above = yy === null ? s.price > close : yy < geo.top;
          const dist = ((s.price - close) / close) * 100;
          const text = `${above ? "▲" : "▼"} ${name} ${s.price.toFixed(geo.decimals)} (${dist >= 0 ? "+" : "−"}${Math.abs(dist).toFixed(1)}%)`;
          const tw = g.measureText(text).width + 10;
          const lx = plotW - tw - 100;
          // Narrow screens: the bar-info box covers the top-left, so start below it.
          const topPad = plotW < 600 ? 60 : 12;
          const ty = above ? geo.top + topPad + edge.top : geo.bottom - 12 - edge.bottom;
          if (above) edge.top += 18;
          else edge.bottom += 18;
          g.fillStyle = `rgba(${rgb},0.9)`;
          g.fillRect(lx, ty - 8, tw, 16);
          g.fillStyle = "#fff";
          g.fillText(text, lx + 5, ty);
          geo.hits.push({
            x0: lx,
            x1: lx + tw,
            y0: ty - 8,
            y1: ty + 8,
            text: `${help} (${s.price.toFixed(geo.decimals)}, outside the visible range: zoom out to see it)`,
          });
        }
        return;
      }
      const x0 = Math.max(0, (x(Math.max(a, geo.from)) ?? 0) - geo.barW / 2);
      const x1 = newest && b >= last ? plotW : (x(Math.min(b, geo.to)) ?? plotW) + geo.barW / 2;
      g.strokeStyle = `rgba(${rgb},0.9)`;
      g.lineWidth = 2;
      g.setLineDash([10, 4]);
      g.beginPath();
      g.moveTo(x0, px(yy));
      g.lineTo(x1, px(yy));
      g.stroke();
      g.setLineDash([]);
      geo.hits.push({
        x0,
        x1,
        y0: yy - 4,
        y1: yy + 4,
        text: `${help} (${s.price.toFixed(geo.decimals)})`,
      });
      if (newest && b >= last) {
        const text = `${name} ${s.price.toFixed(geo.decimals)}`;
        const tw = g.measureText(text).width + 8;
        const lx = Math.min(x1, plotW) - tw - 4;
        g.fillStyle = `rgba(${rgb},0.9)`;
        g.fillRect(lx, yy - 7, tw, 14);
        g.fillStyle = "#fff";
        g.fillText(text, lx + 4, yy);
      }
    });
  }
  g.restore();
}

/** The latest session's volume profile at the right edge (value area brighter, POC amber). */
export function drawProfile(geo: Geo, s: SessionOut | undefined): void {
  if (!s || s.rows.length === 0) return;
  const { g, y, plotW, step } = geo;
  const maxV = Math.max(...s.rows.map((r) => r[1]));
  const W = 90;
  g.save();
  for (const [p, v] of s.rows) {
    const yt = y(p + step);
    const yb = y(p);
    if (yt === null || yb === null || yb < geo.top || yt > geo.bottom) continue;
    const inVA = p >= s.val - 1e-9 && p < s.vah - 1e-9;
    const isPoc = Math.abs(p + step / 2 - s.poc) < step / 2;
    g.fillStyle = isPoc
      ? `rgba(${AMBER},0.8)`
      : inVA
        ? `rgba(${BLUE},0.45)`
        : "rgba(149,152,161,0.28)";
    const len = (W * v) / (maxV || 1);
    g.fillRect(plotW - len, Math.min(yt, yb), len, Math.max(1, Math.abs(yb - yt) - 0.5));
  }
  g.restore();
}

/** Signal markers: a lettered tag under the low (long) or over the high (short). */
export function drawSignals(
  geo: Geo,
  signals: readonly FlowSignalOut[],
  barIndex: Map<number, number>,
  bars: readonly FpBarOut[],
  selected: number | null,
): void {
  const { g, x, y } = geo;
  g.save();
  g.font = `bold ${FONT}`;
  g.textAlign = "center";
  g.textBaseline = "middle";
  const stackCount = new Map<string, number>();
  for (const s of signals) {
    if (s.kind === "stackedImbalance") continue;
    const i = barIndex.get(s.t);
    if (i === undefined || i < geo.from || i > geo.to) continue;
    const cx = x(i);
    const b = bars[i];
    const long = s.direction === "long";
    const key = `${i}${s.direction}`;
    const n = stackCount.get(key) ?? 0;
    stackCount.set(key, n + 1);
    const yy = y(long ? b.l : b.h);
    if (cx === null || yy === null) continue;
    const ty = long ? yy + 12 + n * 15 : yy - 12 - n * 15;
    const rgb = long ? UP : DOWN;
    g.fillStyle = `rgb(${rgb})`;
    g.beginPath();
    g.roundRect(cx - 7, ty - 7, 14, 14, 3);
    g.fill();
    if (selected === s.t) {
      g.strokeStyle = "#fff";
      g.lineWidth = 1.5;
      g.stroke();
    }
    g.fillStyle = "#fff";
    g.fillText(SIGNAL_LETTER[s.kind], cx, ty + 0.5);
    geo.hits.push({
      x0: cx - 8,
      x1: cx + 8,
      y0: ty - 8,
      y1: ty + 8,
      text: `${SIGNAL_HELP[SIGNAL_LETTER[s.kind]] ?? SIGNAL_NAME[s.kind]} ${s.detail}`,
    });
  }
  g.restore();
}

/** Big taker orders as bubbles (area ∝ size). */
export function drawBigTrades(
  geo: Geo,
  d: OrderflowOut,
  bars: readonly FpBarOut[],
  barIndex: Map<number, number>,
): void {
  const { g, x, y } = geo;
  if (!d.bigTrades.length) return;
  const maxQ = Math.max(...d.bigTrades.map((b) => b.qty));
  const starts = bars.map((b) => b.t);
  g.save();
  for (const b of d.bigTrades) {
    let lo = 0;
    let hi = starts.length - 1;
    while (lo < hi) {
      const m = (lo + hi + 1) >> 1;
      if (starts[m] <= b.t) lo = m;
      else hi = m - 1;
    }
    const i = barIndex.get(starts[lo]) ?? lo;
    if (i < geo.from || i > geo.to) continue;
    const cx = x(i);
    const yy = y(b.price);
    if (cx === null || yy === null) continue;
    const r = 3 + 14 * Math.sqrt(b.qty / (maxQ || 1));
    const rgb = b.direction === "long" ? UP : DOWN;
    g.fillStyle = `rgba(${rgb},0.35)`;
    g.strokeStyle = `rgba(${rgb},0.9)`;
    g.lineWidth = 1;
    g.beginPath();
    g.arc(cx, yy, r, 0, Math.PI * 2);
    g.fill();
    g.stroke();
  }
  g.restore();
}

/** Fully confirmed model setups (4/4): entry → stop, outcome tag; the selected one's level. */
export function drawModel(
  geo: Geo,
  confs: readonly ConfirmationOut[],
  barIndex: Map<number, number>,
  selected: ConfirmationOut | null,
): void {
  const { g, x, y, plotW } = geo;
  g.save();
  g.font = `bold ${FONT}`;
  g.textBaseline = "middle";
  for (const c of confs) {
    if (c.score < 4 && c !== selected) continue;
    const i = barIndex.get(c.known);
    if (i === undefined || i < geo.from - 10 || i > geo.to) continue;
    const cx = x(i);
    const ye = c.entry !== null ? y(c.entry) : null;
    const ys = c.stop !== null ? y(c.stop) : null;
    if (cx === null) continue;
    const long = c.direction === "long";
    if (ye !== null && ys !== null) {
      g.strokeStyle = "rgba(255,255,255,0.7)";
      g.lineWidth = 1;
      g.beginPath();
      g.moveTo(cx, ye);
      g.lineTo(cx + geo.barW * 6, ye);
      g.stroke();
      g.strokeStyle = `rgba(${DOWN},0.8)`;
      g.setLineDash([4, 3]);
      g.beginPath();
      g.moveTo(cx, ys);
      g.lineTo(cx + geo.barW * 6, ys);
      g.stroke();
      g.setLineDash([]);
      const tag = `${long ? "▲" : "▼"} 4/4${c.outcome === "win" ? " +1R" : c.outcome === "loss" ? " −1R" : ""}`;
      const tw = g.measureText(tag).width + 8;
      g.fillStyle = c.outcome === "loss" ? `rgba(${DOWN},0.9)` : `rgba(${UP},0.9)`;
      g.fillRect(cx + 4, ye - 8, tw, 16);
      g.fillStyle = "#fff";
      g.fillText(tag, cx + 8, ye);
      geo.hits.push({
        x0: cx + 4,
        x1: cx + 4 + tw,
        y0: ye - 8,
        y1: ye + 8,
        text: `Confirmed setup (4/4) at ${c.levelLabel}: entry ${c.entry}, stop ${c.stop} (dashed red).${c.outcome === "win" ? " Reached +1R first." : c.outcome === "loss" ? " Stop hit first." : ""} An observation, not advice.`,
      });
    }
  }
  if (selected) {
    const yl = y(selected.levelPrice);
    const i = barIndex.get(selected.t);
    if (yl !== null) {
      g.strokeStyle = "rgba(255,255,255,0.9)";
      g.lineWidth = 1.5;
      g.setLineDash([6, 4]);
      g.beginPath();
      g.moveTo(0, px(yl));
      g.lineTo(plotW, px(yl));
      g.stroke();
      g.setLineDash([]);
    }
    if (i !== undefined) {
      const cx = x(i);
      if (cx !== null) {
        g.fillStyle = "rgba(255,255,255,0.06)";
        g.fillRect(cx - geo.barW / 2, geo.top, geo.barW * 4, geo.bottom - geo.top);
      }
    }
  }
  g.restore();
}

/** The cluster-statistics table in its own pane: labels on the left, one column per bar. */
export function drawStats(
  g: CanvasRenderingContext2D,
  stats: readonly Record<StatRow, number>[],
  x: (i: number) => number | null,
  barW: number,
  from: number,
  to: number,
  top: number,
  height: number,
  plotW: number,
): void {
  const rowH = height / STAT_ROWS.length;
  g.save();
  g.font = FONT;
  g.textBaseline = "middle";
  g.textAlign = "center";
  const max: Record<string, number> = {};
  for (const r of STAT_ROWS) {
    let m = 0;
    for (let i = Math.max(0, from); i <= Math.min(stats.length - 1, to); i++)
      m = Math.max(m, Math.abs(stats[i][r]));
    max[r] = m || 1;
  }
  const signed = new Set<StatRow>(["delta", "deltaPct", "maxDelta", "minDelta", "sessionDelta"]);
  for (let i = Math.max(0, from); i <= Math.min(stats.length - 1, to); i++) {
    const cx = x(i);
    if (cx === null) continue;
    STAT_ROWS.forEach((r, k) => {
      const v = stats[i][r];
      const yy = top + k * rowH;
      const a = Math.min(1, Math.abs(v) / max[r]);
      const rgb = signed.has(r) ? (v >= 0 ? UP : DOWN) : BLUE;
      g.fillStyle = `rgba(${rgb},${0.08 + 0.5 * a})`;
      g.fillRect(cx - barW * 0.45, yy + 0.5, barW * 0.9, rowH - 1);
      if (barW >= 36 && rowH >= 10) {
        g.fillStyle = TEXT;
        g.fillText(r === "deltaPct" ? `${v.toFixed(0)}%` : compact(v), cx, yy + rowH / 2);
      }
    });
  }
  g.textAlign = "left";
  STAT_ROWS.forEach((r, k) => {
    const yy = top + k * rowH;
    g.fillStyle = "rgba(19,23,34,0.92)";
    g.fillRect(0, yy, 64, rowH);
    g.fillStyle = "#9598a1";
    g.fillText(STAT_LABEL[r], 6, yy + rowH / 2);
    g.strokeStyle = "rgba(42,46,57,0.8)";
    g.beginPath();
    g.moveTo(0, px(yy));
    g.lineTo(plotW, px(yy));
    g.stroke();
  });
  g.restore();
}

/** Holes in the tick data with nothing to show: a dashed divider and a clear banner, so a jump
 * is never mistaken for price action. */
export function drawGaps(geo: Geo, bars: readonly FpBarOut[], minGapMs: number): void {
  const { g, x } = geo;
  g.save();
  g.textBaseline = "middle";
  for (let i = Math.max(1, geo.from); i <= Math.min(bars.length - 1, geo.to); i++) {
    const gap = bars[i].t - bars[i - 1].end;
    if (gap < minGapMs) continue;
    const a = x(i - 1);
    const b = x(i);
    if (a === null || b === null) continue;
    const xm = (a + b) / 2;
    g.strokeStyle = "rgba(240,163,94,0.9)";
    g.lineWidth = 2;
    g.setLineDash([6, 4]);
    g.beginPath();
    g.moveTo(px(xm), geo.top);
    g.lineTo(px(xm), geo.bottom);
    g.stroke();
    g.setLineDash([]);
    const hm = (ms: number) => new Date(ms).toISOString().slice(11, 16);
    const lines = [
      `⚠ No data ${hm(bars[i - 1].end)}–${hm(bars[i].t)} UTC`,
      "The jump here is missing data, not a move",
    ];
    banner(geo, xm, geo.top + 84, lines, "240,163,94");
    geo.hits.push({
      x0: xm - 6,
      x1: xm + 6,
      y0: geo.top,
      y1: geo.bottom,
      text: "No trades recorded for this span (the engine was not running and Binance's archive publishes a day only the next day). Price did not jump: data is missing.",
    });
  }
  g.restore();
}

/** Bars filled from exchange candles (no ticks yet): a hatched band and a banner. */
export function drawCandleOnly(
  geo: Geo,
  bars: readonly FpBarOut[],
  candleOnly: ReadonlySet<number>,
  source: string,
): void {
  if (!candleOnly.size) return;
  const { g, x } = geo;
  // Contiguous runs of candle-only bars in view.
  const runs: [number, number][] = [];
  for (let i = Math.max(0, geo.from); i <= Math.min(bars.length - 1, geo.to); i++) {
    if (!candleOnly.has(bars[i].t)) continue;
    const last = runs[runs.length - 1];
    if (last && last[1] === i - 1) last[1] = i;
    else runs.push([i, i]);
  }
  g.save();
  for (const [a, b] of runs) {
    const xa = x(a);
    const xb = x(b);
    if (xa === null || xb === null) continue;
    const x0 = Math.max(0, xa - geo.barW / 2);
    const x1 = Math.min(geo.plotW, xb + geo.barW / 2);
    g.fillStyle = "rgba(149,152,161,0.07)";
    g.fillRect(x0, geo.top, x1 - x0, geo.bottom - geo.top);
    g.strokeStyle = "rgba(149,152,161,0.12)";
    g.lineWidth = 1;
    g.beginPath();
    for (let k = x0 - (geo.bottom - geo.top); k < x1; k += 14) {
      g.moveTo(Math.max(x0, k), geo.top + Math.max(0, x0 - k));
      g.lineTo(
        Math.min(x1, k + (geo.bottom - geo.top)),
        geo.top + Math.min(geo.bottom - geo.top, x1 - k),
      );
    }
    g.stroke();
    if (x1 - x0 > 140)
      banner(
        geo,
        (x0 + x1) / 2,
        geo.top + 84,
        ["Candles only · no footprint", `${source}: real ticks are downloading or arrive tomorrow`],
        "149,152,161",
      );
    geo.hits.push({
      x0,
      x1,
      y0: geo.top + 84,
      y1: geo.top + 120,
      text: `These hours have no tick data yet, so they show ${source} 1-minute candles (price${source.startsWith("Binance") ? " and taker delta" : " only"}). No footprint, signals or setups here: the engine analyses ticks only.`,
    });
  }
  g.restore();
}

function banner(geo: Geo, xm: number, top: number, lines: string[], rgb: string): void {
  const { g } = geo;
  g.font = `bold 12px -apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, sans-serif`;
  const w1 = g.measureText(lines[0]).width;
  g.font = FONT;
  const w2 = Math.max(0, ...lines.slice(1).map((l) => g.measureText(l).width));
  const tw = Math.max(w1, w2) + 20;
  const th = 12 + lines.length * 15;
  const lx = Math.max(4, Math.min(geo.plotW - tw - 4, xm - tw / 2));
  g.fillStyle = "rgba(19,23,34,0.94)";
  g.strokeStyle = `rgba(${rgb},0.9)`;
  g.lineWidth = 1;
  g.beginPath();
  g.roundRect(lx, top, tw, th, 6);
  g.fill();
  g.stroke();
  g.textAlign = "left";
  g.textBaseline = "middle";
  lines.forEach((l, k) => {
    g.font =
      k === 0
        ? `bold 12px -apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, sans-serif`
        : FONT;
    g.fillStyle = k === 0 ? `rgb(${rgb})` : TEXT;
    g.fillText(l, lx + 10, top + 13 + k * 15);
  });
}

/** Liquidations per bar and side: ✕ markers at their USD-weighted price, sized by USD.
 * Red = longs force-sold, green = shorts force-bought (the usual crypto colours). */
export function drawLiquidations(geo: Geo, bubbles: readonly LiqBubble[]): void {
  const { g, x, y } = geo;
  if (!bubbles.length) return;
  const maxU = Math.max(...bubbles.map((b) => b.usd));
  g.save();
  for (const b of bubbles) {
    if (b.i < geo.from || b.i > geo.to) continue;
    const cx = x(b.i);
    const yy = y(b.price);
    if (cx === null || yy === null) continue;
    const r = 3 + 9 * Math.sqrt(b.usd / (maxU || 1));
    const rgb = b.side === "long" ? DOWN : UP;
    g.strokeStyle = `rgba(${rgb},0.95)`;
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(cx - r, yy - r);
    g.lineTo(cx + r, yy + r);
    g.moveTo(cx + r, yy - r);
    g.lineTo(cx - r, yy + r);
    g.stroke();
    geo.hits.push({
      x0: cx - r - 2,
      x1: cx + r + 2,
      y0: yy - r - 2,
      y1: yy + r + 2,
      text: `Liquidated ${b.side === "long" ? "longs (forced sells)" : "shorts (forced buys)"}: $${compact(b.usd)} in ${b.n} order${b.n === 1 ? "" : "s"} near ${b.price.toFixed(geo.decimals)}. Forced orders often mark the end of a push.`,
    });
  }
  g.restore();
}
