<div align="center">

# 📜 MANIFEST — the carry-over ledger of the Phase-Gyre Atlas

### **Every upstream file accounted for. Nothing dropped, nothing invented, nothing silently edited.**

</div>

---

## 1 · What this atlas is

The **Phase-Gyre Atlas** is an editorial restructuring of five research
studies of the [B·BRIDGE](https://github.com/wild8highlander/navier-stokes-b)
phase-coherence module — upstream studies **№28–№32**, stored upstream at
`research_col_smar/research_b_bridge/docs/P28 … P32`.

The restructuring contract:

1. **Language** — the atlas is a pure-English edition; the studies' English
   sources are carried over in full and edited only for structure,
   navigation and cross-linking.
2. **No data loss** — every number, law, gate, band, falsifier, calibration
   note and scope block of the sources appears in the atlas. The five pinned
   JSON protocols are carried **byte-for-byte identical** (SHA-256 table
   below).
3. **No code execution** — no engine or forge was run during the
   restructuring; the figures are the upstream English figures, the
   protocols are the upstream protocols. The only script edits are the
   explicitly listed path bridges (§4).
4. **Rename map** — every atlas object has its upstream provenance printed
   on its plate (header table), in the engines/forges banners, and in §3
   below.

## 2 · Directory map

```text
phase-gyre-atlas/
├── README.md                 the atlas front page (this edition's new artifact)
├── MANIFEST.md               this ledger
├── brand/                    new brand assets (logo, avatar, hero, GIF)
├── plates/
│   ├── plate-01-response-spectrum/   №28   README.md · protocol/ · figures/
│   ├── plate-02-frenet-torsion/      №29   README.md · protocol/ · figures/
│   ├── plate-03-real-cascade/        №30   README.md · protocol/ · figures/
│   ├── plate-04-transport-audit/     №31   README.md · protocol/ · figures/
│   └── plate-05-dynamical-brake/     №32   README.md · protocol/ · figures/
├── engines/                  the five producing scripts ("protocoliths")
└── forges/                   the five figure generators ("gyreforges")
```

## 3 · The carry-over table

| upstream object (`docs/PXX/`) | atlas destination | status |
|---|---|---|
| `P28/28_response_spectrum.md` | `plates/plate-01-response-spectrum/README.md` | ✅ carried, edited English (all 8 sections, all numbers) |
| `P28/28_response_spectrum_ru.md` | — | ⤴ stays upstream (the RU twin; content-verified: same 8 sections) |
| `P28/p28x_response_spectrum.json` | `plates/plate-01-response-spectrum/protocol/response-spectrum.protocol.json` | ✅ byte-identical |
| `P28/fig28_response_spectrum.png` / `.svg` | `plates/plate-01-response-spectrum/figures/fig-plate01-response-spectrum.png` / `.svg` | ✅ byte-identical copy |
| `P28/fig28_response_spectrum_ru.png` / `_ru.svg` | — | ⤴ stays upstream (RU-labelled figure variant) |
| `P28/28_response_spectrum.py` | `engines/protocolith_plate01_spectrum.py` | 🔧 path bridge only (§4) |
| `P28/make_fig28.py` | `forges/gyreforge_plate01_spectrum.py` | 🔧 path bridge only (§4) |
| `P28/research_no28_response_spectrum_ru.docx` / `.pdf` | — | ⤴ stays upstream (RU-language formatted twins of the same study) |
| `P29/29_torsion_track.md` | `plates/plate-02-frenet-torsion/README.md` | ✅ carried, edited English (all 8 sections) |
| `P29/29_torsion_track_ru.md` | — | ⤴ stays upstream |
| `P29/p29y_torsion_track.json` | `plates/plate-02-frenet-torsion/protocol/frenet-torsion.protocol.json` | ✅ byte-identical |
| `P29/fig29_torsion_track.png` / `.svg` | `plates/plate-02-frenet-torsion/figures/fig-plate02-frenet-torsion.png` / `.svg` | ✅ byte-identical copy |
| `P29/fig29_torsion_track_ru.png` / `_ru.svg` | — | ⤴ stays upstream |
| `P29/29_torsion_track.py` | `engines/protocolith_plate02_torsion.py` | 🔧 path bridge only |
| `P29/make_fig29.py` | `forges/gyreforge_plate02_torsion.py` | 🔧 path bridge only |
| `P29/research_no29_torsion_track_ru.docx` / `.pdf` | — | ⤴ stays upstream |
| `P30/30_dns_response_spectrum.md` | `plates/plate-03-real-cascade/README.md` | ✅ carried, edited English (all 9 sections, incl. the post-№31 scope block §8) |
| `P30/30_dns_response_spectrum_ru.md` | — | ⤴ stays upstream |
| `P30/p30z_dns_response_spectrum.json` | `plates/plate-03-real-cascade/protocol/real-cascade.protocol.json` | ✅ byte-identical |
| `P30/fig30_dns_response_spectrum.png` / `.svg` | `plates/plate-03-real-cascade/figures/fig-plate03-real-cascade.png` / `.svg` | ✅ byte-identical copy |
| `P30/fig30_dns_response_spectrum_ru.png` / `_ru.svg` | — | ⤴ stays upstream |
| `P30/30_dns_response_spectrum.py` | `engines/protocolith_plate03_cascade.py` | 🔧 path bridge only |
| `P30/make_fig30.py` | `forges/gyreforge_plate03_cascade.py` | 🔧 path bridge only |
| `P30/research_no30_dns_response_spectrum_ru.docx` / `.pdf` | — | ⤴ stays upstream |
| `P31/31_transport_audit.md` | `plates/plate-04-transport-audit/README.md` | ✅ carried, edited English (all 8 sections) |
| `P31/31_transport_audit_ru.md` | — | ⤴ stays upstream |
| `P31/p31a_transport_audit.json` | `plates/plate-04-transport-audit/protocol/transport-audit.protocol.json` | ✅ byte-identical |
| `P31/fig31_transport_audit.png` / `.svg` | `plates/plate-04-transport-audit/figures/fig-plate04-transport-audit.png` / `.svg` | ✅ byte-identical copy |
| `P31/fig31_transport_audit_ru.png` / `_ru.svg` | — | ⤴ stays upstream |
| `P31/31_transport_audit.py` | `engines/protocolith_plate04_transport.py` | 🔧 path bridge only |
| `P31/make_fig31.py` | `forges/gyreforge_plate04_transport.py` | 🔧 path bridge only |
| `P31/research_no31_transport_audit_ru.docx` / `.pdf` | — | ⤴ stays upstream |
| `P32/32_dynamic_brake.md` | `plates/plate-05-dynamical-brake/README.md` | ✅ carried, edited English (all 5 sections) |
| `P32/32_dynamic_brake_ru.md` | — | ⤴ stays upstream |
| `P32/p32b_dynamic_brake.json` | `plates/plate-05-dynamical-brake/protocol/dynamical-brake.protocol.json` | ✅ byte-identical |
| `P32/fig32_dynamic_brake.png` / `.svg` | `plates/plate-05-dynamical-brake/figures/fig-plate05-dynamical-brake.png` / `.svg` | ✅ byte-identical copy |
| `P32/fig32_dynamic_brake_ru.png` / `_ru.svg` | — | ⤴ stays upstream |
| `P32/32_dynamic_brake.py` | `engines/protocolith_plate05_brake.py` | 🔧 path bridge only |
| `P32/make_fig32.py` | `forges/gyreforge_plate05_brake.py` | 🔧 path bridge only |
| `P32/research_no32_dynamic_brake_ru.docx` / `.pdf` | — | ⤴ stays upstream |
| — | `README.md`, `MANIFEST.md`, `brand/*` | ✨ new editorial artifacts of the atlas |

**Legend:** ✅ carried · 🔧 carried with explicitly listed edits · ⤴ intentionally not duplicated (remains in the upstream repository; the atlas is an English edition, the upstream repo keeps every RU twin) · ✨ new.

## 4 · The path bridges (the ONLY script edits)

The producing scripts upstream expect to sit in the module's `code/`
directory (they write to `../data/` and import siblings from their own
directory). In the atlas they live in `engines/` and `forges/`. Exactly
three kinds of edits were applied — no scientific line was touched:

**Engines (`engines/protocolith_plate*.py`):**

1. `OUT_DIR` now defaults to the plate's own `protocol/` folder
   (`plates/plate-XX…/protocol/`); the upstream environment override
   `BB_OUT_DATA` still wins.
2. The protocol JSON is written under its atlas name
   (`response-spectrum.protocol.json`, …). The upstream protocol ID fields
   inside the payloads (`program="p31a_transport_audit"`, `p32b…`) are kept
   verbatim so the atlas protocols remain addressable in the upstream
   `CLAIMS.json` ledger.
3. Pinned upstream sources (`26_lemniscate_track.py`,
   `02_b_response_experiment.py`, `p4_dns_les.py`,
   `30_dns_response_spectrum.py`) are resolved by a small `_pga_dep()`
   helper: `$BB_BRIDGE_CODE` → the engines' own folder → `<atlas>/code/`
   → the parent module's `code/` directory (walking up). The №30 study is
   satisfied by the atlas's own `protocolith_plate03_cascade.py` (alias in
   `_DEP_ALIASES`).
