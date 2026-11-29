/**
 * TradingView-style symbol search: one row per coin (canonical `BASE-USDT`), with every
 * exchange and market it trades on. Pure: the listings come from `SymbolService`.
 *
 * Understands `btc`, `BTCUSDT`, `btc/usdt`, `BTCUSDT.P`, `binance:btcusdt` and coin names
 * (`bitcoin`). Ranking: exact ticker, ticker prefix, name prefix, ticker contains, name
 * contains; ties go to the more widely listed coin, then the popular list, then A–Z.
 */
import type { ExchangeName, MarketType } from "../types/marketData";

export type SearchExchange = ExchangeName;
export const SEARCH_EXCHANGES: readonly SearchExchange[] = ["BINANCE", "OKX", "DELTA"];

/** One instrument: a coin on one exchange in one market. */
export interface Listing {
  /** Canonical, e.g. `BTC-USDT`. */
  symbol: string;
  exchange: SearchExchange;
  market: MarketType;
}

export interface SearchRow {
  symbol: string;
  base: string;
  /** Full name when known (`Bitcoin`), else null. */
  name: string | null;
  listings: { exchange: SearchExchange; market: MarketType }[];
}

export interface SearchFilter {
  exchange: SearchExchange | "ALL";
  market: MarketType | "ALL";
}

export const QUOTE = "USDT";

/** Shown first and when the query is empty (most traded perps). */
export const POPULAR: readonly string[] = [
  "BTC",
  "ETH",
  "SOL",
  "XRP",
  "BNB",
  "DOGE",
  "ADA",
  "LINK",
  "AVAX",
  "SUI",
  "TRX",
  "LTC",
  "DOT",
  "TON",
  "NEAR",
  "PEPE",
  "SHIB",
  "WIF",
  "APT",
  "ARB",
];

/** Names of well-known coins, so `bitcoin` or `solana` finds the ticker. */
export const COIN_NAMES: Readonly<Record<string, string>> = {
  BTC: "Bitcoin",
  ETH: "Ethereum",
  SOL: "Solana",
  XRP: "XRP",
  BNB: "BNB",
  DOGE: "Dogecoin",
  ADA: "Cardano",
  LINK: "Chainlink",
  AVAX: "Avalanche",
  SUI: "Sui",
  TRX: "TRON",
  LTC: "Litecoin",
  DOT: "Polkadot",
  TON: "Toncoin",
  NEAR: "NEAR Protocol",
  PEPE: "Pepe",
  SHIB: "Shiba Inu",
  WIF: "dogwifhat",
  APT: "Aptos",
  ARB: "Arbitrum",
  OP: "Optimism",
  POL: "Polygon",
  ATOM: "Cosmos",
  UNI: "Uniswap",
  AAVE: "Aave",
  FIL: "Filecoin",
  ETC: "Ethereum Classic",
  XLM: "Stellar",
  HBAR: "Hedera",
  ICP: "Internet Computer",
  BCH: "Bitcoin Cash",
  INJ: "Injective",
  SEI: "Sei",
  TIA: "Celestia",
  RNDR: "Render",
  RENDER: "Render",
  FET: "Artificial Superintelligence Alliance",
  BONK: "Bonk",
  FLOKI: "Floki",
  ENA: "Ethena",
  JUP: "Jupiter",
  WLD: "Worldcoin",
  ALGO: "Algorand",
  VET: "VeChain",
  S: "Sonic",
  HYPE: "Hyperliquid",
  TAO: "Bittensor",
  ONDO: "Ondo",
  TRUMP: "Official Trump",
  KAS: "Kaspa",
  MKR: "Maker",
  LDO: "Lido DAO",
  CRV: "Curve",
};

const QUOTES = ["USDT", "USDC", "USD", "PERP"];

/** What the user typed, split into an optional exchange, the ticker part and the raw text. */
export interface ParsedQuery {
  exchange: SearchExchange | null;
  /** Upper-case ticker text with separators and the quote removed (`BTCUSDT.P` → `BTC`). */
  ticker: string;
  /** Lower-case text as typed, for name matching (`bitcoin`). */
  text: string;
}

