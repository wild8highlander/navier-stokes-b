<div align="center">

<img src="../../../brand/modules/plate-34-avatar.svg" alt="plate-34" width="118"/>
<img src="graphics/animations/adaptive-brake.gif" alt="the adaptive brake taming the Taylor–Green peak" width="62%"/>

# 🧪 Plate VII — The Creative Atlas: the Brake at Its Limits

### **Band-pass LES keeps `99.953 %` of the energy, the adaptive brake tames the Taylor–Green peak by `−3.78 %`, the mechanism shows in the Ashurst PDF, and the holonomy is genuinely non-Abelian (`θ^1.840`)**

**B·BRIDGE study №34 (`P34EN`) · 5/5 measured gates · one deterministic run, `38.69 s`**

[![LES](https://img.shields.io/badge/band--pass_LES-energy_kept_99.953%25-2EA043?style=for-the-badge&labelColor=0B0F1A)](#a--band--pass-les-brake)
[![TG](https://img.shields.io/badge/Taylor–Green_peak_tamed-−3.78%25_·_27_kicks-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](#b--taylor–green-taming)
[![Scaling](https://img.shields.io/badge/16³→48³-scaling_α_=_−0.085-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#c--reynolds-scaling)
[![Mechanism](https://img.shields.io/badge/Ashurst_PDF-mechanism_±0.0146-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#d--the-ashurst-alignment-pdf)
[![Holonomy](https://img.shields.io/badge/non--Abelian_holonomy-θ^1.840-F7B733?style=for-the-badge&labelColor=0B0F1A)](#e--non--abelian-holonomy)
[![Protocol](https://img.shields.io/badge/protocol-SHA--256_pinned-013243?style=for-the-badge&labelColor=0B0F1A)](results/creative-atlas-p34en.protocol.json)

[← Atlas README](../../../README.md) · [← Plate VI](../P33EN/README.md) · [Plate Ⅷ →](../../../GYRE_Research/README.md) · [🇷🇺 RU twin](../../RU/P34/README.ru.md)

</div>

---

> **TL;DR** — Five creative extensions probe where the phase-only brake ends: acting **only on high-`k` modes** it still leaves a measurable odd signature (`−1.68 %` → `−0.002 %`); an adaptive 27-kick sequence tames the Taylor–Green peak (`3.076 → 2.959`, `−3.78 %`); the odd brake persists from `16³` to `48³` (`Ω₁/Ω₀ ∝ Reλ^(−0.085)`); the microscopic mechanism is visible in the Ashurst alignment PDF (`±0.0146` tilt about `ê₂`); and the loop `B_{−θ}∘B_{+θ}` does **not** close — the error grows like `θ^1.840`, the fingerprint of non-commuting local axes.

| | |
|---|---|
| **Constants** | `b = 1/(4π + 2√3) = 0.06238119412102824` · `θ_b = arcsin b = 0.062421723636155446 rad ≈ 3.5765°` |
| **Pinned protocol** | [`results/creative-atlas-p34en.protocol.json`](results/creative-atlas-p34en.protocol.json) — SHA-256 `b5a36ef3…837` |
| **Producing engine** | [`code/protocolith_plate07_creative_atlas.py`](code/protocolith_plate07_creative_atlas.py) |
| **Visual suite** | [`code/visualpack_plate07_creative_atlas.py`](code/visualpack_plate07_creative_atlas.py) (figure + packs) · [`code/animator_plate07_creative_atlas.py`](code/animator_plate07_creative_atlas.py) (GIFs + renders) |
| **Benchmark** | Taylor–Green DNS `32³` (`ν = 0.002`) + scaling runs `16³ → 48³` · runtime `38.69 s` |

**Contents**

- [The five experiments at a glance](#the-five-experiments-at-a-glance)
- [A · Band-pass LES brake](#a--band--pass-les-brake)
- [B · Taylor–Green taming](#b--taylor–green-taming)
- [C · Reynolds scaling](#c--reynolds-scaling)
- [D · The Ashurst alignment PDF](#d--the-ashurst-alignment-pdf)
- [E · Non-Abelian holonomy](#e--non--abelian-holonomy)
- [The visual suite](#the-visual-suite)
- [Reproduction](#reproduction)
- [Provenance](#provenance)

---

## The five experiments at a glance

| Exp. | 🎯 Question | Key quantitative finding |
| :--- | :--- | :--- |
| 🟦 **A. Band-Pass LES Brake** | Can `B_θ` act purely on high-`k` modes (`k > k_c`)? | `k_c = 1.5→9.0` yields `Δ_odd ε/ε₀`: `-1.68 %, -0.36 %, -0.10 %, -0.02 %, -0.002 %`. Chronic kick (`k_c=4`, every 5 steps, `+θ_b/2`, 120 steps): **energy `99.953 %` retained (`−0.047 %`)**, **enstrophy `−1.29 %`** |
| 🟥 **B. Taylor–Green Taming** | Can a phase-only kick tame peak vortex stretching (`ν=0.002`)? | Peak `Ω`: control **`3.076`**, single `+θ_b` kick at `t=3`: **`3.053`**, `−θ_b`: **`3.079`**, **adaptive brake (27 kicks while `dΩ/dt>0`): `2.959` (`−3.78 %`)**, `‖ω‖∞`: **`15.30 → 15.05`** |
| 🟪 **C. Reynolds Scaling** | Does the brake survive from `16³` to `48³`? | `Reλ = 25.6 → 115.8`: `Ω₁/Ω₀ = −0.281, −0.311, −0.295, −0.242` (**`α = −0.085`**). Germano `ℚ`-share: **`99.97 %, 99.96 %, 99.97 %, 99.95 %`** |
| 🟩 **D. Ashurst Alignment PDF** | What is the *microscopic* mechanism of the odd brake? | Mean `\|ω̂·ê₂\|` (intermediate `S_ij` eigenvector): control **`0.5858`**, **`B_{+θ_b}`: `0.5667`** (tilts away from stretching), **`B_{−θ_b}`: `0.6004`** (tilts toward stretching) |
| 🟨 **E. Non-Abelian Holonomy** | How irreversible is `B_{−θ}∘B_{+θ}`? | Loop error `‖B_{−θ}B_{+θ}u − u‖₂/‖u‖₂ ∝ θ^1.840` (signature of non-commuting local axis curvature) |

```mermaid
flowchart LR
    A["A · band-pass LES<br/>k > k_c only<br/>energy 99.953 % kept"] --> B["B · Taylor–Green<br/>adaptive 27 kicks<br/>peak −3.78 %"]
    B --> C["C · scaling 16³→48³<br/>Ω₁/Ω₀ ∝ Reλ^−0.085"]
    C --> D["D · mechanism<br/>Ashurst PDF ±0.0146<br/>tilt about ê₂"]
    D --> E["E · holonomy<br/>B_−θ∘B_+θ ≠ id<br/>error ∝ θ^1.840"]
```

## A · Band-pass LES brake

`B_θ` applied **only to modes with `k > k_c`** — a filtered (LES-style) actuation — still leaves a clean, monotone odd signature in the dissipation anomaly as the cutoff rises: `-1.68 % → −0.36 % → −0.10 % → −0.02 % → −0.002 %` for `k_c = 1.5 → 9.0`. A chronic regime (`k_c = 4`, kick `+θ_b/2` every 5 steps for 120 steps) keeps **`99.953 %`** of the energy (`−0.047 %`) while shaving enstrophy by `−1.29 %`: a nearly-free phase-only subgrid control.

## B · Taylor–Green taming

The first direct strike of the brake on the canonical vortex-stretching peak (`ν = 0.002`):

| arm | actuation | peak `Ω` | `‖ω‖∞` |
|---|---|---:|---:|
| 🟦 control | — | `3.076` | `15.30` |
| 🟩 single `+θ_b` | kick at `t = 3` | `3.053` | — |
| 🟧 single `−θ_b` | kick at `t = 3` | `3.079` | — |
| 🟥 **adaptive brake** | **27 kicks while `dΩ/dt > 0`** | **`2.959` (`−3.78 %`)** | **`15.05`** |

The adaptive rule — fire a weak kick only while the enstrophy is still growing — turns a phase-only perturbation into a genuine peak-taming device.

## C · Reynolds scaling

From `16³` to `48³` (`Reλ = 25.6 → 115.8`) the odd-brake signature does not wash out: `Ω₁/Ω₀ = −0.281, −0.311, −0.295, −0.242` — a mild, resolved-range-independent decay with **`α = −0.085`** in `Ω₁/Ω₀ ∝ Reλ^α`. The Germano `ℚ`-share stays above `99.95 %` at every resolution: the address found on Plate VI does not move with `Reλ`.

## D · The Ashurst alignment PDF

The microscopic mechanism, measured: the mean cosine `|ω̂·ê₂|` against the **intermediate** strain eigenvector shifts from `0.5858` (control) to **`0.5667`** under `B_{+θ_b}` — filaments tilt **away from stretching** — and to **`0.6004`** under `B_{−θ_b}` — they tilt **toward** it. The brake is a tilt of the alignment statistics, exactly the sign the odd gate requires.

## E · Non-Abelian holonomy

Transport a field around the loop `B_{−θ} ∘ B_{+θ}`: the return error `‖B_{−θ}B_{+θ}u − u‖₂/‖u‖₂` grows as **`θ^1.840`** — a clean power law, not exponential decay to zero. Because the local rotation axis `ω̂(x)` varies across the field, the rotations do not commute: the phase gyroscope is a genuinely non-Abelian gauge-like actuation.

## The visual suite

![the adaptive brake taming the Taylor–Green peak](graphics/animations/adaptive-brake.gif)

*27 weak kicks, fired only while `dΩ/dt > 0`: the peak enstrophy `3.076 → 2.959` (`−3.78 %`).*

| 🖼 artifact | what it shows |
|---|---|
| [`animations/bandpass-les_en.gif`](graphics/animations/bandpass-les_en.gif) | the band `k > k_c` sweeping the spectrum; the chronic 120-step ledger building |
| [`animations/tg-taming_en.gif`](graphics/animations/tg-taming_en.gif) | the four Taylor–Green arms growing, the kick markers at `t = 3` |
| [`animations/holonomy-rescaling_en.gif`](graphics/animations/holonomy-rescaling_en.gif) | `θ^1.840` and `Reλ^(−0.085)` building in log–log |
| [`renders/render-tg-taming.png`](graphics/renders/render-tg-taming.png) | the four TG arms in 3-D with their measured peaks |
| [`renders/render-alignment-triad.png`](graphics/renders/render-alignment-triad.png) | the `ê₁ê₂ê₃` triad with the mean `\|cos(ω̂, êᵢ)\|` of the three arms |
| [`pack-creative-atlas_enA.png`](graphics/pack-creative-atlas_enA.png) | the plate at a glance (A · B · C · E) |
| [`pack-creative-atlas_enB.png`](graphics/pack-creative-atlas_enB.png) | the five-experiment ledger |

<details>
<summary><b>📐 The RU twin — byte-identical protocol</b></summary>
<br>

The RU twin lives at [`Phases/RU/P34/`](../../RU/P34/README.ru.md):

- the same pinned protocol **byte-identical** (`p34d_creative_atlas.json`),
- the full RU study text (`34_creative_atlas_ru.md` + EN mirror `34_creative_atlas.md`),
- the RU-labelled figure, pack charts and animations,
- the formatted DOCX/PDF.

</details>

## Reproduction

<details open>
<summary><b>⚙️ The three commands</b></summary>

```bash
python3 code/protocolith_plate07_creative_atlas.py    # the protocol (~39 s)
python3 code/visualpack_plate07_creative_atlas.py     # the figure + the pack charts (EN)
python3 code/animator_plate07_creative_atlas.py       # 3 GIF animations + the 3-D renders
```
</details>

## Provenance

<details>
<summary><b>🔐 SHA-256 checksums (click to expand)</b></summary>
<br>

| artifact | SHA-256 |
|---|---|
| `results/creative-atlas-p34en.protocol.json` | `b5a36ef36cacae23612cbbcfb113fd1bf63f613bf3c5ed4955ffc422cfeb1837` |
| `graphics/plate07_creative_atlas_summary.png` | `198a8bb2d5d8b5202ebd82e40dd2be8803eeccafe67611084790c97b42296d77` |
| `graphics/plate07_creative_atlas_summary.svg` | `2fa9001d818bb48f81b0fcb65ef0f5117298d34d970cb142eb3820cc600e128c` |

</details>

---

<div align="center">

[← Plate VI · Projection Tomography](../P33EN/README.md) · **Plate VII · You are here** · [Plate Ⅷ · The Real Gyre →](../../../GYRE_Research/README.md)

[⬆ Atlas README](../../../README.md) · [🇷🇺 Russian twin](../../RU/P34/README.ru.md) · [📜 MANIFEST](../../../MANIFEST.md)

</div>
