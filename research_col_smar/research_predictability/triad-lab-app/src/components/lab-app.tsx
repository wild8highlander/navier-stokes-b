/**
 * The console shell, generation 3. One declared triad state, nine panels,
 * and the new face (advisor points 5, 10, 14, 15):
 *
 *  - the first screen: a quiet WebGL hero scene with the hero digit
 *    b = 1/(4π + 2√3) = 0.0623811941…;
 *  - the chain tape pinned above the panels (the theory as navigation);
 *  - proper role="tablist" tabs with keyboard arrows and hash routing;
 *  - the URL carries the full state (params, tab, theme, toggles);
 *  - themes (slate / paper), colorblind mode, poster mode via ⌘K;
 *  - view transitions between panels; reduced motion respected everywhere.
 */

import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { ChainPanel } from "@/components/chain-panel.tsx";
import { CyclePanel } from "@/components/cycle-panel.tsx";
import { BPanel } from "@/components/b-panel.tsx";
import { SpectrumPanel } from "@/components/spectrum-panel.tsx";
import { DynamicsPanel } from "@/components/dynamics-panel.tsx";
import { DetectorPanel } from "@/components/detector-panel.tsx";
import { StackPanel } from "@/components/stack-panel.tsx";
import { GatesPanel } from "@/components/gates-panel.tsx";
import { DocsPanel } from "@/components/docs-panel.tsx";
import { HeroScene } from "@/components/hero-scene.tsx";
import { ChainTape } from "@/components/chain-tape.tsx";
import { CommandPalette } from "@/components/command-palette.tsx";
import { UiContext, type UiSettings } from "@/components/ui-context.tsx";
import type { ConsoleParams, ConsoleState, PanelProps } from "@/components/console.ts";
import { evaluate, omegaEffRange } from "@/lib/chain.ts";
import { cycleMoments, cycleMomentsQuadrature, cycleRange } from "@/lib/cycle.ts";
import { triadToBarrier, triadToBarrierB } from "@/lib/bridge.ts";
import { breathingFromGauge, NO_BREATHING, type BreathSource } from "@/lib/state.ts";
import { B_DIGITS } from "@/lib/constants.ts";
import { useReducedMotion, withViewTransition } from "@/lib/motion.ts";
import { useTheme } from "@/lib/theme.ts";
import { parseUrl, writeUrl, type UrlState } from "@/lib/urlstate.ts";

const TABS = [
  { id: "chain", label: "Chain" },
  { id: "cycle", label: "Cycle" },
  { id: "b", label: "b-protocol" },
  { id: "spectrum", label: "Spectrum" },
  { id: "dynamics", label: "Dynamics" },
  { id: "detector", label: "Detector" },
  { id: "stack", label: "Stack" },
  { id: "gates", label: "Gates" },
  { id: "docs", label: "Docs" },
] as const;

type TabId = (typeof TABS)[number]["id"];

const DEFAULT_PARAMS: ConsoleParams = {
  a: 1,
  gamma: 1,
  ea: 0.37,
  eg: 0.52,
  psi: 0.8,
  sigma: 0.05,
  nu: 0.02,
  ell: 0.8,
  source: "declared",
  bOn: true,
};

/** The hero digit: the pinned b, revealed digit by digit (once, quietly). */
function HeroDigit({ reduce }: { reduce: boolean }): ReactNode {
  const full = B_DIGITS.b;
  const shown = reduce ? 12 : undefined;
  const [count, setCount] = useState(reduce ? 12 : 2);
  useEffect(() => {
    if (reduce) return;
    let n = 2;
    const t = window.setInterval(() => {
      n += 1;
      setCount(Math.min(n, 12));
      if (n >= 12) window.clearInterval(t);
    }, 70);
    return () => window.clearInterval(t);
  }, [reduce]);
  const digits = shown ?? count;
  return (
    <div className="inline-flex flex-col items-start">
      <span className="font-mono text-xs text-subtle">the universal correction</span>
      <span className="tnum font-display leading-tight text-fg" style={{ fontSize: "var(--text-hero-digit)" }}>
        b = <span className="tnum">{full.slice(0, digits)}</span>
        <span className="text-subtle">…</span>
      </span>
      <span className="mt-1 max-w-md font-mono text-xs leading-relaxed text-subtle tnum">{full}</span>
      <span className="mt-1 font-mono text-xs text-subtle">
        b = 1 / (4π + 2√3) · θ_b = arcsin b ≈ 3.5765° · one factor brakes every downstream rate
      </span>
    </div>
  );
}

