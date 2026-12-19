import type { LabRobustnessOut } from "../../api/schema";
import styles from "./LabPage.module.scss";

const ICON = { pass: "✓", warn: "!", fail: "✕", info: "i" } as const;
const f2 = (v: number | null | undefined) => (v === null || v === undefined ? "–" : v.toFixed(2));

/** The robustness suite read out: one plain line per test, then the numbers behind them. */
const Verdicts: React.FC<{
  rb: LabRobustnessOut | null;
  onSelect: (index: number) => void;
}> = ({ rb, onSelect }) => {
  if (!rb || rb.status === "none") return null;
  if (rb.status !== "done" || !rb.result) {
    return (
      <section className={`${styles.card} ${styles.empty}`}>
        {rb.status === "failed"
          ? `The robustness suite failed: ${rb.error ?? "unknown error"}`
          : "Running the robustness suite: luck line, overfitting, reality check, walk-forward, plateau and doubled costs…"}
      </section>
    );
  }
  const r = rb.result;
  const dsr = r.dsr.find((d) => d.basis === "effective") ?? r.dsr[0];
  return (
    <section className={`${styles.card} ${styles.feature}`} aria-labelledby="lab-verdict">
      <div className={styles.cardHead}>
        <h2 id="lab-verdict">Verdict</h2>
        <span className={styles.badge} data-ok={r.edge}>
          {r.edge ? "survives every test" : "no evidence of an edge"}
        </span>
        <span className={styles.spacer} />
        <span className={styles.hint}>{r.seconds.toFixed(1)} s</span>
      </div>
      <div className={styles.picks}>
        <button type="button" className={styles.pick} onClick={() => onSelect(r.bestIndex)}>
          <span className={styles.lbl}>Best Sharpe</span>
          <span>{r.bestLabel}</span>
          <b className={styles.num}>{f2(r.best.sharpe)}</b>
        </button>
        <button type="button" className={styles.pick} onClick={() => onSelect(r.plateauIndex)}>
          <span className={styles.lbl}>Middle of the best plateau</span>
          <span>{r.plateauLabel}</span>
          <b className={styles.num}>{f2(r.plateau.plateauSharpe)}</b>
        </button>
      </div>
      <ul className={styles.verdicts}>
        {r.verdicts.map((v) => (
          <li key={v.key} data-s={v.status}>
            <span className={styles.vIcon} aria-label={v.status}>
              {ICON[v.status]}
            </span>
            <div>
              <b>{v.title}</b>
              <p>{v.text}</p>
            </div>
          </li>
        ))}
      </ul>
      <table className={styles.tbl}>
        <tbody>
          <tr>
            <th scope="row">Tries counted</th>
            <td className={styles.num}>
              {r.trials.run.toLocaleString()} this run · {r.question.trials.toLocaleString()} on “
              {r.question.id}” · {r.trials.effective.toFixed(0)} effective (mean correlation{" "}
              {f2(r.trials.meanCorrelation)})
            </td>
          </tr>
          <tr>
            <th scope="row">Deflated Sharpe</th>
            <td className={styles.num}>
              {r.dsr
                .map(
                  (d) =>
                    `${d.basis}: ${d.dsr === null || d.dsr === undefined ? "–" : `${d.dsr.toFixed(0)}%`} (luck line ${f2(d.sr0)})`,
                )
                .join(" · ")}
            </td>
          </tr>
          {r.pbo && (
            <tr>
              <th scope="row">Overfitting (PBO)</th>
              <td className={styles.num}>
                {(r.pbo.pbo * 100).toFixed(0)}% of {r.pbo.combinations.toLocaleString()} splits
                picked a below-median config out of sample
              </td>
            </tr>
          )}
          {r.spaCash && (
            <tr>
              <th scope="row">Reality check (SPA)</th>
              <td className={styles.num}>
                p = {r.spaCash.pValue.toFixed(3)} vs cash
                {r.spaBasket ? ` · p = ${r.spaBasket.pValue.toFixed(3)} vs holding the coins` : ""}
              </td>
            </tr>
          )}
          <tr>
            <th scope="row">Walk-forward</th>
            <td className={styles.num}>
              {r.walkforward.passed} / {r.walkforward.tested} windows passed
            </td>
          </tr>
          {r.stress && (
            <tr>
              <th scope="row">Doubled costs</th>
              <td className={styles.num}>
                net {r.stress.netPct.toFixed(1)}% · Sharpe {f2(r.stress.sharpe)} · max DD{" "}
                {r.stress.maxDdPct.toFixed(1)}%
              </td>
            </tr>
          )}
        </tbody>
      </table>
      <p className={styles.note}>
        {dsr
          ? `Probability the best Sharpe beats the luck line, counting ${Math.round(dsr.trials).toLocaleString()} ${dsr.basis} tries: ${dsr.dsr === null || dsr.dsr === undefined ? "–" : `${dsr.dsr.toFixed(0)}%`}. `
          : ""}
        Historical backtests after fees, slippage and funding; none is a forecast.
      </p>
    </section>
  );
};

export default Verdicts;
