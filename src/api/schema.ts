/**
 * GENERATED from the backend's OpenAPI schemas by `npm run api:types`. Do not edit.
 * Source: backend/src/greenmtm/api/schemas.py
 */

export interface AnalysisOut {
  symbol: string;
  tf: string;
  zoneTf: string;
  ruleset: string;
  coverage: CoverageOut;
  zoneCoverage: CoverageOut;
  occurrences: OccurrenceOut[];
  zones: ZoneOut[];
  orderBlocks: OrderBlockOut[];
  fvgs: FvgOut[];
  structure: StructureOut[];
  verification: VerificationOut;
}

export interface BackfillOut {
  state: "running" | "done" | "failed";
  progress: number;
  start: number;
  end: number;
  error: string | null;
}

export interface BigTradeOut {
  t: number;
  price: number;
  qty: number;
  direction: "long" | "short";
  low: number;
  high: number;
  where: "high" | "low" | "body" | "upperWick" | "lowerWick";
}

export interface CandlesOut {
  symbol: string;
  tf: string;
  candles: [number, number, number, number, number, number, number | null][];
  coverage: CoverageOut;
}

export interface CatalogOut {
  ruleset: string;
  patterns: PatternOut[];
  maxScore: number;
  timeframes: string[];
  universe: string[];
}

export interface CheckOut {
  id: "location" | "rsi" | "volume" | "vwap" | "atr" | "supertrend";
  label: string;
  passed: boolean;
  detail: string;
}

export interface ConfirmationOut {
  t: number;
  known: number;
  direction: "long" | "short";
  levelKind: string;
  levelLabel: string;
  levelPrice: number;
  checks: ModelCheckOut[];
  score: number;
  entry: number | null;
  stop: number | null;
  outcome: "win" | "loss" | "open" | null;
}

export interface CoverageOut {
  first: number | null;
  last: number | null;
  count: number;
  expectedLast: number;
  behind: number;
  gaps: number;
  restOk: boolean;
}

export interface DepthColumnOut {
  time: number;
  bucket: number;
  mid: number;
  samples: number;
  bids: [number, number][];
  asks: [number, number][];
}

export interface DepthFeedOut {
  state: "connecting" | "live" | "down";
  error: string | null;
  levels: number;
  since: number | null;
}

export interface DepthOut {
  symbol: string;
  recording: boolean;
  symbols: string[];
  retentionDays: number;
  feeds: Record<string, DepthFeedOut>;
  columns: DepthColumnOut[];
}

export interface FlowFeedOut {
  name: string;
  state: "connecting" | "live" | "down";
  error?: string | null;
  since: number;
  messages: number;
  last: number;
}

export interface FlowLiqOut {
  t: number;
  venue: "BINANCE" | "OKX" | "BYBIT" | "COINBASE" | "DELTA";
  px: number;
  usd: number;
  side: "long" | "short";
}

export interface FlowMinuteOut {
  t: number;
  venue: "BINANCE" | "OKX" | "BYBIT" | "COINBASE" | "DELTA";
  market: "SPOT" | "FUT";
  buy: number;
  sell: number;
  bigBuy: number;
  bigSell: number;
  n: number;
  close?: number | null;
  oi?: number | null;
  funding?: number | null;
}

export interface FlowOut {
  symbol: string;
  base: string;
  collecting: boolean;
  coins: string[];
  step: number;
  retentionDays: number;
  venues: FlowVenueOut[];
  minutes: FlowMinuteOut[];
  liquidations: FlowLiqOut[];
  asOf: number;
}

export interface FlowSignalOut {
  kind:
    | "absorption"
    | "absorptionRetest"
    | "exhaustion"
    | "stackedImbalance"
    | "trapped"
    | "divergence"
    | "failedAuction";
  direction: "long" | "short";
  t: number;
  known: number;
  price: number;
  low: number;
  high: number;
  detail: string;
}

export interface FlowVenueOut {
  venue: "BINANCE" | "OKX" | "BYBIT" | "COINBASE" | "DELTA";
  feeds: FlowFeedOut[];
  latencyP50?: number | null;
  latencyP95?: number | null;
  oiUsd?: number | null;
  oiT?: number | null;
  fundingPct?: number | null;
  nextFunding?: number | null;
  spotPx?: number | null;
  perpPx?: number | null;
}

export interface FollowOut {
  status: "confirmed" | "waiting" | "lapsed" | "invalid";
  level: number;
  time?: number | null;
  close?: number | null;
  volumeX?: number | null;
  first: boolean;
  double: boolean;
}

