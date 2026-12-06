/**
 * Plots of the second generation (advisor point 7). What changed against
 * generation 1:
 *
 *  - size follows the container (ResizeObserver); text is set in real pixels,
 *    so a 9px caption on a 360px phone no longer collapses to 5.8px — the
 *    floor is 12px at every viewport;
 *  - every stroke carries vector-effect: non-scaling-stroke;
 *  - a crosshair with a value tooltip; the curves morph smoothly (180 ms)
 *    when a slider moves, and jump instantly under reduced motion;
 *  - optional log axes with honest decade ticks;
 *  - the export menu: SVG (fonts embedded), PNG ×4, PDF — in the same style;
 *  - ghost support: a refused state overlays the well with the reason, the
 *    plot never goes silently blank.
 *
 * All colors are resolved from design/tokens.json through paletteOf(theme)
 * so the exported file is pixel-faithful outside the console.
 */

import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { useUi } from "@/components/ui-context.tsx";
import { GhostOverlay } from "@/components/state-chip.tsx";
import { paletteOf } from "@/lib/palette.ts";
import { cubicEase, useReducedMotion, DUR } from "@/lib/motion.ts";
import { exportPlot, type ExportFormat } from "@/lib/exporters.ts";

export type Series = {
  points: Array<{ x: number; y: number }>;
  color: string;
  width?: number;
  dash?: string;
  opacity?: number;
  label?: string;
  /** Marker shape when the series is pointed (colorblind mode adds shapes). */
  shape?: "circle" | "diamond" | "square" | "triangle";
};

export type Marker = { x: number; y: number; color: string; label?: string; shape?: Series["shape"] };
export type HLine = { y: number; color: string; dash?: string; label?: string };

type Scale = "linear" | "log";

const TICK_FLOOR = 12; // px, the caption floor of the advisor's point 7

function niceTicksLog(min: number, max: number, maxTicks = 6): number[] {
  const out: number[] = [];
  const lo = Math.floor(Math.log10(min));
  const hi = Math.ceil(Math.log10(max));
  for (let e = lo; e <= hi; e++) {
    for (const m of [1, 2, 5]) {
      const v = m * 10 ** e;
      if (v >= min * 0.999 && v <= max * 1.001) out.push(v);
      if (out.length > 24) return out;
    }
  }
  return out.length > maxTicks ? out.filter((_, i) => i % 2 === 0) : out;
}

function niceTicksLinear(min: number, max: number, count: number): number[] {
  const out: number[] = [];
  for (let i = 0; i <= count; i++) out.push(min + (i * (max - min)) / count);
  return out;
}

function fmtTick(v: number): string {
  const a = Math.abs(v);
  if (a !== 0 && (a < 1e-2 || a >= 1e4)) {
    return v.toExponential(0).replace("e+", "e");
  }
  return `${+v.toFixed(3)}`;
}

