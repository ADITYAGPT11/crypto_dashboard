import { describe, expect, it } from "vite-plus/test";
import type { FeatureTypeOut, StrategySpec } from "../../api/schema";
import {
  argValue,
  describeCondition,
  describeSpec,
  formatValues,
  freeName,
  gridSize,
  operands,
  paramRefs,
  parseValues,
  unusedParams,
  valueCount,
} from "../strategySpec";

const SPEC: StrategySpec = {
  id: "t",
  name: "Breakout",
  timeframe: "1h",
  sides: "both",
  params: { len: { values: [20, 55] }, mult: { range: { min: 1, max: 3, step: 0.5 } } },
  features: {
    dc: { type: "donchian", args: { length: "$len" } },
    atr: { type: "atr", args: { length: 14 } },
  },
  entry: { trigger: { op: "crosses_above", left: "close", right: "dc.upper" }, level: "dc.upper" },
  exits: { stop: { kind: "atr", mult: "$mult" }, target_r: 2, time_bars: 30 },
};

const TYPES: FeatureTypeOut[] = [
  {
    type: "donchian",
    label: "Donchian",
    args: [],
    outputs: ["upper", "lower", "mid"],
    price: true,
  },
  { type: "atr", label: "ATR", args: [], outputs: ["value"], price: false },
];

describe("strategySpec", () => {
  it("reads a spec as one sentence", () => {
    const s = describeSpec(SPEC);
    expect(s).toContain("on 1h candles");
    expect(s).toContain("close crosses above dc.upper");
    expect(s).toContain("stop $mult× ATR away");
    expect(s).toContain("target 2R");
    expect(s).toContain("out after 30 bars");
  });

  it("describes nested conditions", () => {
    expect(
      describeCondition({
        op: "all",
        of: [
          { op: "gt", left: "close", right: "ema" },
          { op: "not", cond: { op: "rising", arg: "rsi", bars: 3 } },
        ],
      }),
    ).toBe("(close > ema and not rsi rising over 3 bars)");
    expect(describeCondition({ op: "any", of: [] })).toBe("(never)");
  });

  it("parses and formats parameter values", () => {
    const v = parseValues("9/21, 12 / 26, none, ref, 1.5");
    expect(v).toEqual([[9, 21], [12, 26], null, "ref", 1.5]);
    expect(formatValues(v)).toBe("9/21, 12/26, none, ref, 1.5");
    expect(parseValues(" , ")).toEqual([]);
  });

  it("counts the grid, ranges included", () => {
    expect(valueCount({ range: { min: 1, max: 3, step: 0.5 } })).toBe(5);
    expect(valueCount({ range: { min: 3, max: 1, step: 1 } })).toBe(0);
    expect(gridSize(SPEC)).toBe(10);
  });

  it("finds used and unused parameters", () => {
    expect(paramRefs(SPEC)).toEqual(new Set(["len", "mult"]));
    const extra = { ...SPEC, params: { ...SPEC.params, x: { values: [1] } } };
    expect(unusedParams(extra)).toEqual(["x"]);
    expect(unusedParams({ ...extra, constraints: ["x < len"] })).toEqual([]);
  });

  it("lists feature outputs as operands", () => {
    expect(operands(SPEC, TYPES, ["close"], true)).toEqual([
      "close",
      "dc.upper",
      "dc.lower",
      "dc.mid",
      "atr",
      "level",
    ]);
  });

  it("names and argument helpers", () => {
    expect(freeName("ema", ["ema", "ema2"])).toBe("ema3");
    expect(freeName("rsi", [])).toBe("rsi");
    expect(argValue(" 14 ")).toBe(14);
    expect(argValue("$len")).toBe("$len");
    expect(argValue("")).toBe("");
  });
});
