import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import type { ConfirmationOut, FpBarOut } from "../../api/schema";
import {
  useOptions,
  useOrderflow,
  useWallRecord,
  type OrderflowQuery,
} from "../../custom-hooks/useAnalysisApi";
import { useLiveTrades } from "../../custom-hooks/useLiveTrades";
import { useDepthHistory } from "../../custom-hooks/useDepthHistory";
import { useFlow } from "../../custom-hooks/useFlow";
import { mergeSamples } from "../../utils/liquidityHeatmap";
import { loadJson, saveJson } from "../../utils/chartDisplay";
import { mergeLiveTrades, replaySlice } from "../../utils/orderflowView";
import { withGapCandles } from "../../utils/orderflowGuide";
import { liqBubbles, oiByBar, type Funding, type Liq } from "../../utils/derivatives";
import { median, totalOi, VENUE_NAME, venueCvdByBar, venueRows } from "../../utils/flowFeed";
import { flowReads } from "../../utils/orderflowReads";
import { wallLines, type WallExpiry } from "../../utils/optionWalls";
import SymbolSearch from "../../common-components/SymbolSearch";
import FootprintChart from "./FootprintChart";
import { ConfirmTab, DomLadder, SignalsTab, TapeTab } from "./SidePanel";
import BookShares from "./BookShares";
import ReadsPanel from "./ReadsPanel";
import VenuesPanel from "./VenuesPanel";
import OptionsPanel from "./OptionsPanel";
import OrderFlowGuide from "./OrderFlowGuide";
import ChartLegend from "./ChartLegend";
import guide from "./Guide.module.scss";
import type { CellMode, Layers } from "./drawOrderflow";
import styles from "./OrderFlowPage.module.scss";

const PREFS_KEY = "orderflow:prefs:v2";
const BAR_MS: Record<string, number> = {
  "1m": 60_000,
  "5m": 300_000,
  "15m": 900_000,
  "30m": 1_800_000,
  "1h": 3_600_000,
};

/** The seven standard order-flow tools, each switchable on the chart. */
interface Tools {
  footprint: boolean;
  heatmap: boolean;
  profile: boolean;
  cvd: boolean;
  oi: boolean;
  liqs: boolean;
  big: boolean;
  /** Perp and spot CVD summed over every venue (engine feeds). */
  venues: boolean;
  /** Options call / put walls on the chart (engine, every options venue). */
  walls: boolean;
}

/** Engine overlays on top of the tools. */
interface Overlays {
  levels: boolean;
  extraLevels: boolean;
  nodes: boolean;
  stacks: boolean;
  signals: boolean;
  model: boolean;
  stats: boolean;
}

type Tab = "reads" | "venues" | "options" | "book" | "tape" | "signals" | "setups";

interface Prefs {
  q: OrderflowQuery;
  mode: CellMode;
  tools: Tools;
  overlays: Overlays;
  tab: Tab;
  /** Expiry window for the call / put walls. */
  wallExpiry: WallExpiry;
}

const DEFAULT: Prefs = {
  q: { bars: "5m", days: 2, ratio: 3, stacked: 3, big: "strong", rows: null },
  mode: "bidask",
  tools: {
    footprint: true,
    heatmap: true,
    profile: true,
    cvd: true,
    oi: true,
    liqs: true,
    big: true,
    venues: true,
    walls: true,
  },
  overlays: {
    levels: true,
    extraLevels: false,
    nodes: false,
    stacks: true,
    signals: true,
    model: false,
    stats: false,
  },
  tab: "reads",
  wallExpiry: "all",
};

function parsePrefs(v: unknown): Prefs {
  const o = (typeof v === "object" && v !== null ? v : {}) as Partial<Prefs>;
  return {
    ...DEFAULT,
    ...o,
    q: { ...DEFAULT.q, ...o.q },
    tools: { ...DEFAULT.tools, ...o.tools },
    overlays: { ...DEFAULT.overlays, ...o.overlays },
  };
}

