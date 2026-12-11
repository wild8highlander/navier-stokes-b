/**
 * charts.tsx - the plotting engine of the laboratory.
 *
 * A small, dependency-free SVG chart layer written for this project: log and
 * linear axes, multiple series, reference bands, error bars, forest plots and
 * bar charts, with a crosshair readout. Every figure of the interface is
 * drawn with it, so the visual language of the graphs is consistent with the
 * research figures of the repository.
 */

import { useEffect, useMemo, useRef, useState } from "react";

export interface Point {
  x: number;
  y: number;
}

export interface Series {
  label: string;
  points: Point[];
  color?: string;
  dashed?: boolean;
  fill?: boolean;
  width?: number;
  points2?: Point[];
  errors?: { x: number; lo: number; hi: number }[];
  opacity?: number;
}

export interface ReferenceLine {
  y?: number;
  x?: number;
  label?: string;
  color?: string;
  dashed?: boolean;
}

export interface ReferenceBand {
  x0?: number;
  x1?: number;
  y0?: number;
  y1?: number;
  color?: string;
  label?: string;
}

export interface PlotProps {
  series: Series[];
  height?: number;
  xScale?: "log" | "linear";
  yScale?: "log" | "linear";
  xLabel?: string;
  yLabel?: string;
  xDomain?: [number, number];
  yDomain?: [number, number];
  references?: ReferenceLine[];
  bands?: ReferenceBand[];
  yTicks?: number[];
  xTicks?: number[];
  legend?: boolean;
  tipFormat?: (p: Point, series: Series) => string;
  markers?: { x: number; y: number; label?: string; color?: string }[];
  padRight?: number;
}

const PALETTE = [
  "#45c8f5", "#f2b544", "#a78bfa", "#4ade80", "#f87171",
  "#60a5fa", "#fb923c", "#2dd4bf", "#e879f9", "#a3e635",
];

function niceTicks(min: number, max: number, count: number): number[] {
  if (!Number.isFinite(min) || !Number.isFinite(max) || max <= min) return [];
  const span = max - min;
  const raw = span / count;
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const norm = raw / mag;
  const step = (norm < 1.5 ? 1 : norm < 3 ? 2 : norm < 7 ? 5 : 10) * mag;
  const start = Math.ceil(min / step) * step;
  const out: number[] = [];
  for (let v = start; v <= max + step * 1e-6; v += step) out.push(v);
  return out;
}

function logTicks(min: number, max: number): number[] {
  const out: number[] = [];
  const lo = Math.floor(Math.log10(min));
  const hi = Math.ceil(Math.log10(max));
  // the number of decades decides how many labels per decade are readable
  const decades = hi - lo;
  const marks = decades > 6 ? [1] : decades > 3 ? [1, 5] : [1, 2, 5];
  for (let d = lo; d <= hi; d++) {
    for (const m of marks) {
      const v = m * Math.pow(10, d);
      if (v >= min * 0.999 && v <= max * 1.001) out.push(v);
    }
  }
  return out;
}

function fmtTick(v: number): string {
  if (v === 0) return "0";
  const a = Math.abs(v);
  if (a >= 1e4 || a < 1e-3) return v.toExponential(0).replace("e+", "e");
  if (a >= 100) return v.toFixed(0);
  if (a >= 10) return v.toFixed(a % 1 === 0 ? 0 : 1);
  if (a >= 1) return v.toFixed(a % 1 === 0 ? 0 : 2);
  return v.toFixed(3);
}

