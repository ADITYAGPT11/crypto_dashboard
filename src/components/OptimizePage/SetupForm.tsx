import { useEffect, useMemo, useState } from "react";
import type { AccountIn, SpecIn, SpecOut } from "../../api/schema";
import { countSpec, createExperiment } from "../../services/OptimizerApi";
import {
  countCombinations,
  parseNumbers,
  parsePairs,
  parseTargets,
  type Parsed,
} from "../../utils/optimizer";
import styles from "./OptimizePage.module.scss";

const STOPS = [
  { id: "ref", label: "Ref level" },
  { id: "atr", label: "ATR stop" },
  { id: "trail", label: "ATR trail" },
] as const;
type StopId = (typeof STOPS)[number]["id"];
type Tf = SpecIn["tf"][number];

interface Form {
  name: string;
  ema: string;
  tf: Tf[];
  angle: string;
  angleLb: string;
  rr: string;
  atr: string;
  mult: string;
  stop: StopId[];
  window: string;
  symbols: string[];
  days: string;
  isPct: string;
  account: Required<AccountIn>;
}

function fromSpec(s: SpecOut): Form {
  return {
    name: "",
    ema: s.ema.map((p) => `${p[0]}/${p[1]}`).join(", "),
    tf: s.tf as Tf[],
    angle: s.angle.join(", "),
    angleLb: s.angleLb.join(", "),
    rr: s.rr.map((r) => (r === null ? "none" : String(r))).join(", "),
    atr: s.atr.join(", "),
    mult: s.mult.join(", "),
    stop: s.stop as StopId[],
    window: String(s.window),
    symbols: s.symbols,
    days: String(Math.round((s.until - s.since) / 86_400_000)),
    isPct: String(Math.round(s.isFraction * 100)),
    account: { ...s.account },
  };
}

interface Props {
  defaults: SpecOut;
  /** A spec to copy into the form (the selected experiment's). */
  copyFrom: SpecOut | null;
  universe: string[];
  timeframes: string[];
  maxCombinations: number;
  onCreated: (id: string) => void;
}

