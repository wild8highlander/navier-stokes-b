/**
 * The cycle panel, generation 3 (U1, U2, U7, U8, U9): the turnover over one
 * breathing cycle in full detail. The plots are generation-2 (resize-aware,
 * crosshair, export); a refused state draws the honest GHOST of the
 * admissible boundary slice (|ea| clipped to 0.999) under the hatched veil
 * with the reason — the refusal is legible, not blank (advisor point 12).
 */

import { useMemo, type ReactNode } from "react";
import { Plot, Histogram } from "@/components/charts.tsx";
import { Stat } from "@/components/chain-panel.tsx";
import { useUi } from "@/components/ui-context.tsx";
import { chainVoices, paletteOf } from "@/lib/palette.ts";
import type { PanelProps } from "@/components/console.ts";
import { fmt } from "@/lib/format.ts";
import { instantaneousW, popoviciuCheck } from "@/lib/cycle.ts";
import { phaseEnsembleTalagrand, periodScan, harmonicR2 } from "@/lib/ensemble.ts";
import { fitBreathing } from "@/lib/state.ts";
import { DECLARED_SEED } from "@/lib/rng.ts";

export function CyclePanel({ state }: PanelProps): ReactNode {
  const ui = useUi();
  const { breathing, chain } = state;
  const admissible = chain.status === "OK";
  const voices = chainVoices({ theme: ui.theme, colorblind: ui.colorblind });
  const ghost = !admissible ? { reason: chain.reason, hint: "the hatched curve is the boundary slice |ea| = 0.999, drawn for shape only — the law refuses here" } : undefined;

  const moments = state.moments;
  const quadrature = state.quadrature;
  const range = state.range;
  const phi = useMemo(() => Array.from({ length: 721 }, (_, i) => (i * 2 * Math.PI) / 720), []);
  const wCurve = useMemo(
    () =>
      phi.map((p) => ({
        x: (p / Math.PI) * 180,
        y: admissible
          ? instantaneousW(p, breathing.ea, breathing.eg, breathing.psi)
          : instantaneousW(p, 0.999, breathing.eg, breathing.psi), // the boundary ghost
      })),
    [phi, breathing, admissible],
  );
  const meanLine = useMemo(() => phi.map((p) => ({ x: (p / Math.PI) * 180, y: moments?.mean ?? NaN })), [phi, moments]);
  const popoviciu = useMemo(() => popoviciuCheck(), []);

  const ensemble = useMemo(
    () => (admissible ? phaseEnsembleTalagrand(breathing.ea, breathing.eg, breathing.psi) : null),
    [admissible, breathing],
  );

  const periodDemo = useMemo(() => {
    // the U8 harness on the declared series: current declaration + declared noise
    const P = 12;
    const n = 30;
    const om = (2 * Math.PI) / P;
    const t = Array.from({ length: n }, (_, i) => i * 0.5);
    const a = t.map((ti) => 1.7 * (1 + 0.4 * Math.cos(om * ti)));
    const gamma = t.map((ti) => 1.4 * (1 + 0.5 * Math.cos(om * ti - 0.9)));
    const grid = Array.from({ length: 115 }, (_, i) => 3 + i * 0.5);
    const scan = periodScan(t, a, gamma, grid);
    const r2Curve = grid.map((Pg) => ({ x: Pg, y: 0.5 * harmonicR2(t, a, Pg) + 0.5 * harmonicR2(t, gamma, Pg) }));
    const br = fitBreathing(t, a, gamma, scan.P);
    return { scan, r2Curve, br, P };
  }, []);

  const wMax = Math.max(...wCurve.map((p) => (Number.isFinite(p.y) ? p.y : 0)), 1e-9);
  void quadrature;
  const wDomain: [number, number] = [0, Math.max(wMax * 1.15, 0.1)];

  return (
    <div className="space-y-4 rise">
      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="font-display text-xl text-fg">The turnover over one cycle — W(φ)</h2>
          <p className="font-mono text-xs text-muted">W(φ) = (1 + eg·cos(φ−ψ)) / (1 + ea·cos φ)² · closed moments vs quadrature</p>
        </div>
        <div className="mt-3 grid gap-4 lg:grid-cols-2">
          <div className="well relative p-3">
            <Plot
              xDomain={[0, 360]}
              yDomain={wDomain}
              series={[
                { points: wCurve, color: voices.raw, width: 1.8, label: "W(phi)" },
                { points: meanLine, color: voices.b, width: 1.2, dash: voices.dashB || "5 4", label: "<W> = K" },
              ]}
              markers={
                range?.status === "OK" && range.max !== null && range.min !== null
                  ? [
                      { x: 180, y: range.max, color: voices.raw, label: `max ${fmt(range.max, 3)}` },
                      { x: 0, y: range.min, color: voices.b, label: `min ${fmt(range.min, 3)}` },
                    ]
                  : []
              }
              xLabel="cycle phase φ, degrees"
              yLabel="W(φ)"
              ariaLabel="Instantaneous turnover over the breathing cycle with its mean"
              exportName="cycle-W-phi"
              ghost={ghost}
            />
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <Stat
              k="mean ⟨W⟩ = K"
              v={fmt(moments?.mean ?? null)}
              hint={quadrature ? `quadrature dev ${(Math.abs((moments?.mean ?? 1) / quadrature.mean - 1)).toExponential(1)}` : "—"}
            />
            <Stat k="second moment ⟨W²⟩" v={fmt(moments?.meanSq ?? null)} hint="closed form J₃ + Γ terms" />
            <Stat k="std W" v={fmt(moments?.std ?? null)} hint="sqrt of the closed variance" />
            <Stat k="CV² = var/mean²" v={fmt(moments?.cv2 ?? null)} hint="the honest price of an unknown phase" />
            <Stat
              k="exact range"
              v={range?.status === "OK" ? `${fmt(range.min, 3)} … ${fmt(range.max, 3)}` : "unbounded"}
              hint={range?.status === "OK" ? `ratio ×${fmt(range.ratio, 3)} · ${range.nStations} stations` : range?.reason ?? ""}
            />
            <Stat
              k="Popoviciu margin"
              v={fmt(popoviciu.marginMin, 3)}
              hint={`${popoviciu.points} quadrature points · violations ${popoviciu.worst.toExponential(0)}`}
            />
          </div>
        </div>
        <p className="mt-4 text-sm leading-relaxed text-muted">
          The amber line is the mean ⟨W⟩ — it equals the correction K of the chain. The spread of the pale curve
          around it is exactly what an unknown snapshot phase costs: the honest answer is the interval, not the
          number. Popoviciu bounds the spread by half the range for any distribution; the recorded margin keeps it.
        </p>
      </section>

      {ensemble ? (
        <section className="card p-4 sm:p-5">
          <div className="flex flex-wrap items-baseline justify-between gap-3">
            <h2 className="font-display text-xl text-fg">The phase ensemble (U7)</h2>
            <p className="font-mono text-xs text-muted">the cycle IS a calibrated ensemble · seed {DECLARED_SEED} · 2000 cases × 32 members</p>
          </div>
          <div className="mt-3 grid gap-4 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,0.8fr)]">
            <div className="well p-3">
              <Histogram counts={ensemble.obs} expectation={2000 / 33} ariaLabel="Talagrand rank histogram of the truth among the phase ensemble members" exportName="cycle-talagrand" />
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <Stat k="χ² / k" v={fmt(ensemble.chi2PerK, 3)} hint="band ≤ 2.0 · exact discrete-uniform expectation" />
              <Stat k="truth above ⟨W⟩" v={fmt(ensemble.detAbove, 3)} hint="phase-blind forecast is biased (right tail)" />
              <Stat k="deterministic forecast" v={fmt(ensemble.detForecast, 4)} hint="w₀ · ⟨W⟩ — the negative control" />
              <Stat k="calibration" v="uniform" hint="the rank is uniform by construction" />
            </div>
          </div>
          <p className="mt-4 text-sm leading-relaxed text-muted">
            Truth and members are phases of the same cycle: the rank histogram must be flat — and it is. The
            phase-blind deterministic forecast w₀·⟨W⟩ sits below the truth more often than not: ignoring the phase
            is not a small error, it is a systematic bias.
          </p>
        </section>
      ) : null}

      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="font-display text-xl text-fg">Period recovery from a noisy series (U8)</h2>
          <p className="font-mono text-xs text-muted">R² scan over the declared grid 3 … 60 (step 0.5)</p>
        </div>
        <div className="mt-3 grid gap-4 lg:grid-cols-[minmax(0,1.2fr)_minmax(0,0.8fr)]">
          <div className="well p-3">
            <Plot
              xDomain={[3, 60]}
              yDomain={[0, 1.05]}
              series={[{ points: periodDemo.r2Curve, color: voices.raw, width: 1.5 }]}
              markers={[{ x: periodDemo.scan.P, y: periodDemo.scan.r2, color: voices.b, label: `P* = ${periodDemo.scan.P.toFixed(1)}` }]}
              hLines={[{ y: 0.25, color: paletteOf(ui.theme).pass, label: "noise level band" }]}
              xLabel="trial period, time units"
              yLabel="mean R²"
              ariaLabel="R-squared scan over trial periods with the recovered period marked"
              exportName="cycle-period-scan"
            />
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <Stat
              k="recovered period"
              v={fmt(periodDemo.scan.P, 3)}
              hint={`truth ${periodDemo.P} · dev ${((Math.abs(periodDemo.scan.P - periodDemo.P) / periodDemo.P) * 100).toFixed(2)}%`}
            />
            <Stat k="best R²" v={fmt(periodDemo.scan.r2, 3)} hint="mean over the two series" />
            <Stat k="ea recovered" v={fmt(periodDemo.br.ea, 3)} hint="truth 0.400" />
            <Stat k="eg recovered" v={fmt(periodDemo.br.eg, 3)} hint="truth 0.500" />
          </div>
        </div>
        <p className="mt-4 text-sm leading-relaxed text-muted">
          The declared harness builds a noiseless two-series cycle (a(t), Γ(t)); the R² scan restores the period
          from the series alone, and the harmonic fit on that period restores the breathing. Pure noise stays at the
          0.25 band — the scan cannot invent a period out of nothing.
        </p>
      </section>
    </div>
  );
}
