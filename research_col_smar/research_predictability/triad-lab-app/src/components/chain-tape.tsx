/**
 * The chain as a live tape (advisor point 10): the README's
 * snapshot -> w0 -> K -> w -> b -> eps -> k* -> Pi -> t_h diagram, pinned
 * above the panels. Every node carries the current number and its status
 * (OK or refuse, glyph + color, never color alone); a click navigates to the
 * panel that owns the quantity. It is the face of the theory and the
 * navigation at once.
 */

import { useMemo, type ReactNode } from "react";
import { useUi } from "@/components/ui-context.tsx";
import type { ConsoleState } from "@/components/console.ts";
import { fmt } from "@/lib/format.ts";
import { horizon, horizonB, piPeak } from "@/lib/bridge.ts";
import { paletteOf } from "@/lib/palette.ts";

type NodeSpec = {
  key: string;
  label: string;
  value: string;
  status: "ok" | "refuse" | "idle";
  voice: "slate" | "amber";
  tab: string;
  title: string;
};

function okGlyph(color: string): ReactNode {
  return (
    <svg width="9" height="9" viewBox="0 0 9 9" aria-hidden>
      <path d="M1.6 4.8 L3.6 6.8 L7.4 2.2" fill="none" stroke={color} strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
function refuseGlyph(color: string): ReactNode {
  return (
    <svg width="9" height="9" viewBox="0 0 9 9" aria-hidden>
      <circle cx="4.5" cy="4.5" r="3.4" fill="none" stroke={color} strokeWidth="1.3" />
      <path d="M1.6 7.4 L7.4 1.6" stroke={color} strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}

export function ChainTape({ state }: { state: ConsoleState }): ReactNode {
  const ui = useUi();
  const p = paletteOf(ui.theme);
  const { chain, barrierRaw, barrierB, bOn, breathing, moments } = state;
  const closed = chain.status === "OK";
  const barrier = bOn ? barrierB : barrierRaw;

  const nodes = useMemo<NodeSpec[]>(() => {
    const eps = barrier?.eps ?? null;
    const kstar = barrier?.kstar ?? null;
    const peak = kstar !== null ? piPeak(kstar) : null;
    const th =
      barrierRaw && kstar !== null && eps !== null
        ? bOn
          ? horizonB(0.05 * barrierRaw.kstar, barrierRaw.kstar, barrierRaw.eps)
          : horizon(0.05 * barrierRaw.kstar, barrierRaw.kstar, barrierRaw.eps)
        : null;
    return [
      {
        key: "snapshot",
        label: "snapshot",
        value: "3 vortices",
        status: "ok",
        voice: "slate",
        tab: "detector",
        title: "the snapshot: three vortices and their turnover (see the Detector)",
      },
      {
        key: "w0",
        label: "w₀",
        value: fmt(chain.omega0),
        status: "ok",
        voice: "slate",
        tab: "chain",
        title: "ω₀ = Γ/(2πa²) — the Lagrange turnover of the frame",
      },
      {
        key: "K",
        label: "K",
        value: chain.K === null ? "—" : fmt(chain.K),
        status: chain.K === null ? "refuse" : "ok",
        voice: "slate",
        tab: "chain",
        title: "the unified breathing correction (lemma D + Γ breathing)",
      },
      {
        key: "w",
        label: "w",
        value: fmt(chain.omegaEff),
        status: chain.omegaEff === null ? "refuse" : "ok",
        voice: "slate",
        tab: "chain",
        title: "w = w₀·K·(1+J) — the cycle-mean turnover",
      },
      {
        key: "b",
        label: "b",
        value: bOn ? "×cos θ_b" : "off",
        status: closed && bOn ? "ok" : bOn ? "refuse" : "idle",
        voice: "amber",
        tab: "b",
        title: "the universal b-protocol: one factor brakes every downstream rate",
      },
      {
        key: "eps",
        label: "ε",
        value: fmt(eps),
        status: eps === null ? "refuse" : "ok",
        voice: bOn ? "amber" : "slate",
        tab: "spectrum",
        title: bOn ? "ε_b = ε·cos³θ_b — the braked cascade injection" : "ε = w³/(C_K^(3/2) k_a²)",
      },
      {
        key: "kstar",
        label: "k*",
        value: fmt(kstar),
        status: kstar === null ? "refuse" : "ok",
        voice: bOn ? "amber" : "slate",
        tab: "spectrum",
        title: bOn ? "k*_b = k*·cos^(3/4)θ_b" : "the viscous barrier",
      },
      {
        key: "pi",
        label: "Π",
        value: peak ? fmt(peak.pi) : "—",
        status: peak ? "ok" : "refuse",
        voice: bOn ? "amber" : "slate",
        tab: "spectrum",
        title: "Π(k) peak at (8/27 k*, (4/9) k*)",
      },
      {
        key: "th",
        label: "t_h",
        value: fmt(th),
        status: th === null ? "refuse" : "ok",
        voice: bOn ? "amber" : "slate",
        tab: "spectrum",
        title: "the horizon at k₀ = 0.05 k*, recomputed at (ε_b, k*_b)",
      },
    ];
  }, [chain, barrierRaw, barrierB, bOn, breathing.ea, moments]);

  const statusText = chain.status === "OK" ? "ok" : "refuse";

  return (
    <nav className="tape no-print" aria-label="The predictability chain, live">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-x-1 gap-y-1 px-4 py-2 sm:px-6">
        <span className="mr-1 hidden font-mono text-[11px] text-subtle md:inline">chain</span>
        {nodes.map((n, i) => (
          <span key={n.key} className="inline-flex items-center gap-1">
            {i > 0 ? (
              <svg width="10" height="8" viewBox="0 0 10 8" className="text-subtle" aria-hidden>
                <path d="M1 4 H8 M6 2 L8.4 4 L6 6" fill="none" stroke="currentColor" strokeWidth="1.1" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            ) : null}
            <button
              type="button"
              className="tape-node"
              data-status={n.status}
              data-voice={n.voice}
              onClick={() => ui.navigate(n.tab)}
              title={n.title}
            >
              <span className="font-mono text-[11px] text-subtle">{n.label}</span>
              <span className={`tnum font-mono text-xs ${n.status === "refuse" ? "text-fail" : n.voice === "amber" ? "text-amber" : "text-fg"}`}>
                {n.value}
              </span>
              <span aria-hidden>
                {n.status === "ok" ? okGlyph(n.status === "ok" ? p.pass : p.muted) : n.status === "refuse" ? refuseGlyph(p.fail) : null}
              </span>
            </button>
          </span>
        ))}
        <span className="ml-auto hidden lg:inline">
          <span className="font-mono text-[11px] text-subtle">
            status:{" "}
            <span className={chain.status === "OK" ? "text-pass" : chain.status === "NO_BREATHING" ? "text-muted" : "text-fail"}>
              {chain.status}
            </span>
          </span>
        </span>
      </div>
      <span className="sr-only" data-status={statusText}>
        chain status: {chain.status}
      </span>
    </nav>
  );
}
