import type { CandleInterval } from "../../types/marketData";
import { RANGES, rangeStart, type RangeId, type ScaleMode } from "../../utils/chartDisplay";
import { useNow } from "../../custom-hooks/useNow";
import styles from "./ChartPage.module.scss";

interface Props {
  viewTf: CandleInterval;
  onRange: (r: { id: RangeId; tf: CandleInterval; from: number }) => void;
  /** One short line: bars shown, or why the analysis is behind / offline. */
  status: string | null;
  statusWarn: boolean;
  scale: ScaleMode;
  onScale: (m: ScaleMode) => void;
  onReset: () => void;
  sidebar: boolean;
  onSidebar: () => void;
  /** Patterns listed (shown on the button) and the action that opens the list. */
  patternCount: number;
  onPatterns: () => void;
}

const utc = (ms: number) => new Date(ms).toISOString().slice(11, 19);

/** TradingView's bottom bar: date ranges · status · UTC clock · % · log · auto · panels. */
const RangeBar: React.FC<Props> = (p) => {
  const now = useNow(1_000);
  return (
    <div className={styles.rangeBar} role="toolbar" aria-label="Date range and scale">
      <div className={styles.ranges} role="group" aria-label="Date range">
        {RANGES.map((r) => (
          <button
            key={r.id}
            type="button"
            title={r.title}
            onClick={() => p.onRange({ id: r.id, tf: r.tf, from: rangeStart(r.id, Date.now()) })}
          >
            {r.id}
          </button>
        ))}
      </div>
      <span
        className={`${styles.rangeStatus} ${p.statusWarn ? styles.warn : ""}`}
        title={p.status ?? ""}
      >
        {p.status}
      </span>
      <span className={styles.grow} />
      <span className={styles.rangeClock} title="Exchange time (UTC)">
        {utc(now)} UTC
      </span>
      <span className={styles.sep} aria-hidden="true" />
      <button
        type="button"
        aria-pressed={p.scale === "percent"}
        title="Percent scale"
        onClick={() => p.onScale(p.scale === "percent" ? "normal" : "percent")}
      >
        %
      </button>
      <button
        type="button"
        aria-pressed={p.scale === "log"}
        title="Logarithmic scale"
        onClick={() => p.onScale(p.scale === "log" ? "normal" : "log")}
      >
        log
      </button>
      <button type="button" title="Auto-scale and go to the latest bar (Alt+R)" onClick={p.onReset}>
        auto
      </button>
      <span className={styles.sep} aria-hidden="true" />
      <button
        type="button"
        className={styles.patternsBtn}
        onClick={p.onPatterns}
        title="Last 10 patterns on this chart"
        aria-haspopup="dialog"
      >
        Patterns
        {p.patternCount > 0 && <b>{p.patternCount}</b>}
      </button>
      <button type="button" aria-pressed={p.sidebar} onClick={p.onSidebar} title="Watchlist panel">
        Watchlist
      </button>
    </div>
  );
};

export default RangeBar;
