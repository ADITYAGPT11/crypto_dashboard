import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { ConfirmationOut, OrderflowOut } from "../../api/schema";
import { SimplePanel } from "../OrderFlowPage/Guide";
import SidePanel, { type SideTab } from "../OrderFlowPage/SidePanel";
import { Modal } from "../ChartPage/Modal";
import styles from "./FlowPanel.module.scss";

interface Props {
  symbol: string;
  data: OrderflowOut | null;
  error: string | null;
  price: number | null;
  /** The setup picked in the panel (its level, entry and stop are drawn on the chart). */
  picked: ConfirmationOut | null;
  onPick: (c: ConfirmationOut | null) => void;
  footprint: boolean;
  onFootprint: () => void;
  onClose: () => void;
}

/** What traded at each row today (for the DOM ladder). */
function tradedToday(d: OrderflowOut): Map<number, [number, number]> {
  const m = new Map<number, [number, number]>();
  const lastT = d.bars.length ? d.bars[d.bars.length - 1].t : 0;
  const day = Math.floor(lastT / 86_400_000) * 86_400_000;
  for (const b of d.bars)
    if (b.t >= day)
      for (const [p, bid, ask] of b.rows) {
        const k = Math.floor(p / d.step + 1e-9);
        const v = m.get(k) ?? [0, 0];
        m.set(k, [v[0] + bid, v[1] + ask]);
      }
  return m;
}

/** ⚡ Order Flow on the pattern chart: now, latest test, 4/4 setups, record; Tape / DOM /
 * Signals in a modal; the full workspace one click away. Every answer comes from the engine. */
const FlowPanel: React.FC<Props> = (p) => {
  const navigate = useNavigate();
  const [tools, setTools] = useState<SideTab | null>(null);
  const traded = useMemo(
    () => (p.data && tools ? tradedToday(p.data) : new Map()),
    [p.data, tools],
  );
  return (
    <div className={styles.wrap} aria-label="Order flow">
      <div className={styles.head}>
        <b>⚡ Order Flow</b>
        <button
          type="button"
          aria-pressed={p.footprint}
          onClick={p.onFootprint}
          title="Footprint on the chart: sold × buys per price inside each bar (zoom in for numbers)"
        >
          ▦ Footprint
        </button>
        <button
          type="button"
          onClick={() => setTools("tape")}
          disabled={!p.data}
          title="Tape, DOM and signals"
        >
          Tools
        </button>
        <button
          type="button"
          onClick={() => navigate(`/orderflow/${p.symbol}`)}
          title="Open the full Order Flow workspace (replay, Learn, Pro)"
        >
          ↗
        </button>
        <button type="button" onClick={p.onClose} aria-label="Close order flow panel">
          ✕
        </button>
      </div>
      {p.data ? (
        <SimplePanel
          data={p.data}
          price={p.price}
          selected={p.picked}
          onSelect={p.onPick}
          onLearn={() => navigate(`/orderflow/${p.symbol}`)}
        />
      ) : (
        <div className={styles.state} role="status">
          {p.error
            ? `GreenMTM engine: ${p.error}. Order flow needs the engine (npm start).`
            : "Loading order flow… (the first open of a coin downloads its trade history)"}
        </div>
      )}
      {tools && p.data && (
        <Modal title={`Order flow tools · ${p.symbol}`} onClose={() => setTools(null)} width={520}>
          <div className={styles.tools}>
            <SidePanel
              tab={tools}
              onTab={setTools}
              symbol={p.symbol}
              data={p.data}
              selected={p.picked}
              onSelect={p.onPick}
              focus={null}
              onFocus={() => {}}
              traded={traded}
              price={p.price}
            />
          </div>
        </Modal>
      )}
    </div>
  );
};

export default FlowPanel;
