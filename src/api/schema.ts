/**
 * GENERATED from the backend's OpenAPI schemas by `npm run api:types`. Do not edit.
 * Source: backend/src/greenmtm/api/schemas.py
 */

export interface AccountIn {
  capital?: number;
  sizing?: "risk" | "fraction" | "notional";
  riskPct?: number;
  fractionPct?: number;
  notional?: number;
  maxPositions?: number;
  maxExposurePct?: number;
  maxOpenRiskPct?: number;
  leverage?: number;
  compounding?: boolean;
  feePct?: number;
  slippagePct?: number;
  funding?: boolean;
  minNotional?: number;
}

export interface AccountOut {
  capital: number;
  sizing: "risk" | "fraction" | "notional";
  riskPct: number;
  fractionPct: number;
  notional: number;
  maxPositions: number;
  maxExposurePct: number;
  maxOpenRiskPct: number;
  leverage: number;
  compounding: boolean;
  feePct: number;
  slippagePct: number;
  funding: boolean;
  minNotional: number;
}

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

export interface AxisOut {
  id: "ema" | "tf" | "angle" | "angle_lb" | "rr" | "atr" | "mult" | "stop";
  dimension: string;
  label: string;
  values: string[];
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

export interface Compare {
  op: "gt" | "gte" | "lt" | "lte" | "crosses_above" | "crosses_below";
  left: number | string;
  right: number | string;
}

export interface ConfigOut {
  index: number;
  label: string;
  values: Record<string, string>;
  figures: Record<string, number | null>;
  neighbours: NeighbourOut[];
  times: number[];
  equity: number[];
  drawdown: number[];
  positions: number[];
  marginPct: number[];
  exposurePct: number[];
  months: MonthOut[];
  coins: GroupOut[];
  sides: GroupOut[];
  regimes: GroupOut[];
  reasons: Record<string, number>;
  skipped: Record<string, number>;
  trades: TradeOut[];
  tradesTotal: number;
  split: number;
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

export interface CountOut {
  total: number;
  distinct: number;
  axes: AxisOut[];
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

export interface DsrOut {
  basis: string;
  trials: number;
  sr0: number;
  dsr?: number | null;
}

export interface EntrySpec {
  trigger: Compare | Trend | Group | Not;
  confirm?: Compare | Trend | Group | Not | null;
  cancel?: Compare | Trend | Group | Not | null;
  window?: number | string;
  level?: number | string | null;
}

export interface ExitSpec {
  stop?: StopSpec;
  target_r?: number | string | null;
  invalidation?: boolean;
  time_bars?: number | string | null;
  exit_when?: Compare | Trend | Group | Not | null;
}

export interface ExperimentOut {
  id: string;
  name: string;
  createdAt: number;
  status: "queued" | "running" | "paused" | "cancelled" | "done" | "failed";
  total: number;
  done: number;
  fingerprint?: string | null;
  startedAt?: number | null;
  finishedAt?: number | null;
  seconds: number;
  error?: string | null;
  phase?: string | null;
  message?: string | null;
  rate?: number | null;
  etaS?: number | null;
  spec: SpecOut;
}

export interface FeatureArgOut {
  name: string;
  kind: "int" | "float" | "source" | "feature";
  default?: number | string | null;
  lo: number;
  hi: number;
}

export interface FeatureSpec {
  type: string;
  args?: Record<string, number | string>;
  on?: string | null;
}

export interface FeatureTypeOut {
  type: string;
  label: string;
  args: FeatureArgOut[];
  outputs: string[];
  price: boolean;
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

export interface Group {
  op: "all" | "any";
  of: (Compare | Trend | Group | Not)[];
}

export interface GroupOut {
  name: string;
  trades: number;
  net: number;
  winRate: number;
  wrLow: number;
  wrHigh: number;
  pf: number;
  expectancyR: number;
}

export interface HealthOut {
  ok: boolean;
  ruleset: string;
}

export interface LabConfigOut {
  index: number;
  label: string;
  values: Record<string, string>;
  figures: Record<string, number | null>;
  stressed: Record<string, number>;
  times: number[];
  equity: number[];
  drawdown: number[];
  months: MonthOut[];
  coins: GroupOut[];
  sides: GroupOut[];
  regimes: GroupOut[];
  reasons: Record<string, number>;
  skipped: Record<string, number>;
  trades: TradeOut[];
  tradesTotal: number;
  split: number;
  monteCarlo: McTestOut[];
}

export interface LabCountOut {
  total: number;
  valid: number;
  distinct: number;
  toRun: number;
  params: LabParamOut[];
  timeframes: string[];
  ledgerTrials: number;
  trialsAfter: number;
  luckSharpe: number;
  question: string;
}

export interface LabExperimentOut {
  id: string;
  name: string;
  createdAt: number;
  status: "queued" | "running" | "paused" | "cancelled" | "done" | "failed";
  total: number;
  done: number;
  fingerprint?: string | null;
  startedAt?: number | null;
  finishedAt?: number | null;
  seconds: number;
  error?: string | null;
  phase?: string | null;
  message?: string | null;
  rate?: number | null;
  etaS?: number | null;
  robustness?: "none" | "queued" | "running" | "done" | "failed";
  strategy: string;
  question: string;
  method: string;
  symbols: string[];
  since: number;
  until: number;
  config: Record<string, unknown>;
}

export interface LabOut {
  templates: TemplateOut[];
  features: FeatureTypeOut[];
  prices: string[];
  universe: string[];
  timeframes: string[];
  defaults: AccountOut;
  maxCombinations: number;
  workers: number;
  experiments: LabExperimentOut[];
  questions: QuestionOut[];
}

export interface LabParamOut {
  name: string;
  label: string;
  values: string[];
  numeric: boolean;
}

export interface LabQuestionOut {
  id: string;
  trials: number;
  experiments: number;
  since?: number | null;
}

export interface LabResultsOut {
  id: string;
  total: number;
  done: number;
  tests: number;
  params: LabParamOut[];
  sort: string;
  rows: LabRowOut[];
}

export interface LabRobustnessOut {
  status: "none" | "queued" | "running" | "done" | "failed";
  error?: string | null;
  result?: RobustnessOut | null;
}

export interface LabRowOut {
  index: number;
  label: string;
  values: string[];
  copies: number;
  sharpe: number;
  netPct: number;
  maxDdPct: number;
  pf: number;
  trades: number;
  winRate: number;
  oosNetPct: number;
  plateau?: number | null;
}

export interface LabRunIn {
  name?: string;
  spec: StrategySpec;
  account?: AccountIn;
  symbols: string[];
  days?: number;
  since?: number | null;
  until?: number | null;
  isFraction?: number;
  search?: SearchIn;
  question?: string;
}

export interface LabSliceOut {
  x: LabParamOut;
  y: LabParamOut;
  metric: string;
  agg: "median" | "max" | "mean";
  cells: (number | null)[][];
  bestIndex?: number | null;
}

export interface LabWfOut {
  passed: number;
  tested: number;
  fitness: string;
  passWfePct: number;
  passRunsPct: number;
}

export interface LineOut {
  a: PointOut;
  b: PointOut;
  label: string;
}

export interface McStatOut {
  p5: number;
  p25: number;
  p50: number;
  p75: number;
  p95: number;
}

export interface McTestOut {
  key: string;
  label: string;
  netPct: McStatOut;
  maxDdPct: McStatOut;
  pLoss: number;
  pRuin: number;
}

export interface MetricOut {
  key: string;
  label: string;
  better: "high" | "low";
  unit: string;
}

export interface ModelCheckOut {
  id: "context" | "arrival" | "reaction" | "invalidation";
  passed: boolean;
  detail: string;
}

export interface MonteCarloOut {
  index: number;
  trades: number;
  sims: number;
  seed: number;
  skipPct: number;
  ruinDdPct: number;
  baseNetPct: number;
  baseMaxDdPct: number;
  tests: McTestOut[];
  fanX: number[];
  fan: Record<string, number[]>;
}

export interface MonthOut {
  month: string;
  retPct: number;
  pnl: number;
  trades: number;
}

export interface NeighbourOut {
  index: number;
  axis: string;
  value: string;
  netPct?: number | null;
  maxDdPct?: number | null;
  pf?: number | null;
  trades?: number | null;
  robust?: number | null;
}

export interface Not {
  op: "not";
  cond: Compare | Trend | Group | Not;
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

export interface OptimizerOut {
  defaults: SpecOut;
  universe: string[];
  timeframes: string[];
  maxCombinations: number;
  workers: number;
  experiments: ExperimentOut[];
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

export interface ParamDef {
  values?: (number | string | number[] | null)[];
  range?: RangeDef | null;
  label?: string;
}

export interface PatternOut {
  id: string;
  label: string;
  kind: "chart" | "candlestick";
  bias: "long" | "short" | "either";
  source: string;
  summary: string;
}

export interface PboOut {
  pbo: number;
  blocks: number;
  combinations: number;
  configs: number;
  medianRankPct: number;
  oosLossPct: number;
}

export interface PlateauOut {
  bestSharpe: number;
  bestNeighbourMedian?: number | null;
  plateauSharpe: number;
  neighbours: number;
  edges: string[];
}

export interface PointOut {
  time: number;
  price: number;
  label: string;
}

export interface QuestionOut {
  id: string;
  trials: number;
}

export interface RangeDef {
  min: number;
  max: number;
  step: number;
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

export interface ResultsOut {
  id: string;
  total: number;
  done: number;
  distinct: number;
  axes: AxisOut[];
  metrics: MetricOut[];
  columns: Record<string, (number | null)[]>;
  best: number[];
  robust: number[];
  minTrades: number;
  luckSharpe: number;
}

export interface RobustnessOut {
  bestIndex: number;
  bestLabel: string;
  plateauIndex: number;
  plateauLabel: string;
  best: Record<string, number>;
  trials: TrialsOut;
  dsr: DsrOut[];
  pbo?: PboOut | null;
  spaCash?: SpaOut | null;
  spaBasket?: SpaOut | null;
  walkforward: LabWfOut;
  plateau: PlateauOut;
  stress?: StressOut | null;
  verdicts: VerdictOut[];
  edge: boolean;
  question: LabQuestionOut;
  seconds: number;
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

export interface SearchIn {
  method?: "grid" | "random";
  samples?: number;
  seed?: number;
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

export interface SpaOut {
  pValue: number;
  statistic: number;
  configs: number;
  reps: number;
  bestExcessAnnPct: number;
  beating: number;
}

export interface SpecIn {
  name?: string;
  ema: [number, number][];
  tf: ("5m" | "15m" | "30m" | "1h" | "2h" | "4h" | "1d")[];
  angle: number[];
  angleLb: number[];
  rr: (number | null)[];
  atr: number[];
  mult: number[];
  stop: ("ref" | "atr" | "trail")[];
  window?: number;
  account: AccountIn;
  symbols: string[];
  days?: number;
  since?: number | null;
  until?: number | null;
  isFraction?: number;
}

export interface SpecOut {
  ema: [number, number][];
  tf: string[];
  angle: number[];
  angleLb: number[];
  rr: (number | null)[];
  atr: number[];
  mult: number[];
  stop: string[];
  window: number;
  account: AccountOut;
  symbols: string[];
  since: number;
  until: number;
  isFraction: number;
  version: string;
}

export interface StackOut {
  t: number;
  direction: "long" | "short";
  low: number;
  high: number;
  broken: number | null;
}

export interface StopSpec {
  kind?: string;
  mult?: number | string;
  atr?: string;
}

export interface StrategySpec {
  id: string;
  version?: number;
  name: string;
  description?: string;
  sides?: "both" | "long" | "short";
  timeframe: string;
  params?: Record<string, ParamDef>;
  constraints?: string[];
  features: Record<string, FeatureSpec>;
  entry: EntrySpec;
  exits?: ExitSpec;
}

export interface StressOut {
  netPct: number;
  sharpe: number;
  maxDdPct: number;
  trades: number;
}

export interface StructureOut {
  kind: "bos" | "choch";
  direction: "up" | "down";
  level: number;
  swingTime: number;
  time: number;
}

export interface TemplateOut {
  id: string;
  name: string;
  description: string;
  spec: Record<string, unknown>;
}

export interface TradeOut {
  coin: string;
  side: "long" | "short";
  signalTime: number;
  entryTime: number;
  exitTime: number;
  entry: number;
  exit: number;
  qty: number;
  notional: number;
  pnl: number;
  fees: number;
  funding: number;
  r: number;
  mfeR: number;
  maeR: number;
  reason: "ref" | "stop" | "trail" | "target" | "end" | "exit" | "time";
  regime: string;
}

export interface Trend {
  op: "rising" | "falling";
  arg: number | string;
  bars?: number | string;
}

export interface TrialsOut {
  run: number;
  ledger: number;
  effective: number;
  meanCorrelation: number;
  sharpeVariance: number;
}

export interface VerdictOut {
  key: string;
  status: "pass" | "warn" | "fail" | "info";
  title: string;
  text: string;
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

export interface WalkForwardIn {
  fitness?: "sharpe" | "net" | "plateau";
  runs?: number[] | null;
  oosPcts?: number[] | null;
  minTrades?: number;
}

export interface WalkForwardOut {
  status: "none" | "queued" | "running" | "done" | "failed";
  message?: string;
  error?: string | null;
  fitness?: string | null;
  runs?: number[];
  oosPcts?: number[];
  minTrades?: number;
  passWfePct?: number;
  passRunsPct?: number;
  cells?: (WfCellOut | null)[][];
  passed?: number;
  tested?: number;
  finishedAt?: number | null;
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

export interface WfCellOut {
  runs: number;
  oosPct: number;
  isDays: number;
  oosDays: number;
  netPct: number;
  cagrPct: number;
  maxDdPct: number;
  sharpe: number;
  wfePct?: number | null;
  profitableRunsPct: number;
  trades: number;
  baseNetPct: number;
  passed: boolean;
  segments: WfSegmentOut[];
  curveTimes: number[];
  curveEquity: number[];
}

export interface WfSegmentOut {
  isFrom: number;
  isTo: number;
  oosFrom: number;
  oosTo: number;
  index?: number | null;
  label?: string | null;
  isSharpe: number;
  isNetPct: number;
  oosNetPct: number;
  oosTrades: number;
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
