import { useCallback, useSyncExternalStore } from "react";
import { DerivativesService, type Derivatives } from "../services/DerivativesService";

/** Open interest, funding and liquidations for `symbol`; polling runs only while used. */
export function useDerivatives(symbol: string): Derivatives {
  const subscribe = useCallback(
    (cb: () => void) => DerivativesService.getInstance().subscribe(symbol, cb),
    [symbol],
  );
  const get = useCallback(() => DerivativesService.getInstance().getSnapshot(symbol), [symbol]);
  return useSyncExternalStore(subscribe, get, get);
}
