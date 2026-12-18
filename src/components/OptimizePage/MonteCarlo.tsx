import { useState } from "react";
import type { MonteCarloOut } from "../../api/schema";
import { useOptimizerMonteCarlo } from "../../custom-hooks/useOptimizer";
import { fmtMetric } from "../../utils/optimizer";
import { bandPoints, nearestIndex } from "../../utils/robustTests";
import styles from "./OptimizePage.module.scss";

const pct = (v: number) => fmtMetric(v, "%");
const money = (v: number) => fmtMetric(v, "$");
const tone = (v: number) => (v > 0 ? styles.up : v < 0 ? styles.down : "");

const W = 800;
const H = 200;
const PAD = { l: 56, r: 10, t: 10, b: 22 };
const MEDIAN = "#4c9aff";
const ACTUAL = "#f0a35e";

/** Equity by trade number: 5–95% and 25–75% bands of the bootstrap, its median, and the
 * trades in the order they happened. */
const Fan: React.FC<{ mc: MonteCarloOut; capital: number }> = ({ mc, capital }) => {
  const [hover, setHover] = useState<number | null>(null);
  const xs = mc.fanX;
  const b = mc.fan;
  if (xs.length < 2 || !b.p5 || !b.p95 || !b.p25 || !b.p75 || !b.p50 || !b.base) return null;
  const all = [...b.p5, ...b.p95, ...b.base, capital];
  const lo = Math.min(...all);
  const hi = Math.max(...all);
  const x0 = xs[0];
  const x1 = xs[xs.length - 1];
  const sx = (v: number) => PAD.l + ((v - x0) / (x1 - x0 || 1)) * (W - PAD.l - PAD.r);
  const sy = (v: number) => PAD.t + (1 - (v - lo) / (hi - lo || 1)) * (H - PAD.t - PAD.b);
  const line = (vs: number[]) =>
    xs.map((x, i) => `${sx(x).toFixed(1)},${sy(vs[i]).toFixed(1)}`).join(" ");
  const ticks = [lo, (lo + hi) / 2, hi];
  return (
    <div className={styles.chartBox}>
      <svg
        viewBox={`0 0 ${W} ${H}`}
        className={styles.chart}
        role="img"
        aria-label="Monte Carlo equity fan by trade number"
        onMouseMove={(e) => {
          const r = e.currentTarget.getBoundingClientRect();
          const px = ((e.clientX - r.left) / r.width) * W;
          setHover(nearestIndex(xs, x0 + ((px - PAD.l) / (W - PAD.l - PAD.r)) * (x1 - x0)));
        }}
        onMouseLeave={() => setHover(null)}
      >
        {ticks.map((v) => (
          <g key={v}>
            <line x1={PAD.l} x2={W - PAD.r} y1={sy(v)} y2={sy(v)} stroke="#1e2733" />
            <text x={PAD.l - 6} y={sy(v) + 4} fill="#7d8896" fontSize="11" textAnchor="end">
              {money(v)}
            </text>
          </g>
        ))}
        <line
          x1={PAD.l}
          x2={W - PAD.r}
          y1={sy(capital)}
          y2={sy(capital)}
          stroke="#334155"
          strokeDasharray="4 3"
        />
        <polygon points={bandPoints(xs, b.p5, b.p95, sx, sy)} fill={MEDIAN} fillOpacity={0.12} />
        <polygon points={bandPoints(xs, b.p25, b.p75, sx, sy)} fill={MEDIAN} fillOpacity={0.22} />
        <polyline points={line(b.p50)} fill="none" stroke={MEDIAN} strokeWidth={2} />
        <polyline points={line(b.base)} fill="none" stroke={ACTUAL} strokeWidth={2} />
        <text x={PAD.l} y={H - 6} fill="#7d8896" fontSize="11">
          trade {x0}
        </text>
        <text x={W - PAD.r} y={H - 6} fill="#7d8896" fontSize="11" textAnchor="end">
          trade {x1}
        </text>
        {hover !== null && (
          <line
            x1={sx(xs[hover])}
            x2={sx(xs[hover])}
            y1={PAD.t}
            y2={H - PAD.b}
            stroke="#9aa7b4"
            strokeWidth={1}
          />
        )}
      </svg>
      {hover !== null && (
        <div
          className={styles.tip}
          style={{
            left: `${(sx(xs[hover]) / W) * 100}%`,
            top: 8,
            transform: sx(xs[hover]) > W * 0.7 ? "translateX(-105%)" : "translateX(8px)",
          }}
        >
          <div className={styles.mute}>after trade {xs[hover]}</div>
          <div>
            As traded: <b>{money(b.base[hover])}</b>
          </div>
          <div>
            Median: <b>{money(b.p50[hover])}</b>
          </div>
          <div className={styles.mute}>
            5–95%: {money(b.p5[hover])} – {money(b.p95[hover])}
          </div>
        </div>
      )}
      <div className={styles.legend}>
        <span>
          <i style={{ background: ACTUAL }} /> as traded (in order)
        </span>
        <span>
          <i style={{ background: MEDIAN }} /> bootstrap median · bands 25–75% and 5–95%
        </span>
      </div>
    </div>
  );
};

