import type { LabExperimentOut } from "../../api/schema";
import { deleteLab, labAction, labExportUrl, type LabAction } from "../../services/LabApi";
import { monthDay } from "../../utils/format";
import { fmtDuration } from "../../utils/optimizer";
import styles from "./LabPage.module.scss";

const pct = (e: LabExperimentOut) => (e.total ? (e.done / e.total) * 100 : 0);
const day = (ms: number) => new Date(ms).toISOString().slice(0, 10);

export const ExperimentList: React.FC<{
  experiments: LabExperimentOut[];
  selected: string | null;
  onSelect: (id: string) => void;
}> = ({ experiments, selected, onSelect }) => (
  <section className={styles.card} aria-labelledby="lab-history">
    <div className={styles.cardHead}>
      <h2 id="lab-history">Experiments</h2>
      <span className={styles.hint}>{experiments.length} stored</span>
    </div>
    {experiments.length === 0 ? (
      <p className={styles.mute}>None yet: pick a template and run it.</p>
    ) : (
      <div className={styles.list}>
        {experiments.map((e) => (
          <button
            key={e.id}
            type="button"
            className={styles.exp}
            aria-current={e.id === selected}
            onClick={() => onSelect(e.id)}
          >
            <span className={styles.expTop}>
              <b>{e.name}</b>
              <span className={styles.status} data-s={e.status}>
                {e.status}
              </span>
            </span>
            <span className={styles.bar} aria-hidden="true">
              <i style={{ width: `${pct(e)}%` }} />
            </span>
            <span className={`${styles.hint} ${styles.num}`}>
              {e.done.toLocaleString()} / {e.total.toLocaleString()} · {e.method} ·{" "}
              {monthDay(e.createdAt, true)}
            </span>
          </button>
        ))}
      </div>
    )}
  </section>
);

export const ExperimentHeader: React.FC<{
  e: LabExperimentOut;
  onCreated: (id: string) => void;
  onDeleted: () => void;
}> = ({ e, onCreated, onDeleted }) => {
  const act = async (a: LabAction) => {
    const out = await labAction(e.id, a);
    if (a === "rerun") onCreated(out.id);
  };
  const running = e.status === "running" || e.status === "queued";
  const suite =
    e.robustness === "running" || e.robustness === "queued"
      ? "robustness suite running…"
      : e.robustness === "done"
        ? "robustness suite done"
        : e.robustness === "failed"
          ? "robustness suite failed"
          : null;
  return (
    <section className={styles.card} aria-labelledby="lab-exp">
      <div className={styles.cardHead}>
        <h2 id="lab-exp">{e.name}</h2>
        <span className={styles.status} data-s={e.status}>
          {e.status}
        </span>
        <span className={styles.hint}>
          {e.symbols.length} coins · {day(e.since)} → {day(e.until)} · question “{e.question}”
        </span>
        <span className={styles.spacer} />
        {running && (
          <button type="button" className={styles.btn} onClick={() => void act("pause")}>
            Pause
          </button>
        )}
        {e.status === "paused" && (
          <button type="button" className={styles.btn} onClick={() => void act("resume")}>
            Resume
          </button>
        )}
        {running && (
          <button type="button" className={styles.btn} onClick={() => void act("cancel")}>
            Cancel
          </button>
        )}
        <button type="button" className={styles.btn} onClick={() => void act("rerun")}>
          Re-run
        </button>
        <a className={styles.btn} href={labExportUrl(e.id)}>
          Export
        </a>
        <button
          type="button"
          className={styles.btn}
          onClick={() => void deleteLab(e.id).then(onDeleted)}
        >
          Delete
        </button>
      </div>
      <div className={styles.bar} aria-hidden="true">
        <i style={{ width: `${pct(e)}%` }} />
      </div>
      <p className={`${styles.hint} ${styles.num}`}>
        {e.done.toLocaleString()} / {e.total.toLocaleString()} grid cells
        {e.message ? ` · ${e.message}` : ""}
        {running && e.etaS ? ` · about ${fmtDuration(e.etaS)} left` : ""}
        {e.seconds > 0 ? ` · ${fmtDuration(e.seconds)} computing` : ""}
        {suite ? ` · ${suite}` : ""}
      </p>
      {e.error && <p className={styles.down}>{e.error}</p>}
    </section>
  );
};
