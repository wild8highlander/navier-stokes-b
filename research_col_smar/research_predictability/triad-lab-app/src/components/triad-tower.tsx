/**
 * The triad tower, generation 3 (advisor point 6): a real 3D projection of
 * the stack of triads over pressure levels 850 -> 250 hPa, drawn on canvas
 * with a painter's algorithm:
 *
 *  - each level is a translucent GLASS triangle on the ln p axis;
 *  - the glass is tinted by the level's own correction K (the idea the
 *    web version lost against tower.png): slate for the calm chain, amber
 *    as K grows;
 *  - the vertices leave fading vortex traces; a soft bloom (a blurred
 *    lighter composite) glows over the whole scene;
 *  - the column twist (E02: d ln w / d ln p = -2.01) sets the per-level
 *    rotation rates; the radius breathes with the declared ea.
 *
 * prefers-reduced-motion and canvas-less environments get the SVG fallback
 * (the generation-1 pseudo-perspective), which is kept verbatim below.
 */

import { useEffect, useRef, useState, type ReactNode } from "react";
import { useUi } from "@/components/ui-context.tsx";
import { paletteOf, mixHex, DESIGN_TOKENS, type ThemeName } from "@/lib/palette.ts";
import { kUnified } from "@/lib/laws.ts";
import { E02_TWIST } from "@/lib/constants.ts";
import { useReducedMotion } from "@/lib/motion.ts";

const W = 640;
const H = 760;
const LEVELS = DESIGN_TOKENS.stack.levels; // 9
const GLASS = DESIGN_TOKENS.stack.glassAlpha;
const EDGE = DESIGN_TOKENS.stack.edgeAlpha;
const TRACE_ALPHA = DESIGN_TOKENS.stack.traceAlpha;
const BLOOM = DESIGN_TOKENS.stack.bloomStrength;

type Props = {
  ea: number;
  eg?: number;
  psi?: number;
  admissible: boolean;
  bOn?: boolean;
  /** (ea at the bottom level, ea at the top level); defaults to uniform. */
  eaProfile?: [number, number];
  compact?: boolean;
};

type V3 = [number, number, number];

/* ------------------------------------------------------------------ */
/* 3D projection                                                       */
/* ------------------------------------------------------------------ */

const CAM_DIST = 5.2;
const FOCAL = 3.05;
const PITCH = 0.34; // ~19.5 degrees downward look

function project(v: V3, yaw: number, scale: number, cx: number, cy: number): [number, number, number] {
  const [x, y, z] = v;
  const cosY = Math.cos(yaw);
  const sinY = Math.sin(yaw);
  const x1 = x * cosY + z * sinY;
  const z1 = -x * sinY + z * cosY;
  const cosP = Math.cos(PITCH);
  const sinP = Math.sin(PITCH);
  const y2 = y * cosP - z1 * sinP;
  const z2 = y * sinP + z1 * cosP;
  const depth = CAM_DIST - z2;
  const f = (FOCAL * scale) / depth;
  return [cx + x1 * f, cy - y2 * f, depth];
}

function levelPoints(s: number, phase: number, ea: number, radius: number): V3[] {
  // world: x east, y up (the ln p axis), z south; the triad lies in xz
  const height = 0.28 + s * 2.5;
  const breathe = 1 + Math.max(-0.92, Math.min(0.92, ea)) * Math.cos(phase * (1 + s * 0.06));
  const r = radius * Math.max(0.12, breathe);
  const cx = Math.sin(s * 1.1) * 0.16;
  const cz = Math.cos(s * 0.7) * 0.1;
  const speed = 1 / (1 + s * 1.7); // top spins faster (the twist picture)
  const rot = phase * 0.55 * speed + s * 0.22;
  const out: V3[] = [];
  for (let k = 0; k < 3; k++) {
    const ang = rot - Math.PI / 2 + (k * 2 * Math.PI) / 3;
    out.push([cx + r * Math.cos(ang), height, cz + r * Math.sin(ang)]);
  }
  return out;
}

function kTint(k: number, theme: ThemeName): string {
  const p = paletteOf(theme);
  const low = theme === "paper" ? "#4a6572" : DESIGN_TOKENS.stack.kTintLow;
  const high = theme === "paper" ? "#8a5a1e" : DESIGN_TOKENS.stack.kTintHigh;
  void p;
  const t = Math.min(1, Math.max(0, (k - 0.7) / 0.9));
  return mixHex(low, high, t);
}

