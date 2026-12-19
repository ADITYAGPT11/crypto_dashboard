import { useLabConfig } from "../../custom-hooks/useLab";
import LineChart from "../OptimizePage/LineChart";
import styles from "./LabPage.module.scss";

const f = (v: number | null | undefined, d = 2) =>
  v === null || v === undefined || !Number.isFinite(v)
    ? "–"
    : v.toFixed(d).replace(/^-(0(\.0+)?)$/, "$1");
const money = (v: number) => `$${Math.round(v).toLocaleString()}`;

const FIGURES: { key: string; label: string; d: number }[] = [
  { key: "net_pct", label: "Net %", d: 1 },
  { key: "cagr_pct", label: "CAGR %", d: 1 },
  { key: "sharpe", label: "Sharpe", d: 2 },
  { key: "max_dd_pct", label: "Max DD %", d: 1 },
  { key: "pf", label: "Profit factor", d: 2 },
  { key: "win_rate", label: "Win rate %", d: 1 },
  { key: "trades", label: "Trades", d: 0 },
  { key: "oos_net_pct", label: "OOS net %", d: 1 },
];

/** One test re-run in full: equity, drawdown, the same test at doubled costs, Monte Carlo. */
const ConfigPanel: React.FC<{ id: string; index: number; capital: number }> = ({
  id,
  index,
  capital,
}) => {
  const c = useLabConfig(id, index);
  const d = c.data && c.data.index === index ? c.data : null;
  return (
    <section className={styles.card} aria-labelledby="lab-config">
      <div className={styles.cardHead}>
        <h2 id="lab-config">Test #{index}</h2>
        <span className={styles.hint}>{d?.label ?? (c.loading ? "re-running…" : "")}</span>
      </div>
      {c.error && <p className={styles.down}>{c.error}</p>}
      {d && (
        <>
          <div className={styles.figs}>
            {FIGURES.map((k) => (
              <div key={k.key} className={styles.fig}>
                <span className={styles.lbl}>{k.label}</span>
                <b className={styles.num}>{f(d.figures[k.key], k.d)}</b>
                {k.key in d.stressed && (
                  <span className={`${styles.hint} ${styles.num}`}>
                    2× costs {f(d.stressed[k.key], k.d)}
                  </span>
                )}
              </div>
            ))}
          </div>
          <LineChart
            times={d.times}
            values={d.equity}
            label="Equity"
            format={money}
            base={capital}
            marker={{ time: d.split, label: "out of sample →" }}
          />
          <LineChart
            times={d.times}
            values={d.drawdown}
            label="Drawdown"
            format={(v) => `${v.toFixed(1)}%`}
            color="#f6465d"
            area
            height={110}
          />
          <div className={styles.xs}>
            <table className={styles.tbl}>
              <thead>
                <tr>
                  <th>Monte Carlo (1,000 runs)</th>
                  <th className={styles.r}>Net % p5</th>
                  <th className={styles.r}>p50</th>
                  <th className={styles.r}>p95</th>
                  <th className={styles.r}>Max DD p95</th>
                  <th className={styles.r}>P(loss)</th>
                </tr>
              </thead>
              <tbody>
                {d.monteCarlo.map((t) => (
                  <tr key={t.key}>
                    <td>{t.label}</td>
                    <td className={`${styles.num} ${styles.r}`}>{f(t.netPct.p5, 0)}</td>
                    <td className={`${styles.num} ${styles.r}`}>{f(t.netPct.p50, 0)}</td>
                    <td className={`${styles.num} ${styles.r}`}>{f(t.netPct.p95, 0)}</td>
                    <td className={`${styles.num} ${styles.r}`}>{f(t.maxDdPct.p95, 0)}</td>
                    <td className={`${styles.num} ${styles.r}`}>{f(t.pLoss, 1)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className={styles.hint}>
            Exits:{" "}
            {Object.entries(d.reasons)
              .map(([k, v]) => `${k} ${v}`)
              .join(" · ")}{" "}
            · {d.tradesTotal.toLocaleString()} trades over {d.coins.length} coins
          </p>
        </>
      )}
    </section>
  );
};

export default ConfigPanel;
