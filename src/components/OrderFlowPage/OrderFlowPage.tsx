import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import type { ConfirmationOut, FpBarOut } from "../../api/schema";
import { useOrderflow, type OrderflowQuery } from "../../custom-hooks/useAnalysisApi";
import { useLiveTrades } from "../../custom-hooks/useLiveTrades";
import { useLiquidity } from "../../custom-hooks/useLiquidity";
import { useDepthHistory } from "../../custom-hooks/useDepthHistory";
import { mergeSamples } from "../../utils/liquidityHeatmap";
import { loadJson, saveJson } from "../../utils/chartDisplay";
import { mergeLiveTrades, replaySlice } from "../../utils/orderflowView";
import {
  lessonSteps,
  pickLesson,
  withGapCandles,
  type LessonStep,
} from "../../utils/orderflowGuide";
import SymbolSearch from "../../common-components/SymbolSearch";
import FootprintChart from "./FootprintChart";
import SidePanel, { type SideTab } from "./SidePanel";
import HowToUse from "./HowToUse";
import { SimplePanel } from "./Guide";
import LearnCoach from "./LearnCoach";
import ChartLegend from "./ChartLegend";
import guide from "./Guide.module.scss";
import type { CellMode, Layers } from "./drawOrderflow";
import styles from "./OrderFlowPage.module.scss";

const PREFS_KEY = "orderflow:prefs";
const BAR_MS: Record<string, number> = {
  "1m": 60_000,
  "5m": 300_000,
  "15m": 900_000,
  "30m": 1_800_000,
  "1h": 3_600_000,
};

type View = "simple" | "pro";

interface Prefs {
  /** Simple: yesterday's value area, 4/4 setups and plain words. Pro: everything. */
  view: View;
  q: OrderflowQuery;
  mode: CellMode;
  layers: Layers;
  cvd: boolean;
  stats: boolean;
  /** Resting-order heatmap (Binance + OKX + Delta books) behind the bars. */
  heat: boolean;
  tab: SideTab;
}

const DEFAULT: Prefs = {
  view: "simple",
  q: { bars: "5m", days: 2, ratio: 3, stacked: 3, big: "strong", rows: null },
  mode: "bidask",
  layers: {
    levels: true,
    nodes: false,
    signals: true,
    stacks: true,
    bigTrades: true,
    profile: true,
    model: true,
    extraLevels: true,
    plainLabels: false,
  },
  cvd: true,
  stats: true,
  heat: true,
  tab: "confirm",
};

function parsePrefs(v: unknown): Prefs {
  const o = (typeof v === "object" && v !== null ? v : {}) as Partial<Prefs>;
  return {
    ...DEFAULT,
    ...o,
    q: { ...DEFAULT.q, ...o.q },
    layers: { ...DEFAULT.layers, ...o.layers },
  };
}

/** Simple mode draws yesterday's value area and confirmed setups only, in plain words. */
const SIMPLE_LAYERS: Layers = {
  levels: true,
  nodes: false,
  signals: false,
  stacks: false,
  bigTrades: false,
  profile: false,
  model: true,
  extraLevels: false,
  plainLabels: true,
};
const NO_CANDLES: ReadonlySet<number> = new Set();
const hm = (ms: number) => new Date(ms).toISOString().slice(11, 16);

const LAYER_LABEL: [keyof Layers, string][] = [
  ["levels", "Yesterday's POC / VAH / VAL"],
  ["extraLevels", "Today's levels, IB, composite and naked POCs"],
  ["nodes", "Composite HVN / LVN"],
  ["profile", "Session volume profile"],
  ["stacks", "Stacked imbalance zones"],
  ["signals", "Signals (A E T D R F)"],
  ["bigTrades", "Big trades"],
  ["model", "Confirmed setups (4/4)"],
];