/* ------------------------------------------------------------------ */
/* The canvas renderer                                                 */
/* ------------------------------------------------------------------ */

export function TriadTower({ ea, eg = 0, psi = 0, admissible, bOn = false, eaProfile, compact = false }: Props): ReactNode {
  const ui = useUi();
  const reduce = useReducedMotion();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [webglFail, setWebglFail] = useState(false);
  const stateRef = useRef({ ea, eg, psi, admissible, bOn, eaProfile });
  stateRef.current = { ea, eg, psi, admissible, bOn, eaProfile };

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || reduce) {
      if (reduce) setWebglFail(false);
      return;
    }
    const ctx = canvas.getContext("2d");
    if (!ctx) {
      setWebglFail(true);
      return;
    }
    setWebglFail(false);

    const dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = W * dpr;
    canvas.height = H * dpr;

    const traces: Array<Array<Array<V3>>> = Array.from({ length: LEVELS }, () =>
      Array.from({ length: 3 }, (): Array<V3> => []),
    );
    let raf = 0;
    let stopped = false;
    const t0 = performance.now();
    let last = t0;
    let slowYaw = 0;

    const radiusFor = (s: number) => 1.16 - s * 0.62;

    type SceneMode = "base" | "bloom";

    const drawScene = (ctx: CanvasRenderingContext2D, phase: number, mode: SceneMode): void => {
      const p = paletteOf(ui.theme);
      const st = stateRef.current;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      const cx = W * 0.5;
      const cy = H * 0.52;
      const scale = W / 7.6;

      if (mode === "base") {
        // the well behind the tower
        const grad = ctx.createLinearGradient(0, 0, 0, H);
        grad.addColorStop(0, p.bg);
        grad.addColorStop(1, p.surface);
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, W, H);

        // the ln p axis with the pressure labels (base only)
        const axisBot = project([0, 0.16, 0], slowYaw, scale, cx, cy);
        const axisTop = project([0, 2.86, 0], slowYaw, scale, cx, cy);
        ctx.strokeStyle = p.line;
        ctx.lineWidth = 1.1;
        ctx.setLineDash([3, 6]);
        ctx.beginPath();
        ctx.moveTo(axisBot[0], axisBot[1]);
        ctx.lineTo(axisTop[0], axisTop[1]);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.font = "12px 'IBM Plex Mono', monospace";
        ctx.fillStyle = p.subtle;
        ctx.textAlign = "left";
        ctx.fillText("850 hPa", axisBot[0] + 10, axisBot[1] + 4);
        const mid5 = project([0, 1.5, 0], slowYaw, scale, cx, cy);
        ctx.fillText("500 hPa", mid5[0] + 10, mid5[1] + 4);
        ctx.fillText("250 hPa", axisTop[0] + 10, axisTop[1] + 4);
      }

      // the glass layers, painter's algorithm: bottom first
      const layers: Array<{ pts: V3[]; screen: Array<[number, number, number]>; tint: string; s: number }> = [];
      for (let i = 0; i < LEVELS; i++) {
        const s = i / (LEVELS - 1);
        const eaL = st.eaProfile ? st.eaProfile[0]! + (st.eaProfile[1]! - st.eaProfile[0]!) * s : st.ea;
        const pts = levelPoints(s, phase, Math.abs(eaL) < 1 ? eaL : 0.85, radiusFor(s));
        const screen = pts.map((v) => project(v, slowYaw, scale, cx, cy));
        const k = st.admissible ? kUnified(Math.abs(eaL) < 1 ? eaL : 0.999, st.eg, st.psi) : NaN;
        layers.push({ pts, screen, tint: Number.isFinite(k) ? kTint(k, ui.theme) : p.subtle, s });
      }
      for (const layer of layers) {
        // glass fill
        ctx.beginPath();
        layer.screen.forEach(([x, y], i) => (i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)));
        ctx.closePath();
        ctx.fillStyle = layer.tint;
        ctx.globalAlpha = GLASS * (0.75 + 0.5 * (1 - layer.s));
        ctx.fill();
        // edges (the glow carriers)
        ctx.globalAlpha = mode === "bloom" ? 0.85 : EDGE;
        ctx.strokeStyle = layer.tint;
        ctx.lineWidth = mode === "bloom" ? 2.2 : 1.4;
        ctx.stroke();
        ctx.globalAlpha = 1;
        if (mode === "base") {
          // the level's soft plinth on the axis
          const mid = project([0, 0.28 + layer.s * 2.5, 0], slowYaw, scale, cx, cy);
          ctx.strokeStyle = p.line;
          ctx.globalAlpha = 0.5;
          ctx.beginPath();
          ctx.ellipse(mid[0], mid[1], 78 * (1 - layer.s * 0.42), 20 * (1 - layer.s * 0.42), 0, 0, 2 * Math.PI);
          ctx.stroke();
          ctx.globalAlpha = 1;
        }
      }

    // vortex traces: fading tails per (level, vertex)
    for (let i = 0; i < LEVELS; i++) {
      const s = i / (LEVELS - 1);
      const eaL = st.eaProfile ? st.eaProfile[0]! + (st.eaProfile[1]! - st.eaProfile[0]!) * s : st.ea;
      const pts = levelPoints(s, phase, Math.abs(eaL) < 1 ? eaL : 0.85, radiusFor(s));
      const tint = layers[i]!.tint;
      for (let k = 0; k < 3; k++) {
        const tr = traces[i]![k]!;
        if (mode === "base") {
          tr.push(pts[k]!);
          if (tr.length > 30) tr.splice(0, tr.length - 30);
        }
        ctx.beginPath();
        tr.forEach((tv, j) => {
          const [x, y] = project(tv, slowYaw, scale, cx, cy);
          if (j === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.strokeStyle = tint;
        ctx.globalAlpha = tr.length > 1 ? TRACE_ALPHA * (mode === "bloom" ? 1.4 : 1) : 0;
        ctx.lineWidth = 1;
        ctx.stroke();
        ctx.globalAlpha = 1;
      }
    }

      // the vertices themselves: the amber voice marks the protocol
      for (const layer of layers) {
        for (const [x, y] of layer.screen) {
          ctx.beginPath();
          ctx.arc(x, y, 3.4, 0, 2 * Math.PI);
          ctx.fillStyle = st.bOn ? paletteOf(ui.theme).amber : layer.tint;
          ctx.globalAlpha = 0.95;
          ctx.fill();
          ctx.globalAlpha = 1;
        }
      }
    };

    const frame = (now: number) => {
      if (stopped) return;
      const dt = Math.min(50, now - last);
      last = now;
      slowYaw += dt * 0.00004; // the quiet camera drift
      const phase = (now - t0) / 1000;

      drawScene(ctx, phase, "base");

      // the soft bloom: the glow carriers, blurred and composited lighter
      const off = document.createElement("canvas");
      off.width = canvas.width;
      off.height = canvas.height;
      const octx = off.getContext("2d");
      if (octx) {
        drawScene(octx, phase, "bloom");
        ctx.save();
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.filter = "blur(9px)";
        ctx.globalAlpha = BLOOM;
        ctx.globalCompositeOperation = "lighter";
        ctx.drawImage(off, 0, 0);
        ctx.filter = "none";
        ctx.globalAlpha = 1;
        ctx.globalCompositeOperation = "source-over";
        ctx.restore();
      }

      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => {
      stopped = true;
      cancelAnimationFrame(raf);
    };
  }, [ui.theme, reduce]);

  if (reduce || webglFail) {
    return <TriadTowerSvg ea={ea} admissible={admissible} bOn={bOn} />;
  }

  return (
    <figure className={`card overflow-hidden ${compact ? "" : "p-3 sm:p-4"}`} data-voice={bOn ? "amber" : "slate"}>
      <div className="flex flex-wrap items-baseline justify-between gap-2 px-1 pb-2">
        <h2 className="font-display text-lg text-fg">Stack of triads</h2>
        <p className="font-mono text-xs text-subtle">
          {admissible ? (bOn ? "breathing admissible · b-protocol" : "breathing admissible") : "the law is silent"}
        </p>
      </div>
      <div className="well overflow-hidden rounded-lg">
        <canvas
          ref={canvasRef}
          className="block h-auto w-full"
          style={{ aspectRatio: `${W} / ${H}` }}
          aria-label="The stack of triads over pressure levels, glass layers tinted by the breathing correction, vortex traces and soft bloom"
          role="img"
        />
      </div>
      <figcaption className="mt-2 px-1 text-xs leading-relaxed text-muted">
        Glass layers on the ln p axis, tinted by the level&apos;s correction K; the vertices leave vortex traces;
        the soft bloom is the picture of the turnover. Height is the pressure level, the rotation rates follow the
        column twist (E02: d ln ω₀ / d ln p = {E02_TWIST.toFixed(2)})
        {bOn ? " — the amber tint marks the braked rates under the b-protocol" : ""}. The narrowing toward the top
        is the picture of the stack, not a law.
      </figcaption>
    </figure>
  );
}