export function parseQuery(raw: string): ParsedQuery {
  let q = raw.trim();
  let exchange: SearchExchange | null = null;
  const colon = q.indexOf(":");
  if (colon > 0) {
    const ex = q.slice(0, colon).toUpperCase();
    if ((SEARCH_EXCHANGES as readonly string[]).includes(ex)) exchange = ex as SearchExchange;
    q = q.slice(colon + 1);
  }
  const text = q.toLowerCase().trim();
  let ticker = q
    .toUpperCase()
    .replace(/\.P$/, "")
    .replace(/[\s/_:.-]+/g, "");
  for (const quote of QUOTES) {
    if (ticker.length > quote.length && ticker.endsWith(quote)) {
      ticker = ticker.slice(0, -quote.length);
      break;
    }
  }
  return { exchange, ticker, text };
}

const baseOf = (symbol: string) => symbol.split("-")[0];

/** One row per coin, listings in a fixed exchange order, rows A–Z. */
export function groupListings(listings: readonly Listing[]): SearchRow[] {
  const rows = new Map<string, SearchRow>();
  for (const l of listings) {
    let row = rows.get(l.symbol);
    if (!row) {
      const base = baseOf(l.symbol);
      row = { symbol: l.symbol, base, name: COIN_NAMES[base] ?? null, listings: [] };
      rows.set(l.symbol, row);
    }
    if (!row.listings.some((x) => x.exchange === l.exchange && x.market === l.market))
      row.listings.push({ exchange: l.exchange, market: l.market });
  }
  const exOrder = (e: SearchExchange) => SEARCH_EXCHANGES.indexOf(e);
  for (const row of rows.values())
    row.listings.sort(
      (a, b) => exOrder(a.exchange) - exOrder(b.exchange) || (a.market === "FUT" ? -1 : 1),
    );
  return [...rows.values()].sort((a, b) => a.symbol.localeCompare(b.symbol));
}

/** Rows for coins that have no listing loaded yet (exchange lists unreachable). */
export function placeholderRows(symbols: readonly string[]): SearchRow[] {
  return symbols.map((symbol) => {
    const base = baseOf(symbol);
    return { symbol, base, name: COIN_NAMES[base] ?? null, listings: [] };
  });
}

/** Match quality, lower is better; null when the row does not match. */
export function matchRank(row: SearchRow, q: ParsedQuery): number | null {
  if (!q.ticker && !q.text) return 5;
  const name = row.name?.toLowerCase() ?? "";
  if (q.ticker && row.base === q.ticker) return 0;
  if (q.ticker && row.base.startsWith(q.ticker)) return 1;
  if (q.text.length >= 2 && name.startsWith(q.text)) return 2;
  if (q.ticker && row.base.includes(q.ticker)) return 3;
  if (q.text.length >= 3 && name.includes(q.text)) return 4;
  return null;
}

/** Search, filter and rank. Listings outside the filter are dropped from each row. */
export function searchSymbols(
  rows: readonly SearchRow[],
  raw: string,
  filter: SearchFilter,
  limit = 50,
): SearchRow[] {
  const q = parseQuery(raw);
  const exchange = q.exchange ?? (filter.exchange === "ALL" ? null : filter.exchange);
  const popular = (base: string) => {
    const i = POPULAR.indexOf(base);
    return i === -1 ? POPULAR.length : i;
  };
  const scored: { row: SearchRow; rank: number }[] = [];
  for (const row of rows) {
    const listings = row.listings.filter(
      (l) =>
        (!exchange || l.exchange === exchange) &&
        (filter.market === "ALL" || l.market === filter.market),
    );
    // A coin with no listing loaded passes only the "All" filters.
    const filtered = exchange !== null || filter.market !== "ALL";
    if (filtered && listings.length === 0) continue;
    const rank = matchRank(row, q);
    if (rank === null) continue;
    // Empty query: popular coins only, in their order.
    if (rank === 5 && popular(row.base) === POPULAR.length) continue;
    scored.push({ row: { ...row, listings }, rank });
  }
  scored.sort(
    (a, b) =>
      a.rank - b.rank ||
      popular(a.row.base) - popular(b.row.base) ||
      b.row.listings.length - a.row.listings.length ||
      a.row.symbol.localeCompare(b.row.symbol),
  );
  return scored.slice(0, limit).map((s) => s.row);
}

/** Where the typed ticker sits in the symbol, for highlighting: [start, end) or null. */
export function highlight(symbol: string, raw: string): [number, number] | null {
  const { ticker } = parseQuery(raw);
  if (!ticker) return null;
  const i = baseOf(symbol).indexOf(ticker);
  return i === -1 ? null : [i, i + ticker.length];
}
