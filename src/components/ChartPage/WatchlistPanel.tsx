import { Link } from "react-router-dom";
import type { Candle } from "../../types/marketData";
import { useLivePrice } from "../../custom-hooks/useLivePrice";
import { price, signedPct } from "../../utils/format";
import { COIN_NAMES } from "../../utils/symbolSearch";
import styles from "./ChartPage.module.scss";

/** 1h candles back for the change figure. */
const DAY_BARS = 24;

/** Change over the last 24 hours from 1h candles, using the live price when there is one. */
export function dayChange(candles: readonly Candle[], live: number | null): number | null {
  const last = candles[candles.length - 1];
  const now = live ?? last?.close;
  const ref = candles[Math.max(0, candles.length - 1 - DAY_BARS)]?.close;
  return now != null && ref ? ((now - ref) / ref) * 100 : null;
}

function Row({
  symbol,
  candles,
  current,
  onRemove,
}: {
  symbol: string;
  candles: readonly Candle[];
  current: boolean;
  onRemove: () => void;
}) {
  const live = useLivePrice("BINANCE", symbol, "FUT").price;
  const last = live ?? candles[candles.length - 1]?.close ?? null;
  const change = dayChange(candles, live);
  const tone = change == null ? "" : change >= 0 ? styles.up : styles.down;
  const base = symbol.split("-")[0];
  return (
    <li className={current ? styles.wlRowOn : styles.wlRow}>
      <Link
        to={`/chart/${symbol}`}
        aria-current={current ? "page" : undefined}
        title={COIN_NAMES[base] ?? symbol}
      >
        <span className={styles.wlSym}>
          <i aria-hidden="true">{base.slice(0, 1)}</i>
          {base}
          <small>USDT.P</small>
        </span>
        <span className={styles.num}>{last == null ? "—" : price(last)}</span>
        <span className={`${styles.num} ${tone}`}>
          {change == null ? "—" : signedPct(change, 2)}
        </span>
      </Link>
      <button
        type="button"
        className={styles.wlDel}
        aria-label={`Remove ${symbol}`}
        onClick={onRemove}
      >
        ✕
      </button>
    </li>
  );
}

/** TradingView-style watchlist on the right: symbol, last price, 24 h change. */
const WatchlistPanel: React.FC<{
  symbols: readonly string[];
  current: string;
  candles: ReadonlyMap<string, Candle[]>;
  onAdd: () => void;
  onRemove: (symbol: string) => void;
}> = ({ symbols, current, candles, onAdd, onRemove }) => (
  <aside className={styles.side} aria-label="Watchlist">
    <div className={styles.sideHead}>
      <b>Watchlist</b>
      <button type="button" onClick={onAdd} aria-label="Add a coin" title="Add a coin">
        +
      </button>
    </div>
    <div className={styles.wlCols} aria-hidden="true">
      <span>Symbol</span>
      <span>Last</span>
      <span>Chg%</span>
    </div>
    <ul className={styles.wlList}>
      {symbols.map((s) => (
        <Row
          key={s}
          symbol={s}
          candles={candles.get(s) ?? []}
          current={s === current}
          onRemove={() => onRemove(s)}
        />
      ))}
      {symbols.length === 0 && <li className={styles.wlEmpty}>Empty. Press + to add a coin.</li>}
    </ul>
  </aside>
);

export default WatchlistPanel;
