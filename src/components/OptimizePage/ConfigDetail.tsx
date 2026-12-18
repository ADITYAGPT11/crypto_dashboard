import { useState } from "react";
import type { ConfigOut, GroupOut, ResultsOut } from "../../api/schema";
import { useOptimizerConfig } from "../../custom-hooks/useOptimizer";
import { monthDay } from "../../utils/format";
import { colorOf, fmtMetric, inkOn, scaleFor } from "../../utils/optimizer";
import { Tile } from "./Experiments";
import LineChart from "./LineChart";
import MonteCarlo from "./MonteCarlo";
import styles from "./OptimizePage.module.scss";

const money = (v: number) => fmtMetric(v, "$");
const pct = (v: number) => fmtMetric(v, "%");
const tone = (v: number | null | undefined) =>
  v === null || v === undefined ? "" : v > 0 ? styles.up : v < 0 ? styles.down : "";

const REASONS: Record<string, string> = {
  ref: "close beyond reference",
  stop: "ATR stop",
  trail: "ATR trailing stop",
  target: "R:R target",
  end: "still open at the end",
};
const SKIPS: Record<string, string> = {
  coin_busy: "coin already in a position",
  max_positions: "max concurrent positions",
  exposure: "max portfolio exposure",
  open_risk: "max aggregate open risk",
  margin: "not enough free margin",
  ruined: "account below zero",
};

