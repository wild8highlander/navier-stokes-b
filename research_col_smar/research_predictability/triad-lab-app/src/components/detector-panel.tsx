/**
 * The detector panel, generation 3: the synthetic vorticity field in HD
 * (devicePixelRatio, the OKLab diverging ramp, the colorbar, the streamlines
 * of the harness velocity), declared noise and seeds, the detected centers
 * with the integration disks, and the honest provenance notes (L07/L17).
 */

import { useMemo, useState, type ReactNode } from "react";
import { FieldCanvas } from "@/components/charts.tsx";
import { Stat } from "@/components/chain-panel.tsx";
import { LabSlider } from "@/components/lab-slider.tsx";
import { StatusChip } from "@/components/state-chip.tsx";
import { useUi } from "@/components/ui-context.tsx";
import { fmt } from "@/lib/format.ts";
import { addPeakNoise, detectTriad, syntheticSnapshot } from "@/lib/detect.ts";
import { TriadState } from "@/lib/state.ts";
import type { PanelProps } from "@/components/console.ts";
import { DECLARED_SEED } from "@/lib/rng.ts";

export function DetectorPanel({ state }: PanelProps): ReactNode {
  const ui = useUi();
  const [noise, setNoise] = useState(0);
  const [seedOffset, setSeedOffset] = useState(0);
  const [thresh, setThresh] = useState(0.2);

  const { snap, noisy, result, truth, vortices } = useMemo(() => {
    const a = state.a;
    const R = a / Math.sqrt(3);
    const xy: Array<[number, number]> = [0, 1, 2].map((k) => {
      const ang = -Math.PI / 2 + (k * 2 * Math.PI) / 3;
      return [80 + R * 20 * Math.cos(ang), 80 + R * 20 * Math.sin(ang)] as [number, number];
    });
    const gamma = [state.gamma / 3, state.gamma / 3, state.gamma / 3];
    const truth = new TriadState(xy, gamma);
    const snap = syntheticSnapshot(xy, gamma);
    const noisy = noise > 0 ? addPeakNoise(snap, noise, DECLARED_SEED + seedOffset) : snap;
    const result = detectTriad(noisy, { relThresh: thresh });
    const vortices = xy.map((q, k) => ({ x: q[0]!, y: q[1]!, gamma: gamma[k]! }));
    return { snap, noisy, result, truth, vortices };
  }, [state.a, state.gamma, noise, seedOffset, thresh]);

  const perm =
    result.state && result.ok
      ? [0, 1, 2].map((i) => {
          let bi = 0;
          let bd = Infinity;
          result.state!.xy.forEach((q, k) => {
            const d = Math.hypot(q[0]! - truth.xy[i]![0]!, q[1]! - truth.xy[i]![1]!);
            if (d < bd) {
              bd = d;
              bi = k;
            }
          });
          return bi;
        })
      : null;
  const gamDev = perm
    ? Math.max(...perm.map((pi, i) => Math.abs(result.state!.gamma[pi]! - truth.gamma[i]!) / Math.abs(truth.gamma[i]!)))
    : null;
  const cenDev = perm
    ? Math.max(
        ...perm.map((pi, i) =>
          Math.hypot(result.state!.xy[pi]![0]! - truth.xy[i]![0]!, result.state!.xy[pi]![1]! - truth.xy[i]![1]!),
        ),
      )
    : null;

  const peaks = result.centers?.map(([x, y]) => ({ r: y / snap.dx, c: x / snap.dx })) ?? [];
  const disks =
    result.ok && result.centers && result.rInt
      ? result.centers.map(([x, y]) => ({ r: y / snap.dx, c: x / snap.dx, radius: result.rInt! / snap.dx }))
      : [];

  return (
    <div className="space-y-4 rise">
      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="font-display text-xl text-fg">Snapshot → triad</h2>
          <p className="font-mono text-xs text-muted">smoothing σ = 2 cells · NMS · subcell refinement · disk integration</p>
        </div>
        <div className="mt-3 grid gap-4 lg:grid-cols-[minmax(0,1.05fr)_minmax(0,0.95fr)]">
          <div className="well p-3">
            <FieldCanvas
              field={noisy.zeta}
              rows={snap.rows}
              cols={snap.cols}
              peaks={peaks}
              circle={disks}
              vortices={vortices}
              showStreamlines={noise < 0.06}
              ariaLabel="Vorticity field of the harness triad with detection rings, circulation disks, color scale and streamlines"
            />
            <p className="mt-2 text-xs leading-relaxed text-muted">
              The synthetic field: three Gaussian vorticity spots with integral Γ each (the pipeline harness, not
              physics). Circles mark the circulation disks of radius r_int = 0.45·min side; the threads are
              streamlines of the ANALYTIC point-vortex velocity of the same harness — they hide under the noise
              (declared, reproducible).
            </p>
          </div>
          <div className="space-y-4">
            <LabSlider
              label="white noise, fraction of the peak"
              value={noise}
              min={0}
              max={0.1}
              digits={3}
              step={0.005}
              defaultValue={0}
              marks={[{ v: 0.02, label: "0.02 — the hard-mode noise of gate L17" }]}
              onChange={setNoise}
              hint="declared seeds; the threads vanish when the noise drowns the velocity"
            />
            <LabSlider
              label="detection threshold (rel. to peak)"
              value={thresh}
              min={0.05}
              max={0.6}
              digits={2}
              step={0.01}
              defaultValue={0.2}
              onChange={setThresh}
              hint="the NMS floor: candidates below the threshold are never proposed"
            />
            <div className="flex items-center gap-2">
              <button type="button" onClick={() => setSeedOffset((s) => s + 1)} className="rounded-md bg-surface-2 px-3 py-2 text-sm text-fg">
                Next seed ({DECLARED_SEED + seedOffset})
              </button>
              <span className="text-xs text-muted">seed declared, reproducible</span>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <Stat
                k="detection"
                v={result.ok ? "accepted" : "refused"}
                hint={result.ok ? `${result.nCandidates} candidates found` : result.reason}
              />
              <Stat k="center error" v={cenDev !== null ? `${cenDev.toFixed(3)} cells` : "—"} hint="band ≤ 0.5 cells (L07)" />
              <Stat k="circulation error" v={gamDev !== null ? fmt(gamDev, 3) : "—"} hint="band ≤ 3% clean, ≤ 6% at 2% noise" />
              <Stat k="side a from the frame" v={fmt(result.state?.a ?? null, 3)} hint={`truth ${fmt(truth.a, 3)}`} />
              <Stat k="Γ_tot from the frame" v={fmt(result.state?.gammaTot ?? null, 3)} hint={`truth ${fmt(truth.gammaTot, 3)}`} />
              <Stat k="shape deficit" v={fmt(result.state?.deficit ?? null, 3)} hint={`signs ${result.state?.signPattern ?? "—"}`} />
            </div>
            <div className="flex items-center gap-2">
              <StatusChip status={result.ok ? "OK" : "INADMISSIBLE"} reason={result.ok ? "the triad is accepted" : result.reason} theme={ui.theme} />
              <span className="text-xs text-subtle">the refusal is a state, not a blank: the field stays on screen</span>
            </div>
          </div>
        </div>
        <p className="mt-4 text-sm leading-relaxed text-muted">
          A photograph of clouds without velocity fields does not qualify: it yields neither vortex centers nor
          circulations. The hard mode of the battery (L17) pushes centers between grid nodes and floods the field
          with 2% peak noise on five declared seeds; the detector must keep the centers to half a cell and the
          circulations to 6%.
        </p>
      </section>
    </div>
  );
}
