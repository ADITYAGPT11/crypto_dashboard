import { useEffect, useMemo, useState } from "react";
import { SymbolService } from "../services/SymbolService";
import { groupListings, type SearchRow } from "../utils/symbolSearch";

/** Search rows for every listed coin, updated as each exchange's list arrives. */
export function useSymbolListings(): { rows: SearchRow[]; failed: string[]; loading: boolean } {
  const service = SymbolService.getInstance();
  const [version, setVersion] = useState(0);
  useEffect(() => service.subscribe(() => setVersion((v) => v + 1)), [service]);
  return useMemo(() => {
    void version; // recompute on every update
    const states = [...service.getStates()];
    return {
      rows: groupListings(service.getListings()),
      failed: states.filter(([, s]) => s === "failed").map(([k]) => k),
      loading: states.length === 0 || states.some(([, s]) => s === "loading"),
    };
  }, [service, version]);
}
