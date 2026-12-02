import { useEffect, useMemo, useState } from "react";
import type { ConfirmationOut, FlowSignalOut, OrderflowOut, RecordOut } from "../../api/schema";
import { TradeService } from "../../services/TradeService";
import { MarketDataService } from "../../services/MarketDataService";
import type { TradeEvent } from "../../types/marketData";
import type { BookSample } from "../../utils/liquidityHeatmap";
import { useLiquidity } from "../../custom-hooks/useLiquidity";
import { useNow } from "../../custom-hooks/useNow";
import { compact, groupTape, tapeSpeed, type TapeOrder } from "../../utils/orderflowView";
import { SIGNAL_NAME } from "./drawOrderflow";
import { LatestTestCard, NowCard } from "./Guide";
import styles from "./OrderFlowPage.module.scss";

export type SideTab = "confirm" | "signals" | "tape" | "dom";

const STEP_SHORT = { context: "C", arrival: "A", reaction: "R", invalidation: "I" } as const;
const STEP_NAME = {
  context: "Context",
  arrival: "Arrival",
  reaction: "Reaction",
  invalidation: "Invalidation",
} as const;

const pct = (x: number) => `${Math.round(x * 100)}%`;
const time = (ms: number) => new Date(ms).toISOString().slice(5, 16).replace("T", " ");

function RecordLine({ label, r }: { label: string; r: RecordOut }) {
  return (
    <div className={styles.rec}>
      <span>{label}</span>
      <b>{r.n ? pct(r.wins / r.n) : "–"}</b>
      <span className={styles.mute}>{r.n ? `${pct(r.low)}–${pct(r.high)} · n ${r.n}` : "n 0"}</span>
    </div>
  );
}

export function ConfirmTab(p: {
  data: OrderflowOut;
  price: number | null;
  selected: ConfirmationOut | null;
  onSelect: (c: ConfirmationOut | null) => void;
}) {
  // Most touches fail a step: show confirmed setups first, every touch on request.
  const [onlyFull, setOnlyFull] = useState(true);
  const items = [...p.data.confirmations]
    .filter((c) => !onlyFull || c.score === 4)
    .sort((a, b) => b.t - a.t);
  return (
    <div className={styles.tabBody}>
      <NowCard data={p.data} price={p.price} />
      <LatestTestCard data={p.data} onShow={(c) => p.onSelect(c)} />
      <div className={styles.model}>
        <b>Context → Arrival → Reaction → Invalidation</b>
        <p>Any step failing ends it. A bounce is not a reaction.</p>
      </div>
      <div
        className={styles.recBox}
        title="Share reaching +1R before the stop, Wilson 95% range. Break-even 50%. Past observation over the loaded days, not a forecast."
      >
        <RecordLine label="4/4 confirmed" r={p.data.record} />
        <RecordLine label="Every touch" r={p.data.baseline} />
        <div className={styles.mute}>
          Reached +1R before the stop · break-even {pct(p.data.record.breakEven)} · past days only
        </div>
      </div>
      <label className={styles.check}>
        <input type="checkbox" checked={!onlyFull} onChange={() => setOnlyFull((v) => !v)} /> Show
        every touch ({p.data.confirmations.length}), not only 4/4
      </label>
      <ul className={styles.list}>
        {items.map((c) => {
          const on = p.selected === c;
          return (
            <li key={`${c.t}${c.levelKind}${c.levelPrice}${c.direction}`}>
              <button
                type="button"
                className={on ? styles.rowOn : styles.row}
                onClick={() => p.onSelect(on ? null : c)}
              >
                <span className={c.direction === "long" ? styles.up : styles.down}>
                  {c.direction === "long" ? "▲" : "▼"}
                </span>
                <span className={styles.rowMain}>
                  <b>{c.levelLabel}</b> <span className={styles.mute}>{c.levelPrice}</span>
                  <small>{time(c.t)}</small>
                </span>
                <span className={styles.steps}>
                  {c.checks.map((k, i) => (
                    <i
                      key={k.id}
                      className={
                        k.passed ? styles.stepOk : i === c.score ? styles.stepNo : styles.stepOff
                      }
                      title={`${STEP_NAME[k.id]}: ${k.detail}`}
                    >
                      {STEP_SHORT[k.id]}
                    </i>
                  ))}
                </span>
                <span
                  className={
                    c.outcome === "win"
                      ? styles.up
                      : c.outcome === "loss"
                        ? styles.down
                        : styles.mute
                  }
                >
                  {c.score === 4
                    ? c.outcome === "win"
                      ? "+1R"
                      : c.outcome === "loss"
                        ? "−1R"
                        : "open"
                    : `${c.score}/4`}
                </span>
              </button>
              {on && (
                <ol className={styles.detail}>
                  {c.checks.map((k) => (
                    <li key={k.id} className={k.passed ? styles.up : styles.down}>
                      <b>
                        {k.passed ? "✓" : "✗"} {STEP_NAME[k.id]}
                      </b>{" "}
                      <span>{k.detail}</span>
                    </li>
                  ))}
                  {c.entry !== null && (
                    <li className={styles.mute}>
                      Entry {c.entry} · stop {c.stop}: observation, you decide the trade.
                    </li>
                  )}
                </ol>
              )}
            </li>
          );
        })}
        {items.length === 0 && (
          <li className={styles.empty}>
            {onlyFull
              ? "No confirmed (4/4) setup in view. Most touches fail a step: that is the filter working."
              : "No level touched in view yet."}
          </li>
        )}
      </ul>
    </div>
  );
}

