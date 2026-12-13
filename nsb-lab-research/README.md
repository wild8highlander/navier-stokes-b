<p align="center">
  <img src="assets/brand/header_research.svg" alt="research laboratory waveform" width="100%"/>
</p>

<div align="center">

Navigation: [repository root](../README.md) · [multilang b-Lab](../nsb-lab-multilang/README.md) · [IPL-RP-1.0 license](../LICENSE.md)

</div>

<img src="assets/logo.png" width="150" alt="b-volume research logo"/>

# The b-Correction & the Vortex Volume
### The b-correction and vortex volume — quantitative research for [navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b)

**What volume of water corresponds to ONE b-correction?**
One vortex — one correction. Merging vortices add their corrections.
Anti-parallel vortices annihilate them. And it all scales with the volume
of the liquid — this repository turns that hypothesis into a verified,
deterministic, two-language numerical theory.

![banner](assets/banner.png)

![status](https://img.shields.io/badge/experiments-12%2F12%20PASS-2ea043?style=flat-square)
![python](https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![julia](https://img.shields.io/badge/julia-1.10-9558B2?style=flat-square&logo=julia)
![deps](https://img.shields.io/badge/dependencies-numpy%20%2B%20matplotlib-blue?style=flat-square)
![determinism](https://img.shields.io/badge/deterministic-seed%2020260103-8b8881?style=flat-square)
[![license](https://img.shields.io/badge/License-IPL--RP--1.0-red?style=flat-square)](../LICENSE.md)

**PDF + DOCX monographs in Russian and English** · 13 publication-grade
figures · an extended cross-check battery H/I/J/K · the dynamic Hou–Luo
annihilation experiment · the `Q/(θ_b·B)` monitor built into the
the Navier–Stokes b-Lab audit.

</div>

---

## 📁 Repository map

| Folder | Contents |
|---|---|
| [`research/`] | The experiment suite: base series `T A B C D E G F` + extended battery `H I J K`, Python + Julia mirror, full summaries |
| [`research/figures/`] | All 13 figures (English, titled) + [`figures/ru/`] (Russian, caption-ready for print) |
| [`monographs/`] | **RU monograph (PDF + DOCX)** and **EN monograph (PDF + DOCX)** — the complete theory |
| [`lab-monitor/`] | The `Q/(θ_b·B)` monitor as merged into the b-Lab audit (Python + Julia snippets) |
| [`assets/`] | Logo, hero banner, and the script that draws them |

---

## 🧭 The idea in one minute

<p align="center">
  <img src="assets/brand/chaos_order_animated.svg" alt="chaotic streamlines stabilizing into ordered vortex rings" width="100%"/>
</p>

The [b-Lab](https://github.com/wild8highlander/navier-stokes-b) defines the
**b-correction** as a pure mathematical angle:

```text
b      = 1 / (4π + 2√3)          = 0.062381194…
θ_b    = arcsin(b)               = 0.062421724 rad = 3.5765°
axis   n_b = (0.3, −0.5, 0.8124)
```

applied as a **pointwise rotation** of the velocity field, followed by the
Leray re-projection. Everything the standard audit measures is
dimensionless — while water obviously occupies a **volume**. The author's
hypothesis:

> **One water vortex carries one b-correction of its own. When vortices
> merge, their corrections add up — toward infinity. The correction is
> therefore directly tied to the volume of the liquid.**

This repository **proves the mechanism and measures the constant**:

| Question | Answer | Verified by |
|---|---|---|
| Where does the correction «live»? | On **vorticity**, not on volume as such: the kick injects `div(R_b u) = +sin θ_b·(n_b·ω) + (1−cos θ_b)·(n_b·∇)(n_b·u)` — an **exact** identity | Exp H: pointwise regression **R² = 1.00000000** on 5 states |
| What is «one correction»? | The flux of one kick, **Q_b = θ_b·B**, where **B = ∫\|n_b·ω\|dV** is the *b-charge* — the vorticity-weighted («rotating») volume | Exp T, A, H |
| **Which volume is one correction?** | At unit vorticity: **V₁ = 4π + 2√3 ≈ 16.03** code units = **6.46% of the periodic box**. In real water the volume carries a CHARGE: **W = 2𝔅/ω_ref** (per unit b-charge that is 2/ω_ref — a time), or dimension-free **V_b^phys = (4π+2√3)·(ν/ω_ref)^{3/2}** — from millilitres (tea) to thousands of m³ (a hurricane eyewall); see §6.5 of the research note (dimensional audit) | Exp C, F, J |
| Do merged vortices add corrections? | **Yes** — the b-charge is additive in N (R² = 0.99999) | Exp A |
| When do corrections cancel? | **Anti-parallel** merging annihilates the charge 2 → 0; co-rotating merging keeps it | Exp D, K |
| Does it hold in dynamics? | Yes: Hou–Luo dipole keeps **28.8%** of B while the identical co-rotating pair keeps **63.0%** over the same horizon; the 2-D monitor equals the exact theory **1.230116** (m_abs = b/(θ_b·√0.66) = 1.2301157) to six digits at every sample time | Exp K |

---

## 🧪 Twelve experiments — all PASS

<p align="center">
  <img src="assets/charts/chart_scoreboard.png" alt="scoreboard" width="100%"/>
</p>

| # | Exp | Verifies | Key result | Status |
|---|-----|----------|------------|--------|
| 1 | **T** | div-injection, exact identity | slope +1.00000000, R² = 1.00000000 | ✅ |
| 2 | **A** | additivity in N merged rings | Q/N = 0.08896 (theory 0.08735), R² = 0.99999 | ✅ |
| 3 | **B** | L¹ orientation algebra | f_plane errors 1.4–3.2% → halved for a half-kick | ✅ |
| 4 | **C** | volume scans | slope θ_b·ω₀: 0.04751 / 0.04634, R² = 0.99985 | ✅ |
| 5 | **D** | merging vs annihilation | co-pair additive; anti-pair 2 → 0 | ✅ |
| 6 | **E** | free decay of 8 rings | B(T)/B(0) = 0.983 over T = 2.0 | ✅ |
| 7 | **G** | composition on SO(3) | Θ = N·θ_b aligned; Θ_rms = √N·θ_b random (MC) | ✅ |
| 8 | **F** | Kolmogorov bridge to water | η = 10 µm … 84 µm; V₁ = 4.2·10⁻¹⁵ … 2.5·10⁻¹² m³ (min at the tap pipe) | ✅ |
| 9 | **H** | **cross channels** (velocity vs vorticity) | exact identity R² = 1.00000000; \|m − sin θ/θ\| ≤ tan(θ/2)·D(u) — inside everywhere | ✅ |
| 10 | **I** | resolution convergence n = 32→96 | err(B): 13.1% → 0.20% monotone; err(Q_pred) ≤ 0.014% | ✅ |
| 11 | **J** | volume anchors & grid invariance | b-charge = **projected** tube volume (≤ 0.002%); n48/n64 invariance 0.13% | ✅ |
| 12 | **K** | **Hou–Luo dynamic annihilation** (2-D) | identities dE/dt = −νΩ′, dΩ′/dt = −2νP at R² = 1.000000; monitor = theory to 6 digits | ✅ |

Every experiment is **deterministic** (seed `20260103`), needs only
`numpy + matplotlib`, and the key states are duplicated by a **Julia
mirror** — the Taylor–Green b-charge `B = 118.638640` agrees across both
implementations.

---

## 🖼 Figure gallery

| | |
|---|---|
| ![theorem](research/figures/fig1_theorem.png) | ![additivity](research/figures/fig2_nscan.png) |
| **Fig. 1** — the div-injection theorem | **Fig. 2** — additivity in the number of merged rings |
| ![annihilation](research/figures/fig5_annihilation.png) | ![houluo](research/figures/fig12_houluo.png) |
| **Fig. 5** — co-rotating vs anti-parallel merging | **Fig. 12** — Hou–Luo dynamic annihilation |
| ![fields](research/figures/fig13_houluo_fields.png) | ![anchors](research/figures/fig11_anchors.png) |
| **Fig. 13** — the vorticity fields of exp. K | **Fig. 11** — volume anchors in four real flows |

*(13 figures total — see [`research/figures/`].)*

---

## 📚 The monographs

The complete theory — derivations, all twelve experiments, the
limitations-turned-into-checks chapter, the Kolmogorov bridge and the
master table of numbers — is available as two full monographs:

| Language | PDF | DOCX |
|---|---|---|
| 🇷🇺 Russian | [`monographs/RU/Монография_Поправка_б_и_объём_вихря_RU.pdf`](monographs/RU/Монография_Поправка_б_и_объём_вихря_RU.pdf) | [`Монография_..._RU.docx`](monographs/RU/Монография_Поправка_б_и_объём_вихря_RU.docx) |
| 🇬🇧 English | [`monographs/EN/Monograph_b_correction_and_vortex_volume_EN.pdf`](monographs/EN/Monograph_b_correction_and_vortex_volume_EN.pdf) | [`Monograph_..._EN.docx`](monographs/EN/Monograph_b_correction_and_vortex_volume_EN.docx) |

Each monograph: dark scholarly cover, clickable TOC, 13 chapters +
2 appendices, 13 figures, 11 tables, and the *same* verified numbers as
this README.

---

## ⚡ Quick start

```bash
# base series T/A/B/C/D/E/G/F  (~4 min, 8 figures)
python3 research/b_volume_experiment.py --lang en --outdir out_en

# extended battery H/I/J/K — incl. the Hou–Luo annihilation  (~3 min, 5 figures)
python3 research/b_volume_extension.py --lang en --outdir out_ext_en

# replot without recompute
python3 research/b_volume_extension.py --figs-only --lang ru --indir out_ext_en --outdir figs_ru

# Julia mirror of the key states
julia research/b_volume_check.jl
```

Requirements: Python ≥ 3.10, `numpy`, `matplotlib` — nothing else.
Julia ≥ 1.10 for the mirror (stdlib only).

---

## 🔭 The monitor in the b-Lab 

The monitor `Q/(θ_b·B)` is now **part of the lab audit** of the
[polyglot b-Lab port](https://github.com/wild8highlander/navier-stokes-b):

```
монитор b-заряда: B = 203.0695 · Q_b = 12.669442 · Q/(θ_b·B) = 0.999487   (ABC, audit)
selftest: b-charge monitor Q/(θ_b·B) ≈ 1   B = 548.1199,  Q/(θ_b·B) = 0.998968   (Python)
selftest: b-монитор B = 118.4254 · Q/(θ_b·B) = 1.000183                            (Julia)
```

Snippets and the porting recipe: [`lab-monitor/README.md`](lab-monitor/README.md).

---

## 📖 Citation

```bibtex
@misc{bvolume2026,
  author       = {wild8highlander and the navier-stokes-b project},
  title        = {The b-Correction and the Vortex Volume:
                  a quantitative theory of the b-charge},
  year         = {2026},
  howpublished = {\url{https://github.com/wild8highlander/navier-stokes-b}},
  note         = {Research add-on: 12 deterministic experiments,
 RU/EN monographs, the lab monitor}
}
```

---

<div align="center">

Navigation: [repository root](../README.md) · [multilang b-Lab](../nsb-lab-multilang/README.md) · [IPL-RP-1.0 license](../LICENSE.md)

</div>
