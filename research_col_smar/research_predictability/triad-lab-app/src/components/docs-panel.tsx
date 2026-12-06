/**
 * The docs panel, generation 3: the closed-form reference of every law the
 * console computes, with its source register entry and its verification
 * band; the honesty rules as drawn states; the pinned digits of the
 * b-correction. The UI is a projection, not an authority.
 */

import { B_DIGITS } from "@/lib/constants.ts";
import { useUi } from "@/components/ui-context.tsx";
import type { ChainStatusLike } from "@/components/state-chip.tsx";
import { StatusChip } from "@/components/state-chip.tsx";
import type { ReactNode } from "react";

const LAWS: Array<{ id: string; name: string; formula: string; source: string; check: string }> = [
  { id: "E3", name: "Lagrange turnover", formula: "ω₀ = Γ_tot / (2π a²)", source: "TRX-13 E3 — exact for any Γᵢ(t)", check: "anchor 0.222817 (band 5e-7)" },
  { id: "—", name: "N-gon turnover", formula: "ω_N = Γ (N−1) / (4π R²)", source: "polyvortex — the R⁻² structure behind U10", check: "1/(2π) at N=3; agreement 1e-14" },
  { id: "H1", name: "Gauge amplitude", formula: "ε(C) = 1/(e^(C/π) − 1)", source: "polyvortex H1 (calibration law)", check: "threshold C* = π ln 2" },
  { id: "H1", name: "Gauge frequency", formula: "ω = (2π/T) e^(C/π)", source: "polyvortex H1", check: "cross-checked in the archive bridge" },
  { id: "B", name: "Admissibility", formula: "|ε| < 1 ⇔ C > π ln 2; else REFUSE", source: "polyvortex theorem B", check: "0 violations / 200 points" },
  { id: "D", name: "Lemma D (pulsation)", formula: "K_D = (1 − ea²)^(−3/2)", source: "polyvortex lemma D", check: "≤ 1e-12 vs phase quadrature" },
  { id: "U-K", name: "Unified correction", formula: "K = (1 − ea²)^(−3/2)(1 − eg·ea·cos ψ)", source: "the program's own (kinematic)", check: "≤ 1e-12 vs quadrature, 100 points" },
  { id: "U10", name: "N-independence", formula: "K_N = K, all N", source: "U10 — generalization of lemma D", check: "≤ 1e-12 for N = 2..12" },
  { id: "D1", name: "Computational time", formula: "T_comp = 2π e^(C/π) 4π C (1−ε²)^(3/2) / (Γ(N−1))", source: "polyvortex W7 (D1)", check: "refuses outside the domain" },
  { id: "M7", name: "Jensen layer", formula: "E[ω]/ω − 1 = 3(σ_a/a)²; series (2k−1)!!", source: "P7 M7", check: "FD ≤ 1e-4; MC ratio band; scale 4.162…" },
  { id: "U1", name: "Cycle moments", formula: "⟨W⟩ = K; ⟨W²⟩, CV² closed via J₀..J₃", source: "U1/L21 (the unified theory)", check: "≤ 1e-12 vs quadrature, 48 points" },
  { id: "U2", name: "Exact cycle range", formula: "roots of eg·sin(φ−ψ)D = 2·ea·sin φ·(1+eg cos(φ−ψ))", source: "U2/L22", check: "≤ 1e-9 vs 2^18 grid; closed slice ((1+ea)/(1−ea))²" },
  { id: "U9", name: "Popoviciu", formula: "σ ≤ (max − min)/2", source: "a theorem, checked on the cycle", check: "0 violations, margin ≥ 1.32" },
  { id: "U4", name: "Triad → barrier", formula: "ε = ω³/(C_K^(3/2) k_a²); k* = ω^(3/4) ν^(−3/4) k_a^(−1/2)", source: "U4/L24 (C_K cancels; ν declared)", check: "≤ 1e-12 closure, cancellation, scale 2^(3/4)" },
  { id: "U5", name: "Horizon", formula: "t_h(k₀) = (3/√C_K) ε^(−1/3)(k*^(1/3) − k₀^(1/3))", source: "U5/L25, P6 (2.3)–(2.4)", check: "≤ 1e-6 vs numeric integral" },
  { id: "M2/M3", name: "Π spectrum", formula: "Π(k) = 3k^(2/3)(k*^(1/3) − k^(1/3))", source: "P7 M2/M3", check: "argmax (8/27)k*, max (4/9)k* golden section" },
  { id: "U6", name: "Value axis", formula: "V*(α) Murphy–Richardson; CRPS closed form", source: "U6/L26 (declared MERA construction)", check: "CRPS strict min at α = 1" },
  { id: "U7", name: "Phase ensemble", formula: "rank uniform by construction; χ²/k ≤ 2", source: "U7/L27", check: "χ²/k ≤ 2; phase-blind biased < 0.5" },
  { id: "U8", name: "Period recovery", formula: "R² scan over the declared grid", source: "U8/L28", check: "P within 2%; noise R² ≤ 0.25" },
  { id: "E1", name: "Kirchhoff dynamics", formula: "ż_k = (i/2π) Σ_{j≠k} Γ_j (z_k−z_j)/|z_k−z_j|²", source: "TRX-13 E1 (RK4)", check: "rotation ≤ 1e-7; side ≤ 1e-7; H conserved" },
  { id: "b", name: "b-correction", formula: "b = 1/(4π + 2√3); θ_b = arcsin b; ω′ = cos θ_b·ω", source: "the parent repository (papers/correction-b)", check: "B1–B5: closed form, rotation, identities, chain, barrier" },
  { id: "b", name: "Protocol propagation", formula: "ε_b = ε cos³θ_b; k*_b = k* cos^(3/4)θ_b; t_h recomputed", source: "the b-protocol, downstream rates", check: "≤ 1e-12 scale laws; cancellation survives" },
];