export interface ForwardCaseOut {
  id: string;
  symbol: string;
  tf: string;
  pattern: string;
  direction: "long" | "short";
  score: number;
  signalTime: number;
  closedAt: number;
  loggedAt: number;
  close: number;
  level: number;
  atr: number;
  volumeX?: number | null;
  outcome: "reached" | "failed" | "open" | "pending";
  bars?: number | null;
  alert?: "sent" | "failed" | "off" | "late" | null;
}

export interface ForwardOut {
  running: boolean;
  ruleset: string;
  startedAt?: number | null;
  tfs: string[];
  symbols: string[];
  checked: Record<string, number>;
  newest: Record<string, number>;
  failed: Record<string, string[]>;
  error?: string | null;
  alerts: "telegram" | "off";
  minN: number;
  records: ForwardRecordOut[];
  cases: ForwardCaseOut[];
}

export interface ForwardRecordOut {
  tf: string;
  forward: RecordOut;
  other: number;
  backtest?: RecordOut | null;
  backtestVerdict?: string | null;
  compare: "tooFew" | "consistent" | "worse" | "better" | "noBacktest";
}

export interface FpBarOut {
  t: number;
  end: number;
  o: number;
  h: number;
  l: number;
  c: number;
  volume: number;
  delta: number;
  dmax: number;
  dmin: number;
  trades: number;
  bigDelta: number;
  poc: number;
  rows: [number, number, number, number][];
  buyImb: number[];
  sellImb: number[];
}

export interface FvgOut {
  kind: "bullish" | "bearish";
  low: number;
  high: number;
  time: number;
  formedTime: number;
  filledTime: number | null;
}

export interface GapCandleOut {
  t: number;
  end: number;
  o: number;
  h: number;
  l: number;
  c: number;
  volume: number;
  delta: number | null;
}

export interface HealthOut {
  ok: boolean;
  ruleset: string;
}

export interface LineOut {
  a: PointOut;
  b: PointOut;
  label: string;
}

export interface ModelCheckOut {
  id: "context" | "arrival" | "reaction" | "invalidation";
  passed: boolean;
  detail: string;
}

export interface OccurrenceOut {
  pattern: string;
  direction: "long" | "short";
  location: "confluence" | "zone" | "orderBlock" | "openSpace";
  time: number;
  startTime: number;
  close: number;
  extreme: number;
  points: PointOut[];
  lines: LineOut[];
  score: number;
  checks: CheckOut[];
  follow: FollowOut;
  result: OutcomeOut;
  formationVolume?: "falling" | "rising" | null;
}

export interface OptionStrikeOut {
  strike: number;
  callUsd: number;
  putUsd: number;
}

export interface OptionVenueOut {
  venue: "DERIBIT" | "OKX" | "BYBIT" | "DELTA";
  state: "connecting" | "live" | "error" | "none";
  error?: string | null;
  t: number;
  instruments: number;
  callUsd: number;
  putUsd: number;
}

export interface OptionWallPointOut {
  t: number;
  spot: number;
  callWall?: number | null;
  putWall?: number | null;
}

export interface OptionsOut {
  symbol: string;
  base: string;
  collecting: boolean;
  coins: string[];
  expiry: "all" | "next" | "7d" | "30d";
  t?: number | null;
  spot?: number | null;
  nextExpiry?: number | null;
  expiries: number;
  callWall?: number | null;
  callWallUsd: number;
  putWall?: number | null;
  putWallUsd: number;
  callUsd: number;
  putUsd: number;
  putCall?: number | null;
  strikes: OptionStrikeOut[];
  venues: OptionVenueOut[];
  history: OptionWallPointOut[];
  pollS: number;
}

export interface OrderBlockOut {
  kind: "bullish" | "bearish";
  low: number;
  high: number;
  time: number;
  formedTime: number;
  endTime: number | null;
  mitigatedTime: number | null;
  broke: number;
}

export interface OrderflowOut {
  symbol: string;
  barType: "1m" | "5m" | "15m" | "30m" | "1h" | "vol";
  step: number;
  tick: number;
  barVolume: number;
  ruleset: string;
  days: string[];
  pending: string[];
  recording: boolean;
  bars: FpBarOut[];
  sessions: SessionOut[];
  composite: SessionOut | null;
  nakedPocs: [number, number][];
  stacks: StackOut[];
  signals: FlowSignalOut[];
  bigTrades: BigTradeOut[];
  confirmations: ConfirmationOut[];
  record: RecordOut;
  baseline: RecordOut;
  byLevel: Record<string, RecordOut>;
  gapCandles?: GapCandleOut[];
  gapSource?: "binance" | "okx" | null;
  gapPending?: boolean;
  backfill?: BackfillOut | null;
  asOf?: number;
}

