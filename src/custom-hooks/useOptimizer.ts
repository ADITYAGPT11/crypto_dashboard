import type { ConfigOut, OptimizerOut, ResultsOut } from "../api/schema";
import type { ResourceState } from "../services/ApiResource";
import { optimizerApi } from "../services/OptimizerApi";
import { useResource } from "./useAnalysisApi";

export function useOptimizerOverview(): ResourceState<OptimizerOut> {
  return useResource(optimizerApi().overview, "all");
}

export function useOptimizerResults(id: string | null): ResourceState<ResultsOut> {
  return useResource(optimizerApi().results, id);
}

export function useOptimizerConfig(
  id: string | null,
  index: number | null,
): ResourceState<ConfigOut> {
  return useResource(optimizerApi().config, id && index !== null ? `${id}|${index}` : null);
}