/** ATAS-style order-flow workspace: footprint, profiles, signals and the confirmation model. */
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
  const q = prefs.q;
  const setQ = (x: Partial<OrderflowQuery>) => patch({ q: { ...q, ...x } });
  const [search, setSearch] = useState(false);
  const [help, setHelp] = useState(false);
  const [gapNoteOff, setGapNoteOff] = useState(false);
  const [layersOpen, setLayersOpen] = useState(false);
  const [selected, setSelected] = useState<ConfirmationOut | null>(null);
  const [focusT, setFocusT] = useState<number | null>(null);
  const [replay, setReplay] = useState<number | null>(null);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [lesson, setLesson] = useState<{
    c: ConfirmationOut;
    steps: LessonStep[];
    k: number;
  } | null>(null);
  const pro = prefs.view === "pro";
  const layers = pro ? { ...prefs.layers, plainLabels: false } : SIMPLE_LAYERS;

  const res = useOrderflow(symbol, q);
  const data = res.data && res.data.symbol === symbol ? res.data : null;

  // Tick by tick: the browser's own Binance trades after the engine's newest one (time bars).
  const intervalMs = BAR_MS[q.bars] ?? 0;
  const asOf = data?.asOf ?? 0;
  // Resting orders: recorded history from the engine, then this tab's live book samples. The
  // books stay connected for the DOM tab and the status strip even with the heatmap off.
  const depthHistory = useDepthHistory(prefs.heat ? symbol : null);
  const liquidity = useLiquidity(symbol);
  const heat = useMemo(
    () => (prefs.heat ? mergeSamples(depthHistory.samples, liquidity.samples) : null),
    [prefs.heat, depthHistory.samples, liquidity.samples],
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
  const price = bars.length ? bars[bars.length - 1].c : null;
  const lessonPick = useMemo(() => (data ? pickLesson(data.confirmations) : null), [data]);
  const startLearn = () => {
    if (!data || !lessonPick) return;
    const steps = lessonSteps(lessonPick, data.bars);
    setPlaying(false);
    setLesson({ c: lessonPick, steps, k: 0 });
    setSelected(lessonPick);
    setFocusT(null);
    setReplay(steps[0].bar);
  };
  const stepLearn = (k: number) => {
    if (!lesson) return;
    setLesson({ ...lesson, k });
    setReplay(lesson.steps[k].bar);
  };
  const endLearn = () => {
    setLesson(null);
    setSelected(null);
    setReplay(null);
  };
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

  // What traded at each row today (for the DOM ladder).
  const traded = useMemo(() => {
    const m = new Map<number, [number, number]>();
    if (!data) return m;
    // Today = the session of the newest bar.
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

  // Where today's recorded ticks start (the archive publishes a day only the next day).
  // Download progress, and whether a day on screen is still missing.
  const loadingInfo = useMemo(() => {
    if (!data || !data.pending.length) return null;
    // Nothing loaded yet: every pending day counts as on screen.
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
        <div className={styles.seg} role="group" aria-label="View">
          {(
            [
              [
                "simple",
                "Simple",
                "Only what matters: yesterday's value area, 4/4 setups, plain words",
              ],
              [
                "pro",
                "Pro",
                "Everything: footprint settings, all levels, signals, CVD, statistics",
              ],
            ] as const
          ).map(([v, label, tip]) => (
            <button
              key={v}
              type="button"
              aria-pressed={prefs.view === v}
              onClick={() => patch({ view: v })}
              title={tip}
            >
              {label}
            </button>
          ))}
        </div>
        <div className={styles.seg} role="group" aria-label="Bars">
          {(pro
            ? (["1m", "5m", "15m", "30m", "1h", "vol"] as const)
            : (["5m", "15m", "1h"] as const)
          ).map((b) => (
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
        {pro && (
          <>
            <span className={styles.sep} />
            <label className={styles.ctl}>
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
            <label
              className={styles.ctl}
              title="Imbalance: buyers at a row against sellers one row lower (and the mirror)"
            >
              Imbalance
              <select value={q.ratio} onChange={(e) => setQ({ ratio: Number(e.target.value) })}>
                {[1.5, 2, 3, 4].map((r) => (
                  <option key={r} value={r}>
                    {r * 100}%
                  </option>
                ))}
              </select>
            </label>
            <label className={styles.ctl} title="Consecutive imbalanced rows for a stacked zone">
              Stack
              <select value={q.stacked} onChange={(e) => setQ({ stacked: Number(e.target.value) })}>
                {[2, 3, 4, 5].map((n) => (
                  <option key={n} value={n}>
                    {n}
                  </option>
                ))}
              </select>
            </label>
            <label
              className={styles.ctl}
              title="Big trades auto filter (share of the day's order sizes)"
            >
              Big
              <select
                value={q.big}
                onChange={(e) => setQ({ big: e.target.value as OrderflowQuery["big"] })}
              >
                <option value="strong">Strong (top 0.1%)</option>
                <option value="medium">Medium (top 1%)</option>
                <option value="weak">Weak (top 2%)</option>
              </select>
            </label>
            <label className={styles.ctl}>
              Days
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
            <span className={styles.sep} />
            <div className={styles.dd}>
              <button
                type="button"
                aria-expanded={layersOpen}
                onClick={() => setLayersOpen((o) => !o)}
              >
                Layers ▾
              </button>
              {layersOpen && (
                <div className={styles.menu}>
                  {LAYER_LABEL.map(([k, label]) => (
                    <label key={k}>
                      <input
                        type="checkbox"
                        checked={prefs.layers[k]}
                        onChange={() =>
                          patch({ layers: { ...prefs.layers, [k]: !prefs.layers[k] } })
                        }
                      />{" "}
                      {label}
                    </label>
                  ))}
                  <label>
                    <input
                      type="checkbox"
                      checked={prefs.cvd}
                      onChange={() => patch({ cvd: !prefs.cvd })}
                    />{" "}
                    CVD pane (+ big orders)
                  </label>
                  <label>
                    <input
                      type="checkbox"
                      checked={prefs.stats}
                      onChange={() => patch({ stats: !prefs.stats })}
                    />{" "}
                    Cluster statistics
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
              title="Replay: step through the bars as they were known"
            >
              ⏵ Replay
            </button>
          </>
        )}
        <button
          type="button"
          aria-pressed={prefs.heat}
          onClick={() => patch({ heat: !prefs.heat })}
          title="Resting-order heatmap: limit orders waiting in the Binance + OKX + Delta books (brighter = more). Orders can be pulled or spoofed."
        >
          ▦ Heat
        </button>
        <button
          type="button"
          aria-pressed={lesson !== null}
          disabled={!lessonPick}
          onClick={() => (lesson ? endLearn() : startLearn())}
          title={
            lessonPick
              ? "Learn: replay a real level test from the loaded days, step by step"
              : "Learn needs at least one level test in the loaded days"
          }
        >
          🎓 Learn
        </button>
        <span className={styles.grow} />
        <button type="button" onClick={() => setHelp(true)} title="How to use this page">
          ? How to use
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
            {view && viewBars.length > 0 ? (
              <FootprintChart
                key={`${pro && prefs.cvd}${pro && prefs.stats}`}
                symbol={symbol}
                data={view}
                bars={shown.bars}
                mode={pro ? prefs.mode : "bidask"}
                layers={layers}
                showCvd={pro && prefs.cvd}
                showStats={pro && prefs.stats}
                candleOnly={shown.candleOnly}
                heat={replay === null ? heat : null}
                gapSource={gapSource}
                centerOn={lesson ? lesson.steps[lesson.k].bar : null}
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
            {lesson && data && (
              <LearnCoach
                lesson={lesson.c}
                steps={lesson.steps}
                k={lesson.k}
                record={data.record}
                onStep={stepLearn}
                onClose={endLearn}
              />
            )}
            {!(view && viewBars.length > 0) && (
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
          {view && viewBars.length > 0 && (
            <ChartLegend pro={pro} candles={shown.candleOnly.size > 0} signals={layers.signals} />
          )}
        </div>
        {view && !pro && (
          <SimplePanel
            data={view}
            price={price}
            selected={selected}
            onSelect={(c) => {
              setSelected(c);
              setFocusT(null);
            }}
            onLearn={startLearn}
          />
        )}
        {view && pro && (
          <SidePanel
            tab={prefs.tab}
            onTab={(tab) => patch({ tab })}
            symbol={symbol}
            data={view}
            selected={selected}
            onSelect={(c) => {
              setSelected(c);
              setFocusT(null);
            }}
            focus={focusT}
            onFocus={(t) => {
              setFocusT(t);
              setSelected(null);
            }}
            traded={traded}
            price={price}
          />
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
                if (lesson) endLearn();
                else setReplay(null);
              }}
            >
              {lesson ? "Exit Learn" : "Exit replay"}
            </button>
          </div>
        ) : (
          <>
            <span
              className={
                state === "balance"
                  ? styles.mute
                  : state === "imbalanceUp"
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
            <span className={styles.feeds} aria-label="Exchange connections">
              {(["BINANCE", "OKX", "DELTA"] as const).map((ex) => {
                const f = liquidity.feeds[ex];
                return (
                  <span
                    key={ex}
                    className={styles[`feed_${f.state}`]}
                    title={`${ex} order book: ${f.state}${f.error ? ` (${f.error})` : ""}${f.levels ? ` · ${f.levels} levels` : ""}. Footprint, tape and history come from Binance perpetual trades.`}
                  >
                    <i />
                    {ex === "BINANCE" ? "Binance" : ex === "OKX" ? "OKX" : "Delta"}
                  </span>
                );
              })}
            </span>
            <span className={styles.grow} />
            {data && (
              <span
                className={styles.mute}
                title="Fully confirmed setups that reached +1R before the stop, with the Wilson 95% range, over the loaded days. An observation, not a forecast."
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

      {help && (
        <HowToUse
          onClose={() => setHelp(false)}
          onLearn={
            lessonPick
              ? () => {
                  setHelp(false);
                  startLearn();
                }
              : null
          }
        />
      )}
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