export interface OutcomeOut {
  outcome?: "reached" | "failed" | null;
  bars: number;
}

export interface PaperBacktestOut {
  label: string;
  n: number;
  mean: number;
  low: number;
  high: number;
}

export interface PaperOut {
  running: boolean;
  rule: string;
  ruleText: string;
  startedAt?: number | null;
  symbols: string[];
  capital: number;
  risk: number;
  maxTrades: number;
  equity: number;
  closed: number;
  wins: number;
  openTrades: number;
  openRisk: number;
  meanR?: number | null;
  low?: number | null;
  high?: number | null;
  maxDrawdown: number;
  verdict: "tooFew" | "edge" | "noEdge";
  finished: boolean;
  backtest: PaperBacktestOut[];
  trades: PaperTradeOut[];
  checked?: number | null;
  newest?: number | null;
  oldest?: number | null;
  failed: string[];
  error?: string | null;
  alerts: "telegram" | "off";
}

export interface PaperTradeOut {
  seq: number;
  symbol: string;
  direction: "long" | "short";
  entryTime: number;
  closedAt: number;
  loggedAt: number;
  price: number;
  stop: number;
  target: number;
  equity: number;
  qty: number;
  riskUsd: number;
  exitClosedAt?: number | null;
  exitPrice?: number | null;
  exitReason?: "stop" | "target" | "time" | null;
  pnl?: number | null;
  r?: number | null;
  bars?: number | null;
}

export interface PatternOut {
  id: string;
  label: string;
  kind: "chart" | "candlestick";
  bias: "long" | "short" | "either";
  source: string;
  summary: string;
}

export interface PointOut {
  time: number;
  price: number;
  label: string;
}

export interface RecordOut {
  n: number;
  wins: number;
  low: number;
  high: number;
  breakEven: number;
}

export interface ResearchGroupOut {
  group: string;
  y1: RecordOut;
  y2: RecordOut;
  all: RecordOut;
  pY1?: number | null;
  fdrPass: boolean;
  verdict: "edge" | "inSampleOnly" | "below" | "tooFew" | "noEdge" | "control";
}

export interface ResearchOut {
  tf: string;
  state: "ready" | "missing";
  running?: string | null;
  error?: string | null;
  ruleset?: string | null;
  current?: boolean;
  computedAt?: number | null;
  coins: string[];
  failed: string[];
  since?: number | null;
  splitAt?: number | null;
  until?: number | null;
  days: number;
  costPct: number;
  moveAtr: number;
  horizon: number;
  fdrQ: number;
  minN: number;
  tested: number;
  passed: number;
  groups: ResearchGroupOut[];
}

export interface ScannerItemOut {
  symbol: string;
  occurrence: OccurrenceOut;
}

export interface ScannerOut {
  ruleset: string;
  tf: string;
  zoneTf: string;
  bars: number;
  items: ScannerItemOut[];
  failed: string[];
}

export interface SessionOut {
  start: number;
  end: number;
  poc: number;
  vah: number;
  val: number;
  high: number;
  low: number;
  hvn: number[];
  lvn: number[];
  ibHigh: number | null;
  ibLow: number | null;
  singles: [number, number][];
  complete: boolean;
  state: "balance" | "imbalanceUp" | "imbalanceDown" | "unknown";
  reason: string;
  rows: [number, number][];
}

export interface StackOut {
  t: number;
  direction: "long" | "short";
  low: number;
  high: number;
  broken: number | null;
}

export interface StructureOut {
  kind: "bos" | "choch";
  direction: "up" | "down";
  level: number;
  swingTime: number;
  time: number;
}

export interface VerificationOut {
  patterns: RecordOut;
  byPattern: Record<string, RecordOut>;
  byScore: RecordOut[];
  first: RecordOut;
  double: RecordOut;
  baselineLong: RecordOut;
  baselineShort: RecordOut;
  candles: number;
  open: number;
  horizon: number;
  moveAtr: number;
  costPct: number;
}

export interface WallRecordOut {
  symbol: string;
  expiry: "all" | "next" | "7d" | "30d";
  walls: RecordOut;
  controls: RecordOut;
  call: RecordOut;
  put: RecordOut;
  open: number;
  bars: number;
  since?: number | null;
  until?: number | null;
  touches: WallTouchOut[];
  ruleset: string;
}

export interface WallTouchOut {
  t: number;
  side: "call" | "put";
  level: number;
  wall: boolean;
  outcome?: "held" | "broke" | null;
}

export interface ZoneOut {
  kind: "demand" | "supply";
  low: number;
  high: number;
  startTime: number;
  formedTime: number;
  endTime: number | null;
  tests: number;
  held: number;
  departureAtr: number;
}