/** Toolbar chips: label, and the question the tool answers (hover). */
const TOOL_CHIPS: [keyof Tools, string, string][] = [
  [
    "footprint",
    "Footprint",
    "Footprint: market buys × sells at each price inside each bar (zoom in). Answers: what happened inside this candle?",
  ],
  [
    "heatmap",
    "▦ Heatmap",
    "Liquidity heatmap: resting limit orders over time, Binance, OKX, Bybit, Coinbase and Delta books added up (engine). Answers: did that wall stay, get pulled or get eaten?",
  ],
  [
    "profile",
    "▤ Profile",
    "Volume profile of today's session. Answers: where did the market agree on value?",
  ],
  [
    "cvd",
    "Δ CVD",
    "Delta / CVD pane: market buys − sells, added up from the session start. Answers: is aggression growing or fading?",
  ],
  [
    "venues",
    "Δ Venues",
    "All-venue CVD pane: perps and spot summed over Binance, OKX, Bybit, Coinbase and Delta (USD). Answers: is the whole market buying, and is it spot or leverage?",
  ],
  [
    "oi",
    "OI",
    "Open interest pane: the sum over every venue that reports it. Answers: are positions opening or closing?",
  ],
  [
    "liqs",
    "✕ Liqs",
    "Liquidations on the chart (Binance, OKX, Bybit): forced closes. Answers: who is being forced out?",
  ],
  [
    "big",
    "● Big",
    "Big trades: the day's largest market orders. Answers: are large players hitting, and which way?",
  ],
  [
    "walls",
    "⊤⊥ Walls",
    "Options call wall (green) and put wall (red): the strikes with the most option open interest above and below price, Deribit, OKX, Bybit and Delta added up. Answers: where could option hedging slow price down?",
  ],
];

const OVERLAY_LABEL: [keyof Overlays, string][] = [
  ["levels", "Yesterday's POC / VAH / VAL"],
  ["extraLevels", "Today's levels, IB, composite and naked POCs"],
  ["nodes", "Composite HVN / LVN"],
  ["stacks", "Stacked imbalance zones"],
  ["signals", "Engine signals (A R E T D F)"],
  ["model", "4/4 setups (unproven: see the 4/4 tab)"],
  ["stats", "Cluster statistics pane"],
];

const TABS: [Tab, string, string][] = [
  ["reads", "Reads", "What each standard use of order flow shows right now"],
  ["venues", "Venues", "Every exchange side by side: flow, open interest, funding, latency"],
  [
    "options",
    "Options",
    "Call / put walls and option open interest by strike, every options venue",
  ],
  ["book", "Book", "Order book (DOM): resting bids and asks, and what traded at each price today"],
  ["tape", "Tape", "Time & sales: every market order, merged per taker, with a size filter"],
  [
    "signals",
    "Signals",
    "Absorption, exhaustion, trapped traders, divergence, failed auctions (engine)",
  ],
  ["setups", "4/4", "The four-step confirmation model and its record against random touches"],
];

const NO_CANDLES: ReadonlySet<number> = new Set();
/** Exchanges whose order books the engine adds up (`depth/recorder.py`). */
const BOOK_EXCHANGES = ["BINANCE", "OKX", "BYBIT", "COINBASE", "DELTA"] as const;
const hm = (ms: number) => new Date(ms).toISOString().slice(11, 16);

/** Order flow workspace, organised by the seven standard tools: tape, book, heatmap, footprint,
 * delta / CVD, volume profile and crypto positioning (open interest, funding, liquidations). */
