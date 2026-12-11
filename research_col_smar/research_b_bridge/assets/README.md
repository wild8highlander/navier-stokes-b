<div align="center">

# 🖼️ `assets/` — the visual layer

### **80 figures + 42 animations + the branding kit — every pixel computed from the pinned protocols**

[⬆ parent README](../README.md) · **English** · [🇷🇺 русский набор →](ru/) · [the generators →](../code/)

[![Figures](https://img.shields.io/badge/figures-20_studies_×_PNG+SVG_×_EN/RU-7B2FF7?style=flat-square&labelColor=0B0F1A)](#-the-layout)
[![GIFs](https://img.shields.io/badge/animations-40_study_GIFs_·_2_hero-E4572E?style=flat-square&labelColor=0B0F1A)](#-the-layout)
[![Determinism](https://img.shields.io/badge/generation-pure_function_of_data-3FB950?style=flat-square&labelColor=0B0F1A)](#-how-these-are-made)

</div>

---

## 🗂️ The layout

```text
assets/
├── fig1_selection_rules.png/.svg      ← №2  … one pair per study, EN labels
│   …                                     (fig1–fig20 = studies №2–№18 + №1 audit)
├── gif1_dns_vorticity.gif             ← the v1 animation layer (gif1–gif12)
│   …                                     (gif1–gif6 incl. the DNS-trajectory layer,
│                                      gif7–gif12 the campaign layer)
├── gif13_master_dial.gif              ← the v2 animation layer (gif13–gif20)
│   …                                     (data-only: reads the pinned JSONs, no DNS)
├── branding/                          ← the neon purple-amber identity kit:
│   ├── logo.svg / logo.png            ← the vector + raster logo
│   ├── avatar.png                     ← the 256×256 avatar mark
│   ├── banner.png                     ← the 1600×400 hero banner (README header)
│   ├── social_preview.png             ← the 1280×640 GitHub social card
│   └── hero.gif / hero_ru.gif         ← the animated hero loops (EN / RU)
└── ru/                                ← every figure + animation with RU labels
```

## ⚙️ How these are made

| Layer | Script | Inputs | DNS re-run | Determinism |
|---|---|---|---|---|
| figures fig1–fig20 | `code/make_figures.py` | `data/*.json` | never | pure function of the protocols (tested) |
| gifs gif1–gif12 | `code/make_gifs.py` | `data/*.json` + the pinned trajectory | yes (seed 424242 replay) | bitwise in the producing environment |
| gifs gif13–gif20 | `code/make_gifs_v2.py` | `data/*.json` | never | pure function of the protocols |
| branding kit | `scripts`-generated during the v4.1 maintenance pass | pinned constants only | — | fixed seed 20261210 |

All layers re-assert `b = 1/(4π+2√3)` against every protocol at startup and
add **no numbers of their own**.

## 🔁 Regenerating

```bash
cd research_b_bridge
make figures                    # fig1–fig20 (EN + RU)
cd code && python3 make_gifs_v2.py    # gif13–gif20 (seconds, data-only)
cd code && python3 make_gifs.py       # gif1–gif12 (includes the DNS replay, minutes)
```

## 🎨 The branding kit

The identity follows the **physics-neon** palette: deep-space background
`#0B0F1A`, purple `#7B2FF7` → amber `#F7B733` gradient, cyan `#38E8FF` for
the phase vector, pink `#B24BF3` accents. The mark combines the phase dial
(the rotating vector at `θ_b`), the double-bridge waves (two routes) and the
vortex spiral (the cascade). `logo.svg` is the source of truth; the rasters
are derived.
