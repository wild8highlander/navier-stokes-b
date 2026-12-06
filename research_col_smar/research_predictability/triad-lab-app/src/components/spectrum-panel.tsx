/**
 * The spectrum panel, generation 3: the predictability spectrum Pi(k) and
 * the horizon t_h(k) under both protocols, with the barrier table, the log-x
 * toggle, the export menu — and the DIFFERENCE LENS (advisor point 8): the
 * b-protocol shifts k* by only ~0.146%, so raw and b nearly coincide; a
 * residual panel (b/raw − 1, auto-scaled) makes the invisible shift visible,
 * with the plunge to −100% where the braked barrier cuts the spectrum first.
 */

import { useMemo, useState, type ReactNode } from "react";
import { Plot } from "@/components/charts.tsx";
import { Stat } from "@/components/chain-panel.tsx";
import { StatusChip } from "@/components/state-chip.tsx";
import { useUi } from "@/components/ui-context.tsx";
import { chainVoices, paletteOf } from "@/lib/palette.ts";
import type { PanelProps } from "@/components/console.ts";
import { fmt, fmtSci } from "@/lib/format.ts";
import { horizon, horizonB, horizonNumeric, piHorizonChain, piPeak } from "@/lib/bridge.ts";
import { piSpectrum } from "@/lib/laws.ts";