export function SignalsTab(p: {
  signals: FlowSignalOut[];
  focus: number | null;
  onFocus: (t: number) => void;
}) {
  const [kind, setKind] = useState<FlowSignalOut["kind"] | "all">("all");
  const list = [...p.signals]
    .filter((s) => (kind === "all" ? s.kind !== "stackedImbalance" : s.kind === kind))
    .sort((a, b) => b.known - a.known);
  return (
    <div className={styles.tabBody}>
      <select
        className={styles.select}
        value={kind}
        onChange={(e) => setKind(e.target.value as typeof kind)}
      >
        <option value="all">All (no stacks)</option>
        {(Object.keys(SIGNAL_NAME) as FlowSignalOut["kind"][]).map((k) => (
          <option key={k} value={k}>
            {SIGNAL_NAME[k]}
          </option>
        ))}
      </select>
      <ul className={styles.list}>
        {list.map((s) => (
          <li key={`${s.kind}${s.direction}${s.t}${s.price}`}>
            <button
              type="button"
              className={p.focus === s.t ? styles.rowOn : styles.row}
              onClick={() => p.onFocus(s.t)}
            >
              <span className={s.direction === "long" ? styles.up : styles.down}>
                {s.direction === "long" ? "▲" : "▼"}
              </span>
              <span className={styles.rowMain}>
                <b>{SIGNAL_NAME[s.kind]}</b>
                <small>{time(s.t)}</small>
                <span className={styles.sigDetail}>{s.detail}</span>
              </span>
            </button>
          </li>
        ))}
        {list.length === 0 && <li className={styles.empty}>Nothing detected in view.</li>}
      </ul>
    </div>
  );
}

