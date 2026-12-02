import {
  customSeriesDefaultOptions,
  type CustomData,
  type CustomSeriesOptions,
  type CustomSeriesPricePlotValues,
  type CustomSeriesWhitespaceData,
  type ICustomSeriesPaneRenderer,
  type ICustomSeriesPaneView,
  type PaneRendererCustomData,
  type PriceToCoordinateConverter,
  type Time,
} from "lightweight-charts";
import { softCandleGeometry, type SoftCandleGeometry } from "../../utils/softCandles";

/**
 * "3D candles" chart type: glossy rounded candles with a side face and a soft shadow cast
 * back-right, on the dark chart. A lightweight-charts custom series, so the library still
 * owns scaling, panning, crosshair and the last-price label; this only paints the candles.
 *
 * Cost: shadows use one canvas blur per visible candle and are skipped when zoomed out
 * (see `softDetail`). Gradients are made once per frame and reused by every candle.
 */

export interface SoftCandleData extends CustomData<Time> {
  open: number;
  high: number;
  low: number;
  close: number;
}

/** Front face left→right (light, mid, dark), side face, wick. */
export const SOFT_COLORS = {
  up: { face: ["#4FE08C", "#16A34A", "#0D7A37"], side: "#0A5C2A", wick: "#C9CCD2" },
  down: { face: ["#FF6B6B", "#EF3B3B", "#B91C1C"], side: "#7F1414", wick: "#C9CCD2" },
  shadow: "rgba(0,0,0,0.6)",
  shine: "rgba(255,255,255,0.32)",
} as const;

type Target = Parameters<ICustomSeriesPaneRenderer["draw"]>[0];
/** Shadows are drawn from a shape this far off-canvas so only the blur lands on the chart. */
const OFFSCREEN = 100_000;

class SoftCandleRenderer implements ICustomSeriesPaneRenderer {
  private data: PaneRendererCustomData<Time, SoftCandleData> | null = null;

  update(data: PaneRendererCustomData<Time, SoftCandleData>): void {
    this.data = data;
  }

  draw(target: Target, toY: PriceToCoordinateConverter): void {
    const data = this.data;
    if (!data?.visibleRange) return;
    target.useBitmapCoordinateSpace(
      ({ context: ctx, horizontalPixelRatio: hr, verticalPixelRatio: vr }) => {
        const spacing = data.barSpacing * (data.conflationFactor || 1) * hr;
        const shapes: SoftCandleGeometry[] = [];
        for (let i = data.visibleRange!.from; i < data.visibleRange!.to; i++) {
          const bar = data.bars[i];
          if (!bar) continue;
          const d = bar.originalData;
          const o = toY(d.open);
          const h = toY(d.high);
          const l = toY(d.low);
          const c = toY(d.close);
          if (o === null || h === null || l === null || c === null) continue;
          shapes.push(
            softCandleGeometry(
              { x: bar.x * hr, open: o * vr, high: h * vr, low: l * vr, close: c * vr },
              spacing,
              hr,
            ),
          );
        }
        if (shapes.length === 0) return;

        // 1. Shadows first, so they fall behind every candle.
        if (shapes[0].shadow) {
          ctx.save();
          ctx.fillStyle = "#000";
          ctx.shadowColor = SOFT_COLORS.shadow;
          ctx.shadowOffsetX = OFFSCREEN;
          for (const g of shapes) {
            const s = g.shadow;
            if (!s) continue;
            ctx.shadowBlur = s.blur;
            ctx.beginPath();
            ctx.roundRect(s.left - OFFSCREEN, s.top, s.width, s.height, g.radius * 2);
            ctx.fill();
          }
          ctx.restore();
        }

        // 2. Wicks.
        for (const g of shapes) {
          ctx.fillStyle = (g.up ? SOFT_COLORS.up : SOFT_COLORS.down).wick;
          ctx.fillRect(g.wick.left, g.wick.top, g.wick.width, g.wick.height);
        }

        // 3. Bodies: side face, glossy front, shine strip.
        const width = shapes[0].body.width;
        const faces = {
          up: faceGradient(ctx, width, SOFT_COLORS.up.face),
          down: faceGradient(ctx, width, SOFT_COLORS.down.face),
        };
        for (const g of shapes) {
          const b = g.body;
          const col = g.up ? SOFT_COLORS.up : SOFT_COLORS.down;
          if (g.depth > 0) {
            // Side block runs down to the body's bottom, so thin (doji) candles stay one solid piece.
            ctx.fillStyle = col.side;
            ctx.beginPath();
            ctx.roundRect(b.left + g.depth, b.top - g.depth, b.width, b.height + g.depth, g.radius);
            ctx.fill();
          }
          ctx.save();
          ctx.translate(b.left, 0);
          ctx.fillStyle = g.up ? faces.up : faces.down;
          ctx.beginPath();
          ctx.roundRect(0, b.top, b.width, b.height, g.radius);
          ctx.fill();
          if (g.depth > 0 && b.width >= 6) {
            ctx.fillStyle = SOFT_COLORS.shine;
            ctx.beginPath();
            ctx.roundRect(
              b.width * 0.15,
              b.top + 2,
              b.width * 0.22,
              Math.max(1, b.height - 4),
              g.radius,
            );
            ctx.fill();
          }
          ctx.restore();
        }
      },
    );
  }
}

/** One horizontal gradient per colour per frame, reused for every candle (bodies are translated). */
function faceGradient(
  ctx: CanvasRenderingContext2D,
  width: number,
  stops: readonly string[],
): CanvasGradient {
  const g = ctx.createLinearGradient(0, 0, width, 0);
  g.addColorStop(0, stops[0]);
  g.addColorStop(0.35, stops[1]);
  g.addColorStop(1, stops[2]);
  return g;
}

export class SoftCandleSeries implements ICustomSeriesPaneView<Time, SoftCandleData> {
  private readonly view = new SoftCandleRenderer();

  renderer(): ICustomSeriesPaneRenderer {
    return this.view;
  }

  update(data: PaneRendererCustomData<Time, SoftCandleData>): void {
    this.view.update(data);
  }

  priceValueBuilder(d: SoftCandleData): CustomSeriesPricePlotValues {
    return [d.low, d.high, d.close];
  }

  isWhitespace(
    d: SoftCandleData | CustomSeriesWhitespaceData<Time>,
  ): d is CustomSeriesWhitespaceData<Time> {
    return (d as Partial<SoftCandleData>).close === undefined;
  }

  defaultOptions(): CustomSeriesOptions {
    return { ...customSeriesDefaultOptions, color: SOFT_COLORS.up.face[1] };
  }
}

/** Last-price label colour follows the candle direction, like the built-in candles. */
export const softBarColor = (open: number, close: number) =>
  close >= open ? SOFT_COLORS.up.face[1] : SOFT_COLORS.down.face[1];
