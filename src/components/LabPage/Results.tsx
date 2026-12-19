import { useState } from "react";
import type { LabParamOut, LabResultsOut } from "../../api/schema";
import { useLabSlice } from "../../custom-hooks/useLab";
import type { LabSort } from "../../services/LabApi";
import styles from "./LabPage.module.scss";

const SORTS: { key: LabSort; label: string }[] = [
  { key: "sharpe", label: "Sharpe" },
  { key: "plateau", label: "Plateau" },
  { key: "net_pct", label: "Net %" },
  { key: "pf", label: "PF" },
  { key: "oos_net_pct", label: "OOS %" },
  { key: "max_dd_pct", label: "Max DD" },
];

const METRICS = [
  { key: "sharpe", label: "Sharpe", digits: 2 },
  { key: "net_pct", label: "Net %", digits: 0 },
  { key: "oos_net_pct", label: "OOS net %", digits: 0 },
  { key: "max_dd_pct", label: "Max DD %", digits: 0 },
  { key: "pf", label: "Profit factor", digits: 2 },
];

const f = (v: number | null | undefined, d = 2) =>
  v === null || v === undefined || !Number.isFinite(v)
    ? "–"
    : v.toFixed(d).replace(/^-(0(\.0+)?)$/, "$1");
const tone = (v: number) => (v > 0 ? styles.up : v < 0 ? styles.down : "");