export function LabApp() {
  const initialUrl = useRef<UrlState | null>(null);
  if (initialUrl.current === null) {
    initialUrl.current = typeof window === "undefined" ? null : parseUrl();
  }
  const boot = initialUrl.current;

  const [tab, setTabRaw] = useState<TabId>(((boot?.tab as TabId) && TABS.some((t) => t.id === boot?.tab) ? boot!.tab : "chain") as TabId);
  const [params, setParamsRaw] = useState<ConsoleParams>({ ...DEFAULT_PARAMS, ...(boot?.params ?? {}) });
  const [theme, setTheme] = useTheme();
  const [colorblind, setColorblind] = useState(boot?.colorblind ?? false);
  const [poster, setPoster] = useState(boot?.poster ?? false);
  const [focus, setFocus] = useState<string | null>(null);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const reduce = useReducedMotion();

  // run-battery signal for the Gates tab (the palette can trigger it)
  const [batterySignal, setBatterySignal] = useState(0);

  const setTab = useCallback(
    (next: string) => {
      const t = (TABS.some((x) => x.id === next) ? next : "chain") as TabId;
      withViewTransition(() => setTabRaw(t), reduce);
    },
    [reduce],
  );

  const setParams = useCallback((patch: Partial<ConsoleParams>) => {
    setParamsRaw((p) => ({ ...p, ...patch }));
  }, []);

  // the palette can switch the protocol too
  useEffect(() => {
    const on = (e: Event) => setParams((e as CustomEvent<Partial<ConsoleParams>>).detail);
    window.addEventListener("triad-lab:set-params", on);
    return () => window.removeEventListener("triad-lab:set-params", on);
  }, [setParams]);

  // keyboard: the palette
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPaletteOpen((v) => !v);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  // URL sync
  useEffect(() => {
    writeUrl({ tab, params, theme, colorblind, poster });
  }, [tab, params, theme, colorblind, poster]);

  // hash routing (back/forward between tabs)
  useEffect(() => {
    const onHash = () => {
      const h = window.location.hash.replace(/^#\//, "").split("?")[0]!;
      if (TABS.some((t) => t.id === h) && h !== tab) setTab(h);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, [tab, setTab]);

  const state: ConsoleState = useMemo(() => {
    const { a, gamma, ea, eg, psi, sigma, nu, ell, source, bOn } = params;
    const breathing =
      source === "gauge"
        ? breathingFromGauge(a / Math.sqrt(3), ell, eg, psi)
        : source === "none"
          ? NO_BREATHING
          : { ea, eg, psi, source: source as BreathSource };
    const chain = evaluate(gamma, a, breathing, sigma);
    const admissible = chain.status === "OK";
    const moments = admissible ? cycleMoments(breathing.ea, breathing.eg, breathing.psi) : null;
    const quadrature = admissible ? cycleMomentsQuadrature(breathing.ea, breathing.eg, breathing.psi, 1 << 14) : null;
    const range = admissible ? cycleRange(breathing.ea, breathing.eg, breathing.psi) : null;
    const interval =
      admissible || (breathing.source !== "none" && Math.abs(breathing.ea) < 1) ? omegaEffRange(gamma, a, breathing) : null;
    const barrierRaw =
      chain.status === "OK" && chain.omegaEff && chain.omegaEff > 0 ? triadToBarrier(chain.omegaEff, a, nu) : null;
    const barrierB =
      chain.status === "OK" && chain.omegaEff && chain.omegaEff > 0 ? triadToBarrierB(chain.omegaEff, a, nu) : null;
    return {
      ...params,
      breathing,
      chain,
      moments,
      quadrature,
      range,
      interval,
      barrierRaw,
      barrierB,
      barrier: bOn ? barrierB : barrierRaw,
      regime: chain.regime,
    };
  }, [params]);

  const panelProps: PanelProps = { state, setParams };

  const ui: UiSettings = useMemo(
    () => ({ theme, setTheme, colorblind, setColorblind, poster, setPoster, focus, setFocus, navigate: setTab }),
    [theme, setTheme, colorblind, poster, focus, setTab],
  );

  // accessible tabs: roving arrow keys over the tablist
  const tablistRef = useRef<HTMLDivElement>(null);
  const onTablistKey = (e: React.KeyboardEvent) => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft" && e.key !== "Home" && e.key !== "End") return;
    e.preventDefault();
    const idx = TABS.findIndex((t) => t.id === tab);
    const next =
      e.key === "Home" ? 0 : e.key === "End" ? TABS.length - 1 : e.key === "ArrowRight" ? (idx + 1) % TABS.length : (idx - 1 + TABS.length) % TABS.length;
    setTab(TABS[next]!.id);
    const buttons = tablistRef.current?.querySelectorAll<HTMLButtonElement>("[role='tab']");
    buttons?.[next]?.focus();
  };

  return (
    <UiContext.Provider value={ui}>
      <main className={`min-h-screen bg-bg text-fg ${poster ? "poster" : ""}`} data-theme={theme}>
        <div className="relative">
          {/* the hero: the quiet scene + the hero digit (advisor point 5) */}
          <section className="relative overflow-hidden border-b border-line/60">
            <div className="absolute inset-0">
              <HeroScene theme={theme} />
            </div>
            <div className="relative mx-auto max-w-7xl px-4 pb-10 pt-12 sm:px-6 sm:pb-12 sm:pt-16">
              <p className="font-mono text-xs tracking-wide text-subtle">
                TRIAD-LAB · v3.0.0 · breathing · b-protocol · self-verification
              </p>
              <div className="mt-4 flex flex-wrap items-end justify-between gap-8">
                <h1 className="max-w-xl font-display leading-tight" style={{ fontSize: "var(--text-hero)" }}>
                  Triad Lab Console
                </h1>
                <HeroDigit reduce={reduce} />
              </div>
              <div className="mt-6 flex flex-wrap items-center gap-x-4 gap-y-2 font-mono text-xs text-muted">
                <span>
                  status:{" "}
                  <span className={state.chain.status === "OK" ? "text-pass" : state.chain.status === "NO_BREATHING" ? "text-muted" : "text-fail"}>
                    {state.chain.status}
                  </span>
                </span>
                <span className="text-subtle">|</span>
                <span>
                  regime: <span className="text-fg">{state.regime}</span>
                </span>
                <span className="text-subtle">|</span>
                <span>
                  w₀ = {state.chain.omega0.toPrecision(4)} · K = {state.chain.K === null ? "—" : state.chain.K.toPrecision(4)} ·{" "}
                  {params.bOn ? "w_b active" : "raw chain"}
                </span>
              </div>
              <p className="mt-4 max-w-3xl text-sm leading-relaxed text-pretty text-muted sm:text-base">
                A snapshot finds three vortices and their turnover. The breathing correction is the mean turnover over a
                cycle — one frame cannot contain it. The b-protocol then carries the universal Kirchhoff rotation
                through the chain: the rates brake by cos θ_b (0.1948 %), the laws refuse where they are not defined,
                and the whole battery re-verifies itself live.
              </p>
            </div>
          </section>

          {/* the chain tape: the theory as navigation (advisor point 10) */}
          <ChainTape state={state} />

          <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
            {/* the tabs: role=tablist, arrows, hash routing (advisor point 15) */}
            <div
              ref={tablistRef}
              role="tablist"
              aria-label="Console sections"
              className="no-print flex flex-wrap gap-1.5 rounded-xl p-1.5 card"
              onKeyDown={onTablistKey}
            >
              {TABS.map((t) => (
                <button
                  key={t.id}
                  type="button"
                  role="tab"
                  id={`tab-${t.id}`}
                  aria-selected={tab === t.id}
                  aria-controls={`panel-${t.id}`}
                  tabIndex={tab === t.id ? 0 : -1}
                  onClick={() => setTab(t.id)}
                  className={`rounded-lg px-3.5 py-2 text-sm transition-colors ${
                    tab === t.id ? "bg-accent text-accent-ink" : "text-muted hover:bg-surface-2 hover:text-fg"
                  }`}
                >
                  {t.label}
                </button>
              ))}
            </div>

            <div
              id={`panel-${tab}`}
              role="tabpanel"
              aria-labelledby={`tab-${tab}`}
              tabIndex={-1}
              className="mt-4 outline-none"
            >
              {tab === "chain" && <ChainPanel {...panelProps} />}
              {tab === "cycle" && <CyclePanel {...panelProps} />}
              {tab === "b" && <BPanel {...panelProps} />}
              {tab === "spectrum" && <SpectrumPanel {...panelProps} />}
              {tab === "dynamics" && <DynamicsPanel />}
              {tab === "detector" && <DetectorPanel {...panelProps} />}
              {tab === "stack" && <StackPanel {...panelProps} />}
              {tab === "gates" && <GatesPanel batterySignal={batterySignal} />}
              {tab === "docs" && <DocsPanel />}
            </div>

            <footer className="app-footer mt-10 border-t border-line/60 pt-5 text-xs leading-relaxed text-subtle">
              <p>
                The UI is a projection, not an authority: every number here can be diffed against the closed forms in{" "}
                <span className="font-mono">src/lib/</span> and the pinned digits of the parent program. The battery on
                the Gates tab runs the same checks the node:test suite runs on every commit. Fonts, colors and motion
                come from <span className="font-mono">design/tokens.json</span> — one face for the console, the figures
                and the print.
              </p>
              <p className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1">
                <button type="button" className="no-print font-mono text-[11px] text-muted underline decoration-line underline-offset-2 hover:text-fg" onClick={() => setPaletteOpen(true)}>
                  ⌘K — the command palette
                </button>
                <span aria-hidden>·</span>
                <span>
                  Part of{" "}
                  <a className="text-fg underline decoration-line underline-offset-2" href="https://github.com/wild8highlander/navier-stokes-b">
                    wild8highlander/navier-stokes-b
                  </a>{" "}
                  — (c) 2026 Isaev Iskhak Khamzatovich, all rights reserved. License IPL-RP-1.0.
                </span>
              </p>
            </footer>
          </div>

          <CommandPalette
            open={paletteOpen}
            onClose={() => setPaletteOpen(false)}
            onRunBattery={() => setBatterySignal((n) => n + 1)}
            urlState={{ tab, params, theme, colorblind, poster }}
          />
        </div>
      </main>
    </UiContext.Provider>
  );
}
