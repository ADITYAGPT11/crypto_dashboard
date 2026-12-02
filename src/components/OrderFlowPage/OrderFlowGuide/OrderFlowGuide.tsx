import { useEffect } from "react";
import { AbsorptionPic, BookTapePic, FootprintPic, ValueAreaPic } from "./Pictures";
import styles from "./OrderFlowGuide.module.scss";

/** The seven standard tools, the question each answers, and where it is on this page. */
const TOOLS: [string, string, string][] = [
  [
    "Time & sales (tape)",
    "Who is hitting right now, and how big?",
    "Tape tab · ● big trades on the chart",
  ],
  ["Order book (DOM)", "Where are limit orders waiting?", "Book tab"],
  [
    "Liquidity heatmap",
    "Did that wall stay, get pulled, or get eaten?",
    "▦ Heatmap behind the candles",
  ],
  ["Footprint", "What happened inside this candle?", "Footprint cells (scroll to zoom in)"],
  ["Delta / CVD", "Is aggression growing or fading?", "Δ CVD pane under the chart"],
  ["Volume profile", "Where did the market agree on value?", "▤ Profile + POC / value lines"],
  [
    "Positioning (crypto)",
    "Who is opening, closing or forced out?",
    "OI pane · ✕ liquidations · funding",
  ],
  [
    "Options walls (crypto)",
    "Where could option hedging slow price down?",
    "⊤⊥ Walls on the chart · Options tab",
  ],
];

const USES = [
  {
    pic: <AbsorptionPic />,
    title: "Is a level being defended?",
    text: "Absorption: heavy market selling at a line, yet price won't drop: someone is buying it all. Exhaustion: the push fades row by row at the extreme.",
  },
  {
    pic: <FootprintPic />,
    title: "Is the breakout real?",
    text: "A real breakout has aggressive volume behind it: stacked imbalances (3+ prices where one side traded 3× the other) and delta with the move.",
  },
  {
    pic: <ValueAreaPic />,
    title: "Where does it matter?",
    text: "Context first. The volume profile shows value (POC, value high / low). A perfect footprint at a random price means nothing.",
  },
];

const WHO: [string, string][] = [
  [
    "Discretionary traders",
    "confirm a level, check a breakout, time the entry, put the stop past the level",
  ],
  ["Funds", "execution: split big orders (VWAP / TWAP) to keep market impact low"],
  ["Market makers", "book imbalance and queue position, seconds ahead"],
  ["Quant research", "order-flow imbalance (OFI) and toxicity (VPIN) as model features"],
];

const LIMITS = [
  "The edge is short: research finds order-flow imbalance explains moves over seconds to minutes, little over hours or days.",
  "The book can lie: resting orders get spoofed or pulled. What traded beats what is shown.",
  "Crypto is spread over many exchanges: the footprint is Binance perpetual only; the Δ Venues pane, OI and the Venues tab sum Binance, OKX, Bybit, Coinbase and Delta. Public feeds carry no order ids (no true icebergs).",
  "Options walls are open interest (observed); reading them as support or resistance assumes dealers hedge, and who is long or short can't be seen. Bybit options refuse some regions; Binance options are not included.",
  "It is context, not a signal: nothing here predicts price. The 4/4 tab shows its own record against random touches.",
];

/** "What is order flow": the idea, the seven tools, how they are used, and the limits. */
const OrderFlowGuide: React.FC<{ onClose: () => void }> = ({ onClose }) => {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);
  return (
    <div className={styles.backdrop} onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div
        className={styles.dialog}
        role="dialog"
        aria-modal="true"
        aria-label="What is order flow"
      >
        <div className={styles.head}>
          <b>What is order flow?</b>
          <button type="button" onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>
        <div className={styles.intro}>
          <BookTapePic />
          <p>
            Every trade has a <b>passive</b> side (a limit order resting in the book) and an{" "}
            <b>aggressive</b> side (a market order that takes it). Order flow is reading who is
            aggressive, how much, and at which price.
          </p>
        </div>

        <h3>The seven standard tools</h3>
        <table className={styles.tools}>
          <thead>
            <tr>
              <th>Tool</th>
              <th>Answers</th>
              <th>On this page</th>
            </tr>
          </thead>
          <tbody>
            {TOOLS.map(([tool, q, where]) => (
              <tr key={tool}>
                <td>
                  <b>{tool}</b>
                </td>
                <td>{q}</td>
                <td className={styles.mute}>{where}</td>
              </tr>
            ))}
          </tbody>
        </table>

        <h3>How traders use it</h3>
        <div className={styles.cards}>
          {USES.map((c) => (
            <figure key={c.title} className={styles.card}>
              {c.pic}
              <figcaption>
                <b>{c.title}</b>
                <span>{c.text}</span>
              </figcaption>
            </figure>
          ))}
        </div>
        <table className={styles.who}>
          <tbody>
            {WHO.map(([who, use]) => (
              <tr key={who}>
                <td>
                  <b>{who}</b>
                </td>
                <td>{use}</td>
              </tr>
            ))}
          </tbody>
        </table>

        <h3>The honest limits</h3>
        <ul className={styles.limits}>
          {LIMITS.map((l) => (
            <li key={l}>{l}</li>
          ))}
        </ul>
        <p className={styles.mute}>
          The <b>Reads</b> tab turns each use into one observation of what the data shows now. Hover
          anything on the chart for what it means.
        </p>
      </div>
    </div>
  );
};

export default OrderFlowGuide;
