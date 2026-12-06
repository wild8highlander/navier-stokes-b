# `triad-lab-app/` — the interactive console of the triad laboratory, generation 3
> **Navigation:** [`triad_lab`](../README.md) › **`triad-lab-app`**
![Node](https://img.shields.io/badge/Node-%E2%89%A522.18-339933?style=flat-square&logo=nodedotjs&logoColor=white)
![React](https://img.shields.io/badge/React-19-149ECA?style=flat-square&logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?style=flat-square&logo=typescript&logoColor=white)
![Tests](https://img.shields.io/badge/tests-77%20passing-8aa892?style=flat-square)
![Gates](https://img.shields.io/badge/battery-41%20gates%2C%200%20fail-8aa892?style=flat-square)
![a11y](https://img.shields.io/badge/contrast-WCAG%20AA%20%E2%89%A54.5%3A1-8aa892?style=flat-square)
![License](https://img.shields.io/badge/License-IPL--RP--1.0-red?style=flat-square)
A self-contained web console for the triad_lab predictability chain: the snapshot detector, the unified
breathing correction, the closed cycle statistics, the Kirchhoff point-vortex dynamics, the triad → barrier
bridge and the horizon — carried through the **universal b-correction protocol** of the parent program
([`papers/correction-b/`](../../../../papers/correction-b/README.md)), and verified live in the browser by the
same **41-gate battery** the parent repository runs.
Version 3.0.0 is the **generation-3 face**: the fifteen points of the external design review are implemented
in full — one design-token source for the whole project, real depth instead of flat cards, publisher-grade
self-hosted typography, the master law as an interactive MathML object, a quiet WebGL hero with the pinned
`b`, a real 3D tower of glass triads tinted by K, second-generation plots with a crosshair and a log-axis
toggle, the difference lens that makes the 0.146 % protocol shift visible, an HD vorticity field with
streamlines, the chain as a live tape, sliders that know their forbidden domains, honest refusals drawn as
ghosts, the gate battery as a 41-cell mosaic stamped with the result, the battery on a Web Worker, and the
paper theme with print CSS, exports, a poster mode and a ⌘K palette.
> Этот каталог документирован на двух языках: [README.md](README.md) (основной) и
> [README.ru.md](README.ru.md) (русский перевод). Все тексты интерфейса, комментарии и докстринги кода —
> на английском.
---
## The chain in one picture
```mermaid
flowchart LR
S["snapshot
3 vortices, side a"] --> W0["w0 = Gamma / (2 pi a^2)
TRX-13 E3"]
W0 --> K["K = (1-ea^2)^(-3/2) (1-eg*ea*cos psi)
lemma D + Gamma breathing"]
K --> W["w = w0 * K * (1+J)
Jensen noise layer, P7 M7"]
W --> B{"b-protocol"}
B -- "w_b = w cos(theta_b)" --> E["eps = w_b^3 / (C_K^(3/2) k_a^2)"]
B -- "raw chain kept for comparison" --> E0["eps = w^3 / (C_K^(3/2) k_a^2)"]
E --> KS["k* = w_b^(3/4) nu^(-3/4) k_a^(-1/2)
C_K drops out"]
KS --> P["Pi(k) spectrum, peak (8/27, 4/9) k*_b"]
P --> H["t_h(k0) horizon
recomputed at (eps_b, k*_b)"]
```
The raw (unbraked) chain is always computed alongside the protocol; the console draws both Π(k) curves and
recomputes the horizon at the braked pair (ε_b, k*_b) — the price of the protocol is visible, not asserted.
The same chain now lives in the UI as the **chain tape**: a pinned strip over every panel where each node
(snapshot → w₀ → K → w → b → ε → k* → Π → t_h) shows its current value and its status, and a click takes you
to the panel that owns the quantity.
## The b-correction, exactly
The constant is inherited from the Kirchhoff point-vortex system — the same Hamiltonian system that carries
the triad turnover `w0 = Γ/(2πa²)`:
| Quantity | Exact value |
|---|---|
| `b = 1/(4π + 2√3)` | `0.062381194121028227546339671639402081186993306823604` |
| `θ_b = arcsin(b)`, radians | `0.062421723636155434482141312472029840799307480257861` |
| `θ_b`, degrees | `3.5765013142837210201064663953695291751` |
| `cos θ_b = √(1 − b²)` | `0.99805239673077013922986386661311573465686579183884` |
| turnover braking `1 − cos θ_b` | `1.94760326922986… × 10⁻³` (0.1948 %) |
The Rodrigues rotation about the vortex axis at `φ = θ_b`:
```text
u' = u_par + sqrt(1 - sin^2 phi) * u_perp + sin phi * (omega_hat x u_perp)
```
is norm-preserving (`|u'| = |u|`, spectrum `{1, e^{±iθ_b}}`, `det R = 1`, `tr R = 1 + 2cos θ_b`) and
energy-neutral: the gradient part is absorbed by the pressure through the Leray projection, no energy is
injected, and the rotated field keeps the residue `div u' = −b·ω`. What the protocol changes is every
downstream **rate** — the console applies exactly one factor, `cos θ_b`, and propagates it through the
closed forms:
| Quantity | Raw | b-protocol |
|---|---|---|
| turnover | `w = w0·K·(1+J)` | `w_b = w·cos θ_b` |
| cascade injection | `ε = w³/(C_K^{3/2} k_a²)` | `ε_b = ε·cos³θ_b` |
| viscous barrier | `k* = w^{3/4}ν^{−3/4}k_a^{−1/2}` | `k*_b = k*·cos^{3/4}θ_b` |
| Π peak height | `(4/9)·k*` | scaled by `cos^{3/4}θ_b` |
| horizon | `t_h(k0)` at `(ε, k*)` | **recomputed** at `(ε_b, k*_b)` |
The Kolmogorov-constant cancellation of the U4 bridge survives the protocol: `k*_b` still equals its direct
form `(√C_K·ε_b^{1/3}/ν)^{3/4}` to machine zero — gate B5 asserts it, in the browser and in node:test.
## The fifteen points of the design review, and where they live
| # | The point | The implementation |
|---|---|---|
| 1 | one visual language for the whole project | `design/tokens.json` — compiled into CSS by `tools/gen-css-tokens.mjs`, read by matplotlib through `tools/tokens_to_mpl.py` (`tools/MAKE_FIGURES_INTEGRATION.md` has the three-line patch for `make_figures.py`); `tools/check-contrast.mjs` keeps every text pair ≥ 4.5:1 |
| 2 | depth instead of flatness | three elevation levels (`.well`, `.card`, `.card-raised`), 1px inset strokes, a barely-there surface gradient, soft amber/slate glows; `--color-subtle` raised from 3.54:1 to **5.83:1** (dark) and **5.07:1** (paper) |
| 3 | publisher typography | Fraunces + Source Sans 3 + IBM Plex Mono **self-hosted** in `public/fonts/` (no external service), the Fraunces optical-size axis on (`opsz` 40 → 96), `tabular-nums` on every number, a fluid `clamp()` scale, explicit 4K/ultrawide root steps |
| 4 | the formula as the main object | `components/formula.tsx` — the master law in native **MathML** (no KaTeX CDN), each term hoverable: `ea` highlights the slider and the tape node, `cos θ_b` shows the protocol contribution |
| 5 | a memorable first screen | `components/hero-scene.tsx` — a quiet WebGL stack of glass triads with a slow drift (static under reduced motion, gradient fallback without WebGL) and the hero digit `b = 0.0623811941…` |
| 6 | the tower in real 3D | `components/triad-tower.tsx` — a perspective-projected stack of **glass layers on the ln p axis, tinted by the level's K**, vortex traces, a soft bloom; the generation-1 SVG kept as the fallback and for `prefers-reduced-motion` |
| 7 | second-generation plots | `components/plot2.tsx` — ResizeObserver sizing (captions never below **12 px**), `vector-effect: non-scaling-stroke`, a crosshair with values, 180 ms curve morphing on slider moves, a **log-axis toggle**, export SVG/PNG×4/PDF |
| 8 | the difference lens | the spectrum's residual panel `Π_b/Π_raw − 1` (auto-scaled: a flat −0.146 % band ending in the plunge), the b-panel rotation diagram with the honest **angle ×N** zoom, and a `b/raw − 1` column in the propagation table |
| 9 | the field and dynamics in HD | `components/fieldhd.tsx` — devicePixelRatio canvases, the **OKLab diverging ramp** (cmocean-balance spirit) from tokens, a colorbar, **streamlines of the analytic harness velocity**; the dynamics panel draws vortex trails and radii ∝ \|Γ\| |
| 10 | the chain as a live tape | `components/chain-tape.tsx` — sticky, every node with value + status (glyph, not color alone), click → panel |
| 11 | sliders that know the theory | `components/lab-slider.tsx` — hatched forbidden zones (\|ea\| ≥ 1, eg > 1), special-value marks, a numeric input, a value bubble, double-click reset |
| 12 | honest states as aesthetics | `components/state-chip.tsx` — status glyphs (shape + color), ghost overlays with the frozen boundary curve and the reason; the refusal is drawn, never blank |
| 13 | the gate battery as a mosaic | `components/gate-mosaic.tsx` — 41 cells in L/B/E groups lighting up in sequence, the result as a **verification stamp**, a click opens the value and the declared band |
| 14 | motion and speed | duration/easing tokens, **View Transitions** between panels, spring slider thumbs, `prefers-reduced-motion` everywhere, and the battery + detector checks on a **Web Worker** (`workers/gates.worker.ts`) with a chunked main-thread fallback |
| 15 | paper, export, navigation | the **paper theme** (one attribute swaps every token), print CSS (tabs as article pages), SVG/PNG×4/PDF export with fonts embedded, the full state in the URL, poster mode, the **⌘K palette**, and `role="tablist"` tabs with arrow keys and hash routing |
## What the core computes
| Module | Contents |
|---|---|
| `constants.ts` | closed forms (`C*`, `b`, `θ_b`, the cos powers) + the pinned digit strings |
| `laws.ts` | Lagrange and N-gon turnover, H1 amplitude/frequency/admissibility, lemma D, the unified K, quadratures, effective Γ-breathing, T_comp (D1), the Jensen gap (full Hessian), Π(k) laws |
| `state.ts` | `TriadState` (sides, deficit, area, sign pattern, degeneracy), `Breathing`, gauge hypothesis, harmonic fit, regime labels, the recorded presets |
| `chain.ts` | the snapshot → rotation chain with `ω_b`, and the honest **interval** `ω_eff(φ)` for an unknown snapshot phase |
| `cycle.ts` | U1: closed moments via the J-family; U2: exact range by stationary points + the closed slice; U9: Popoviciu |
| `jensen.ts` | U3: the (2k−1)!! series, the exact expectation (Gauss–Legendre), seeded MC, the 4.162457564794418 scale law |
| `bridge.ts` | U4: the triad → barrier bridge (+ the protocol version); U5: Π, t_h closed and numeric |
| `bprotocol.ts` | the Rodrigues rotation (vector + matrix + invariants), the identities, the energy ledger, the downstream propagation |
| `kirchhoff.ts` | the E1 equations with time-dependent Γᵢ(t), RK4, the unwrapped orientation angle, side deviation, the Hamiltonian harness, the L06 construction |
| `ensemble.ts` | U6: the V*(α) axis and CRPS; U7: the phase-ensemble Talagrand; U8: the R² period scan |
| `detect.ts` | the detector (smoothing → extrema → NMS → subcell refinement → disk circulation), synthetic fields, declared noise |
| `stack.ts` | the vertical stack: vortex matching, ln p interpolation, twist/tilt, smoothness, the resolution-invariant slope κ |
| `ml.ts` | the ML slot: feature scaffold, the physics baseline, `ResidualRidge` — learns only the residual |
| `gates.ts` | the 41-gate battery with bands declared before the run |
| `palette.ts` | the bridge from `design/tokens.json` to canvas layers: theme palettes, the two chain voices, the OKLab field ramp |
| `motion.ts` | the reduced-motion hook, the token easings in JS, the View-Transition helper |
| `theme.ts` | the slate/paper controller (localStorage + the `data-theme` attribute) |
| `urlstate.ts` | the full console state in the URL (params, tab, theme, toggles) with debounced writes |
| `exporters.ts` | SVG (fonts embedded), PNG ×4, and the in-house single-page **PDF writer** (DCTDecode XObject) |
## Verification gates
`npm test` runs the node:test suite (77 tests, all must pass) and the gate battery (41 entries) runs both
there and live on the Gates tab — inside a Web Worker, cell by cell. The bands below were declared before
any run.
| Group | Gates | What they establish |
|---|---|---|
| registered laws | L01–L05, L09, L20 | lemma D and K vs quadrature (≤1e-12); off-tests; the admissibility gate `C* = π ln 2`; the anchors `0.222817` and `1/(2π)`; the Π peak laws |
| dynamics | L06 | Kirchhoff RK4 with breathing Γᵢ(t): the triad stays equilateral, the rotation hits `ω₀·K·T` to 1e-7 |
| detector | L07, L17 | centers to 0.5 cells, Γ to 3% clean; at 2% peak noise on 5 declared seeds Γ to 6%, a to 2% |
| Jensen | L08, L23 | the finite-difference gap vs `3(σ/a)²`; series vs exact vs MC; scale law 4.162457564794418 (not 4) |
| stack | L10, L19 | admissibility on every level; smooth ln K; κ stable under refinement; the injected jump is cut by the control |
| ML wiring | L11 | `ResidualRidge` returns an injected known residual (RMSE drop ≥ 90%); skill is NOT claimed |
| measured | L14, L18 | the harmonic fit recovers (ea, eg, ψ) from a series; the noisy pipeline hits w_eff within 5% |
| unified | L20–L22, L24, L25, L29 | N-independence of K (N=2..12); closed moments; exact range; the bridge closure; the horizon closed vs numeric; Popoviciu |
| ensembles | L26–L28 | CRPS strict minimum at α=1; the rank histogram uniform, χ²/k ≤ 2; the period recovered within 2% |
| **protocol** | **B1–B5** | the closed constant (`sin θ_b − b = 0`); the rotation (norm, det, trace, split); the identities (`ω′ = cos θ_b·ω`, `div u′ = −b·ω`); the chain braking; the barrier self-consistency and scale laws |
| honest skips | L12, L13, E01–E06 | the external archives (polyvortex, P7, NCEP, IBTrACS) are not attachable in the browser — SKIP with the reason, never faked |
Recorded outcomes of a full run: **PASS 30 · FAIL 0 · SKIP 8 · INFO 2** (~2.2 s in the browser on a worker,
~2.5 s in node). The mosaic lights up cell by cell; the result is stamped on the panel.
## The nine panels
| Tab | What it shows |
|---|---|
| **Chain** | the main console: presets, breathing sources (declared / gauge H1 / measured / snapshot only), the protocol switch, the interactive master law, the 3D tower, 12 live statistics incl. the honest phase interval and T_comp |
| **Cycle** | W(φ) over the cycle with the mean = K; ghost overlay when the law refuses; closed moments vs quadrature; the exact range; Popoviciu; the phase-ensemble Talagrand histogram; the R² period-recovery scan |
| **b-protocol** | the pinned digits; the rotation diagram with the ×N lens; the energy ledger of one application (norm drift 4.4e-16, turn exactly θ_b); the propagation table with a `b/raw − 1` column |
| **Spectrum** | Π(k) under both protocols with the peaks and the **log-x toggle**; the **difference lens** (residual panel); t_h(k₀); the barrier table with the cancellation residual |
| **Dynamics** | the animated Kirchhoff triad with breathing Γᵢ(t), trails and radii ∝ \|Γ\|; the accumulated rotation vs the straight-line prediction; the Hamiltonian drift; the time scrubber |
| **Detector** | the HD vorticity field (DPR, OKLab ramp, colorbar, streamlines); declared noise and seeds; the detection rings and circulation disks; the recovery errors |
| **Stack** | the 850/500/250 table with per-level chains, intervals and status chips; the ln K(p) profile on a log-p axis; the twist τ and tilt; the slope metric κ with the jump control |
| **Gates** | the live battery as a mosaic of 41 cells by groups L/B/E, run on a Web Worker, stamped PASS 30 · FAIL 0 · SKIP 8 · INFO 2 |
| **Docs** | the law register (every closed form with its source entry and verification band) and the honesty rules as drawn states |
## Getting started
```bash
npm install
npm run dev          # local dev server
npm test             # 77 node:test checks + the full gate battery
npm run build        # tokens --check + typecheck + production bundle into dist/
npm run preview      # serve the production bundle
npm run tokens       # regenerate src/css-tokens.generated.css from design/tokens.json
npm run check:contrast   # verify every text pair >= 4.5:1
```
Node.js ≥ 22.18 is required (the test suite uses the native `node:test` runner with TypeScript type
stripping). No database, no server runtime, **no external services**: fonts are self-hosted, the MathML is
native, the figures are hand-drawn SVG/canvas/WebGL. Every stochastic band carries its declared seed
(20261205) and reproduces exactly.
## Layout
```text
triad-lab-app/
├── index.html                  # entry page (self-hosted font preloads)
├── package.json                # triad-lab-app@3.0.0
├── tsconfig.json
├── vite.config.ts
├── design/
│   └── tokens.json             # THE single visual source of truth
├── tools/
│   ├── gen-css-tokens.mjs      # tokens.json -> src/css-tokens.generated.css
│   ├── check-contrast.mjs      # WCAG AA guard (>= 4.5:1) over the tokens
│   ├── tokens_to_mpl.py        # tokens.json -> matplotlib (the Python figures)
│   └── MAKE_FIGURES_INTEGRATION.md
├── public/
│   ├── favicon.svg             # the mark in the token palette
│   ├── logo.svg                # the banner, same face
│   └── fonts/                  # Fraunces var, Source Sans 3 var, IBM Plex Mono (latin, woff2)
└── src/
    ├── main.tsx                # SPA bootstrap
    ├── styles.css              # the lab theme: depth, type scale, motion, themes, print
    ├── css-tokens.generated.css# generated from tokens.json (do not edit by hand)
    ├── lib/                    # the core (documented, dependency-free)
    │   ├── constants.ts        # closed forms + pinned digits
    │   ├── laws.ts             # kinematic laws, Jensen, T_comp, Pi
    │   ├── state.ts            # TriadState, Breathing, presets, regime labels
    │   ├── chain.ts            # the chain + the honest interval
    │   ├── cycle.ts            # U1 moments, U2 range, U9 Popoviciu
    │   ├── jensen.ts           # U3 series / exact / MC / scale law
    │   ├── bridge.ts           # U4 barrier, U5 horizon (closed + numeric)
    │   ├── bprotocol.ts        # the rotation, ledger, propagation
    │   ├── kirchhoff.ts        # the dynamic anchor (RK4)
    │   ├── ensemble.ts         # U6 value axis, U7 ranks, U8 period scan
    │   ├── detect.ts           # the snapshot detector
    │   ├── stack.ts            # the vertical stack, twist/tilt, kappa
    │   ├── ml.ts               # the residual-only ML slot
    │   ├── gates.ts            # the 41-gate battery (bands declared)
    │   ├── format.ts           # display formats
    │   ├── rng.ts              # seeded PRNG (mulberry32 + Box-Muller)
    │   ├── palette.ts          # tokens.json -> palettes, voices, the OKLab ramp
    │   ├── motion.ts           # reduced motion, easings, view transitions
    │   ├── theme.ts            # slate / paper
    │   ├── urlstate.ts         # the state in the URL
    │   ├── exporters.ts        # SVG / PNG x4 / PDF (fonts embedded)
    │   ├── triad.ts            # the umbrella re-export
    │   └── *.test.ts           # 77 node:test checks
    ├── workers/
    │   └── gates.worker.ts     # the battery off the main thread
    └── components/
        ├── lab-app.tsx         # the shell: hero, tape, a11y tabs, ⌘K, URL state
        ├── console.ts          # the shared console state
        ├── ui-context.tsx      # theme/colorblind/poster/focus/navigation
        ├── chain-tape.tsx      # the live chain tape (the theory as navigation)
        ├── hero-scene.tsx      # the quiet WebGL hero
        ├── formula.tsx         # the master law as interactive MathML
        ├── plot2.tsx           # plots of the second generation
        ├── fieldhd.tsx         # the HD field + streamlines + colorbar
        ├── triad-tower.tsx     # the 3D tower (+ SVG fallback)
        ├── lab-slider.tsx      # sliders with forbidden zones and marks
        ├── state-chip.tsx      # honest states: glyphs, ghosts
        ├── gate-mosaic.tsx     # the 41-cell mosaic + the stamp
        ├── command-palette.tsx # ⌘K
        ├── chain-panel.tsx  ├── cycle-panel.tsx  ├── b-panel.tsx
        ├── spectrum-panel.tsx ├── dynamics-panel.tsx ├── detector-panel.tsx
        ├── stack-panel.tsx  ├── gates-panel.tsx   └── docs-panel.tsx
```
## Repository placement
The intended location inside the parent repository is
```text
research_col_smar/research_predictability/triad-lab-app/
```
next to the Python core it consoles. All asset paths above assume that placement (`../assets/logo.svg`
resolves to the laboratory banner; the local `public/logo.svg` carries the same mark).
## Source and traceability
* the physics program: [`triad_lab/`](../README.md) — laws, chain, unified theory U1–U10, gates L01–L29;
* the correction protocol: [`papers/correction-b/`](../../../../papers/correction-b/README.md) — the
  derivation of `b` from the Kirchhoff system, the Rodrigues form, the regularity argument and the numerical
  stress tests;
* any number in this console can be diffed against the closed forms in `src/lib/` and the pinned digits of
  the parent program — the UI is a projection, not an authority.
---
Navigation: [repository root](../../../../README.md) · [triad_lab](../README.md) · [papers/correction-b](../../../../papers/correction-b/README.md) · [IPL-RP-1.0](../../../../LICENSE.md)
*Part of [wild8highlander/navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) - (c) 2026 Isaev Iskhak Khamzatovich, all rights reserved.*