/** Smart Tape: prints of one taker order merged, a size filter, tape speed. */
export function TapeTab({ symbol }: { symbol: string }) {
  const [trades, setTrades] = useState<TradeEvent[]>([]);
  const [minQ, setMinQ] = useState(0);
  const now = useNow(1_000);
  useEffect(() => {
    MarketDataService.getInstance().startMarketData(symbol);
    const svc = TradeService.getInstance();
    const buf: TradeEvent[] = [...svc.getTrades("BINANCE", "FUT", symbol)];
    let dirty = true;
    const off = svc.subscribe("BINANCE", "FUT", symbol, (t) => {
      buf.push(t);
      if (buf.length > 5000) buf.splice(0, buf.length - 5000);
      dirty = true;
    });
    const timer = setInterval(() => {
      if (!dirty) return;
      dirty = false;
      setTrades([...buf]);
    }, 300);
    return () => {
      off();
      clearInterval(timer);
    };
  }, [symbol]);
  const orders = useMemo(() => groupTape(trades), [trades]);
  const sizes = useMemo(() => orders.map((o) => o.qty).sort((a, b) => a - b), [orders]);
  const p90 = sizes.length ? sizes[Math.floor(sizes.length * 0.9)] : 0;
  const speed = tapeSpeed(orders, now);
  const slow = tapeSpeed(orders, now, 120_000);
  const fast = speed.perSec > 2 * Math.max(slow.perSec, 0.01);
  const shown: TapeOrder[] = orders.filter((o) => o.qty >= minQ).slice(0, 200);
  return (
    <div className={styles.tabBody}>
      <div className={styles.speed}>
        <span className={fast ? styles.warn : undefined}>
          {speed.perSec.toFixed(1)} orders/s{fast ? " · fast tape" : ""}
        </span>
        <span>{compact(speed.volPerSec)}/s</span>
        <span className={speed.buyShare >= 0.5 ? styles.up : styles.down}>
          {pct(speed.buyShare)} bought
        </span>
      </div>
      <div className={styles.filter}>
        Min size
        {[0, p90].map((q, k) => (
          <button
            key={k}
            type="button"
            className={minQ === q ? styles.chipOn : styles.chip}
            onClick={() => setMinQ(q)}
          >
            {k === 0 ? "All" : `≥ ${compact(q)} (top 10%)`}
          </button>
        ))}
      </div>
      <table className={styles.tape}>
        <tbody>
          {shown.map((o, k) => (
            <tr key={`${o.time}${k}`} className={o.sell ? styles.tSell : styles.tBuy}>
              <td>{new Date(o.time).toISOString().slice(11, 19)}</td>
              <td>{o.price}</td>
              <td className={o.qty >= p90 ? styles.big : undefined}>{compact(o.qty)}</td>
              <td className={styles.mute}>{o.fills > 1 ? `${o.fills} fills` : ""}</td>
            </tr>
          ))}
          {shown.length === 0 && (
            <tr>
              <td colSpan={4} className={styles.empty}>
                Waiting for trades from Binance…
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

/** DOM ladder: resting liquidity of Binance + OKX + Delta perpetuals (USD per price band, from
 * the heatmap's live books) and what traded in each band today (sold x bought). */
export function DomTab({
  symbol,
  traded,
  step,
}: {
  symbol: string;
  traded: Map<number, [number, number]>;
  step: number;
}) {
  const liq = useLiquidity(symbol);
  return (
    <DomLadder
      sample={liq.samples[liq.samples.length - 1] ?? null}
      feeds={Object.entries(liq.feeds)
        .map(([ex, f]) => `${ex} ${f.state}`)
        .join(" · ")}
      traded={traded}
      step={step}
    />
  );
}

/** The ladder itself, from any combined book sample (browser books or the engine's). */
export function DomLadder({
  sample: last,
  feeds,
  traded,
  step,
  footer,
}: {
  sample: BookSample | null;
  /** One line naming each exchange's book state. */
  feeds: string;
  traded: Map<number, [number, number]>;
  step: number;
  footer?: React.ReactNode;
}) {
  if (!last)
    return (
      <div className={styles.empty}>
        Connecting to the order books…
        <br />
        {feeds}
      </div>
    );
  const bucket = last.bucket;
  const mid = Math.floor(last.mid / bucket);
  const tradedBy = new Map<number, [number, number]>();
  for (const [row, [b, a]] of traded) {
    const k = Math.floor((row * step) / bucket + 1e-9);
    const v = tradedBy.get(k) ?? [0, 0];
    tradedBy.set(k, [v[0] + b, v[1] + a]);
  }
  const N = 14;
  const rows: { k: number; bid: number; ask: number }[] = [];
  for (let k = mid + N; k >= mid - N; k--)
    rows.push({ k, bid: last.bids.get(k) ?? 0, ask: last.asks.get(k) ?? 0 });
  const maxQ = Math.max(...rows.map((r) => Math.max(r.bid, r.ask)), 1e-12);
  const dec = Math.max(0, Math.min(10, -Math.floor(Math.log10(bucket)) + 1));
  return (
    <div className={styles.tabBody}>
      <table className={styles.dom}>
        <thead>
          <tr>
            <th>Bids $</th>
            <th>Price</th>
            <th>Asks $</th>
            <th title="Traded today in this band: sold x bought (base units)">Traded</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => {
            const tr = tradedBy.get(r.k);
            return (
              <tr key={r.k} className={r.k === mid ? styles.domMid : undefined}>
                <td className={styles.tdBar}>
                  {r.bid > 0 && (
                    <i style={{ width: `${(r.bid / maxQ) * 100}%` }} className={styles.barBid} />
                  )}
                  {r.bid > 0 ? compact(r.bid) : ""}
                </td>
                <td className={r.k > mid ? styles.down : r.k < mid ? styles.up : undefined}>
                  {(r.k * bucket).toFixed(dec)}
                </td>
                <td className={styles.tdBar}>
                  {r.ask > 0 && (
                    <i style={{ width: `${(r.ask / maxQ) * 100}%` }} className={styles.barAsk} />
                  )}
                  {r.ask > 0 ? compact(r.ask) : ""}
                </td>
                <td className={styles.mute}>{tr ? `${compact(tr[0])}x${compact(tr[1])}` : ""}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      {footer}
      <p className={styles.mute}>
        {feeds} · band {bucket}. Visible orders can be pulled or spoofed: context, not a signal.
      </p>
    </div>
  );
}

const SidePanel: React.FC<{
  tab: SideTab;
  onTab: (t: SideTab) => void;
  symbol: string;
  data: OrderflowOut;
  selected: ConfirmationOut | null;
  onSelect: (c: ConfirmationOut | null) => void;
  focus: number | null;
  onFocus: (t: number) => void;
  traded: Map<number, [number, number]>;
  price: number | null;
}> = (p) => (
  <aside className={styles.side}>
    <div className={styles.tabs} role="tablist">
      {(
        [
          ["confirm", "Confirm"],
          ["signals", "Signals"],
          ["tape", "Tape"],
          ["dom", "DOM"],
        ] as const
      ).map(([id, label]) => (
        <button
          key={id}
          type="button"
          role="tab"
          aria-selected={p.tab === id}
          onClick={() => p.onTab(id)}
        >
          {label}
        </button>
      ))}
    </div>
    {p.tab === "confirm" && (
      <ConfirmTab data={p.data} price={p.price} selected={p.selected} onSelect={p.onSelect} />
    )}
    {p.tab === "signals" && (
      <SignalsTab signals={p.data.signals} focus={p.focus} onFocus={p.onFocus} />
    )}
    {p.tab === "tape" && <TapeTab symbol={p.symbol} />}
    {p.tab === "dom" && <DomTab symbol={p.symbol} traded={p.traded} step={p.data.step} />}
  </aside>
);

export default SidePanel;
