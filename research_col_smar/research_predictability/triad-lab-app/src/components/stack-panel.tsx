/**
 * The stack panel, generation 3: the vertical stack of triads over pressure
 * levels — the chain per level, the twist and tilt between the neighbours,
 * and the resolution-invariant slope kappa with its jump control (L10/L19).
 * New here: the ln K(p) PROFILE drawn on a log-p axis (the smoothness the
 * slope metric measures, now visible), second-generation sliders, and the
 * honest status chips in the level table.
 */

import { useMemo, useState, type ReactNode } from "react";
import { Plot } from "@/components/charts.tsx";
import { Stat } from "@/components/chain-panel.tsx";
import { LabSlider } from "@/components/lab-slider.tsx";
import { StatusChip } from "@/components/state-chip.tsx";
import { useUi } from "@/components/ui-context.tsx";
import { paletteOf } from "@/lib/palette.ts";
import type { PanelProps } from "@/components/console.ts";
import { fmt } from "@/lib/format.ts";
import { demoStack } from "@/lib/stack.ts";
import { omegaEffRange } from "@/lib/chain.ts";
import { evaluate } from "@/lib/chain.ts";

export function StackPanel({ state }: PanelProps): ReactNode {
  const ui = useUi();
  const p = paletteOf(ui.theme);
  const [eaTop, setEaTop] = useState(0.4);
  const [jump, setJump] = useState(false);

  const stack = useMemo(() => demoStack(eaTop, jump), [eaTop, jump]);
  const rows = useMemo(() => stack.chain(state.sigma), [stack, state.sigma]);
  const twist = useMemo(() => stack.twistAndTilt(state.sigma), [stack, state.sigma]);
  const smooth = useMemo(() => stack.smoothness(64), [stack]);
  const slope = useMemo(() => {
    try {
      return { k32: stack.kSlopeMax(32), k64: stack.kSlopeMax(64), k128: stack.kSlopeMax(128), ok: true };
    } catch {
      return { k32: NaN, k64: NaN, k128: NaN, ok: false };
    }
  }, [stack]);
  const intervals = useMemo(() => stack.levels.map((l) => omegaEffRange(l.state.gammaTot, l.state.a, l.breathing)), [stack]);

  // the profile of ln K over the column, plus the jump-control ghost
  const profile = useMemo(() => {
    const build = (st: typeof stack) =>
      st.fine(96).map((l) => {
        const r = evaluate(l.state.gammaTot, l.state.a, l.breathing, 0);
        return { x: l.state.levelHpa ?? NaN, y: r.K !== null ? Math.log(r.K) : NaN };
      });
    return { main: build(stack), control: build(demoStack(eaTop, true)) };
  }, [stack, eaTop]);

  const profileDomain = useMemo(() => {
    const ys = profile.main.map((q) => q.y).filter((v) => Number.isFinite(v));
    const lo = Math.min(...ys, 0);
    const hi = Math.max(...ys, 0.1);
    const pad = 0.12 * (hi - lo || 0.2);
    return [lo - pad, hi + pad] as [number, number];
  }, [profile]);

  return (
    <div className="space-y-4 rise">
      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="font-display text-xl text-fg">The vertical stack 850 → 500 → 250 hPa</h2>
          <p className="font-mono text-xs text-muted">vortices matched by minimal displacement with signs · ln p interpolation</p>
        </div>

        <div className="mt-3 grid gap-4 lg:grid-cols-[minmax(0,1.35fr)_minmax(0,0.65fr)]">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px] text-sm">
              <thead>
                <tr className="text-left text-xs text-subtle">
                  <th className="py-2 pr-3">level</th>
                  <th className="py-2 pr-3">a</th>
                  <th className="py-2 pr-3">Γ_tot</th>
                  <th className="py-2 pr-3">deficit</th>
                  <th className="py-2 pr-3">signs</th>
                  <th className="py-2 pr-3">ea</th>
                  <th className="py-2 pr-3">ω₀</th>
                  <th className="py-2 pr-3">K</th>
                  <th className="py-2 pr-3">ω_eff</th>
                  <th className="py-2 pr-3">interval (unknown phase)</th>
                  <th className="py-2 pr-3">status</th>
                </tr>
              </thead>
              <tbody className="font-mono">
                {stack.levels.map((l, i) => {
                  const r = rows[i]!;
                  const iv = intervals[i]!;
                  return (
                    <tr key={l.state.levelHpa} className="border-t border-line/60">
                      <td className="py-2 pr-3 text-fg">{l.state.levelHpa!.toFixed(0)} hPa</td>
                      <td className="tnum py-2 pr-3 text-muted">{l.state.a.toFixed(3)}</td>
                      <td className="tnum py-2 pr-3 text-muted">{l.state.gammaTot.toFixed(2)}</td>
                      <td className="tnum py-2 pr-3 text-muted">{l.state.deficit.toFixed(3)}</td>
                      <td className="py-2 pr-3 text-muted">{l.state.signPattern}</td>
                      <td className="tnum py-2 pr-3 text-muted">{l.breathing.ea.toFixed(2)}</td>
                      <td className="tnum py-2 pr-3 text-muted">{fmt(r.omega0, 4)}</td>
                      <td className="tnum py-2 pr-3 text-fg">{fmt(r.K, 4)}</td>
                      <td className="tnum py-2 pr-3 text-fg">{fmt(r.omegaEff, 4)}</td>
                      <td className="tnum py-2 pr-3 text-muted">
                        [{fmt(iv.min, 3)}; {fmt(iv.max, 3)}]{iv.illConditioned ? " ill" : ""}
                      </td>
                      <td className="py-2 pr-3">
                        <StatusChip status={r.status} theme={ui.theme} compact />
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="well p-3">
            <Plot
              height={230}
              xDomain={[240, 880]}
              yDomain={profileDomain}
              xScale="log"
              series={[
                { points: profile.main, color: p.raw, width: 1.8, label: "ln K(p)" },
                ...(jump
                  ? [{ points: profile.control, color: p.fail, width: 1.2, dash: "4 3", opacity: 0.75, label: "jump control" }]
                  : []),
              ]}
              xLabel="pressure p, hPa (log axis)"
              yLabel="ln K"
              ariaLabel="The profile of the breathing correction over the column on a log pressure axis"
              exportName="stack-lnK-profile"
            />
            <p className="mt-1 text-[11px] leading-snug text-subtle">
              the smoothness the slope κ measures, now visible: a ramp would be a straight line on this axis; the
              jump control (ea 0.90 at 500 hPa) kinks the profile and is cut by the metric.
            </p>
          </div>
        </div>

        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {twist.map((t) => (
            <Stat
              key={`${t.fromHpa}-${t.toHpa}`}
              k={`twist ${t.fromHpa.toFixed(0)}→${t.toHpa.toFixed(0)}`}
              v={t.twistDwDlnP === null ? "—" : fmt(t.twistDwDlnP, 4)}
              hint={`τ = dω_eff/d ln p · tilt ${t.tiltLen.toFixed(3)} units`}
            />
          ))}
          <Stat
            k="max |Δ ln K| (64 levels)"
            v={smooth.ok ? fmt(smooth.maxDlnK ?? NaN, 4) : smooth.reason ?? "—"}
            hint="band ≤ 0.05 (L10)"
          />
          <Stat k="κ(128) = max |d ln K/d ln p|" v={fmt(slope.k128, 4)} hint="resolution-invariant smoothness (L19)" />
          <Stat
            k="stability κ(2N) ≤ 1.1·κ(N)"
            v={slope.ok && slope.k64 <= 1.1 * slope.k32 && slope.k128 <= 1.1 * slope.k64 ? "stable" : "unstable"}
            hint={`κ(32) ${fmt(slope.k32, 4)} · κ(64) ${fmt(slope.k64, 4)}`}
          />
        </div>

        <div className="mt-4 space-y-4">
          <LabSlider
            label="breathing ea at the top level (250 hPa)"
            value={eaTop}
            min={0}
            max={1.2}
            digits={2}
            step={0.01}
            defaultValue={0.4}
            forbidden={[[1, 1.2]]}
            marks={[{ v: 1, label: "|ea| = 1 — the chain refuses at the top level" }]}
            onChange={setEaTop}
            hint="push it past 1: the refusal lands in the table as a status, not a crash"
          />
          <label className="flex items-center gap-3 text-sm text-muted">
            <input
              type="checkbox"
              checked={jump}
              onChange={(e) => setJump(e.target.checked)}
              className="h-4 w-4"
              style={{ accentColor: p.accent }}
            />
            inject a profile JUMP at 500 hPa (ea 0.90): the slope metric must see it
          </label>
        </div>

        <p className="mt-4 text-sm leading-relaxed text-muted">
          The vertical coupling is ONLY what the chain yields: the twist τ = dω_eff/d ln p between neighbouring
          levels and the centroid tilt. The smoothness of the profile is measured by the resolution-invariant slope
          κ = max |d ln K / d ln p| — max|Δ ln K| mechanically decays as the grid densifies and cannot distinguish a
          smooth profile from a ramp, while the slope can. Push ea past 1 and the chain refuses at the top level: the
          laws refuse, they do not extrapolate.
        </p>
      </section>

      <section className="card p-4 sm:p-5">
        <h3 className="font-display text-lg text-fg">Provenance of the stack semantics</h3>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted">
          The reading "triangles rising upward = triads on pressure levels" is an assumption of the program, marked
          provisional. The tower drawing on the Chain tab shows the same stack in motion — glass layers tinted by K,
          vortex trails, the soft bloom. The recorded twist d ln ω₀/d ln p = −2.01 is the E02 observation on the real
          850/500/250 column, not a law. The real-data gates (E01–E06) live in the parent repository where the
          archives are attachable; the console refuses to fake them.
        </p>
      </section>
    </div>
  );
}