const HONESTY: Array<{ status: ChainStatusLike; rule: string; body: string }> = [
  {
    status: "NO_BREATHING",
    rule: "A single frame carries no breathing.",
    body: "ea, eg, ψ are properties of the cycle, not of the instant. The chain refuses to invent them (NO_BREATHING) and the honest answer for an unknown phase is the interval, not the number.",
  },
  {
    status: "INADMISSIBLE",
    rule: "Outside the admissible domain the laws refuse.",
    body: "|ea| ≥ 1 means the radius passes through zero; the correction is not defined and nothing is extrapolated (INADMISSIBLE). The slider shows the forbidden zone before you enter it.",
  },
  {
    status: "INFO",
    rule: "Declared units stay declared.",
    body: "ℓ in the gauge law and ν_eff in the bridge are hypotheses, marked as such; the algebra around them is exact, the physical identification is provisional.",
  },
  {
    status: "SKIP",
    rule: "A gate that cannot be computed does not pretend.",
    body: "The empirical gates E01–E06 need real archives; in the browser they skip with the reason printed. Faking them is forbidden.",
  },
  {
    status: "INFO",
    rule: "Synthetic is marked synthetic.",
    body: "The series fit and the ensemble harnesses are wiring checks, not data skill.",
  },
];

export function DocsPanel(): ReactNode {
  const ui = useUi();
  return (
    <div className="space-y-4 rise">
      <section className="card p-4 sm:p-5">
        <h2 className="font-display text-xl text-fg">The law register</h2>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted">
          Every number in the console is a closed form recomputed from its own symbols; nothing is read from a file
          and no decimal is hardcoded where a formula can stand. The source column names the register entry the law
          comes from; the check column names the band it is verified against — in the battery on the Gates tab and in
          the node:test suite.
        </p>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full min-w-[820px] text-sm">
            <thead>
              <tr className="text-left text-xs text-subtle">
                <th className="py-2 pr-3">register</th>
                <th className="py-2 pr-3">law</th>
                <th className="py-2 pr-3">closed form</th>
                <th className="py-2 pr-3">source</th>
                <th className="py-2 pr-3">verification</th>
              </tr>
            </thead>
            <tbody>
              {LAWS.map((l) => (
                <tr key={`${l.id}-${l.name}`} className="border-t border-line/60 align-top">
                  <td className="py-2 pr-3 font-mono text-xs text-subtle">{l.id}</td>
                  <td className="py-2 pr-3 text-fg">{l.name}</td>
                  <td className="py-2 pr-3 font-mono text-xs text-fg">{l.formula}</td>
                  <td className="py-2 pr-3 text-xs text-muted">{l.source}</td>
                  <td className="py-2 pr-3 text-xs text-muted">{l.check}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="card p-4 sm:p-5">
        <h2 className="font-display text-xl text-fg">The honesty rules</h2>
        <ul className="mt-3 grid gap-3 sm:grid-cols-2">
          {HONESTY.map((h) => (
            <li key={h.rule} className="well flex items-start gap-3 p-3">
              <StatusChip status={h.status} theme={ui.theme} compact />
              <span className="min-w-0 text-sm leading-relaxed text-muted">
                <span className="text-fg">{h.rule}</span> {h.body}
              </span>
            </li>
          ))}
        </ul>
      </section>

      <section className="card p-4 sm:p-5">
        <h2 className="font-display text-xl text-fg">The b-correction, pinned digits</h2>
        <div className="mt-3 overflow-x-auto">
          <table className="w-full min-w-[560px] text-sm">
            <tbody className="font-mono">
              {[
                ["b = 1/(4π + 2√3)", B_DIGITS.b],
                ["θ_b = arcsin(b), rad", B_DIGITS.thetaRad],
                ["θ_b, degrees", B_DIGITS.thetaDeg],
                ["cos θ_b = √(1 − b²)", B_DIGITS.cos],
                ["turnover braking 1 − cos θ_b", B_DIGITS.braking],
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
          The float64 constants of the console agree with these digits to the 17th significant place (gate B1); the
          trailing digits are quoted from the parent program's high-precision run.
        </p>
      </section>
    </div>
  );
}