const Table: React.FC<{ mc: MonteCarloOut }> = ({ mc }) => (
  <div className={styles.xs}>
    <table className={styles.tbl}>
      <thead>
        <tr>
          <th>Test</th>
          <th className={styles.r}>Net 5%</th>
          <th className={styles.r}>Net median</th>
          <th className={styles.r}>Net 95%</th>
          <th className={styles.r}>Max DD median</th>
          <th className={styles.r}>Max DD 95%</th>
          <th className={styles.r}>P(loss)</th>
          <th className={styles.r}>P(DD ≥ {mc.ruinDdPct}%)</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>As traded, in sequence</td>
          <td className={`${styles.r} ${styles.num}`}>–</td>
          <td className={`${styles.r} ${styles.num} ${tone(mc.baseNetPct)}`}>
            {pct(mc.baseNetPct)}
          </td>
          <td className={`${styles.r} ${styles.num}`}>–</td>
          <td className={`${styles.r} ${styles.num}`}>{pct(mc.baseMaxDdPct)}</td>
          <td className={`${styles.r} ${styles.num}`}>–</td>
          <td className={`${styles.r} ${styles.num}`}>–</td>
          <td className={`${styles.r} ${styles.num}`}>–</td>
        </tr>
        {mc.tests.map((t) => (
          <tr key={t.key}>
            <td>{t.label}</td>
            <td className={`${styles.r} ${styles.num} ${tone(t.netPct.p5)}`}>{pct(t.netPct.p5)}</td>
            <td className={`${styles.r} ${styles.num} ${tone(t.netPct.p50)}`}>
              {pct(t.netPct.p50)}
            </td>
            <td className={`${styles.r} ${styles.num} ${tone(t.netPct.p95)}`}>
              {pct(t.netPct.p95)}
            </td>
            <td className={`${styles.r} ${styles.num}`}>{pct(t.maxDdPct.p50)}</td>
            <td className={`${styles.r} ${styles.num}`}>{pct(t.maxDdPct.p95)}</td>
            <td className={`${styles.r} ${styles.num}`}>{t.pLoss.toFixed(1)}%</td>
            <td className={`${styles.r} ${styles.num}`}>{t.pRuin.toFixed(1)}%</td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
);

/** Monte Carlo tests of one configuration's trades (engine `optimize/montecarlo.py`). */
const MonteCarlo: React.FC<{ id: string; index: number; capital: number }> = ({
  id,
  index,
  capital,
}) => {
  const st = useOptimizerMonteCarlo(id, index);
  const mc = st.data && st.data.index === index ? st.data : null;
  return (
    <>
      <h3 className={styles.lbl} style={{ marginTop: 16 }}>
        Monte Carlo
        {mc
          ? ` · ${mc.sims.toLocaleString()} simulations of these ${mc.trades.toLocaleString()} trades (seed ${mc.seed})`
          : ""}
      </h3>
      {st.error && <p className={styles.err}>{st.error}</p>}
      {!mc && !st.error && <p className={styles.hint}>Simulating…</p>}
      {mc && mc.trades < 2 && <p className={styles.hint}>Too few trades to simulate.</p>}
      {mc && mc.trades >= 2 && (
        <>
          <Table mc={mc} />
          <Fan mc={mc} capital={capital} />
        </>
      )}
      {mc && mc.trades >= 2 && (
        <p className={styles.hint}>
          Shuffle keeps the trades and changes their order (same end, different drawdown); resample
          draws the trades with replacement; skip misses each trade with {mc.skipPct.toFixed(0)}%
          probability; costs pays fees and slippage twice. Approximation: each trade is a return on
          the equity it opened with, compounded one after another, so overlapping positions are not
          modelled and &quot;as traded&quot; can differ from the equity curve above. Ranges of past
          trades, not a forecast.
        </p>
      )}
    </>
  );
};

export default MonteCarlo;
