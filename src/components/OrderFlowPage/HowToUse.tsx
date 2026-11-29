import { useEffect } from "react";
import styles from "./OrderFlowPage.module.scss";
import guide from "./Guide.module.scss";

const UP = "#089981";
const DOWN = "#f23645";
const AMBER = "#f0a35e";
const BLUE = "#2962ff";
const MUTED = "#9598a1";

/** Picture 1: yesterday's value area and what price tends to do at its edges. */
function ValueAreaPic() {
  return (
    <svg viewBox="0 0 220 110" role="img" aria-label="Value area: price turns at the edges">
      <rect x="0" y="26" width="220" height="58" fill={`${BLUE}14`} />
      <line x1="0" x2="220" y1="26" y2="26" stroke={BLUE} strokeDasharray="5 3" />
      <line x1="0" x2="220" y1="55" y2="55" stroke={AMBER} strokeWidth="2" />
      <line x1="0" x2="220" y1="84" y2="84" stroke={BLUE} strokeDasharray="5 3" />
      <text x="4" y="21" fill={BLUE} fontSize="9">
        value high
      </text>
      <text x="4" y="51" fill={AMBER} fontSize="9">
        POC
      </text>
      <text x="4" y="98" fill={BLUE} fontSize="9">
        value low
      </text>
      <polyline
        points="60,60 80,45 100,30 112,27 124,40 140,52 156,70 170,82 182,80 196,66"
        fill="none"
        stroke="#d1d4dc"
        strokeWidth="1.6"
      />
      <circle cx="112" cy="27" r="4" fill="none" stroke={DOWN} strokeWidth="1.5" />
      <circle cx="172" cy="83" r="4" fill="none" stroke={UP} strokeWidth="1.5" />
    </svg>
  );
}

/** Picture 2: one footprint bar, sold × bought per price, an imbalance boxed. */
function FootprintPic() {
  const rows: [number, number, boolean][] = [
    [12, 40, true],
    [10, 35, false],
    [55, 60, false],
    [20, 25, false],
    [8, 5, false],
  ];
  return (
    <svg viewBox="0 0 220 110" role="img" aria-label="Footprint bar: sold × bought at each price">
      {rows.map(([b, a, imb], k) => (
        <g key={k} transform={`translate(46 ${8 + k * 19})`}>
          <rect width="38" height="17" fill={`${DOWN}${b > 40 ? "88" : "33"}`} />
          <rect x="40" width="38" height="17" fill={`${UP}${a > 40 ? "88" : "33"}`} />
          {imb && <rect x="40.5" y="0.5" width="37" height="16" fill="none" stroke="#26e0b8" />}
          <text x="34" y="12" textAnchor="end" fill="#d1d4dc" fontSize="9">
            {b}
          </text>
          <text x="44" y="12" fill="#d1d4dc" fontSize="9" fontWeight={imb ? 700 : 400}>
            {a}
          </text>
        </g>
      ))}
      <rect x="45.5" y="45.5" width="79" height="18" fill="none" stroke={AMBER} />
      <text x="42" y="104" textAnchor="start" fill={MUTED} fontSize="9">
        sold ← | → bought
      </text>
      <text x="130" y="58" fill={AMBER} fontSize="9">
        busiest price
      </text>
      <text x="130" y="20" fill="#26e0b8" fontSize="9">
        imbalance: 40 ≥ 3 × 10 ↙
      </text>
    </svg>
  );
}

