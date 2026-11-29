import { useEffect, useState } from "react";
import { MarketDataService } from "../services/MarketDataService";
import { TradeService } from "../services/TradeService";
import type { TradeEvent } from "../types/marketData";

const PUBLISH_MS = 250;
const MAX_KEPT = 50_000;
const NONE: TradeEvent[] = [];

/**
 * Binance perpetual trades newer than `after` (ms), published four times a second (`symbol`
 * null = off). Older trades are dropped as `after` moves forward with each engine refresh.
 */
export function useLiveTrades(symbol: string | null, after: number): TradeEvent[] {
  const [state, setState] = useState<{ symbol: string | null; trades: TradeEvent[] }>({
    symbol: null,
    trades: NONE,
  });
  useEffect(() => {
    if (!symbol) return;
    MarketDataService.getInstance().startMarketData(symbol);
    const svc = TradeService.getInstance();
    let buf = svc.getTrades("BINANCE", "FUT", symbol).filter((t) => t.timeStamp > after);
    let dirty = true;
    const off = svc.subscribe("BINANCE", "FUT", symbol, (t) => {
      if (t.timeStamp <= after) return;
      buf.push(t);
      if (buf.length > MAX_KEPT) buf = buf.slice(-MAX_KEPT);
      dirty = true;
    });
    const publish = () => {
      if (!dirty) return;
      dirty = false;
      setState({ symbol, trades: [...buf] });
    };
    publish();
    const timer = setInterval(publish, PUBLISH_MS);
    return () => {
      off();
      clearInterval(timer);
    };
  }, [symbol, after]);
  return state.symbol === symbol ? state.trades : NONE;
}
