<div align="center">

<img src="../../../brand/modules/plate-33-avatar.svg" alt="plate-33" width="118"/>
<img src="graphics/animations/gates-gauge.gif" alt="the gate gauge sweeping PL1–PL10" width="62%"/>

# 🔮 Plate VI — Projection Tomography & the Continuous Gyre Flow

### **Where the brake actually lives: the potential component carries the Germano shift (`99.87 %`), axis-coherence is worth `19.46×`, and the smoothed rotation stays energy-exact to `2.7·10⁻¹⁶`**

**B·BRIDGE study №33 (`P33EN`) · 8 PASS · 2 FILED · 0 FAIL · one deterministic run, `33.22 s`, bitwise reproducible**

[![Gates](https://img.shields.io/badge/gates-8_PASS_·_2_FILED_·_0_FAIL-2EA043?style=for-the-badge&labelColor=0B0F1A)](#4--the-gate-ledger)
[![R14d](https://img.shields.io/badge/R14d-CLOSED_·_99.87%25_Q_share-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#4--the-gate-ledger)
[![Energy](https://img.shields.io/badge/energy-|ΔE/E|_≤_2.7e--16_·_all_δ-2EA043?style=for-the-badge&labelColor=0B0F1A)](#4--the-gate-ledger)
[![Coherence](https://img.shields.io/badge/coherence-B_θ_vs_random_axis-19.46×-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#4--the-gate-ledger)
[![Twins](https://img.shields.io/badge/120--step_twins-sol_−0.52%25_·_raw_+8.23%25-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](#4--the-gate-ledger)
[![Protocol](https://img.shields.io/badge/protocol-SHA--256_pinned-013243?style=for-the-badge&labelColor=0B0F1A)](results/proj-lamb-delta.protocol.json)

[← Atlas README](../../../README.md) · [← Plate V](../P32EN/README.md) · [Next plate →](../P34EN/README.md) · [🇷🇺 RU twin](../../RU/P33/README.ru.md)

</div>

---

> **TL;DR** — Open gate **`DB10`** / follow-up **`R14d`** closed: the Germano shift is carried by the **solenoidally-projected** (potential) component to `99.87 %` (24/24 snapshots). The rotation keeps energy **exactly** at every regularization `δ` (`|ΔE/E| ≤ 2.7·10⁻¹⁶`) and helicity to first order (`H₁ = 7.7·10⁻¹²`). The brake has a precise address: coherence of the rotation axis with `ω̂` — worth **`19.46×`** over a spectrum-matched random axis. In the 120-step dynamical twins the Leray-anchored kick drifts `−0.52 %`, the raw one `+8.23 %`.

| | |
|---|---|
| **Constants** | `b = 1/(4π + 2√3) = 0.06238119412102824` · `θ_b = arcsin b = 0.062421723636155446 rad ≈ 3.5765°` · helicity probe `θ_probe = 10⁻⁵ rad` |
| **Pinned protocol** | [`results/proj-lamb-delta.protocol.json`](results/proj-lamb-delta.protocol.json) — SHA-256 `b6a269ea…954af5` |
| **Producing engine** | [`code/protocolith_plate06_proj_delta.py`](code/protocolith_plate06_proj_delta.py) |
| **Visual suite** | [`code/visualpack_plate06_proj_delta.py`](code/visualpack_plate06_proj_delta.py) (figure + packs) · [`code/animator_plate06_proj_delta.py`](code/animator_plate06_proj_delta.py) (GIFs + renders) |
| **Benchmark** | sandbox `32³` forced isotropic DNS · `seed 424242` · `ν = 0.0035` · `Reλ ≈ 77.7` · runtime `33.22 s`, no RNG |

**Contents**

- [1 · The five devices](#1--the-five-devices)
- [2 · The headline numbers](#2--the-headline-numbers)
- [3 · The visual suite](#3--the-visual-suite)
- [4 · The gate ledger](#4--the-gate-ledger)
- [5 · Reproduction](#5--reproduction)
- [6 · Provenance](#6--provenance)

---

## 1 · The five devices

Plate VI extends Plates I–V (`P28EN`–`P32EN`) to address open gate **`DB10`** / follow-up **`R14d`**: the geometric origin of enstrophy-shield collapse and of the dynamical brake.

```mermaid
flowchart TD
    T["Tomography · u_α = ℙB_θ[u] + α·ℚB_θ[u] · α ∈ {0, .25, .5, .75, 1}"] --> R["R14d verdict: ℚ carries 99.87 % of |ΔF_odd|"]
    D["δ-regularization · θ_eff = θ·|ω|/√(|ω|²+δ²) · δ/ω_rms ∈ {0 … 1.0}"] --> E["energy exact 2.7e-16 at every δ · H₁ shield 7.7e-12"]
    W["Control twins: strain± · rand± (matched spectrum) · tube±"] --> C["coherence verdict: B_θ 19.46× over the random axis"]
    L["Full loop θ ∈ [−π, π] · (B_{θb/N})ᴺ, N = 1, 2, 4, 8"] --> G["converges to the continuous gyre flow ∂_θu = (ω×u)/|ω|"]
    E120["120-step dynamical twins · shared forcing"] --> V["sol± −0.52 % · mid± +3.83 % · raw± +8.23 %"]
```

1. **Leray projection tomography** — `u_α = ℙB_θ[u] + α·ℚB_θ[u]` for `α ∈ {0, 0.25, 0.5, 0.75, 1.0}`: which component of the rotated field carries the Germano shift.
2. **Smooth norm-preserving δ-regularization** — `θ_eff(x) = θ·|ω|/√(|ω|²+δ²)` across `δ/ω_rms ∈ {0, 10⁻⁴, 10⁻³, 10⁻², 10⁻¹, 0.5, 1.0}`, avoiding the `ω = 0` vortex-null singularity while preserving `|u(x)|²` to machine precision.
3. **Control twins** (`δ = 10⁻²ω_rms`) — `B_θ` (about `ω̂`) vs `strain±` (the intermediate principal eigenvector of `S_ij`), `rand±` (smooth divergence-free random axis with matched spectrum) and `tube±` (`|ω| > 2ω_rms` mask).
4. **Full loop `θ ∈ [−π, π]` & continuous gyre flow** — convergence of `(B_{θ_b/N})ᴺ` (`N = 1, 2, 4, 8`) toward `∂_θ u = (ω×u)/|ω|`.
5. **120-step dynamical twin evolution** — `sol±` (`α=0`), `mid±` (`α=0.5`), `raw±` (`α=1.0`) with shared forcing.

## 2 · The headline numbers

| 🟦 verdict | number | what it means |
|---|---:|---|
| 🟪 **`R14d` CLOSED** | **`99.87 %`** | ℚ-share of the Germano shift, all 24 snapshots — the brake acts through the projected (potential) component |
| 🟩 **energy exact** | **`2.7·10⁻¹⁶`** | worst `\|ΔE/E\|` across all seven `δ` — the δ-regularization is norm-preserving in floating point |
| 🟩 **helicity shield** | **`7.722·10⁻¹²`** | first-order `H₁` at `θ_probe = 10⁻⁵` — cleanly isolated from `O(θ_b²)H₃ ≈ 1.41·10⁻⁴` |
| 🟦 **coherence premium** | **`19.456×`** | `B_θ` about `ω̂` vs the spectrum-matched random axis at the same angle |
| 🟨 **null robustness** | **`0.9999`** | response retention at `δ = 10⁻²ω_rms` — vortex nulls barely matter |
| 🟨 **tube selectivity** | **`1.478×`** (per unit volume) | response concentrates in `\|ω\| > 2ω_rms` tubes — only `2.86 %` of the volume |
| 🟥 **twin drift** | **`sol −0.52 % · raw +8.23 %`** | 120 steps: the Leray-anchored kick stays honest, the raw one inflates the flux |

## 3 · The visual suite

![the gate ledger as it is scored, gate by gate](graphics/animations/gates-gauge.gif)

*The gate ledger as it is scored, gate by gate: 8 PASS · 2 FILED · 0 FAIL.*

| 🖼 artifact | what it shows |
|---|---|
| [`animations/proj-tomography_en.gif`](graphics/animations/proj-tomography_en.gif) | the α-decomposition `ℙ + α·ℚ` building the `\|ΔF_odd\|` line |
| [`animations/delta-scan_en.gif`](graphics/animations/delta-scan_en.gif) | the marker sweeping the δ-scan; the `H₁` shield pinned at `7.7·10⁻¹²` |
| [`animations/twins-evolution_en.gif`](graphics/animations/twins-evolution_en.gif) | `sol −0.5 %` · `mid +3.8 %` · `raw +8.2 %` diverging live |
| [`renders/render-proj-geometry.png`](graphics/renders/render-proj-geometry.png) | the Rodrigues rotation geometry: `u∥` fixed, the whole response in `u⊥` |
| [`renders/render-gyre-flow.png`](graphics/renders/render-gyre-flow.png) | `(B_{θb/N})ᴺ` converging to the continuous gyre flow |
| [`pack-proj-delta_enA.png`](graphics/pack-proj-delta_enA.png) | the plate at a glance (α · δ · twins · evolution) |
| [`pack-proj-delta_enB.png`](graphics/pack-proj-delta_enB.png) | the ten-gate ledger (8 PASS · 2 FILED · 0 FAIL) |

## 4 · The gate ledger

**Result: `8 PASS · 2 FILED · 0 FAIL`** (10/10 evaluated, runtime `33.22 s`)

| Gate | Description | Value | Status |
| :--- | :--- | :--- | :--- |
| 🟩 `PL1` | Anchor `sol±` (`\|F0\| ~ 0` parity-symmetric forcing bound) | `3.054e-05` | **PASS** |
| 🟩 `PL2` | Monotonicity of `\|Δ_odd F\|` vs α (`R²`) | `1.0` | **PASS** |
| 🟩 `PL3` | **`R14d` closure:** ℚ-component share of the Germano shift | `0.9987` (`24/24` snaps) | **PASS** |
| 🟩 `PL4` | Exact pointwise energy conservation across all δ | `2.7e-16` | **PASS** |
| 🟩 `PL5` | First-order helicity shield `H₁` (`θ_probe = 10⁻⁵`) | `7.722e-12` | **PASS** |
| 🟩 `PL6` | Vortex-null robustness at `δ = 10⁻²ω_rms` | `0.9999` | **PASS** |
| 🟨 `PL7` | Retention at strong smoothing `δ = 1.0ω_rms` | `0.6366` | FILED |
| 🟨 `PL8` | Vortex-tube selectivity (`\|ω\|>2ω_rms`, per unit volume) | `1.478×` (`2.86 %` vol.) | FILED |
| 🟩 `PL9` | Coherence advantage `B_θ` vs smooth random axis | `19.456×` | **PASS** |
| 🟩 `PL10` | 120-step twin drift (`sol±` vs `mid±` vs `raw±`) | `sol: −1.30 % → −0.52 %`, `mid: +3.83 %`, `raw: +8.23 %` | **PASS** |

> **Note on `PL5`:** Using the finite angle `θ_b ≈ 0.0624` contaminates the central difference with `O(θ_b²)H₃ ≈ 1.41·10⁻⁴`. Probing at `θ_probe = 10⁻⁵` cleanly isolates the exact first-order derivative `H₁ = 0` down to `7.722e-12`.

<details>
<summary><b>📐 The RU twin — byte-identical protocol</b></summary>
<br>

The RU twin lives at [`Phases/RU/P33/`](../../RU/P33/README.ru.md):

- the same pinned protocol **byte-identical** (`p33c_proj_lamb_delta.json`),
- the full RU study text (`33_proj_lamb_delta_ru.md` + EN mirror `33_proj_lamb_delta.md`),
- the RU-labelled figure, pack charts and animations,
- the formatted DOCX/PDF.

</details>

## 5 · Reproduction

<details open>
<summary><b>⚙️ Run standalone sandbox benchmark (32³)</b></summary>

```bash
python3 code/protocolith_plate06_proj_delta.py --out-dir .
```
</details>

<details>
<summary><b>⚙️ Run on pinned 48³ P4 DNS snapshots from <code>navier-stokes-b</code></b></summary>
<br>

The loader accepts `.npz`, `.npy` (shapes `(S, 3, N, N, N)` or `(S, N, N, N, 3)`), or a directory of sorted snapshot files:

```bash
python3 code/protocolith_plate06_proj_delta.py \
  --snapshots /path/to/p4_48cubed_snapshots.npz \
  --nu 0.0035 \
  --seed 424242 \
  --h1-probe 1e-5 \
  --evolve-steps 120 \
  --out-dir .
```

Optional: pass `--forcing /path/to/forcing.npy` to match the pinned steady forcing field during the 120-step twin evolution.

</details>

<details>
<summary><b>🎨 Regenerate the visual suite</b></summary>

```bash
python3 code/visualpack_plate06_proj_delta.py    # the study figure + the pack charts (EN)
python3 code/animator_plate06_proj_delta.py      # 3 GIF animations + the 3-D renders
```
</details>

## 6 · Provenance

<details>
<summary><b>🔐 SHA-256 checksums (click to expand)</b></summary>
<br>

| artifact | SHA-256 |
|---|---|
| `results/proj-lamb-delta.protocol.json` | `b6a269ea9c4561f8369333f2efab20c6890bd44e12e12c0a62af23e260954af5` |
| `graphics/plate06_proj_delta_summary.png` | `dc0b49b832de179baf6a6d2b484e030a8f685288da1f56ec617f1dcc65df8d50` |
| `graphics/plate06_proj_delta_summary.svg` | `703eb31d4669ea385600e1d51a2b2013b7626460a3f05751ed3d0a931b3a09d9` |

</details>

---

<div align="center">

[← Plate V · The Dynamical Brake](../P32EN/README.md) · **Plate VI · You are here** · [Plate VII · The Creative Atlas →](../P34EN/README.md)

[⬆ Atlas README](../../../README.md) · [🇷🇺 Russian twin](../../RU/P33/README.ru.md) · [📜 MANIFEST](../../../MANIFEST.md)

</div>
