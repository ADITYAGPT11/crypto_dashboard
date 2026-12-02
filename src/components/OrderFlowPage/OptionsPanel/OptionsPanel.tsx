import { Fragment, useEffect, useRef } from "react";
import type { OptionsOut, RecordOut, WallRecordOut } from "../../../api/schema";
import { price } from "../../../utils/format";
import { compact } from "../../../utils/orderflowView";
import { fromSpot, strikeLadder, WALL_EXPIRIES, type WallExpiry } from "../../../utils/optionWalls";
import styles from "./OptionsPanel.module.scss";

const VENUE: Record<OptionsOut["venues"][number]["venue"], string> = {
  DERIBIT: "Deribit",
  OKX: "OKX",
  BYBIT: "Bybit",
  DELTA: "Delta",
};
const STATE_TEXT = { live: "live", none: "no options", error: "error", connecting: "…" } as const;
const usd = (x: number) => `$${compact(x)}`;
const when = (ms: number) =>
  new Date(ms)
    .toUTCString()
    .slice(5, 22)
    .replace(/ \d{4}/, "");

/** Fewer resolved touches than this: the rate is shown but called too early to read. */
const MIN_N = 30;
const rate = (r: RecordOut) =>
  r.n
    ? `${Math.round((r.wins / r.n) * 100)}% (${Math.round(r.low * 100)}–${Math.round(r.high * 100)}%) · n ${r.n}`
    : "n 0";

interface Props {
  data: OptionsOut | null;
  record: WallRecordOut | null;
  error: string | null;
  expiry: WallExpiry;
  onExpiry: (e: WallExpiry) => void;
}

/** Options tab: the call / put walls, open interest by strike and each venue's share. All of it
 * from the engine (`/api/v1/options`, every venue polled once a minute). */
