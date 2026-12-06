/**
 * The vorticity field in HD (advisor point 9). What changed:
 *  - the canvas is sized with devicePixelRatio: the cols×rows ImageData is
 *    upscaled through a smoothed drawImage, so Retina is crisp, not mushy;
 *  - the diverging ramp comes from design/tokens.json (slate-blue -> paper ->
 *    amber), interpolated in OKLab so lightness is monotonic — the
 *    cmocean-balance spirit — and the domain is symmetric about zero;
 *  - a colorbar always ships with the field;
 *  - streamlines of the analytic point-vortex velocity (the harness field
 *    has known vortex positions and circulations) — drawn as thin translucent
 *    threads, honestly labeled as the harness velocity, not measured flow.
 */

import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { useUi } from "@/components/ui-context.tsx";
import { paletteOf, sampleRamp, fieldRamp } from "@/lib/palette.ts";
import { fmtSci } from "@/lib/format.ts";

export type Vortex2D = { x: number; y: number; gamma: number };

export type FieldProps = {
  field: Float64Array;
  rows: number;
  cols: number;
  peaks?: Array<{ r: number; c: number }>;
  circle?: { r: number; c: number; radius: number }[];
  /** Vortices of the harness field in data units (x, y) — enables streamlines. */
  vortices?: Vortex2D[];
  /** Data-unit extent of the grid: [width, height] (defaults to cols, rows). */
  extent?: [number, number];
  heightPx?: number;
  showColorbar?: boolean;
  showStreamlines?: boolean;
  ariaLabel?: string;
};

const RAMP = fieldRamp(512);

/** Velocity of a point-vortex set at (x, y) in data units. */
function vortexVelocity(vortices: Vortex2D[], x: number, y: number): [number, number] {
  let u = 0;
  let v = 0;
  for (const vt of vortices) {
    const dx = x - vt.x;
    const dy = y - vt.y;
    const r2 = Math.max(dx * dx + dy * dy, 1e-6);
    u += (-vt.gamma * dy) / (2 * Math.PI * r2);
    v += (vt.gamma * dx) / (2 * Math.PI * r2);
  }
  return [u, v];
}