export const Ranked: React.FC<{
  r: LabResultsOut;
  sort: LabSort;
  onSort: (s: LabSort) => void;
  selected: number | null;
  onSelect: (i: number) => void;
}> = ({ r, sort, onSort, selected, onSelect }) => (
  <section className={styles.card} aria-labelledby="lab-ranked">
    <div className={styles.cardHead}>
      <h2 id="lab-ranked">Ranked tests</h2>
      <span className={styles.hint}>
        {r.tests.toLocaleString()} distinct · top {r.rows.length}
      </span>
      <span className={styles.spacer} />
      <div className={styles.seg} role="group" aria-label="sort by">
        {SORTS.map((s) => (
          <button
            key={s.key}
            type="button"
            aria-pressed={sort === s.key}
            onClick={() => onSort(s.key)}
          >
            {s.label}
          </button>
        ))}
      </div>
    </div>
    <div className={`${styles.xs} ${styles.tall}`}>
      <table className={styles.tbl}>
        <thead>
          <tr>
            {r.params.map((p) => (
              <th key={p.name}>{p.label}</th>
            ))}
            <th className={styles.r}>Sharpe</th>
            <th className={styles.r}>Plateau</th>
            <th className={styles.r}>Net %</th>
            <th className={styles.r}>OOS %</th>
            <th className={styles.r}>Max DD</th>
            <th className={styles.r}>PF</th>
            <th className={styles.r}>Trades</th>
          </tr>
        </thead>
        <tbody>
          {r.rows.map((row) => (
            <tr
              key={row.index}
              className={styles.click}
              aria-selected={row.index === selected}
              onClick={() => onSelect(row.index)}
            >
              {row.values.map((v, k) => (
                <td key={k} className={styles.num}>
                  {v}
                </td>
              ))}
              <td className={`${styles.num} ${styles.r}`}>{f(row.sharpe)}</td>
              <td className={`${styles.num} ${styles.r}`}>{f(row.plateau)}</td>
              <td className={`${styles.num} ${styles.r} ${tone(row.netPct)}`}>
                {f(row.netPct, 0)}
              </td>
              <td className={`${styles.num} ${styles.r} ${tone(row.oosNetPct)}`}>
                {f(row.oosNetPct, 0)}
              </td>
              <td className={`${styles.num} ${styles.r}`}>{f(row.maxDdPct, 0)}</td>
              <td className={`${styles.num} ${styles.r}`}>{f(row.pf)}</td>
              <td className={`${styles.num} ${styles.r}`}>{row.trades}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </section>
);

function color(v: number, lo: number, hi: number): string {
  const m = Math.max(Math.abs(lo), Math.abs(hi)) || 1;
  const t = Math.min(1, Math.abs(v) / m);
  const c = v >= 0 ? "var(--t-up)" : "var(--t-down)";
  return `color-mix(in srgb, ${c} ${Math.round(12 + t * 70)}%, var(--t-well))`;
}

/** One metric over two parameters; every other parameter reduced (median by default). */
export const Slice: React.FC<{
  id: string;
  params: LabParamOut[];
  onSelect: (i: number) => void;
}> = ({ id, params, onSelect }) => {
  const multi = params.filter((p) => p.values.length > 1);
  const [x, setX] = useState<string | null>(null);
  const [y, setY] = useState<string | null>(null);
  const [metric, setMetric] = useState("sharpe");
  const [agg, setAgg] = useState("median");
  const px = x ?? multi[0]?.name ?? null;
  const py = y ?? multi.find((p) => p.name !== px)?.name ?? null;
  const s = useLabSlice(id, px, py, metric, agg);
  const d = s.data;
  const m = METRICS.find((k) => k.key === metric) ?? METRICS[0];
  if (multi.length < 2) return null;
  const vals = d ? d.cells.flat().filter((v): v is number => v !== null) : [];
  const lo = Math.min(0, ...vals);
  const hi = Math.max(0, ...vals);
  const pick = (name: string, other: string | null, set: (v: string) => void) => (
    <select className={styles.select} value={name} onChange={(e) => set(e.target.value)}>
      {multi
        .filter((p) => p.name !== other)
        .map((p) => (
          <option key={p.name} value={p.name}>
            {p.label}
          </option>
        ))}
    </select>
  );
  return (
    <section className={styles.card} aria-labelledby="lab-slice">
      <div className={styles.cardHead}>
        <h2 id="lab-slice">Parameter map</h2>
        <span className={styles.hint}>look for broad warm regions, not one hot cell</span>
        <span className={styles.spacer} />
        {px && pick(px, py, setX)}
        <span className={styles.mute}>×</span>
        {py && pick(py, px, setY)}
        <select
          className={styles.select}
          value={metric}
          onChange={(e) => setMetric(e.target.value)}
        >
          {METRICS.map((k) => (
            <option key={k.key} value={k.key}>
              {k.label}
            </option>
          ))}
        </select>
        <select className={styles.select} value={agg} onChange={(e) => setAgg(e.target.value)}>
          <option value="median">median of the rest</option>
          <option value="max">best of the rest</option>
          <option value="mean">mean of the rest</option>
        </select>
      </div>
      {s.error && <p className={styles.down}>{s.error}</p>}
      {d && (
        <div className={styles.xs}>
          <table className={styles.heat}>
            <thead>
              <tr>
                <th>
                  {d.y.label} \ {d.x.label}
                </th>
                {d.x.values.map((v) => (
                  <th key={v}>{v}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {d.y.values.map((yv, j) => (
                <tr key={yv}>
                  <th scope="row">{yv}</th>
                  {d.x.values.map((xv, i) => {
                    const v = d.cells[j]?.[i] ?? null;
                    return (
                      <td
                        key={xv}
                        className={styles.num}
                        style={
                          v === null
                            ? undefined
                            : { background: color(metric === "max_dd_pct" ? -v : v, lo, hi) }
                        }
                        title={`${d.x.label} ${xv} · ${d.y.label} ${yv}: ${f(v, m.digits)}`}
                      >
                        {f(v, m.digits)}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
          {d.bestIndex !== null && d.bestIndex !== undefined && (
            <button
              type="button"
              className={styles.link}
              onClick={() => onSelect(d.bestIndex as number)}
            >
              open the best test of this map
            </button>
          )}
        </div>
      )}
    </section>
  );
};
