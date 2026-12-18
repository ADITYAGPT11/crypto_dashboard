import { useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useOptimizerOverview, useOptimizerResults } from "../../custom-hooks/useOptimizer";
import ConfigDetail from "./ConfigDetail";
import Explorer from "./Explorer";
import { ExperimentHeader, ExperimentList } from "./Experiments";
import styles from "./OptimizePage.module.scss";
import SetupForm from "./SetupForm";
import WalkForward from "./WalkForward";

/**
 * Strategy Optimizer (M11): exhaustive parameter grids for the EMA-cross rule, run by the
 * engine (`backend/src/greenmtm/optimize/`); this page sets them up and draws the results.
 */
const OptimizePage: React.FC = () => {
  const { id } = useParams<{ id?: string }>();
  const navigate = useNavigate();
  const overview = useOptimizerOverview();
  const ov = overview.data;
  const experiments = useMemo(() => ov?.experiments ?? [], [ov]);
  const selectedId = id ?? experiments[0]?.id ?? null;
  const exp = experiments.find((e) => e.id === selectedId) ?? null;
  const results = useOptimizerResults(exp && exp.done > 0 ? exp.id : null);
  const r = results.data && results.data.id === selectedId ? results.data : null;
  const [metricKey, setMetricKey] = useState("robust");
  // The picked configuration of this experiment; by default its most robust one.
  const [pick, setPick] = useState<{ id: string; index: number } | null>(null);
  const selected =
    pick && pick.id === selectedId ? pick.index : (r?.robust[0] ?? r?.best[0] ?? null);
  const setSelected = (index: number) => {
    if (selectedId) setPick({ id: selectedId, index });
  };

  const metric = r?.metrics.find((m) => m.key === metricKey) ?? r?.metrics[0] ?? null;
  const open = (eid: string) => navigate(`/optimize/${eid}`);

  return (
    <main className={styles.page}>
      <div className={styles.pagehead}>
        <div>
          <h1>Strategy Optimizer</h1>
          <p>
            EMA-cross trend following · every combination of your ranges · looking for stable
            regions, not the single best number. Backtests only: no orders are placed.
          </p>
        </div>
      </div>
      {overview.error && !ov && <p className={styles.note}>{overview.error}</p>}
      <div className={styles.layout}>
        <aside className={styles.side}>
          {ov && (
            <SetupForm
              defaults={ov.defaults}
              copyFrom={exp?.spec ?? null}
              universe={ov.universe}
              timeframes={ov.timeframes}
              maxCombinations={ov.maxCombinations}
              onCreated={open}
            />
          )}
          <ExperimentList experiments={experiments} selected={selectedId} onSelect={open} />
        </aside>
        <div className={styles.main}>
          {!exp && ov && (
            <section className={`${styles.card} ${styles.empty}`}>
              Set the five dimensions on the left and run an experiment. The engine downloads the
              candles and funding it needs, then tests every combination in parallel ({ov.workers}{" "}
              workers).
            </section>
          )}
          {exp && (
            <ExperimentHeader
              e={exp}
              distinct={r?.distinct ?? null}
              onCreated={open}
              onDeleted={() => navigate("/optimize")}
            />
          )}
          {exp && !r && exp.done === 0 && (
            <section className={`${styles.card} ${styles.empty}`}>
              Results appear here as the first tests finish.
            </section>
          )}
          {r && metric && (
            <Explorer
              results={r}
              metric={metric}
              onMetric={setMetricKey}
              selected={selected}
              onSelect={setSelected}
            />
          )}
          {r && exp && selected !== null && (
            <ConfigDetail
              id={exp.id}
              index={selected}
              results={r}
              capital={exp.spec.account.capital}
              onSelect={setSelected}
            />
          )}
          {exp && exp.status === "done" && (
            <WalkForward id={exp.id} capital={exp.spec.account.capital} onSelect={setSelected} />
          )}
          <p className={styles.note}>
            How to read this: a configuration matters only if its neighbours (one step on any axis)
            also make money, it holds out-of-sample and across market regimes, and it has enough
            trades. Every figure is a historical backtest after fees, slippage and funding; none is
            a forecast. With thousands of trials, the best cell is expected to look good by luck:
            the deflated Sharpe (DSR) accounts for that.
          </p>
        </div>
      </div>
    </main>
  );
};

export default OptimizePage;
