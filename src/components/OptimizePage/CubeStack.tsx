import { useEffect, useMemo, useRef, useState } from "react";
import type { MetricOut, ResultsOut } from "../../api/schema";
import {
  CORNERS,
  FACES,
  autoSides,
  centreOf,
  facesCamera,
  groupsAt,
  indexAt,
  cellOf,
  shade,
  stackLayout,
  touching,
  type Side,
  type V3,
} from "../../utils/cubeStack";
import {
  colorOf,
  fmtMetric,
  goodness,
  neighbourIndices,
  project,
  type Scale,
  type View3D,
} from "../../utils/optimizer";
import styles from "./OptimizePage.module.scss";

interface Props {
  results: ResultsOut;
  metric: MetricOut;
  scale: Scale;
  values: readonly (number | null)[];
  selected: number | null;
  onSelect: (index: number) => void;
  describe: (index: number) => string;
}

const START: View3D = { yaw: -0.65, pitch: 0.45, zoom: 1.05 };
const SIDE_NAMES = ["X", "Y", "Z"] as const;
const HALF = 0.42; // small cube half-size in cube widths: a thin dark seam between cubes

interface Face {
  pts: { x: number; y: number }[];
  z: number;
  fill: string;
  alpha: number;
  index: number;
  ring: "sel" | "nb" | null;
}

/**
 * Every configuration as one small cube inside a big cube. Each side carries one or more
 * parameter axes (outer → inner, gaps between groups), so nothing is fixed or hidden behind a
 * layer. Peel layers, hide weak cubes or focus on a configuration's neighbours to see inside.
 */
