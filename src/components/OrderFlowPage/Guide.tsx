import type { ConfirmationOut, OrderflowOut, RecordOut } from "../../api/schema";
import {
  latestTest,
  nowSummary,
  STEP_HELP,
  STEP_ORDER,
  testVerdict,
} from "../../utils/orderflowGuide";
import styles from "./Guide.module.scss";

const pct = (x: number) => `${Math.round(x * 100)}%`;
const time = (ms: number) => new Date(ms).toISOString().slice(5, 16).replace("T", " ");

/** "What's happening now": market state and price against yesterday's value, in plain words. */
export function NowCard({ data, price }: { data: OrderflowOut; price: number | null }) {
  const s = nowSummary(data, price);
  return (
    <section className={styles.now} aria-label="What's happening now">
      <h3>What's happening now</h3>
      <p className={styles[s.tone]}>
        <span className={styles.dot} /> <b>{s.headline}</b>
      </p>
      <p className={styles.hint}>{s.hint}</p>
      {s.nearest && (
        <p className={styles.nearest}>
          Nearest line: <b>{s.nearest.label}</b> {s.nearest.price} ·{" "}
          {Math.abs(s.nearest.distPct) < 0.05
            ? "price is on it"
            : `${Math.abs(s.nearest.distPct).toFixed(2)}% ${s.nearest.distPct > 0 ? "below" : "above"} price`}
        </p>
      )}
    </section>
  );
}

/** Four step dots: green passed, red failed, grey not reached. */
export function StepDots({ c }: { c: ConfirmationOut }) {
  return (
    <span className={styles.dots}>
      {STEP_ORDER.map((id) => {
        const k = c.checks.find((x) => x.id === id);
        const cls = !k ? styles.off : k.passed ? styles.ok : styles.no;
        return (
          <i
            key={id}
            className={cls}
            title={`${STEP_HELP[id].title}: ${k ? k.detail : "not reached"}`}
          >
            {STEP_HELP[id].title}
          </i>
        );
      })}
    </span>
  );
}

/** The newest level test, big: which line, how far it got, why it stopped. */
export function LatestTestCard({
  data,
  onShow,
}: {
  data: OrderflowOut;
  onShow: (c: ConfirmationOut) => void;
}) {
  const c = latestTest(data.confirmations);
  if (!c)
    return (
      <section className={styles.test}>
        <h3>Latest level test</h3>
        <p className={styles.hint}>
          Price has not reached a key line yet. Nothing to do: waiting is part of the method.
        </p>
      </section>
    );
  return (
    <section className={styles.test}>
      <h3>
        Latest level test <small>{time(c.t)} UTC</small>
      </h3>
      <p>
        <b className={c.direction === "long" ? styles.up : styles.down}>
          {c.direction === "long" ? "▲ Long idea" : "▼ Short idea"}
        </b>{" "}
        at <b>{c.levelLabel}</b> {c.levelPrice}
      </p>
      <StepDots c={c} />
      <p className={styles.hint}>{testVerdict(c)}</p>
      <button type="button" className={styles.link} onClick={() => onShow(c)}>
        Show on chart
      </button>
    </section>
  );
}

function Rec({ label, r }: { label: string; r: RecordOut }) {
  return (
    <div className={styles.rec}>
      <span>{label}</span>
      <b>{r.n ? pct(r.wins / r.n) : "–"}</b>
      <span className={styles.hint}>
        {r.n ? `range ${pct(r.low)}–${pct(r.high)} · n ${r.n}` : "none yet"}
      </span>
    </div>
  );
}

/** Simple mode's side panel: now, the latest test, confirmed setups, the honest record. */
export function SimplePanel({
  data,
  price,
  selected,
  onSelect,
  onLearn,
}: {
  data: OrderflowOut;
  price: number | null;
  selected: ConfirmationOut | null;
  onSelect: (c: ConfirmationOut | null) => void;
  onLearn: () => void;
}) {
  const full = data.confirmations.filter((c) => c.score === 4).sort((a, b) => b.t - a.t);
  return (
    <aside className={styles.panel}>
      <NowCard data={data} price={price} />
      <LatestTestCard data={data} onShow={(c) => onSelect(c)} />
      <section className={styles.setups}>
        <h3>
          Confirmed setups (4/4) <small>{full.length}</small>
        </h3>
        {full.length === 0 ? (
          <p className={styles.hint}>
            None in view. Most level tests fail a step: that is the filter working.
          </p>
        ) : (
          <ul>
            {full.map((c) => (
              <li key={`${c.t}${c.levelKind}${c.direction}`}>
                <button
                  type="button"
                  aria-pressed={selected === c}
                  onClick={() => onSelect(selected === c ? null : c)}
                >
                  <span className={c.direction === "long" ? styles.up : styles.down}>
                    {c.direction === "long" ? "▲" : "▼"}
                  </span>
                  <span className={styles.grow}>
                    {c.levelLabel} <small>{time(c.t)}</small>
                  </span>
                  <b
                    className={
                      c.outcome === "win"
                        ? styles.up
                        : c.outcome === "loss"
                          ? styles.down
                          : styles.hint
                    }
                  >
                    {c.outcome === "win" ? "+1R" : c.outcome === "loss" ? "−1R" : "open"}
                  </b>
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
      <section
        className={styles.record}
        title="Share that reached +1R before the stop over the loaded days, with the Wilson 95% range. Break-even is 50%."
      >
        <h3>Record on this coin (past days)</h3>
        <Rec label="4/4 setups" r={data.record} />
        <Rec label="Every touch" r={data.baseline} />
        <p className={styles.hint}>
          Break-even {pct(data.record.breakEven)}. If 4/4 is not clearly above every touch, there is
          no proven edge yet. Observation, not advice.
        </p>
      </section>
      <button type="button" className={styles.learn} onClick={onLearn}>
        Open the full Order Flow page ↗
      </button>
    </aside>
  );
}
