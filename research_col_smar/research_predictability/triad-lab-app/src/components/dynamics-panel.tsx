/**
 * The dynamics panel, generation 3: the Kirchhoff point-vortex system
 * integrated by RK4 with breathing circulations Gamma_i(t) — the dynamic
 * anchor of the breathing correction (the L06 construction). New here: the
 * vortex TRAILS (fading tails of the past positions, the picture of the
 * orbits), the dot radius proportional to |Gamma|, the plot of the second
 * generation with export, and the slider that knows its domain.
 */

import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Plot } from "@/components/charts.tsx";
import { Stat } from "@/components/chain-panel.tsx";
import { LabSlider } from "@/components/lab-slider.tsx";
import { useUi } from "@/components/ui-context.tsx";
import { paletteOf } from "@/lib/palette.ts";
import { fmt, fmtSci } from "@/lib/format.ts";
import { equilateral, integrate, hamiltonian, l06Construction, orientationAngle, sideDeviation, type KirchhoffRun } from "@/lib/kirchhoff.ts";
import { kUnified, lagrangeOmega, gammaBreathing } from "@/lib/laws.ts";
import { COS_THETA_B } from "@/lib/constants.ts";
import { useReducedMotion } from "@/lib/motion.ts";

const TRAIL_LEN = 42;

