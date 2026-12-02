/**
 * Geometry for the "3D candles" chart type (soft, glossy candles with depth and a cast shadow).
 * Pure: every input and output is in bitmap pixels, so it is testable without a canvas.
 * Drawing lives in `components/ChartPage/softCandleSeries.ts`.
 */

/** How much of the effect fits at this zoom (bar spacing in CSS pixels). */
export type SoftDetail = "flat" | "depth" | "full";

/** Below 4 px a candle is too thin for depth; below 7 px a shadow is invisible noise. */
export function softDetail(barSpacingCss: number): SoftDetail {
  if (barSpacingCss < 4) return "flat";
  if (barSpacingCss < 7) return "depth";
  return "full";
}

export interface SoftCandleInput {
  /** Bar centre. */
  x: number;
  /** Price coordinates (y grows downwards). */
  open: number;
  high: number;
  low: number;
  close: number;
}

export interface Rect {
  left: number;
  top: number;
  width: number;
  height: number;
}

export interface SoftCandleGeometry {
  up: boolean;
  wick: Rect;
  body: Rect;
  /** Corner radius of the body. */
  radius: number;
  /** Side face offset (right and up); 0 when flat. */
  depth: number;
  /** Shadow cast back and to the right, or null when the zoom is too far out. */
  shadow: (Rect & { blur: number }) | null;
}

/**
 * One candle's shapes. `barSpacing` is in bitmap pixels, `ratio` is the device pixel ratio.
 * Up candles close above (smaller y than) their open.
 */
export function softCandleGeometry(
  c: SoftCandleInput,
  barSpacing: number,
  ratio: number,
): SoftCandleGeometry {
  const detail = softDetail(barSpacing / ratio);
  const up = c.close <= c.open;
  const width = Math.max(1, Math.floor(barSpacing * 0.62));
  const left = Math.round(c.x - width / 2);
  const top = Math.round(Math.min(c.open, c.close));
  const height = Math.max(Math.round(ratio * 2), Math.round(Math.max(c.open, c.close)) - top);
  const wickW = Math.max(1, Math.round(ratio * (detail === "flat" ? 1 : 1.5)));
  const wick = {
    left: Math.round(c.x - wickW / 2),
    top: Math.round(c.high),
    width: wickW,
    height: Math.max(1, Math.round(c.low) - Math.round(c.high)),
  };
  const body = { left, top, width, height };
  if (detail === "flat") return { up, wick, body, radius: 0, depth: 0, shadow: null };

  const depth = Math.min(Math.round(4 * ratio), Math.max(1, Math.round(width * 0.25)));
  const radius = Math.min(3.5 * ratio, width / 3, height / 2);
  const shadow =
    detail === "full"
      ? {
          left: left + Math.round(width * 0.9),
          top: top + Math.round(width * 0.6),
          width: width + depth,
          height,
          blur: Math.round(width * 0.9),
        }
      : null;
  return { up, wick, body, radius, depth, shadow };
}
