import { useState } from "react";
import type { ExperimentOut } from "../../api/schema";
import {
  deleteExperiment,
  experimentAction,
  exportUrl,
  type ExperimentAction,
} from "../../services/OptimizerApi";
import { monthDay } from "../../utils/format";
import { fmtDuration } from "../../utils/optimizer";
import styles from "./OptimizePage.module.scss";

const pct = (e: ExperimentOut) => (e.total ? (e.done / e.total) * 100 : 0);
const day = (ms: number) => new Date(ms).toISOString().slice(0, 10);

export const ExperimentList: React.FC<{
  experiments: ExperimentOut[];
  selected: string | null;
  onSelect: (id: string) => void;
}> = ({ experiments, selected, onSelect }) => (
  <section className={styles.card} aria-labelledby="opt-history">
    <div className={styles.cardHead}>
      <h2 id="opt-history">Experiments</h2>
      <span className={styles.hint}>{experiments.length} stored</span>
    </div>
    {experiments.length === 0 ? (
      <p className={styles.mute}>None yet: set the ranges and run one.</p>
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
              {e.done.toLocaleString()} / {e.total.toLocaleString()} · {monthDay(e.createdAt, true)}
            </span>
          </button>
        ))}
      </div>
    )}
  </section>
);

export const ExperimentHeader: React.FC<{
  e: ExperimentOut;
  distinct: number | null;
  onDeleted: () => void;
  onCreated: (id: string) => void;
}> = ({ e, distinct, onDeleted, onCreated }) => {
  const [error, setError] = useState<string | null>(null);
  const act = async (a: ExperimentAction) => {
    setError(null);
    try {
      const out = await experimentAction(e.id, a);
      if (a === "rerun") onCreated(out.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };
  const remove = async () => {
    if (!window.confirm(`Delete “${e.name}” and its ${e.done.toLocaleString()} results?`)) return;
    await deleteExperiment(e.id);
    onDeleted();
  };
  const running = e.status === "running" || e.status === "queued";
  const s = e.spec;
  const a = s.account;
  return (
    <section className={styles.feature + " " + styles.card} aria-labelledby="opt-exp">
      <div className={styles.cardHead}>
        <h2 id="opt-exp">{e.name}</h2>
        <span className={styles.status} data-s={e.status}>
          {e.status}
        </span>
        <div className={styles.actions} style={{ marginLeft: "auto" }}>
          {running && (
            <button type="button" className={styles.btn} onClick={() => void act("pause")}>
              ❚❚ Pause
            </button>
          )}
          {(e.status === "paused" || e.status === "failed" || e.status === "cancelled") &&
            e.done < e.total && (
              <button type="button" className={styles.btn} onClick={() => void act("resume")}>
                ▶ Resume
              </button>
            )}
          {(running || e.status === "paused") && (
            <button type="button" className={styles.btn} onClick={() => void act("cancel")}>
              ✕ Cancel
            </button>
          )}
          <button
            type="button"
            className={styles.btn}
            onClick={() => void act("rerun")}
            title="A new experiment with the identical spec and window"
          >
            ↻ Re-run
          </button>
          <a className={styles.btn} href={exportUrl(e.id, "csv")} download>
            ⤓ CSV
          </a>
          <a className={styles.btn} href={exportUrl(e.id, "json")} download>
            ⤓ JSON
          </a>
          <button
            type="button"
            className={styles.btn}
            onClick={() => void remove()}
            aria-label="Delete experiment"
          >
            🗑
          </button>
        </div>
        <p>
          {s.symbols.length} coins · {day(s.since)} → {day(s.until)} · in-sample{" "}
          {Math.round(s.isFraction * 100)}% · ${a.capital.toLocaleString()} ·{" "}
          {a.sizing === "risk"
            ? `${a.riskPct}% risk`
            : a.sizing === "fraction"
              ? `${a.fractionPct}% of equity`
              : `$${a.notional}`}{" "}
          · ≤{a.maxPositions} positions · {a.leverage}× · fee {a.feePct}% + slip {a.slippagePct}%
          per side · {a.funding ? "funding on" : "no funding"} · {s.version}
        </p>
      </div>
      <div className={styles.bar} aria-hidden="true">
        <i style={{ width: `${pct(e)}%` }} />
      </div>
      {running && (
        <p className={styles.hint} aria-live="polite">
          {e.phase === "data" ? "Data: " : ""}
          {e.message ?? "waiting for the worker"}
          {e.rate ? ` · ${e.rate.toFixed(0)} configs/s · about ${fmtDuration(e.etaS)} left` : ""}
        </p>
      )}
      {e.error && <p className={styles.err}>{e.error}</p>}
      {error && <p className={styles.err}>{error}</p>}
      <div className={styles.tiles}>
        <Tile
          label="Combinations"
          value={e.total.toLocaleString()}
          sub={distinct !== null ? `${distinct.toLocaleString()} distinct` : undefined}
        />
        <Tile label="Completed" value={e.done.toLocaleString()} sub={`${pct(e).toFixed(0)}%`} />
        <Tile label="Pending" value={(e.total - e.done).toLocaleString()} />
        <Tile label="Run time" value={fmtDuration(e.seconds)} />
        <Tile label="Data fingerprint" value={e.fingerprint ?? "–"} sub="same data = same hash" />
      </div>
    </section>
  );
};

export const Tile: React.FC<{ label: string; value: string; sub?: string; tone?: string }> = ({
  label,
  value,
  sub,
  tone,
}) => (
  <div className={styles.tile}>
    <span>{label}</span>
    <b className={tone}>{value}</b>
    {sub && <small>{sub}</small>}
  </div>
);
