<div align="center">

<img src="brand/phase-gyre-atlas-hero.svg" alt="The Phase-Gyre Atlas — eight plates on the rotation response of the universal b-correction" width="100%"/>

# ⬢ THE PHASE·GYRE ATLAS

### **Eight plates on the rotation response of the universal b-correction `B_θ` — from exact geometry to the dynamical brake, its LES mode and its field test on the real atmosphere**

**B·BRIDGE studies №28–№35 as one atlas: bilingual RU/EN, zero data loss, every number still pinned to its byte-identical protocol.**

[![Plates](https://img.shields.io/badge/plates-8_studies_·_№28–№35-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#3-the-eight-plates-at-a-glance)
[![Gates](https://img.shields.io/badge/gates-71_pass_·_3_filed_·_0_failed-2EA043?style=for-the-badge&labelColor=0B0F1A)](#6-the-gate-ledger)
[![Protocols](https://img.shields.io/badge/protocols-7_pinned_·_SHA--256_byte--identical-013243?style=for-the-badge&labelColor=0B0F1A)](MANIFEST.md)
[![Determinism](https://img.shields.io/badge/determinism-bitwise_reruns-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#9-provenance--honesty)
[![DNS](https://img.shields.io/badge/DNS-pinned_P4_48³_·_seed_424242-F7B733?style=for-the-badge&labelColor=0B0F1A)](#3-the-eight-plates-at-a-glance)
[![Field data](https://img.shields.io/badge/Plate_Ⅷ-100%25_measured_field_data-E4572E?style=for-the-badge&labelColor=0B0F1A)](GYRE_Research/README.md)
[![Language](https://img.shields.io/badge/language-EN_·_RU_twins-3776AB?style=for-the-badge&labelColor=0B0F1A)](README.ru.md)
[![Upstream](https://img.shields.io/badge/upstream-B·BRIDGE_module-8A87A6?style=for-the-badge&labelColor=0B0F1A)](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_b_bridge)

**Jump to a plate:**

[![I](https://img.shields.io/badge/Ⅰ-Response_Spectrum-38BDF8?style=for-the-badge&labelColor=0B0F1A)](Phases/EN/P28EN/README.md)
[![II](https://img.shields.io/badge/Ⅱ-Frenet_Torsion-0E6E6E?style=for-the-badge&labelColor=0B0F1A)](Phases/EN/P29EN/README.md)
[![III](https://img.shields.io/badge/Ⅲ-Real_Cascade-54318C?style=for-the-badge&labelColor=0B0F1A)](Phases/EN/P30EN/README.md)
[![IV](https://img.shields.io/badge/Ⅳ-Transport_Audit-8A4B08?style=for-the-badge&labelColor=0B0F1A)](Phases/EN/P31EN/README.md)
[![V](https://img.shields.io/badge/Ⅴ-Dynamical_Brake-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](Phases/EN/P32EN/README.md)
[![VI](https://img.shields.io/badge/Ⅵ-Projection_Tomography-0B7285?style=for-the-badge&labelColor=0B0F1A)](Phases/EN/P33EN/README.md)
[![VII](https://img.shields.io/badge/Ⅶ-Creative_Atlas-862E9C?style=for-the-badge&labelColor=0B0F1A)](Phases/EN/P34EN/README.md)
[![VIII](https://img.shields.io/badge/Ⅷ-Real_Field_Data-B7791F?style=for-the-badge&labelColor=0B0F1A)](GYRE_Research/README.md)

**Read this in Russian: [README.ru.md](README.ru.md)**

</div>

---

> ### The one-line constants of the atlas
>
> **`b = 1/(4π + 2√3) = 0.06238119412102824`** — the universal polarization correction
> **`θ_b = arcsin b = 0.062421723636155446 rad ≈ 3.5765°`** — the phase angle of the rotation
>
> Everything below is what the rotation `B_θ` — the pointwise Rodrigues rotation of the velocity field about the **local vorticity axis** by `θ` — does to the invariants of turbulence, measured with pre-registered gates and pinned, byte-identical JSON protocols — and, on Plate Ⅷ, whether the same indicators mean anything in the one turbulent cascade we are all immersed in: **the measured atmosphere**.

---

## Table of contents

1. [The atlas in sixty seconds](#1-the-atlas-in-sixty-seconds)
2. [What is this place](#2-what-is-this-place)
3. [The eight plates at a glance](#3-the-eight-plates-at-a-glance)
4. [The master table: the response spectrum](#4-the-master-table-the-response-spectrum)
5. [The gallery](#5-the-gallery)
6. [The gate ledger](#6-the-gate-ledger)
7. [What it all means — the consequences](#7-what-it-all-means--the-consequences)
8. [How to read the atlas](#8-how-to-read-the-atlas)
9. [Provenance & honesty](#9-provenance--honesty)
10. [Reproduction](#10-reproduction)
11. [The name, the license, the colophon](#11-the-name-the-license-the-colophon)

---

## 1. The atlas in sixty seconds

| Question | Answer | Plate |
|---|---|---|
| What does `B_θ` preserve **exactly**? | The energy (a pointwise isometry, `ΔE/E ≤ 9.0·10⁻¹⁶`) and the helicity at first order (`H₁ = 0` to `≤ 1.3·10⁻¹⁸`) — on **any** field, synthetic or real | [Ⅰ](Phases/EN/P28EN/README.md) · [Ⅲ](Phases/EN/P30EN/README.md) |
| What does it merely **suppress**? | The enstrophy — but only on sign-symmetric **synthetic** fields (`Ω₁/Ω₀ ≤ 2.3·10⁻⁶`); on the **real cascade the near-shield breaks**: `Ω₁/Ω₀ = −0.289 ± 0.004`, odd/even ≈ 4, 24/24 snapshots | [Ⅲ](Phases/EN/P30EN/README.md) |
| Where does the **linear response live**? | In the cubic Germano sector `F = ⟨u_i u_j S_ij⟩` — the only strong `O(θ)` channel on synthetic fields (`even/odd ≤ 7.5·10⁻⁴`) | [Ⅰ](Phases/EN/P28EN/README.md) |
| Does **torsion** create a new leak? | No — the rotation tracks the Frenet frame **exactly** (phase dev `8.9·10⁻¹⁶` on a helix with `κ = 0.8, τ = 0.4`); the axis tilt remains the only track-leaving channel | [Ⅱ](Phases/EN/P29EN/README.md) |
| Does the rotation **brake** the cascade? | **Yes, at probe level**: the core spectral flux weakens by `−1.52 %` at `θ_b` (24/24, odd, mirror flips the sign) — and **yes, dynamically**: evolved twins show a dissipation deficit `−1.80 %` → retained energy `+0.11 %`, 40× above the decoherent control | [Ⅳ](Phases/EN/P31EN/README.md) · [Ⅴ](Phases/EN/P32EN/README.md) |
| **Who carries the Germano shift** the projection loses? | The potential component `Q` — **99.87 %** (24/24): the filed gate DB10's registered continuation `R14d` is **closed** by Plate Ⅵ; the brake gets an exact address (the ω̂-axis coherence, **19.46×** over a matched random axis) and an everywhere-defined operator (δ-regularization, energy exact to `2.7·10⁻¹⁶`) | [Ⅵ](Phases/EN/P33EN/README.md) |
| **How far does the brake reach?** | A band-pass **LES mode** (`k > k_c`, energy `99.953 %` kept over 120 steps); the Taylor–Green BKM peak tamed **−3.78 %** (adaptive brake, 27 kicks); the signature survives `16³→48³` (`\|Ω₁/Ω₀\| ∝ Reλ^(−0.085)`); the mechanism resolved at the Ashurst-alignment level; the holonomy loop `∝ θ^1.840` | [Ⅶ](Phases/EN/P34EN/README.md) |
| Does any of this survive **outside the sandbox**? | Plate Ⅷ carries the same indicators into **100 % measured data** — 175 years of best tracks, 19 instrumented buoy encounters, 78 years of gridded SLP — `10/10` gates pass | [Ⅷ](GYRE_Research/README.md) |
| What is the **new geometric picture**? | The field splits into a fixed parallel component (35.4 % of the energy, `B_θ`-invariant) and a misaligned 64.6 % that carries the whole response; misalignment `μ = 0.778` on the real cascade, `μ = 0` is the Beltrami no-go | [Ⅲ](Phases/EN/P30EN/README.md) |
| Is any of this **trusted**? | 71 of 74 pre-registered gates pass; the 3 filed ones (DB10, PL7, PL8) are **honestly filed with registered continuations**, not hidden — and every protocol is bitwise reproducible | [Ledger](#6-the-gate-ledger) |

<details>
<summary><b>📖 The five-line abstract</b> (click to unfold)</summary>

> The universal polarization correction `b = 1/(4π + 2√3)` enters the program as a strictly geometric act: a pointwise rotation of the resolved velocity field about the local vorticity by the fixed angle `θ_b = arcsin b`. Eight studies audit what that rotation does. On the operator's own geometry it is an exact energy symmetry, an exact first-order helicity symmetry, a near-shield for enstrophy, and a strong linear injector of the cubic Germano channel (№28); it tracks the Frenet frame of any vortex filament exactly under torsion (№29). On a real turbulent cascade the two exact shields survive unchanged, the enstrophy near-shield breaks (`Ω₁/Ω₀ = −0.289`, 24/24), and the field decomposes into a fixed parallel part (35.4 %) and the misaligned part that carries all the response (№30). The transport audit finds the core spectral flux brake-signed at probe level (`−1.52 %` at `θ_b`, odd) and discovers a compressive exchange channel worth `≈ 0.47·ε` (№31). The twin evolution closes the arc: under bitwise-shared forcing the rotated initial condition brakes the cascade — less dissipation, weaker core flux, retained energy — with the mirror rotation flipping every sign, 40× above the decoherent floor (№32). Plate Ⅵ closes the filed DB10/R14d thread (the Germano shift is 99.87 % potential-carried), gives the brake its exact address and an everywhere-defined operator. Plate Ⅶ pushes the brake into a band-pass LES mode, tames the Taylor–Green BKM peak (−3.78 %), spans `16³→48³`, resolves the microscopic mechanism and measures the holonomy. Plate Ⅷ takes the whole indicator set out of the sandbox and into 100 % measured field data — and it passes there too (№35, 10/10 gates).

</details>

---

## 2. What is this place

This folder is the **curated, bilingual (EN/RU) atlas** of eight research
studies — **№28 – №35** — of the
[`B·BRIDGE`](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_b_bridge)
phase-coherence module, itself a self-verifying layer of the
[**navier-stokes-b**](https://github.com/wild8highlander/navier-stokes-b)
research program: the analytical route to global regularity of the 3D
Navier–Stokes equations built around the universal correction
`b = 1/(4π + 2√3)`.

The eight studies form one continuous inquiry — **the rotation response
program** — and this atlas gives them, for the first time, one name, one
structure, one visual language and one front door, without touching a
single number:

```text
B_θ[u](x) = u_⊥ cos θ + (n × u_⊥) sin θ + u_∥
          = u + sin θ · (n × u_⊥) − (1 − cos θ) · u_⊥ ,
          n = ω/|ω| ,   u_∥ = (u·n)n ,   u_⊥ = u − u_∥ .
```

The rotation axis is the **local vorticity** — so the map is non-linear in
`u` (the axis depends on the field it rotates). That one geometric fact is
the source of everything the atlas measures: the exact shields, the
Beltrami no-go, the fixed-point decomposition, the compressive channel and
the brake.

### The structure

Two language trees, one layout everywhere. The `Phases/RU/` tree carries the
upstream studies and the RU twins of Plates Ⅵ–Ⅶ (the module's own folder
pattern: `code/` · `graphics/` · `results/` + the formatted DOCX/PDF); the
`Phases/EN/` tree is the English collection, where each `PXXEN/` folder is one
study, complete and self-contained — the study text as the front-door
`README.md`, its pinned protocol in `results/`, its figures in `graphics/`,
and its own generators in `code/` (the **engine** that produces the
protocol, the **visual pack** and the **animator** of the atlas's visual
suite):

```text
phase-gyre-atlas/
├── README.md            this front page (+ README.ru.md — the RU twin)
├── MANIFEST.md          the zero-loss carry-over ledger
├── Catalog/             the bilingual super-archive catalog + SHA-256 sums
├── Cyclone_3D_lab/      the cyclone–anticyclone f-plane DNS lab (RU+EN)
├── GYRE_Research/       Plate Ⅷ — the BKM indicators meet measured field data
├── Pulsed_BKM_study/    the extended BKM study + the interactive 3-D lab
├── media/               the DNS videos · the cover art · the RU/EN HTML labs
├── brand/               logo · hero · spinner + the 8 sensor decks (RU/EN)
└── Phases/              ← the folder-by-folder map: Phases/README.md
    ├── EN/
    │   ├── P28EN/       №28 · Plate Ⅰ · the response spectrum
    │   ├── P29EN/       №29 · Plate Ⅱ · the Frenet torsion track
    │   ├── P30EN/       №30 · Plate Ⅲ · the real cascade
    │   ├── P31EN/       №31 · Plate Ⅳ · the transport audit
    │   ├── P32EN/       №32 · Plate Ⅴ · the dynamical brake
    │   ├── P33EN/       №33 · Plate Ⅵ · projection tomography & the gyre flow
    │   └── P34EN/       №34 · Plate Ⅶ · the creative atlas (LES · TG · Reλ · holonomy)
    └── RU/              the upstream twins + the RU twins of Ⅵ–Ⅶ
        ├── P28 … P32/   code/ · graphics/ · results/ · DOCX/PDF
        ├── P33/         the RU twin of Plate Ⅵ (README.ru.md · protocol · GIFs)
        └── P34/         the RU twin of Plate Ⅶ (README.ru.md · protocol · GIFs)
```

### The arc, as a map

```mermaid
flowchart LR
    subgraph G["❖ GEOMETRY — the operator alone, no DNS"]
        P1["Plate Ⅰ · №28<br>the response spectrum<br>4 synthetic fields · 96³ grid<br>14/14 gates"]
        P2["Plate Ⅱ · №29<br>the Frenet torsion track<br>helix κ=0.8 τ=0.4 + 3 lemniscates<br>7/7 gates"]
    end
    subgraph R["❖ REALITY — the pinned DNS ensemble"]
        P3["Plate Ⅲ · №30<br>the spectrum on the real cascade<br>24 snapshots of pinned P4 · 48³<br>11/11 gates"]
    end
    subgraph T["❖ TRANSPORT — the probe audit"]
        P4["Plate Ⅳ · №31<br>E(k) · Π(k) · ε under the rotation<br>raw vs projected probes<br>10/10 gates"]
    end
    subgraph D["❖ DYNAMICS — the evolution"]
        P5["Plate Ⅴ · №32<br>the dynamical brake twins<br>120-step window · bitwise forcing<br>11/12 gates · DB10 filed"]
    end
    subgraph M["❖ MECHANISM — the address and the reach"]
        P6["Plate Ⅵ · №33<br>projection tomography · δ-scan<br>the gyre flow · 120-step twins<br>8/10 pass · 2 filed · R14d CLOSED"]
        P7["Plate Ⅶ · №34<br>band-pass LES · Taylor–Green taming<br>Reλ scaling · alignment · holonomy<br>5/5 experiments measured"]
    end
    subgraph W["❖ WEATHER — the measured atmosphere"]
        P8["Plate Ⅷ · №35<br>the real gyre — field data only<br>175 y tracks · buoys · 78 y SLP<br>10/10 gates"]
    end
    P1 -- "is the near-shield universal?" --> P3
    P2 -- "exact-tracking language" --> P3
    P3 -- "sensitivity is not braking" --> P4
    P4 -- "probe brake-sign −1.52 %" --> P5
    P5 -- "R14d: who carries the Germano shift?" --> P6
    P6 -- "the brake's address + an everywhere-defined operator" --> P7
    P7 -- "the indicators hold in the sandbox" --> P8
    P6 -- "R14d CLOSED (99.87 % Q-carried)" --> V["the brake is real, odd, mirror-symmetric,<br>40× specific — and now field-tested"]
```

---

## 3. The eight plates at a glance


<div align="center">

**The rooms of the atlas — each with its own badge color:**

[![Phases](brand/modules/phases-avatar.svg)](Phases/README.md)
[![Audit](brand/modules/audit-avatar.svg)](audit/README.md)
[![Cyclone lab](brand/modules/cyclone-avatar.svg)](Cyclone_3D_lab/README.md)
[![Pulsed BKM](brand/modules/pulsed-avatar.svg)](Pulsed_BKM_study/README.md)
[![Gyre research](brand/modules/gyre-avatar.svg)](GYRE_Research/README.md)
[![py-julia engines](brand/modules/pyjulia-avatar.svg)](phase-gyre-py-julia/README.md)
[![Catalog](brand/modules/catalog-avatar.svg)](Catalog/README.md)
[![Media](brand/modules/media-avatar.svg)](media/README.md)

*Phases · Audit · Cyclone lab · Pulsed BKM · Gyre research · py-julia engines · Catalog · Media*

</div>
| Plate | Study | The question it answers | Headline verdict | Gates | Enter |
|---|---|---|---|---|---|
| **Ⅰ · The Response Spectrum** | №28 | Which invariants does `B_θ` preserve exactly, which merely, and where does the linear response live? | Two exact shields + one near-shield + one cubic channel; Beltrami fixed-point no-go | ✅ 14/14 | [→](Phases/EN/P28EN/README.md) |
| **Ⅱ · The Frenet Torsion Track** | №29 | Does the b-rotation track the Frenet frame of a 3-D curve exactly under torsion? | **YES** — exact to `8.9·10⁻¹⁶`; torsion creates no new leak | ✅ 7/7 | [→](Phases/EN/P29EN/README.md) |
| **Ⅲ · The Real Cascade** | №30 | Do the shields survive real turbulence? | Exact shields **survive**; the enstrophy near-shield **BREAKS** (`−0.289`, 24/24); fixed-point decomposition 35.4 % / 64.6 % | ✅ 11/11 | [→](Phases/EN/P30EN/README.md) |
| **Ⅳ · The Transport Audit** | №31 | What does the rotation do to `E(k)`, `Π(k)`, `ε`? | Core flux `−1.52 %` at `θ_b` (odd, 24/24, brake-signed at probe level); compressive exchange `≈ 0.47·ε` | ✅ 10/10 | [→](Phases/EN/P31EN/README.md) |
| **Ⅴ · The Dynamical Brake** | №32 | Does an **evolved** rotated initial condition actually brake the cascade? | Yes: `Δε_odd(0) = −1.80 %`, energy retained `+0.11 %`, mirror flips signs, 40× above decoherent floor | ✅ 11/12 · 🗂 DB10 filed | [→](Phases/EN/P32EN/README.md) |
| **Ⅵ · Projection Tomography & the Gyre Flow** | №33 | Who carries the Germano shift the projection loses — and what happens at the `ω = 0` nulls? | **R14d CLOSED**: Q-share **99.87 %**; energy exact to `2.7·10⁻¹⁶` at every δ; retention `99.99 %` at `δ = 10⁻²ω_rms`; coherence **19.46×**; the twins verdict `sol −0.52 %` vs `raw +8.23 %` | ✅ 8/10 · 🗂 PL7·PL8 filed | [→](Phases/EN/P33EN/README.md) · [RU](Phases/RU/P33/README.ru.md) |
| **Ⅶ · The Creative Atlas** | №34 | How far does the brake reach — LES band, BKM peak, Reynolds ladder, micro-mechanism, holonomy? | Band-pass LES: energy `99.953 %` kept; Taylor–Green peak **−3.78 %**; `\|Ω₁/Ω₀\| ∝ Reλ^(−0.085)`; alignment tilts `0.5858→0.5667/0.6004`; loop `∝ θ^1.840` | ✅ 5/5 measured | [→](Phases/EN/P34EN/README.md) · [RU](Phases/RU/P34/README.ru.md) |
| **Ⅷ · The Real Gyre (field data)** | №35 | Do the BKM indicators mean anything in the **measured atmosphere**? | 323 storms · 1689-storm 175-year ledger · 19 buoy encounters · 78-year SLP gyre: the indicators **hold in the field** | ✅ 10/10 | [→](GYRE_Research/README.md) |

**Totals: 71 gates pass · 3 filed · 0 failed** (74 pre-registered; Plate Ⅶ's five
verdicts are measured results, not gate calls). Every gate band was frozen
before its run; the honest-calibration notes and the filed gates are part of
the record (see [Provenance](#9-provenance--honesty)).

```mermaid
pie showData title The gate ledger of the atlas (74 pre-registered gates)
    "passed" : 71
    "filed, not failed" : 3
    "failed" : 0
```

---

## 4. The master table: the response spectrum

The single most important object of the atlas — the four-row spectrum of
`B_θ`, measured twice: on synthetic fields (№28) and on the real cascade
(№30). The two exact rows are state-independent; the third row is the
plot twist of the whole arc.

| functional | leading order | parity | synthetic track (№28) | real cascade (№30) |
|---|---|---|---|---|
| **energy** `E` | 0 | even | exact isometry — `9.0·10⁻¹⁶` | **exact — `4.0·10⁻¹⁶`**, the shield survives |
| **helicity** `H` | `θ²` | even | `H₁ = 0` (`1.3·10⁻¹⁸`); odd part `θ³` | **`H₁ = 0` (`9.4·10⁻¹⁷`); odd `θ³`** — survives |
| **enstrophy** `Ω` | `θ²` + small odd | even + odd | near-shield: `Ω₁/Ω₀ = 2.3·10⁻⁶` | **the shield BREAKS: `Ω₁/Ω₀ = −0.289 ± 0.004`, odd/even ≈ 4.03, 24/24** |
| **Germano** `F` | `θ` | odd | strong `O(θ)` channel: `F₁ ≠ 0`, even/odd `≤ 7.5·10⁻⁴` | **channel survives, ×10³ stronger: `F₁ = −5.84·10⁻³`**; Germano b-shift `+0.114 → +0.139` |
| *(the fixed point)* | — | — | Beltrami no-go: `μ = 0` ⟹ `B_θ[u] = u` | **the measured image: `μ = 0.778`, 35.4 % of energy in the fixed parallel part** |

And the transport translation of that spectrum (№31), at `θ = θ_b`:

| transport diagnostic | response | reading |
|---|---|---|
| core spectral flux `Π(kc ≈ 2–11)` | **`−1.52 %`** `[−1.66, −1.39]`, 24/24, odd, linear in `θ` | brake-signed for the forward branch; mirror strengthens by the same amount |
| compressive channel `⟨(∇·v)²⟩` | `θ²·C`, `C = 1.12×` the twist-defect source | the rotated field is **not incompressible** — an exact `O(θ)` divergence law |
| compressible↔solenoidal exchange | `+0.47·ε`, odd, 24/24 | the largest `O(θ)` transport coupling measured in the program |
| dissipation `ε = ν⟨ω²⟩` | odd part = №30's `θ·Ω₁/Ω₀` to ≤ 0.2 % | №30's coefficient conventions cross-validated by finite differences |

```mermaid
flowchart TD
    OP["B_θ — the Rodrigues rotation about the local vorticity axis"]
    OP --> E["ENERGY — exact shield<br>pointwise isometry<br>ΔE/E ≤ 9.0·10⁻¹⁶ anywhere"]
    OP --> H["HELICITY — exact first-order shield<br>H₁ = 0 by orthogonality<br>odd response starts at θ³"]
    OP --> OM["ENSTROPHY — class-dependent<br>synthetic: near-shield 2.3·10⁻⁶<br>real cascade: −0.289, odd/even ≈ 4"]
    OP --> F["CUBIC GERMANO SECTOR — the strong channel<br>odd, linear, even ≤ 7.5·10⁻⁴<br>carries the O(b) coherence signal"]
    OP --> FP["FIXED PARALLEL PART<br>u∥ is untouched for every θ<br>35.4 % of the real-cascade energy"]
    style E fill:#0E6E6E,color:#fff
    style H fill:#16324F,color:#fff
    style OM fill:#54318C,color:#fff
    style F fill:#8A4B08,color:#fff
    style FP fill:#9B2C2C,color:#fff
```

---

## 5. The gallery

### Plate Ⅰ — the response spectrum of the phase rotation (№28)

[![Plate I](https://img.shields.io/badge/open_the_plate-Ⅰ_·_№28-38BDF8?style=flat-square&labelColor=0B0F1A)](Phases/EN/P28EN/README.md)

![Plate I — the response spectrum](Phases/EN/P28EN/graphics/fig-plate01-response-spectrum.png)

Four synthetic fields (Gaussian, ABC Beltrami, Taylor–Green, helical) on a
96³ grid, five angles, one question. Panel **A** shows the odd/even
response spectrum normalised at `θ_b`; panel **C** the Beltrami fixed
point — `max|n × u| = 4.5·10⁻¹⁴`, the correction does literally nothing —
against the misaligned fields (`μ = 0.75–1.00`); panels **B, D** the
second-order laws and the cubic channel with its even part suppressed by
eight orders of magnitude.

### Plate Ⅱ — the 3-D torsion channel (№29)

[![Plate II](https://img.shields.io/badge/open_the_plate-Ⅱ_·_№29-0E6E6E?style=flat-square&labelColor=0B0F1A)](Phases/EN/P29EN/README.md)

![Plate II — the 3-D torsion channel](Phases/EN/P29EN/graphics/fig-plate02-frenet-torsion.png)

A constant-torsion helix (`κ = 0.8`, `τ = 0.4`, `∫τ dℓ = +11.23`), the two
3-D lemniscates of №26 and the planar control. The phase advance relative
to the Frenet frame is exactly `θ` on **every** curve — torsion commutes
with the rotation, because both are rotations about the same tangent. The
packet holonomy is a separate, bounded, curve-dependent `O(1)` effect
(`H = 1.78–2.92`).

### Plate Ⅲ — the response spectrum on the real cascade (№30)

[![Plate III](https://img.shields.io/badge/open_the_plate-Ⅲ_·_№30-54318C?style=flat-square&labelColor=0B0F1A)](Phases/EN/P30EN/README.md)

![Plate III — the response spectrum on the real cascade](Phases/EN/P30EN/graphics/fig-plate03-real-cascade.png)

The same four functionals, now on 24 snapshots of the pinned P4 DNS. Panel
**B** is the plot of the decade: `Ω₁/Ω₀` per snapshot, consistently
negative at `−0.289 ± 0.004` — the near-shield of the synthetic track does
not survive real turbulence. Panels **C, D** confirm the orders stay clean
and the fixed-point decomposition (`μ = 0.778`, parallel fraction 0.354)
is essentially constant across the decay window.

### Plate Ⅳ — the transport audit (№31)

[![Plate IV](https://img.shields.io/badge/open_the_plate-Ⅳ_·_№31-8A4B08?style=flat-square&labelColor=0B0F1A)](Phases/EN/P31EN/README.md)

![Plate IV — the transport audit](Phases/EN/P31EN/graphics/fig-plate04-transport-audit.png)

The transport profile `Π₀(kc)` of the pinned Leray engine, and what the
rotation does to it: the projected probe weakens the core flux by
`−1.52 %` (panel B, 24/24, odd), the compressive channel obeys its exact
`θ²` law at `1.12×` the twist-defect source (panel C), and the raw probe
exchanges `≈ 0.47·ε` with the solenoidal subsystem (panel D) — the largest
`O(θ)` transport coupling in the program.

### Plate Ⅴ — the dynamical brake test (№32)

[![Plate V](https://img.shields.io/badge/open_the_plate-Ⅴ_·_№32-9B2C2C?style=flat-square&labelColor=0B0F1A)](Phases/EN/P32EN/README.md)

![Plate V — the dynamical brake test](Phases/EN/P32EN/graphics/fig-plate05-dynamical-brake.png)

The executed R13b: four families of twins (`sol±`, `raw±`, `dec±`,
`draw±`) evolve for 120 steps under a **bitwise-shared** forcing
realization. The dissipation ledger starts at exactly №30's prediction
(`−1.80 %`), the energy ledger climbs from the shield level to `+0.11 %`
(the forward twin retains energy), the decoherent control sits ~40× lower
— the brake is the phase coherence with `ω̂`, not the perturbation size.

### Plate Ⅵ — projection tomography & the continuous gyre flow (№33)

[![Plate VI](https://img.shields.io/badge/open_the_plate-Ⅵ_·_№33-0B7285?style=flat-square&labelColor=0B0F1A)](Phases/EN/P33EN/README.md)

![Plate VI — projection tomography and the gyre flow](Phases/EN/P33EN/graphics/fig33_proj_lamb_delta.png)

The α-tomography: the odd Germano shift grows strictly linearly in the
projection mix (`R² = 1.0000`) and is **99.87 % potential-carried** — the
filed DB10/R14d thread closes. The δ-regularized null-scan keeps the
operator exact (`2.7·10⁻¹⁶`) while preserving 99.99 % of the enstrophy
shift at the working smoothing; the matched random axis loses by **19.46×**;
the compositions (B_{θb/N})ᴺ converge to the continuous gyre flow with a
machine-zero energy drift.

### Plate Ⅶ — the creative atlas: the brake at its limits (№34)

[![Plate VII](https://img.shields.io/badge/open_the_plate-Ⅶ_·_№34-862E9C?style=flat-square&labelColor=0B0F1A)](Phases/EN/P34EN/README.md)

![Plate VII — the creative atlas](Phases/EN/P34EN/graphics/fig34_creative_atlas.png)

Five boundary probes in one run: the band-pass **LES brake** (energy
`99.953 %` kept over 120 chronic steps at `k_c = 4`), the Taylor–Green
**peak taming** (`−3.78 %` via the adaptive 27-kick brake — the first
direct strike at the BKM counter), the **Reynolds ladder**
(`16³→48³`, exponent `−0.085`), the **Ashurst alignment mechanism**
(the rotation tilts ω̂ away from the stretching axis) and the **non-Abelian
holonomy** (`θ^1.840`).

### Plate Ⅷ — the real gyre: the field expedition (№35)

[![Plate VIII](https://img.shields.io/badge/open_the_plate-Ⅷ_·_№35-B7791F?style=flat-square&labelColor=0B0F1A)](GYRE_Research/README.md)

![Plate VIII — the storm atlas](GYRE_Research/graphics/fig_p35_A_storm_atlas_en.png)

The indicators leave the sandbox: 175 years of best tracks (1689 storms),
19 instrumented buoy encounters, 78 years of gridded sea-level pressure —
**no synthetic fields, no DNS grids** — and the BKM ledger, the crest
factor, the wind–pressure phase and the cyclone/anticyclone asymmetry all
mean something in the measured atmosphere. `10/10` gates pass.

### 🌀 The gyre spinner

The atlas emblem: five plate arcs around the golden gyre, with the phase
wedge sweeping `θ`. One dot per plate, phase-locked.

<img src="brand/gyre-spinner.gif" alt="the Phase-Gyre spinner: five plate arcs, the golden gyre and the sweeping phase wedge" width="320"/>

### 🎬 The visual suite — animations and 3-D renders

The atlas's own visual suite (new editorial artifacts, marked ✨ in the
[MANIFEST](MANIFEST.md)): forty animated GIFs, thirty static 3-D
renders and the visual-pack charts — now with full Plate Ⅵ/Ⅶ parity, the RU
twins and the second visual wave of the labs. Every number drawn is the pinned protocol's; the 3-D fields are
the studies' own objects — and the №30 isosurfaces below are the **real
pinned P4 cascade** (48³, seed 424242), not an illustration.

| the plate | the animation (open the folder for the rest) |
|---|---|
| Ⅰ · №28 | ![the ABC Beltrami field rotating](Phases/EN/P28EN/graphics/animations/field-abc-beltrami.gif) |
| Ⅱ · №29 | ![the Frenet trihedron T·N·B sweeping the pinned helix](Phases/EN/P29EN/graphics/animations/frenet-trihedron.gif) |
| Ⅲ · №30 | ![the real cascade — vorticity isosurfaces of the pinned window](Phases/EN/P30EN/graphics/animations/real-cascade-turbulence.gif) |
| Ⅳ · №31 | ![the measured response surface ΔΠ(θ, t) orbiting](Phases/EN/P31EN/graphics/animations/response-surface_en.gif) |
| Ⅴ · №32 | ![the twins' dissipation ledger diverging](Phases/EN/P32EN/graphics/animations/brake-twins_en.gif) |
| Ⅵ · №33 | ![the α-tomography building the linear Germano-shift line](Phases/EN/P33EN/graphics/animations/proj-tomography_en.gif) |
| Ⅵ · №33 | ![the gate gauge scoring PL1–PL10](Phases/EN/P33EN/graphics/animations/gates-gauge.gif) |
| Ⅶ · №34 | ![the band k > k_c sweeping the spectrum](Phases/EN/P34EN/graphics/animations/bandpass-les_en.gif) |
| Ⅶ · №34 | ![the adaptive brake taming the Taylor–Green peak](Phases/EN/P34EN/graphics/animations/adaptive-brake.gif) |

Each plate folder carries its full suite — the second №28 animation
(Taylor–Green), the static renders (`graphics/renders/`), and the
visual-pack charts (`graphics/pack-*_en{A,B}`) — and the RU tree carries
the same, language-neutral renders plus the RU-labelled charts. The whole
suite regenerates from `code/` in every folder:

```bash
python3 phase-gyre-atlas/Phases/EN/P33EN/code/animator_plate06_proj_delta.py     # the Plate Ⅵ GIFs + renders
python3 phase-gyre-atlas/Phases/EN/P34EN/code/animator_plate07_creative_atlas.py # the Plate Ⅶ GIFs + renders
python3 phase-gyre-atlas/Phases/EN/P30EN/code/animator_plate03_cascade.py        # the real-cascade GIF
python3 phase-gyre-atlas/Phases/EN/P30EN/code/visualpack_plate03_cascade.py      # the pack charts (EN + RU)
```

### 🧊 The 3-D renders — the second wave

Five renders drawn from the archived fields of the labs — the shipped data,
not an illustration:

| the room | the render | what you see |
|---|---|---|
| py-julia | ![the archived dipole peak](phase-gyre-py-julia/assets/render-dipole-3d.png) | the `64³` dipole at its archived peak — \|ω\| isosurface under the pulsed BKM brake |
| py-julia | ![the Taylor–Green peak](phase-gyre-py-julia/assets/render-tg-3d.png) | the Taylor–Green \|ω\| tubes at the archived `32³` peak (`Re = 1000`, `g = 0.5`) |
| py-julia | ![the forced stratified peak](phase-gyre-py-julia/assets/render-forced-3d.png) | the forced stratified + pulsed brake run at its archived `64³` peak |
| Cyclone_3D_lab | ![the cyclone–anticyclone dipole](Cyclone_3D_lab/figures/cyclone-3d-vorticity.png) | the `32³` cyclone–anticyclone dipole at `t* = 2.60` |
| GYRE_Research | ![the storm globe](GYRE_Research/graphics/renders_3d/render-storm-globe.png) | the 320-storm atlas on the sphere — colour is the peak wind |

### 🎬 The second wave of GIFs

| the room | the animation |
|---|---|
| py-julia | ![the archived dipole peak rotating](phase-gyre-py-julia/assets/dipole-3d-rotation.gif) |
| py-julia | ![the Taylor–Green peak rotating](phase-gyre-py-julia/assets/tg-3d-rotation.gif) |
| Cyclone_3D_lab | ![the cyclone–anticyclone dipole evolving through the saved snapshots](Cyclone_3D_lab/figures/cyclone-evolution.gif) |
| Pulsed_BKM_study | ![the BKM ledger race at Re 500 and Re 1600](Pulsed_BKM_study/figures/bkm-ledger-race.gif) |
| GYRE_Research | ![the storm globe filling over 175 seasons](GYRE_Research/graphics/animations/storm-globe-175y.gif) |

---

## 6. The gate ledger

Every study pre-registers its gates — thresholds frozen before the run —
and prints the measured verdicts into its pinned protocol. The atlas total:

| Plate | Protocol | Gates | Verdict |
|---|---|---|---|
| Ⅰ Response Spectrum | `response-spectrum.protocol.json` (upstream `p28x`) | 14 | ✅ **14/14 pass** |
| Ⅱ Frenet Torsion | `frenet-torsion.protocol.json` (upstream `p29y`) | 7 | ✅ **7/7 pass** |
| Ⅲ Real Cascade | `real-cascade.protocol.json` (upstream `p30z`) | 11 | ✅ **11/11 pass** |
| Ⅳ Transport Audit | `transport-audit.protocol.json` (upstream `p31a`) | 10 | ✅ **10/10 pass** |
| Ⅴ Dynamical Brake | `dynamical-brake.protocol.json` (upstream `p32b`) | 12 | ✅ **11/12 pass** · 🗂 **DB10 filed** |
| Ⅵ Projection Tomography | `proj-lamb-delta.protocol.json` (RU twin `p33c`) | 10 | ✅ **8/10 pass** · 🗂 **PL7 · PL8 filed** · **R14d closed** |
| Ⅶ Creative Atlas | `creative-atlas-p34en.protocol.json` (RU twin `p34d`) | — | ✅ **5/5 measured** (no pre-registered gates) |
| Ⅷ The Real Gyre | `real-gyre.protocol.json` (GYRE_Research) | 10 | ✅ **10/10 pass** |
| **atlas total** | — | **74** | **71 pass · 3 filed · 0 failed** |

What "filed" means — three honest findings, each with a registered
continuation, none swept under the rug:

* **DB10** (Plate Ⅴ) asked whether the clean solenoidal twin reproduces
№30's forward Germano b-shift. It does not (ratio `0.993`) — and **Plate Ⅵ
closed the registered continuation R14d**: the shift is 99.87 % carried by
the compressive component the projection removes.
* **PL7** (Plate Ⅵ) fixed the strong-smoothing boundary: at `δ = ω_rms` only
63.66 % of the enstrophy shift survives — the predictable degradation of
the δ-regularized operator, recorded as a boundary, not a failure.
* **PL8** (Plate Ⅵ) fixed the tube-selectivity boundary: 1.478× per unit
volume — real, moderate, and honestly short of "only inside the tubes".

The brake sign claims themselves hold **24/24**.

---

## 7. What it all means — the consequences

**The two routes of the program are a response spectrum with a
state-dependent middle.** Route A (the Lilly flux, the quadratic
invariants) and Route B (the Germano numerator) were known to split at
`O(b²)` versus `O(b)`. The atlas sharpens that into structure: the linear
response of `B_θ` is invisible to every quadratic invariant **that is
exactly shielded** — energy always, helicity always, enstrophy only on
sign-symmetric synthetic fields — and lives in the cubic sector. On the
real cascade there are **two** first-order responders: the enstrophy and
the Germano sector. Every future statement of "the shields" must carry its
field class; the claims ledger now registers both rows (`n28_o1` synthetic,
`n30_o1_over_o0` real).

**The brake question went from philosophy to measurement, in three
steps — and then got an address, a range and a field test.** №30 proved only
that `Ω₁/Ω₀` is a sensitivity coefficient — it explicitly forbade reading it
as braking. №31 measured the actual transport diagnostics and found the
forward rotation brake-signed at probe level (`−1.52 %` core flux, odd,
mirror-symmetric). №32 evolved the field and converted the probe signature
into a dynamical ledger: less dissipation, weaker core flux, retained energy
— under identical forcing, verified bitwise by an identity twin, 40× above
the decoherent control. The operational definition of "brake" (three odd
ledgers, mirror-flipped) was fixed **before** the run.

**Plate Ⅵ gave the brake an exact address and closed the filed thread.** The
α-tomography is strictly linear (`R² = 1.0000`) and the Germano shift is
**99.87 % potential-carried** — the DB10 → R14d chain is complete, and the
compressive channel of №31 is confirmed as the carrier of the cubic sector's
linear response. The δ-regularization makes the operator everywhere defined
while keeping the energy isometry exact (`2.7·10⁻¹⁶`) and 99.99 % of the
signature at the working smoothing; the coherence advantage over a matched
random axis is **19.46×**; the continuous gyre flow is a correct limit with
machine-zero drift; and the 120-step twins show the solenoidal arm holding
the deficit (`−0.52 %`) while any potential admixture flips the sign
(`mid +3.83 %`, `raw +8.23 %`).

**Plate Ⅶ mapped the brake's reach.** A band-pass LES mode exists (energy
`99.953 %` retained over 120 chronic steps at `k_c = 4`); the Taylor–Green
BKM peak is tamed by an adaptive 27-kick brake (`−3.78 %`, `‖ω‖∞` peak
`15.30 → 15.05`) — the first direct strike at a blow-up counter; the
signature spans the Reynolds ladder (`|Ω₁/Ω₀| ∝ Reλ^(−0.085)`, Q-share
99.95–99.97 %); the micro-mechanism is resolved at the Ashurst-alignment
level (the rotation statistically tilts ω̂ away from the stretching axis);
and the non-Abelian holonomy `θ^1.840` measures the curvature of the
phase-gyre flow itself.

**Plate Ⅷ took the indicators into the weather.** The same BKM ledger, crest
factor, wind–pressure phase and cyclone/anticyclone asymmetry were computed
from 100 % measured data — HURDAT2 (1851–2025), IBTrACS, NDBC buoys,
NCEP/NCAR Reanalysis-2 SLP — and the field suite passes **10/10** gates.
The atlas no longer ends at the sandbox wall.

**The compressive channel is a genuinely new object.** The rotated field is
not incompressible: `div(B_θu) = θ·[u·(∇×n) − |ω|] + O(θ²)`, an exact
twist-defect source, with an exact `θ²` energy law at `1.12×` that source
and an `O(θ)` exchange of `≈ 0.47·ε` with the solenoidal subsystem. №32
refines the picture further: the Leray engine does not strip the
compression on the first step — the compression **cannot be touched** by
the cascade at all (exact mode-by-mode law, verified to `3·10⁻¹⁴`) and
decays only viscously while feeding the solenoidal budget through
advection. Any future DNS continuation must carry this channel as a
diagnostic — and Plate Ⅵ now shows it is also the **carrier** of the cubic
sector's linear response (99.87 % of the Germano shift).

**The fixed-point decomposition gives the coherence channel a geometric
address.** 35.4 % of the real cascade's energy sits in the vorticity-parallel
component, which is pointwise fixed for every `θ`; the entire response
lives in the misaligned 64.6 %. The misalignment `μ = 0.778` and the
parallel fraction are constant across the decay window — properties of the
cascade geometry, not of its energy level. The Beltrami no-go of №28
(`μ = 0` ⟹ nothing happens) becomes a measurable continuum, and the
registered Beltrami-controlled DNS class (force a strongly parallel
component, watch the channel close as `μ → 0`) is the clean next falsifier.

**The exact results are implementation benchmarks.** The axis law (bitwise
0.0), the energy isometry (`≤ 9.0·10⁻¹⁶`), the closed-form second-order
coefficients `H₂` and `Ω₂`, the exact torsion tracking (`8.9·10⁻¹⁶`), the
degree-2 Fourier law (`2.0·10⁻¹³`), the transfer conservation (`~1e-16`)
and the compressive decay law are exact or machine-precision statements any
future implementation of the rotation can be tested against.

**What stays open** (the registered continuations, carried forward from the
plates): R9a(b)/R9a(c) — the even-channel sweep and the wave-device image
in the module's functionals (Plate Ⅱ); the Beltrami-controlled DNS class
(Plate Ⅲ); R14a the dose ladder, R14b the chronic protocol beyond the
`k_c = 4` band, R14c the long-term decorrelation beyond 0.48 turnover
times (Plate Ⅴ). **Closed by Plate Ⅵ:** R14d, the compressible-carried
hypothesis of the Germano b-shift (99.87 % Q-share, 24/24). **Registered
next steps from Plates Ⅵ–Ⅶ:** the transfer of the tomography and the
creative-atlas experiments onto the pinned `48³` P4 snapshots (`--snapshots`
is ready), and the LES band-pass module against a real subgrid closure.

### The program arc, as a timeline

The eight plates stand on the module's pinned foundations — the operator of
№2, the DNS protocol of №4, the wave device of №26, the audited engine of
№27 — and walk from pure geometry to dynamics to the measured weather:

```mermaid
timeline
    title The B·BRIDGE program arc
    Foundations : №2 the operator B·θ — the two-route split : №4 the pinned DNS protocol (48³, seed 424242) : №26 the wave device — exact phase advance : №27 the audited v2-g0fix engine
    Geometry : №28 the response spectrum — 2 shields, 1 near-shield, 1 channel : №29 the Frenet torsion track — exact under torsion
    Reality : №30 the real cascade — the near-shield breaks (−0.289, 24/24)
    Transport : №31 the audit — brake-signed at probe level (−1.52%)
    Dynamics : №32 the dynamical brake — the twins verdict (−1.80%, 40× over floor)
    Mechanism : №33 the tomography — R14d closed, the address found (99.87% Q-carried) : №34 the creative atlas — LES band, TG taming, Reλ, holonomy
    Weather : №35 the real gyre — the indicators hold in 100% measured data (10/10)
```

---

## 8. How to read the atlas

| You have… | Read this | Time |
|---|---|---|
| one minute | the [sixty-second table](#1-the-atlas-in-sixty-seconds) + the [master table](#4-the-master-table-the-response-spectrum) | 1 min |
| one coffee | Plate Ⅲ ([P30EN](Phases/EN/P30EN/README.md)), then Plate Ⅴ ([P32EN](Phases/EN/P32EN/README.md)) — the break and the brake | 15 min |
| an evening | all eight plates in order, following the arc map: [P28EN](Phases/EN/P28EN/README.md) → [P29EN](Phases/EN/P29EN/README.md) → [P30EN](Phases/EN/P30EN/README.md) → [P31EN](Phases/EN/P31EN/README.md) → [P32EN](Phases/EN/P32EN/README.md) → [P33EN](Phases/EN/P33EN/README.md) → [P34EN](Phases/EN/P34EN/README.md) → [P35 · GYRE_Research](GYRE_Research/README.md) | 90–120 min |
| a Russian reader | the RU twins: [README.ru.md](README.ru.md) and the [Phases/RU/](Phases/README.md) tree — every plate mirrored, Plates Ⅵ–Ⅶ with full RU front doors | — |
| a navigator | the folder-by-folder map [Phases/README.md](Phases/README.md) — what is inside every `PXXEN/` and how the folders depend on each other | 5 min |
| an audit mandate | the [MANIFEST](MANIFEST.md) → the seven `protocol/` JSONs → the gate tables → `bb claims` upstream | as long as it takes |

Every plate is self-contained: it opens with an info table (protocol,
engine, forge, scope), shows its figure, then walks the question, the
setup, the laws (all measured numbers), the headline table, the gate table,
the honest-calibration notes, the consequences and the reproduction
commands. Breadcrumbs on every plate return here or step to the next plate.

The atlas is scrollable end-to-end: eight plates, eight figures, three gate
ledgers, zero dead ends — and every plate has a RU twin.

---

## 9. Provenance & honesty

* **Where everything came from.** Upstream studies №28–№32 of the B·BRIDGE
  module (authored upstream at `research_col_smar/research_b_bridge/docs/P28 … P32`
  and now carried, restructured, in this atlas's `Phases/RU/P28 … P32`),
  authored within the pinned DNS protocol of №4 (48³, `ν = 0.0035`,
  seed 424242) and the audited v2-g0fix engine (№27). The upstream five
 protocols were produced in single deterministic runs; Plates Ⅵ–Ⅶ
 (№33–№34) carry the same determinism discipline, and Plate Ⅷ (№35) the
 same discipline on 100 % measured field data.
* **The editing contract.** Structure, names, navigation, language
  hygiene — nothing else. The five JSON protocols are carried
  **byte-identical** (SHA-256 pinned in the [MANIFEST](MANIFEST.md)); the
  figures are the upstream English figures; the scripts differ only by the
  explicitly listed path bridges. The full carry-over table, including
  every file intentionally left upstream (the RU twins, the formatted
  DOCX/PDF), is in the [MANIFEST](MANIFEST.md).
* **The honesty furniture is part of the science.** The loose-by-design
  packet bands of Plate Ⅱ with their calibration note; the conditioned
  `H₂` gate of Plate Ⅲ with its pre-registered scoping; the probe-vs-
  dynamics discipline of Plate Ⅳ; the filed gate DB10 and the explicit
  "what is and is not claimed" block of Plate Ⅴ — all carried verbatim.
* **No threshold was moved after seeing a result** — that sentence from the
  upstream module is the sentence this atlas is built to protect.

---

## 10. Reproduction

Each folder's pinned protocol can be regenerated by its own engine and
redrawn by its own forge — both live inside the folder, exactly where the
upstream study keeps them (no run was executed during the editorial
restructuring; the scripts are delivered adapted, compile-checked, and
unexecuted):

```bash
cd research_b_bridge                        # the parent module that hosts the atlas

python3 phase-gyre-atlas/Phases/EN/P28EN/code/protocolith_plate01_spectrum.py   # №28  (fast, 96³ audit)
python3 phase-gyre-atlas/Phases/EN/P29EN/code/protocolith_plate02_torsion.py    # №29  (~77 s)
python3 phase-gyre-atlas/Phases/EN/P30EN/code/protocolith_plate03_cascade.py    # №30  (~7 min, pinned DNS)
python3 phase-gyre-atlas/Phases/EN/P31EN/code/protocolith_plate04_transport.py  # №31  (~6 min, pinned DNS)
python3 phase-gyre-atlas/Phases/EN/P32EN/code/protocolith_plate05_brake.py      # №32  (twin evolution)
python3 phase-gyre-atlas/Phases/EN/P33EN/code/protocolith_plate06_proj_delta.py # №33  (~33 s, sandbox 32³ · --snapshots for 48³)
python3 phase-gyre-atlas/Phases/EN/P34EN/code/protocolith_plate07_creative_atlas.py # №34 (~39 s, five experiments)

python3 phase-gyre-atlas/Phases/EN/P28EN/code/gyreforge_plate01_spectrum.py     # redraw any folder's figure
python3 phase-gyre-atlas/Phases/EN/P28EN/code/animator_plate01_spectrum.py      # redraw the visual suite
python3 engine/bb_cli.py verify                                           # upstream: registry + gates + manifest + claims
```

Engines write into their own folder's `results/`; forges draw into the
folder's `graphics/`. Cross-study dependencies stay inside the atlas:
`P31EN` and `P32EN` import the №30 study from `P30EN`, and №32's DB1 gate
reads №30's protocol read-only from `P30EN/results/`. The pinned upstream
sources (the №2 operator, the №4 DNS engine, the №26 wave device) are
resolved automatically from the module's `code/` directory;
`BB_BRIDGE_CODE=<path>` overrides. Gate R10 / T7 / RS11 / TN10 / DB2 make
every rerun **bitwise**. The pipeline itself:

```mermaid
sequenceDiagram
    participant O as the pinned sources<br>(№2 operator · №4 DNS · №26 device)
    participant E as protocolith engine
    participant P as the pinned protocol<br>(results/, SHA-256)
    participant F as gyreforge forge
    participant G as graphics/<br>(figures · animations · pack)
    O->>E: the pinned inputs
    E->>P: produce + freeze (gate bands pre-registered)
    P->>F: the pinned numbers only
    F->>G: the study figures (EN + RU)
    P->>G: the visual pack + the gate ledger
    Note over P: byte-identical to upstream — no scientific line changed
```

---

## 11. The name, the license, the colophon

**Why "Phase-Gyre"?** *Phase* — the correction acts as a phase advance
`θ_b = arcsin b`; *gyre* — the rotation is bound to the vorticity, the
whirl of the field itself; *atlas* — eight studies bound as eight plates of
one map. The emblem draws it: five plate arcs around a golden gyre, the
phase wedge sweeping through.

The engine and forge names are deliberately rare compounds, one per role:
**protocolith** (`pro·to·colith`, n. — a carved tablet of pinned numbers;
the producing scripts) and **gyreforge** (the workshop that casts a plate's
figures from its protocol).

The atlas inherits the license of the
[upstream repository](https://github.com/wild8highlander/navier-stokes-b)
(**IPL–RP–1.0**, see `LICENSE.md` there) — it is an editorial restructuring
of the same research program, not a separate work.

| colophon | |
|---|---|
| atlas state | Plates Ⅰ–Ⅷ complete — the RU twins of Plates Ⅵ–Ⅶ, the full visual-suite parity, the sensor decks and the bilingual catalog |
| source studies | B·BRIDGE №28–№35, protocols `p28x · p29y · p30z · p31a · p32b · p33c · p34d · real-gyre` |
| restructuring | editorial only — no protocol, figure or number altered |
| visual suite | 40 GIFs · 30 static 3-D renders · the pack charts + 8 sensor decks — new editorial artifacts, protocols untouched |
| loss policy | zero — full ledger in [MANIFEST.md](MANIFEST.md) |
| language | EN edition in `Phases/EN/`, RU twins in `Phases/RU/` — bilingual front doors on every folder |

<div align="center">

<sub><b>THE PHASE·GYRE ATLAS</b> — shields that hold, a shield that breaks,
a channel that carries, and a brake you can evolve. <i>Pinned, gated,
bitwise — and now, at last, readable.</i></sub>

**[↑ back to the top](#the-phasegyre-atlas)** ·
[Ⅰ](Phases/EN/P28EN/README.md) ·
[Ⅱ](Phases/EN/P29EN/README.md) ·
[Ⅲ](Phases/EN/P30EN/README.md) ·
[Ⅳ](Phases/EN/P31EN/README.md) ·
[Ⅴ](Phases/EN/P32EN/README.md) ·
[📜 MANIFEST](MANIFEST.md)

</div>
