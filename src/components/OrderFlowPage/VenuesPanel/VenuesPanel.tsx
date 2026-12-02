import type { FlowConn } from "../../../services/FlowService";
import { liqTotals } from "../../../utils/derivatives";
import { median, VENUE_NAME, venueRows, type FlowState } from "../../../utils/flowFeed";
import { compact } from "../../../utils/orderflowView";
import styles from "./VenuesPanel.module.scss";

const HOUR = 3_600_000;
const usd = (x: number) => `${x < 0 ? "−" : "+"}$${compact(Math.abs(x))}`;
const pct = (x: number | null) => (x === null ? "–" : `${Math.round(x * 100)}%`);
const ms = (x: number | null | undefined) =>
  x === null || x === undefined ? "–" : `${Math.round(x)}`;

/** Every exchange side by side: the last hour's taker flow per market, open interest, funding,
 * liquidations, feed health and latency. All of it collected by the engine (`feeds/`). */
const VenuesPanel: React.FC<{ flow: FlowState; conn: FlowConn; until: number }> = ({
  flow,
  conn,
  until,
}) => {
  const end = until || flow.asOf;
  const { rows, perp, spot } = venueRows(flow.minutes.values(), end);
  const liqs = flow.liqs.filter((l) => l.t >= end - HOUR && l.t < end);
  const order = flow.venues.map((v) => v.venue);
  const sorted = [...rows].sort(
    (a, b) => order.indexOf(a.venue) - order.indexOf(b.venue) || (a.market === "FUT" ? -1 : 1),
  );
  const lagTotal = median(flow.lagTotal);
  const lagEngine = median(flow.lagEngine);
  return (
    <div className={styles.panel}>
      <table className={styles.flow}>
        <caption>Last hour · taker flow (USD)</caption>
        <thead>
          <tr>
            <th>Venue</th>
            <th>Δ</th>
            <th title="Share of the volume bought by market orders">Buys</th>
            <th title="Delta of the venue's biggest 1% of orders">Big Δ</th>
            <th>Volume</th>
          </tr>
        </thead>
        <tbody>
          {sorted.map((r) => (
            <tr key={`${r.venue}${r.market}`}>
              <td>
                {VENUE_NAME[r.venue]} <small>{r.market === "FUT" ? "perp" : "spot"}</small>
              </td>
              <td className={r.delta >= 0 ? styles.up : styles.down}>{usd(r.delta)}</td>
              <td>{pct(r.buyShare)}</td>
              <td className={r.bigDelta >= 0 ? styles.up : styles.down}>{usd(r.bigDelta)}</td>
              <td className={styles.mute}>${compact(r.volume)}</td>
            </tr>
          ))}
          {[perp, spot].map((t) =>
            t.venues ? (
              <tr key={t.market} className={styles.total}>
                <td>
                  All {t.market === "FUT" ? "perps" : "spot"} <small>{t.venues}</small>
                </td>
                <td className={t.delta >= 0 ? styles.up : styles.down}>{usd(t.delta)}</td>
                <td>{pct(t.buyShare)}</td>
                <td className={t.bigDelta >= 0 ? styles.up : styles.down}>{usd(t.bigDelta)}</td>
                <td className={styles.mute}>${compact(t.volume)}</td>
              </tr>
            ) : null,
          )}
          {!sorted.length && (
            <tr>
              <td colSpan={5} className={styles.mute}>
                {conn === "offline" ? "Engine not reachable." : "Waiting for trades…"}
              </td>
            </tr>
          )}
        </tbody>
      </table>

      <table className={styles.flow}>
        <caption>Positioning and health</caption>
        <thead>
          <tr>
            <th>Venue</th>
            <th>OI</th>
            <th title="Current funding rate per period (percent)">Funding</th>
            <th title="Liquidated in the last hour: longs / shorts">Liqs 1h</th>
            <th title="Exchange event → engine, median / 95th percentile, ms">ms</th>
          </tr>
        </thead>
        <tbody>
          {flow.venues.map((v) => {
            const l = liqTotals(
              liqs
                .filter((x) => x.venue === v.venue)
                .map((x) => ({ t: x.t, price: x.px, usd: x.usd, side: x.side, ex: x.venue })),
              end - HOUR,
            );
            const oi = flow.oi.get(v.venue)?.usd ?? v.oiUsd;
            const fu = flow.funding.get(v.venue)?.pct ?? v.fundingPct;
            const down = v.feeds.filter((f) => f.state !== "live");
            return (
              <tr key={v.venue}>
                <td
                  title={v.feeds
                    .map((f) => `${f.name}: ${f.state}${f.error ? ` (${f.error})` : ""}`)
                    .join("\n")}
                >
                  <i
                    className={
                      down.length === 0
                        ? styles.dotLive
                        : down.length < v.feeds.length
                          ? styles.dotPart
                          : styles.dotDown
                    }
                  />
                  {VENUE_NAME[v.venue]}
                </td>
                <td>{oi ? `$${compact(oi)}` : "–"}</td>
                <td
                  className={
                    fu === null || fu === undefined
                      ? styles.mute
                      : fu >= 0
                        ? styles.up
                        : styles.down
                  }
                >
                  {fu === null || fu === undefined ? "–" : `${fu >= 0 ? "+" : ""}${fu.toFixed(4)}%`}
                </td>
                <td>
                  {l.long + l.short > 0 ? (
                    <>
                      <span className={styles.down}>${compact(l.long)}</span> /{" "}
                      <span className={styles.up}>${compact(l.short)}</span>
                    </>
                  ) : (
                    <span className={styles.mute}>–</span>
                  )}
                </td>
                <td className={styles.mute}>
                  {ms(v.latencyP50)} / {ms(v.latencyP95)}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>

      <p className={styles.foot}>
        Delay to this page (median): {ms(lagTotal)} ms from the exchange, {ms(lagEngine)} ms from
        the engine{flow.dropped ? ` · ${flow.dropped} events dropped (page too slow)` : ""}.
        Includes clock differences between the exchange and this computer. Coinbase has no
        perpetuals; Delta has no spot or public liquidations; Binance liquidations are at most one
        per second (its own rule), so they are a floor. Sums use USD notional.
      </p>
    </div>
  );
};

export default VenuesPanel;
