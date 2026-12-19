<div align="center">

<img src="figures/bkm-brake-race.gif" alt="The BKM brake race across three regimes" width="72%"/>

# 🌀 Cyclone_3D_lab — 3D DNS of the Cyclone–Anticyclone Dipole with the BKM Phase Gyroscope

### **The Atmospheric Flow Atlas: the constant and pulsed BKM brakes on a rotating atmospheric dipole — `I_BKM −53…−59 %` (const) and `−30…−38 %` (pulsed) at a cost of `R_ε = 7.45–12.52×`**

**Grid `32³` · f-plane · 2/3 dealiasing · RK2 Heun · 9 runs (3 regimes × 3 controls) · video + offline 3D lab**

[![DNS](https://img.shields.io/badge/DNS-32³_·_f--plane_·_RK2_Heun-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-key-results-grid-32³-23-dealiasing-rk2-heun)
[![BKM const](https://img.shields.io/badge/I_BKM_const-−53…−59%25-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-key-results-grid-32³-23-dealiasing-rk2-heun)
[![BKM pulsed](https://img.shields.io/badge/I_BKM_pulsed-−30…−38%25-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-key-results-grid-32³-23-dealiasing-rk2-heun)
[![Price](https://img.shields.io/badge/cost_R_ε-7.45…12.52×-E4572E?style=for-the-badge&labelColor=0B0F1A)](#-honest-limitations)
[![Video](https://img.shields.io/badge/video-1280×720_·_20fps-D9A441?style=for-the-badge&labelColor=0B0F1A)](#-video)
[![Lab](https://img.shields.io/badge/3D_lab-offline_·_no_CDN-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](lab_3d/index_EN.html)
[![RU](https://img.shields.io/badge/Русская_версия-выше-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](README.md)

[⬆ Atlas](../README.md) · [🧲 Pulsed_BKM_study](../Pulsed_BKM_study/README_EN.md) · [📚 Plates](../Phases/README.md) · [🛰 Plate Ⅷ](../GYRE_Research/README.md) · [🎨 Brand decks](../brand/README.md)

</div>

---

> **TL;DR** — 3D direct numerical simulation of a rotating atmospheric dipole — **cyclone (`ζ > 0`) vs anticyclone (`ζ < 0`)** — on an `f`-plane (Northern Hemisphere). The phase gyroscope (deflection of vortex filaments away from the intermediate strain axis `e₂`, local suppression of vortex stretching) runs in two modes: the **constant** brake cuts `I_BKM` by 53–59 % but quenches the core from `t* = 0` at a price of `R_ε = 10.8–12.5×`; the **pulsed** one (window `t* ∈ [0.75, 2.15]`) takes 30–38 % for `R_ε = 7.5–8.6×` — roughly 30 % cheaper.

| | |
|---|---|
| **Grid** | `32³` · 2/3 dealiasing · RK2 Heun · periodic cube `[0, 2π]³` |
| **Regimes** | synoptic (`Ro=0.25, f*=4.00, Re=800`) · extratropical (`0.60, 1.67, 1000`) · tropical core (`1.50, 0.67, 1400`) |
| **Controls** | `ctrl` (control) · `const_bkm` (constant brake) · `pulsed_bkm` (pulsed brake) |
| **Data** | [`data/dns_metrics.csv`](data/README.md) (metric trajectories) · [`data/dns_summary.json`](data/README.md) (summary) · [`data/snapshots_ro06.npz`](data/README.md) (3D snapshots) |
| **Code** | [`src/simulate_dns.py`](src/README.md) (solver) · [`src/make_figures.py`](src/README.md) · [`src/render_video.py`](src/README.md) · [`src/build_lab_3d.py`](src/README.md) |
| **Video** | [`cyclone_anticyclone_dns_3d.mp4`](cyclone_anticyclone_dns_3d.mp4) — 1280×720, 20 fps, rendered directly from the 3D vorticity fields |
| **Lab** | [`lab_3d/index_EN.html`](lab_3d/README.md) — self-contained interactive 3D scene (EN/RU) |
| **Report** | [`reports/cyclone_report_EN.html`](reports/README.md) — static, mobile-first, no JS |

**Contents**

- [The sensor deck](#-the-sensor-deck-and-the-place-in-the-program)
- [Key results](#-key-results-grid-32³-23-dealiasing-rk2-heun)
- [Honest limitations](#-honest-limitations)
- [The brake race (GIF)](#-animation-the-bkm-brake-race)
- [Video](#-video)
- [Package structure](#-package-structure)
- [Reproduction](#️-reproduction)

---

## 🖥 The sensor deck and the place in the program

This laboratory's gauges ([full deck](../brand/sensors/deck_cyclone_en.png)) and its ties to the atlas arc:

![Cyclone_3D_lab sensor deck](../brand/sensors/deck_cyclone_en.png)

```mermaid
flowchart LR
    A["Cyclone_3D_lab<br/>cyclone–anticyclone, f-plane<br/>I_BKM −53…−59 % (const) · −30…−38 % (pulsed)"] --> B["Pulsed_BKM_study<br/>the Re = 500/1000/1600 sweep"]
    B --> C["Plates Ⅵ–Ⅶ<br/>the brake's address (№33) and its reach (№34)"]
    C --> D["Plate Ⅷ<br/>the 100 % measured-data field test"]
    D --> A
    style A fill:#16324F,stroke:#38BDF8,color:#fff
    style D fill:#8A4B08,stroke:#F7B733,color:#fff
```

## 📊 Key results (grid `32³`, 2/3 dealiasing, RK2 Heun)

| Regime (`Ro`, `f*`, `Re`) | Control | `Ω_peak` (Δ%) | `‖ω‖∞^peak` (Δ%) | `I_BKM` (Δ%) | Asymmetry `ζ+/|ζ−|` | Cost `R_ε` |
|---|---|---:|---:|---:|---:|---:|
| 🟦 Synoptic (`0.25`, `4.00`, `800`) | `ctrl` | 3.092 (0%) | 20.272 (0%) | 65.341 (0%) | 1.833 | 1.00× |
| 🟦 Synoptic | `const_bkm` | 1.832 (**−40.7%**) | 12.864 (−36.5%) | 30.695 (**−53.0%**) | 1.509 | 11.57× |
| 🟦 Synoptic | `pulsed_bkm` | 2.035 (−34.2%) | 15.757 (−22.3%) | 45.577 (**−30.3%**) | 1.849 | 8.25× |
| 🟩 Extratropical (`0.60`, `1.67`, `1000`) | `ctrl` | 7.926 (0%) | 29.525 (0%) | 79.323 (0%) | 1.521 | 1.00× |
| 🟩 Extratropical | `const_bkm` | 1.832 (**−76.9%**) | 12.864 (−56.4%) | 34.792 (**−56.1%**) | 1.509 | 10.83× |
| 🟩 Extratropical | `pulsed_bkm` | 2.696 (−66.0%) | 18.581 (−37.1%) | 52.985 (**−33.2%**) | 1.821 | 7.45× |
| 🟥 Tropical core (`1.50`, `0.67`, `1400`) | `ctrl` | 12.694 (0%) | 34.546 (0%) | 86.252 (0%) | 1.547 | 1.00× |
| 🟥 Tropical core | `const_bkm` | 1.832 (**−85.6%**) | 12.864 (−62.8%) | 35.154 (**−59.2%**) | 1.509 | 12.52× |
| 🟥 Tropical core | `pulsed_bkm` | 3.956 (−68.8%) | 22.837 (−33.9%) | 53.060 (**−38.5%**) | 1.536 | 8.57× |

> **How to read the table.** `I_BKM` is the time integral of the vorticity supremum, the central quantity of the **Beale–Kato–Majda criterion**: its unbounded growth is the only known route to blow-up of smooth 3D Navier–Stokes solutions. Cutting the integral moves the trajectory away from the blow-up boundary. `R_ε` is the cumulative dissipation against the control — the price of braking.

## ⚠️ Honest limitations

1. `const_bkm` suppresses `I_BKM` by 53–59%, but instantly quenches the core with `t* = 0` at the price of enormous cumulative dissipation (`R_ε = 10.8–12.5×`).
2. `pulsed_bkm` (window `t* ∈ [0.75, 2.15]`) saves ~30% of the energy expenditure (`R_ε = 7.5–8.6×`) while reducing `I_BKM` by 30–38%; however, at `Ro = 0.25` and `0.60` it slightly increases the peak cyclone-to-anticyclone asymmetry (`1.85` and `1.82`), because the cyclone manages to intensify before the gate switches on.
3. Reference empirical scales (Coriolis parameters, vortex asymmetry, wind speeds) are taken from published studies; the 3D fields are obtained by numerical simulation on a dimensionless periodic cube `[0, 2π]³`.

## 🎬 Animation: the BKM brake race

![The BKM brake race across three regimes](figures/bkm-brake-race.gif)

The final ledger of `I_BKM` — the time integral of the vorticity supremum (the BKM criterion) — for three regimes and three controls: the bars grow to the values of `data/dns_metrics.csv`, the labels are the shift against the control. The constant brake cuts the integral deepest; the pulsed one lands in the same class of effect at a lower dissipation cost `R_ε`.

## 📺 Video

The ready-made clip comparing `ctrl` vs `const_bkm` is rendered **directly from the 3D vorticity fields** (not from illustrations), grid `32³`, `1280×720`, 20 fps:

<table><tr><td width="50%">

**[`cyclone_anticyclone_dns_3d.mp4`](cyclone_anticyclone_dns_3d.mp4)**

3D DNS of the cyclone–anticyclone dipole on the f-plane: evolution of the vorticity field `|ω(x,y,z,t)|` under the control and under the constant BKM brake. Copy in the [atlas media library](../media/cyclone_anticyclone_dns_3d.mp4).

</td><td width="50%">

**[`lab_3d/index_EN.html`](lab_3d/README.md)** — the interactive version

The self-contained 3D lab (no CDN, no build step): orbit the scene, toggle visualization layers, the `e₂` axis, compare `ctrl` vs `const_bkm`. Just open the file in a browser.

</td></tr></table>

## 🗂 Package structure

| 📁 section | 📖 README | what is inside |
|---|---|---|
| [`src/`](src/README.md) | [→](src/README.md) | `simulate_dns.py` — 3D pseudospectral NS solver with Coriolis and the phase gyroscope · `make_figures.py` · `render_video.py` · `build_lab_3d.py` |
| [`data/`](data/README.md) | [→](data/README.md) | `dns_metrics.csv` — metric trajectories of 9 runs · `dns_summary.json` — summary · `snapshots_ro06.npz` — 3D snapshots |
| [`figures/`](figures/README.md) | [→](figures/README.md) | 4 PNG plots + the "BKM brake race" GIF |
| [`reports/`](reports/README.md) | [→](reports/README.md) | `cyclone_report_EN.html` (EN) + `cyclone_report.html` (RU) — static reports |
| [`lab_3d/`](lab_3d/README.md) | [→](lab_3d/README.md) | `index_EN.html` (EN) + `index.html` (RU) — the self-contained 3D lab |
| root | — | `cyclone_anticyclone_dns_3d.mp4` · `requirements.txt` · `README.md`/`README_EN.md` |

## ⚙️ Reproduction

```bash
pip install -r requirements.txt
python3 src/simulate_dns.py      # 9 runs: 3 regimes × 3 controls
python3 src/make_figures.py      # 4 plots into figures/
python3 src/render_video.py      # the 1280×720 video from the 3D fields
python3 src/build_lab_3d.py      # assembling the offline 3D lab
```

<details>
<summary><b>🔬 The operator's physics — what the phase gyroscope actually does</b></summary>
<br>

The phase gyroscope is the pointwise Rodrigues rotation `B_θ[u]` about the **local vorticity axis** `ω̂(x)` by the phase angle `θ_b = arcsin b ≈ 3.5765°`, where `b = 1/(4π + 2√3) = 0.062381` is the universal polarization correction:

- the velocity component along `ω̂` is untouched — the rotation lives entirely in `u⊥`;
- the rotation axis coincides with the vorticity axis ⇒ vortex stretching `ω·∇u` is locally suppressed;
- in brake mode the vortex filaments are deflected away from the intermediate strain axis `e₂` — the very direction along which the flow stretches vorticity.

Modes: `const_bkm` — the rotation is always on; `pulsed_bkm` — only inside the window `t* ∈ [0.75, 2.15]`, when `I_BKM` grows faster than the threshold.

</details>

---

<div align="center">

**The atlas arc:** [Cyclone_3D_lab · you are here] → [Pulsed_BKM_study](../Pulsed_BKM_study/README_EN.md) → [Plates Ⅵ–Ⅶ](../Phases/README.md) → [Plate Ⅷ — real field data](../GYRE_Research/README.md)

[⬆ Root README](../README.md) · [🇬🇧 EN](README_EN.md) · [🇷🇺 RU](README.md)

</div>
