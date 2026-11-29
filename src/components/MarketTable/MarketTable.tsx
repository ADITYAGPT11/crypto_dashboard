import { useState } from "react";
import { useConnectionSummary } from "../../custom-hooks/useConnectionSummary";
import SymbolSearch from "../../common-components/SymbolSearch";
import ConnectionStatus from "../dashboard/ConnectionStatus";
import PriceTable from "../dashboard/PriceTable";
import styles from "./MarketTable.module.scss";

const EXCHANGES = ["BINANCE", "DELTA", "OKX"];
const TYPES = ["SPOT", "FUT"];

/** Live prices of your coins on every exchange, spot and perp, with "+ Add coin". */
const MarketTable: React.FC<{
  symbols: string[];
  onAdd: (symbol: string) => void;
  onRemove: (symbol: string) => void;
}> = ({ symbols, onAdd, onRemove }) => {
  const [searching, setSearching] = useState(false);
  const statuses = useConnectionSummary();
  return (
    <section className={styles.card} aria-labelledby="market-table-title">
      <div className={styles.head}>
        <div>
          <h2 id="market-table-title">Market table</h2>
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
        removeSymbol={onRemove}
      />
      {searching && (
        <SymbolSearch
          title="Add a coin"
          added={symbols}
          onPick={onAdd}
          onClose={() => setSearching(false)}
        />
      )}
    </section>
  );
};

export default MarketTable;
