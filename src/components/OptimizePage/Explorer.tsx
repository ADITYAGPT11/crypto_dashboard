import { useMemo, useState } from "react";
import type { AxisOut, MetricOut, ResultsOut } from "../../api/schema";
import { colorOf, coordsOf, fmtMetric, scaleFor, slice, type Fix } from "../../utils/optimizer";
import CubeStack from "./CubeStack";
import Explorer3D from "./Explorer3D";
import Heatmap from "./Heatmap";
import styles from "./OptimizePage.module.scss";

type Tab = "cube" | "3d" | "heat" | "rank";
const PREFER = ["angle", "rr", "mult", "ema", "tf", "angle_lb", "atr", "stop"];

function defaultAxes(axes: AxisOut[], n: number): number[] {
  const ids = axes.map((a) => a.id as string);
  const order = [...PREFER.filter((p) => axes[ids.indexOf(p)]?.values.length > 1), ...PREFER];
  const out: number[] = [];
  for (const id of order) {
    const i = ids.indexOf(id);
    if (i >= 0 && !out.includes(i)) out.push(i);
    if (out.length === n) break;
  }
  return out;
}

/** Values only ("9/21 · 1h · 25° · 3 · 2R · 14 · 2x · atr"). */
export function shortConfig(r: ResultsOut, index: number): string {
  const c = coordsOf(
    index,
    r.axes.map((a) => a.values.length),
  );
  return r.axes.map((a, k) => a.values[c[k]]).join(" · ");
}

export function describeConfig(r: ResultsOut, index: number): string {
  const c = coordsOf(
    index,
    r.axes.map((a) => a.values.length),
  );
  return r.axes.map((a, k) => `${a.label} ${a.values[c[k]]}`).join(" · ");
}

interface Props {
  results: ResultsOut;
  metric: MetricOut;
  onMetric: (key: string) => void;
  selected: number | null;
  onSelect: (index: number) => void;
}

const Explorer: React.FC<Props> = ({ results, metric, onMetric, selected, onSelect }) => {
  const r = results;
  const shape = useMemo(() => r.axes.map((a) => a.values.length), [r.axes]);
  const [tab, setTab] = useState<Tab>("cube");
  const [xyz, setXyz] = useState<number[]>(() => defaultAxes(r.axes, 3));
  const [xy, setXy] = useState<number[]>(() => defaultAxes(r.axes, 2));
  // Until the layers are touched, they fix every hidden axis at the selected configuration.
  const [fixState, setFix] = useState<Fix[] | null>(null);
  const fix = useMemo<Fix[]>(
    () => fixState ?? (selected !== null ? coordsOf(selected, shape) : shape.map(() => "best")),
    [fixState, selected, shape],
  );

  const values = useMemo(() => r.columns[metric.key] ?? [], [r.columns, metric.key]);
  const drawn = tab === "3d" ? xyz : xy;
  const cells = useMemo(
    () => slice(values, shape, drawn, fix, metric.better),
    [values, shape, drawn, fix, metric.better],
  );
  const scale = useMemo(
    () =>
      scaleFor(
        metric.key,
        metric.better,
        values.filter((v): v is number => v !== null),
      ),
    [metric.key, metric.better, values],
  );
  const selCoords = selected !== null ? coordsOf(selected, shape) : null;
  const describe = (i: number) => describeConfig(r, i);

  const axisSelect = (k: number, list: number[], setList: (x: number[]) => void, label: string) => (
    <label className={styles.field} key={label}>
      {label}
      <select
        value={list[k]}
        onChange={(e) => {
          const v = Number(e.target.value);
          const next = [...list];
          const clash = next.indexOf(v);
          if (clash >= 0) next[clash] = next[k]; // swap
          next[k] = v;
          setList(next);
        }}
      >
        {r.axes.map((a, i) => (
          <option key={a.id} value={i}>
            {a.label} ({a.values.length})
          </option>
        ))}
      </select>
    </label>
  );

  const ramp = [0, 0.25, 0.5, 0.75, 1]
    .map((t) => colorOf(scale.min + t * (scale.max - scale.min), scale))
    .join(", ");

  return (
    <section className={styles.card} aria-labelledby="opt-explore">
      <div className={styles.cardHead}>
        <h2 id="opt-explore">Parameter explorer</h2>
        <div className={styles.tabs} role="tablist" style={{ marginLeft: "auto" }}>
          {(
            [
              ["cube", "Cube · every config"],
              ["3d", "3D explorer"],
              ["heat", "Heatmap"],
              ["rank", "Rankings"],
            ] as [Tab, string][]
          ).map(([t, l]) => (
            <button
              key={t}
              type="button"
              role="tab"
              aria-selected={tab === t}
              onClick={() => setTab(t)}
            >
              {l}
            </button>
          ))}
        </div>
        <p>
          Each cell is one tested configuration. Look for broad regions of good colour, not single
          bright cells.
        </p>
      </div>

      <div className={styles.controls}>
        <label className={styles.field}>
          Colour = metric
          <select value={metric.key} onChange={(e) => onMetric(e.target.value)}>
            {r.metrics.map((m) => (
              <option key={m.key} value={m.key}>
                {m.label}
                {m.unit && m.unit !== "%" ? ` (${m.unit})` : ""}
                {m.better === "low" ? " · lower is better" : ""}
              </option>
            ))}
          </select>
        </label>
        {tab === "3d" && ["X", "Y", "Z"].map((l, k) => axisSelect(k, xyz, setXyz, `${l} axis`))}
        {tab === "heat" && ["X", "Y"].map((l, k) => axisSelect(k, xy, setXy, `${l} axis`))}
        {(tab === "3d" || tab === "heat") && selected !== null && (
          <button
            type="button"
            className={styles.btn}
            onClick={() => setFix(coordsOf(selected, shape))}
          >
            Layers ← selected
          </button>
        )}
      </div>

      {(tab === "3d" || tab === "heat") && (
        <div className={styles.layers} aria-label="Layers: the axes not drawn">
          {r.axes.map((a, k) =>
            drawn.includes(k) ? null : (
              <label key={a.id} className={styles.field}>
                {a.label}
                <select
                  value={String(fix[k])}
                  onChange={(e) => {
                    const v = e.target.value;
                    const next = [...fix];
                    next[k] = v === "best" || v === "median" ? v : Number(v);
                    setFix(next);
                  }}
                >
                  {a.values.map((v, i) => (
                    <option key={v} value={i}>
                      {v}
                    </option>
                  ))}
                  <option value="best">best of all</option>
                  <option value="median">median of all</option>
                </select>
              </label>
            ),
          )}
        </div>
      )}

      {tab === "cube" && (
        <CubeStack
          results={r}
          metric={metric}
          scale={scale}
          values={values}
          selected={selected}
          onSelect={onSelect}
          describe={describe}
        />
      )}
      {tab === "3d" && (
        <Explorer3D
          cells={cells}
          axes={[r.axes[xyz[0]], r.axes[xyz[1]], r.axes[xyz[2]]]}
          metric={metric}
          scale={scale}
          selectedAt={selCoords ? [selCoords[xyz[0]], selCoords[xyz[1]], selCoords[xyz[2]]] : null}
          onSelect={onSelect}
          describe={describe}
        />
      )}
      {tab === "heat" && (
        <Heatmap
          cells={cells}
          xAxis={r.axes[xy[0]]}
          yAxis={r.axes[xy[1]]}
          metric={metric}
          scale={scale}
          selectedAt={selCoords ? [selCoords[xy[0]], selCoords[xy[1]]] : null}
          onSelect={onSelect}
          describe={describe}
        />
      )}
      {tab !== "rank" && (
        <div className={styles.legend}>
          <span>{fmtMetric(metric.better === "high" ? scale.min : scale.max, metric.unit)}</span>
          <span
            className={styles.ramp}
            style={{
              background: `linear-gradient(90deg, ${metric.better === "high" ? ramp : ramp.split(", ").reverse().join(", ")})`,
            }}
          />
          <span>{fmtMetric(metric.better === "high" ? scale.max : scale.min, metric.unit)}</span>
          <span className={styles.hint}>
            {metric.label}
            {metric.better === "low" ? " (lower is better: shown bright)" : ""} · colour range
            clipped at the 2nd–98th percentile
            {tab === "cube"
              ? " · every configuration shown, none fixed"
              : ` · hidden axes: ${fix.some((f) => f === "best") ? "“best of all” is the most optimistic view" : "fixed"}`}
          </span>
        </div>
      )}
      {tab === "rank" && <Rankings results={r} selected={selected} onSelect={onSelect} />}
    </section>
  );
};

