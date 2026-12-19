/**
 * Strategy Lab specs (M12) on the client: the sentence a spec reads as, parameter value text,
 * grid size and the operands a condition can use. The engine validates and runs every spec
 * (`backend/src/greenmtm/strategy/`); nothing here decides a trade.
 */
import type {
  Compare,
  FeatureTypeOut,
  Group,
  Not,
  ParamDef,
  StrategySpec,
  Trend,
} from "../api/schema";

export type Condition = Compare | Trend | Group | Not;
export type ParamValue = number | string | number[] | null;

const OPS: Record<Compare["op"], string> = {
  gt: ">",
  gte: "≥",
  lt: "<",
  lte: "≤",
  crosses_above: "crosses above",
  crosses_below: "crosses below",
};

export const COMPARE_OPS = Object.keys(OPS) as Compare["op"][];

export function opLabel(op: Compare["op"]): string {
  return OPS[op];
}

function operand(x: number | string): string {
  return typeof x === "number" ? String(x) : x;
}

export function describeCondition(c: Condition): string {
  switch (c.op) {
    case "rising":
    case "falling":
      return `${operand(c.arg)} ${c.op} over ${operand(c.bars ?? 1)} bars`;
    case "all":
    case "any": {
      if (c.of.length === 0) return c.op === "all" ? "(always)" : "(never)";
      const parts = c.of.map(describeCondition);
      return parts.length === 1 ? parts[0] : `(${parts.join(c.op === "all" ? " and " : " or ")})`;
    }
    case "not":
      return `not ${describeCondition(c.cond)}`;
    default:
      return `${operand(c.left)} ${OPS[c.op]} ${operand(c.right)}`;
  }
}

function sidesText(s: StrategySpec["sides"]): string {
  if (s === "long") return "Long only";
  if (s === "short") return "Short only (mirrored)";
  return "Long, and short on the mirrored market";
}

/** The spec as one plain-language paragraph. */
export function describeSpec(spec: StrategySpec): string {
  const e = spec.entry;
  const parts = [`${sidesText(spec.sides)}, on ${spec.timeframe} candles.`];
  let entry = `Enter at the next open when ${describeCondition(e.trigger)}`;
  if (e.confirm) {
    entry += `, then ${describeCondition(e.confirm)} within ${operand(e.window ?? 10)} bars`;
  }
  if (e.cancel) entry += ` (unless ${describeCondition(e.cancel)} first)`;
  parts.push(`${entry}.`);
  const x = spec.exits ?? {};
  const stop = x.stop ?? {};
  const kind = stop.kind ?? "ref";
  const exits: string[] = [];
  if (kind === "ref") exits.push("stop at the entry level");
  else if (kind === "atr") exits.push(`stop ${operand(stop.mult ?? 2)}× ATR away`);
  else if (kind === "trail") exits.push(`trailing stop ${operand(stop.mult ?? 2)}× ATR`);
  else if (kind === "none") exits.push("no stop");
  else exits.push(`stop model ${kind}`);
  if (x.target_r !== undefined && x.target_r !== null) {
    exits.push(`target ${operand(x.target_r)}R`);
  }
  if (x.invalidation ?? true) exits.push("out when a close crosses back through the level");
  if (x.time_bars !== undefined && x.time_bars !== null) {
    exits.push(`out after ${operand(x.time_bars)} bars`);
  }
  if (x.exit_when) exits.push(`out when ${describeCondition(x.exit_when)}`);
  parts.push(`Exits: ${exits.join("; ")}.`);
  return parts.join(" ");
}

/** "9/21, 12/26, none, ref" → [[9, 21], [12, 26], null, "ref"]. */
export function parseValues(text: string): ParamValue[] {
  return text
    .split(",")
    .map((t) => t.trim())
    .filter((t) => t !== "")
    .map((t): ParamValue => {
      if (t.toLowerCase() === "none") return null;
      if (t.includes("/")) {
        const xs = t.split("/").map((p) => Number(p.trim()));
        if (xs.every((v) => Number.isFinite(v))) return xs;
      }
      const n = Number(t);
      return Number.isFinite(n) ? n : t;
    });
}

export function formatValue(v: ParamValue): string {
  if (v === null) return "none";
  if (Array.isArray(v)) return v.join("/");
  return String(v);
}

export function formatValues(values: ParamValue[]): string {
  return values.map(formatValue).join(", ");
}

/** How many values a parameter takes (a range counts its steps). */
export function valueCount(p: ParamDef): number {
  if (p.values && p.values.length > 0) return p.values.length;
  const r = p.range;
  if (!r || r.step <= 0 || r.max < r.min) return 0;
  return Math.floor((r.max - r.min) / r.step + 1e-9) + 1;
}

/** Grid size before constraints and duplicate tests. */
export function gridSize(spec: StrategySpec): number {
  return Object.values(spec.params ?? {}).reduce((n, p) => n * valueCount(p), 1);
}

/** Parameter names a spec refers to as `$name` or `$name[k]`. */
export function paramRefs(spec: StrategySpec): Set<string> {
  const body = JSON.stringify({ ...spec, params: {} });
  const out = new Set<string>();
  for (const m of body.matchAll(/"\$([A-Za-z_][A-Za-z0-9_]*)(?:\[\d+\])?"/g)) out.add(m[1]);
  for (const c of spec.constraints ?? []) {
    for (const m of c.matchAll(/[A-Za-z_][A-Za-z0-9_]*/g)) out.add(m[0]);
  }
  return out;
}

export function unusedParams(spec: StrategySpec): string[] {
  const used = paramRefs(spec);
  return Object.keys(spec.params ?? {}).filter((n) => !used.has(n));
}

/** What a condition may compare: prices, each feature output, `level` (confirm only). */
export function operands(
  spec: StrategySpec,
  types: FeatureTypeOut[],
  prices: string[],
  withLevel = false,
): string[] {
  const out = [...prices];
  for (const [name, f] of Object.entries(spec.features)) {
    const t = types.find((x) => x.type === f.type);
    if (!t || t.outputs.length <= 1) out.push(name);
    else for (const o of t.outputs) out.push(`${name}.${o}`);
  }
  if (withLevel) out.push("level");
  return out;
}

export function newCondition(kind: Condition["op"], a: string, b: string): Condition {
  switch (kind) {
    case "rising":
    case "falling":
      return { op: kind, arg: a, bars: 3 };
    case "all":
    case "any":
      return { op: kind, of: [{ op: "gt", left: a, right: b }] };
    case "not":
      return { op: "not", cond: { op: "gt", left: a, right: b } };
    default:
      return { op: kind, left: a, right: b };
  }
}

/** Free name for a new feature or parameter: `base`, `base2`, ... */
export function freeName(base: string, taken: Iterable<string>): string {
  const t = new Set(taken);
  if (!t.has(base)) return base;
  let k = 2;
  while (t.has(`${base}${k}`)) k += 1;
  return `${base}${k}`;
}

/** A number or a `$param` from what was typed in an argument box. */
export function argValue(text: string): number | string {
  const t = text.trim();
  const n = Number(t);
  return t !== "" && Number.isFinite(n) ? n : t;
}
