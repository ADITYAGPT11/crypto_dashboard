import { useState } from "react";
import { monthDay } from "../../utils/format";
import styles from "./OptimizePage.module.scss";

interface Props {
  times: number[];
  values: number[];
  label: string;
  format: (v: number) => string;
  color?: string;
  /** Fill down to zero (drawdown) instead of a line. */
  area?: boolean;
  height?: number;
  /** A vertical marker (the in-sample / out-of-sample split). */
  marker?: { time: number; label: string };
  /** A horizontal reference (starting capital). */
  base?: number;
}

const W = 800;
const PAD = { l: 56, r: 10, t: 10, b: 22 };

/** One series over time: SVG, one axis, crosshair + tooltip on hover. */
const LineChart: React.FC<Props> = ({
  times,
  values,
  label,
  format,
  color = "#4c9aff",
  area,
  height = 180,
  marker,
  base,
}) => {
  const [hover, setHover] = useState<number | null>(null);
  if (times.length < 2) return <p className={styles.hint}>Not enough data.</p>;
  const H = height;
  let lo = Math.min(...values, base ?? Infinity, area ? 0 : Infinity);
  let hi = Math.max(...values, base ?? -Infinity, area ? 0 : -Infinity);
  if (lo === hi) {
    lo -= 1;
    hi += 1;
  }
  const t0 = times[0];
  const t1 = times[times.length - 1];
  const x = (t: number) => PAD.l + ((t - t0) / (t1 - t0 || 1)) * (W - PAD.l - PAD.r);
  const y = (v: number) => PAD.t + (1 - (v - lo) / (hi - lo)) * (H - PAD.t - PAD.b);
  const pts = times.map((t, i) => `${x(t).toFixed(1)},${y(values[i]).toFixed(1)}`).join(" ");
  const ticks = [lo, (lo + hi) / 2, hi];
  const hv = hover !== null ? { t: times[hover], v: values[hover] } : null;
  return (
    <div className={styles.chartBox}>
      <svg
        viewBox={`0 0 ${W} ${H}`}
        className={styles.chart}
        role="img"
        aria-label={label}
        onMouseMove={(e) => {
          const r = e.currentTarget.getBoundingClientRect();
          const px = ((e.clientX - r.left) / r.width) * W;
          const t = t0 + ((px - PAD.l) / (W - PAD.l - PAD.r)) * (t1 - t0);
          let best = 0;
          for (let i = 1; i < times.length; i++)
            if (Math.abs(times[i] - t) < Math.abs(times[best] - t)) best = i;
          setHover(best);
        }}
        onMouseLeave={() => setHover(null)}
      >
        {ticks.map((v) => (
          <g key={v}>
            <line x1={PAD.l} x2={W - PAD.r} y1={y(v)} y2={y(v)} stroke="#1e2733" />
            <text x={PAD.l - 6} y={y(v) + 4} fill="#7d8896" fontSize="11" textAnchor="end">
              {format(v)}
            </text>
          </g>
        ))}
        {base !== undefined && (
          <line
            x1={PAD.l}
            x2={W - PAD.r}
            y1={y(base)}
            y2={y(base)}
            stroke="#334155"
            strokeDasharray="4 3"
          />
        )}
        {marker && marker.time > t0 && marker.time < t1 && (
          <g>
            <line
              x1={x(marker.time)}
              x2={x(marker.time)}
              y1={PAD.t}
              y2={H - PAD.b}
              stroke="#f0a35e"
              strokeDasharray="4 3"
            />
            <text x={x(marker.time) + 4} y={PAD.t + 10} fill="#f0a35e" fontSize="11">
              {marker.label}
            </text>
          </g>
        )}
        {area ? (
          <polygon
            points={`${x(t0)},${y(0)} ${pts} ${x(t1)},${y(0)}`}
            fill={color}
            fillOpacity={0.35}
            stroke={color}
            strokeWidth={1.5}
          />
        ) : (
          <polyline
            points={pts}
            fill="none"
            stroke={color}
            strokeWidth={2}
            strokeLinejoin="round"
          />
        )}
        <text x={PAD.l} y={H - 6} fill="#7d8896" fontSize="11">
          {monthDay(t0)}
        </text>
        <text x={W - PAD.r} y={H - 6} fill="#7d8896" fontSize="11" textAnchor="end">
          {monthDay(t1)}
        </text>
        {hv && (
          <g>
            <line
              x1={x(hv.t)}
              x2={x(hv.t)}
              y1={PAD.t}
              y2={H - PAD.b}
              stroke="#9aa7b4"
              strokeWidth={1}
            />
            <circle cx={x(hv.t)} cy={y(hv.v)} r={4} fill={color} stroke="#0b0f14" strokeWidth={2} />
          </g>
        )}
      </svg>
      {hv && hover !== null && (
        <div
          className={styles.tip}
          style={{
            left: `${(x(hv.t) / W) * 100}%`,
            top: 8,
            transform: x(hv.t) > W * 0.7 ? "translateX(-105%)" : "translateX(8px)",
          }}
        >
          <div className={styles.mute}>{monthDay(hv.t, true)} UTC</div>
          <div>
            {label}: <b>{format(hv.v)}</b>
          </div>
        </div>
      )}
    </div>
  );
};

export default LineChart;
