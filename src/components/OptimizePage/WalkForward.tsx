import { useState } from "react";
import type { WalkForwardIn, WfCellOut } from "../../api/schema";
import { useOptimizerWalkForward } from "../../custom-hooks/useOptimizer";
import { startWalkForward } from "../../services/OptimizerApi";
import { monthDay } from "../../utils/format";
import { colorOf, fmtMetric, inkOn, scaleFor } from "../../utils/optimizer";
import { defaultCell, wfVerdict } from "../../utils/robustTests";
import { Tile } from "./Experiments";
import LineChart from "./LineChart";
import styles from "./OptimizePage.module.scss";

type Fitness = NonNullable<WalkForwardIn["fitness"]>;

const FITNESS: { key: Fitness; label: string; hint: string }[] = [
  { key: "sharpe", label: "Best Sharpe", hint: "highest in-sample Sharpe" },
  {
    key: "plateau",
    label: "Best plateau",
    hint: "highest median Sharpe of itself and its neighbours",
  },
  { key: "net", label: "Best net return", hint: "highest in-sample return" },
];

const pct = (v: number | null | undefined) => fmtMetric(v, "%");
const tone = (v: number) => (v > 0 ? styles.up : v < 0 ? styles.down : "");
const ymd = (ms: number) => new Date(ms).toISOString().slice(0, 10);

