import { useEffect, useMemo, useState } from "react";
import type { LabCountOut, LabRunIn, StrategySpec } from "../../api/schema";
import { countLab, createLab } from "../../services/LabApi";
import { gridSize } from "../../utils/strategySpec";
import styles from "./LabPage.module.scss";

interface Props {
  spec: StrategySpec;
  universe: string[];
  onCreated: (id: string) => void;
}

const DAYS = [180, 365, 730, 1095];

/** Coins, history, search method, the search-cost meter and the run button. */
const RunPanel: React.FC<Props> = ({ spec, universe, onCreated }) => {
  const [symbols, setSymbols] = useState<string[]>(() => universe.slice(0, 6));
  const [days, setDays] = useState(365);
  const [method, setMethod] = useState<"grid" | "random">("grid");
  const [samples, setSamples] = useState(500);
  const [question, setQuestion] = useState("");
  const [count, setCount] = useState<LabCountOut | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const body = useMemo<LabRunIn>(
    () => ({
      spec,
      symbols,
      days,
      search: { method, samples },
      ...(question.trim() ? { question: question.trim() } : {}),
    }),
    [spec, symbols, days, method, samples, question],
  );

  useEffect(() => {
    let live = true;
    const t = setTimeout(() => {
      countLab(body).then(
        (c) => {
          if (!live) return;
          setCount(c);
          setError(null);
        },
        (err: unknown) => {
          if (!live) return;
          setCount(null);
          setError(err instanceof Error ? err.message : "the engine refused this spec");
        },
      );
    }, 350);
    return () => {
      live = false;
      clearTimeout(t);
    };
  }, [body]);

  const toggle = (s: string) =>
    setSymbols((xs) => (xs.includes(s) ? xs.filter((x) => x !== s) : [...xs, s]));

  const run = async () => {
    setBusy(true);
    try {
      const e = await createLab({ ...body, name: spec.name });
      onCreated(e.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "could not start");
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className={styles.card} aria-labelledby="lab-run">
      <div className={styles.cardHead}>
        <h2 id="lab-run">Run</h2>
        <span className={styles.hint}>{gridSize(spec).toLocaleString()} combinations</span>
      </div>
      <div className={styles.block}>
        <span className={styles.lbl}>Coins</span>
        <div className={styles.chips}>
          {universe.map((s) => (
            <button
              key={s}
              type="button"
              className={styles.chip}
              aria-pressed={symbols.includes(s)}
              onClick={() => toggle(s)}
            >
              {s.replace("-USDT", "")}
            </button>
          ))}
        </div>
      </div>
      <div className={styles.row}>
        <label className={styles.arg}>
          <span>history</span>
          <select
            className={styles.select}
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
          >
            {DAYS.map((d) => (
              <option key={d} value={d}>
                {d} days
              </option>
            ))}
          </select>
        </label>
        <label className={styles.arg}>
          <span>search</span>
          <select
            className={styles.select}
            value={method}
            onChange={(e) => setMethod(e.target.value as "grid" | "random")}
          >
            <option value="grid">every combination</option>
            <option value="random">random sample</option>
          </select>
        </label>
        {method === "random" && (
          <label className={styles.arg}>
            <span>samples</span>
            <input
              className={styles.input}
              type="number"
              min={10}
              value={samples}
              onChange={(e) => setSamples(Math.max(10, Number(e.target.value) || 10))}
            />
          </label>
        )}
      </div>
      <label className={styles.arg}>
        <span>question (trials are counted per question)</span>
        <input
          className={`${styles.input} ${styles.wide}`}
          placeholder={count?.question ?? "defaults to the strategy id"}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
      </label>
      <div className={styles.meter} aria-live="polite">
        {count ? (
          <>
            <div className={styles.meterRow}>
              <span>
                <b className={styles.num}>{count.toRun.toLocaleString()}</b> tests to run
              </span>
              <span className={styles.mute}>
                {count.valid.toLocaleString()} valid · {count.distinct.toLocaleString()} distinct
              </span>
            </div>
            <div className={styles.meterRow}>
              <span>
                <b className={styles.num}>{count.trialsAfter.toLocaleString()}</b> tries on this
                question after this run
              </span>
              <span className={styles.mute}>{count.ledgerTrials.toLocaleString()} before</span>
            </div>
            <p className={styles.luck}>
              With this many tries, the best one shows a Sharpe of about{" "}
              <b className={styles.num}>{count.luckSharpe.toFixed(2)}</b> from luck alone (no edge).
              Results below that line are noise.
            </p>
          </>
        ) : (
          <p className={error ? styles.down : styles.mute}>{error ?? "counting…"}</p>
        )}
      </div>
      <button
        type="button"
        className={styles.primary}
        disabled={busy || !count || symbols.length === 0}
        onClick={() => void run()}
      >
        {busy ? "Starting…" : "Run experiment"}
      </button>
      <p className={styles.hint}>Backtests only: the lab never places an order.</p>
    </section>
  );
};

export default RunPanel;