const OrderFlowPage: React.FC = () => {
  const params = useParams();
  const navigate = useNavigate();
  const symbol = (params.symbol ?? "BTC-USDT").toUpperCase();
  const [prefs, setPrefsState] = useState<Prefs>(() => loadJson(PREFS_KEY, parsePrefs));
  const patch = (x: Partial<Prefs>) =>
    setPrefsState((p) => {
      const next = { ...p, ...x };
      saveJson(PREFS_KEY, next);
      return next;
    });
  const { q, tools, overlays } = prefs;
  const setQ = (x: Partial<OrderflowQuery>) => patch({ q: { ...q, ...x } });
  const [search, setSearch] = useState(false);
  const [help, setHelp] = useState(false);
  const [gapNoteOff, setGapNoteOff] = useState(false);
  const [menu, setMenu] = useState<"overlays" | "settings" | null>(null);
  const [selected, setSelected] = useState<ConfirmationOut | null>(null);
  const [focusT, setFocusT] = useState<number | null>(null);
  const [replay, setReplay] = useState<number | null>(null);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const layers: Layers = {
    levels: overlays.levels,
    extraLevels: overlays.extraLevels,
    nodes: overlays.nodes,
    stacks: overlays.stacks,
    signals: overlays.signals,
    // A setup picked in the 4/4 tab is drawn even with the overlay off.
    model: overlays.model || prefs.tab === "setups",
    profile: tools.profile,
    bigTrades: tools.big,
    plainLabels: false,
  };

  const res = useOrderflow(symbol, q);
  const data = res.data && res.data.symbol === symbol ? res.data : null;

  // Tick by tick: the browser's own Binance trades after the engine's newest one (time bars).
  const intervalMs = BAR_MS[q.bars] ?? 0;
  const asOf = data?.asOf ?? 0;
  // Every venue from the engine: flow, positioning and the five exchanges' combined book.
  const flowSnap = useFlow(symbol);
  // Resting orders: the engine's recorded minutes, then its live book (once a second).
  const depthHistory = useDepthHistory(tools.heatmap ? symbol : null);
  const heat = useMemo(
    () => (tools.heatmap ? mergeSamples(depthHistory.samples, flowSnap.flow.books) : null),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [tools.heatmap, depthHistory.samples, flowSnap.version],
  );
  const liveTrades = useLiveTrades(data && intervalMs && replay === null ? symbol : null, asOf);
  const bars: FpBarOut[] = useMemo(() => {
    if (!data) return [];
    if (!intervalMs || replay !== null) return data.bars;
    return mergeLiveTrades(data.bars, liveTrades, asOf, data.step, intervalMs);
  }, [data, liveTrades, asOf, intervalMs, replay]);

  // Replay: everything as it was known at the close of bar `replay`.
  const view = useMemo(
    () => (data && replay !== null ? replaySlice(data, replay) : data),
    [data, replay],
  );
  const viewBars = replay !== null && view ? view.bars : bars;
  // Tick-less hours (today before the recorder started) as plain candles, live view only.
  const shown = useMemo(
    () =>
      replay === null && data
        ? withGapCandles(viewBars, data.gapCandles ?? [])
        : { bars: viewBars, candleOnly: NO_CANDLES },
    [viewBars, data, replay],
  );
  const gapSource = data?.gapSource === "binance" ? "Binance" : "OKX";
  const price = viewBars.length ? viewBars[viewBars.length - 1].c : null;
  // Positioning never runs ahead of the bars on screen (replay included).
  const until = viewBars.length ? viewBars[viewBars.length - 1].end : 0;
  // Every venue (engine `feeds/`): recomputed when a stream frame lands (`flowSnap.version`).
  const flowMinutes = useMemo(
    () => [...flowSnap.flow.minutes.values()].filter((m) => m.t < until),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [flowSnap.version, until],
  );
  const oiPoints = useMemo(() => {
    // Only points summing the same venues as the newest one: a venue that starts reporting
    // later would otherwise look like a jump in open interest.
    const pts = totalOi(flowMinutes);
    const n = pts.length ? pts[pts.length - 1].venues : 0;
    return pts.filter((p) => p.venues === n);
  }, [flowMinutes]);
  const liqList: Liq[] = useMemo(
    () =>
      flowSnap.flow.liqs
        .filter((l) => l.t < until)
        .map((l) => ({ t: l.t, price: l.px, usd: l.usd, side: l.side, ex: l.venue })),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [flowSnap.version, until],
  );
  const funding: Funding | null = useMemo(() => {
    const xs = [...flowSnap.flow.funding.values()].map((f) => f.pct);
    return xs.length ? { pct: xs.reduce((s, x) => s + x, 0) / xs.length, venues: xs.length } : null;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [flowSnap.version]);
  const venueTotals = useMemo(() => {
    if (!flowMinutes.length) return null;
    const r = venueRows(flowMinutes, until);
    return { perp: r.perp, spot: r.spot };
  }, [flowMinutes, until]);
  const venueCvd = useMemo(
    () => (tools.venues ? venueCvdByBar(shown.bars, flowMinutes) : []),
    [tools.venues, shown.bars, flowMinutes],
  );
  const oiSeries = useMemo(() => oiByBar(shown.bars, oiPoints), [shown.bars, oiPoints]);
  const bubbles = useMemo(
    () => (tools.liqs ? liqBubbles(shown.bars, liqList) : null),
    [tools.liqs, shown.bars, liqList],
  );
  // Options walls: the engine's per-minute snapshots, never past the bars on screen.
  const options = useOptions(
    tools.walls || prefs.tab === "options" ? symbol : null,
    prefs.wallExpiry,
  );
  const optData = options.data && options.data.symbol === symbol ? options.data : null;
  const wallRec = useWallRecord(prefs.tab === "options" ? symbol : null, prefs.wallExpiry);
  const recData = wallRec.data && wallRec.data.symbol === symbol ? wallRec.data : null;
  const walls = useMemo(
    () => (tools.walls && optData ? wallLines(optData.history, until) : null),
    [tools.walls, optData, until],
  );
  const book = replay === null ? flowSnap.flow.book : null;
  const reads = useMemo(
    () =>
      view
        ? flowReads({
            data: view,
            bars: viewBars,
            price,
            book,
            oi: oiPoints,
            liqs: liqList,
            funding: replay === null ? funding : null,
            venues: venueTotals,
          })
        : [],
    [view, viewBars, price, book, oiPoints, liqList, funding, venueTotals, replay],
  );

  useEffect(() => {
    if (!playing || replay === null || !data) return;
    const timer = setInterval(
      () =>
        setReplay((r) => {
          if (r === null || r >= data.bars.length - 1) {
            setPlaying(false);
            return r;
          }
          return r + 1;
        }),
      1000 / speed,
    );
    return () => clearInterval(timer);
  }, [playing, speed, data, replay]);

  // Typing on the page opens the symbol search, as on the chart.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement | null;
      if (e.ctrlKey || e.metaKey || e.altKey || e.key.length !== 1 || !/[a-z0-9]/i.test(e.key))
        return;
      if (t?.closest("input, textarea, select, [contenteditable], [role=dialog]")) return;
      e.preventDefault();
      setSearch(true);
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, []);

  // Fill the window below the top bar exactly.
  const ref = useRef<HTMLElement>(null);
  useLayoutEffect(() => {
    const nav = document.querySelector("header");
    const fit = () =>
      ref.current?.style.setProperty(
        "--nav-h",
        `${Math.round(nav?.getBoundingClientRect().height ?? 65)}px`,
      );
    fit();
    const ro = nav ? new ResizeObserver(fit) : null;
    if (nav) ro?.observe(nav);
    return () => ro?.disconnect();
  }, []);

  // What traded at each row today (for the Book tab).
  const traded = useMemo(() => {
    const m = new Map<number, [number, number]>();
    if (!data) return m;
    const lastT = bars.length ? bars[bars.length - 1].t : 0;
    const day = Math.floor(lastT / 86_400_000) * 86_400_000;
    for (const b of bars)
      if (b.t >= day)
        for (const [p, bid, ask] of b.rows) {
          const k = Math.floor(p / data.step + 1e-9);
          const v = m.get(k) ?? [0, 0];
          m.set(k, [v[0] + bid, v[1] + ask]);
        }
    return m;
  }, [bars, data]);

  // Download progress, and whether a day on screen is still missing.
  const loadingInfo = useMemo(() => {
    if (!data || !data.pending.length) return null;
    const lastDay = data.days.length ? data.days[data.days.length - 1] : null;
    const shownFrom = lastDay
      ? new Date(Date.parse(lastDay) - (q.days - 1) * 86_400_000).toISOString().slice(0, 10)
      : "";
    const total = data.days.length + data.pending.length;
    return {
      ready: data.days.length,
      total,
      onScreen: data.pending.some((d) => d >= shownFrom),
    };
  }, [data, q.days]);

  // Where today's recorded ticks start (the archive publishes a day only the next day).
  const todayFrom = useMemo(() => {
    if (!data || !data.bars.length) return null;
    const last = data.bars[data.bars.length - 1];
    const day = Math.floor(last.t / 86_400_000) * 86_400_000;
    const first = data.bars.find((b) => b.t >= day);
    return first && first.t - day > 600_000 ? new Date(first.t).toISOString().slice(11, 16) : null;
  }, [data]);
  const cur = data?.sessions[data.sessions.length - 1];
  const state = cur?.state ?? "unknown";
  const stateText = {
    balance: "Balance",
    imbalanceUp: "Imbalance ↑",
    imbalanceDown: "Imbalance ↓",
    unknown: "State unknown",
  }[state];
  // Which venues the total open interest sums (the newest minute each reported).
  const oiVenues = useMemo(() => {
    const seen = new Set<string>();
    for (const m of flowMinutes)
      if (m.market === "FUT" && m.oi !== null && m.oi !== undefined) seen.add(m.venue);
    return [...seen].map((v) => VENUE_NAME[v] ?? v).sort();
  }, [flowMinutes]);
  const oiSource = oiVenues.length ? `sum of ${oiVenues.join(", ")}` : "";
  const liveVenues = flowSnap.flow.venues.filter((v) => v.feeds.some((f) => f.state === "live"));
  const lagTotal = median(flowSnap.flow.lagTotal);
  const lagEngine = median(flowSnap.flow.lagEngine);
  const ready = view && viewBars.length > 0;

  return (
    <main className={styles.page} ref={ref}>
      <div className={styles.bar} role="toolbar" aria-label="Order flow controls">
        <button
          type="button"
          className={styles.symbol}
          onClick={() => setSearch(true)}
          title="Search coins (or just type)"
        >
          🔍 {symbol}
        </button>
        <div className={styles.seg} role="group" aria-label="Bars">
          {(["1m", "5m", "15m", "30m", "1h", "vol"] as const).map((b) => (
            <button
              key={b}
              type="button"
              aria-pressed={q.bars === b}
              onClick={() => {
                setReplay(null);
                setQ({ bars: b });
              }}
              title={
                b === "vol"
                  ? "Volume bars: a new bar every ~3 minutes of typical volume"
                  : `${b} bars`
              }
            >
              {b === "vol" ? "Vol" : b}
            </button>
          ))}
        </div>
        <span className={styles.sep} />
        <div className={styles.seg} role="group" aria-label="Order flow tools">
          {TOOL_CHIPS.map(([k, label, tip]) => (
            <button
              key={k}
              type="button"
              aria-pressed={tools[k]}
              onClick={() => patch({ tools: { ...tools, [k]: !tools[k] } })}
              title={tip}
            >
              {label}
            </button>
          ))}
        </div>
        {tools.footprint && (
          <label className={styles.ctl} title="What each footprint cell shows">
            Cells
            <select
              value={prefs.mode}
              onChange={(e) => patch({ mode: e.target.value as CellMode })}
            >
              <option value="bidask">Bid × Ask</option>
              <option value="delta">Delta</option>
              <option value="volume">Volume</option>
              <option value="profile">Profile</option>
            </select>
          </label>
        )}
        <span className={styles.sep} />
        <div className={styles.dd}>
          <button
            type="button"
            aria-expanded={menu === "overlays"}
            onClick={() => setMenu((m) => (m === "overlays" ? null : "overlays"))}
          >
            Overlays ▾
          </button>
          {menu === "overlays" && (
            <div className={styles.menu}>
              {OVERLAY_LABEL.map(([k, label]) => (
                <label key={k}>
                  <input
                    type="checkbox"
                    checked={overlays[k]}
                    onChange={() => patch({ overlays: { ...overlays, [k]: !overlays[k] } })}
                  />{" "}
                  {label}
                </label>
              ))}
            </div>
          )}
        </div>
        <div className={styles.dd}>
          <button
            type="button"
            aria-expanded={menu === "settings"}
            onClick={() => setMenu((m) => (m === "settings" ? null : "settings"))}
            title="Settings: imbalance ratio, stack size, big-trade filter, days shown"
          >
            ⚙ ▾
          </button>
          {menu === "settings" && (
            <div className={styles.menu}>
              <label title="Imbalance: buyers at a row against sellers one row lower (and the mirror)">
                Imbalance{" "}
                <select value={q.ratio} onChange={(e) => setQ({ ratio: Number(e.target.value) })}>
                  {[1.5, 2, 3, 4].map((r) => (
                    <option key={r} value={r}>
                      {r * 100}%
                    </option>
                  ))}
                </select>
              </label>
              <label title="Consecutive imbalanced rows for a stacked zone">
                Stack{" "}
                <select
                  value={q.stacked}
                  onChange={(e) => setQ({ stacked: Number(e.target.value) })}
                >
                  {[2, 3, 4, 5].map((n) => (
                    <option key={n} value={n}>
                      {n} rows
                    </option>
                  ))}
                </select>
              </label>
              <label title="Big trades auto filter (share of the day's order sizes)">
                Big trades{" "}
                <select
                  value={q.big}
                  onChange={(e) => setQ({ big: e.target.value as OrderflowQuery["big"] })}
                >
                  <option value="strong">Strong (top 0.1%)</option>
                  <option value="medium">Medium (top 1%)</option>
                  <option value="weak">Weak (top 2%)</option>
                </select>
              </label>
              <label>
                Days shown{" "}
                <select
                  value={q.days}
                  onChange={(e) => {
                    setReplay(null);
                    setQ({ days: Number(e.target.value) });
                  }}
                >
                  {[1, 2, 3, 5].map((n) => (
                    <option key={n} value={n}>
                      {n}
                    </option>
                  ))}
                </select>
              </label>
            </div>
          )}
        </div>
        <button
          type="button"
          aria-pressed={replay !== null}
          onClick={() => {
            setPlaying(false);
            setReplay(replay === null && data ? Math.max(0, data.bars.length - 60) : null);
          }}
          title="Replay: step through the bars as they were known (practice reading the flow)"
        >
          ⏵ Replay
        </button>
        <span className={styles.grow} />
        <button
          type="button"
          onClick={() => setHelp(true)}
          title="What is order flow: the idea, the seven tools, how traders use them, the limits"
        >
          ? Guide
        </button>
        <button
          type="button"
          onClick={() => navigate(`/chart/${symbol}`)}
          title="Open the pattern chart"
        >
          Chart ↗
        </button>
      </div>

      <div className={styles.body}>
        <div className={styles.mainCol}>
          <div className={styles.main}>
            {view && ready ? (
              <FootprintChart
                key={`${tools.cvd}${tools.venues}${tools.oi}${overlays.stats}`}
                symbol={symbol}
                data={view}
                bars={shown.bars}
                mode={prefs.mode}
                footprint={tools.footprint}
                layers={layers}
                showCvd={tools.cvd}
                showVenues={tools.venues}
                venueCvd={venueCvd}
                showOi={tools.oi}
                oi={oiSeries}
                oiSource={oiSource}
                liqs={bubbles}
                walls={walls}
                showStats={overlays.stats}
                candleOnly={shown.candleOnly}
                heat={replay === null ? heat : null}
                gapSource={gapSource}
                selected={selected}
                focusT={focusT}
                fitKey={`${symbol}|${q.bars}|${q.days}|${replay === null}|${data?.days.length ?? 0}`}
              />
            ) : null}
            {loadingInfo?.onScreen && replay === null && (
              <div className={styles.card} role="status">
                <span className={styles.spinner} />
                <b>
                  Downloading {symbol} trade history: {loadingInfo.ready} of {loadingInfo.total}{" "}
                  days ready
                </b>
                <i className={styles.progress}>
                  <i style={{ width: `${(loadingInfo.ready / loadingInfo.total) * 100}%` }} />
                </i>
                <span className={styles.mute}>
                  First time only (BTC is about 25 MB per day). Yesterday comes first; the chart
                  fills in by itself.
                </span>
              </div>
            )}
            {!loadingInfo?.onScreen &&
              replay === null &&
              data &&
              !gapNoteOff &&
              (todayFrom || data.backfill?.state === "running") && (
                <div className={guide.gapNote} role="status">
                  {data.backfill?.state === "running" ? (
                    <>
                      <b>
                        Downloading today's missing ticks from Binance:{" "}
                        {Math.round(data.backfill.progress * 100)}%
                      </b>{" "}
                      ({hm(data.backfill.start)}–{hm(data.backfill.end)} UTC). Until then those
                      hours show{" "}
                      {data.gapCandles?.length
                        ? `${gapSource} candles without a footprint`
                        : "no data"}
                      .
                    </>
                  ) : data.gapCandles?.length ? (
                    <>
                      <b>Today 00:00–{todayFrom} UTC: candles only.</b> No tick data for those hours
                      {data.backfill?.state === "failed"
                        ? " (Binance REST refused; retrying in 5 min)"
                        : ""}
                      , so they show {gapSource} candles without a footprint.
                    </>
                  ) : data.gapPending ? (
                    <>
                      <b>Filling 00:00–{todayFrom} UTC</b> with exchange candles…
                    </>
                  ) : (
                    <>
                      <b>No data 00:00–{todayFrom} UTC.</b> The price jump is missing data, not a
                      move.
                    </>
                  )}{" "}
                  <span className={styles.mute}>
                    Tip: keep the engine running 24/7 (npm start) and there are no gaps.
                  </span>
                  <button type="button" onClick={() => setGapNoteOff(true)} aria-label="Hide">
                    ✕
                  </button>
                </div>
              )}
            {!ready && (
              <div className={styles.loading}>
                <span className={styles.spinner} />
                {res.error
                  ? `GreenMTM engine: ${res.error}`
                  : data?.pending.length
                    ? `Downloading Binance tick archive: ${data.pending.length} day(s) left…`
                    : "Loading order flow…"}
              </div>
            )}
          </div>
          {ready && (
            <ChartLegend
              show={{
                levels: overlays.levels,
                extraLevels: overlays.extraLevels,
                signals: overlays.signals,
                model: layers.model,
                big: tools.big,
                liqs: tools.liqs,
                walls: walls !== null && (walls.call.length > 0 || walls.put.length > 0),
                candles: shown.candleOnly.size > 0,
              }}
            />
          )}
        </div>
        {view && (
          <aside className={styles.side}>
            <div className={styles.tabs} role="tablist">
              {TABS.map(([id, label, tip]) => (
                <button
                  key={id}
                  type="button"
                  role="tab"
                  aria-selected={prefs.tab === id}
                  onClick={() => patch({ tab: id })}
                  title={tip}
                >
                  {label}
                </button>
              ))}
            </div>
            {prefs.tab === "reads" && (
              <ReadsPanel
                reads={reads}
                onFocus={(t) => {
                  setFocusT(t);
                  setSelected(null);
                }}
              />
            )}
            {prefs.tab === "book" && (
              <DomLadder
                sample={flowSnap.flow.book}
                feeds={BOOK_EXCHANGES.map(
                  (ex) => `${VENUE_NAME[ex]} ${flowSnap.flow.bookFeeds[ex]?.state ?? "connecting"}`,
                ).join(" · ")}
                traded={traded}
                step={view.step}
                footer={<BookShares near={flowSnap.flow.bookNear} />}
              />
            )}
            {prefs.tab === "tape" && <TapeTab symbol={symbol} />}
            {prefs.tab === "signals" && (
              <SignalsTab
                signals={view.signals}
                focus={focusT}
                onFocus={(t) => {
                  setFocusT(t);
                  setSelected(null);
                }}
              />
            )}
            {prefs.tab === "venues" && (
              <VenuesPanel flow={flowSnap.flow} conn={flowSnap.conn} until={until} />
            )}
            {prefs.tab === "options" && (
              <OptionsPanel
                data={optData}
                record={recData}
                error={options.error}
                expiry={prefs.wallExpiry}
                onExpiry={(e) => patch({ wallExpiry: e })}
              />
            )}
            {prefs.tab === "setups" && (
              <ConfirmTab
                data={view}
                price={price}
                selected={selected}
                onSelect={(c) => {
                  setSelected(c);
                  setFocusT(null);
                }}
              />
            )}
          </aside>
        )}
      </div>

      <div className={styles.status}>
        {replay !== null && data ? (
          <div className={styles.replay}>
            <button
              type="button"
              onClick={() => setReplay((r) => Math.max(0, (r ?? 0) - 1))}
              aria-label="Back one bar"
            >
              ⏮
            </button>
            <button
              type="button"
              onClick={() => setPlaying((v) => !v)}
              aria-label={playing ? "Pause" : "Play"}
            >
              {playing ? "⏸" : "▶"}
            </button>
            <button
              type="button"
              onClick={() => setReplay((r) => Math.min(data.bars.length - 1, (r ?? 0) + 1))}
              aria-label="Forward one bar"
            >
              ⏭
            </button>
            <select
              value={speed}
              onChange={(e) => setSpeed(Number(e.target.value))}
              aria-label="Speed"
            >
              {[1, 2, 4, 8].map((s) => (
                <option key={s} value={s}>
                  {s} bar/s
                </option>
              ))}
            </select>
            <input
              type="range"
              min={0}
              max={data.bars.length - 1}
              value={replay}
              onChange={(e) => setReplay(Number(e.target.value))}
              aria-label="Replay position"
            />
            <span>
              {new Date(data.bars[replay].end).toISOString().slice(0, 16).replace("T", " ")} UTC
            </span>
            <button
              type="button"
              onClick={() => {
                setPlaying(false);
                setReplay(null);
              }}
            >
              Exit replay
            </button>
          </div>
        ) : (
          <>
            <span
              className={
                state === "imbalanceUp"
                  ? styles.up
                  : state === "imbalanceDown"
                    ? styles.down
                    : styles.mute
              }
              title={cur?.reason}
            >
              {stateText}
            </span>
            {data && (
              <span className={styles.mute}>
                {data.days.length} days · Binance archive{data.recording ? " + live recorder" : ""}
                {todayFrom !== null ? ` · today from ${todayFrom} UTC` : ""}
                {data.pending.length ? ` · downloading ${data.pending.length}` : ""} · rules{" "}
                {data.ruleset}
              </span>
            )}
            <span className={styles.feeds} aria-label="Data connections">
              {BOOK_EXCHANGES.map((ex) => {
                const f = flowSnap.flow.bookFeeds[ex] ?? {
                  state: "connecting",
                  levels: 0,
                  error: null,
                };
                return (
                  <span
                    key={ex}
                    className={styles[`feed_${f.state}`]}
                    title={`${VENUE_NAME[ex]} order book (engine): ${f.state}${f.error ? ` (${f.error})` : ""}${f.levels ? ` · ${f.levels} levels` : ""}. Footprint and tape come from Binance perpetual trades.`}
                  >
                    <i />
                    {VENUE_NAME[ex]}
                  </span>
                );
              })}
              <button
                type="button"
                className={
                  styles[
                    `feed_${flowSnap.conn === "live" && liveVenues.length ? "live" : flowSnap.conn === "offline" ? "down" : "connecting"}`
                  ]
                }
                onClick={() => patch({ tab: "venues" })}
                title={`Engine venue stream: ${flowSnap.conn}${flowSnap.error ? ` (${flowSnap.error})` : ""}. ${liveVenues.length} of ${flowSnap.flow.venues.length} venues live. Median delay: exchange → this page ${lagTotal === null ? "–" : `${Math.round(lagTotal)} ms`}, engine → this page ${lagEngine === null ? "–" : `${Math.round(lagEngine)} ms`}. Includes clock differences between the exchange and this computer.`}
              >
                <i />⚡ {liveVenues.length}/{flowSnap.flow.venues.length || 5} venues
                {lagTotal !== null ? ` · ${Math.round(lagTotal)} ms` : ""}
              </button>
            </span>
            <span className={styles.grow} />
            {data && (
              <span
                className={styles.mute}
                title="The four-step model's setups that reached +1R before the stop, against the same rule on every level touch, over the loaded days. Break-even is 50%. An observation, not a forecast."
              >
                4/4 record:{" "}
                {data.record.n
                  ? `${Math.round((data.record.wins / data.record.n) * 100)}% (n ${data.record.n})`
                  : "n 0"}{" "}
                · every touch{" "}
                {data.baseline.n
                  ? `${Math.round((data.baseline.wins / data.baseline.n) * 100)}%`
                  : "–"}{" "}
                · break-even 50%
              </span>
            )}
          </>
        )}
      </div>

      {help && <OrderFlowGuide onClose={() => setHelp(false)} />}
      {search && (
        <SymbolSearch
          title="Search coins"
          onPick={(s) => {
            setReplay(null);
            void navigate(`/orderflow/${s}`);
          }}
          onClose={() => setSearch(false)}
        />
      )}
    </main>
  );
};

export default OrderFlowPage;
