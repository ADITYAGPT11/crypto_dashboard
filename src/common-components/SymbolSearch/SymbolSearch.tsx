import { useEffect, useMemo, useRef, useState } from "react";
import { useSymbolListings } from "../../custom-hooks/useSymbolListings";
import {
  highlight,
  placeholderRows,
  POPULAR,
  QUOTE,
  SEARCH_EXCHANGES,
  searchSymbols,
  type SearchFilter,
  type SearchRow,
} from "../../utils/symbolSearch";
import styles from "./SymbolSearch.module.scss";

interface Props {
  title: string;
  /** Text already typed (a key pressed on the chart opens the search with it). */
  initial?: string;
  onPick: (symbol: string) => void;
  onClose: () => void;
  /** Symbols marked "added" (the Dashboard's table). */
  added?: readonly string[];
}

const RECENT_KEY = "symbolSearch:recent";
const loadRecent = (): string[] => {
  try {
    const v: unknown = JSON.parse(localStorage.getItem(RECENT_KEY) ?? "[]");
    return Array.isArray(v) ? v.filter((s): s is string => typeof s === "string").slice(0, 6) : [];
  } catch {
    return [];
  }
};
const saveRecent = (symbol: string) => {
  try {
    const next = [symbol, ...loadRecent().filter((s) => s !== symbol)].slice(0, 6);
    localStorage.setItem(RECENT_KEY, JSON.stringify(next));
  } catch {
    // storage blocked: recents are a convenience only
  }
};

const EX_LABEL = { BINANCE: "Binance", OKX: "OKX", DELTA: "Delta" } as const;

function Ticker({ row, query }: { row: SearchRow; query: string }) {
  const h = highlight(row.symbol, query);
  if (!h) return <b>{row.symbol}</b>;
  return (
    <b>
      {row.symbol.slice(0, h[0])}
      <mark>{row.symbol.slice(h[0], h[1])}</mark>
      {row.symbol.slice(h[1])}
    </b>
  );
}

/** TradingView-style symbol search: type, arrow keys, Enter. Escape or a backdrop click closes. */
const SymbolSearch: React.FC<Props> = ({ title, initial = "", onPick, onClose, added = [] }) => {
  const [query, setQuery] = useState(initial);
  const [filter, setFilter] = useState<SearchFilter>({ exchange: "ALL", market: "ALL" });
  const [active, setActive] = useState(0);
  const listRef = useRef<HTMLUListElement>(null);
  const { rows, failed, loading } = useSymbolListings();
  const [recent] = useState(loadRecent);

  // Until an exchange list arrives, the popular coins and recents are still searchable.
  const pool = useMemo(() => {
    if (rows.length) return rows;
    return placeholderRows([...new Set([...recent, ...POPULAR.map((b) => `${b}-${QUOTE}`)])]);
  }, [rows, recent]);
  const results = useMemo(() => {
    const found = searchSymbols(pool, query, filter);
    if (query.trim()) return found;
    // Empty query: recents first, then popular.
    const byRecent = recent.flatMap((s) => found.filter((r) => r.symbol === s));
    return [...byRecent, ...found.filter((r) => !recent.includes(r.symbol))];
  }, [pool, query, filter, recent]);

  useEffect(() => {
    listRef.current?.querySelector(`[data-i="${active}"]`)?.scrollIntoView({ block: "nearest" });
  }, [active]);
  useEffect(() => {
    const prev = document.activeElement as HTMLElement | null;
    return () => prev?.focus();
  }, []);

  const pick = (symbol: string) => {
    saveRecent(symbol);
    onPick(symbol);
    onClose();
  };
  const onKey = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowDown") setActive((a) => Math.min(a + 1, results.length - 1));
    else if (e.key === "ArrowUp") setActive((a) => Math.max(a - 1, 0));
    else if (e.key === "Enter" && results[active]) pick(results[active].symbol);
    else if (e.key === "Escape") onClose();
    else return;
    e.preventDefault();
  };

  const chip = <K extends keyof SearchFilter>(key: K, value: SearchFilter[K], label: string) => (
    <button
      key={String(value)}
      type="button"
      className={filter[key] === value ? styles.chipOn : styles.chip}
      aria-pressed={filter[key] === value}
      onClick={() => {
        setFilter({ ...filter, [key]: value });
        setActive(0);
      }}
    >
      {label}
    </button>
  );

  return (
    <div className={styles.backdrop} onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className={styles.box} role="dialog" aria-modal="true" aria-label={title}>
        <div className={styles.inputRow}>
          <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
            <circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" strokeWidth="2" />
            <path d="M20 20l-4-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
          </svg>
          <input
            autoFocus
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setActive(0);
            }}
            onKeyDown={onKey}
            placeholder="Search: btc, bitcoin, BTCUSDT.P, okx:sol"
            aria-label={title}
            role="combobox"
            aria-expanded="true"
            aria-controls="symbol-results"
            aria-activedescendant={results[active] ? `sym-${active}` : undefined}
            spellCheck={false}
            autoComplete="off"
          />
          <button type="button" className={styles.close} onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>
        <div className={styles.filters}>
          <div role="group" aria-label="Exchange">
            {chip("exchange", "ALL", "All")}
            {SEARCH_EXCHANGES.map((ex) => chip("exchange", ex, EX_LABEL[ex]))}
          </div>
          <div role="group" aria-label="Market">
            {chip("market", "ALL", "All")}
            {chip("market", "FUT", "Perp")}
            {chip("market", "SPOT", "Spot")}
          </div>
        </div>
        {!query.trim() && results.length > 0 && (
          <p className={styles.section}>{recent.length ? "Recent and popular" : "Popular"}</p>
        )}
        <ul id="symbol-results" ref={listRef} className={styles.list} role="listbox">
          {results.map((row, i) => (
            <li
              key={row.symbol}
              id={`sym-${i}`}
              data-i={i}
              role="option"
              aria-selected={i === active}
              className={i === active ? styles.rowOn : styles.row}
              onMouseEnter={() => setActive(i)}
              onClick={() => pick(row.symbol)}
            >
              <span className={styles.avatar} aria-hidden="true">
                {row.base.slice(0, 1)}
              </span>
              <span className={styles.name}>
                <Ticker row={row} query={query} />
                <small>{row.name ?? `${row.base} / Tether`}</small>
              </span>
              {added.includes(row.symbol) && <span className={styles.added}>Added</span>}
              <span className={styles.badges}>
                {SEARCH_EXCHANGES.map((ex) => {
                  const markets = row.listings.filter((l) => l.exchange === ex);
                  if (!markets.length) return null;
                  return (
                    <span key={ex} className={styles.badge} title={`${EX_LABEL[ex]}`}>
                      {EX_LABEL[ex]}
                      <i>
                        {markets.map((m) => (m.market === "FUT" ? "Perp" : "Spot")).join(" · ")}
                      </i>
                    </span>
                  );
                })}
              </span>
            </li>
          ))}
          {results.length === 0 && (
            <li className={styles.empty}>
              {loading ? "Loading exchange lists…" : `No coin matches “${query}”.`}
            </li>
          )}
        </ul>
        <p className={styles.foot}>
          <span>
            <kbd>↑</kbd>
            <kbd>↓</kbd> move · <kbd>Enter</kbd> open · <kbd>Esc</kbd> close
          </span>
          <span>
            {failed.length > 0
              ? `Couldn't load: ${failed.join(", ")}`
              : "Chart candles: Binance perpetual"}
          </span>
        </p>
      </div>
    </div>
  );
};

export default SymbolSearch;
