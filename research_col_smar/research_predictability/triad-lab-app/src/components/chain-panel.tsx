/**
 * The chain panel, generation 3: the main console. The master law is the
 * interface (MathML, hover-linked to the sliders); the sliders know their
 * forbidden domains (|ea| >= 1, eg > 1 are hatched before the law refuses);
 * the tower renders in real 3D with the K-tint; the honest states are chips
 * and ghosts, never blank space.
 */

import { useState, type ReactNode } from "react";
import { TriadTower } from "@/components/triad-tower.tsx";
import { MasterFormula } from "@/components/formula.tsx";
import { LabSlider } from "@/components/lab-slider.tsx";
import { StatusChip } from "@/components/state-chip.tsx";
import { useUi } from "@/components/ui-context.tsx";
import { fmt } from "@/lib/format.ts";
import { PRESETS, fitBreathing, type BreathSource, type Breathing } from "@/lib/state.ts";
import { detectFromDeclared, type DetectionResult } from "@/lib/detect.ts";
import { instantaneousW } from "@/lib/cycle.ts";
import { tComp } from "@/lib/laws.ts";
import { bDivergence, bBraking } from "@/lib/bprotocol.ts";
import type { PanelProps } from "@/components/console.ts";
import { B_DIGITS, E02_TWIST } from "@/lib/constants.ts";

const SOURCES: Array<[BreathSource, string]> = [
  ["declared", "declared"],
  ["gauge", "gauge H1"],
  ["measured", "measured (fit)"],
  ["none", "snapshot only"],
];