const SetupForm: React.FC<Props> = ({
  defaults,
  copyFrom,
  universe,
  timeframes,
  maxCombinations,
  onCreated,
}) => {
  const [f, setF] = useState<Form>(() => fromSpec(defaults));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [count, setCount] = useState<{ key: string; distinct: number } | null>(null);

  const parsed = useMemo(() => {
    const ema = parsePairs(f.ema);
    const angle = parseNumbers(f.angle);
    const angleLb = parseNumbers(f.angleLb, { int: true });
    const rr = parseTargets(f.rr);
    const atr = parseNumbers(f.atr, { int: true });
    const mult = parseNumbers(f.mult);
    return { ema, angle, angleLb, rr, atr, mult };
  }, [f.ema, f.angle, f.angleLb, f.rr, f.atr, f.mult]);

  const sizes = [
    parsed.ema.ok ? parsed.ema.values.length : 0,
    f.tf.length,
    parsed.angle.ok ? parsed.angle.values.length : 0,
    parsed.angleLb.ok ? parsed.angleLb.values.length : 0,
    parsed.rr.ok ? parsed.rr.values.length : 0,
    parsed.atr.ok ? parsed.atr.values.length : 0,
    parsed.mult.ok ? parsed.mult.values.length : 0,
    f.stop.length,
  ];
  const total = countCombinations(sizes);
  const valid =
    Object.values(parsed).every((p) => p.ok) &&
    total > 0 &&
    f.symbols.length > 0 &&
    total <= maxCombinations;

  const spec: SpecIn | null = useMemo(() => {
    if (!Object.values(parsed).every((p) => p.ok)) return null;
    const v = <T,>(p: Parsed<T>): T[] => (p.ok ? p.values : []);
    return {
      name: f.name,
      ema: v(parsed.ema),
      tf: f.tf,
      angle: v(parsed.angle),
      angleLb: v(parsed.angleLb),
      rr: v(parsed.rr),
      atr: v(parsed.atr),
      mult: v(parsed.mult),
      stop: f.stop,
      window: Number(f.window) || 10,
      account: f.account,
      symbols: f.symbols,
      days: Number(f.days) || 365,
      isFraction: (Number(f.isPct) || 70) / 100,
    };
  }, [parsed, f]);

  // The engine's own count (distinct tests, validation) a moment after the form settles.
  const specKey = spec ? JSON.stringify(spec) : "";
  const distinct = count && count.key === specKey ? count.distinct : null;
  useEffect(() => {
    if (!spec || !valid) return;
    const t = setTimeout(() => {
      countSpec(spec).then(
        (c) => {
          setCount({ key: JSON.stringify(spec), distinct: c.distinct });
          setError(null);
        },
        (e: unknown) => setError(e instanceof Error ? e.message : String(e)),
      );
    }, 400);
    return () => clearTimeout(t);
  }, [spec, valid]);

  const set = <K extends keyof Form>(k: K, v: Form[K]) => setF((p) => ({ ...p, [k]: v }));
  const setAcc = <K extends keyof Form["account"]>(k: K, v: Form["account"][K]) =>
    setF((p) => ({ ...p, account: { ...p.account, [k]: v } }));
  const toggle = <T,>(xs: T[], x: T): T[] =>
    xs.includes(x) ? xs.filter((y) => y !== x) : [...xs, x];

  const run = async () => {
    if (!spec) return;
    setBusy(true);
    setError(null);
    try {
      const e = await createExperiment(spec);
      onCreated(e.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const text = (
    label: string,
    key: "ema" | "angle" | "angleLb" | "rr" | "atr" | "mult",
    hint: string,
    p: Parsed<unknown>,
  ) => (
    <label className={`${styles.field} ${p.ok ? "" : styles.bad}`}>
      {label}
      <input
        value={f[key]}
        onChange={(e) => set(key, e.target.value)}
        placeholder={hint}
        spellCheck={false}
      />
      {!p.ok && <span className={styles.err}>{p.error}</span>}
    </label>
  );
  const num = (label: string, key: keyof Form["account"], step = "any") => (
    <label className={styles.field}>
      {label}
      <input
        type="number"
        step={step}
        value={String(f.account[key])}
        onChange={(e) => setAcc(key, Number(e.target.value) as never)}
      />
    </label>
  );

  return (
    <section className={styles.card} aria-labelledby="opt-setup">
      <div className={styles.cardHead}>
        <h2 id="opt-setup">New experiment</h2>
        {copyFrom && (
          <button type="button" className={styles.btn} onClick={() => setF(fromSpec(copyFrom))}>
            Copy selected
          </button>
        )}
        <p>Lists like “15, 25” or ranges “15:45:10” (start:stop:step).</p>
      </div>
      <div className={styles.form}>
        <div className={styles.dim}>
          <div className={styles.dimHead}>
            <span className={styles.lbl}>1 · EMA pairs</span>
            <span className={styles.hint}>{sizes[0]}</span>
          </div>
          {text("Fast/slow", "ema", "9/21, 20/50", parsed.ema)}
        </div>
        <div className={styles.dim}>
          <div className={styles.dimHead}>
            <span className={styles.lbl}>2 · Timeframes</span>
            <span className={styles.hint}>{sizes[1]}</span>
          </div>
          <div className={styles.chips}>
            {timeframes.map((t) => (
              <button
                key={t}
                type="button"
                className={styles.chip}
                aria-pressed={f.tf.includes(t as Tf)}
                onClick={() => set("tf", toggle(f.tf, t as Tf))}
              >
                {t}
              </button>
            ))}
          </div>
        </div>
        <div className={styles.dim}>
          <div className={styles.dimHead}>
            <span className={styles.lbl}>3 · EMA angle</span>
            <span className={styles.hint}>
              {sizes[2]} × {sizes[3]}
            </span>
          </div>
          <div className={styles.row2}>
            {text("Threshold °", "angle", "15, 25, 35", parsed.angle)}
            {text("Lookback candles", "angleLb", "3, 5", parsed.angleLb)}
          </div>
          <label className={styles.field}>
            Confirm within (candles after the cross)
            <input
              type="number"
              min={1}
              max={50}
              value={f.window}
              onChange={(e) => set("window", e.target.value)}
            />
          </label>
        </div>
        <div className={styles.dim}>
          <div className={styles.dimHead}>
            <span className={styles.lbl}>4 · Risk / reward</span>
            <span className={styles.hint}>{sizes[4]}</span>
          </div>
          {text("Targets in R (“none” = no target)", "rr", "1.5, 2, 3, none", parsed.rr)}
        </div>
        <div className={styles.dim}>
          <div className={styles.dimHead}>
            <span className={styles.lbl}>5 · ATR</span>
            <span className={styles.hint}>
              {sizes[5]} × {sizes[6]} × {sizes[7]}
            </span>
          </div>
          <div className={styles.row2}>
            {text("Period", "atr", "14", parsed.atr)}
            {text("Multiplier", "mult", "1.5, 2, 3", parsed.mult)}
          </div>
          <div className={styles.chips} role="group" aria-label="Stop model">
            {STOPS.map((s) => (
              <button
                key={s.id}
                type="button"
                className={styles.chip}
                aria-pressed={f.stop.includes(s.id)}
                onClick={() => set("stop", toggle(f.stop, s.id))}
              >
                {s.label}
              </button>
            ))}
          </div>
          <span className={styles.hint}>
            Every model also exits on a close beyond the reference level (the baseline).
          </span>
        </div>

        <details className={styles.details}>
          <summary>
            Account &amp; risk · ${f.account.capital.toLocaleString()} · {f.account.sizing} sizing
          </summary>
          <div className={styles.form}>
            <div className={styles.row2}>
              {num("Capital $", "capital")}
              <label className={styles.field}>
                Sizing
                <select
                  value={f.account.sizing}
                  onChange={(e) => setAcc("sizing", e.target.value as "risk")}
                >
                  <option value="risk">Risk % per trade</option>
                  <option value="fraction">% of equity</option>
                  <option value="notional">Fixed $</option>
                </select>
              </label>
            </div>
            <div className={styles.row3}>
              {num("Risk %", "riskPct")}
              {num("Equity %", "fractionPct")}
              {num("Fixed $", "notional")}
            </div>
            <div className={styles.row3}>
              {num("Max positions", "maxPositions", "1")}
              {num("Max exposure %", "maxExposurePct")}
              {num("Max open risk %", "maxOpenRiskPct")}
            </div>
            <div className={styles.row3}>
              {num("Leverage ×", "leverage")}
              {num("Fee % / side", "feePct")}
              {num("Slippage % / side", "slippagePct")}
            </div>
            <div className={styles.row2}>
              {num("Min order $", "minNotional")}
              <div className={styles.form} style={{ gap: 4, justifyContent: "flex-end" }}>
                <label className={styles.check}>
                  <input
                    type="checkbox"
                    checked={f.account.compounding}
                    onChange={(e) => setAcc("compounding", e.target.checked)}
                  />
                  Compounding
                </label>
                <label className={styles.check}>
                  <input
                    type="checkbox"
                    checked={f.account.funding}
                    onChange={(e) => setAcc("funding", e.target.checked)}
                  />
                  Historical funding
                </label>
              </div>
            </div>
            <span className={styles.hint}>One position per coin; every coin trades at once.</span>
          </div>
        </details>

        <details className={styles.details}>
          <summary>
            Data · {f.symbols.length} coins · {f.days} days · {f.isPct}% in-sample
          </summary>
          <div className={styles.form}>
            <div className={styles.chips}>
              {universe.map((s) => (
                <button
                  key={s}
                  type="button"
                  className={styles.chip}
                  aria-pressed={f.symbols.includes(s)}
                  onClick={() => set("symbols", toggle(f.symbols, s))}
                >
                  {s.replace("-USDT", "")}
                </button>
              ))}
            </div>
            <div className={styles.row2}>
              <label className={styles.field}>
                Days (to yesterday 00:00 UTC; cut to the first candle)
                <input
                  type="number"
                  min={30}
                  max={3700}
                  value={f.days}
                  onChange={(e) => set("days", e.target.value)}
                />
              </label>
              <label className={styles.field}>
                In-sample %
                <input
                  type="number"
                  min={30}
                  max={90}
                  value={f.isPct}
                  onChange={(e) => set("isPct", e.target.value)}
                />
              </label>
            </div>
            <span className={styles.hint}>
              Binance USDⓈ-M perpetual candles and funding (public archive).
            </span>
          </div>
        </details>

        <label className={styles.field}>
          Name (optional)
          <input
            value={f.name}
            onChange={(e) => set("name", e.target.value)}
            placeholder="EMA cross · …"
          />
        </label>

        <div className={styles.total} aria-live="polite">
          <span className={styles.mute}>
            Combinations
            <br />
            <small>
              {sizes.join(" × ")}
              {distinct !== null && distinct < total
                ? ` · ${distinct.toLocaleString()} distinct tests`
                : ""}
            </small>
          </span>
          <b className={total > maxCombinations ? styles.down : undefined}>
            {total.toLocaleString()}
          </b>
        </div>
        {total > maxCombinations && (
          <span className={styles.err}>
            The limit is {maxCombinations.toLocaleString()}: narrow a range.
          </span>
        )}
        {error && <span className={styles.err}>{error}</span>}
        <button
          type="button"
          className={styles.primary}
          disabled={!valid || busy}
          onClick={() => void run()}
        >
          {busy ? "Starting…" : `Run ${total.toLocaleString()} backtests`}
        </button>
      </div>
    </section>
  );
};

export default SetupForm;