export function SpectrumPanel({ state }: PanelProps): ReactNode {
  const ui = useUi();
  const voices = chainVoices({ theme: ui.theme, colorblind: ui.colorblind });
  const { barrierRaw, barrierB, bOn, chain } = state;
  const [logX, setLogX] = useState(false);

  const data = useMemo(() => {
    if (!barrierRaw || !barrierB) return null;
    const curves = (barrier: typeof barrierRaw, n: number) => {
      const pi: Array<{ x: number; y: number }> = [];
      const th: Array<{ x: number; y: number }> = [];
      const ks = Array.from({ length: n }, (_, i) => barrier.kstar * (0.03 + (0.94 * i) / (n - 1)));
      const chainV = piHorizonChain(ks, barrier.kstar, barrier.eps);
      for (let i = 0; i < n; i++) {
        const k = ks[i]!;
        pi.push({ x: k, y: Math.max(0, piSpectrum(k, barrier.kstar)) });
        th.push({ x: k, y: chainV.tH[i]! });
      }
      return { pi, th };
    };
    // the residual lens: both spectra on a COMMON grid, (b/raw − 1)
    const n = 260;
    const kMax = barrierRaw.kstar * 0.999;
    const residual: Array<{ x: number; y: number }> = [];
    for (let i = 0; i < n; i++) {
      const k = barrierRaw.kstar * 0.03 + ((kMax - barrierRaw.kstar * 0.03) * i) / (n - 1);
      const rawV = Math.max(0, piSpectrum(k, barrierRaw.kstar));
      const bV = Math.max(0, piSpectrum(k, barrierB.kstar));
      residual.push({ x: k, y: rawV > 0 ? bV / rawV - 1 : 0 });
    }
    return { raw: curves(barrierRaw, 160), b: curves(barrierB, 160), residual };
  }, [barrierRaw, barrierB]);

  if (!barrierRaw || !barrierB || !data) {
    return (
      <section className="card p-5 rise">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="font-display text-xl text-fg">Spectrum Π(k) and the horizon t_h(k)</h2>
          <StatusChip status={chain.status} reason="the chain does not close" theme={ui.theme} />
        </div>
        <p className="mt-3 max-w-2xl text-sm leading-relaxed text-muted">
          The chain must close (an admissible breathing, a positive turnover) before the bridge to the barrier can be
          built. Adjust the breathing on the Chain tab — or push ea past 1 there to watch the refusal propagate here
          as a ghost, not a blank.
        </p>
      </section>
    );
  }

  const peakRaw = piPeak(barrierRaw.kstar);
  const peakB = piPeak(barrierB.kstar);
  const active = bOn ? peakB : peakRaw;
  const piMax = Math.max(peakRaw.pi, peakB.pi);
  const thMax = Math.max(...data.raw.th.map((p) => p.y), ...data.b.th.map((p) => p.y));
  const numeric = horizonNumeric(0.05 * barrierB.kstar, barrierB.kstar, barrierB.eps);
  const closedAt005 = horizon(0.05 * barrierB.kstar, barrierB.kstar, barrierB.eps);
  const quadDev = Math.abs(closedAt005 / numeric - 1);

  const xTop = Math.max(barrierRaw.kstar, barrierB.kstar) * 1.02;
  const xDom: [number, number] = logX ? [barrierRaw.kstar * 0.03, xTop] : [0, xTop];

  // auto-scale of the residual lens (its own axis, honest ticks)
  const resVals = data.residual.map((q) => q.y);
  const resMin = Math.min(...resVals, -0.001);
  const resMax = Math.max(...resVals, 0.001);
  const resDomain: [number, number] = [resMin * 1.12, resMax * 1.12 + 0.004];

  return (
    <div className="space-y-4 rise">
      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="font-display text-xl text-fg">Spectrum Π(k)</h2>
          <div className="flex flex-wrap items-center gap-3">
            <div className="no-print flex items-center gap-1" role="group" aria-label="Horizontal axis scale">
              {(["linear", "log"] as const).map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => setLogX(m === "log")}
                  className={`rounded-md px-2 py-1 font-mono text-xs transition-colors ${
                    (m === "log") === logX ? "bg-accent text-accent-ink" : "bg-surface-2 text-muted hover:text-fg"
                  }`}
                  aria-pressed={(m === "log") === logX}
                >
                  {m === "log" ? "log k" : "linear k"}
                </button>
              ))}
            </div>
            <p className="font-mono text-xs text-muted">
              Π(k) = 3k^(2/3)(k*^(1/3) − k^(1/3)) · peak ({fmt(active.k, 3)}, {fmt(active.pi, 3)})
            </p>
          </div>
        </div>
        <div className="well mt-3 p-3">
          <Plot
            xDomain={xDom}
            yDomain={[0, piMax * 1.12]}
            xScale={logX ? "log" : "linear"}
            series={[
              { points: data.raw.pi, color: voices.raw, width: bOn ? 1.3 : 1.9, opacity: bOn ? 0.6 : 1, dash: voices.dashRaw || undefined, label: "raw" },
              { points: data.b.pi, color: voices.b, width: bOn ? 1.9 : 1.3, opacity: bOn ? 1 : 0.6, dash: bOn ? voices.dashB || undefined : undefined, label: "b-protocol" },
            ]}
            markers={[
              { x: peakRaw.k, y: peakRaw.pi, color: voices.raw, label: `raw (${fmt(peakRaw.k, 3)}, ${fmt(peakRaw.pi, 3)})` },
              { x: peakB.k, y: peakB.pi, color: voices.b, label: `b (${fmt(peakB.k, 3)}, ${fmt(peakB.pi, 3)})` },
            ]}
            xLabel="k, wavenumber"
            yLabel="Π(k)"
            ariaLabel="Predictability spectrum under the raw chain and the b-protocol"
            exportName="spectrum-pi"
          />
        </div>

        {/* the difference lens: the residual panel (advisor point 8) */}
        <div className="mt-3 rounded-lg p-3" style={{ boxShadow: "inset 0 0 0 1px var(--color-line)" }}>
          <div className="flex flex-wrap items-baseline justify-between gap-2 px-1">
            <p className="font-mono text-xs text-amber">difference lens · Π_b(k)/Π_raw(k) − 1, auto-scaled</p>
            <p className="font-mono text-[11px] text-subtle">
              the shift is ~{fmtSci(Math.abs(1 - Math.pow(barrierB.kstar / barrierRaw.kstar, 1)), 3)} of k* — invisible
              on the main axes, unmistakable here
            </p>
          </div>
          <div className="px-1 pb-1 pt-1">
            <Plot
              height={150}
              xDomain={xDom}
              yDomain={resDomain}
              xScale={logX ? "log" : "linear"}
              series={[
                {
                  points: data.residual,
                  color: voices.b,
                  width: 1.6,
                  label: "b/raw − 1",
                },
              ]}
              hLines={[{ y: 0, color: paletteOf(ui.theme).lineStrong, dash: "2 4" }]}
              xLabel="k, wavenumber"
              yLabel="relative residual"
              ariaLabel="Relative residual between the braked and the raw spectra"
              exportName="spectrum-residual"
            />
          </div>
        </div>

        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Stat k="barrier k* (raw)" v={fmt(barrierRaw.kstar)} hint={`ε = ${fmtSci(barrierRaw.eps, 3)}`} />
          <Stat k="barrier k*_b" v={fmt(barrierB.kstar)} hint={`ε_b = ${fmtSci(barrierB.eps, 3)}`} />
          <Stat k="peak height (4/9)k*" v={fmt(active.pi)} hint={bOn ? "b-protocol active" : "raw chain"} />
          <Stat
            k="cancellation"
            v={fmtSci(Math.abs(barrierB.kstar - barrierB.kstarDirect) / barrierB.kstar, 1)}
            hint="k*_b vs direct form — C_K stays out"
          />
        </div>
        <p className="mt-4 text-sm leading-relaxed text-muted">
          The pale curve is the raw chain, the highlighted one carries the b-protocol: the whole spectrum shifts with
          the barrier by cos<sup>3/4</sup>θ_b, the peak height follows (4/9)k*. The residual lens below the plot makes
          the shift readable: a nearly flat band at −0.146% ending in the plunge where the braked barrier cuts the
          spectrum before the raw one. The peak position (8/27)k* is pinned by the M2/M3 laws and is verified in the
          battery with the golden section.
        </p>
      </section>

      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="font-display text-xl text-fg">The predictability horizon t_h(k)</h2>
          <p className="font-mono text-xs text-muted">t_h(k₀) = (3/√C_K) ε^(−1/3) (k*^(1/3) − k₀^(1/3)) · recomputed at (ε_b, k*_b)</p>
        </div>
        <div className="well mt-3 p-3">
          <Plot
            xDomain={logX ? [barrierRaw.kstar * 0.03, barrierB.kstar * 1.02] : [0, barrierB.kstar * 1.02]}
            yDomain={[0, thMax * 1.08]}
            xScale={logX ? "log" : "linear"}
            series={[
              { points: data.raw.th, color: voices.raw, width: bOn ? 1.3 : 1.9, opacity: bOn ? 0.6 : 1, dash: voices.dashRaw || undefined, label: "raw" },
              { points: data.b.th, color: voices.b, width: bOn ? 1.9 : 1.3, opacity: bOn ? 1 : 0.6, dash: bOn ? voices.dashB || undefined : undefined, label: "b-protocol" },
            ]}
            xLabel="k₀, the scale of interest"
            yLabel="t_h(k₀)"
            ariaLabel="Predictability horizon against the scale of interest, raw and braked"
            exportName="spectrum-horizon"
          />
        </div>
        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Stat
            k="horizon at 0.05k*"
            v={fmt(bOn ? horizonB(0.05 * barrierB.kstar, barrierB.kstar, barrierB.eps) : horizon(0.05 * barrierRaw.kstar, barrierRaw.kstar, barrierRaw.eps))}
            hint={bOn ? "b-protocol" : "raw"}
          />
          <Stat
            k="horizon at the peak"
            v={fmt(bOn ? horizonB(peakB.k, barrierB.kstar, barrierB.eps) : horizon(peakRaw.k, barrierRaw.kstar, barrierRaw.eps))}
            hint="t_h at k₀ = (8/27)k*"
          />
          <Stat k="closed vs numeric" v={fmtSci(quadDev, 1)} hint="trapezoid (2.3), 8000 nodes" />
          <Stat k="t_h(k*)" v="0" hint="the horizon vanishes at the barrier" />
        </div>
        <p className="mt-4 text-sm leading-relaxed text-muted">
          The horizon compresses toward the small scales: the closer k₀ sits to the barrier, the shorter the
          predictable lead. The b-protocol shortens every horizon slightly — the honest price of the braking,
          recomputed at the braked pair (ε_b, k*_b) rather than rescaled by one factor.
        </p>
      </section>
    </div>
  );
}
