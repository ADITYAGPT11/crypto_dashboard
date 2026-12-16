import { useState } from "react";
import type { AxisOut, MetricOut } from "../../api/schema";
import { colorOf, fmtMetric, inkOn, type Cell, type Scale } from "../../utils/optimizer";
import styles from "./OptimizePage.module.scss";

interface Props {
  cells: Cell[];
  xAxis: AxisOut;
  yAxis: AxisOut;
  metric: MetricOut;
  scale: Scale;
  /** Drawn-axis positions of the selected configuration. */
  selectedAt: [number, number] | null;
  onSelect: (index: number) => void;
  describe: (index: number) => string;
}

/** Two parameters against each other; every other axis fixed (or reduced) by the layers. */
const Heatmap: React.FC<Props> = ({
  cells,
  xAxis,
  yAxis,
  metric,
  scale,
  selectedAt,
  onSelect,
  describe,
}) => {
  const nx = xAxis.values.length;
  const ny = yAxis.values.length;
  const [tip, setTip] = useState<{ x: number; y: number; cell: Cell } | null>(null);
  const showText = nx <= 14;
  const at = (x: number, y: number) => cells[x * ny + y];
  const rows = Array.from({ length: ny }, (_, k) => ny - 1 - k);
  const isNb = (x: number, y: number) =>
    selectedAt !== null && Math.abs(x - selectedAt[0]) + Math.abs(y - selectedAt[1]) === 1;
  return (
    <div className={styles.vizWrap} onMouseLeave={() => setTip(null)}>
      <div
        className={styles.heat}
        style={{ gridTemplateColumns: `max-content repeat(${nx}, minmax(34px, 1fr))` }}
        role="grid"
        aria-label={`${metric.label} by ${xAxis.label} and ${yAxis.label}`}
      >
        {rows.map((y) => (
          <div key={y} role="row" style={{ display: "contents" }}>
            <div className={styles.hy} role="rowheader">
              {yAxis.values[y]}
            </div>
            {Array.from({ length: nx }, (_, x) => {
              const c = at(x, y);
              const sel = selectedAt !== null && selectedAt[0] === x && selectedAt[1] === y;
              const empty = !Number.isFinite(c.value);
              return (
                <button
                  key={x}
                  type="button"
                  role="gridcell"
                  className={styles.hcell}
                  style={{
                    background: colorOf(c.value, scale),
                    color: inkOn(colorOf(c.value, scale)),
                  }}
                  data-sel={sel}
                  data-nb={isNb(x, y)}
                  data-empty={empty}
                  aria-label={`${xAxis.label} ${xAxis.values[x]}, ${yAxis.label} ${yAxis.values[y]}: ${fmtMetric(c.value, metric.unit)}`}
                  onClick={() => !empty && onSelect(c.index)}
                  onMouseMove={(e) => {
                    const box = (
                      e.currentTarget.offsetParent as HTMLElement | null
                    )?.getBoundingClientRect();
                    setTip({
                      x: e.clientX - (box?.left ?? 0) + 14,
                      y: e.clientY - (box?.top ?? 0) + 14,
                      cell: c,
                    });
                  }}
                >
                  {showText
                    ? empty
                      ? "·"
                      : fmtMetric(c.value, metric.unit, Math.abs(c.value) < 10 ? 1 : 0)
                    : ""}
                </button>
              );
            })}
          </div>
        ))}
        <div />
        {xAxis.values.map((v) => (
          <div key={v} className={styles.hx}>
            {v}
          </div>
        ))}
      </div>
      <div className={styles.axisTitle}>
        ↑ {yAxis.label} · → {xAxis.label}
      </div>
      {tip && (
        <div className={styles.tip} style={{ left: tip.x, top: tip.y }}>
          <div>
            {metric.label}: <b>{fmtMetric(tip.cell.value, metric.unit, 2)}</b>
          </div>
          <div className={styles.mute}>
            {Number.isFinite(tip.cell.value) ? describe(tip.cell.index) : "not run yet"}
          </div>
        </div>
      )}
    </div>
  );
};

export default Heatmap;
