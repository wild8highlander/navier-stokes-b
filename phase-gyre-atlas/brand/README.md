<div align="center">

<img src="../brand/modules/brand-header.svg" alt="brand" width="100%"/>
# 🎨 `brand/` — the Phase-Gyre Atlas brand kit

### **Logo · avatar · animated hero · gyre spinner · 8 sensor decks — the atlas's whole visual system in one folder**

[![Assets](https://img.shields.io/badge/artifacts-9_brand_+_8_sensor_decks-0B0F1A?style=for-the-badge&labelColor=0B0F1A)](#-inventory)
[![Sensors](https://img.shields.io/badge/decks-4_×_RU/EN-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-the-sensor-decks)
[![Language](https://img.shields.io/badge/language-EN_·_RU_twin-3776AB?style=for-the-badge&labelColor=0B0F1A)](README.ru.md)

</div>

---

## 🧭 Inventory

| File | What it is | Where it is used |
|---|---|---|
| [`phase-gyre-atlas-logo.svg`](phase-gyre-atlas-logo.svg) | the logo: five plate arcs around the golden gyre | document headers |
| [`phase-gyre-atlas-hero.svg`](phase-gyre-atlas-hero.svg) | the wide hero banner | [root README](../README.md) |
| [`phase-gyre-atlas-avatar.svg`](phase-gyre-atlas-avatar.svg) | square avatar (repo icon) | repository avatar |
| [`gyre-spinner.gif`](gyre-spinner.gif) | animated spinner: the phase wedge θ running along the plate arcs | [README §5](../README.md#5-the-gallery) |
| [`avatar-512.png`](avatar-512.png) | 512×512 avatar (PNG export) | socials / OG images |
| [`sensors/deck_phases_{ru,en}.png`](sensors/deck_phases_en.png) | the plates sensor deck: the 74-gate ledger on the donuts | [Phases](../Phases/README.md), [RU/P33](../Phases/RU/P33/README.ru.md) |
| [`sensors/deck_cyclone_{ru,en}.png`](sensors/deck_cyclone_en.png) | the cyclone BKM-brake deck: I_BKM suppression, R_ε cost | [Cyclone_3D_lab](../Cyclone_3D_lab/README.md) |
| [`sensors/deck_gyre_{ru,en}.png`](sensors/deck_gyre_en.png) | the field-expedition deck: storms, buoys, 175 years | [GYRE_Research](../GYRE_Research/README.md) |
| [`sensors/deck_bkm_{ru,en}.png`](sensors/deck_bkm_en.png) | the BKM integral deck: I_BKM, Ω_peak, brake kicks | [Pulsed_BKM_study](../Pulsed_BKM_study/README.md) |

## 🌈 Palette

| Token | HEX | Role |
|---|---|---|
| `BB_DEEP` | `#16324F` | body text, dark headings |
| `BB_TEAL` | `#0E6E6E` | Plate Ⅱ, exact shields |
| `BB_VIO` | `#54318C` | Plate Ⅲ, the real cascade |
| `BB_AMB` | `#8A4B08` | Plate Ⅳ, transport |
| `BB_RED` | `#9B2C2C` | Plate Ⅴ, the brake; filed gates |
| `SKY` | `#38BDF8` | Plate Ⅰ; links |
| `GOLD` | `#F7B733` | the gyre; odd channels |
| `GREEN` | `#2EA043` | PASS gates; the pulsed mode |
| `P6` | `#0B7285` | Plate Ⅵ (№33) |
| `P7` | `#862E9C` | Plate Ⅶ (№34) |

Every chart uses the **DejaVu Sans** font (Cyrillic + math, no substitution).

## 🖥 The sensor decks

Each deck is drawn by the folder scripts **from the pinned data only** — no
decorative numbers:

```mermaid
flowchart LR
    P1["pinned protocols<br/>(Phases/*/results/*.json)"] --> G1["deck_phases"]
    P2["dns_summary.json<br/>(Cyclone_3D_lab)"] --> G2["deck_cyclone"]
    P3["real_gyre_summary.json<br/>(GYRE_Research)"] --> G3["deck_gyre"]
    P4["v2_pulsed_summary.csv<br/>(Pulsed_BKM_study)"] --> G4["deck_bkm"]
    G1 & G2 & G3 & G4 --> S["brand/sensors/*_{ru,en}.png"]
```

The rule is the same as for the whole visual system: **every drawn number
comes from a pinned protocol**.

---

<div align="center">

**[↑ Atlas](../README.md)** · [🇷🇺 README_RU](README.ru.md) · [📜 MANIFEST](../MANIFEST.md)

</div>