/** Morph helper: animate the points array from the previous to the next. */
function useMorphed(points: Array<{ x: number; y: number }>, reduce: boolean): Array<{ x: number; y: number }> {
  const prevRef = useRef<typeof points>(points);
  const [t, setT] = useState(1);
  const fromRef = useRef<typeof points>(points);
  const nextKey = useRef(0);

  useEffect(() => {
    const prev = prevRef.current;
    prevRef.current = points;
    if (reduce || prev === points || prev.length !== points.length || points.length === 0) {
      fromRef.current = points;
      setT(1);
      return;
    }
    fromRef.current = prev;
    const start = performance.now();
    nextKey.current += 1;
    const key = nextKey.current;
    let raf = 0;
    const step = (now: number) => {
      if (key !== nextKey.current) return;
      const u = Math.min(1, (now - start) / DUR.curveMorph);
      setT(u >= 1 ? 1 : cubicEase(u));
      if (u < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [points, reduce]);

  if (t >= 1) return points;
  const from = fromRef.current;
  if (from.length !== points.length) return points;
  return points.map((p, i) => ({
    x: from[i]!.x + (p.x - from[i]!.x) * t,
    y: from[i]!.y + (p.y - from[i]!.y) * t,
  }));
}

function markerPath(shape: Series["shape"], x: number, y: number, r: number): string {
  switch (shape) {
    case "diamond":
      return `M ${x} ${y - r * 1.2} L ${x + r * 1.2} ${y} L ${x} ${y + r * 1.2} L ${x - r * 1.2} ${y} Z`;
    case "square":
      return `M ${x - r} ${y - r} H ${x + r} V ${y + r} H ${x - r} Z`;
    case "triangle":
      return `M ${x} ${y - r * 1.2} L ${x + r * 1.1} ${y + r * 0.8} L ${x - r * 1.1} ${y + r * 0.8} Z`;
    default:
      return "";
  }
}

export function Plot({
  height = 260,
  xDomain,
  yDomain,
  series: rawSeries,
  markers = [],
  hLines = [],
  xLabel,
  yLabel,
  xTicks = 5,
  yTicks = 4,
  ariaLabel,
  xScale = "linear",
  yScale = "linear",
  exportName,
  ghost,
}: {
  height?: number;
  xDomain: [number, number];
  yDomain: [number, number];
  series: Series[];
  markers?: Marker[];
  hLines?: HLine[];
  xLabel?: string;
  yLabel?: string;
  xTicks?: number;
  yTicks?: number;
  ariaLabel: string;
  xScale?: Scale;
  yScale?: Scale;
  exportName?: string;
  ghost?: { reason: string; hint?: string };
}): ReactNode {
  const ui = useUi();
  const reduce = useReducedMotion();
  const p = paletteOf(ui.theme);
  const wrapRef = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const [width, setWidth] = useState(560);
  const [crossX, setCrossX] = useState<number | null>(null);
  const [exporting, setExporting] = useState<ExportFormat | null>(null);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    const ro = new ResizeObserver((entries) => {
      const w = Math.max(240, Math.round(entries[0]!.contentRect.width));
      setWidth(w);
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  // log domains fall back to linear when the data does not live on the axis
  const xLo = xDomain[0] > 0 || xScale === "linear" ? xDomain[0] : Math.max(xDomain[0], 1e-12);
  const yLo = yDomain[0] > 0 || yScale === "linear" ? yDomain[0] : Math.max(yDomain[0], 1e-12);
  const useLogX = xScale === "log" && xDomain[0] > 0;
  const useLogY = yScale === "log" && yDomain[0] > 0;
  const xf = (v: number) => (useLogX ? Math.log10(Math.max(v, 1e-300)) : v);
  const yf = (v: number) => (useLogY ? Math.log10(Math.max(v, 1e-300)) : v);
  const X0 = xf(xLo);
  const X1 = xf(xDomain[1]);
  const Y0 = yf(yLo);
  const Y1 = yf(yDomain[1]);

  const mL = 52;
  const mR = 14;
  const mT = 14;
  const mB = 36;
  const iw = Math.max(60, width - mL - mR);
  const ih = Math.max(40, height - mT - mB);
  const sx = (x: number) => mL + ((xf(x) - X0) / (X1 - X0 || 1)) * iw;
  const sy = (y: number) => mT + ih - ((yf(y) - Y0) / (Y1 - Y0 || 1)) * ih;

  // morphing lives in <MorphSeries> children (one hook per series, legal);
  // the crosshair reads the final points, which is the value the tooltip shows
  const series = rawSeries;

  const xTickVals = useMemo(
    () => (useLogX ? niceTicksLog(xLo, xDomain[1], xTicks) : niceTicksLinear(xLo, xDomain[1], xTicks)),
    [useLogX, xLo, xDomain[1], xTicks],
  );
  const yTickVals = useMemo(
    () => (useLogY ? niceTicksLog(yLo, yDomain[1], yTicks) : niceTicksLinear(yLo, yDomain[1], yTicks)),
    [useLogY, yLo, yDomain[1], yTicks],
  );

  // crosshair: nearest sample per series at the pointer's data-x
  const cross = useMemo(() => {
    if (crossX === null) return null;
    const dataX = X0 + ((crossX - mL) / iw) * (X1 - X0);
    const inv = (v: number) => (useLogX ? 10 ** v : v);
    const dx = inv(dataX);
    const rows = series
      .map((s) => {
        let best: { x: number; y: number } | null = null;
        let bd = Infinity;
        for (const q of s.points) {
          if (!Number.isFinite(q.x) || !Number.isFinite(q.y)) continue;
          const d = Math.abs(xf(q.x) - dataX);
          if (d < bd) {
            bd = d;
            best = q;
          }
        }
        return best ? { label: s.label ?? "", color: s.color, x: best.x, y: best.y, shape: s.shape } : null;
      })
      .filter((r): r is NonNullable<typeof r> => r !== null);
    return { px: crossX, dx, rows };
  }, [crossX, series, X0, X1, iw, useLogX]);

  const doExport = async (fmt: ExportFormat) => {
    if (!svgRef.current || !exportName) return;
    setExporting(fmt);
    try {
      await exportPlot(svgRef.current, fmt, exportName, ui.theme);
    } finally {
      setExporting(null);
    }
  };

  return (
    <div ref={wrapRef} className="relative">
      {exportName ? (
        <div className="no-print mb-1.5 flex items-center gap-1.5 text-[11px] text-subtle">
          <span className="font-mono">export</span>
          {(["svg", "png", "pdf"] as ExportFormat[]).map((f) => (
            <button
              key={f}
              type="button"
              disabled={exporting !== null}
              onClick={() => void doExport(f)}
              className="rounded-md border border-line bg-surface-2 px-1.5 py-0.5 font-mono text-[11px] text-muted transition-colors hover:text-fg hover:border-line-strong"
              title={f === "png" ? "raster at 4x, fonts embedded" : f === "pdf" ? "one page, image embedded" : "vector, fonts embedded"}
            >
              {exporting === f ? "…" : f.toUpperCase()}
            </button>
          ))}
          <span className="ml-auto hidden sm:inline">hover for the crosshair</span>
        </div>
      ) : null}

      <svg
        ref={svgRef}
        width={width}
        height={height}
        viewBox={`0 0 ${width} ${height}`}
        className="block w-full touch-none"
        role="img"
        aria-label={ariaLabel}
        onPointerMove={(e) => {
          const rect = e.currentTarget.getBoundingClientRect();
          const px = e.clientX - rect.left;
          setCrossX(px >= mL && px <= width - mR ? px : null);
        }}
        onPointerLeave={() => setCrossX(null)}
      >
        {/* grid */}
        {yTickVals.map((y, i) => (
          <g key={`gy${i}`}>
            <line x1={mL} x2={width - mR} y1={sy(y)} y2={sy(y)} stroke={p.line} strokeWidth="0.6" opacity={p === paletteOf("paper") ? 0.8 : 0.55} vectorEffect="non-scaling-stroke" />
            <text x={mL - 7} y={sy(y) + 4} textAnchor="end" fill={p.subtle} fontSize={TICK_FLOOR} fontFamily="IBM Plex Mono, monospace">
              {fmtTick(y)}
            </text>
          </g>
        ))}
        {xTickVals.map((x, i) => (
          <g key={`gx${i}`}>
            <line x1={sx(x)} x2={sx(x)} y1={mT} y2={mT + ih} stroke={p.line} strokeWidth="0.6" opacity={p === paletteOf("paper") ? 0.65 : 0.4} vectorEffect="non-scaling-stroke" />
            <text x={sx(x)} y={mT + ih + 16} textAnchor="middle" fill={p.subtle} fontSize={TICK_FLOOR} fontFamily="IBM Plex Mono, monospace">
              {fmtTick(x)}
            </text>
          </g>
        ))}

        {/* reference lines */}
        {hLines.map((h, i) => (
          <g key={`h${i}`}>
            <line x1={mL} x2={width - mR} y1={sy(h.y)} y2={sy(h.y)} stroke={h.color} strokeWidth="1.1" strokeDasharray={h.dash ?? "4 4"} vectorEffect="non-scaling-stroke" />
            {h.label ? (
              <text x={width - mR - 5} y={sy(h.y) - 5} textAnchor="end" fill={h.color} fontSize={TICK_FLOOR} fontFamily="IBM Plex Mono, monospace">
                {h.label}
              </text>
            ) : null}
          </g>
        ))}

        {/* series (each morphs independently) */}
        {series.map((s, i) => (
          <MorphSeries key={`s${i}`} s={s} reduce={reduce} sx={sx} sy={sy} yLo={yLo} yHi={yDomain[1]} />
        ))}

        {/* markers */}
        {markers.map((m, i) => (
          <g key={`m${i}`}>
            {m.shape && m.shape !== "circle" ? (
              <path d={markerPath(m.shape, sx(m.x), sy(m.y), 3.4)} fill={m.color} />
            ) : (
              <circle cx={sx(m.x)} cy={sy(m.y)} r="3.4" fill={m.color} />
            )}
            {m.label ? (
              <text x={sx(m.x) + 7} y={sy(m.y) - 6} fill={m.color} fontSize={TICK_FLOOR} fontFamily="IBM Plex Mono, monospace">
                {m.label}
              </text>
            ) : null}
          </g>
        ))}

        {/* crosshair */}
        {cross ? (
          <g>
            <line x1={cross.px} x2={cross.px} y1={mT} y2={mT + ih} stroke={p.lineStrong} strokeWidth="1" vectorEffect="non-scaling-stroke" />
            {cross.rows.map((r, i) => (
              <g key={`c${i}`}>
                {r.shape && r.shape !== "circle" ? (
                  <path d={markerPath(r.shape, cross.px, sy(r.y), 3.2)} fill={r.color} />
                ) : (
                  <circle cx={cross.px} cy={sy(r.y)} r="3.2" fill={r.color} />
                )}
              </g>
            ))}
          </g>
        ) : null}

        {/* axis captions, always >= 12px */}
        {yLabel ? (
          <text
            x={13}
            y={mT + ih / 2}
            fill={p.muted}
            fontSize={TICK_FLOOR}
            textAnchor="middle"
            transform={`rotate(-90 13 ${mT + ih / 2})`}
            fontFamily="Source Sans 3, sans-serif"
          >
            {yLabel}
          </text>
        ) : null}
        {xLabel ? (
          <text x={mL + iw / 2} y={height - 3} textAnchor="middle" fill={p.muted} fontSize={TICK_FLOOR} fontFamily="Source Sans 3, sans-serif">
            {xLabel}
          </text>
        ) : null}
      </svg>

      {/* the crosshair tooltip as HTML (crisp text, flips at the right edge) */}
      {cross ? (
        <div
          className="card-raised pointer-events-none absolute z-20 px-2.5 py-1.5 font-mono text-[11px] leading-snug"
          style={{
            left: Math.min(Math.max(cross.px + 10, 4), width - 170),
            top: mT + 6,
            minWidth: 150,
            boxShadow: "var(--shadow-e2)",
          }}
        >
          <p className="text-subtle">x = {fmtTick(cross.dx)}</p>
          {cross.rows.map((r, i) => (
            <p key={i} style={{ color: r.color }} className="tnum">
              {r.label ? `${r.label} = ` : "y = "}
              {fmtTick(r.y)}
            </p>
          ))}
        </div>
      ) : null}

      {ghost ? <GhostOverlay reason={ghost.reason} hint={ghost.hint} /> : null}
    </div>
  );
}

/** One series as its own component so the morph hook is used legally. */
function MorphSeries({
  s,
  reduce,
  sx,
  sy,
  yLo,
  yHi,
}: {
  s: Series;
  reduce: boolean;
  sx: (x: number) => number;
  sy: (y: number) => number;
  yLo: number;
  yHi: number;
}): ReactNode {
  const points = useMorphed(s.points, reduce);
  return (
    <polyline
      fill="none"
      stroke={s.color}
      strokeWidth={s.width ?? 1.8}
      strokeDasharray={s.dash}
      opacity={s.opacity ?? 1}
      strokeLinejoin="round"
      strokeLinecap="round"
      vectorEffect="non-scaling-stroke"
      points={points
        .filter((q) => Number.isFinite(q.x) && Number.isFinite(q.y))
        .map((q) => `${sx(q.x).toFixed(2)},${sy(Math.max(yLo, Math.min(yHi, q.y))).toFixed(2)}`)
        .join(" ")}
    />
  );
}

/** The Talagrand histogram, same generation: resize, export, 12px captions. */
export function Histogram({
  counts,
  expectation,
  height = 170,
  ariaLabel,
  exportName,
}: {
  counts: number[];
  expectation?: number;
  height?: number;
  ariaLabel: string;
  exportName?: string;
}): ReactNode {
  const ui = useUi();
  const p = paletteOf(ui.theme);
  const wrapRef = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const [width, setWidth] = useState(560);
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    const ro = new ResizeObserver((entries) => setWidth(Math.max(240, Math.round(entries[0]!.contentRect.width))));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const max = Math.max(...counts, expectation ?? 0, 1);
  const mB = 26;
  const mT = 10;
  const ih = height - mB - mT;
  const bw = (width - 20) / counts.length;

  return (
    <div ref={wrapRef} className="relative">
      {exportName ? (
        <div className="no-print mb-1.5 flex items-center gap-1.5 text-[11px] text-subtle">
          <span className="font-mono">export</span>
          <button
            type="button"
            disabled={exporting}
            onClick={async () => {
              if (!svgRef.current) return;
              setExporting(true);
              try {
                await exportPlot(svgRef.current, "svg", exportName, ui.theme);
              } finally {
                setExporting(false);
              }
            }}
            className="rounded-md border border-line bg-surface-2 px-1.5 py-0.5 font-mono text-[11px] text-muted hover:border-line-strong hover:text-fg"
          >
            {exporting ? "…" : "SVG"}
          </button>
        </div>
      ) : null}
      <svg ref={svgRef} width={width} height={height} viewBox={`0 0 ${width} ${height}`} className="block w-full" role="img" aria-label={ariaLabel}>
        {counts.map((c, i) => {
          const h = (c / max) * ih;
          const flag = expectation !== undefined && Math.abs(c - expectation) > 2.5 * Math.sqrt(expectation);
          return (
            <rect
              key={i}
              x={10 + i * bw + 1}
              y={mT + ih - h}
              width={Math.max(1, bw - 2)}
              height={Math.max(0, h)}
              fill={flag ? p.fail : p.accent}
              opacity="0.88"
            />
          );
        })}
        {expectation !== undefined ? (
          <line x1={10} x2={width - 10} y1={mT + ih - (expectation / max) * ih} y2={mT + ih - (expectation / max) * ih} stroke={p.amber} strokeDasharray="4 4" strokeWidth="1.2" vectorEffect="non-scaling-stroke" />
        ) : null}
        <text x={10} y={height - 6} fill={p.subtle} fontSize={TICK_FLOOR} fontFamily="IBM Plex Mono, monospace">
          rank 0
        </text>
        <text x={width - 10} y={height - 6} textAnchor="end" fill={p.subtle} fontSize={TICK_FLOOR} fontFamily="IBM Plex Mono, monospace">
          rank {counts.length - 1} (members)
        </text>
      </svg>
    </div>
  );
}