const RANK_COLS: [string, string, string][] = [
  ["net_pct", "Net", "%"],
  ["max_dd_pct", "Max DD", "%"],
  ["pf", "PF", ""],
  ["win_rate", "Win", "%"],
  ["trades", "Trades", ""],
  ["oos_net_pct", "OOS net", "%"],
  ["nb_profitable_pct", "Prof. nbrs", "%"],
  ["robust", "Robust", ""],
  ["dsr", "DSR", "%"],
];

export const Rankings: React.FC<{
  results: ResultsOut;
  selected: number | null;
  onSelect: (i: number) => void;
}> = ({ results: r, selected, onSelect }) => {
  const table = (title: string, idx: number[], note: string) => (
    <div>
      <h3 className={styles.lbl}>{title}</h3>
      <p className={styles.hint}>{note}</p>
      <div className={styles.xs}>
        <table className={styles.tbl}>
          <thead>
            <tr>
              <th>#</th>
              <th>Configuration</th>
              {RANK_COLS.map(([k, l]) => (
                <th key={k} className={styles.r}>
                  {l}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {idx.map((i, n) => (
              <tr
                key={i}
                className={styles.clickRow}
                aria-selected={i === selected}
                onClick={() => onSelect(i)}
              >
                <td className={styles.num}>{n + 1}</td>
                <td className={styles.num}>{shortConfig(r, i)}</td>
                {RANK_COLS.map(([k, , u]) => {
                  const v = r.columns[k]?.[i] ?? null;
                  const tone =
                    k.includes("net") && v !== null
                      ? v > 0
                        ? styles.up
                        : v < 0
                          ? styles.down
                          : ""
                      : "";
                  return (
                    <td key={k} className={`${styles.r} ${styles.num} ${tone}`}>
                      {k === "win_rate" && v !== null
                        ? `${v.toFixed(0)}% (${(r.columns.wr_low?.[i] ?? 0).toFixed(0)}–${(r.columns.wr_high?.[i] ?? 0).toFixed(0)})`
                        : fmtMetric(v, u, k === "pf" ? 2 : k === "trades" ? 0 : 1)}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {table(
        "Most robust",
        r.robust,
        "Ranked by the robustness score: profitable neighbours, out-of-sample, stability, regimes, sample. A ranking aid, not a probability.",
      )}
      {table(
        `Best net profit (${r.minTrades}+ trades)`,
        r.best,
        `The single best cells: the most likely to be overfit. Deflated Sharpe (DSR) = chance the Sharpe beats the best of ${r.distinct.toLocaleString()} trials by luck (≈ ${r.luckSharpe.toFixed(2)}); counting every test as independent makes it strict.`,
      )}
    </div>
  );
};

export default Explorer;
