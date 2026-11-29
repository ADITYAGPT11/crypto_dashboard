import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import SymbolSearch from "../../common-components/SymbolSearch";
import styles from "./MarketOverview.module.scss";

/** Opens the shared symbol search (⌘K / Ctrl K); picking a coin opens its chart. */
const CoinSearch: React.FC = () => {
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen(true);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <div className={styles.search}>
      <button type="button" className={styles.searchBox} onClick={() => setOpen(true)}>
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          aria-hidden="true"
        >
          <circle cx="11" cy="11" r="7" />
          <path d="M20 20l-3.5-3.5" />
        </svg>
        <span className={styles.searchHint}>Search a coin, e.g. SOL, bitcoin, okx:eth</span>
        <kbd aria-hidden="true">⌘K</kbd>
      </button>
      {open && (
        <SymbolSearch
          title="Search coins"
          onPick={(s) => void navigate(`/chart/${s}`)}
          onClose={() => setOpen(false)}
        />
      )}
    </div>
  );
};

export default CoinSearch;