4. №32's DB1 gate reads the №30 protocol read-only — upstream from the
   shared `data/` directory, in the atlas explicitly from
   `plates/plate-03-real-cascade/protocol/real-cascade.protocol.json`.

**Forges (`forges/gyreforge_plate*.py`):** the protocol is read from the
plate's `protocol/` folder; figures are written to the plate's
`figures/` folder (EN) and `figures/ru/` (the RU-labelled variants, kept
for parity with upstream). Drawing code, palette, labels and both language
bundles are byte-for-byte upstream.

**Consequence for re-runs:** a re-run of an atlas engine reproduces the
same numbers and the same gates; the `integrity.sha256_of_code` recorded in
a fresh protocol refers to the atlas script (the atlas edition's own
fingerprint), not to the upstream file — the upstream protocols pinned here
were produced by the upstream scripts and are untouched.

## 5 · Integrity fingerprints (SHA-256)

**Pinned protocols — byte-identical to upstream:**

| protocol | SHA-256 |
|---|---|
| `response-spectrum.protocol.json` | `4efc853e200a458ca9e652bc33662b1ac45062db171a849c2647efa154d9e14b` |
| `frenet-torsion.protocol.json` | `1b62ccd7e1437b2a9635bd604f49981f331910bbdef11d0aeb41e6b233cbb8fd` |
| `real-cascade.protocol.json` | `4f2367c460d75da236ff0ba3b4d6ee177c2fec6e4b84cb69fdcf1a87a776e085` |
| `transport-audit.protocol.json` | `cecbdc8cf0696d04e732cde4b41be2b5ccc821e2c0fe3b75554914dd5540741a` |
| `dynamical-brake.protocol.json` | `576c01cedc7f479a7b38ff5adf96d4b7ac6b4af312306cfda4ace5a64f7c3a0c` |