/** Picture 3: absorption at a line, heavy selling that does not push price lower. */
function AbsorptionPic() {
  return (
    <svg
      viewBox="0 0 220 110"
      role="img"
      aria-label="Absorption: heavy selling at the line, price holds"
    >
      <line x1="0" x2="220" y1="80" y2="80" stroke={BLUE} strokeDasharray="5 3" />
      <text x="4" y="94" fill={BLUE} fontSize="9">
        value low
      </text>
      {[
        [20, 30, 55, DOWN],
        [50, 45, 72, DOWN],
        [80, 62, 82, DOWN],
        [110, 66, 81, UP],
        [140, 52, 72, UP],
        [170, 38, 58, UP],
      ].map(([x, top, bot, c]) => (
        <rect
          key={x}
          x={Number(x)}
          y={Number(top)}
          width="16"
          height={Number(bot) - Number(top)}
          fill={String(c)}
          rx="1"
        />
      ))}
      <rect x="78" y="76" width="50" height="9" fill="none" stroke="#fff" strokeDasharray="2 2" />
      <rect x="82" y="88" width="14" height="14" rx="3" fill={UP} />
      <text x="89" y="98" textAnchor="middle" fill="#fff" fontSize="9" fontWeight="700">
        A
      </text>
      <text x="102" y="98" fill="#d1d4dc" fontSize="9">
        big selling, price won't drop
      </text>
    </svg>
  );
}

/** Picture 4: the four steps as a strip. */
function StepsPic() {
  const steps = [
    ["Context", "balance or trend?"],
    ["Arrival", "slow, not forced"],
    ["Reaction", "someone defends"],
    ["Invalidation", "stop close enough"],
  ];
  return (
    <svg
      viewBox="0 0 220 110"
      role="img"
      aria-label="Four steps: Context, Arrival, Reaction, Invalidation"
    >
      {steps.map(([t, s], k) => (
        <g key={t} transform={`translate(2 ${4 + k * 26})`}>
          <rect width="18" height="18" rx="9" fill={`${UP}33`} stroke={UP} />
          <text x="9" y="13" textAnchor="middle" fill="#26e0b8" fontSize="10" fontWeight="700">
            {k + 1}
          </text>
          <text x="26" y="9" fill="#d1d4dc" fontSize="10" fontWeight="700">
            {t}
          </text>
          <text x="26" y="20" fill={MUTED} fontSize="9">
            {s}
          </text>
        </g>
      ))}
      <text x="128" y="50" fill="#26e0b8" fontSize="12" fontWeight="700">
        4/4 → setup
      </text>
      <text x="128" y="66" fill={MUTED} fontSize="9">
        any ✗ → no trade
      </text>
    </svg>
  );
}

const CARDS = [
  {
    pic: <ValueAreaPic />,
    title: "1 · Find the lines",
    text: "Yesterday's value area: 70% of yesterday's volume. In a range, price tends to turn at the edges (circles) and drift to the POC.",
  },
  {
    pic: <FootprintPic />,
    title: "2 · Read a footprint bar",
    text: "Zoom in (scroll). Each price shows sold × bought. A boxed number is 3× the seller one row below (diagonal): an imbalance.",
  },
  {
    pic: <AbsorptionPic />,
    title: "3 · Watch the reaction",
    text: "At a line, heavy selling that does not push price lower = absorption (A). Someone big is buying it all.",
  },
  {
    pic: <StepsPic />,
    title: "4 · Check the four steps",
    text: "The engine checks each touch. Only 4/4 is a setup, with an entry and a stop. Most touches fail: that is fine.",
  },
];

/** The page as four pictures, plus a button into Learn mode (a real past example). */
const HowToUse: React.FC<{ onClose: () => void; onLearn: (() => void) | null }> = ({
  onClose,
  onLearn,
}) => {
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
        className={`${styles.help} ${guide.helpWide}`}
        role="dialog"
        aria-modal="true"
        aria-label="How to use Order Flow"
      >
        <div className={styles.helpHead}>
          <b>How to read Order Flow in 4 pictures</b>
          <button type="button" onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>
        <div className={guide.cards}>
          {CARDS.map((c) => (
            <figure key={c.title} className={guide.card}>
              {c.pic}
              <figcaption>
                <b>{c.title}</b>
                <span>{c.text}</span>
              </figcaption>
            </figure>
          ))}
        </div>
        <div className={guide.helpFoot}>
          <span className={styles.mute}>
            Start in <b>Simple</b>; switch to <b>Pro</b> for every level, signal letter, CVD and
            statistics. Hover anything on the chart. An observation, never advice: you decide.
          </span>
          {onLearn && (
            <button type="button" className={guide.learn} onClick={onLearn}>
              🎓 Learn with a real example
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default HowToUse;
