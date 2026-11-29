import { useEffect } from "react";
import styles from "./OrderFlowPage.module.scss";

/** The page in five plain steps (poxisFX's order: context first, footprint second). */
const HowToUse: React.FC<{ onClose: () => void }> = ({ onClose }) => {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);
  return (
    <div
      className={styles.helpBackdrop}
      onMouseDown={(e) => e.target === e.currentTarget && onClose()}
    >
      <div
        className={styles.help}
        role="dialog"
        aria-modal="true"
        aria-label="How to use Order Flow"
      >
        <div className={styles.helpHead}>
          <b>How to use Order Flow</b>
          <button type="button" onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>
        <ol>
          <li>
            <b>Pick a coin and bars.</b> 🔍 or just type. Start with <b>5m</b>. The first time, wait
            for the download card to finish.
          </li>
          <li>
            <b>Read the context.</b> Bottom-left says <b>Balance</b> or <b>Imbalance ↑/↓</b>. Lines:
            <span className={styles.helpKey}>
              <i style={{ background: "#f0a35e" }} />
              pPOC yesterday's busiest price
            </span>
            <span className={styles.helpKey}>
              <i style={{ background: "#2962ff" }} />
              pVAH / pVAL yesterday's value edges
            </span>
            <span className={styles.helpKey}>
              <i style={{ background: "#a487f2" }} />
              cPOC 10-day busiest price
            </span>
            Balance → fade the edges toward the POC. Imbalance → only trade with the move.
          </li>
          <li>
            <b>Wait for price to reach a line.</b> Nothing in the middle of nowhere.
          </li>
          <li>
            <b>Watch the reaction at the line.</b> Letters under / over bars: <b>A</b> absorption
            (heavy selling, price won't drop), <b>E</b> exhaustion (push ran out), <b>T</b> trapped
            traders, <b>D</b> delta divergence, <b>R</b> retest held, <b>F</b> failed auction.
            Scroll to zoom in: each bar shows <b>sold × bought</b> per price; boxed numbers =
            imbalances, amber box = the bar's busiest price, shaded band = stacked imbalance.
          </li>
          <li>
            <b>Check the Confirm tab.</b> <span className={styles.helpSteps}>C A R I</span> =
            Context, Arrival, Reaction, Invalidation. All green = <b>4/4</b>, with an entry and a
            stop. Compare its record with "every touch": if 4/4 is not better, the model has no edge
            on this coin yet.
          </li>
        </ol>
        <p className={styles.mute}>
          Practise with <b>⏵ Replay</b> on past days. An observation, never advice: you decide the
          trade.
        </p>
      </div>
    </div>
  );
};

export default HowToUse;