export function Plot({
  series,
  height = 260,
  xScale = "linear",
  yScale = "linear",
  xLabel,
  yLabel,
  xDomain,
  yDomain,
  references,
  bands,
  yTicks,
  xTicks,
  legend = true,
  tipFormat,
  markers,
  padRight = 14,
}: PlotProps) {
  const hostRef = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(560);
  const [hover, setHover] = useState<{ px: number; py: number; p: Point; s: Series } | null>(null);

  useEffect(() => {
    const el = hostRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setWidth(Math.max(280, el.clientWidth)));
    ro.observe(el);
    setWidth(Math.max(280, el.clientWidth));
    return () => ro.disconnect();
  }, []);

  const m = { l: 54, r: padRight, t: 12, b: 34 };
  const iw = Math.max(40, width - m.l - m.r);
  const ih = Math.max(40, height - m.t - m.b);

  const dom = useMemo(() => {
    const xs: number[] = [];
    const ys: number[] = [];
    for (const s of series) {
      for (const p of s.points) {
        if (Number.isFinite(p.x)) xs.push(p.x);
        if (Number.isFinite(p.y)) ys.push(p.y);
      }
      if (s.points2) {
        for (const p of s.points2) {
          if (Number.isFinite(p.x)) xs.push(p.x);
          if (Number.isFinite(p.y)) ys.push(p.y);
        }
      }
      if (s.errors) {
        for (const e of s.errors) {
          xs.push(e.x);
          ys.push(e.lo, e.hi);
        }
      }
    }
    for (const r of references ?? []) {
      if (r.y !== undefined) ys.push(r.y);
      if (r.x !== undefined) xs.push(r.x);
    }
    for (const b of bands ?? []) {
      if (b.y0 !== undefined) ys.push(b.y0);
      if (b.y1 !== undefined) ys.push(b.y1);
      if (b.x0 !== undefined) xs.push(b.x0);
      if (b.x1 !== undefined) xs.push(b.x1);
    }
    const fit = (vals: number[], d: [number, number] | undefined, scale: "log" | "linear") => {
      if (d) return d;
      const v = vals.filter((x) => Number.isFinite(x) && (scale !== "log" || x > 0));
      if (!v.length) return scale === "log" ? [1, 10] : [0, 1];
      let lo = Math.min(...v);
      let hi = Math.max(...v);
      if (scale === "log") {
        lo = lo > 0 ? lo : 1e-6;
        hi = hi > lo ? hi : lo * 10;
        const span = Math.log10(hi / lo);
        lo = Math.pow(10, Math.floor(Math.log10(lo)));
        hi = Math.pow(10, Math.ceil(Math.log10(hi)));
        if (hi === lo) hi = lo * 10;
        void span;
      } else {
        const pad = (hi - lo) * 0.08 || Math.abs(hi) * 0.1 || 1;
        lo -= pad;
        hi += pad;
      }
      return [lo, hi] as [number, number];
    };
    return {
      x: fit(xs, xDomain, xScale),
      y: fit(ys, yDomain, yScale),
    };
  }, [series, references, bands, xDomain, yDomain, xScale, yScale]);

  const sx = (v: number) => {
    if (xScale === "log") {
      const a = Math.log10(dom.x[0]);
      const b = Math.log10(dom.x[1]);
      return m.l + ((Math.log10(Math.max(v, 1e-300)) - a) / (b - a)) * iw;
    }
    return m.l + ((v - dom.x[0]) / (dom.x[1] - dom.x[0])) * iw;
  };
  const sy = (v: number) => {
    if (yScale === "log") {
      const a = Math.log10(dom.y[0]);
      const b = Math.log10(dom.y[1]);
      return m.t + ih - ((Math.log10(Math.max(v, 1e-300)) - a) / (b - a)) * ih;
    }
    return m.t + ih - ((v - dom.y[0]) / (dom.y[1] - dom.y[0])) * ih;
  };

  const xTicksResolved = xTicks ?? (xScale === "log" ? logTicks(dom.x[0], dom.x[1]) : niceTicks(dom.x[0], dom.x[1], 6));
  const yTicksResolved = yTicks ?? (yScale === "log" ? logTicks(dom.y[0], dom.y[1]) : niceTicks(dom.y[0], dom.y[1], 5));

  const path = (pts: Point[]) => {
    let d = "";
    let started = false;
    for (const p of pts) {
      if (!Number.isFinite(p.x) || !Number.isFinite(p.y)) { started = false; continue; }
      const X = sx(p.x);
      const Y = sy(p.y);
      d += (started ? "L" : "M") + X.toFixed(2) + " " + Y.toFixed(2) + " ";
      started = true;
    }
    return d.trim();
  };

  const onMove = (ev: React.MouseEvent<SVGSVGElement>) => {
    const rect = ev.currentTarget.getBoundingClientRect();
    const px = ev.clientX - rect.left;
    let best: { p: Point; s: Series; d: number } | null = null;
    for (const s of series) {
      for (const p of s.points) {
        const d = Math.hypot(sx(p.x) - px, 0);
        if (!best || d < best.d) best = { p, s, d };
      }
    }
    if (!best) { setHover(null); return; }
    setHover({ px, py: sy(best.p.y), p: best.p, s: best.s });
  };

  return (
    <div className="chart-wrap" ref={hostRef}>
      <svg
        width={width}
        height={height}
        onMouseMove={onMove}
        onMouseLeave={() => setHover(null)}
        role="img"
      >
        {/* grid */}
        {yTicksResolved.map((t) => (
          <line
            key={"gy" + t}
            x1={m.l}
            x2={m.l + iw}
            y1={sy(t)}
            y2={sy(t)}
            stroke="var(--line-1)"
            strokeWidth={1}
          />
        ))}
        {xTicksResolved.map((t) => (
          <line
            key={"gx" + t}
            y1={m.t}
            y2={m.t + ih}
            x1={sx(t)}
            x2={sx(t)}
            stroke="var(--line-1)"
            strokeWidth={1}
          />
        ))}
        {/* bands */}
        {(bands ?? []).map((b, i) => (
          <rect
            key={"band" + i}
            x={b.x0 !== undefined ? sx(b.x0) : m.l}
            x2={b.x1 !== undefined ? sx(b.x1) : m.l + iw}
            y={b.y1 !== undefined ? sy(b.y1) : m.t}
            y2={b.y0 !== undefined ? sy(b.y0) : m.t + ih}
            fill={b.color ?? "var(--accent-soft)"}
            opacity={0.5}
          />
        ))}
        {/* axes */}
        <line x1={m.l} x2={m.l + iw} y1={m.t + ih} y2={m.t + ih} stroke="var(--line-3)" />
        <line x1={m.l} x2={m.l} y1={m.t} y2={m.t + ih} stroke="var(--line-3)" />
        {yTicksResolved.map((t) => (
          <text
            key={"ty" + t}
            x={m.l - 8}
            y={sy(t) + 3.5}
            textAnchor="end"
            fontSize={10}
            fill="var(--ink-3)"
            fontFamily="var(--font-mono)"
          >
            {fmtTick(t)}
          </text>
        ))}
        {xTicksResolved.map((t) => (
          <text
            key={"tx" + t}
            x={sx(t)}
            y={m.t + ih + 15}
            textAnchor="middle"
            fontSize={10}
            fill="var(--ink-3)"
            fontFamily="var(--font-mono)"
          >
            {fmtTick(t)}
          </text>
        ))}
        {yLabel && (
          <text
            x={-(m.t + ih / 2)}
            y={13}
            transform="rotate(-90)"
            textAnchor="middle"
            fontSize={10}
            fill="var(--ink-4)"
          >
            {yLabel}
          </text>
        )}
        {xLabel && (
          <text x={m.l + iw / 2} y={height - 2} textAnchor="middle" fontSize={10} fill="var(--ink-4)">
            {xLabel}
          </text>
        )}
        {/* reference lines */}
        {(references ?? []).map((r, i) => (
          <g key={"ref" + i}>
            {r.y !== undefined && (
              <>
                <line
                  x1={m.l}
                  x2={m.l + iw}
                  y1={sy(r.y)}
                  y2={sy(r.y)}
                  stroke={r.color ?? "var(--warm)"}
                  strokeDasharray={r.dashed === false ? undefined : "4 4"}
                  strokeWidth={1.2}
                  opacity={0.85}
                />
                {r.label && (
                  <text
                    x={m.l + iw - 4}
                    y={sy(r.y) - 5}
                    textAnchor="end"
                    fontSize={10}
                    fill={r.color ?? "var(--warm)"}
                  >
                    {r.label}
                  </text>
                )}
              </>
            )}
            {r.x !== undefined && (
              <>
                <line
                  y1={m.t}
                  y2={m.t + ih}
                  x1={sx(r.x)}
                  x2={sx(r.x)}
                  stroke={r.color ?? "var(--warm)"}
                  strokeDasharray="4 4"
                  strokeWidth={1.2}
                  opacity={0.85}
                />
                {r.label && (
                  <text
                    x={sx(r.x) + 5}
                    y={m.t + 12}
                    fontSize={10}
                    fill={r.color ?? "var(--warm)"}
                  >
                    {r.label}
                  </text>
                )}
              </>
            )}
          </g>
        ))}
        {/* series */}
        {series.map((s, si) => {
          const color = s.color ?? PALETTE[si % PALETTE.length];
          const d = path(s.points);
          return (
            <g key={s.label + si}>
              {s.fill && d && (
                <path
                  d={d + " L" + sx(s.points[s.points.length - 1]?.x ?? dom.x[0]) + " " + (m.t + ih) + " L" + sx(s.points[0]?.x ?? dom.x[0]) + " " + (m.t + ih) + " Z"}
                  fill={color}
                  opacity={0.12}
                />
              )}
              {s.points2 && (
                <path
                  d={path(s.points2)}
                  fill="none"
                  stroke={color}
                  strokeWidth={s.width ?? 1.6}
                  strokeDasharray="3 3"
                  opacity={0.55}
                />
              )}
              {d && (
                <path
                  d={d}
                  fill="none"
                  stroke={color}
                  strokeWidth={s.width ?? 1.8}
                  strokeDasharray={s.dashed ? "5 4" : undefined}
                  opacity={s.opacity ?? 1}
                  strokeLinejoin="round"
                  strokeLinecap="round"
                />
              )}
              {(s.errors ?? []).map((e, i) => (
                <g key={"e" + i}>
                  <line
                    x1={sx(e.x)}
                    x2={sx(e.x)}
                    y1={sy(e.lo)}
                    y2={sy(e.hi)}
                    stroke={color}
                    strokeWidth={1.2}
                    opacity={0.8}
                  />
                  <line x1={sx(e.x) - 4} x2={sx(e.x) + 4} y1={sy(e.lo)} y2={sy(e.lo)} stroke={color} strokeWidth={1.2} />
                  <line x1={sx(e.x) - 4} x2={sx(e.x) + 4} y1={sy(e.hi)} y2={sy(e.hi)} stroke={color} strokeWidth={1.2} />
                </g>
              ))}
            </g>
          );
        })}
        {/* markers */}
        {(markers ?? []).map((mk, i) => (
          <g key={"mk" + i}>
            <circle cx={sx(mk.x)} cy={sy(mk.y)} r={4} fill={mk.color ?? "var(--accent)"} stroke="var(--bg-0)" strokeWidth={1.5} />
            {mk.label && (
              <text x={sx(mk.x) + 8} y={sy(mk.y) + 3} fontSize={10} fill={mk.color ?? "var(--accent)"}>
                {mk.label}
              </text>
            )}
          </g>
        ))}
        {/* hover */}
        {hover && (
          <g>
            <line x1={m.l} x2={m.l + iw} y1={hover.py} y2={hover.py} stroke="var(--ink-4)" strokeDasharray="3 3" />
            <circle cx={sx(hover.p.x)} cy={hover.py} r={4} fill={hover.s.color ?? "var(--accent)"} />
          </g>
        )}
      </svg>
      {hover && (
        <div
          className="chart-tip"
          style={{ left: sx(hover.p.x), top: sy(hover.p.y) }}
        >
          {tipFormat
            ? tipFormat(hover.p, hover.s)
            : `x=${fmtTick(hover.p.x)}  y=${fmtTick(hover.p.y)}`}
        </div>
      )}
      {legend && series.length > 0 && (
        <div className="chart-legend">
          {series.map((s, i) => (
            <span key={s.label + i}>
              <i style={{ background: s.color ?? PALETTE[i % PALETTE.length] }} />
              {s.label}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

/** Horizontal forest plot: rows with a point estimate and an interval. */
export interface ForestRow {
  label: string;
  value: number;
  lo: number;
  hi: number;
  note?: string;
}

export function Forest({
  rows,
  xLabel,
  height,
  zeroLine = 0,
  color = "var(--accent)",
  logScale = false,
}: {
  rows: ForestRow[];
  xLabel?: string;
  height?: number;
  zeroLine?: number;
  color?: string;
  logScale?: boolean;
}) {
  const hostRef = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(560);
  useEffect(() => {
    const el = hostRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setWidth(Math.max(280, el.clientWidth)));
    ro.observe(el);
    setWidth(Math.max(280, el.clientWidth));
    return () => ro.disconnect();
  }, []);
  const m = { l: 150, r: 60, t: 10, b: 26 };
  const rowH = 26;
  const h = height ?? rows.length * rowH + m.t + m.b;
  const iw = Math.max(40, width - m.l - m.r);
  const lo = Math.min(...rows.map((r) => r.lo), zeroLine);
  const hi = Math.max(...rows.map((r) => r.hi), zeroLine);
  const useLog = logScale && lo > 0;
  const sx = (v: number) => {
    if (useLog) {
      const a = Math.log10(lo);
      const b = Math.log10(hi);
      return m.l + ((Math.log10(Math.max(v, 1e-300)) - a) / (b - a || 1)) * iw;
    }
    return m.l + ((v - lo) / (hi - lo || 1)) * iw;
  };
  return (
    <div className="chart-wrap" ref={hostRef}>
      <svg width={width} height={h}>
        <line x1={sx(zeroLine)} x2={sx(zeroLine)} y1={m.t} y2={h - m.b} stroke="var(--line-3)" strokeDasharray="3 3" />
        {rows.map((r, i) => {
          const y = m.t + i * rowH + rowH / 2;
          return (
            <g key={r.label + i}>
              <text x={m.l - 10} y={y + 4} textAnchor="end" fontSize={11} fill="var(--ink-2)">
                {r.label}
              </text>
              <line x1={sx(r.lo)} x2={sx(r.hi)} y1={y} y2={y} stroke={color} strokeWidth={1.6} opacity={0.85} />
              <line x1={sx(r.lo)} x2={sx(r.lo)} y1={y - 5} y2={y + 5} stroke={color} strokeWidth={1.6} />
              <line x1={sx(r.hi)} x2={sx(r.hi)} y1={y - 5} y2={y + 5} stroke={color} strokeWidth={1.6} />
              <circle cx={sx(r.value)} cy={y} r={3.6} fill={color} stroke="var(--bg-0)" strokeWidth={1.2} />
              {r.note && (
                <text x={width - 6} y={y + 4} textAnchor="end" fontSize={10} fill="var(--ink-4)" fontFamily="var(--font-mono)">
                  {r.note}
                </text>
              )}
            </g>
          );
        })}
        <line x1={m.l} x2={m.l + iw} y1={h - m.b} y2={h - m.b} stroke="var(--line-3)" />
        {xLabel && (
          <text x={m.l + iw / 2} y={h - 4} textAnchor="middle" fontSize={10} fill="var(--ink-4)">
            {xLabel}
          </text>
        )}
      </svg>
    </div>
  );
}

/** Compact bar chart for gate tables and comparisons. */
export function Bars({
  items,
  height = 160,
  color = "var(--accent)",
  format,
}: {
  items: { label: string; value: number; note?: string }[];
  height?: number;
  color?: string;
  format?: (v: number) => string;
}) {
  const max = Math.max(...items.map((i) => Math.abs(i.value)), 1e-12);
  return (
    <div className="stack sm">
      {items.map((it) => (
        <div key={it.label} className="stack" style={{ gap: 4 }}>
          <div className="row tiny">
            <span className="dim">{it.label}</span>
            <span className="spacer" />
            <span className="num" style={{ color: "var(--ink-0)" }}>
              {format ? format(it.value) : it.value.toFixed(4)}
            </span>
          </div>
          <div style={{ height: 6, background: "var(--line-1)", borderRadius: 3, overflow: "hidden" }}>
            <div
              style={{
                width: `${(Math.abs(it.value) / max) * 100}%`,
                height: "100%",
                background: color,
                borderRadius: 3,
              }}
            />
          </div>
          {it.note && <div className="tiny muted">{it.note}</div>}
        </div>
      ))}
    </div>
  );
}
