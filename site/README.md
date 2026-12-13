# `site/` — the interactive project website

The GitHub Pages project site of
[`navier-stokes-b`](https://github.com/wild8highlander/navier-stokes-b),
served at <https://wild8highlander.github.io/navier-stokes-b/> and deployed
automatically by [`.github/workflows/pages.yml`](../.github/workflows/pages.yml)
on every push that touches `site/`.

It is a **single-page laboratory**: a twenty-two-section application whose
tables, tiles, dashboards, charts, spectral solvers and 3D scenes are
generated from the pinned protocols of this tree rather than transcribed by
hand. Nothing is fetched from a network: the site is the tree, rendered.

---

## Sections

| Route | Section | Content |
|---|---|---|
| `#/overview` | **Overview** | the hero, the claim in sixty seconds, the programme at a glance, four reading paths, the operating principles, the module index |
| `#/constant` | **The Constant** | the derivation chain, the interactive b-dial with live residuals, the Smagorinsky–Kolmogorov master relation with a live `C_K` slider, the fifty-digit table |
| `#/derivation` | **Derivation of b** | the ten steps that produce the constant, each recomputed in the browser with the residual of its identity, and the table of every residual at once |
| `#/programs` | **Programs P1–P7** | every pre-registered problem with its question, its registered criteria, its recorded outcome, its metrics and its own chart — the convergence, the Nusselt series, the ensemble dispersion, the droplet feedback and the universality sweep |
| `#/labs` | **NSB-96 Labs** | the aggregate scoreboard (67 WIN · 7 DRAW · 2 LOSS), the per-laboratory verdict tables with the real CSV records, the resolution ladder 48³ → 96³ → 112³, and the section 16.29 protocol |
| `#/verification` | **Verification** | the seven tiers, the coverage matrix, the L1–L5 chain with the pinned residuals, the Lean 4 core (18 files, 353 theorems, 0 `sorry`), the output contract and the eight language editions |
| `#/bkm` | **The BKM Monitor** | a pseudo-spectral Taylor–Green solver that runs in the browser: the live vorticity slice, the energy, the maximum vorticity, the accumulated BKM integral, the energy neutrality of the rotation and the comparison with the pinned L5 values |
| `#/spectrum` | **The Cascade** | a two-dimensional spectral solver with the shell spectrum E(k), the fitted slope of the inertial range and the shell table |
| `#/lab3d` | **3D Laboratory** | a live Three.js scene with four real geometries — the b-rotation field, a vortex ring advected by Biot–Savart, a travelling KdV soliton surface and a Taylor–Green flow — with live parameter panels and an in-browser self-test |
| `#/shapes` | **Proof Figures** | the objects of the formal layer in three dimensions: the Klein quartic as a ray-marched implicit surface with exact analytic normals, the Lagrange screw, the KdV soliton and the capture cycle — each with a panel that recomputes the identity it claims |
| `#/flows` | **Twenty Real Flows** | the catalogue of twenty measured ocean and atmosphere flows with their dimensionless numbers, the profile of each family and the Reynolds spectrum of the catalogue |
| `#/atlas` | **Multilingual Atlas** | the same initial condition in the eight language editions of the laboratory, with the real source lines side by side |
| `#/live` | **Live Labs** | the applications that live outside `site/` (the browser fluid laboratory, the eight-language NSB Lab, the Julia laboratory, the animation factory) |
| `#/figures` | **Figures** | the eleven academic figures, the thirteen charts and the eight physics animations, with filters and a lightbox |
| `#/architecture` | **Architecture** | the directory explorer with measured file counts, the eleven modules, the dependency flow and the repository services |
| `#/manifest` | **Repository Index** | the pinned manifest of the tree as a treemap, counted by directory and by extension, searchable file by file |
| `#/papers` | **Papers** | the preprint, the full paper, both white papers, both monographs, the KdV chapter, the LaTeX sources and the citation blocks |
| `#/reproduce` | **Reproduce** | the install path, the command blocks with copy buttons, the Makefile targets, the eight CI gates and the measured timings |
| `#/timeline` | **Timeline** | the four milestones of the programme |
| `#/glossary` | **Glossary** | the vocabulary of the programme in English and Russian |
| `#/slides` | **Presentation** | the presentation mode: thirteen slides with the keyboard navigation and the speaker notes |
| `#/license` | **License** | the IPL-RP-1.0 summary, the permitted and prohibited lists, the three authoritative editions and the contribution policy |

## Features

- **Bilingual interface** — English and Russian with an instant switcher in
  the top bar; the choice is remembered and the whole site re-renders.
- **Dark and light themes** — driven by one attribute on `<html>`; the canvas
  charts read their palette back from the same CSS custom properties.
- **Global search** — `Ctrl`/`⌘` + `K` searches the sections, the programmes,
  every laboratory assertion, the figures, the flows, the glossary and the
  documents.
- **Mega menu** — the grouped panel of the top bar carries every section of
  the programme with a one-line description.
- **Laboratory console** — one drawer of parameters (viscosity, grid, time
  step, palette, bloom) shared by every interactive section and remembered
  between visits.
- **Presentation mode** — a thirteen-slide deck that takes over the screen,
  driven from the keyboard, with the speaker notes.
- **Keyboard and screen-reader support** — visible focus rings, a skip link,
  ARIA roles on the tabs and the dialogs, and a `prefers-reduced-motion`
  fallback.
- **Responsive** — a single column on phones, a two-column laboratory on
  tablets, the full grid on desktops; no horizontal overflow at 390 px.
- **Offline capable** — no CDN, no fonts, no analytics, no network request
  after the first load.

## Where the numbers come from

Four data modules are generated from the tree itself and carry the header
`Auto-generated from the repository protocols. Do not edit by hand.`:

| Module | Source |
|---|---|
| `js/data/constants.js` | `data/results/summary_numbers.json` |
| `js/data/programs.js` | `data/results/p1…p6*.json` |
| `js/data/labs.js` | `research_col_smar/results/results/*.csv` |
| `js/data/verification.js` | `data/results/baseline/*.json`, `verification/lean4/*.lean` |
| `js/data/flows.js` | `nsb-lab-multilang/julia/nsb_lab_standalone.jl` |
| `js/data/atlas.js` | the eight language editions under `nsb-lab-multilang/` |
| `js/data/research-figures.js` | `research_col_smar/code/python/mg_content_*.json` |
| `js/data/manifest-index.js` | `MANIFEST.json` |
| `js/data/glossary.js` | written for the site |

The remaining modules (`media.js`, `publications.js`, `architecture.js`) are
curated inventories with bilingual captions and measured file counts.

The 3D laboratory recomputes its readouts and its six identity tests in the
browser on every parameter change — `RᵀR = I`, `det R = 1`,
`‖u′‖/‖u‖ = 1`, `sin θ_b = b`, the energy neutrality of the rotation and the
two-dimensional identity `div u′ = −b·ω`.

## Files

| Path | Purpose |
|---|---|
| `index.html` | the shell — top bar, tabs, the view container, the search dialog, the lightbox |
| `css/` | the design system: `tokens.css`, `base.css`, `components.css`, `layout.css` |
| `js/` | the application: `main.js`, `i18n.js`, `util.js`, `ui.js`, `charts.js` |
| `js/data/` | the content modules |
| `js/sections/` | one module per route |
| `vendor/` | the vendored three.js r169 build and `OrbitControls` (MIT) |
| `assets/` | the figures, charts, animations and brand marks — **copied into `site/` on purpose**: GitHub Pages publishes this folder alone, so a figure referenced from the repository root would never load |
| `manifest.webmanifest` | the web-app manifest |
| `.nojekyll` | disables Jekyll processing on Pages |

## Local preview

```bash
python3 -m http.server 8000 --directory site
# open http://localhost:8000
```

Every module is a relative path and no request is made after the first load,
but browsers block ES modules over `file://` (CORS) — serve the folder over
HTTP, as above, rather than double-clicking `index.html`.

Enabling Pages once: **Settings → Pages → Source: GitHub Actions**. The
workflow `pages.yml` then deploys on every push to `main`.

## After changing the tree

The site reads the pinned protocols of this repository. When the protocols
change, regenerate the data modules and refresh the manifest:

```bash
make manifest     # re-pins the sha256 of every file, including site/
```

---

Navigation: [repository root](../README.md) · [assets](../assets/README.md) · [IPL-RP-1.0](../LICENSE.md)