export function ChainPanel({ state, setParams }: PanelProps): ReactNode {
  const ui = useUi();
  const { chain, breathing, interval, range, moments, quadrature, source, bOn } = state;
  const [found, setFound] = useState<DetectionResult | null>(null);
  const [fitNote, setFitNote] = useState<string | null>(null);
  const residual = chain.K !== null && quadrature ? Math.abs(chain.K - quadrature.mean) : null;
  const shownEa = source === "gauge" ? breathing.ea : state.ea;
  const gaugeInadmissible = source === "gauge" && !Number.isFinite(breathing.ea);
  const admissible = chain.status === "OK";

  function applyPreset(id: string) {
    const preset = PRESETS.find((p) => p.id === id);
    if (!preset) return;
    setParams({ ea: preset.ea, eg: preset.eg, psi: preset.psi, source: "declared" });
    setFitNote(null);
  }

  function shoot() {
    const a = state.a;
    const R = a / Math.sqrt(3);
    const xy: Array<[number, number]> = [0, 1, 2].map((k) => {
      const ang = -Math.PI / 2 + (k * 2 * Math.PI) / 3;
      return [80 + R * Math.cos(ang) * 20, 80 + R * Math.sin(ang) * 20] as [number, number];
    });
    setFound(detectFromDeclared(xy, [state.gamma / 3, state.gamma / 3, state.gamma / 3]).result);
    setParams({ source: "none" });
    setFitNote(
      "The snapshot returned a triad. A single frame carries no breathing — the cycle law does not switch on here.",
    );
  }

  function fitSeries() {
    const period = 12;
    const times = Array.from({ length: 16 }, (_, i) => (i * period) / 16);
    const sides = times.map((t) => state.a * (1 + state.ea * Math.cos((2 * Math.PI * t) / period)));
    const gammas = times.map((t) => state.gamma * (1 + state.eg * Math.cos((2 * Math.PI * t) / period - state.psi)));
    const fit = fitBreathing(times, sides, gammas, period);
    setParams({ ea: fit.ea, eg: fit.eg, psi: fit.psi, source: "measured" });
    setFitNote(
      "SYNTHETIC. The series is built from the current declaration; the fit only checks the wiring. This is not data skill.",
    );
  }

  return (
    <div className="grid items-start gap-4 xl:grid-cols-[minmax(0,1.05fr)_minmax(0,0.95fr)]">
      <TriadTower ea={shownEa} eg={breathing.eg} psi={breathing.psi} admissible={admissible} bOn={bOn} />

      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="min-w-0 flex-1">
            <p className="font-mono text-xs text-subtle">main law · hover the terms</p>
            <div className="mt-2">
              <MasterFormula values={{ ea: shownEa, eg: breathing.eg, psi: breathing.psi, K: chain.K }} />
            </div>
          </div>
          <StatusChip status={chain.status} reason={chain.status === "OK" ? undefined : "the law refuses"} theme={ui.theme} />
        </div>
        <p className="mt-3 text-sm leading-relaxed text-muted">
          Lemma D plus circulation breathing — the same for any number of vortices in a regular polygon (U10).
          Residual against the phase average: {residual === null ? "—" : `${residual.toExponential(1)}`}. Regime:{" "}
          <span className="font-mono text-fg">{chain.regime}</span>.
        </p>
        <p className="mt-3 text-sm text-fg">
          {chain.status === "OK" && <>The chain is closed: w₀ · K · (1+J){bOn ? " · cos θ_b." : "."}</>}
          {chain.status === "NO_BREATHING" && chain.reason}
          {chain.status === "INADMISSIBLE" && chain.reason}
          {range?.status === "ILL_POSED" ? ` ${range.reason}` : ""}
        </p>

        <div className="mt-4 flex flex-wrap gap-2">
          {PRESETS.map((preset) => (
            <button
              key={preset.id}
              type="button"
              onClick={() => applyPreset(preset.id)}
              className="rounded-md bg-surface-2 px-3 py-2 text-sm text-fg transition-colors hover:bg-line-strong hover:text-fg"
            >
              {preset.name}
            </button>
          ))}
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          {SOURCES.map(([id, label]) => (
            <button
              key={id}
              type="button"
              onClick={() => setParams({ source: id })}
              className={`rounded-md px-3 py-2 text-sm transition-colors ${
                source === id ? "bg-accent text-accent-ink glow-slate" : "bg-surface-2 text-fg hover:bg-line-strong"
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        <div className={`mt-4 flex items-center justify-between gap-3 rounded-lg bg-surface-2 px-3 py-3 ${bOn ? "glow-amber" : ""}`}>
          <div>
            <p className="text-sm text-fg">b-protocol</p>
            <p className="mt-0.5 text-xs text-muted">
              ω′ = cos θ_b · ω with cos θ_b = {B_DIGITS.cos.slice(0, 18)}… — the rotation from the Kirchhoff system.
            </p>
          </div>
          <button
            type="button"
            role="switch"
            aria-checked={bOn}
            onClick={() => setParams({ bOn: !bOn })}
            className={`relative h-7 w-12 shrink-0 rounded-full transition-all ${bOn ? "bg-amber" : "bg-line-strong"}`}
            aria-label="Toggle the b-protocol"
          >
            <span className={`absolute top-0.5 h-6 w-6 rounded-full bg-bg transition-all ${bOn ? "left-[1.375rem]" : "left-0.5"}`} />
          </button>
        </div>

        <div className="mt-5 space-y-4">
          <LabSlider
            label="side a"
            value={state.a}
            min={0.4}
            max={2.4}
            digits={3}
            defaultValue={1}
            onChange={(v) => setParams({ a: v })}
          />
          <LabSlider
            label="circulation Γ"
            value={state.gamma}
            min={0.3}
            max={3}
            digits={3}
            defaultValue={1}
            onChange={(v) => setParams({ gamma: v })}
          />
          <LabSlider
            label="size breathing ea"
            paramKey="ea"
            value={shownEa}
            min={0}
            max={1.2}
            digits={3}
            defaultValue={0.37}
            forbidden={[[1, 1.2]]}
            marks={[{ v: 1, label: "|ea| = 1 — ILL_POSED: the radius passes through zero" }]}
            disabled={source === "gauge" || source === "none"}
            onChange={(v) => setParams({ ea: v })}
            hint="a(t) = a₀(1 + ea·cos φ); push it past 1 and watch the law refuse"
          />
          <LabSlider
            label="circulation breathing eg"
            paramKey="eg"
            value={state.eg}
            min={0}
            max={1.2}
            digits={3}
            defaultValue={0.52}
            forbidden={[[1, 1.2]]}
            marks={[{ v: 1, label: "eg = 1 — Γ_tot changes sign, W unbounded" }]}
            disabled={source === "none"}
            onChange={(v) => setParams({ eg: v })}
            hint="Γ(t) = Γ₀(1 + eg·cos(φ − ψ))"
          />
          <LabSlider
            label="phase shift ψ"
            paramKey="psi"
            value={state.psi}
            min={0}
            max={Math.PI * 2}
            digits={3}
            defaultValue={0.8}
            marks={[
              { v: Math.PI / 2, label: "ψ = π/2" },
              { v: Math.PI, label: "ψ = π — the breathings oppose" },
              { v: (3 * Math.PI) / 2, label: "ψ = 3π/2" },
            ]}
            disabled={source === "none"}
            onChange={(v) => setParams({ psi: v })}
            hint="the lag of the circulation breathing behind the size breathing"
          />
          <LabSlider
            label="side noise σ/a"
            value={state.sigma}
            min={0}
            max={0.2}
            digits={3}
            defaultValue={0.05}
            onChange={(v) => setParams({ sigma: v })}
            hint="feeds the Jensen layer: E[w]/w − 1 = 3(σ/a)²"
          />
          <LabSlider
            label="declared viscosity ν"
            value={state.nu}
            min={0.005}
            max={0.08}
            digits={3}
            defaultValue={0.02}
            voice="amber"
            onChange={(v) => setParams({ nu: v })}
            hint="a DECLARED unit: the bridge to the barrier stays a hypothesis"
          />
          {source === "gauge" ? (
            <LabSlider
              label="length unit ℓ"
              value={state.ell}
              min={0.35}
              max={1.6}
              digits={3}
              defaultValue={0.8}
              onChange={(v) => setParams({ ell: v })}
              hint="C = (R/ℓ)²; the admissibility gate applies to the gauge amplitude as well"
            />
          ) : null}
        </div>
        {source === "gauge" ? (
          <p className="mt-3 text-xs leading-relaxed text-muted">
            Hypothesis G: ea = eps(C), C = (R/ℓ)², ℓ is a declared unit. The admissibility gate still applies
            {gaugeInadmissible ? " — the current ℓ is OUTSIDE the admissible domain and the chain refuses." : "."}
          </p>
        ) : null}
      </section>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4 xl:col-span-2">
        <Stat k="turnover w₀" v={fmt(chain.omega0)} hint="Γ / (2π a²) · TRX-13 E3" />
        <Stat k="correction K" v={fmt(chain.K)} hint={`source: ${chain.source}`} />
        <Stat k="Jensen J" v={fmt(chain.J)} hint="3 (σ/a)² · P7 M7" />
        <Stat k="cycle turnover w" v={fmt(chain.omegaEff)} hint={bOn ? "raw, before the protocol" : "w₀ · K · (1+J)"} />
        <Stat k="b-turnover w_b" v={fmt(chain.omegaB)} hint={bOn ? "w · cos θ_b — active" : "protocol off"} />
        <Stat k="cycle spread CV²" v={fmt(moments?.cv2 ?? null)} hint="closed form · U1" />
        <Stat
          k="exact range W"
          v={range?.status === "OK" ? `${fmt(range.min, 3)} … ${fmt(range.max, 3)}` : "unbounded"}
          hint={range?.status === "OK" ? `${range.nStations} stationary points` : "Γ_tot changes sign"}
        />
        <Stat
          k="phase interval w_eff"
          v={interval ? `${fmt(interval.min, 3)} … ${fmt(interval.max, 3)}` : "—"}
          hint={interval ? `unknown snapshot phase${interval.illConditioned ? " · ill-conditioned" : ""}` : "needs admissible breathing"}
        />
        <Stat k="residue div u′" v={fmt(bDivergence(chain.omega0))} hint="= −b · ω at the snapshot" />
        <Stat k="braking 1 − cos θ_b" v={`${(bBraking() * 100).toFixed(4)} %`} hint="the price of the protocol" />
        <Stat k="T_comp (N=3)" v={fmt(tCompSafe(breathing))} hint="polyvortex W7, D1" />
        <Stat
          k="instantaneous W(φ)"
          v={`${fmt(instantaneousW(0, breathing.ea, breathing.eg, breathing.psi), 3)} … ${fmt(
            instantaneousW(Math.PI, breathing.ea, breathing.eg, breathing.psi),
            3,
          )}`}
          hint="W(0) … W(π), the shape of the cycle"
        />
      </section>

      <section className="card p-4 sm:col-span-2 xl:col-span-2 sm:p-5">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 className="font-display text-xl text-fg">Snapshot and series</h2>
            <p className="mt-1 max-w-xl text-sm leading-relaxed text-muted">
              The detector looks for three vorticity spots (see the Detector tab for the field). A photo without
              velocity does not qualify. Only a series one cycle long can provide the breathing.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button type="button" onClick={shoot} className="rounded-md bg-accent px-3 py-2 text-sm text-accent-ink transition-transform hover:-translate-y-px">
              Take a snapshot
            </button>
            <button type="button" onClick={fitSeries} className="rounded-md bg-surface-2 px-3 py-2 text-sm text-fg">
              Fit a series
            </button>
          </div>
        </div>
        {found ? (
          <div className="mt-4 grid gap-3 sm:grid-cols-3">
            <Stat k="side from the frame" v={fmt(found.state?.a ?? null)} hint={`truth ${fmt(state.a, 3)}`} />
            <Stat k="circulation from the frame" v={fmt(found.state?.gammaTot ?? null)} hint={`truth ${fmt(state.gamma, 3)}`} />
            <Stat
              k="shape deficit"
              v={fmt(found.state?.deficit ?? null)}
              hint={found.ok ? `triad accepted · ${found.nCandidates} candidates` : found.reason}
            />
          </div>
        ) : null}
        {fitNote ? <p className="mt-4 text-sm leading-relaxed text-muted">{fitNote}</p> : null}
        <p className="mt-4 text-sm leading-relaxed text-muted">
          The column twist in the drawing is the E02 observation: d ln ω₀ / d ln p = {E02_TWIST.toFixed(3)}. That is
          not a law. The viscosity ν is declared by hand — the bridge to the barrier remains a hypothesis, and the
          b-protocol inherits that status unchanged.
        </p>
      </section>
    </div>
  );
}

function tCompSafe(br: Breathing): number | null {
  // the inverse of the gauge law: ea = 1/(e^(C/pi) - 1)  =>  C = pi ln(1 + 1/ea)
  if (!(br.ea > 0)) return null;
  try {
    return tComp(3, Math.PI * Math.log(1 + 1 / br.ea));
  } catch {
    return null;
  }
}

/** The shared statistic card (used by every panel). */
export function Stat({ k, v, hint }: { k: string; v: string; hint: string }): ReactNode {
  return (
    <div className="card lift px-3 py-3">
      <p className="text-xs text-subtle">{k}</p>
      <p className="mt-1 font-mono text-lg tnum text-fg">{v}</p>
      <p className="mt-1 text-xs text-muted">{hint}</p>
    </div>
  );
}