const Groups: React.FC<{ rows: GroupOut[]; first: string }> = ({ rows, first }) => (
  <div className={styles.xs}>
    <table className={styles.tbl}>
      <thead>
        <tr>
          <th>{first}</th>
          <th className={styles.r}>Trades</th>
          <th className={styles.r}>Net</th>
          <th className={styles.r}>Win rate (95%)</th>
          <th className={styles.r}>PF</th>
          <th className={styles.r}>Exp. R</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((g) => (
          <tr key={g.name}>
            <td>{g.name}</td>
            <td className={`${styles.r} ${styles.num}`}>{g.trades}</td>
            <td className={`${styles.r} ${styles.num} ${tone(g.net)}`}>{money(g.net)}</td>
            <td className={`${styles.r} ${styles.num}`}>
              {g.trades
                ? `${g.winRate.toFixed(0)}% (${g.wrLow.toFixed(0)}–${g.wrHigh.toFixed(0)})`
                : "–"}
            </td>
            <td className={`${styles.r} ${styles.num}`}>{g.trades ? g.pf.toFixed(2) : "–"}</td>
            <td className={`${styles.r} ${styles.num}`}>
              {g.trades ? g.expectancyR.toFixed(2) : "–"}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
);

const Body: React.FC<{
  id: string;
  c: ConfigOut;
  results: ResultsOut;
  capital: number;
  onSelect: (i: number) => void;
}> = ({ id, c, results, capital, onSelect }) => {
  const [allTrades, setAllTrades] = useState(false);
  const f = c.figures;
  const g = (k: string) => f[k] ?? null;
  const n = g("trades") ?? 0;
  const monthScale = scaleFor(
    "net_pct",
    "high",
    c.months.map((m) => m.retPct),
  );
  const sens = results.axes
    .map((a) => ({ label: a.label, v: g(`sens_${a.id}`) }))
    .filter((s): s is { label: string; v: number } => s.v !== null);
  const maxSens = Math.max(1e-9, ...sens.map((s) => s.v));
  const trades = allTrades ? [...c.trades].reverse() : [...c.trades].reverse().slice(0, 100);
  return (
    <>
      <div className={styles.tiles}>
        <Tile
          label="Net profit"
          value={money(g("net") ?? 0)}
          sub={pct(g("net_pct") ?? 0)}
          tone={tone(g("net"))}
        />
        <Tile label="Profit factor" value={(g("pf") ?? 0).toFixed(2)} />
        <Tile
          label="Win rate"
          value={`${(g("win_rate") ?? 0).toFixed(1)}%`}
          sub={`95%: ${(g("wr_low") ?? 0).toFixed(0)}–${(g("wr_high") ?? 0).toFixed(0)}% · n ${n}`}
        />
        <Tile label="Max drawdown" value={pct(g("max_dd_pct") ?? 0)} tone={styles.down} />
        <Tile
          label="Expectancy"
          value={money(g("expectancy") ?? 0)}
          sub={`${(g("expectancy_r") ?? 0).toFixed(2)} R / trade`}
        />
        <Tile
          label="Sharpe (daily, ann.)"
          value={(g("sharpe") ?? 0).toFixed(2)}
          sub={`DSR ${fmtMetric(g("dsr"), "%", 0)}`}
        />
        <Tile
          label="Robustness score"
          value={fmtMetric(g("robust"), "", 0)}
          sub="0–100, ranking aid"
        />
        <Tile
          label="Fees · funding"
          value={money(-(g("fees") ?? 0))}
          sub={`funding ${money(g("funding") ?? 0)}`}
        />
      </div>
      {n < results.minTrades && (
        <p className={styles.note}>
          Only {n} trades: too few to tell skill from luck. The robustness score is scaled down
          below {results.minTrades}.
        </p>
      )}

      <div className={styles.grid2} style={{ marginTop: 16 }}>
        <div>
          <h3 className={styles.lbl}>Equity (marked to market)</h3>
          <LineChart
            times={c.times}
            values={c.equity}
            label="Equity"
            format={money}
            base={capital}
            marker={{ time: c.split, label: "out-of-sample →" }}
          />
          <h3 className={styles.lbl}>Drawdown</h3>
          <LineChart
            times={c.times}
            values={c.drawdown}
            label="Drawdown"
            format={pct}
            color="#f47067"
            area
            height={120}
          />
        </div>
        <div>
          <h3 className={styles.lbl}>Portfolio utilisation · margin in use</h3>
          <LineChart
            times={c.times}
            values={c.marginPct}
            label="Margin used % of equity"
            format={pct}
            color="#f0a35e"
            area
            height={120}
          />
          <h3 className={styles.lbl}>Open positions</h3>
          <LineChart
            times={c.times}
            values={c.positions}
            label="Open positions"
            format={(v) => v.toFixed(0)}
            color="#9aa7b4"
            area
            height={100}
          />
          <p className={styles.hint}>
            Average exposure {pct(g("exposure_avg_pct") ?? 0)} of equity · at most{" "}
            {g("positions_max") ?? 0} positions at once · {g("skipped") ?? 0} signals skipped by the
            limits
          </p>
        </div>
      </div>

      <MonteCarlo id={id} index={c.index} capital={capital} />

      <div className={styles.grid2} style={{ marginTop: 16 }}>
        <div>
          <h3 className={styles.lbl}>Robustness · neighbours (one step on one axis)</h3>
          <div className={styles.tiles}>
            <Tile
              label="Profitable neighbours"
              value={fmtMetric(g("nb_profitable_pct"), "%", 0)}
              sub={`of ${g("nb_count") ?? 0}`}
            />
            <Tile
              label="Mean / median"
              value={fmtMetric(g("nb_mean"), "%")}
              sub={`median ${fmtMetric(g("nb_median"), "%")}`}
            />
            <Tile label="Dispersion (sd)" value={fmtMetric(g("nb_dispersion"), "%")} />
            <Tile label="Worst neighbour DD" value={fmtMetric(g("nb_worst_dd"), "%")} />
          </div>
          <div className={styles.xs} style={{ marginTop: 8 }}>
            <table className={styles.tbl}>
              <thead>
                <tr>
                  <th>Change</th>
                  <th className={styles.r}>Net</th>
                  <th className={styles.r}>Max DD</th>
                  <th className={styles.r}>PF</th>
                  <th className={styles.r}>Trades</th>
                  <th className={styles.r}>Robust</th>
                </tr>
              </thead>
              <tbody>
                {c.neighbours.map((nb) => (
                  <tr key={nb.index} className={styles.clickRow} onClick={() => onSelect(nb.index)}>
                    <td>
                      {results.axes.find((a) => a.id === nb.axis)?.label} → <b>{nb.value}</b>
                    </td>
                    <td className={`${styles.r} ${styles.num} ${tone(nb.netPct)}`}>
                      {fmtMetric(nb.netPct, "%")}
                    </td>
                    <td className={`${styles.r} ${styles.num}`}>{fmtMetric(nb.maxDdPct, "%")}</td>
                    <td className={`${styles.r} ${styles.num}`}>{fmtMetric(nb.pf, "", 2)}</td>
                    <td className={`${styles.r} ${styles.num}`}>{fmtMetric(nb.trades, "", 0)}</td>
                    <td className={`${styles.r} ${styles.num}`}>{fmtMetric(nb.robust, "", 0)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <div>
          <h3 className={styles.lbl}>Sensitivity · mean |Δ net| for one step</h3>
          <div className={styles.sens}>
            {sens.map((s) => (
              <div key={s.label} style={{ display: "contents" }}>
                <span className={styles.mute}>{s.label}</span>
                <i style={{ width: `${(s.v / maxSens) * 100}%` }} />
                <span className={`${styles.num} ${styles.r}`}>{s.v.toFixed(1)}%</span>
              </div>
            ))}
          </div>
          <h3 className={styles.lbl} style={{ marginTop: 16 }}>
            In-sample vs out-of-sample
          </h3>
          <table className={styles.tbl}>
            <thead>
              <tr>
                <th />
                <th className={styles.r}>Net</th>
                <th className={styles.r}>PF</th>
                <th className={styles.r}>Max DD</th>
                <th className={styles.r}>Trades</th>
              </tr>
            </thead>
            <tbody>
              {(["is", "oos"] as const).map((k) => (
                <tr key={k}>
                  <td>{k === "is" ? "In-sample" : `Out-of-sample (from ${monthDay(c.split)})`}</td>
                  <td className={`${styles.r} ${styles.num} ${tone(g(`${k}_net_pct`))}`}>
                    {fmtMetric(g(`${k}_net_pct`), "%")}
                  </td>
                  <td className={`${styles.r} ${styles.num}`}>{fmtMetric(g(`${k}_pf`), "", 2)}</td>
                  <td className={`${styles.r} ${styles.num}`}>
                    {fmtMetric(g(`${k}_dd_pct`), "%")}
                  </td>
                  <td className={`${styles.r} ${styles.num}`}>
                    {fmtMetric(g(`${k}_trades`), "", 0)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <h3 className={styles.lbl} style={{ marginTop: 16 }}>
            Market conditions (coin's 30-day change at the signal: bull &gt; +10%, bear &lt; −10%)
          </h3>
          <Groups rows={c.regimes} first="Regime" />
        </div>
      </div>

      <div className={styles.grid2} style={{ marginTop: 16 }}>
        <div>
          <h3 className={styles.lbl}>Long / short</h3>
          <Groups rows={c.sides} first="Side" />
          <h3 className={styles.lbl} style={{ marginTop: 16 }}>
            By coin
          </h3>
          <Groups rows={c.coins} first="Coin" />
        </div>
        <div>
          <h3 className={styles.lbl}>Monthly return</h3>
          <div className={styles.months}>
            {c.months.map((m) => (
              <div
                key={m.month}
                className={styles.month}
                style={{
                  background: colorOf(m.retPct, monthScale),
                  color: inkOn(colorOf(m.retPct, monthScale)),
                }}
                title={`${m.trades} trades closed, ${money(m.pnl)}`}
              >
                <span>{m.month}</span>
                <b>{fmtMetric(m.retPct, "%")}</b>
              </div>
            ))}
          </div>
          <h3 className={styles.lbl} style={{ marginTop: 16 }}>
            Exits
          </h3>
          <p className={styles.hint}>
            {Object.entries(c.reasons)
              .map(([k, v]) => `${REASONS[k] ?? k} ${v}`)
              .join(" · ") || "none"}
          </p>
          {Object.keys(c.skipped).length > 0 && (
            <>
              <h3 className={styles.lbl}>Signals skipped</h3>
              <p className={styles.hint}>
                {Object.entries(c.skipped)
                  .map(([k, v]) => `${SKIPS[k] ?? k} ${v}`)
                  .join(" · ")}
              </p>
            </>
          )}
        </div>
      </div>

      <h3 className={styles.lbl} style={{ marginTop: 16 }}>
        Trades · {c.tradesTotal.toLocaleString()} (newest first
        {c.tradesTotal > c.trades.length ? `, last ${c.trades.length.toLocaleString()} kept` : ""})
      </h3>
      <div className={styles.xs}>
        <table className={styles.tbl}>
          <thead>
            <tr>
              <th>Coin</th>
              <th>Side</th>
              <th>Entry (UTC)</th>
              <th>Exit</th>
              <th className={styles.r}>Entry px</th>
              <th className={styles.r}>Exit px</th>
              <th className={styles.r}>Notional</th>
              <th className={styles.r}>P&amp;L</th>
              <th className={styles.r}>R</th>
              <th className={styles.r}>MFE / MAE R</th>
              <th>Exit by</th>
              <th>Regime</th>
            </tr>
          </thead>
          <tbody>
            {trades.map((t, i) => (
              <tr key={`${t.coin}${t.entryTime}${i}`}>
                <td>{t.coin.replace("-USDT", "")}</td>
                <td className={t.side === "long" ? styles.up : styles.down}>{t.side}</td>
                <td className={styles.num}>{monthDay(t.entryTime, true)}</td>
                <td className={styles.num}>{monthDay(t.exitTime, true)}</td>
                <td className={`${styles.r} ${styles.num}`}>{t.entry.toPrecision(6)}</td>
                <td className={`${styles.r} ${styles.num}`}>{t.exit.toPrecision(6)}</td>
                <td className={`${styles.r} ${styles.num}`}>{money(t.notional)}</td>
                <td className={`${styles.r} ${styles.num} ${tone(t.pnl)}`}>{t.pnl.toFixed(2)}</td>
                <td className={`${styles.r} ${styles.num}`}>{t.r.toFixed(2)}</td>
                <td className={`${styles.r} ${styles.num}`}>
                  {t.mfeR.toFixed(1)} / {t.maeR.toFixed(1)}
                </td>
                <td>{REASONS[t.reason] ?? t.reason}</td>
                <td>{t.regime}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {c.trades.length > 100 && (
        <button
          type="button"
          className={styles.btn}
          onClick={() => setAllTrades((v) => !v)}
          style={{ marginTop: 8 }}
        >
          {allTrades ? "Show 100" : `Show all ${c.trades.length.toLocaleString()}`}
        </button>
      )}
    </>
  );
};

const ConfigDetail: React.FC<{
  id: string;
  index: number;
  results: ResultsOut;
  capital: number;
  onSelect: (i: number) => void;
}> = ({ id, index, results, capital, onSelect }) => {
  const st = useOptimizerConfig(id, index);
  const c = st.data;
  return (
    <section className={styles.card} aria-labelledby="opt-config">
      <div className={styles.cardHead}>
        <h2 id="opt-config">Configuration #{index}</h2>
        {st.loading && <span className={styles.hint}>re-running…</span>}
        <p>
          {c ? c.label : "Re-running this configuration on the experiment's data…"}
          {c && (
            <>
              <br />
              {Object.entries(c.values).map(([k, v]) => (
                <span key={k} className={styles.pill}>
                  {results.axes.find((a) => a.id === k)?.label}: {v}
                </span>
              ))}
            </>
          )}
        </p>
      </div>
      {st.error && <p className={styles.err}>{st.error}</p>}
      {c && c.index === index && (
        <Body id={id} c={c} results={results} capital={capital} onSelect={onSelect} />
      )}
    </section>
  );
};

export default ConfigDetail;