**Carried figures (EN, byte-identical to upstream):**

| figure | SHA-256 |
|---|---|
| `fig-plate01-response-spectrum.png` | `e5b7f32cb88a62e15e3b31b1171fc6c3dbcf5b61733d4168176b9eb9fd1f6a24` |
| `fig-plate02-frenet-torsion.png` | `14eaed5624068f7b9800eabfed41a8b625d19fe24f2e886aba07201d53068b67` |
| `fig-plate03-real-cascade.png` | `5a00ffe7f815feb8d156afb6bde6f50281d00fa1a929d3a6d8e5fbb84bcace54` |
| `fig-plate04-transport-audit.png` | `2fcf740539138850d77e2a983034a700041d106bca8a9f5ea277e790263e43d0` |
| `fig-plate05-dynamical-brake.png` | `a7101686ae39c082e578840147f63345e638fa7b871771df2d30d86e9e2b52e7` |

(SVG fingerprints of the same five figures and the ten script fingerprints
are recorded in the file system of this atlas; the protocols and PNGs above
are the integrity-critical artifacts.)

## 6 · Editorial notes

* The plate texts are the studies' own English prose, lightly edited:
  section headings normalised (`1 · The question`), the headline tables and
  gate tables carried verbatim, cross-plate links added, reproduction
  blocks rewritten for the atlas paths. Every factual number, gate band,
  verdict, falsifier and scope statement of the sources is present — a
  number-by-number comparison is invited and easy, since the protocols are
  byte-identical.
* The `№` glyph of the module's house style is kept in prose (`№28`) and
  spelled out where fonts may lack it.
* Nothing was "improved away": the honest-calibration notes (Plates II, III,
  IV), the filed gate DB10 (Plate V) and the explicit not-measured scope
  blocks (Plate III §8, Plate IV §1/§6) are carried in full — they are part
  of the scientific result.
