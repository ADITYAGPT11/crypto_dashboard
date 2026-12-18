/**
 * Pure helpers for the optimizer's walk-forward matrix and Monte Carlo cards
 * (engine: `optimize/walkforward.py`, `optimize/montecarlo.py`).
 */

/** The parts of a walk-forward cell these helpers read. */
export interface WfCellLike {
  netPct: number;
  passed: boolean;
}

/** Row / column of the cell to open first: the best passing cell, else the best cell. */
export function defaultCell(
  cells: readonly (readonly (WfCellLike | null)[])[],
): [number, number] | null {
  let best: [number, number] | null = null;
  let key = -Infinity;
  cells.forEach((row, r) =>
    row.forEach((c, k) => {
      if (!c) return;
      const v = (c.passed ? 1e9 : 0) + c.netPct;
      if (v > key) {
        key = v;
        best = [r, k];
      }
    }),
  );
  return best;
}

export type Verdict = "none" | "few" | "some" | "most";

/** How a matrix reads: an overfit choice passes a lucky few cells, a stable one most of them. */
export function wfVerdict(passed: number, tested: number): { verdict: Verdict; text: string } {
  if (tested === 0) return { verdict: "none", text: "No cell had enough data to test." };
  const share = passed / tested;
  const n = `${passed} of ${tested} cells pass`;
  if (passed === 0)
    return {
      verdict: "none",
      text: `${n}: choosing on past data did not hold up on the data after it.`,
    };
  if (share < 0.5)
    return {
      verdict: "few",
      text: `${n}: a few windows work, most do not. That is what luck or overfitting looks like.`,
    };
  if (share < 0.75)
    return { verdict: "some", text: `${n}: mixed. It depends on how the window is cut.` };
  return {
    verdict: "most",
    text: `${n}: the choice held up in most windows. Still a backtest, not a forecast.`,
  };
}

/** SVG polygon points of a band between two series (``lo`` and ``hi`` per x). */
export function bandPoints(
  xs: readonly number[],
  lo: readonly number[],
  hi: readonly number[],
  sx: (x: number) => number,
  sy: (y: number) => number,
): string {
  const top = xs.map((x, i) => `${sx(x).toFixed(1)},${sy(hi[i]).toFixed(1)}`);
  const bottom = xs.map((x, i) => `${sx(x).toFixed(1)},${sy(lo[i]).toFixed(1)}`).reverse();
  return [...top, ...bottom].join(" ");
}

/** Nearest index of ``xs`` (sorted) to ``x``. */
export function nearestIndex(xs: readonly number[], x: number): number {
  let lo = 0;
  let hi = xs.length - 1;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (xs[mid] < x) lo = mid + 1;
    else hi = mid;
  }
  if (lo > 0 && Math.abs(xs[lo - 1] - x) <= Math.abs(xs[lo] - x)) return lo - 1;
  return lo;
}
