import { useEffect, useState } from "react";
import { MarketDataService } from "../../services/MarketDataService";
import { useConnectionSummary } from "../../custom-hooks/useConnectionSummary";
import { loadWatchlist, saveWatchlist } from "../../utils/watchlistStorage";
import SymbolSearch from "../../common-components/SymbolSearch";
import ConnectionStatus from "../dashboard/ConnectionStatus";
import PriceTable from "../dashboard/PriceTable";
import styles from "./DashboardPage.module.scss";

const EXCHANGES = ["BINANCE", "DELTA", "OKX"];
const TYPES = ["SPOT", "FUT"];

/** Live prices of your coins on every exchange, spot and perp. */
const DashboardPage: React.FC = () => {
  const [symbols, setSymbols] = useState<string[]>(() => loadWatchlist());
  const [searching, setSearching] = useState(false);
  const statuses = useConnectionSummary();

  useEffect(() => {
    saveWatchlist(symbols);
    if (symbols.length) MarketDataService.getInstance().startMarketData(symbols);
  }, [symbols]);

  const add = (symbol: string) =>
    setSymbols((prev) => (prev.includes(symbol) ? prev : [...prev, symbol]));
  const remove = (symbol: string) => {
    setSymbols((prev) => prev.filter((s) => s !== symbol));
    MarketDataService.getInstance().removeSymbol(symbol);
  };

  return (
    <main className={styles.page}>
      <div className={styles.pagehead}>
        <div>
          <h1>Dashboard</h1>
          <p>Live prices on Binance, Delta and OKX. Click a coin for its chart.</p>
        </div>
        <button type="button" className={styles.btn} onClick={() => setSearching(true)}>
          + Add coin
        </button>
      </div>
      <ConnectionStatus statuses={statuses} />
      <PriceTable
        symbols={symbols}
        types={TYPES}
        exchanges={EXCHANGES}
        hasData={true}
        removeSymbol={remove}
      />
      {searching && (
        <SymbolSearch
          title="Add a coin"
          added={symbols}
          onPick={add}
          onClose={() => setSearching(false)}
        />
      )}
    </main>
  );
};

export default DashboardPage;
