<div align="center">

# 📜 MANIFEST — the carry-over ledger of the Phase-Gyre Atlas

### **Every upstream file accounted for. Nothing dropped, nothing invented, nothing silently edited.**

**Edition 4** — two language trees, one layout: `Phases/RU/` (the upstream
twins **plus the full RU twins of Plates Ⅵ–Ⅶ**, the module's own
`code/ · graphics/ · results/` pattern) and `Phases/EN/` (the English
edition, self-contained study folders), the atlas's **visual suite** at
full plate parity (24 animated GIFs, 18 static 3-D renders, 28 visual-pack
charts — all new editorial artifacts, marked ✨ below), the **sensor decks**
(8 control-room panels, RU/EN), and the **bilingual front doors** on every
folder — with the pinned protocols and study figures untouched.

</div>

---

## 1 · What this atlas is

The **Phase-Gyre Atlas** is an editorial restructuring of the research
studies of the [B·BRIDGE](https://github.com/wild8highlander/navier-stokes-b)
phase-coherence module — upstream studies **№28–№32**, authored upstream at
`research_col_smar/research_b_bridge/docs/P28 … P32` and carried,
restructured, in this atlas's `Phases/RU/P28 … P32`; Plates **Ⅵ–Ⅶ**
(№33–№34, authored in the atlas itself on the module's pinned constants and
seeds) and Plate **Ⅷ** (№35, GYRE_Research — 100 % measured field data)
complete the arc. The RU twins of Plates Ⅵ–Ⅶ carry the same pinned protocols
byte-identically (`p33c` / `p34d`).

The restructuring contract:

1. **Language** — the `Phases/EN/` tree is the pure-English edition; the
   studies' English sources are carried over in full and edited only for
   structure, navigation and cross-linking. The `Phases/RU/` tree carries the
   upstream originals (byte-identical moves, plus the formatted DOCX/PDF).
2. **No data loss** — every number, law, gate, band, falsifier, calibration
   note and scope block of the sources appears in the atlas. The pinned
   JSON protocols are carried **byte-for-byte identical** (SHA-256 table
   below; the RU twins of Ⅵ–Ⅶ hold byte-identical copies of the two new
   protocols).
3. **No scientific code execution** — no study engine or forge was run
   during the restructuring; the study figures are the upstream English
   figures, the protocols are the upstream protocols. The only script edits
   are the explicitly listed path bridges (§4). The **visual suite** (§5)
   is a new editorial layer: its renders draw the pinned protocols and the
   studies' own fields, and its one computation — the №30 field cache —
   re-runs the exact pinned DNS trajectory (determinism gate RS1),
   producing no new scientific claims.
4. **Rename map** — every atlas object has its upstream provenance printed
   on its folder's README (header table), in the script banners, and in §3.

## 2 · Directory map (edition 3)

```text
phase-gyre-atlas/
├── README.md / README_RU.md  the atlas front doors (EN + the RU twin)
├── MANIFEST.md               this ledger
├── Catalog/                  the bilingual super-archive catalog (SHA256SUMS.txt over the whole tree)
├── Cyclone_3D_lab/           the cyclone–anticyclone f-plane DNS lab (RU + EN front doors)
├── GYRE_Research/            Plate Ⅷ — the BKM indicators on 100 % measured field data
├── Pulsed_BKM_study/         the extended BKM study + the interactive 3-D lab
├── media/                    the DNS videos · the cover art · the RU/EN HTML labs
├── brand/                    logo · hero · spinner + sensors/ (8 sensor decks, RU/EN)
└── Phases/
    ├── README.md             the two-tree map + the visual-suite inventory
    ├── EN/                   the English edition (one self-contained folder per study)
    │   └── P28EN … P34EN/
    │       ├── README.md     the study: TL;DR · badges · TOC · visual suite · mermaid
    │       ├── code/         protocolith engine · visual pack · animator
    │       ├── graphics/     the study figure · pack-*.{png,svg} · animations/*.gif · renders/*.png
    │       └── results/      the pinned protocol JSON (byte-identical, SHA-256 below)
    └── RU/                   the upstream twins + the RU twins of Ⅵ–Ⅶ
        └── P28 … P34/
            ├── code/         the producing scripts (upstream originals byte-identical; Ⅵ–Ⅶ: RU make_fig/animator)
            ├── graphics/     the figures (EN + RU labels) + animations/ + renders/
            ├── results/      the study texts (EN + RU) + the pinned protocol
            └── research_no<N>_…_ru.docx / .pdf     the formatted RU twins
```

## 3 · The carry-over table

| upstream object (`docs/PXX/` upstream) | atlas destination (edition 3) | status |
|---|---|---|
| `P28/28_response_spectrum.md` | `Phases/EN/P28EN/README.md` | ✅ carried, edited English (all 8 sections, all numbers) |
| `P28/28_response_spectrum_ru.md` | `Phases/RU/P28/results/28_response_spectrum_ru.md` | ✅ byte-identical move |
| `P28/p28x_response_spectrum.json` | `Phases/EN/P28EN/results/…` **and** `Phases/RU/P28/results/…` | ✅ byte-identical (both trees) |
| `P28/fig28_response_spectrum.png` / `.svg` (+ `_ru`) | `Phases/RU/P28/graphics/…` | ✅ byte-identical move |
| `P28/28_response_spectrum.py` | `Phases/RU/P28/code/…` (byte-identical) **and** `Phases/EN/P28EN/code/protocolith_plate01_spectrum.py` | ✅ / 🔧 path bridge only (§4) |
| `P28/make_fig28.py` | `Phases/RU/P28/code/…` **and** `Phases/EN/P28EN/code/gyreforge_plate01_spectrum.py` | ✅ / 🔧 path bridge only |
| `P28/research_no28_…_ru.docx` / `.pdf` | `Phases/RU/P28/…` (folder root) | ✅ byte-identical move |
| `P29/29_torsion_track.md` (+ `_ru`, `.py`, `make_fig29.py`, `p29y…json`, `fig29…`, docx/pdf) | `Phases/EN/P29EN/…` **and** `Phases/RU/P29/{code,graphics,results}/…` | ✅ same pattern as P28 |
| `P30/30_dns_response_spectrum.*` | `Phases/EN/P30EN/…` **and** `Phases/RU/P30/{code,graphics,results}/…` | ✅ same pattern |
| `P31/31_transport_audit.*` | `Phases/EN/P31EN/…` **and** `Phases/RU/P31/{code,graphics,results}/…` | ✅ same pattern |
| `P32/32_dynamic_brake.*` | `Phases/EN/P32EN/…` **and** `Phases/RU/P32/{code,graphics,results}/…` | ✅ same pattern |
| `P33EN/` (README, protocol `proj-lamb-delta`, figure, engine) | `Phases/EN/P33EN/` | ✅ carried (Plate Ⅵ edition) |
| `P34EN/` (README, protocol `creative-atlas`, figure, engine) | `Phases/EN/P34EN/` | ✅ carried (Plate Ⅶ edition) |
| — | `Phases/RU/P33/` — the **RU twin of Plate Ⅵ**: `README_ru.md` · RU study texts (RU+EN) · `p33c` protocol (byte-identical) · RU figure/packs/animations · renders · `research_no33_…_ru.docx/.pdf` | ✨ new (edition 4) |
| — | `Phases/RU/P34/` — the **RU twin of Plate Ⅶ**: `README_ru.md` · RU study texts (RU+EN) · `p34d` protocol (byte-identical) · RU figure/packs/animations · renders · `research_no34_…_ru.docx/.pdf` | ✨ new (edition 4) |
| — | the visual-suite parity additions to `P33EN/P34EN`: pack charts, animations, renders + the `visualpack_*` / `animator_*` generators | ✨ new (edition 4) |
| — | `brand/sensors/deck_{phases,cyclone,gyre,bkm}_{ru,en}.png` — the sensor decks | ✨ new (edition 4) |
| — | `README_RU.md` (the RU front-door twin), `Catalog/README.md`, `brand/README.md`, `media/README.md` | ✨ new (edition 4) |
| — | `README.md`, `MANIFEST.md`, `Phases/README.md`, `brand/*` | ✨ editorial artifacts (3→4 refreshed) |
| — | the visual suite: `Phases/*/graphics/animations/*.gif`, `renders/*.png`, `pack-*.{png,svg}` | ✨ new (§5) |
| — | the visual-suite generators: `Phases/EN/PXXEN/code/animator_*.py`, `visualpack_*.py` | ✨ new (§5) |

**Legend:** ✅ carried · 🔧 carried with explicitly listed edits · ✨ new.
The RU folders P29–P32 were restructured into the P28 pattern in this
edition (the user's own `Phases/RU/P28` layout, applied uniformly); the RU
`code/` scripts are the **upstream originals, byte-identical** — the
adapted bridges live only in the EN tree.

## 4 · The path bridges (the ONLY study-script edits)

The EN engines/forges live in `Phases/EN/PXXEN/code/` and address their own
folder: engines write the protocol to `results/` (upstream override
`BB_OUT_DATA` still wins), forges read `results/` and draw `graphics/`
(EN) and `graphics/ru/` (RU-labelled variants, parity with upstream).
Pinned upstream sources (`26_lemniscate_track.py`, `02_b_response_experiment.py`,
`p4_dns_les.py`, `30_dns_response_spectrum.py`) resolve via `_pga_dep()`:
`$BB_BRIDGE_CODE` → the module's `code/` (walked up from the atlas root) →
the atlas's own study folders (`Phases/EN/P*EN/code`, so `P31EN`/`P32EN`
import the №30 study from `P30EN`). №32's DB1 gate reads №30's protocol
read-only from `Phases/EN/P30EN/results/real-cascade.protocol.json`. No
scientific line differs; a re-run reproduces the same numbers and gates
(the fresh `integrity.sha256_of_code` refers to the atlas script — the
atlas edition's own fingerprint).

## 5 · The visual suite (new editorial artifacts)

| artifact | where | what it is |
|---|---|---|
| `field-abc-beltrami.gif` · `field-taylor-green.gif` | `Phases/EN/P28EN/graphics/animations/` (+ RU mirror) | rotating 3-D isosurfaces of the study's own analytic fields |
| `frenet-trihedron.gif` | `Phases/EN/P29EN/graphics/animations/` (+ RU) | the pinned helix (κ=0.8, τ=0.4) with the moving T·N·B trihedron |
| `real-cascade-turbulence.gif` | `Phases/EN/P30EN/graphics/animations/` (+ RU) | **the real pinned P4 cascade** — `\|ω\|` isosurfaces, six snapshots of the audited window |
| `response-surface_{en,ru}.gif` | `Phases/EN/P31EN/…` / `Phases/RU/P31/…` | the measured response surface ΔΠ_core(θ, t), orbiting |
| `brake-twins_{en,ru}.gif` | `Phases/EN/P32EN/…` / `Phases/RU/P32/…` | the twins' dissipation ledger diverging |
| `render-*.png` (18) | every folder's `graphics/renders/` | static 3-D stills of the above |
| `pack-*_{en,ru}{A,B}.{png,svg}` | every folder's `graphics/` | the at-a-glance chart + the gate/experiment ledger, drawn from the pinned protocols |
| `animator_plateXX_*.py` · `visualpack_plateXX_*.py` · `make_figNN.py` | `Phases/EN/PXXEN/code/` · `Phases/RU/PNX/code/` | the generators (deterministic; Ⅵ–Ⅶ RU twins ship their own `make_fig` + `animator`) |
| `brand/sensors/deck_*_{ru,en}.png` (8) | `brand/sensors/` | the sensor decks: the gate ledger, the cyclone lab, the field expedition, the BKM gauges |

Every drawn number comes from a pinned protocol; the №30 field cache
(`build_p4_field_cache.py` in the build kit) re-runs the **exact** pinned
trajectory — RNG(424242), the study's spectral initial condition, 1600
spin-up steps, then the audited snapshot window — determinism gate RS1
intact. The RU tree carries the language-neutral renders and the
RU-labelled charts.

## 6 · Integrity fingerprints (SHA-256)

| protocol | SHA-256 |
|---|---|
| `Phases/EN/P28EN/results/response-spectrum.protocol.json` | `4efc853e200a458ca9e652bc33662b1ac45062db171a849c2647efa154d9e14b` |
| `Phases/EN/P29EN/results/frenet-torsion.protocol.json` | `1b62ccd7e1437b2a9635bd604f49981f331910bbdef11d0aeb41e6b233cbb8fd` |
| `Phases/EN/P30EN/results/real-cascade.protocol.json` | `4f2367c460d75da236ff0ba3b4d6ee177c2fec6e4b84cb69fdcf1a87a776e085` |
| `Phases/EN/P31EN/results/transport-audit.protocol.json` | `cecbdc8cf0696d04e732cde4b41be2b5ccc821e2c0fe3b75554914dd5540741a` |
| `Phases/EN/P32EN/results/dynamical-brake.protocol.json` | `576c01cedc7f479a7b38ff5adf96d4b7ac6b4af312306cfda4ace5a64f7c3a0c` |

| `Phases/EN/P33EN/results/proj-lamb-delta.protocol.json` | `b6a269ea9c4561f8369333f2efab20c6890bd44e12e12c0a62af23e260954af5` |
| `Phases/EN/P34EN/results/creative-atlas-p34en.protocol.json` | `b5a36ef36cacae23612cbbcfb113fd1bf63f613bf3c5ed4955ffc422cfeb1837` |
| `Phases/RU/P33/results/p33c_proj_lamb_delta.json` | `b6a269ea9c4561f8369333f2efab20c6890bd44e12e12c0a62af23e260954af5` (byte-identical EN copy) |
| `Phases/RU/P34/results/p34d_creative_atlas.json` | `b5a36ef36cacae23612cbbcfb113fd1bf63f613bf3c5ed4955ffc422cfeb1837` (byte-identical EN copy) |

(The RU-tree copies are byte-identical to these; the EN study figures in
`graphics/` are the upstream English figures, renamed only.)

## 7 · Editorial notes

* The EN study texts are the sources' own English prose, lightly edited:
  headings normalised, TL;DR/badges/TOC/visual-suite blocks added, gate and
  headline tables carried verbatim, cross-tree links added, reproduction
  blocks rewritten for the atlas paths. Every factual number, gate band,
  verdict, falsifier and scope statement of the sources is present.
* The honesty furniture is carried in full: the loose-by-design packet
  bands (P29EN), the conditioned `H₂` gate (P30EN), the probe-vs-dynamics
  discipline (P31EN), the filed gate DB10 and the "what is and is not
  claimed" block (P32EN).
* Nothing was "improved away"; no threshold was moved after seeing a
  result.

## 8 · Edition history

| edition | change |
|---|---|
| 1 | `plates/plate-01…05/` + top-level `engines/` + `forges/`; the epochal README, MANIFEST, brand assets |
| 2 | `docs/P28EN … P32EN` English folders; engines and forges moved inside each folder; the `docs/README.md` map |
| 3 | the user's two-tree restructure completed: **`Phases/RU/P28 … P32`** in the module's own `code/ · graphics/ · results/` pattern (P29–P32 applied to match P28) and **`Phases/EN/P28EN … P32EN`** in the same pattern with the study README as the front door; the **visual suite** (12 GIFs, 14 renders, 40 pack files) and its 10 generators; TL;DR/badges/TOC/mermaid in every plate; the edition-1 orphan folders removed. No protocol, figure, number or scientific line changed. |
| 4 (this) | the atlas renamed to its pushed layout **`Phases/`** (all cross-references fixed); **`Phases/RU/P33/` and `Phases/RU/P34/` created** — the full RU twins of Plates Ⅵ–Ⅶ (RU front doors, RU/EN study texts, byte-identical `p33c`/`p34d` protocols, RU-labelled figures/packs/animations, 3-D renders, the formatted DOCX/PDF research documents); the **visual-suite parity additions** to P33EN/P34EN (pack charts, animations, renders + their generators); the **sensor decks** (8, RU/EN); the **bilingual front doors** (root README_RU.md, Catalog/, brand/, media/); every cross-link repaired. No pinned protocol, figure or number altered — the two new protocols are byte-identical everywhere they appear. |
