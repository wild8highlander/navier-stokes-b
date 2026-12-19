<div align="center">

# 📜 MANIFEST — the carry-over ledger of the Phase-Gyre Atlas

### **Every upstream file accounted for. Nothing dropped, nothing invented, nothing silently edited.**

**Edition 3** — two language trees, one layout: `docs/RU/` (the upstream
twins, restructured into the module's own `code/ · graphics/ · results/`
pattern) and `docs/EN/` (the pure-English edition, self-contained study
folders), plus the atlas's **visual suite** (12 animated GIFs, 14 static
3-D renders, 20 visual-pack charts — all new editorial artifacts, marked
✨ below; the pinned protocols and study figures are untouched).

</div>

---

## 1 · What this atlas is

The **Phase-Gyre Atlas** is an editorial restructuring of five research
studies of the [B·BRIDGE](https://github.com/wild8highlander/navier-stokes-b)
phase-coherence module — upstream studies **№28–№32**, authored upstream at
`research_col_smar/research_b_bridge/docs/P28 … P32` and now carried,
restructured, in this atlas's `docs/RU/P28 … P32`.

The restructuring contract:

1. **Language** — the `docs/EN/` tree is the pure-English edition; the
   studies' English sources are carried over in full and edited only for
   structure, navigation and cross-linking. The `docs/RU/` tree carries the
   upstream originals (byte-identical moves, plus the formatted DOCX/PDF).
2. **No data loss** — every number, law, gate, band, falsifier, calibration
   note and scope block of the sources appears in the atlas. The five pinned
   JSON protocols are carried **byte-for-byte identical** (SHA-256 table
   below).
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
├── README.md                 the atlas front page (TL;DR badges · gallery · visual suite)
├── MANIFEST.md               this ledger
├── brand/                    logo · avatar · animated hero · spinner GIF
└── docs/
    ├── README.md              the two-tree map + the visual-suite inventory
    ├── EN/                    the pure-English edition (one self-contained folder per study)
    │   └── P28EN … P32EN/
    │       ├── README.md      the study: TL;DR · badges · TOC · visual suite · mermaid
    │       ├── code/          protocolith engine · gyreforge forge · animator · visual pack
    │       ├── graphics/      the study figure · pack-*.{png,svg} · animations/*.gif · renders/*.png
    │       └── results/       the pinned protocol JSON (byte-identical, SHA-256 below)
    └── RU/                    the upstream twins, the module's own pattern
        └── P28 … P32/
            ├── code/          the upstream producing scripts (byte-identical)
            ├── graphics/      the upstream figures (EN + RU labels) + the mirrored visual suite
            ├── results/       the upstream study texts (EN + RU) + the pinned protocol
            └── research_no<N>_…_ru.docx / .pdf     the formatted RU twins
```

## 3 · The carry-over table

| upstream object (`docs/PXX/`) | atlas destination (edition 3) | status |
|---|---|---|
| `P28/28_response_spectrum.md` | `docs/EN/P28EN/README.md` | ✅ carried, edited English (all 8 sections, all numbers) |
| `P28/28_response_spectrum_ru.md` | `docs/RU/P28/results/28_response_spectrum_ru.md` | ✅ byte-identical move |
| `P28/p28x_response_spectrum.json` | `docs/EN/P28EN/results/…` **and** `docs/RU/P28/results/…` | ✅ byte-identical (both trees) |
| `P28/fig28_response_spectrum.png` / `.svg` (+ `_ru`) | `docs/RU/P28/graphics/…` | ✅ byte-identical move |
| `P28/28_response_spectrum.py` | `docs/RU/P28/code/…` (byte-identical) **and** `docs/EN/P28EN/code/protocolith_plate01_spectrum.py` | ✅ / 🔧 path bridge only (§4) |
| `P28/make_fig28.py` | `docs/RU/P28/code/…` **and** `docs/EN/P28EN/code/gyreforge_plate01_spectrum.py` | ✅ / 🔧 path bridge only |
| `P28/research_no28_…_ru.docx` / `.pdf` | `docs/RU/P28/…` (folder root) | ✅ byte-identical move |
| `P29/29_torsion_track.md` (+ `_ru`, `.py`, `make_fig29.py`, `p29y…json`, `fig29…`, docx/pdf) | `docs/EN/P29EN/…` **and** `docs/RU/P29/{code,graphics,results}/…` | ✅ same pattern as P28 |
| `P30/30_dns_response_spectrum.*` | `docs/EN/P30EN/…` **and** `docs/RU/P30/{code,graphics,results}/…` | ✅ same pattern |
| `P31/31_transport_audit.*` | `docs/EN/P31EN/…` **and** `docs/RU/P31/{code,graphics,results}/…` | ✅ same pattern |
| `P32/32_dynamic_brake.*` | `docs/EN/P32EN/…` **and** `docs/RU/P32/{code,graphics,results}/…` | ✅ same pattern |
| — | `README.md`, `MANIFEST.md`, `docs/README.md`, `brand/*` | ✨ new editorial artifacts |
| — | the visual suite: `docs/*/graphics/animations/*.gif`, `renders/*.png`, `pack-*.{png,svg}` | ✨ new (§5) |
| — | the visual-suite generators: `docs/EN/PXXEN/code/animator_*.py`, `visualpack_*.py` | ✨ new (§5) |

**Legend:** ✅ carried · 🔧 carried with explicitly listed edits · ✨ new.
The RU folders P29–P32 were restructured into the P28 pattern in this
edition (the user's own `docs/RU/P28` layout, applied uniformly); the RU
`code/` scripts are the **upstream originals, byte-identical** — the
adapted bridges live only in the EN tree.

## 4 · The path bridges (the ONLY study-script edits)

The EN engines/forges live in `docs/EN/PXXEN/code/` and address their own
folder: engines write the protocol to `results/` (upstream override
`BB_OUT_DATA` still wins), forges read `results/` and draw `graphics/`
(EN) and `graphics/ru/` (RU-labelled variants, parity with upstream).
Pinned upstream sources (`26_lemniscate_track.py`, `02_b_response_experiment.py`,
`p4_dns_les.py`, `30_dns_response_spectrum.py`) resolve via `_pga_dep()`:
`$BB_BRIDGE_CODE` → the module's `code/` (walked up from the atlas root) →
the atlas's own study folders (`docs/EN/P*EN/code`, so `P31EN`/`P32EN`
import the №30 study from `P30EN`). №32's DB1 gate reads №30's protocol
read-only from `docs/EN/P30EN/results/real-cascade.protocol.json`. No
scientific line differs; a re-run reproduces the same numbers and gates
(the fresh `integrity.sha256_of_code` refers to the atlas script — the
atlas edition's own fingerprint).

## 5 · The visual suite (new editorial artifacts)

| artifact | where | what it is |
|---|---|---|
| `field-abc-beltrami.gif` · `field-taylor-green.gif` | `docs/EN/P28EN/graphics/animations/` (+ RU mirror) | rotating 3-D isosurfaces of the study's own analytic fields |
| `frenet-trihedron.gif` | `docs/EN/P29EN/graphics/animations/` (+ RU) | the pinned helix (κ=0.8, τ=0.4) with the moving T·N·B trihedron |
| `real-cascade-turbulence.gif` | `docs/EN/P30EN/graphics/animations/` (+ RU) | **the real pinned P4 cascade** — `\|ω\|` isosurfaces, six snapshots of the audited window |
| `response-surface_{en,ru}.gif` | `docs/EN/P31EN/…` / `docs/RU/P31/…` | the measured response surface ΔΠ_core(θ, t), orbiting |
| `brake-twins_{en,ru}.gif` | `docs/EN/P32EN/…` / `docs/RU/P32/…` | the twins' dissipation ledger diverging |
| `render-*.png` (14) | every folder's `graphics/renders/` | static 3-D stills of the above |
| `pack-*_{en,ru}{A,B}.{png,svg}` (40 files) | every folder's `graphics/` | the at-a-glance chart + the gate ledger, drawn from the pinned protocols |
| `animator_plateXX_*.py` · `visualpack_plateXX_*.py` (10) | `docs/EN/PXXEN/code/` | the generators (deterministic; the №30 animator reads the pinned field cache) |

Every drawn number comes from a pinned protocol; the №30 field cache
(`build_p4_field_cache.py` in the build kit) re-runs the **exact** pinned
trajectory — RNG(424242), the study's spectral initial condition, 1600
spin-up steps, then the audited snapshot window — determinism gate RS1
intact. The RU tree carries the language-neutral renders and the
RU-labelled charts.

## 6 · Integrity fingerprints (SHA-256)

| protocol | SHA-256 |
|---|---|
| `docs/EN/P28EN/results/response-spectrum.protocol.json` | `4efc853e200a458ca9e652bc33662b1ac45062db171a849c2647efa154d9e14b` |
| `docs/EN/P29EN/results/frenet-torsion.protocol.json` | `1b62ccd7e1437b2a9635bd604f49981f331910bbdef11d0aeb41e6b233cbb8fd` |
| `docs/EN/P30EN/results/real-cascade.protocol.json` | `4f2367c460d75da236ff0ba3b4d6ee177c2fec6e4b84cb69fdcf1a87a776e085` |
| `docs/EN/P31EN/results/transport-audit.protocol.json` | `cecbdc8cf0696d04e732cde4b41be2b5ccc821e2c0fe3b75554914dd5540741a` |
| `docs/EN/P32EN/results/dynamical-brake.protocol.json` | `576c01cedc7f479a7b38ff5adf96d4b7ac6b4af312306cfda4ace5a64f7c3a0c` |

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
| 3 (this) | the user's two-tree restructure completed: **`docs/RU/P28 … P32`** in the module's own `code/ · graphics/ · results/` pattern (P29–P32 applied to match P28) and **`docs/EN/P28EN … P32EN`** in the same pattern with the study README as the front door; the **visual suite** (12 GIFs, 14 renders, 40 pack files) and its 10 generators; TL;DR/badges/TOC/mermaid in every plate; the edition-1 orphan folders removed. No protocol, figure, number or scientific line changed. |
