# `site/js/data/` — the content modules

| File | Content |
|---|---|
| `constants.js` | b, theta_b, cos theta_b, ln(1+b), the Klein closure, the Smagorinsky–Kolmogorov relation — generated from `data/results/summary_numbers.json` |
| `programs.js` | the full JSON protocols of P1–P6 — generated from `data/results/p*.json` |
| `labs.js` | the verdict records of the NSB-96 laboratories and of the section 16.29 protocol — generated from `research_col_smar/results/results/*.csv` |
| `verification.js` | the pinned L1–L5 baseline verdicts and the Lean 4 module statistics — generated from `data/results/baseline/*.json` and the `verification/lean4` sources |
| `media.js` | the figure, chart and animation inventory with bilingual captions |
| `publications.js` | the typeset documents, the LaTeX sources, the citation blocks and the live applications |
| `architecture.js` | the repository tree, the module index, the dependency flow and the service list |
| `flows.js` | the twenty measured flows of the catalogue `NSB_FLOWS` — generated from `nsb-lab-multilang/julia/nsb_lab_standalone.jl` |
| `glossary.js` | the bilingual vocabulary of the programme |
| `atlas.js` | the initial condition of the Taylor–Green vortex as it is written in the eight language editions, extracted verbatim from the sources |
| `research-figures.js` | the bilingual captions of the fourteen monograph figures, extracted from the content blocks of `research_col_smar` |
| `manifest-index.js` | the pinned inventory of the tree: 2 263 entries of `[path, bytes, sha256 prefix]` |

The four generated modules carry the header
`Auto-generated from the repository protocols. Do not edit by hand.` — every
number they expose is the pinned value of the tree, not a transcription.

---

Navigation: [site root](../README.md) · [JavaScript](../README.md)