/* ------------------------------------------------------------------ */
/* The SVG fallback (generation 1, kept for reduced motion)             */
/* ------------------------------------------------------------------ */

type Node = { x: number; y: number; r: number; rot: number; label: string };

function svgPoints(x: number, y: number, r: number, rot: number): string {
  const pts: string[] = [];
  for (let i = 0; i < 3; i++) {
    const ang = rot - Math.PI / 2 + (i * 2 * Math.PI) / 3;
    pts.push(`${(x + Math.cos(ang) * r).toFixed(1)},${(y + Math.sin(ang) * r).toFixed(1)}`);
  }
  return pts.join(" ");
}

function svgFrame(phase: number, ea: number): Node[] {
  const nodes: Node[] = [];
  const breathe = 1 + Math.max(-0.92, Math.min(0.92, ea)) * Math.cos(phase);
  for (let i = 0; i < LEVELS; i++) {
    const s = i / (LEVELS - 1);
    const p = Math.exp(Math.log(850) + s * (Math.log(250) - Math.log(850)));
    const speed = (p / 500) ** -2.01;
    const y = H * (0.86 - s * 0.7);
    const r = (150 - s * 88) * Math.max(0.12, breathe);
    const rot = phase * 0.42 * speed + s * 0.22;
    nodes.push({
      x: W * 0.5 + Math.sin(s * 1.1) * 22,
      y,
      r,
      rot,
      label: i === 4 ? "500" : i === LEVELS - 1 ? "250" : "",
    });
  }
  return nodes;
}

