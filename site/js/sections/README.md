# `site/js/sections/` — one module per route

| Module | Route | Content |
|---|---|---|
| `overview.js` | `#/overview` | the hero, the claim in sixty seconds, the programme at a glance, the reading paths, the operating principles, the module index |
| `constant.js` | `#/constant` | the derivation chain, the interactive b-dial, the master relation with a live C_K slider, the fifty-digit table |
| `programs.js` | `#/programs` | P1–P7 with their registered criteria, their recorded outcomes, the metrics and the per-problem charts |
| `labs.js` | `#/labs` | the NSB-96 scoreboard, the per-laboratory verdict tables, the resolution ladder, the section 16.29 protocol |
| `verification.js` | `#/verification` | the tiers, the coverage matrix, the L1–L5 chain, the Lean core, the output contract, the eight language editions |
| `lab3d.js` | `#/lab3d` | the Three.js laboratory: four scenes, live parameter panels and the in-browser self-test |
| `live.js` | `#/live` | the applications that live outside `site/` and therefore open from the repository |
| `figures.js` | `#/figures` | the gallery with filters and the lightbox |
| `architecture.js` | `#/architecture` | the directory explorer, the modules, the dependency flow, the services |
| `papers.js` | `#/papers` | the documents, the LaTeX sources and the citation blocks |
| `reproduce.js` | `#/reproduce` | the commands, the Makefile targets, the CI gates and the timings |
| `derivation.js` | `#/derivation` | the ten steps that produce the constant, each recomputed in the browser with its residual, and the table of every residual at once |
| `bkm.js` | `#/bkm` | the BKM monitor: a pseudo-spectral solver in the browser, the live vorticity slice, the three live charts and the comparison with the pinned L5 values |
| `spectrum.js` | `#/spectrum` | the cascade laboratory: the two-dimensional spectral solver, the shell spectrum E(k), the fitted slope of the inertial range and the shell table |
| `shapes.js` | `#/shapes` | the proof figures in three dimensions: the Klein quartic as a ray-marched implicit surface, the Lagrange screw, the KdV soliton and the capture cycle, each with a live measurement panel |
| `flows.js` | `#/flows` | the catalogue of twenty real flows with their dimensionless numbers, the profile of each family and the Reynolds spectrum of the catalogue |
| `atlas.js` | `#/atlas` | the eight language editions of the laboratory with the real source lines side by side and a small syntax highlighter |
| `manifest.js` | `#/manifest` | the pinned manifest as a treemap, counted by directory and by extension, searchable file by file |
| `glossary.js` | `#/glossary` | the vocabulary of the programme in English and Russian |
| `slides.js` | `#/slides` | the presentation mode: thirteen slides, the keyboard navigation and the speaker notes |
| `timeline.js` | `#/timeline` | the four milestones of the programme |
| `license.js` | `#/license` | the IPL-RP-1.0 summary and the contribution policy |

Every module reads its texts through `t()` from `../i18n.js`, so switching
the language re-renders the whole site.

---

Navigation: [site root](../README.md) · [JavaScript](../README.md)
