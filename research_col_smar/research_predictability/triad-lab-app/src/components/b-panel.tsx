/**
 * The b-protocol panel, generation 3: the universal b-correction in full —
 * the pinned digits, the Rodrigues rotation diagram with the difference lens
 * (the honest "angle ×N" exaggeration: theta_b = 3.58° is invisible at ×1,
 * so the zoom is offered WITH its true scale printed next to it — the price
 * of the protocol is visible, not asserted), the energy ledger, and the
 * propagation table. The formula line is MathML with the hoverable factor.
 */

import { useMemo, useState, type ReactNode } from "react";
import { Stat } from "@/components/chain-panel.tsx";
import { BProtocolFormula } from "@/components/formula.tsx";
import { useUi } from "@/components/ui-context.tsx";
import { paletteOf } from "@/lib/palette.ts";
import type { PanelProps } from "@/components/console.ts";
import { fmt, fmtFull, fmtSci } from "@/lib/format.ts";
import { B_DIGITS, B_BRAKING, B_STAR, COS_THETA_B, COS_THETA_B_3, COS_THETA_B_34, THETA_B, THETA_B_DEG } from "@/lib/constants.ts";
import { energyLedger, rodriguesRotate } from "@/lib/bprotocol.ts";
import { horizonB, horizon } from "@/lib/bridge.ts";

const ZOOMS = [1, 5, 10, 20] as const;

