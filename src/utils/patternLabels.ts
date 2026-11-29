/**
 * Pattern names come from the backend's catalogue; until it has loaded (or when the
 * service is offline) ids are humanised, so "doubleBottom" reads "Double bottom".
 */
import type { CatalogOut } from "../api/schema";
import type { PatternId } from "../types/analysis";

let labels = new Map<string, string>();

export function setCatalog(catalog: CatalogOut | null) {
  labels = new Map((catalog?.patterns ?? []).map((p) => [p.id, p.label]));
}

export function humanize(id: string): string {
  const words = id.replace(/([a-z0-9])([A-Z])/g, "$1 $2").toLowerCase();
  return words.charAt(0).toUpperCase() + words.slice(1);
}

export function patternLabel(id: PatternId): string {
  return labels.get(id) ?? humanize(id);
}
