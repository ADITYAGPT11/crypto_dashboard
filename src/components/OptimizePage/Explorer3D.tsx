import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { AxisOut, MetricOut } from "../../api/schema";
import {
  colorOf,
  fmtMetric,
  goodness,
  project,
  type Cell,
  type Scale,
  type View3D,
} from "../../utils/optimizer";
import styles from "./OptimizePage.module.scss";

interface Props {
  cells: Cell[];
  axes: [AxisOut, AxisOut, AxisOut];
  metric: MetricOut;
  scale: Scale;
  selectedAt: [number, number, number] | null;
  onSelect: (index: number) => void;
  describe: (index: number) => string;
}

const START: View3D = { yaw: -0.65, pitch: 0.45, zoom: 1 };
type V3 = [number, number, number];

// Cube corners and faces (outward normals) for a unit cube centred on 0.
const CORNERS: V3[] = [
  [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
  [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1],
]; // prettier-ignore
const FACES: { v: number[]; n: V3; shade: number }[] = [
  { v: [0, 1, 2, 3], n: [0, 0, -1], shade: 0.92 },
  { v: [5, 4, 7, 6], n: [0, 0, 1], shade: 0.92 },
  { v: [4, 0, 3, 7], n: [-1, 0, 0], shade: 0.78 },
  { v: [1, 5, 6, 2], n: [1, 0, 0], shade: 0.78 },
  { v: [3, 2, 6, 7], n: [0, 1, 0], shade: 1.08 },
  { v: [4, 5, 1, 0], n: [0, -1, 0], shade: 0.6 },
];

function rotZ(n: V3, v: View3D): number {
  const z1 = n[0] * Math.sin(v.yaw) + n[2] * Math.cos(v.yaw);
  return n[1] * Math.sin(v.pitch) + z1 * Math.cos(v.pitch);
}

function shadeColor(rgb: string, f: number): string {
  const m = /rgba?\((\d+),\s*(\d+),\s*(\d+)/.exec(rgb);
  if (!m) return rgb;
  const c = [m[1], m[2], m[3]].map((x) => Math.min(255, Math.round(Number(x) * f)));
  return `rgb(${c[0]}, ${c[1]}, ${c[2]})`;
}

/** Rotatable 3D grid of tested configurations: one cube per cell, colour = the metric. */
const Explorer3D: React.FC<Props> = ({
  cells,
  axes,
  metric,
  scale,
  selectedAt,
  onSelect,
  describe,
}) => {
  const canvas = useRef<HTMLCanvasElement | null>(null);
  const [view, setView] = useState<View3D>(START);
  const [hover, setHover] = useState<{ cell: Cell; x: number; y: number } | null>(null);
  const [cut, setCut] = useState(0);
  const [sizeByValue, setSizeByValue] = useState(true);
  const drag = useRef<{ x: number; y: number; moved: boolean } | null>(null);
  const hits = useRef<{ cell: Cell; x: number; y: number; r: number; z: number }[]>([]);
  const sizes = axes.map((a) => a.values.length) as V3;
  const maxN = Math.max(...sizes);
  const pos = useCallback((i: number, n: number) => (n > 1 ? (i / (n - 1)) * 2 - 1 : 0) * 0.85, []);

  const draw = useMemo(
    () => () => {
      const cv = canvas.current;
      if (!cv) return;
      const dpr = window.devicePixelRatio || 1;
      const w = cv.clientWidth;
      const h = cv.clientHeight;
      if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {
        cv.width = Math.round(w * dpr);
        cv.height = Math.round(h * dpr);
      }
      const ctx = cv.getContext("2d");
      if (!ctx) return;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);

      // Bounding box edges and axis labels.
      const P = (p: V3) => project(p, view, w, h);
      const box: V3[] = CORNERS.map((c) => [c[0] * 0.95, c[1] * 0.95, c[2] * 0.95]);
      const edges = [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]]; // prettier-ignore
      ctx.strokeStyle = "rgba(154,167,180,0.16)";
      ctx.lineWidth = 1;
      for (const [a, b] of edges) {
        const pa = P(box[a]);
        const pb = P(box[b]);
        ctx.beginPath();
        ctx.moveTo(pa.x, pa.y);
        ctx.lineTo(pb.x, pb.y);
        ctx.stroke();
      }
      ctx.font = "11px Inter, system-ui, sans-serif";
      ctx.fillStyle = "#9aa7b4";
      ctx.textAlign = "center";
      const ticks = (k: 0 | 1 | 2) => {
        const n = sizes[k];
        const step = Math.max(1, Math.ceil(n / 8));
        for (let i = 0; i < n; i += step) {
          const p: V3 = [-1.08, -1.08, -1.08];
          p[k] = pos(i, n);
          const q = P(p);
          ctx.fillText(axes[k].values[i], q.x, q.y);
        }
        const t: V3 = [-1.25, -1.25, -1.25];
        t[k] = 0;
        const q = P(t);
        ctx.fillStyle = "#e6edf3";
        ctx.font = "600 12px Inter, system-ui, sans-serif";
        ctx.fillText(axes[k].label, q.x, q.y);
        ctx.fillStyle = "#9aa7b4";
        ctx.font = "11px Inter, system-ui, sans-serif";
      };
      ticks(0);
      ticks(1);
      ticks(2);

      // Cubes, far to near.
      const half = (0.85 / Math.max(1, maxN - 1)) * 0.55;
      const items = cells.map((c) => {
        const center: V3 = [pos(c.at[0], sizes[0]), pos(c.at[1], sizes[1]), pos(c.at[2], sizes[2])];
        const pc = P(center);
        return { c, center, pc };
      });
      items.sort((a, b) => b.pc.z - a.pc.z);
      const isSel = (c: Cell) =>
        selectedAt !== null &&
        c.at[0] === selectedAt[0] &&
        c.at[1] === selectedAt[1] &&
        c.at[2] === selectedAt[2];
      const isNb = (c: Cell) =>
        selectedAt !== null &&
        Math.abs(c.at[0] - selectedAt[0]) +
          Math.abs(c.at[1] - selectedAt[1]) +
          Math.abs(c.at[2] - selectedAt[2]) ===
          1;
      hits.current = [];
      for (const { c, center, pc } of items) {
        const g = goodness(c.value, scale);
        const finite = Number.isFinite(c.value);
        if (!finite) {
          ctx.fillStyle = "rgba(154,167,180,0.25)";
          ctx.beginPath();
          ctx.arc(pc.x, pc.y, 1.5, 0, Math.PI * 2);
          ctx.fill();
          continue;
        }
        if (g * 100 < cut && !isSel(c)) continue;
        const r = half * (sizeByValue ? 0.35 + 0.65 * g : 0.8);
        const verts = CORNERS.map((k) =>
          P([center[0] + k[0] * r, center[1] + k[1] * r, center[2] + k[2] * r]),
        );
        const base = colorOf(c.value, scale);
        for (const f of FACES) {
          if (rotZ(f.n, view) >= 0) continue; // faces away from the camera
          ctx.beginPath();
          f.v.forEach((vi, j) =>
            j ? ctx.lineTo(verts[vi].x, verts[vi].y) : ctx.moveTo(verts[vi].x, verts[vi].y),
          );
          ctx.closePath();
          ctx.fillStyle = shadeColor(base, f.shade);
          ctx.globalAlpha = 0.55 + 0.45 * g;
          ctx.fill();
          ctx.globalAlpha = 1;
          if (isSel(c) || isNb(c)) {
            ctx.strokeStyle = isSel(c) ? "#ffffff" : "rgba(255,255,255,0.75)";
            ctx.lineWidth = isSel(c) ? 2 : 1;
            ctx.setLineDash(isSel(c) ? [] : [3, 2]);
            ctx.stroke();
            ctx.setLineDash([]);
          }
        }
        const xs = verts.map((p) => p.x);
        const ys = verts.map((p) => p.y);
        hits.current.push({
          cell: c,
          x: pc.x,
          y: pc.y,
          r: Math.max(
            6,
            (Math.max(...xs) - Math.min(...xs)) / 2,
            (Math.max(...ys) - Math.min(...ys)) / 2,
          ),
          z: pc.z,
        });
      }
    },
    [axes, cells, cut, maxN, pos, scale, selectedAt, sizeByValue, sizes, view],
  );

  useEffect(() => {
    const id = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(id);
  }, [draw]);
  useEffect(() => {
    const cv = canvas.current;
    if (!cv) return;
    const ro = new ResizeObserver(() => requestAnimationFrame(draw));
    ro.observe(cv);
    // Wheel zoom without scrolling the page.
    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      setView((v) => ({
        ...v,
        zoom: Math.min(3.5, Math.max(0.5, v.zoom * Math.exp(-e.deltaY * 0.0015))),
      }));
    };
    cv.addEventListener("wheel", wheel, { passive: false });
    return () => {
      ro.disconnect();
      cv.removeEventListener("wheel", wheel);
    };
  }, [draw]);

  const pick = (x: number, y: number) => {
    let best: (typeof hits.current)[number] | null = null;
    for (const h of hits.current) {
      if (Math.hypot(h.x - x, h.y - y) <= h.r && (best === null || h.z < best.z)) best = h;
    }
    return best;
  };
  const local = (e: React.PointerEvent) => {
    const r = (e.currentTarget as HTMLCanvasElement).getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  };

  return (
    <div className={styles.vizWrap}>
      <canvas
        ref={canvas}
        className={styles.canvas}
        tabIndex={0}
        role="img"
        aria-label={`3D grid: ${axes.map((a) => a.label).join(", ")}; colour ${metric.label}. Drag to rotate, wheel to zoom, arrow keys rotate.`}
        onPointerDown={(e) => {
          drag.current = { ...local(e), moved: false };
          e.currentTarget.setPointerCapture(e.pointerId);
        }}
        onPointerMove={(e) => {
          const p = local(e);
          const d = drag.current;
          if (d) {
            const dx = p.x - d.x;
            const dy = p.y - d.y;
            if (Math.abs(dx) + Math.abs(dy) > 2) d.moved = true;
            d.x = p.x;
            d.y = p.y;
            setView((v) => ({
              ...v,
              yaw: v.yaw - dx * 0.01,
              pitch: Math.max(-1.45, Math.min(1.45, v.pitch + dy * 0.01)),
            }));
            setHover(null);
            return;
          }
          const h = pick(p.x, p.y);
          setHover(h ? { cell: h.cell, x: p.x + 14, y: p.y + 14 } : null);
        }}
        onPointerUp={(e) => {
          const d = drag.current;
          drag.current = null;
          if (d && !d.moved) {
            const p = local(e);
            const h = pick(p.x, p.y);
            if (h) onSelect(h.cell.index);
          }
        }}
        onPointerLeave={() => setHover(null)}
        onDoubleClick={() => setView(START)}
        onKeyDown={(e) => {
          const step = 0.08;
          const k: Record<string, Partial<View3D>> = {
            ArrowLeft: { yaw: view.yaw + step },
            ArrowRight: { yaw: view.yaw - step },
            ArrowUp: { pitch: Math.min(1.45, view.pitch + step) },
            ArrowDown: { pitch: Math.max(-1.45, view.pitch - step) },
            "+": { zoom: Math.min(3.5, view.zoom * 1.1) },
            "-": { zoom: Math.max(0.5, view.zoom / 1.1) },
          };
          if (k[e.key]) {
            e.preventDefault();
            setView((v) => ({ ...v, ...k[e.key] }));
          }
        }}
      />
      {hover && (
        <div className={styles.tip} style={{ left: hover.x, top: hover.y }}>
          <div>
            {metric.label}: <b>{fmtMetric(hover.cell.value, metric.unit, 2)}</b>
          </div>
          <div className={styles.mute}>{describe(hover.cell.index)}</div>
          <div className={styles.hint}>click to select</div>
        </div>
      )}
      <div className={styles.legend}>
        <label className={styles.check}>
          Hide below
          <input
            type="range"
            min={0}
            max={95}
            step={5}
            value={cut}
            onChange={(e) => setCut(Number(e.target.value))}
          />
          <span className={styles.num}>{cut}%</span>
        </label>
        <label className={styles.check}>
          <input
            type="checkbox"
            checked={sizeByValue}
            onChange={(e) => setSizeByValue(e.target.checked)}
          />
          Size by value
        </label>
        <button type="button" className={styles.btn} onClick={() => setView(START)}>
          Reset view
        </button>
        <span className={styles.hint}>
          Drag rotate · wheel zoom · double-click reset · white = selected, dashed = neighbours
        </span>
      </div>
    </div>
  );
};

export default Explorer3D;
