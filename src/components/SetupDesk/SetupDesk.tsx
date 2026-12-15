import { useMemo } from "react";
import type { AnalysisOut, OccurrenceOut } from "../../api/schema";
import type { CandleInterval } from "../../types/marketData";
import { useFlow } from "../../custom-hooks/useFlow";
import { useForward, useOptions, usePaper, useResearch } from "../../custom-hooks/useAnalysisApi";
import { useNow } from "../../custom-hooks/useNow";
import { patternLabel } from "../../utils/patternLabels";
import { monthDay } from "../../utils/format";
import {
  paperSince,
  paperState,
  paperSummary,
  paperTrades,
  paperVerdict,
} from "../../utils/paperTest";
import {
  confirmationSteps,
  dataChecks,
  evidenceRows,
  flowRows,
  forwardCases,
  forwardRows,
  forwardSince,
  forwardState,
  forwardVerdict,
  levelRows,
  optionRows,
  outcomeText,
  pooledRows,
  pooledSample,
  pooledState,
  setupStatus,
  type ContextRow,
  type Tone,
} from "../../utils/setupDesk";
import styles from "./SetupDesk.module.scss";

export interface DeskSetup {
  occ: OccurrenceOut;
  tf: CandleInterval;
  /** Close time of the confirmation candle. */
  closeTime: number;
}

interface Props {
  symbol: string;
  setup: DeskSetup | null;
  /** The selected setup's analysis (its timeframe): levels, verification, coverage. */
  analysis: AnalysisOut | null;
  analysisError: string | null;
  loading: boolean;
  maxScore: number;
  price: number | null;
  fmt: (v: number) => string;
  candles: number;
  candleSource: string | null;
  liveSource: string | null;
  liveAt: number | null;
  onPatterns: () => void;
}

const TONE: Record<Tone, string> = {
  good: styles.good,
  bad: styles.bad,
  warn: styles.warn,
  neutral: "",
};

const CHECK_ICON = { ok: "✓", warn: "!", bad: "✗" } as const;
const STEP_ICON = { yes: "✓", no: "✗", wait: "…" } as const;

function Rows({ rows }: { rows: ContextRow[] }) {
  return (
    <dl className={styles.kv}>
      {rows.map((r) => (
        <div key={`${r.label}${r.value}`} title={r.hint}>
          <dt>{r.label}</dt>
          <dd className={TONE[r.tone]}>{r.value}</dd>
        </div>
      ))}
    </dl>
  );
}

function Section({
  title,
  hint,
  children,
}: {
  title: string;
  hint?: string;
  children: React.ReactNode;
}) {
  return (
    <section className={styles.section}>
      <h3 title={hint}>{title}</h3>
      {children}
    </section>
  );
}

/**
 * 🧭 Setup Desk: the chart's selected pattern with its double confirmation, what the engine
 * measured about it on this chart, the levels, every venue's flow, the options walls and a check
 * of each data source, in one column. Every rule and number comes from the engine.
 */
