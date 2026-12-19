import { useEffect, useState } from "react";
import type {
  LabConfigOut,
  LabExperimentOut,
  LabOut,
  LabResultsOut,
  LabRobustnessOut,
  LabSliceOut,
} from "../api/schema";
import type { ResourceState } from "../services/ApiResource";
import { ACTIVE, labApi, watchLab } from "../services/LabApi";
import type { LabSort } from "../services/LabApi";
import { useResource } from "./useAnalysisApi";

export function useLabOverview(): ResourceState<LabOut> {
  return useResource(labApi().overview, "all");
}

export function useLabResults(id: string | null, sort: LabSort): ResourceState<LabResultsOut> {
  return useResource(labApi().results, id ? `${id}|${sort}` : null);
}

export function useLabSlice(
  id: string | null,
  x: string | null,
  y: string | null,
  metric: string,
  agg: string,
): ResourceState<LabSliceOut> {
  const key = id && x && y && x !== y ? `${id}|${x}|${y}|${metric}|${agg}` : null;
  return useResource(labApi().slice, key);
}

export function useLabRobustness(id: string | null): ResourceState<LabRobustnessOut> {
  return useResource(labApi().robustness, id);
}

export function useLabConfig(id: string | null, index: number | null): ResourceState<LabConfigOut> {
  return useResource(labApi().config, id && index !== null ? `${id}|${index}` : null);
}

/** The experiment as the SSE stream last reported it, while it runs; null otherwise. */
export function useLabStream(e: LabExperimentOut | null): LabExperimentOut | null {
  const [live, setLive] = useState<LabExperimentOut | null>(null);
  const id = e?.id ?? null;
  const running = e !== null && (ACTIVE.has(e.status) || e.robustness === "running");
  useEffect(() => {
    if (!id || !running) return;
    return watchLab(id, (x, done) => {
      setLive(x);
      if (done) {
        const api = labApi();
        void api.overview.refresh("all");
        void api.robustness.refresh(id);
      }
    });
  }, [id, running]);
  return live && live.id === id ? live : null;
}