export function FieldCanvas({
  field,
  rows,
  cols,
  peaks = [],
  circle = [],
  vortices,
  extent,
  heightPx = 320,
  showColorbar = true,
  showStreamlines = true,
  ariaLabel = "Vorticity field heatmap with detected centers, color scale and streamlines",
}: FieldProps): ReactNode {
  const ui = useUi();
  const p = paletteOf(ui.theme);
  const wrapRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [cssW, setCssW] = useState(520);
  const [cssH] = useState(heightPx);
  const [span, setSpan] = useState(1);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    const ro = new ResizeObserver((entries) => setCssW(Math.max(240, Math.round(entries[0]!.contentRect.width))));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  // symmetric domain: vorticity is signed, zero sits on the paper middle
  const symSpan = useMemo(() => {
    let m = 0;
    for (let i = 0; i < field.length; i++) m = Math.max(m, Math.abs(field[i]!));
    return m || 1;
  }, [field]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const dpr = Math.min(3, window.devicePixelRatio || 1);
    canvas.width = Math.round(cssW * dpr);
    canvas.height = Math.round(cssH * dpr);

    // 1) the field itself at cols×rows, then the crisp upscale
    const off = document.createElement("canvas");
    off.width = cols;
    off.height = rows;
    const octx = off.getContext("2d");
    if (!octx) return;
    const img = octx.createImageData(cols, rows);
    for (let i = 0; i < field.length; i++) {
      const t = Math.min(1, Math.max(0, 0.5 + field[i]! / (2 * symSpan)));
      const [r, g, b] = sampleRamp(RAMP, t);
      img.data[i * 4] = r;
      img.data[i * 4 + 1] = g;
      img.data[i * 4 + 2] = b;
      img.data[i * 4 + 3] = 255;
    }
    octx.putImageData(img, 0, 0);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(off, 0, 0, canvas.width, canvas.height);
    setSpan(symSpan);

    // 2) overlays in canvas coordinates
    const scx = canvas.width / cols;
    const scy = canvas.height / rows;
    const [ew, eh] = extent ?? [cols, rows];
    const toPx = (xData: number, yData: number): [number, number] => [(xData / ew) * canvas.width, (yData / eh) * canvas.height];

    // streamlines of the harness velocity (thin, translucent, honest)
    if (showStreamlines && vortices && vortices.length > 0) {
      ctx.strokeStyle = p.fg;
      ctx.globalAlpha = 0.26;
      ctx.lineWidth = 1 * dpr;
      const stepData = (ew / cols) * 1.15;
      const nx = Math.max(6, Math.floor(cols / 16));
      const ny = Math.max(6, Math.floor(rows / 16));
      for (let iy = 1; iy < ny; iy++) {
        for (let ix = 1; ix < nx; ix++) {
          let x = (ix / nx) * ew;
          let y = (iy / ny) * eh;
          let tooClose = false;
          for (const vt of vortices) {
            if (Math.hypot(x - vt.x, y - vt.y) < (ew / cols) * 2.2) tooClose = true;
          }
          if (tooClose) continue;
          ctx.beginPath();
          ctx.moveTo(...toPx(x, y));
          for (let s = 0; s < 260; s++) {
            const [u1, v1] = vortexVelocity(vortices, x, y);
            const sp = Math.hypot(u1, v1) || 1e-9;
            const mx = x + (u1 / sp) * stepData * 0.5;
            const my = y + (v1 / sp) * stepData * 0.5;
            const [u2, v2] = vortexVelocity(vortices, mx, my);
            const sp2 = Math.hypot(u2, v2) || 1e-9;
            x += (u2 / sp2) * stepData;
            y += (v2 / sp2) * stepData;
            if (x < 0 || x > ew || y < 0 || y > eh) break;
            ctx.lineTo(...toPx(x, y));
          }
          ctx.stroke();
        }
      }
      ctx.globalAlpha = 1;
    }

    // detection rings + circulation disks
    ctx.strokeStyle = p.fg;
    ctx.lineWidth = 1.6 * dpr;
    for (const pk of peaks) {
      ctx.beginPath();
      ctx.arc(pk.c * scx, pk.r * scy, 7 * dpr, 0, 2 * Math.PI);
      ctx.stroke();
    }
    ctx.strokeStyle = p.amber;
    ctx.setLineDash([4 * dpr, 4 * dpr]);
    ctx.lineWidth = 1.3 * dpr;
    for (const c of circle) {
      ctx.beginPath();
      ctx.arc(c.c * scx, c.r * scy, c.radius * scx, 0, 2 * Math.PI);
      ctx.stroke();
    }
    ctx.setLineDash([]);
  }, [field, rows, cols, peaks, circle, vortices, extent, cssW, cssH, symSpan, showStreamlines, p]);

  const barStops = [0, 0.25, 0.5, 0.75, 1].map((t) => {
    const [r, g, b] = sampleRamp(RAMP, t);
    return `rgb(${r},${g},${b})`;
  });

  return (
    <div ref={wrapRef} className="w-full">
      <canvas
        ref={canvasRef}
        className="block w-full rounded-md"
        style={{ height: cssH, boxShadow: "inset 0 0 0 1px var(--color-line)" }}
        aria-label={ariaLabel}
        role="img"
      />
      {showColorbar ? (
        <div className="mt-1.5 flex items-center gap-2">
          <svg width="140" height="12" className="shrink-0 rounded-sm" aria-hidden>
            <defs>
              <linearGradient id="field-cbar" x1="0" x2="1" y1="0" y2="0">
                {barStops.map((c, i) => (
                  <stop key={i} offset={`${i * 25}%`} stopColor={c} />
                ))}
              </linearGradient>
            </defs>
            <rect x="0" y="0" width="140" height="12" rx="3" fill="url(#field-cbar)" />
          </svg>
          <span className="font-mono text-[11px] text-subtle tnum">
            −{fmtSci(span, 1)} … 0 … +{fmtSci(span, 1)} ζ
          </span>
        </div>
      ) : null}
    </div>
  );
}
