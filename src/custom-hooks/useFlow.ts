import { useCallback, useSyncExternalStore } from "react";
import { FlowService, type FlowSnapshot } from "../services/FlowService";

/** Every venue's flow for `symbol` from the engine; the stream runs only while used. */
export function useFlow(symbol: string): FlowSnapshot {
  const subscribe = useCallback(
    (cb: () => void) => FlowService.getInstance().subscribe(symbol, cb),
    [symbol],
  );
  const get = useCallback(() => FlowService.getInstance().getSnapshot(symbol), [symbol]);
  return useSyncExternalStore(subscribe, get, get);
}
