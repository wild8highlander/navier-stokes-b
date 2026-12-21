<div align="center">

<img src="../brand/modules/phases-header.svg" alt="phases" width="100%"/>
# 📚 `Phases/` — the atlas's plate documentation

### **Two language trees, one layout everywhere: `RU/` (the upstream twins, restructured) and `EN/` (the pure-English collection) — each folder self-contained: study · pinned protocol · figures · its own generators · the atlas's visual suite**

[⬆ Atlas README](../README.md) · [📜 MANIFEST](../MANIFEST.md)

[![EN tree](https://img.shields.io/badge/EN-Phases%2FEN%2FP28EN…P34EN-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-the-map)
[![RU tree](https://img.shields.io/badge/RU-Phases%2FRU%2FP28…P34-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](#-the-map)
[![Gates](https://img.shields.io/badge/gates_74-71_pass_·_3_filed_·_0_failed-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-the-map)
[![Visual](https://img.shields.io/badge/animations-24_GIFs_·_18_renders_·_28_pack_charts_·_8_sensor_decks-D9A441?style=for-the-badge&labelColor=0B0F1A)](#-the-visual-suite)

</div>

---

## 🧭 The map

| EN folder | RU twin | Plate · study | Headline verdict | Gates |
|---|---|---|---|---|
| [`EN/P28EN/`](EN/P28EN/README.md) | [`RU/P28/`](RU/P28/README.ru.md) | **Ⅰ** · №28 — the response spectrum | 2 exact shields + 1 near-shield + 1 cubic channel; Beltrami no-go | ✅ 14/14 |
| [`EN/P29EN/`](EN/P29EN/README.md) | [`RU/P29/`](RU/P29/README.ru.md) | **Ⅱ** · №29 — the Frenet torsion track | **YES** — exact to `8.9·10⁻¹⁶`; no new leak | ✅ 7/7 |
| [`EN/P30EN/`](EN/P30EN/README.md) | [`RU/P30/`](RU/P30/README.ru.md) | **Ⅲ** · №30 — the real cascade | exact shields survive; the enstrophy near-shield **BREAKS** (`−0.289`, 24/24) | ✅ 11/11 |
| [`EN/P31EN/`](EN/P31EN/README.md) | [`RU/P31/`](RU/P31/README.ru.md) | **Ⅳ** · №31 — the transport audit | core flux `−1.52 %` at `θ_b`, odd, brake-signed | ✅ 10/10 |
| [`EN/P32EN/`](EN/P32EN/README.md) | [`RU/P32/`](RU/P32/README.ru.md) | **Ⅴ** · №32 — the dynamical brake | `Δε_odd = −1.80 %`, energy retained `+0.11 %`, 40× over floor | ✅ 11/12 · 🗂 DB10 filed |
| [`EN/P33EN/`](EN/P33EN/README.md) | [`RU/P33/`](RU/P33/README.ru.md) | **Ⅵ** · №33 — projection tomography & the gyre flow | **R14d CLOSED** (`99.87 %` Q-carried); energy exact `2.7·10⁻¹⁶`; coherence `19.46×`; `sol −0.52 %` vs `raw +8.23 %` | ✅ 8/10 · 🗂 PL7·PL8 |
| [`EN/P34EN/`](EN/P34EN/README.md) | [`RU/P34/`](RU/P34/README.ru.md) | **Ⅶ** · №34 — the creative atlas | band-pass LES `99.953 %` energy kept; Taylor–Green peak `−3.78 %`; `\|Ω₁/Ω₀\| ∝ Reλ^(−0.085)`; holonomy `θ^1.840` | ✅ 5/5 measured |
| [`GYRE_Research/`](../GYRE_Research/README.md) | [`GYRE_Research/README.ru.md`](../GYRE_Research/README.ru.md) | **Ⅷ** · №35 — the real gyre (field data) | 175 y of tracks · buoy encounters · 78 y of SLP: the indicators hold in the measured atmosphere | ✅ 10/10 |

**The same layout in both trees** — the RU side follows the module's own
folder pattern (`code/` · `graphics/` · `results/` + the formatted
DOCX/PDF at the root), the EN side keeps the study text as the folder's
`README.md` front door:

```text
Phases/
├── README.md                      this map
├── EN/P28EN … P34EN/              the English collection
│   ├── README.md                  the study (front door: TL;DR, badges, TOC, visual suite)
│   ├── code/                      protocolith engine · visual pack · animator (Ⅵ–Ⅶ: no forge)
│   ├── graphics/                  the study figure · pack-*.png/svg · animations/*.gif · renders/*.png
│   └── results/                   the pinned protocol JSON (SHA-256, byte-identical upstream)
└── RU/P28 … P34/                  the RU twins of all seven plates — front door `README.ru.md`
    ├── code/  graphics/  results/ scripts · figures (EN+RU) · study texts + protocol
    └── research_no<N>_…_ru.docx/.pdf   the formatted RU twins
```

The whole atlas as a mindmap:

```mermaid
mindmap
  root((Phase-Gyre<br>Atlas))
    RU tree · twins
      P28 the response spectrum
      P29 the torsion track
      P30 the real cascade
      P31 the transport audit
      P32 the dynamical brake
      P33 the tomography twin
      P34 the creative-atlas twin
    EN tree · the English collection
      P28EN Plate Ⅰ
      P29EN Plate Ⅱ
      P30EN Plate Ⅲ
      P31EN Plate Ⅳ
      P32EN Plate Ⅴ
      P33EN Plate Ⅵ
      P34EN Plate Ⅶ
    the visual suite
      28 animated GIFs
      22 static 3-D renders
      28 visual-pack charts
      8 sensor decks
    the arc
      geometry №28 №29
      reality №30
      transport №31
      dynamics №32
      mechanism №33 №34
      weather №35
```

The dependency chain of the five studies:

```mermaid
flowchart LR
    A["EN/P28EN · №28<br>the response spectrum<br>(synthetic fields)"]
    B["EN/P29EN · №29<br>the Frenet torsion track<br>(wave device)"]
    C["EN/P30EN · №30<br>the real cascade<br>(pinned P4 DNS)"]
    D["EN/P31EN · №31<br>the transport audit<br>(probe level)"]
    E["EN/P32EN · №32<br>the dynamical brake<br>(twin evolution)"]
    F["EN/P33EN · №33<br>projection tomography<br>the δ-scan & the gyre flow"]
    G["EN/P34EN · №34<br>the creative atlas<br>LES · TG · Reλ · holonomy"]
    A -- "is the near-shield universal?" --> C
    B -- "exact-tracking language" --> C
    C -- "sensitivity is not braking" --> D
    D -- "probe brake-sign −1.52 %" --> E
    E -- "R14d: who carries the Germano shift?" --> F
    F -- "the brake's address + the everywhere-defined operator" --> G
    G --> H["the brake is real, odd, mirror-symmetric,<br>40× specific — R14d closed,<br>and field-tested on Plate Ⅷ"]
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
| `EN/P33EN/graphics/animations/` | `proj-tomography_en.gif` · `delta-scan_en.gif` · `twins-evolution_en.gif` | the α-tomography building the linear shift · the δ-marker sweep · the twins diverging |
| Ⅵ · №33 | ![the gate gauge scoring PL1–PL10](EN/P33EN/graphics/animations/gates-gauge.gif) | the gate gauge of Plate Ⅵ |
| `EN/P34EN/graphics/animations/` | `bandpass-les_en.gif` · `tg-taming_en.gif` · `holonomy-rescaling_en.gif` | the band sweeping the spectrum · the four TG arms · the two power laws in log–log |
| Ⅶ · №34 | ![the adaptive brake taming the Taylor–Green peak](EN/P34EN/graphics/animations/adaptive-brake.gif) | the adaptive brake of Plate Ⅶ |
| `RU/P28…P34/graphics/animations/` | the language twins of the above (RU-labelled charts in every plate) | the RU tree carries the same renders + RU-label charts, every folder with its own `README.ru.md` |

Every EN folder also carries `graphics/pack-*_{A,B}.{png,svg}` (the
at-a-glance chart + the gate ledger, EN and RU labels) and
`graphics/renders/*.png` (static 3-D stills). Regenerate everything:

```bash
python3 phase-gyre-atlas/Phases/EN/P28EN/code/animator_plate01_spectrum.py   # + 02…05
python3 phase-gyre-atlas/Phases/EN/P28EN/code/visualpack_plate01_spectrum.py # + 02…05
```

The №30 animator reads the cached pinned fields
(`scripts/build_p4_field_cache.py` in the build kit re-runs the exact
pinned trajectory: 1600 spin-up steps + the audited snapshot window).

## ➕ Reproduction, one folder at a time

```bash
python3 phase-gyre-atlas/Phases/EN/P28EN/code/protocolith_plate01_spectrum.py   # №28 — fast audit
python3 phase-gyre-atlas/Phases/EN/P29EN/code/protocolith_plate02_torsion.py     # №29 — ~77 s
python3 phase-gyre-atlas/Phases/EN/P30EN/code/protocolith_plate03_cascade.py    # №30 — ~7 min (pinned DNS)
python3 phase-gyre-atlas/Phases/EN/P31EN/code/protocolith_plate04_transport.py  # №31 — ~6 min (pinned DNS)
python3 phase-gyre-atlas/Phases/EN/P32EN/code/protocolith_plate05_brake.py      # №32 — twin evolution

python3 phase-gyre-atlas/Phases/EN/P28EN/code/gyreforge_plate01_spectrum.py     # redraw any figure
```

Every rerun is bitwise (gates R10 / T7 / RS11 / TN10 / DB2; Plates Ⅵ–Ⅶ are
RNG-free, protocol-driven draws). Nothing of the upstream repo was moved or
deleted — see the [MANIFEST](../MANIFEST.md) for the full carry-over ledger.
