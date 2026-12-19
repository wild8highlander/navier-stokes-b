<div align="center">

# 📚 `docs/` — the atlas's own documentation

### **Two language trees, one layout everywhere: `RU/` (the upstream twins, restructured) and `EN/` (the pure-English edition) — each folder self-contained: study · pinned protocol · figures · its own generators · the atlas's visual suite**

[⬆ Atlas README](../README.md) · [📜 MANIFEST](../MANIFEST.md)

[![EN tree](https://img.shields.io/badge/EN-docs%2FEN%2FP28EN…P32EN-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-the-map)
[![RU tree](https://img.shields.io/badge/RU-docs%2FRU%2FP28…P32-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](#-the-map)
[![Gates](https://img.shields.io/badge/gates_54-53_pass_·_1_filed_·_0_failed-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-the-map)
[![Visual](https://img.shields.io/badge/animations-12_GIFs_·_14_renders_·_20_pack_charts-D9A441?style=for-the-badge&labelColor=0B0F1A)](#-the-visual-suite)

</div>

---

## 🧭 The map

| EN folder | RU twin | Plate · study | Headline verdict | Gates |
|---|---|---|---|---|
| [`EN/P28EN/`](EN/P28EN/README.md) | [`RU/P28/`](RU/P28/results/28_response_spectrum_ru.md) | **Ⅰ** · №28 — the response spectrum | 2 exact shields + 1 near-shield + 1 cubic channel; Beltrami no-go | ✅ 14/14 |
| [`EN/P29EN/`](EN/P29EN/README.md) | [`RU/P29/`](RU/P29/results/29_torsion_track_ru.md) | **Ⅱ** · №29 — the Frenet torsion track | **YES** — exact to `8.9·10⁻¹⁶`; no new leak | ✅ 7/7 |
| [`EN/P30EN/`](EN/P30EN/README.md) | [`RU/P30/`](RU/P30/results/30_dns_response_spectrum_ru.md) | **Ⅲ** · №30 — the real cascade | exact shields survive; the enstrophy near-shield **BREAKS** (`−0.289`, 24/24) | ✅ 11/11 |
| [`EN/P31EN/`](EN/P31EN/README.md) | [`RU/P31/`](RU/P31/results/31_transport_audit_ru.md) | **Ⅳ** · №31 — the transport audit | core flux `−1.52 %` at `θ_b`, odd, brake-signed | ✅ 10/10 |
| [`EN/P32EN/`](EN/P32EN/README.md) | [`RU/P32/`](RU/P32/results/32_dynamic_brake_ru.md) | **Ⅴ** · №32 — the dynamical brake | `Δε_odd = −1.80 %`, energy retained `+0.11 %`, 40× over floor | ✅ 11/12 · 🗂 DB10 filed |

**The same layout in both trees** — the RU side follows the module's own
folder pattern (`code/` · `graphics/` · `results/` + the formatted
DOCX/PDF at the root), the EN side keeps the study text as the folder's
`README.md` front door:

```text
docs/
├── README.md                      this map
├── EN/P28EN … P32EN/              the pure-English edition
│   ├── README.md                  the study (front door: TL;DR, badges, TOC, visual suite)
│   ├── code/                      protocolith engine · gyreforge forge · animator · visual pack
│   ├── graphics/                  the study figure · pack-*.png/svg · animations/*.gif · renders/*.png
│   └── results/                   the pinned protocol JSON (SHA-256, byte-identical upstream)
└── RU/P28 … P32/                  the upstream twins, same pattern
    ├── code/  graphics/  results/ scripts · figures (EN+RU) · study texts + protocol
    └── research_no<N>_…_ru.docx/.pdf   the formatted RU twins
```

The whole atlas as a mindmap:

```mermaid
mindmap
  root((Phase-Gyre<br>Atlas))
    RU tree · upstream twins
      P28 the response spectrum
      P29 the torsion track
      P30 the real cascade
      P31 the transport audit
      P32 the dynamical brake
    EN tree · pure English
      P28EN Plate Ⅰ
      P29EN Plate Ⅱ
      P30EN Plate Ⅲ
      P31EN Plate Ⅳ
      P32EN Plate Ⅴ
    the visual suite
      12 animated GIFs
      14 static 3-D renders
      20 visual-pack charts
    the arc
      geometry №28 №29
      reality №30
      transport №31
      dynamics №32
```

The dependency chain of the five studies:

```mermaid
flowchart LR
    A["EN/P28EN · №28<br>the response spectrum<br>(synthetic fields)"]
    B["EN/P29EN · №29<br>the Frenet torsion track<br>(wave device)"]
    C["EN/P30EN · №30<br>the real cascade<br>(pinned P4 DNS)"]
    D["EN/P31EN · №31<br>the transport audit<br>(probe level)"]
    E["EN/P32EN · №32<br>the dynamical brake<br>(twin evolution)"]
    A -- "is the near-shield universal?" --> C
    B -- "exact-tracking language" --> C
    C -- "sensitivity is not braking" --> D
    D -- "probe brake-sign −1.52 %" --> E
    E -- "R13b executed" --> F["the brake is real,<br>odd, mirror-symmetric,<br>40× specific"]
```

## 🎬 The visual suite

New editorial artifacts of the atlas (marked ✨ in the
[MANIFEST](../MANIFEST.md)) — every number drawn is the pinned protocol's,
and the 3-D fields are the studies' own objects (the №28 analytic fields;
the №30 isosurfaces are the **real pinned P4 cascade**, 48³, seed 424242):

| folder | animation | what it shows |
|---|---|---|
| `EN/P28EN/graphics/animations/` | `field-abc-beltrami.gif` · `field-taylor-green.gif` | the study's own synthetic fields, rotating 3-D isosurfaces |
| `EN/P29EN/graphics/animations/` | `frenet-trihedron.gif` | the pinned helix (κ=0.8, τ=0.4) with the moving T·N·B trihedron |
| `EN/P30EN/graphics/animations/` | `real-cascade-turbulence.gif` | **the real cascade** — vorticity isosurfaces, six snapshots of the audited window |
| `EN/P31EN/graphics/animations/` | `response-surface_en.gif` (+ `_ru`) | the measured response surface ΔΠ_core(θ, t) |
| `EN/P32EN/graphics/animations/` | `brake-twins_en.gif` (+ `_ru`) | the twins' dissipation ledger diverging |
| `RU/P28…P32/graphics/animations/` | the language-neutral twins of the above | the RU tree carries the same renders |

Every EN folder also carries `graphics/pack-*_{A,B}.{png,svg}` (the
at-a-glance chart + the gate ledger, EN and RU labels) and
`graphics/renders/*.png` (static 3-D stills). Regenerate everything:

```bash
python3 phase-gyre-atlas/docs/EN/P28EN/code/animator_plate01_spectrum.py   # + 02…05
python3 phase-gyre-atlas/docs/EN/P28EN/code/visualpack_plate01_spectrum.py # + 02…05
```

The №30 animator reads the cached pinned fields
(`scripts/build_p4_field_cache.py` in the build kit re-runs the exact
pinned trajectory: 1600 spin-up steps + the audited snapshot window).

## ➕ Reproduction, one folder at a time

```bash
python3 phase-gyre-atlas/docs/EN/P28EN/code/protocolith_plate01_spectrum.py   # №28 — fast audit
python3 phase-gyre-atlas/docs/EN/P29EN/code/protocolith_plate02_torsion.py     # №29 — ~77 s
python3 phase-gyre-atlas/docs/EN/P30EN/code/protocolith_plate03_cascade.py    # №30 — ~7 min (pinned DNS)
python3 phase-gyre-atlas/docs/EN/P31EN/code/protocolith_plate04_transport.py  # №31 — ~6 min (pinned DNS)
python3 phase-gyre-atlas/docs/EN/P32EN/code/protocolith_plate05_brake.py      # №32 — twin evolution

python3 phase-gyre-atlas/docs/EN/P28EN/code/gyreforge_plate01_spectrum.py     # redraw any figure
```

Every rerun is bitwise (gates R10 / T7 / RS11 / TN10 / DB2). Nothing of
the upstream repo was moved or deleted — see the
[MANIFEST](../MANIFEST.md) for the full carry-over ledger.
