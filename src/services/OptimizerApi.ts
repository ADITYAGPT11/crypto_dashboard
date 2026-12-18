/**
 * The strategy optimizer (engine `optimize/`) as shared resources plus its actions.
 *
 * - overview (form defaults + every experiment): every 2 s while one runs, else every 20 s;
 * - results of one experiment (columns over the grid): every 5 s while it runs, else once;
 * - one configuration in full (re-run by the engine): once per key;
 * - walk-forward matrix of one experiment: every 2 s while queued or running, else once;
 * - Monte Carlo tests of one configuration: once per key.
 */
import { apiGet, apiSend, apiUrl } from "../api/client";
import type {
  ConfigOut,
  CountOut,
  ExperimentOut,
  MonteCarloOut,
  OptimizerOut,
  ResultsOut,
  SpecIn,
  WalkForwardIn,
  WalkForwardOut,
} from "../api/schema";
import { ApiResource } from "./ApiResource";

const ACTIVE = new Set(["queued", "running"]);

function createResources() {
  return {
    overview: new ApiResource<OptimizerOut>({
      fetch: () => apiGet<OptimizerOut>("/optimize"),
      refreshIn: (d) => (d.experiments.some((e) => ACTIVE.has(e.status)) ? 2_000 : 20_000),
    }),
    results: new ApiResource<ResultsOut>({
      fetch: (id) => apiGet<ResultsOut>(`/optimize/experiments/${id}/results`),
      refreshIn: (d) => (d.done < d.total ? 5_000 : null),
    }),
    config: new ApiResource<ConfigOut>({
      fetch: (key) => {
        const [id, index] = key.split("|");
        return apiGet<ConfigOut>(`/optimize/experiments/${id}/config/${index}`);
      },
    }),
    walkForward: new ApiResource<WalkForwardOut>({
      fetch: (id) => apiGet<WalkForwardOut>(`/optimize/experiments/${id}/walkforward`),
      refreshIn: (d) => (ACTIVE.has(d.status) ? 2_000 : null),
    }),
    monteCarlo: new ApiResource<MonteCarloOut>({
      fetch: (key) => {
        const [id, index] = key.split("|");
        return apiGet<MonteCarloOut>(`/optimize/experiments/${id}/montecarlo/${index}`);
      },
    }),
  };
}

let resources: ReturnType<typeof createResources> | null = null;

export function optimizerApi(): ReturnType<typeof createResources> {
  resources ??= createResources();
  return resources;
}

export function resetOptimizerApi(): void {
  resources = null;
}

export type ExperimentAction = "pause" | "resume" | "cancel" | "rerun";

export async function countSpec(spec: SpecIn): Promise<CountOut> {
  return apiSend<CountOut>("POST", "/optimize/count", spec);
}

export async function createExperiment(spec: SpecIn): Promise<ExperimentOut> {
  const e = await apiSend<ExperimentOut>("POST", "/optimize/experiments", spec);
  await optimizerApi().overview.refresh("all");
  return e;
}

export async function experimentAction(
  id: string,
  action: ExperimentAction,
): Promise<ExperimentOut> {
  const e = await apiSend<ExperimentOut>("POST", `/optimize/experiments/${id}/${action}`);
  await optimizerApi().overview.refresh("all");
  return e;
}

export async function deleteExperiment(id: string): Promise<void> {
  await apiSend<{ ok: boolean }>("DELETE", `/optimize/experiments/${id}`);
  await optimizerApi().overview.refresh("all");
}

export function exportUrl(id: string, format: "csv" | "json"): string {
  return apiUrl(`/optimize/experiments/${id}/export`, { format });
}

export async function startWalkForward(id: string, body: WalkForwardIn): Promise<WalkForwardOut> {
  const w = await apiSend<WalkForwardOut>("POST", `/optimize/experiments/${id}/walkforward`, body);
  await optimizerApi().walkForward.refresh(id);
  return w;
}