const SetupDesk: React.FC<Props> = (p) => {
  const now = useNow(5_000);
  const flow = useFlow(p.symbol);
  const options = useOptions(p.symbol, "all");
  const research = useResearch(p.setup?.tf ?? null);
  const occ = p.setup?.occ ?? null;
  const v = p.analysis?.verification ?? null;
  const evidence = useMemo(
    () => (occ && v ? evidenceRows(v, occ, patternLabel(occ.pattern), p.maxScore) : []),
    [occ, v, p.maxScore],
  );
  const study = research.data;
  const pooled = useMemo(
    () =>
      occ && study && study.state === "ready"
        ? pooledRows(study, occ, patternLabel(occ.pattern))
        : [],
    [occ, study],
  );
  const pooledMsg = pooledState(study ?? null, research.error);
  const fwd = useForward(p.symbol);
  const fwdData = fwd.data ?? null;
  const fwdTf = p.setup?.tf ?? null;
  const fwdRows = useMemo(() => (fwdData ? forwardRows(fwdData, fwdTf) : []), [fwdData, fwdTf]);
  const fwdCases = useMemo(() => (fwdData ? forwardCases(fwdData, patternLabel) : []), [fwdData]);
  const fwdMsg = forwardState(fwdData, fwd.error);
  const pap = usePaper();
  const papData = pap.data ?? null;
  const papMsg = paperState(papData, pap.error);
  const levels = useMemo(
    () => (p.analysis && p.price ? levelRows(p.analysis, p.price, p.fmt) : []),
    [p.analysis, p.price, p.fmt],
  );
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const flowNow = useMemo(() => flowRows(flow.flow), [flow.version]);
  const walls = p.price ? optionRows(options.data ?? null, p.price, p.fmt) : [];
  const checks = dataChecks({
    now,
    candleSource: p.candleSource,
    candles: p.candles,
    analysis: p.analysis,
    analysisError: p.analysisError,
    liveSource: p.liveSource,
    liveAt: p.liveAt ?? 0,
    flow: flow.flow,
    flowError: flow.error ?? (flow.conn === "offline" ? "engine stream offline" : null),
    options: options.data ?? null,
    optionsError: options.error,
    forward: fwdData,
    forwardError: fwd.error,
    paper: papData,
    paperError: pap.error,
  });
  const bad = checks.filter((c) => c.state !== "ok").length;

  return (
    <div className={styles.desk} aria-label="Setup desk">
      {occ && p.setup ? (
        <Section title="Setup">
          <div className={styles.setupHead}>
            <b>
              <span className={occ.direction === "long" ? styles.good : styles.bad}>
                {occ.direction === "long" ? "▲" : "▼"}
              </span>{" "}
              {patternLabel(occ.pattern)}
            </b>
            <span className={styles.chip}>{p.setup.tf}</span>
            <span className={styles.muted}>
              {p.setup.tf === "1d"
                ? monthDay(p.setup.closeTime - 1)
                : monthDay(p.setup.closeTime, true)}
            </span>
            <button type="button" className={styles.link} onClick={p.onPatterns}>
              Change
            </button>
          </div>
          {(() => {
            const st = setupStatus(occ);
            return <div className={`${styles.status} ${TONE[st.tone]}`}>{st.text}</div>;
          })()}
          <ol className={styles.steps}>
            {confirmationSteps(occ, p.maxScore, p.fmt).map((s) => (
              <li key={s.label} className={styles[`step_${s.state}`]}>
                <i aria-hidden="true">{STEP_ICON[s.state]}</i>
                <span>
                  <b>{s.label}</b>
                  <small>{s.detail}</small>
                </span>
              </li>
            ))}
          </ol>
          <div className={styles.tags}>
            {occ.checks.map((c) => (
              <span
                key={c.id}
                className={c.passed ? styles.tagYes : styles.tagNo}
                title={`${c.passed ? "✓" : "✗"} ${c.label}: ${c.detail}`}
              >
                {c.detail}
              </span>
            ))}
          </div>
          {v && (
            <p className={`${styles.after} ${TONE[outcomeText(occ, v).tone]}`}>
              Afterwards: {outcomeText(occ, v).text}
            </p>
          )}
        </Section>
      ) : (
        <Section title="Setup">
          <p className={styles.muted}>
            {p.loading ? "Detecting patterns…" : "No pattern with 3+ checks in this history."}{" "}
            <button type="button" className={styles.link} onClick={p.onPatterns}>
              Patterns
            </button>
          </p>
        </Section>
      )}

      {occ && v && (
        <Section
          title={`Verified on this chart · ${p.setup?.tf ?? ""}`}
          hint="Measured by the engine (analysis/verify.py) on the candles this chart analyses"
        >
          <table className={styles.ev}>
            <thead>
              <tr>
                <th scope="col">Group</th>
                <th scope="col" title="Moved 1 ATR its way before 1 ATR against">
                  Hit
                </th>
                <th scope="col" title="Wilson 95% range">
                  95%
                </th>
                <th scope="col">n</th>
              </tr>
            </thead>
            <tbody>
              {evidence.map((r) => (
                <tr
                  key={r.id}
                  className={r.id === "baseline" ? styles.base : r.mine ? styles.mine : undefined}
                  title={`${r.hint}: ${r.verdict}`}
                >
                  <th scope="row">{r.label}</th>
                  <td className={TONE[r.tone]}>{r.pct}</td>
                  <td>{r.range}</td>
                  <td>{r.record.n}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {(() => {
            const mine = evidence.find((r) => r.id === "pattern");
            return mine ? (
              <p className={`${styles.verdict} ${TONE[mine.tone]}`}>This pattern: {mine.verdict}</p>
            ) : null;
          })()}
          <p className={styles.foot}>
            Hit = price moved {v.moveAtr} ATR the pattern&apos;s way before {v.moveAtr} ATR against
            (within {v.horizon} candles, from the close where it was known). Break-even = 50% plus
            half the {(v.costPct * 100).toFixed(2)}% round-trip cost in ATR (this pattern:{" "}
            {evidence[0] ? `${Math.round(evidence[0].record.breakEven * 100)}%` : "–"}). Sample:
            this coin, {v.candles} candles, no split ({v.open} still open). Past behaviour, not a
            forecast.
          </p>
        </Section>
      )}

      {occ && (
        <Section
          title={`Pooled · every coin · 2 years · ${p.setup?.tf ?? ""}`}
          hint="The same measurement over the 10 research coins, year 1 vs year 2 (research/pooled.py)"
        >
          {pooledMsg ? (
            <p className={styles.muted}>{pooledMsg}</p>
          ) : (
            <>
              <table className={styles.ev}>
                <thead>
                  <tr>
                    <th scope="col">Group</th>
                    <th scope="col" title="Year 1: hit rate · resolved cases">
                      Y1
                    </th>
                    <th scope="col" title="Year 2 (held out): hit rate · resolved cases">
                      Y2
                    </th>
                    <th scope="col" title="Break-even after costs">
                      BE
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {pooled.map((r) => (
                    <tr
                      key={r.id}
                      className={
                        r.id === "baseline" ? styles.base : r.mine ? styles.mine : undefined
                      }
                      title={`${r.title} · ${r.verdict}`}
                    >
                      <th scope="row">{r.label}</th>
                      <td>{r.y1}</td>
                      <td className={TONE[r.tone]}>{r.y2}</td>
                      <td>{r.be}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {pooled[0] && (
                <p className={`${styles.verdict} ${TONE[pooled[0].tone]}`}>
                  This pattern: {pooled[0].verdict}
                </p>
              )}
              {pooled[3] && pooled[3].mine && (
                <p className={`${styles.verdict} ${TONE[pooled[3].tone]}`}>
                  Double confirmed: {pooled[3].verdict}
                </p>
              )}
              {study && <p className={styles.foot}>{pooledSample(study)}</p>}
            </>
          )}
        </Section>
      )}

      <Section
        title={`Forward log · ${fwdData?.alerts === "telegram" ? "alerts on" : "alerts off"}`}
        hint="Every double confirmation, logged when its candle closes and never edited (forward/)"
      >
        {fwdMsg || !fwdData ? (
          <p className={styles.muted}>{fwdMsg}</p>
        ) : (
          <>
            <table className={styles.ev}>
              <thead>
                <tr>
                  <th scope="col">Double confirmed</th>
                  <th scope="col" title="Forward: reached 1 ATR its way first">
                    Hit
                  </th>
                  <th scope="col">95%</th>
                  <th scope="col" title="Resolved (+ logged, not decided yet)">
                    n
                  </th>
                  <th scope="col" title="Pooled backtest, both years">
                    Test
                  </th>
                </tr>
              </thead>
              <tbody>
                {fwdRows.map((r) => (
                  <tr key={r.tf} className={r.mine ? styles.mine : undefined} title={r.title}>
                    <th scope="row">{r.tf}</th>
                    <td className={TONE[r.tone]}>{r.hit}</td>
                    <td>{r.range}</td>
                    <td>{r.n}</td>
                    <td>{r.backtest}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {fwdTf && (
              <p className={`${styles.verdict} ${TONE[forwardVerdict(fwdData, fwdTf).tone]}`}>
                {fwdTf}: {forwardVerdict(fwdData, fwdTf).text}
              </p>
            )}
            {fwdCases.length ? (
              <ul className={styles.cases} aria-label={`Forward cases on ${p.symbol}`}>
                {fwdCases.map((c) => (
                  <li key={c.id} title={c.title}>
                    <i className={TONE[c.tone]} aria-hidden="true">
                      {c.mark}
                    </i>
                    <time>{c.when}</time>
                    <span>{c.text}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className={styles.foot}>No double confirmation on {p.symbol} since the start.</p>
            )}
            <p className={styles.foot}>
              {forwardSince(fwdData)} · {fwdData.symbols.length} coins × {fwdData.tfs.join(" ")}.
              Logged as the follow-through candle closes; the database refuses edits. Consistent =
              the backtest&apos;s rate sits inside the forward 95% range; judged from n{" "}
              {fwdData.minN}.
            </p>
          </>
        )}
      </Section>

      <Section
        title={`Paper test · 4h trend · ${papData?.alerts === "telegram" ? "alerts on" : "alerts off"}`}
        hint="A $1,000 paper account trading the 4h trend rule live, never executed (forward/paper.py)"
      >
        {papMsg || !papData ? (
          <p className={styles.muted}>{papMsg}</p>
        ) : (
          <>
            <Rows rows={paperSummary(papData)} />
            <p className={`${styles.verdict} ${TONE[paperVerdict(papData).tone]}`}>
              {paperVerdict(papData).text}
            </p>
            {papData.trades.length ? (
              <ul className={styles.paperTrades} aria-label="Paper trades">
                {paperTrades(papData).map((t) => (
                  <li key={t.key} title={t.title}>
                    <time>{t.when}</time>
                    <span>{t.text}</span>
                    <b className={TONE[t.tone]}>{t.result}</b>
                  </li>
                ))}
              </ul>
            ) : (
              <p className={styles.foot}>No paper trade yet: waiting for the rule on any coin.</p>
            )}
            <p className={styles.foot}>
              {paperSince(papData)}. {papData.ruleText}. Risk {Math.round(papData.risk * 100)}% of
              the account a trade, every signal with one open trade per coin, stops after{" "}
              {papData.maxTrades} trades. Fees and slippage in, funding not. Paper only: no order is
              placed.
            </p>
          </>
        )}
      </Section>

      {levels.length > 0 && (
        <Section title="Levels now" hint="Intact zones and order blocks from the engine">
          <Rows rows={levels} />
        </Section>
      )}

      <Section
        title="Order flow · last hour"
        hint="Every venue the engine collects (Binance, OKX, Bybit, Coinbase, Delta)"
      >
        {flowNow.length ? (
          <Rows rows={flowNow} />
        ) : (
          <p className={styles.muted}>
            {flow.error ? `Engine: ${flow.error}` : "Waiting for the engine's flow…"}
          </p>
        )}
      </Section>

      {walls.length > 0 && (
        <Section title="Options walls" hint="Open interest by strike, every venue, all expiries">
          <Rows rows={walls} />
        </Section>
      )}

      <Section
        title={bad ? `Data check · ${bad} to look at` : "Data check · all live"}
        hint="Where every number above comes from and how fresh it is"
      >
        <ul className={styles.checks}>
          {checks.map((c) => (
            <li key={c.label} className={styles[`check_${c.state}`]}>
              <i aria-hidden="true">{CHECK_ICON[c.state]}</i>
              <b>{c.label}</b>
              <span>{c.detail}</span>
            </li>
          ))}
        </ul>
      </Section>
      <p className={styles.disclaimer}>
        Observations and measured records, not advice. You decide the trade.
      </p>
    </div>
  );
};

export default SetupDesk;