const CubeStack: React.FC<Props> = ({
  results: r,
  metric,
  scale,
  values,
  selected,
  onSelect,
  describe,
}) => {
  const shape = useMemo(() => r.axes.map((a) => a.values.length), [r.axes]);
  const [sides, setSides] = useState<Side[]>(() => autoSides(shape));
  const [gap, setGap] = useState(0.6);
  const st = useMemo(() => stackLayout(shape, sides, gap), [shape, sides, gap]);
  const [keep, setKeep] = useState<[number, number, number] | null>(null);
  const keepN = useMemo<[number, number, number]>(
    () =>
      keep && keep.every((k, s) => k <= st.sides[s].n)
        ? keep
        : [st.sides[0].n, st.sides[1].n, st.sides[2].n],
    [keep, st],
  );
  const [cut, setCut] = useState(0);
  const [focus, setFocus] = useState(false);
  const [view, setView] = useState<View3D>(START);
  const [hover, setHover] = useState<{ index: number; x: number; y: number } | null>(null);
  const canvas = useRef<HTMLCanvasElement | null>(null);
  const drag = useRef<{ x: number; y: number; moved: boolean } | null>(null);
  const drawn = useRef<Face[]>([]);

  const nbs = useMemo(
    () => new Set(selected !== null ? neighbourIndices(selected, shape) : []),
    [selected, shape],
  );

  // Which small cubes are shown, by grid position (x fastest).
  const shown = useMemo(() => {
    const [nx, ny, nz] = st.sides.map((s) => s.n);
    const on = new Uint8Array(nx * ny * nz);
    for (let i = 0; i < values.length; i++) {
      const g = cellOf(i, shape, st);
      if (g[0] >= keepN[0] || g[1] >= keepN[1] || g[2] >= keepN[2]) continue;
      if (focus && selected !== null && i !== selected && !nbs.has(i)) continue;
      const v = values[i];
      const ok = v !== null && Number.isFinite(v);
      if (cut > 0 && (!ok || goodness(v, scale) * 100 < cut) && i !== selected) continue;
      on[g[0] + nx * (g[1] + ny * g[2])] = 1;
    }
    return on;
  }, [values, shape, st, keepN, focus, selected, nbs, cut, scale]);

  useEffect(() => {
    const cv = canvas.current;
    if (!cv) return;
    const id = requestAnimationFrame(() => {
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
      const P = (p: V3) => project(p, view, w, h);
      const [nx, ny, nz] = st.sides.map((s) => s.n);
      const at = (x: number, y: number, z: number) => shown[x + nx * (y + ny * z)] === 1;
      const half = HALF * st.unit;

      // Faces a viewer can see: toward the camera, and not pressed against a shown neighbour.
      const faces: Face[] = [];
      for (let z = 0; z < nz; z++)
        for (let y = 0; y < ny; y++)
          for (let x = 0; x < nx; x++) {
            if (!at(x, y, z)) continue;
            const g: V3 = [x, y, z];
            const i = indexAt(g, shape, st);
            const c = centreOf(g, st);
            const v = values[i];
            const ok = v !== null && Number.isFinite(v);
            const base = ok ? colorOf(v, scale) : "rgb(70, 78, 90)";
            const ring = i === selected ? "sel" : nbs.has(i) ? "nb" : null;
            let verts: { x: number; y: number; z: number }[] | null = null;
            for (const f of FACES) {
              if (!facesCamera(f.n, view)) continue;
              const axis = f.n.findIndex((d) => d !== 0) as Side;
              const dir = f.n[axis];
              const next = [...g] as V3;
              next[axis] += dir;
              const inside = next[axis] >= 0 && next[axis] < st.sides[axis].n;
              const flush =
                inside &&
                at(next[0], next[1], next[2]) &&
                touching(st.sides[axis], Math.min(g[axis], next[axis]));
              if (flush && !ring) continue;
              verts ??= CORNERS.map((k) =>
                P([c[0] + k[0] * half, c[1] + k[1] * half, c[2] + k[2] * half]),
              );
              const vs = verts;
              const pts = f.v.map((j) => ({ x: vs[j].x, y: vs[j].y }));
              const depth = f.v.reduce((a, j) => a + vs[j].z, 0) / 4;
              faces.push({
                pts,
                z: depth,
                fill: shade(base, f.shade),
                alpha: 1,
                index: i,
                ring,
              });
            }
          }
      faces.sort((a, b) => b.z - a.z);
      for (const f of faces) {
        ctx.beginPath();
        f.pts.forEach((p, j) => (j ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)));
        ctx.closePath();
        ctx.globalAlpha = f.alpha;
        ctx.fillStyle = f.fill;
        ctx.fill();
        ctx.globalAlpha = 1;
        if (f.ring) {
          ctx.strokeStyle = f.ring === "sel" ? "#ffffff" : "rgba(255,255,255,0.8)";
          ctx.lineWidth = f.ring === "sel" ? 2 : 1;
          ctx.setLineDash(f.ring === "sel" ? [] : [3, 2]);
          ctx.stroke();
          ctx.setLineDash([]);
        }
      }
      drawn.current = faces;

      // Labels: each nesting level of each side, one row further out per level.
      const ext = st.sides.map((s) => (s.length / 2) * st.unit);
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      st.sides.forEach((sd, s) => {
        if (!sd.axes.length) return;
        const others = ([0, 1, 2] as const).filter((k) => k !== s);
        const place = (pos: number, row: number): V3 => {
          const p: V3 = [0, 0, 0];
          p[s] = pos;
          for (const k of others) p[k] = -ext[k] - 0.05 - row * 0.09;
          return p;
        };
        sd.axes.forEach((axis, level) => {
          if (r.axes[axis].values.length < 2) return; // one value: nothing to tell apart
          const groups = groupsAt(sd, level);
          const row = sd.axes.length - 1 - level; // outer level = outermost row
          const a = P(place((groups[0].mid - sd.length / 2) * st.unit, row));
          const b = groups[1] ? P(place((groups[1].mid - sd.length / 2) * st.unit, row)) : null;
          if (b && Math.hypot(a.x - b.x, a.y - b.y) < 16) return; // too dense to read
          ctx.font =
            level === 0
              ? "600 11px Inter, system-ui, sans-serif"
              : "10px Inter, system-ui, sans-serif";
          ctx.fillStyle = level === 0 ? "#e6edf3" : "#9aa7b4";
          for (const gr of groups) {
            const q = P(place((gr.mid - sd.length / 2) * st.unit, row));
            ctx.fillText(r.axes[axis].values[gr.value], q.x, q.y);
          }
        });
        const t = P(place(ext[s] + 0.12, sd.axes.length));
        ctx.font = "600 12px Inter, system-ui, sans-serif";
        ctx.fillStyle = "#e6edf3";
        ctx.fillText(SIDE_NAMES[s], t.x, t.y);
      });
    });
    return () => cancelAnimationFrame(id);
  }, [shown, st, view, values, scale, selected, nbs, shape, r.axes]);

  useEffect(() => {
    const cv = canvas.current;
    if (!cv) return;
    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      setView((v) => ({
        ...v,
        zoom: Math.min(4, Math.max(0.5, v.zoom * Math.exp(-e.deltaY * 0.0015))),
      }));
    };
    const ro = new ResizeObserver(() => setView((v) => ({ ...v })));
    ro.observe(cv);
    cv.addEventListener("wheel", wheel, { passive: false });
    return () => {
      ro.disconnect();
      cv.removeEventListener("wheel", wheel);
    };
  }, []);

  const pick = (x: number, y: number): number | null => {
    const fs = drawn.current;
    for (let k = fs.length - 1; k >= 0; k--) if (inside(fs[k].pts, x, y)) return fs[k].index;
    return null;
  };
  const local = (e: React.PointerEvent) => {
    const b = (e.currentTarget as HTMLCanvasElement).getBoundingClientRect();
    return { x: e.clientX - b.left, y: e.clientY - b.top };
  };
  const sideLabel = (s: Side) => st.sides[s].axes.map((k) => r.axes[k].label).join(" › ") || "–";
  const shownCount = shown.reduce((a, b) => a + b, 0);

  return (
    <div className={styles.cubeWrap}>
      <div
        className={styles.layers}
        aria-label="Which side of the big cube each parameter runs along"
      >
        {r.axes.map((a, k) => (
          <label key={a.id} className={styles.field}>
            {a.label} ({a.values.length})
            <select
              value={sides[k]}
              onChange={(e) => {
                const next = [...sides];
                next[k] = Number(e.target.value) as Side;
                setSides(next);
                setKeep(null);
              }}
            >
              {SIDE_NAMES.map((n, s) => (
                <option key={n} value={s}>
                  side {n}
                </option>
              ))}
            </select>
          </label>
        ))}
      </div>
      <p className={styles.hint}>
        {SIDE_NAMES.map((n, s) => `${n} = ${sideLabel(s as Side)} (${st.sides[s].n})`).join(" · ")}{" "}
        · {st.sides[0].n} × {st.sides[1].n} × {st.sides[2].n} ={" "}
        {(st.sides[0].n * st.sides[1].n * st.sides[2].n).toLocaleString()} small cubes, one per
        configuration · outer parameter first, gaps mark its groups
      </p>

      <div className={styles.vizWrap}>
        <canvas
          ref={canvas}
          className={`${styles.canvas} ${styles.cubeCanvas}`}
          tabIndex={0}
          role="img"
          aria-label={`Cube of every configuration: X ${sideLabel(0)}, Y ${sideLabel(1)}, Z ${sideLabel(2)}; colour ${metric.label}. Drag to rotate, wheel to zoom, arrow keys rotate.`}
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
            const i = pick(p.x, p.y);
            const wide = e.currentTarget.clientWidth;
            setHover(
              i === null
                ? null
                : { index: i, x: p.x + 360 > wide ? p.x - 360 : p.x + 14, y: p.y + 14 },
            );
          }}
          onPointerUp={(e) => {
            const d = drag.current;
            drag.current = null;
            if (d && !d.moved) {
              const p = local(e);
              const i = pick(p.x, p.y);
              if (i !== null) onSelect(i);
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
              "+": { zoom: Math.min(4, view.zoom * 1.1) },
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
              {metric.label}: <b>{fmtMetric(values[hover.index], metric.unit, 2)}</b>
            </div>
            <div className={styles.mute}>{describe(hover.index)}</div>
            <div className={styles.hint}>
              #{hover.index} · trades {fmtMetric(r.columns.trades?.[hover.index], "", 0)} · click to
              open
            </div>
          </div>
        )}
      </div>

      <div className={styles.cubeControls}>
        {SIDE_NAMES.map((n, s) => (
          <label key={n} className={styles.check}>
            Peel {n}
            <input
              type="range"
              min={1}
              max={st.sides[s].n}
              value={keepN[s]}
              onChange={(e) => {
                const next = [...keepN] as [number, number, number];
                next[s] = Number(e.target.value);
                setKeep(next);
                setHover(null);
              }}
            />
            <span className={styles.num}>
              {keepN[s]}/{st.sides[s].n}
            </span>
          </label>
        ))}
        <label className={styles.check}>
          Hide below
          <input
            type="range"
            min={0}
            max={95}
            step={5}
            value={cut}
            onChange={(e) => {
              setCut(Number(e.target.value));
              setHover(null);
            }}
          />
          <span className={styles.num}>{cut}%</span>
        </label>
        <label className={styles.check}>
          Gaps
          <input
            type="range"
            min={0}
            max={2}
            step={0.2}
            value={gap}
            onChange={(e) => {
              setGap(Number(e.target.value));
              setHover(null);
            }}
          />
        </label>
        <label className={styles.check}>
          <input
            type="checkbox"
            checked={focus}
            disabled={selected === null}
            onChange={(e) => {
              setFocus(e.target.checked);
              setHover(null);
            }}
          />
          Only selected + neighbours
        </label>
        <button
          type="button"
          className={styles.btn}
          onClick={() => {
            setView(START);
            setKeep(null);
            setCut(0);
            setFocus(false);
          }}
        >
          Reset
        </button>
        <span className={styles.hint}>
          {shownCount.toLocaleString()} shown · drag rotate · wheel zoom · white = selected, dashed
          = its neighbours (one step on any parameter)
        </span>
      </div>
    </div>
  );
};

function inside(pts: { x: number; y: number }[], x: number, y: number): boolean {
  let hit = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const a = pts[i];
    const b = pts[j];
    if (a.y > y !== b.y > y && x < ((b.x - a.x) * (y - a.y)) / (b.y - a.y) + a.x) hit = !hit;
  }
  return hit;
}

export default CubeStack;
