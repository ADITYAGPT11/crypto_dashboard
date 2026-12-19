/**
 * Strategy Lab (engine `strategy/`, M12) as shared resources plus its actions.
 *
 * - overview (templates, feature types, experiments, ledger questions): every 3 s while one
 *   runs, else every 20 s; a running experiment also streams progress over SSE (`watch`);
 * - ranked results, a two-parameter slice, the robustness verdicts and one configuration:
 *   fetched once per key and refreshed when the stream says the experiment moved.
 */
import { apiGet, apiSend, apiUrl } from "../api/client";
import type {
  LabConfigOut,
  LabCountOut,
  LabExperimentOut,
  LabOut,
  LabResultsOut,
  LabRobustnessOut,
  LabRunIn,
  LabSliceOut,
} from "../api/schema";
import { ApiResource } from "./ApiResource";

export const ACTIVE = new Set(["queued", "running"]);
const BUSY = new Set(["queued", "running"]);

export type LabSort = "sharpe" | "net_pct" | "plateau" | "pf" | "max_dd_pct" | "oos_net_pct";

function split(key: string): string[] {
  return key.split("|");
}

function createResources() {
  return {
    overview: new ApiResource<LabOut>({
      fetch: () => apiGet<LabOut>("/lab"),
      refreshIn: (d) =>
        d.experiments.some((e) => ACTIVE.has(e.status) || BUSY.has(e.robustness ?? "none"))
          ? 3_000
          : 20_000,
    }),
    results: new ApiResource<LabResultsOut>({
      fetch: (key) => {
        const [id, sort] = split(key);
        return apiGet<LabResultsOut>(`/lab/experiments/${id}/results`, { sort, limit: 200 });
      },
      refreshIn: (d) => (d.done < d.total ? 5_000 : null),
    }),
    slice: new ApiResource<LabSliceOut>({
      fetch: (key) => {
        const [id, x, y, metric, agg] = split(key);
        return apiGet<LabSliceOut>(`/lab/experiments/${id}/slice`, { x, y, metric, agg });
      },
    }),
    robustness: new ApiResource<LabRobustnessOut>({
      fetch: (id) => apiGet<LabRobustnessOut>(`/lab/experiments/${id}/robustness`),
      refreshIn: (d) => (BUSY.has(d.status) ? 2_000 : null),
    }),
    config: new ApiResource<LabConfigOut>({
      fetch: (key) => {
        const [id, index] = split(key);
        return apiGet<LabConfigOut>(`/lab/experiments/${id}/config/${index}`);
      },
    }),
  };
}

let resources: ReturnType<typeof createResources> | null = null;

export function labApi(): ReturnType<typeof createResources> {
  resources ??= createResources();
  return resources;
}

export function resetLabApi(): void {
  resources = null;
}

export type LabAction = "pause" | "resume" | "cancel" | "rerun";

export async function countLab(body: LabRunIn): Promise<LabCountOut> {
  return apiSend<LabCountOut>("POST", "/lab/count", body);
}

export async function createLab(body: LabRunIn): Promise<LabExperimentOut> {
  const e = await apiSend<LabExperimentOut>("POST", "/lab/experiments", body);
  await labApi().overview.refresh("all");
  return e;
}

export async function labAction(id: string, action: LabAction): Promise<LabExperimentOut> {
  const e = await apiSend<LabExperimentOut>("POST", `/lab/experiments/${id}/${action}`);
  await labApi().overview.refresh("all");
  return e;
}

export async function deleteLab(id: string): Promise<void> {
  await apiSend<{ ok: boolean }>("DELETE", `/lab/experiments/${id}`);
  await labApi().overview.refresh("all");
}

export function labExportUrl(id: string): string {
  return apiUrl(`/lab/experiments/${id}/export`);
}

/** Streams one experiment's progress (SSE); returns the unsubscribe function. */
export function watchLab(
  id: string,
  onUpdate: (e: LabExperimentOut, done: boolean) => void,
): () => void {
  if (typeof EventSource === "undefined") return () => {};
  const src = new EventSource(apiUrl(`/lab/experiments/${id}/events`));
  const read = (ev: MessageEvent<string>, done: boolean) => {
    onUpdate(JSON.parse(ev.data) as LabExperimentOut, done);
    if (done) src.close();
  };
  src.addEventListener("progress", (ev) => read(ev as MessageEvent<string>, false));
  src.addEventListener("done", (ev) => read(ev as MessageEvent<string>, true));
  src.addEventListener("error", () => src.close());
  return () => src.close();
}