export function DynamicsPanel(): ReactNode {
  const ui = useUi();
  const p = paletteOf(ui.theme);
  const reduce = useReducedMotion();
  const [eps, setEps] = useState(0.7);
  const [running, setRunning] = useState(true);
  const [step, setStep] = useState(0);
  const runRef = useRef<KirchhoffRun | null>(null);
  const rafRef = useRef(0);
  const trailRef = useRef<Array<Array<[number, number]>>>([[], [], []]);

  const analysis = useMemo(() => {
    const cyc = 4;
    const { gammaFun, period } = l06Construction(eps);
    const Tb = period;
    const run = integrate(equilateral(1.0), gammaFun, cyc * Tb, Tb / 2000);
    const ang = orientationAngle(run.Z);
    const rot = ang[ang.length - 1]! - ang[0]!;
    const pred = lagrangeOmega(1.4, 1.0) * kUnified(0.0, gammaBreathingEff(eps), gammaBreathingPsi(eps)) * cyc * Tb;
    const rotCurve = Array.from({ length: ang.length }, (_, i) => ({ x: run.t[i]!, y: ang[i]! }));
    const predCurve: Array<{ x: number; y: number }> = [
      { x: 0, y: 0 },
      { x: run.t[run.t.length - 1]!, y: pred },
    ];
    const h0 = hamiltonian(run.Z[0]!, gammaFun(0));
    const hEnd = hamiltonian(run.Z[run.Z.length - 1]!, gammaFun(run.t[run.t.length - 1]!));
    return {
      run,
      rot,
      pred,
      rel: Math.abs(rot / pred - 1),
      side: sideDeviation(run.Z),
      rotCurve,
      predCurve,
      h0,
      hEnd,
      hDrift: Math.abs(hEnd - h0) / Math.max(1, Math.abs(h0)),
      Tb,
      cyc,
      // the ea=0 slice: K is exactly 1, so the prediction is the straight line
      kSlice: kUnified(0, gammaBreathingEff(eps), gammaBreathingPsi(eps)),
    };
  }, [eps]);

  // reset the trails when the run or the amplitude changes
  useEffect(() => {
    trailRef.current = [[], [], []];
  }, [eps]);

  runRef.current = analysis.run;

  useEffect(() => {
    if (!running) return;
    if (reduce) {
      setStep(0);
      return;
    }
    const tick = () => {
      setStep((s) => (s + 1) % analysis.run.t.length);
      rafRef.current = requestAnimationFrame(tick);
    };
    rafRef.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafRef.current);
  }, [running, analysis.run.t.length, reduce]);

  const shown = Math.min(step, analysis.run.t.length - 1);
  const Z = analysis.run.Z[shown]!;
  const G = analysis.run.G[shown]!;
  const px = (x: number) => 150 + x * 90;
  const py = (y: number) => 150 - y * 90;

  // the trails: ring buffer of the past positions (in animation only)
  if (!reduce && running) {
    for (let k = 0; k < 3; k++) {
      const tr = trailRef.current[k]!;
      tr.push([Z[k]![0]!, Z[k]![1]!]);
      if (tr.length > TRAIL_LEN) tr.splice(0, tr.length - TRAIL_LEN);
    }
  }

  return (
    <div className="space-y-4 rise">
      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="font-display text-xl text-fg">Kirchhoff dynamics with breathing Γᵢ(t)</h2>
          <p className="font-mono text-xs text-muted">RK4 · dt = T_b/2000 · {analysis.cyc} cycles · the L06 construction</p>
        </div>
        <div className="mt-3 grid gap-4 lg:grid-cols-[minmax(0,0.8fr)_minmax(0,1.2fr)]">
          <div className="well p-3">
            <svg viewBox="0 0 300 300" className="block w-full" role="img" aria-label="The triad of point vortices orbiting with breathing circulations, trails behind each vortex">
              <circle cx={150} cy={150} r={90} fill="none" stroke={p.line} strokeWidth="0.8" strokeDasharray="3 5" />
              {/* the trails: fading tails of the orbits */}
              {trailRef.current.map((tr, k) =>
                tr.length > 2 ? (
                  <polyline
                    key={`tr${k}`}
                    fill="none"
                    stroke={G[k]! >= 0 ? p.raw : p.amber}
                    strokeWidth="1.1"
                    opacity="0.3"
                    strokeLinejoin="round"
                    vectorEffect="non-scaling-stroke"
                    points={tr.map(([x, y]) => `${px(x).toFixed(1)},${py(y).toFixed(1)}`).join(" ")}
                  />
                ) : null,
              )}
              <polygon
                points={[0, 1, 2].map((k) => `${px(Z[k]![0]!)},${py(Z[k]![1]!)}`).join(" ")}
                fill={`${p.raw}1a`}
                stroke={p.raw}
                strokeWidth="1.6"
              />
              {[0, 1, 2].map((k) => (
                <g key={k}>
                  {/* the radius is proportional to |Gamma| (advisor point 9) */}
                  <circle cx={px(Z[k]![0]!)} cy={py(Z[k]![1]!)} r={4 + 3.4 * Math.abs(G[k]!)} fill={G[k]! >= 0 ? p.raw : p.amber} opacity="0.92" />
                  <text x={px(Z[k]![0]!) + 11} y={py(Z[k]![1]!) - 8} fill={p.muted} fontSize="11.5" fontFamily="IBM Plex Mono, monospace">
                    Γ{k + 1} = {G[k]!.toFixed(2)}
                  </text>
                </g>
              ))}
              <text x={10} y={288} fill={p.subtle} fontSize="11" fontFamily="IBM Plex Mono, monospace">
                t = {analysis.run.t[shown]!.toFixed(2)} · radius 1 = 90 px · dot radius ∝ |Γ|
              </text>
            </svg>
            <div className="mt-2 flex items-center gap-3">
              <button type="button" onClick={() => setRunning((r) => !r)} className="rounded-md bg-surface-2 px-3 py-1.5 text-sm text-fg">
                {running ? "Pause" : "Play"}
              </button>
              <input
                type="range"
                className="lab-range flex-1"
                min={0}
                max={analysis.run.t.length - 1}
                value={shown}
                onChange={(e) => {
                  setRunning(false);
                  setStep(Number(e.target.value));
                }}
                aria-label="Time scrubber"
              />
            </div>
          </div>
          <div className="well p-3">
            <Plot
              xDomain={[0, analysis.run.t[analysis.run.t.length - 1]!]}
              yDomain={[0, Math.max(analysis.pred, analysis.rot) * 1.1]}
              series={[
                { points: analysis.rotCurve, color: p.raw, width: 1.8, label: "measured" },
                { points: analysis.predCurve, color: p.amber, width: 1.3, dash: "6 4", label: "w₀·K·T" },
              ]}
              xLabel="time, a²/Γ₁ units"
              yLabel="accumulated rotation, rad"
              ariaLabel="Accumulated rotation of the side against the straight-line prediction"
              exportName="dynamics-rotation"
            />
          </div>
        </div>
        <div className="mt-4 space-y-4">
          <LabSlider
            label="breathing amplitude of Γᵢ(t)"
            value={eps}
            min={0}
            max={0.9}
            digits={2}
            step={0.01}
            defaultValue={0.7}
            onChange={setEps}
            hint="the L06 construction: Γ₁, Γ₂ in phase, Γ₃ shifted by π/2"
          />
        </div>
        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Stat k="measured rotation" v={fmt(analysis.rot)} hint={`${analysis.cyc} cycles · unwrapped side z₂−z₁`} />
          <Stat k="predicted w₀·K·T" v={fmt(analysis.pred)} hint={`K(ea=0, eg_eff, ψ) = ${fmt(analysis.kSlice, 4)}`} />
          <Stat k="relative deviation" v={fmtSci(analysis.rel, 1)} hint="band ≤ 1e-7 (gate L06)" />
          <Stat k="side deviation" v={fmtSci(analysis.side, 1)} hint="the triad stays equilateral" />
          <Stat k="Hamiltonian drift" v={fmtSci(analysis.hDrift, 1)} hint="the integrator harness" />
          <Stat k="breathing period T_b" v={fmt(analysis.Tb, 3)} hint="76/3 time units = 20 min" />
          <Stat k="b-turnover" v={fmt(lagrangeOmega(1.4, 1.0) * COS_THETA_B)} hint="the dynamic rate under the protocol" />
          <Stat k="effective eg, ψ" v={`${gammaBreathingEff(eps).toFixed(3)}, ${gammaBreathingPsi(eps).toFixed(3)}`} hint="from the Γᵢ(t) construction" />
        </div>
        <p className="mt-4 text-sm leading-relaxed text-muted">
          The circulations breathe with amplitude ε; Γ₁, Γ₂ in phase, Γ₃ shifted by π/2. On the ea = 0 slice the
          unified correction is exactly 1, so the accumulated rotation must be the straight amber line — the
          integrated dynamics confirms it to 1e-7 relative, and the Hamiltonian conservation proves the integrator
          itself, not only the law. The trails behind the dots are the picture of the orbits; the dot radius scales
          with |Γ| so a sign change is visible before the labels are read.
        </p>
      </section>
    </div>
  );
}

function gammaBreathingEff(eps: number): number {
  // the effective (eg, psi) of the L06 construction, via the law module
  return gammaBreathing([1, 1, -0.6], eps, [0, 0, Math.PI / 2]).eg;
}

function gammaBreathingPsi(eps: number): number {
  return gammaBreathing([1, 1, -0.6], eps, [0, 0, Math.PI / 2]).psi;
}