export function TriadTowerSvg({ ea, admissible, bOn = false }: { ea: number; admissible: boolean; bOn?: boolean }): ReactNode {
  const still = svgFrame(1.15, Math.abs(ea) < 1 ? ea : 0.85);
  return (
    <figure className="card overflow-hidden p-3 sm:p-4">
      <div className="flex flex-wrap items-baseline justify-between gap-2 px-1 pb-2">
        <h2 className="font-display text-lg text-fg">Stack of triads</h2>
        <p className="font-mono text-xs text-subtle">
          {admissible ? (bOn ? "breathing admissible · b-protocol" : "breathing admissible") : "the law is silent"} · static view
        </p>
      </div>
      <div className="well rounded-lg">
        <svg viewBox={`0 0 ${W} ${H}`} className="block w-full" role="img" aria-label="The stack of triads over pressure levels (static)">
          <line x1={W * 0.5} y1={H * 0.1} x2={W * 0.5} y2={H * 0.9} className="stroke-line" strokeWidth="1.2" />
          <text x={W * 0.5 + 8} y={H * 0.13} className="fill-subtle" fontSize="12">
            250 hPa
          </text>
          <text x={W * 0.5 + 8} y={H * 0.9} className="fill-subtle" fontSize="12">
            850 hPa
          </text>
          <polygon
            points={still.map((n) => `${n.x.toFixed(1)},${n.y.toFixed(1)}`).join(" ")}
            className="fill-none stroke-fg/20"
            strokeWidth="1.2"
          />
          {still.map((node, i) => (
            <polygon key={i} points={svgPoints(node.x, node.y, node.r, node.rot)} className={bOn ? "fill-amber/10 stroke-amber/70" : "fill-accent/10 stroke-accent/70"} strokeWidth="1.4" />
          ))}
          {still.map((node, i) =>
            node.label ? (
              <text key={`t${i}`} x={node.x + node.r + 8} y={node.y + 3} className="fill-subtle" fontSize="12">
                {node.label} hPa
              </text>
            ) : null,
          )}
        </svg>
      </div>
      <figcaption className="mt-2 px-1 text-xs leading-relaxed text-muted">
        Static view (reduced motion): height is the pressure level, rotation is the triad turnover. Neighbouring
        levels spin at different rates: that is the column twist (E02).
      </figcaption>
    </figure>
  );
}