const CellDetail: React.FC<{
  c: WfCellOut;
  capital: number;
  onSelect: (i: number) => void;
}> = ({ c, capital, onSelect }) => (
  <>
    <h3 className={styles.lbl} style={{ marginTop: 16 }}>
      {c.runs} runs · {c.oosPct}% out-of-sample · each run: {c.isDays} days to choose, then{" "}
      {c.oosDays} days to trade
    </h3>
    <div className={styles.tiles}>
      <Tile
        label="Stitched OOS net"
        value={pct(c.netPct)}
        sub={`CAGR ${pct(c.cagrPct)}`}
        tone={tone(c.netPct)}
      />
      <Tile label="OOS max drawdown" value={pct(c.maxDdPct)} tone={styles.down} />
      <Tile label="OOS Sharpe (daily, ann.)" value={c.sharpe.toFixed(2)} />
      <Tile
        label="Walk-forward efficiency"
        value={fmtMetric(c.wfePct, "%", 0)}
        sub="OOS pace ÷ in-sample pace"
      />
      <Tile
        label="Profitable runs"
        value={`${Math.round((c.profitableRunsPct / 100) * c.runs)} / ${c.runs}`}
        sub={`${c.profitableRunsPct.toFixed(0)}%`}
      />
      <Tile label="OOS trades" value={c.trades.toLocaleString()} />
      <Tile
        label="Typical config, same OOS"
        value={pct(c.baseNetPct)}
        sub="median of the qualifying ones"
        tone={tone(c.baseNetPct)}
      />
      <Tile
        label="Verdict"
        value={c.passed ? "✓ pass" : "✗ fail"}
        tone={c.passed ? styles.up : styles.down}
      />
    </div>
    <h3 className={styles.lbl} style={{ marginTop: 16 }}>
      Stitched out-of-sample equity (only data no choice ever saw)
    </h3>
    <LineChart
      times={c.curveTimes}
      values={c.curveEquity}
      label="OOS equity"
      format={(v) => fmtMetric(v, "$")}
      base={capital}
    />
    <h3 className={styles.lbl} style={{ marginTop: 16 }}>
      Runs · the configuration chosen in each (click to open it)
    </h3>
    <div className={styles.xs}>
      <table className={styles.tbl}>
        <thead>
          <tr>
            <th>#</th>
            <th>Chosen on (in-sample)</th>
            <th>Traded on (out-of-sample)</th>
            <th>Configuration</th>
            <th className={styles.r}>IS Sharpe</th>
            <th className={styles.r}>IS net</th>
            <th className={styles.r}>OOS net</th>
            <th className={styles.r}>OOS trades</th>
          </tr>
        </thead>
        <tbody>
          {c.segments.map((s, k) => (
            <tr
              key={s.oosFrom}
              className={s.index !== null && s.index !== undefined ? styles.clickRow : ""}
              onClick={() => {
                if (s.index === null || s.index === undefined) return;
                onSelect(s.index);
                document.getElementById("opt-config")?.scrollIntoView({ behavior: "smooth" });
              }}
            >
              <td className={styles.num}>{k + 1}</td>
              <td className={styles.num} style={{ whiteSpace: "nowrap" }}>
                {ymd(s.isFrom)} → {ymd(s.isTo)}
              </td>
              <td className={styles.num} style={{ whiteSpace: "nowrap" }}>
                {ymd(s.oosFrom)} → {ymd(s.oosTo)}
              </td>
              <td>
                {s.index !== null && s.index !== undefined ? (
                  <>
                    #{s.index} <span className={styles.mute}>{s.label}</span>
                  </>
                ) : (
                  <span className={styles.mute}>none qualified: stayed flat</span>
                )}
              </td>
              <td className={`${styles.r} ${styles.num}`}>{s.isSharpe.toFixed(2)}</td>
              <td className={`${styles.r} ${styles.num} ${tone(s.isNetPct)}`}>{pct(s.isNetPct)}</td>
              <td className={`${styles.r} ${styles.num} ${tone(s.oosNetPct)}`}>
                {pct(s.oosNetPct)}
              </td>
              <td className={`${styles.r} ${styles.num}`}>{s.oosTrades}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </>
);

/**
 * Walk-forward matrix: for several run counts × out-of-sample shares, choose a configuration on
 * each in-sample window and trade it on the window after; stitch those out-of-sample parts.
 */
const WalkForward: React.FC<{
  id: string;
  capital: number;
  onSelect: (i: number) => void;
}> = ({ id, capital, onSelect }) => {
  const st = useOptimizerWalkForward(id);
  const w = st.data;
  const [fitness, setFitness] = useState<Fitness>("plateau");
  const [minTrades, setMinTrades] = useState(20);
  const [err, setErr] = useState<string | null>(null);
  const [pick, setPick] = useState<{ id: string; at: [number, number] } | null>(null);
  const busy = w?.status === "queued" || w?.status === "running";
  const cells = w?.status === "done" ? (w.cells ?? []) : [];
  const at = pick && pick.id === id ? pick.at : defaultCell(cells);
  const cur = at ? (cells[at[0]]?.[at[1]] ?? null) : null;
  const flat = cells.flat().filter((c): c is WfCellOut => c !== null);
  const scale = scaleFor(
    "net_pct",
    "high",
    flat.map((c) => c.netPct),
  );
  const verdict = wfVerdict(w?.passed ?? 0, w?.tested ?? 0);
  const fit = FITNESS.find((f) => f.key === w?.fitness);

  const run = async () => {
    setErr(null);
    try {
      await startWalkForward(id, { fitness, minTrades });
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    }
  };

  return (
    <section className={styles.card} aria-labelledby="opt-wf">
      <div className={styles.cardHead}>
        <h2 id="opt-wf">Walk-forward matrix</h2>
        <p>
          Does <i>choosing</i> a configuration on past data work on the data after it? Each run
          picks the best configuration on its in-sample window and trades it on the next, unseen
          window; the unseen parts are stitched together. The matrix repeats that for different run
          counts and out-of-sample shares.
        </p>
      </div>
      <div className={styles.controls}>
        <label className={styles.field}>
          <span>Choose by</span>
          <select value={fitness} onChange={(e) => setFitness(e.target.value as Fitness)}>
            {FITNESS.map((f) => (
              <option key={f.key} value={f.key}>
                {f.label}
              </option>
            ))}
          </select>
        </label>
        <label className={styles.field}>
          <span>Min in-sample trades</span>
          <input
            type="number"
            min={1}
            max={500}
            value={minTrades}
            onChange={(e) => setMinTrades(Math.max(1, Math.min(500, Number(e.target.value) || 1)))}
          />
        </label>
        <button
          type="button"
          className={`${styles.btn} ${styles.primary}`}
          disabled={busy}
          onClick={() => void run()}
        >
          {busy ? "Running…" : w?.status === "done" ? "Run again" : "Run walk-forward"}
        </button>
        {busy && <span className={styles.hint}>{w?.message || w?.status}</span>}
      </div>
      {err && <p className={styles.err}>{err}</p>}
      {w?.status === "failed" && <p className={styles.err}>{w.error}</p>}
      {w?.status === "none" && (
        <p className={styles.hint}>
          Not run yet. The first run computes every configuration's daily equity once (about a
          minute for a few thousand configurations over several years); later runs reuse it.
        </p>
      )}
      {w?.status === "done" && w.runs && w.oosPcts && (
        <>
          <p className={verdict.verdict === "most" ? styles.up : styles.warn}>
            <b>{verdict.text}</b>
            {fit && <span className={styles.mute}> Chosen by {fit.hint}.</span>}
          </p>
          <div
            className={styles.wf}
            style={{ gridTemplateColumns: `max-content repeat(${w.oosPcts.length}, 1fr)` }}
            role="grid"
            aria-label="Walk-forward matrix: runs by out-of-sample share"
          >
            <div className={styles.hx}>runs ↓ · OOS →</div>
            {w.oosPcts.map((p) => (
              <div key={p} className={styles.hx}>
                {p}%
              </div>
            ))}
            {w.runs.map((n, r) => (
              <div key={n} role="row" style={{ display: "contents" }}>
                <div className={styles.hy} role="rowheader">
                  {n}
                </div>
                {w.oosPcts?.map((p, k) => {
                  const c = cells[r]?.[k] ?? null;
                  if (!c)
                    return (
                      <div key={p} className={styles.wfCell} data-empty="true" role="gridcell">
                        too short
                      </div>
                    );
                  const bg = colorOf(c.netPct, scale);
                  return (
                    <button
                      key={p}
                      type="button"
                      role="gridcell"
                      className={styles.wfCell}
                      style={{ background: bg, color: inkOn(bg) }}
                      data-sel={at !== null && at[0] === r && at[1] === k}
                      aria-label={`${n} runs, ${p}% out-of-sample: ${pct(c.netPct)}, ${c.passed ? "pass" : "fail"}`}
                      onClick={() => setPick({ id, at: [r, k] })}
                    >
                      <b>
                        {c.passed ? "✓" : "✗"} {pct(c.netPct)}
                      </b>
                      <small>
                        WFE {fmtMetric(c.wfePct, "%", 0)} ·{" "}
                        {Math.round((c.profitableRunsPct / 100) * c.runs)}/{c.runs} runs up
                      </small>
                    </button>
                  );
                })}
              </div>
            ))}
          </div>
          <p className={styles.hint}>
            A cell passes (✓) when the stitched out-of-sample return is positive, it kept at least{" "}
            {w.passWfePct}% of the in-sample pace (walk-forward efficiency) and at least{" "}
            {w.passRunsPct}% of its runs made money. Colour: stitched out-of-sample net return.
            Configurations need {w.minTrades} in-sample trades to be chosen.
            {w.finishedAt ? ` Computed ${monthDay(w.finishedAt, true)} UTC.` : ""}
          </p>
          {cur && <CellDetail c={cur} capital={capital} onSelect={onSelect} />}
          <p className={styles.note}>
            Approximation: each configuration's daily equity over the whole window is used, so an
            out-of-sample part includes positions opened just before it started (as if you switched
            to a configuration that was already running). The choice itself only uses data before
            each out-of-sample part. Historical backtest; not a forecast.
          </p>
        </>
      )}
    </section>
  );
};

export default WalkForward;
