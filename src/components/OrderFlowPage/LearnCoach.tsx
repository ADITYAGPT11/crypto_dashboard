import { useEffect } from "react";
import type { ConfirmationOut, RecordOut } from "../../api/schema";
import type { LessonStep } from "../../utils/orderflowGuide";
import styles from "./Guide.module.scss";

const pct = (x: number) => `${Math.round(x * 100)}%`;

/** Learn mode: a card over the chart that steps through one real level test. The chart is in
 * replay at each step's bar, so only what was known then is drawn. */
const LearnCoach: React.FC<{
  lesson: ConfirmationOut;
  steps: LessonStep[];
  k: number;
  record: RecordOut;
  onStep: (k: number) => void;
  onClose: () => void;
}> = ({ lesson, steps, k, record, onStep, onClose }) => {
  const s = steps[k];
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
      if (e.key === "ArrowRight" && k < steps.length - 1) onStep(k + 1);
      if (e.key === "ArrowLeft" && k > 0) onStep(k - 1);
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [k, steps.length, onStep, onClose]);
  const time = new Date(lesson.t).toISOString().slice(5, 16).replace("T", " ");
  return (
    <div className={styles.coach} role="dialog" aria-label="Learn order flow">
      <div className={styles.coachTop}>
        <span>
          🎓 Learn · step {k + 1} of {steps.length} · {time} UTC
        </span>
        <button type="button" onClick={onClose} aria-label="Exit Learn">
          ✕
        </button>
      </div>
      <div className={styles.progress}>
        {steps.map((x, i) => (
          <i key={x.id} className={i <= k ? styles.done : undefined} />
        ))}
      </div>
      <h3>
        {s.passed === true ? "✓ " : s.passed === false ? "✗ " : ""}
        {s.title}
      </h3>
      <p>{s.plain}</p>
      {s.saw && (
        <p className={styles.saw} style={{ borderColor: s.passed ? "var(--up)" : "var(--down)" }}>
          <b>Engine saw:</b> {s.saw}
        </p>
      )}
      {s.id === "outcome" && (
        <p className={styles.hint}>
          Record of 4/4 on this coin:{" "}
          {record.n
            ? `${pct(record.wins / record.n)} (range ${pct(record.low)}–${pct(record.high)}, n ${record.n})`
            : "no resolved setups yet"}{" "}
          · break-even {pct(record.breakEven)}. Observation, not advice.
        </p>
      )}
      {s.passed === false && s.id !== "outcome" && (
        <p className={styles.hint}>
          A step failed, so there is no trade. Keep going to see what price did.
        </p>
      )}
      <div className={styles.coachNav}>
        <button type="button" disabled={k === 0} onClick={() => onStep(k - 1)}>
          ← Back
        </button>
        {k < steps.length - 1 ? (
          <button type="button" className={styles.primary} onClick={() => onStep(k + 1)}>
            Next →
          </button>
        ) : (
          <button type="button" className={styles.primary} onClick={onClose}>
            Done
          </button>
        )}
      </div>
    </div>
  );
};

export default LearnCoach;
