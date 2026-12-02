/** Small SVG pictures for the Order Flow guide (TradingView dark colours). */
const UP = "#089981";
const DOWN = "#f23645";
const AMBER = "#f0a35e";
const BLUE = "#2962ff";
const MUTED = "#9598a1";

/** The core idea: passive limit orders wait in the book, aggressive market orders hit them. */
export function BookTapePic() {
  const asks: [string, number][] = [
    ["101.03", 30],
    ["101.02", 78],
    ["101.01", 22],
  ];
  const bids: [string, number][] = [
    ["101.00", 44],
    ["100.99", 96],
    ["100.98", 30],
  ];
  return (
    <svg
      viewBox="0 0 440 150"
      role="img"
      aria-label="Order book with resting limit orders; market orders hit them and move price"
    >
      <text x="8" y="14" fill={MUTED} fontSize="10">
        ORDER BOOK · passive limit orders (waiting)
      </text>
      {asks.map(([p, w], k) => (
        <g key={p} transform={`translate(8 ${22 + k * 17})`}>
          <text x="0" y="11" fill={DOWN} fontSize="10">
            ask {p}
          </text>
          <rect x="66" y="2" width={w} height="11" fill={`${DOWN}66`} />
        </g>
      ))}
      <line x1="8" x2="200" y1="76" y2="76" stroke={MUTED} strokeDasharray="3 3" />
      <text x="176" y="73" fill={MUTED} fontSize="8">
        spread
      </text>
      {bids.map(([p, w], k) => (
        <g key={p} transform={`translate(8 ${80 + k * 17})`}>
          <text x="0" y="11" fill={UP} fontSize="10">
            bid {p}
          </text>
          <rect x="66" y="2" width={w} height="11" fill={`${UP}66`} />
        </g>
      ))}
      <text x="250" y="14" fill={MUTED} fontSize="10">
        TAPE · aggressive market orders
      </text>
      <path d="M244 47 H178" stroke={UP} strokeWidth="2" markerEnd="url(#arrUp)" />
      <text x="250" y="44" fill="#d1d4dc" fontSize="10">
        buyer hits the ask
      </text>
      <text x="250" y="56" fill={UP} fontSize="10" fontWeight="700">
        = buy aggression (+delta)
      </text>
      <path d="M244 105 H178" stroke={DOWN} strokeWidth="2" markerEnd="url(#arrDown)" />
      <text x="250" y="102" fill="#d1d4dc" fontSize="10">
        seller hits the bid
      </text>
      <text x="250" y="114" fill={DOWN} fontSize="10" fontWeight="700">
        = sell aggression (−delta)
      </text>
      <text x="8" y="144" fill={AMBER} fontSize="10">
        Price moves only when market orders eat through a level of resting orders.
      </text>
      <defs>
        <marker
          id="arrUp"
          viewBox="0 0 8 8"
          refX="7"
          refY="4"
          markerWidth="7"
          markerHeight="7"
          orient="auto"
        >
          <path d="M0 0 L8 4 L0 8 z" fill={UP} />
        </marker>
        <marker
          id="arrDown"
          viewBox="0 0 8 8"
          refX="7"
          refY="4"
          markerWidth="7"
          markerHeight="7"
          orient="auto"
        >
          <path d="M0 0 L8 4 L0 8 z" fill={DOWN} />
        </marker>
      </defs>
    </svg>
  );
}

/** Picture 1: yesterday's value area and what price tends to do at its edges. */
export function ValueAreaPic() {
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
export function FootprintPic() {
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
        40 ≥ 3×10 ↙
      </text>
    </svg>
  );
}

/** Picture 3: absorption at a line, heavy selling that does not push price lower. */
export function AbsorptionPic() {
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
