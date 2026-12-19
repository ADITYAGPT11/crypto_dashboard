import { useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import type { StrategySpec } from "../../api/schema";
import {
  useLabOverview,
  useLabResults,
  useLabRobustness,
  useLabStream,
} from "../../custom-hooks/useLab";
import type { LabSort } from "../../services/LabApi";
import Builder from "./Builder";
import ConfigPanel from "./ConfigPanel";
import { ExperimentHeader, ExperimentList } from "./Experiments";
import styles from "./LabPage.module.scss";
import { Ranked, Slice } from "./Results";
import RunPanel from "./RunPanel";
import Verdicts from "./Verdicts";

/**
 * Strategy Lab (M12): any rule-based strategy as a spec, searched on the shared simulator
 * (`backend/src/greenmtm/strategy/`), then judged by the robustness suite.
 */
const LabPage: React.FC = () => {
  const { id } = useParams<{ id?: string }>();
  const navigate = useNavigate();
  const overview = useLabOverview();
  const ov = overview.data;
  const experiments = useMemo(() => ov?.experiments ?? [], [ov]);
  const selectedId = id ?? experiments[0]?.id ?? null;
  const stored = experiments.find((e) => e.id === selectedId) ?? null;
  const live = useLabStream(stored);
  const exp = live ?? stored;
  const [draft, setDraft] = useState<StrategySpec | null>(null);
  const [sort, setSort] = useState<LabSort>("sharpe");
  const results = useLabResults(exp && exp.done > 0 ? exp.id : null, sort);
  const r = results.data && results.data.id === selectedId ? results.data : null;
  const rb = useLabRobustness(exp && exp.status === "done" ? exp.id : null);
  const [pick, setPick] = useState<{ id: string; index: number } | null>(null);
  const best = rb.data?.result?.plateauIndex ?? r?.rows[0]?.index ?? null;
  const selected = pick && pick.id === selectedId ? pick.index : best;

  const spec = draft ?? (ov?.templates[0]?.spec as unknown as StrategySpec | undefined) ?? null;

  const open = (eid: string) => navigate(`/lab/${eid}`);
  const select = (index: number) => {
    if (selectedId) setPick({ id: selectedId, index });
  };
  const capital = Number(
    (exp?.config.account as { capital?: number } | undefined)?.capital ?? 10_000,
  );

  return (
    <main className={styles.page}>
      <div className={styles.pagehead}>
        <div>
          <h1>Strategy Lab</h1>
          <p>
            Any rule-based strategy as data · searched on the optimizer&apos;s simulator · every try
            counted, then judged for luck, overfitting and fragility. Backtests only.
          </p>
        </div>
        {ov?.questions && ov.questions.length > 0 && (
          <p className={styles.hint}>
            Ledger:{" "}
            {ov.questions
              .slice(0, 3)
              .map((q) => `${q.id} ${q.trials.toLocaleString()} tries`)
              .join(" · ")}
          </p>
        )}
      </div>
      {overview.error && !ov && <p className={styles.note}>{overview.error}</p>}
      <div className={styles.layout}>
        <aside className={styles.side}>
          {ov && spec && (
            <>
              <Builder
                spec={spec}
                onChange={setDraft}
                templates={ov.templates}
                types={ov.features}
                prices={ov.prices}
                timeframes={ov.timeframes}
              />
              <RunPanel
                spec={spec}
                universe={ov.universe}
                onCreated={(eid) => {
                  void open(eid);
                  window.scrollTo({ top: 0, behavior: "smooth" });
                }}
              />
            </>
          )}
          <ExperimentList experiments={experiments} selected={selectedId} onSelect={open} />
        </aside>
        <div className={styles.main}>
          {!exp && ov && (
            <section className={`${styles.card} ${styles.empty}`}>
              Pick a template or build a rule on the left. The meter shows how many tests the search
              runs and the Sharpe that many tries would reach by luck alone.
            </section>
          )}
          {exp && <ExperimentHeader e={exp} onCreated={open} onDeleted={() => navigate("/lab")} />}
          {exp && <Verdicts rb={rb.data} onSelect={select} />}
          {exp && r && <Slice id={exp.id} params={r.params} onSelect={select} />}
          {r && <Ranked r={r} sort={sort} onSort={setSort} selected={selected} onSelect={select} />}
          {exp && r && selected !== null && (
            <ConfigPanel id={exp.id} index={selected} capital={capital} />
          )}
          <p className={styles.note}>
            How to read this: the luck line is the Sharpe the best of this many tries reaches with
            no edge at all. A result matters only if it clears that line, the reality check, the
            overfitting test and walk-forward, sits on a plateau of good neighbours, and survives
            doubled costs. Every figure is a historical backtest; none is a forecast.
          </p>
        </div>
      </div>
    </main>
  );
};

export default LabPage;