const OptionsPanel: React.FC<Props> = ({ data, record, error, expiry, onExpiry }) => {
  const spot = data?.spot ?? null;
  const ladder = strikeLadder(data?.strikes ?? [], spot);
  const spotAt = spot === null ? -1 : ladder.rows.findIndex((r) => r.strike < spot);
  const bar = (x: number) => `${ladder.max ? Math.max(1, (x / ladder.max) * 100) : 0}%`;
  const listed = data?.venues.some((v) => v.state === "live");
  // Open the ladder at spot (once per coin and window), not at its highest strike.
  const spotRef = useRef<HTMLTableRowElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);
  const centred = useRef("");
  const view = `${data?.symbol}|${expiry}`;
  useEffect(() => {
    const row = spotRef.current;
    const panel = panelRef.current;
    if (!row || !panel || centred.current === view) return;
    centred.current = view;
    // Only the panel scrolls (scrollIntoView would move the page too).
    const dy = row.getBoundingClientRect().top - panel.getBoundingClientRect().top;
    panel.scrollTop += dy - panel.clientHeight / 2;
  });
  return (
    <div className={styles.panel} ref={panelRef}>
      <div className={styles.seg} role="group" aria-label="Expiries">
        {WALL_EXPIRIES.map(([id, label, tip]) => (
          <button
            key={id}
            type="button"
            aria-pressed={expiry === id}
            onClick={() => onExpiry(id)}
            title={tip}
          >
            {label}
          </button>
        ))}
      </div>

      {!data ? (
        <p className={styles.mute}>{error ? `GreenMTM engine: ${error}` : "Loading options…"}</p>
      ) : !listed || spot === null ? (
        <p className={styles.mute}>
          {data.venues.every((v) => v.state === "none" || v.state === "error")
            ? `No listed options for ${data.base} on Deribit, OKX, Bybit or Delta.`
            : "Waiting for the first poll…"}
        </p>
      ) : (
        <>
          <div className={styles.walls}>
            {(
              [
                ["Call wall", data.callWall, data.callWallUsd, styles.call],
                ["Put wall", data.putWall, data.putWallUsd, styles.put],
              ] as const
            ).map(([name, k, oi, cls]) => (
              <div key={name} className={`${styles.wall} ${cls}`}>
                <span>{name}</span>
                <b>{k === null || k === undefined ? "–" : price(k)}</b>
                <small>
                  {k === null || k === undefined ? "" : fromSpot(k, spot)} · {usd(oi)} OI
                </small>
              </div>
            ))}
          </div>
          <p className={styles.meta}>
            Spot {price(spot)} · P/C{" "}
            <b title="Put open interest ÷ call open interest in this window">
              {data.putCall === null || data.putCall === undefined ? "–" : data.putCall.toFixed(2)}
            </b>{" "}
            · {usd(data.callUsd + data.putUsd)} OI
            {data.nextExpiry ? ` · next expiry ${when(data.nextExpiry)} UTC` : ""}
          </p>

          <table className={styles.ladder}>
            <caption>Open interest by strike (±20% of spot)</caption>
            <thead>
              <tr>
                <th className={styles.put}>Puts</th>
                <th>Strike</th>
                <th className={styles.call}>Calls</th>
              </tr>
            </thead>
            <tbody>
              {ladder.rows.map((r, i) => (
                <Fragment key={r.strike}>
                  {i === spotAt && (
                    <tr className={styles.spot} ref={spotRef}>
                      <td colSpan={3}>spot {price(spot)}</td>
                    </tr>
                  )}
                  <tr
                    className={
                      r.strike === data.callWall || r.strike === data.putWall
                        ? styles.isWall
                        : undefined
                    }
                    title={`${price(r.strike)}: calls ${usd(r.callUsd)}, puts ${usd(r.putUsd)}`}
                  >
                    <td>
                      <i className={styles.barPut} style={{ width: bar(r.putUsd) }} />
                    </td>
                    <td className={styles.k}>
                      {price(r.strike)}
                      {r.strike === data.callWall && <em className={styles.call}> C</em>}
                      {r.strike === data.putWall && <em className={styles.put}> P</em>}
                    </td>
                    <td>
                      <i className={styles.barCall} style={{ width: bar(r.callUsd) }} />
                    </td>
                  </tr>
                </Fragment>
              ))}
            </tbody>
          </table>
        </>
      )}

      {data && (
        <table className={styles.venues}>
          <caption>Venues (window: {WALL_EXPIRIES.find((e) => e[0] === expiry)?.[1]})</caption>
          <thead>
            <tr>
              <th>Venue</th>
              <th>Calls</th>
              <th>Puts</th>
              <th>Share</th>
            </tr>
          </thead>
          <tbody>
            {data.venues.map((v) => {
              const total = data.callUsd + data.putUsd;
              return (
                <tr key={v.venue} title={v.error ?? undefined}>
                  <td>
                    <i className={styles[`dot_${v.state}`]} />
                    {VENUE[v.venue]} {v.state !== "live" && <small>{STATE_TEXT[v.state]}</small>}
                  </td>
                  <td>{v.state === "live" ? usd(v.callUsd) : "–"}</td>
                  <td>{v.state === "live" ? usd(v.putUsd) : "–"}</td>
                  <td className={styles.mute}>
                    {v.state === "live" && total
                      ? `${Math.round(((v.callUsd + v.putUsd) / total) * 100)}%`
                      : "–"}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}

      {record && (
        <table className={styles.venues}>
          <caption title="5m bars. A touch = price comes within 0.1 ATR of the wall known at that moment. Held = it then moves 1 ATR back away first; broke = 1 ATR through first (a bar doing both = broke). Control = the same rule at every other round price. Break-even 50%: same distance either way.">
            Record at the walls (held 1 ATR before breaking 1 ATR)
          </caption>
          <tbody>
            <tr>
              <td>Walls</td>
              <td>{rate(record.walls)}</td>
            </tr>
            <tr>
              <td className={styles.call}>Call walls</td>
              <td>{rate(record.call)}</td>
            </tr>
            <tr>
              <td className={styles.put}>Put walls</td>
              <td>{rate(record.put)}</td>
            </tr>
            <tr>
              <td>Other round levels</td>
              <td className={styles.mute}>{rate(record.controls)}</td>
            </tr>
          </tbody>
        </table>
      )}
      {record && (
        <p className={styles.meta}>
          {record.walls.n < MIN_N ? (
            <b>
              Too early to read: n {record.walls.n} of at least {MIN_N}.{" "}
            </b>
          ) : null}
          Break-even 50% · {record.open} unresolved ·{" "}
          {record.since
            ? `recorded since ${when(record.since)} UTC (${(((record.until ?? record.since) - record.since) / 86_400_000).toFixed(1)} days)`
            : "no walls recorded yet"}
          . Venues keep no history of open interest by strike, so the record grows only while the
          engine runs (npm start).
        </p>
      )}

      <p className={styles.foot}>
        Call wall = the strike at or above spot with the most call open interest; put wall = at or
        below spot with the most puts. Open interest is <b>observed</b> (exchange data, every
        minute). Reading a wall as resistance or support assumes dealers hedge those options; who is
        long or short them can't be seen, so that part is an <b>estimate, not a forecast</b>. Walls
        move, and a broken wall can speed a move up. On the chart, a wall is drawn only where the
        engine recorded it.
      </p>
    </div>
  );
};

export default OptionsPanel;