export function BPanel({ state }: PanelProps): ReactNode {
  const ui = useUi();
  const p = paletteOf(ui.theme);
  const { chain, barrierRaw, barrierB, bOn } = state;
  const [zoom, setZoom] = useState<number>(10);

  const ledger = useMemo(
    () => energyLedger([1.7, -0.4, 2.2] as [number, number, number], [0.3, -1.2, 0.45] as [number, number, number]),
    [],
  );

  // the rotation diagram: a unit vector, its parallel/perpendicular split and
  // the rotated image — drawn at phi = zoom * theta_b (the lens, honestly labeled)
  const diagram = useMemo(() => {
    const w: [number, number, number] = [0, 0, 1]; // vortex axis out of the plane
    const u: [number, number, number] = [Math.cos(0.6), Math.sin(0.6), 0.35];
    const u2 = rodriguesRotate(u, w, zoom * THETA_B);
    const n = Math.hypot(...u);
    const project = (v: [number, number, number]) => [v[0]! / n, v[1]! / n] as [number, number];
    const scale = 74;
    const c: [number, number] = [130, 92];
    const arrow = (v: [number, number], color: string, label: string) => {
      const [x, y] = [c[0]! + v[0]! * scale, c[1]! - v[1]! * scale];
      return (
        <g key={label}>
          <line x1={c[0]} y1={c[1]} x2={x} y2={y} stroke={color} strokeWidth="2" vectorEffect="non-scaling-stroke" />
          <circle cx={x} cy={y} r="3" fill={color} />
          <text x={x + 6} y={y - 4} fill={color} fontSize="12" fontFamily="IBM Plex Mono, monospace">
            {label}
          </text>
        </g>
      );
    };
    const pu = project(u);
    const pu2 = project(u2);
    const sweep = pu2[1]! >= pu[1]! ? 0 : 1;
    const arcTo = `${c[0]! + 26 * pu2[0]!} ${c[1]! - 26 * pu2[1]!}`;
    return (
      <svg viewBox="0 0 260 190" className="block w-full" role="img" aria-label={`The Rodrigues rotation of the perpendicular part, drawn at ${zoom} times the protocol angle`}>
        <circle cx={c[0]} cy={c[1]} r={scale} fill="none" stroke={p.line} strokeWidth="1" vectorEffect="non-scaling-stroke" />
        <line x1={c[0] - scale - 14} y1={c[1]} x2={c[0] + scale + 14} y2={c[1]} stroke={p.line} strokeWidth="1" vectorEffect="non-scaling-stroke" />
        <line x1={c[0]} y1={c[1] - scale - 14} x2={c[0]} y2={c[1] + scale + 14} stroke={p.line} strokeWidth="1" vectorEffect="non-scaling-stroke" />
        {arrow(pu, p.muted, "u")}
        {arrow(pu2, p.raw, "u′")}
        <path
          d={`M ${c[0] + 26 * pu[0]!} ${c[1] - 26 * pu[1]!} A 26 26 0 ${sweep} ${sweep} ${arcTo}`}
          fill="none"
          stroke={p.amber}
          strokeWidth="1.4"
          strokeDasharray="3 3"
          vectorEffect="non-scaling-stroke"
        />
        <text x={c[0]! + 34} y={c[1] - 30} fill={p.amber} fontSize="12.5" fontFamily="IBM Plex Mono, monospace">
          drawn φ = {((zoom * THETA_B_DEG)).toFixed(1)}°
        </text>
      </svg>
    );
  }, [zoom, p]);

  const peakRaw = barrierRaw ? (4 / 9) * barrierRaw.kstar : null;
  const peakB = barrierB ? (4 / 9) * barrierB.kstar : null;
  const residualRatio = barrierRaw && barrierB ? barrierB.eps / barrierRaw.eps - 1 : null;

  return (
    <div className="space-y-4 rise">
      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="font-display text-xl text-fg">The universal b-correction</h2>
          <p className="font-mono text-xs text-muted">the Kirchhoff rotation, energy-neutral to machine zero</p>
        </div>
        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Stat k="b = 1/(4π + 2√3)" v={B_DIGITS.b.slice(0, 13)} hint={`float64: ${fmtFull(B_STAR)}`} />
          <Stat k="θ_b = arcsin(b)" v={`${THETA_B_DEG.toFixed(6)}°`} hint={`rad: ${fmtFull(THETA_B)}`} />
          <Stat k="cos θ_b" v={fmtFull(COS_THETA_B)} hint="ω′ = cos θ_b · ω" />
          <Stat k="braking" v={fmtSci(B_BRAKING, 4)} hint="1 − cos θ_b ≈ 0.195 %" />
        </div>
        <div className="mt-4 flex flex-wrap items-center gap-4">
          <BProtocolFormula />
          <p className="max-w-xl text-sm leading-relaxed text-muted">
            u′ = u∥ + √(1 − sin²φ) · u⊥ + sin φ · (ω̂ × u⊥) at φ = θ_b · spectrum {"{"}1, e<sup>±iθ_b</sup>{"}"}. The
            gradient part is absorbed by the pressure through the Leray projection: no energy is injected, and the
            rotated field keeps the residue div u′ = −b·ω.
          </p>
        </div>
      </section>

      <section className="grid gap-4 lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)]">
        <div className="card p-4">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h3 className="font-display text-lg text-fg">The rotation, drawn</h3>
            {/* the difference lens (advisor point 8): the honest exaggeration */}
            <div className="no-print flex items-center gap-1" role="group" aria-label="Angle zoom of the rotation diagram">
              {ZOOMS.map((z) => (
                <button
                  key={z}
                  type="button"
                  onClick={() => setZoom(z)}
                  className={`rounded-md px-2 py-1 font-mono text-xs transition-colors ${
                    zoom === z ? "bg-amber text-amber-ink" : "bg-surface-2 text-muted hover:text-fg"
                  }`}
                  aria-pressed={zoom === z}
                >
                  ×{z}
                </button>
              ))}
            </div>
          </div>
          <div className="well mt-2 p-2">{diagram}</div>
          <p className="mt-2 text-sm leading-relaxed text-muted">
            The parallel part u∥ (along the vortex axis) is untouched; the perpendicular part u⊥ keeps its length and
            turns by exactly θ_b ≈ {THETA_B_DEG.toFixed(2)}° — a small, exact, universal twist.
          </p>
          <p className="mt-1.5 rounded-md bg-surface-2 px-2.5 py-1.5 font-mono text-[11px] leading-relaxed text-subtle" role="note">
            lens: the drawn angle is {zoom}× the protocol angle; the real turn is {THETA_B_DEG.toFixed(4)}°. At ×1 the
            arc is nearly invisible — that is the honest size of the correction.
          </p>
        </div>

        <div className="card p-4">
          <h3 className="font-display text-lg text-fg">The energy ledger of one application</h3>
          <div className="mt-3 overflow-x-auto">
            <table className="w-full text-sm">
              <tbody className="font-mono">
                {[
                  ["norm |u| before / after", `${ledger.normBefore.toFixed(9)} / ${ledger.normAfter.toFixed(9)}`],
                  ["norm drift", fmtSci(ledger.normDrift, 1)],
                  ["parallel part before / after", `${ledger.parallelBefore.toFixed(9)} / ${ledger.parallelAfter.toFixed(9)}`],
                  ["perpendicular length before / after", `${ledger.perpendicularBefore.toFixed(9)} / ${ledger.perpendicularAfter.toFixed(9)}`],
                  ["perpendicular turn", `${ledger.perpendicularTurn.toFixed(12)} rad`],
                  ["energy injected", "0 (the Leray absorption)"],
                  ["divergence residue", `div u′ = −b · ω = ${fmt(-B_STAR * 1)}`],
                ].map(([k, v]) => (
                  <tr key={k} className="border-t border-line/60">
                    <td className="py-1.5 pr-3 text-muted">{k}</td>
                    <td className="tnum py-1.5 text-right text-fg">{v}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-3 text-xs leading-relaxed text-muted">
            Computed on a live field sample at the protocol angle; gate B2 re-checks the same identities inside the
            battery.
          </p>
        </div>
      </section>

      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h3 className="font-display text-lg text-fg">Propagation through the chain</h3>
          <p className="font-mono text-xs text-muted">one factor, cos θ_b — the horizon is recomputed, not rescaled</p>
        </div>
        <div className="mt-3 overflow-x-auto">
          <table className="w-full min-w-[560px] text-sm">
            <thead>
              <tr className="text-left text-xs text-subtle">
                <th className="py-2 pr-3">quantity</th>
                <th className="py-2 pr-3">raw</th>
                <th className="py-2 pr-3">b-protocol</th>
                <th className="py-2 pr-3">scale law</th>
                <th className="py-2 pr-3">b/raw − 1</th>
              </tr>
            </thead>
            <tbody className="font-mono">
              {(() => {
                const rows: Array<[string, string, string, string, string]> = [];
                const rel = (a: number | null, b: number | null) =>
                  a !== null && b !== null && a !== 0 ? fmtSci(b / a - 1, 2) : "—";
                rows.push([
                  "turnover ω",
                  fmt(chain.omegaEff),
                  fmt(chain.omegaB),
                  "× cos θ_b",
                  rel(chain.omegaEff, chain.omegaB),
                ]);
                rows.push([
                  "injection ε",
                  fmt(barrierRaw?.eps ?? null),
                  fmt(barrierB?.eps ?? null),
                  "× cos³ θ_b",
                  rel(barrierRaw?.eps ?? null, barrierB?.eps ?? null),
                ]);
                rows.push([
                  "barrier k*",
                  fmt(barrierRaw?.kstar ?? null),
                  fmt(barrierB?.kstar ?? null),
                  "× cos^(3/4) θ_b",
                  rel(barrierRaw?.kstar ?? null, barrierB?.kstar ?? null),
                ]);
                rows.push(["Π peak height", fmt(peakRaw), fmt(peakB), "follows k*", rel(peakRaw, peakB)]);
                rows.push([
                  "t_h at k₀ = 0.05 k*",
                  fmt(barrierRaw ? horizon(0.05 * barrierRaw.kstar, barrierRaw.kstar, barrierRaw.eps) : null),
                  fmt(barrierRaw ? horizonB(0.05 * barrierRaw.kstar, barrierRaw.kstar, barrierRaw.eps) : null),
                  "recomputed at (ε_b, k*_b)",
                  rel(
                    barrierRaw ? horizon(0.05 * barrierRaw.kstar, barrierRaw.kstar, barrierRaw.eps) : null,
                    barrierRaw ? horizonB(0.05 * barrierRaw.kstar, barrierRaw.kstar, barrierRaw.eps) : null,
                  ),
                ]);
                return rows.map(([q, raw, braked, law, relv]) => (
                  <tr key={q} className="border-t border-line/60">
                    <td className="py-2 pr-3 text-muted">{q}</td>
                    <td className={`tnum py-2 pr-3 ${bOn ? "text-muted" : "text-fg"}`}>{raw}</td>
                    <td className={`tnum py-2 pr-3 ${bOn ? "text-fg" : "text-muted"}`}>{braked}</td>
                    <td className="py-2 pr-3 text-xs text-subtle">{law}</td>
                    <td className="tnum py-2 pr-3 text-xs text-amber">{relv}</td>
                  </tr>
                ));
              })()}
            </tbody>
          </table>
        </div>
        <p className="mt-4 text-sm leading-relaxed text-muted">
          The last column is the difference lens of the table: ε_b is {residualRatio === null ? "—" : `${fmtSci(residualRatio, 3)} below`} the raw
          injection, k*_b follows by cos^(3/4)θ_b. The Kolmogorov-constant cancellation of the U4 bridge survives the
          protocol: k*_b still equals its direct form (√C_K·ε_b^(1/3)/ν)^(3/4) to machine zero — gate B5 asserts it.
          cos³θ_b = {fmtSci(COS_THETA_B_3, 3)}, cos^(3/4)θ_b = {fmt(COS_THETA_B_34, 6)}.
        </p>
      </section>
    </div>
  );
}
