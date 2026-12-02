import type { Read } from "../../../utils/orderflowReads";
import styles from "./ReadsPanel.module.scss";

/** The standard uses of order flow, one card each: the tool, its question, what it shows now. */
const ReadsPanel: React.FC<{ reads: Read[]; onFocus: (t: number) => void }> = ({
  reads,
  onFocus,
}) => (
  <div className={styles.reads}>
    {reads.map((r) => (
      <section key={r.id} className={styles.card} data-tone={r.tone}>
        <header>
          <b>{r.tool}</b>
          {r.focusT !== undefined && (
            <button
              type="button"
              onClick={() => onFocus(r.focusT as number)}
              title="Show it on the chart"
            >
              Show ↗
            </button>
          )}
        </header>
        <p className={styles.q}>{r.question}</p>
        <p className={styles.now}>{r.now}</p>
        <details>
          <summary>How traders read it</summary>
          <p>{r.how}</p>
        </details>
      </section>
    ))}
    <p className={styles.foot}>
      Observations of what traded and what is resting, not signals or forecasts. Visible orders can
      be pulled or spoofed; who placed them can't be known.
    </p>
  </div>
);

export default ReadsPanel;
