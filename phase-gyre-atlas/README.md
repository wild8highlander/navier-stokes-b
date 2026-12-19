<div align="center">

<img src="brand/phase-gyre-atlas-hero.svg" alt="The Phase-Gyre Atlas — five plates on the rotation response of the universal b-correction" width="100%"/>

# ⬢ THE PHASE·GYRE ATLAS

### **Five plates on the rotation response of the universal b-correction `B_θ` — from exact geometry to the dynamical brake on a real turbulent cascade**

**An editorial restructuring of B·BRIDGE studies №28–№32: pure English, zero data loss, every number still pinned to its byte-identical protocol.**

[![Plates](https://img.shields.io/badge/plates-5_studies_·_№28–№32-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#3-the-five-plates-at-a-glance)
[![Gates](https://img.shields.io/badge/gates-53_pass_·_1_filed_·_0_failed-2EA043?style=for-the-badge&labelColor=0B0F1A)](#6-the-gate-ledger)
[![Protocols](https://img.shields.io/badge/protocols-5_pinned_·_SHA--256_byte--identical-013243?style=for-the-badge&labelColor=0B0F1A)](MANIFEST.md)
[![Determinism](https://img.shields.io/badge/determinism-bitwise_reruns-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#9-provenance--honesty)
[![DNS](https://img.shields.io/badge/DNS-pinned_P4_48³_·_seed_424242-F7B733?style=for-the-badge&labelColor=0B0F1A)](#3-the-five-plates-at-a-glance)
[![Data loss](https://img.shields.io/badge/data_loss-zero_·_full_manifest-E4572E?style=for-the-badge&labelColor=0B0F1A)](MANIFEST.md)
[![Language](https://img.shields.io/badge/language-English_·_pure_edition-3776AB?style=for-the-badge&labelColor=0B0F1A)](MANIFEST.md)
[![Upstream](https://img.shields.io/badge/upstream-B·BRIDGE_module-8A87A6?style=for-the-badge&labelColor=0B0F1A)](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_b_bridge)

**Jump to a plate:**

[![I](https://img.shields.io/badge/Ⅰ-Response_Spectrum-38BDF8?style=for-the-badge&labelColor=0B0F1A)](docs/EN/P28EN/README.md)
[![II](https://img.shields.io/badge/Ⅱ-Frenet_Torsion-0E6E6E?style=for-the-badge&labelColor=0B0F1A)](docs/EN/P29EN/README.md)
[![III](https://img.shields.io/badge/Ⅲ-Real_Cascade-54318C?style=for-the-badge&labelColor=0B0F1A)](docs/EN/P30EN/README.md)
[![IV](https://img.shields.io/badge/Ⅳ-Transport_Audit-8A4B08?style=for-the-badge&labelColor=0B0F1A)](docs/EN/P31EN/README.md)
[![V](https://img.shields.io/badge/Ⅴ-Dynamical_Brake-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](docs/EN/P32EN/README.md)

</div>

---

> ### The one-line constants of the atlas
>
> **`b = 1/(4π + 2√3) = 0.06238119412102824`** — the universal polarization correction
> **`θ_b = arcsin b = 0.062421723636155446 rad ≈ 3.5765°`** — the phase angle of the rotation
>
> Everything below is what the rotation `B_θ` — the pointwise Rodrigues rotation of the velocity field about the **local vorticity axis** by `θ` — does to the invariants of turbulence, measured with pre-registered gates and pinned, byte-identical JSON protocols.

---

## Table of contents

1. [The atlas in sixty seconds](#1-the-atlas-in-sixty-seconds)
2. [What is this place](#2-what-is-this-place)
3. [The five plates at a glance](#3-the-five-plates-at-a-glance)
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
| What does `B_θ` preserve **exactly**? | The energy (a pointwise isometry, `ΔE/E ≤ 9.0·10⁻¹⁶`) and the helicity at first order (`H₁ = 0` to `≤ 1.3·10⁻¹⁸`) — on **any** field, synthetic or real | [Ⅰ](docs/EN/P28EN/README.md) · [Ⅲ](docs/EN/P30EN/README.md) |
| What does it merely **suppress**? | The enstrophy — but only on sign-symmetric **synthetic** fields (`Ω₁/Ω₀ ≤ 2.3·10⁻⁶`); on the **real cascade the near-shield breaks**: `Ω₁/Ω₀ = −0.289 ± 0.004`, odd/even ≈ 4, 24/24 snapshots | [Ⅲ](docs/EN/P30EN/README.md) |
| Where does the **linear response live**? | In the cubic Germano sector `F = ⟨u_i u_j S_ij⟩` — the only strong `O(θ)` channel on synthetic fields (`even/odd ≤ 7.5·10⁻⁴`) | [Ⅰ](docs/EN/P28EN/README.md) |
| Does **torsion** create a new leak? | No — the rotation tracks the Frenet frame **exactly** (phase dev `8.9·10⁻¹⁶` on a helix with `κ = 0.8, τ = 0.4`); the axis tilt remains the only track-leaving channel | [Ⅱ](docs/EN/P29EN/README.md) |
| Does the rotation **brake** the cascade? | **Yes, at probe level**: the core spectral flux weakens by `−1.52 %` at `θ_b` (24/24, odd, mirror flips the sign) — and **yes, dynamically**: evolved twins show a dissipation deficit `−1.80 %` → retained energy `+0.11 %`, 40× above the decoherent control | [Ⅳ](docs/EN/P31EN/README.md) · [Ⅴ](docs/EN/P32EN/README.md) |
| What is the **new geometric picture**? | The field splits into a fixed parallel component (35.4 % of the energy, `B_θ`-invariant) and a misaligned 64.6 % that carries the whole response; misalignment `μ = 0.778` on the real cascade, `μ = 0` is the Beltrami no-go | [Ⅲ](docs/EN/P30EN/README.md) |
| Is any of this **trusted**? | 53 of 54 pre-registered gates pass; the 54th (DB10, the Germano dynamics of the projected twin) is **honestly filed**, not hidden — and every protocol is bitwise reproducible | [Ledger](#6-the-gate-ledger) |

<details>
<summary><b>📖 The five-line abstract</b> (click to unfold)</summary>

> The universal polarization correction `b = 1/(4π + 2√3)` enters the program as a strictly geometric act: a pointwise rotation of the resolved velocity field about the local vorticity by the fixed angle `θ_b = arcsin b`. Five studies audit what that rotation does. On the operator's own geometry it is an exact energy symmetry, an exact first-order helicity symmetry, a near-shield for enstrophy, and a strong linear injector of the cubic Germano channel (№28); it tracks the Frenet frame of any vortex filament exactly under torsion (№29). On a real turbulent cascade the two exact shields survive unchanged, the enstrophy near-shield breaks (`Ω₁/Ω₀ = −0.289`, 24/24), and the field decomposes into a fixed parallel part (35.4 %) and the misaligned part that carries all the response (№30). The transport audit finds the core spectral flux brake-signed at probe level (`−1.52 %` at `θ_b`, odd) and discovers a compressive exchange channel worth `≈ 0.47·ε` (№31). The twin evolution closes the arc: under bitwise-shared forcing the rotated initial condition brakes the cascade — less dissipation, weaker core flux, retained energy — with the mirror rotation flipping every sign, 40× above the decoherent floor (№32).

</details>

---

## 2. What is this place

This folder is a **curated, pure-English edition** of five research studies —
**№28 – №32** — of the
[`B·BRIDGE`](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_b_bridge)
phase-coherence module, itself a self-verifying layer of the
[**navier-stokes-b**](https://github.com/wild8highlander/navier-stokes-b)
research program: the analytical route to global regularity of the 3D
Navier–Stokes equations built around the universal correction
`b = 1/(4π + 2√3)`.

The five studies form one continuous inquiry — **the rotation response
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

Two language trees, one layout everywhere. The `docs/RU/` tree carries the
upstream studies (the module's own folder pattern: `code/` · `graphics/` ·
`results/` + the formatted DOCX/PDF); the `docs/EN/` tree is the
pure-English edition, where each `PXXEN/` folder is one study, complete
and self-contained — the study text as the front-door `README.md`, its
pinned protocol in `results/`, its figures in `graphics/`, and its own
four generators in `code/` (the **engine** that produces the protocol, the
**forge** that draws the study figure, the **animator** and the **visual
pack** of the atlas's visual suite):

```text
phase-gyre-atlas/
├── README.md            this front page
├── MANIFEST.md          the zero-loss carry-over ledger
├── brand/               logo · avatar · animated hero · GIF
└── docs/                ← the folder-by-folder map: docs/README.md
    ├── EN/
    │   ├── P28EN/       №28 · Plate Ⅰ · the response spectrum
    │   ├── P29EN/       №29 · Plate Ⅱ · the Frenet torsion track
    │   ├── P30EN/       №30 · Plate Ⅲ · the real cascade
    │   ├── P31EN/       №31 · Plate Ⅳ · the transport audit
    │   └── P32EN/       №32 · Plate Ⅴ · the dynamical brake
    └── RU/              the upstream twins, the same pattern
        ├── P28 … P32/   code/ · graphics/ · results/ · DOCX/PDF
        └── (the atlas's visual suite is mirrored into graphics/)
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
    P1 -- "is the near-shield universal?" --> P3
    P2 -- "exact-tracking language" --> P3
    P3 -- "sensitivity is not braking" --> P4
    P4 -- "probe brake-sign −1.52 %" --> P5
    P5 -- "R13b executed" --> V["the brake is real, odd,<br>mirror-symmetric and 40× specific"]
```

---

## 3. The five plates at a glance

| Plate | Study | The question it answers | Headline verdict | Gates | Enter |
|---|---|---|---|---|---|
| **Ⅰ · The Response Spectrum** | №28 | Which invariants does `B_θ` preserve exactly, which merely, and where does the linear response live? | Two exact shields + one near-shield + one cubic channel; Beltrami fixed-point no-go | ✅ 14/14 | [→](docs/EN/P28EN/README.md) |
| **Ⅱ · The Frenet Torsion Track** | №29 | Does the b-rotation track the Frenet frame of a 3-D curve exactly under torsion? | **YES** — exact to `8.9·10⁻¹⁶`; torsion creates no new leak | ✅ 7/7 | [→](docs/EN/P29EN/README.md) |
| **Ⅲ · The Real Cascade** | №30 | Do the shields survive real turbulence? | Exact shields **survive**; the enstrophy near-shield **BREAKS** (`−0.289`, 24/24); fixed-point decomposition 35.4 % / 64.6 % | ✅ 11/11 | [→](docs/EN/P30EN/README.md) |
| **Ⅳ · The Transport Audit** | №31 | What does the rotation do to `E(k)`, `Π(k)`, `ε`? | Core flux `−1.52 %` at `θ_b` (odd, 24/24, brake-signed at probe level); compressive exchange `≈ 0.47·ε` | ✅ 10/10 | [→](docs/EN/P31EN/README.md) |
| **Ⅴ · The Dynamical Brake** | №32 | Does an **evolved** rotated initial condition actually brake the cascade? | Yes: `Δε_odd(0) = −1.80 %`, energy retained `+0.11 %`, mirror flips signs, 40× above decoherent floor | ✅ 11/12 · 🗂 DB10 filed | [→](docs/EN/P32EN/README.md) |

**Totals: 53 gates pass · 1 filed · 0 failed.** Every gate band was frozen
before its run; the honest-calibration notes and the filed gate are part of
the record (see [Provenance](#9-provenance--honesty)).

```mermaid
pie showData title The gate ledger of the atlas (54 pre-registered gates)
    "passed" : 53
    "filed, not failed (DB10)" : 1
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

[![Plate I](https://img.shields.io/badge/open_the_plate-Ⅰ_·_№28-38BDF8?style=flat-square&labelColor=0B0F1A)](docs/EN/P28EN/README.md)

![Plate I — the response spectrum](docs/EN/P28EN/graphics/fig-plate01-response-spectrum.png)

Four synthetic fields (Gaussian, ABC Beltrami, Taylor–Green, helical) on a
96³ grid, five angles, one question. Panel **A** shows the odd/even
response spectrum normalised at `θ_b`; panel **C** the Beltrami fixed
point — `max|n × u| = 4.5·10⁻¹⁴`, the correction does literally nothing —
against the misaligned fields (`μ = 0.75–1.00`); panels **B, D** the
second-order laws and the cubic channel with its even part suppressed by
eight orders of magnitude.

### Plate Ⅱ — the 3-D torsion channel (№29)

[![Plate II](https://img.shields.io/badge/open_the_plate-Ⅱ_·_№29-0E6E6E?style=flat-square&labelColor=0B0F1A)](docs/EN/P29EN/README.md)

![Plate II — the 3-D torsion channel](docs/EN/P29EN/graphics/fig-plate02-frenet-torsion.png)

A constant-torsion helix (`κ = 0.8`, `τ = 0.4`, `∫τ dℓ = +11.23`), the two
3-D lemniscates of №26 and the planar control. The phase advance relative
to the Frenet frame is exactly `θ` on **every** curve — torsion commutes
with the rotation, because both are rotations about the same tangent. The
packet holonomy is a separate, bounded, curve-dependent `O(1)` effect
(`H = 1.78–2.92`).

### Plate Ⅲ — the response spectrum on the real cascade (№30)

[![Plate III](https://img.shields.io/badge/open_the_plate-Ⅲ_·_№30-54318C?style=flat-square&labelColor=0B0F1A)](docs/EN/P30EN/README.md)

![Plate III — the response spectrum on the real cascade](docs/EN/P30EN/graphics/fig-plate03-real-cascade.png)

The same four functionals, now on 24 snapshots of the pinned P4 DNS. Panel
**B** is the plot of the decade: `Ω₁/Ω₀` per snapshot, consistently
negative at `−0.289 ± 0.004` — the near-shield of the synthetic track does
not survive real turbulence. Panels **C, D** confirm the orders stay clean
and the fixed-point decomposition (`μ = 0.778`, parallel fraction 0.354)
is essentially constant across the decay window.

### Plate Ⅳ — the transport audit (№31)

[![Plate IV](https://img.shields.io/badge/open_the_plate-Ⅳ_·_№31-8A4B08?style=flat-square&labelColor=0B0F1A)](docs/EN/P31EN/README.md)

![Plate IV — the transport audit](docs/EN/P31EN/graphics/fig-plate04-transport-audit.png)

The transport profile `Π₀(kc)` of the pinned Leray engine, and what the
rotation does to it: the projected probe weakens the core flux by
`−1.52 %` (panel B, 24/24, odd), the compressive channel obeys its exact
`θ²` law at `1.12×` the twist-defect source (panel C), and the raw probe
exchanges `≈ 0.47·ε` with the solenoidal subsystem (panel D) — the largest
`O(θ)` transport coupling in the program.

### Plate Ⅴ — the dynamical brake test (№32)

[![Plate V](https://img.shields.io/badge/open_the_plate-Ⅴ_·_№32-9B2C2C?style=flat-square&labelColor=0B0F1A)](docs/EN/P32EN/README.md)

![Plate V — the dynamical brake test](docs/EN/P32EN/graphics/fig-plate05-dynamical-brake.png)

The executed R13b: four families of twins (`sol±`, `raw±`, `dec±`,
`draw±`) evolve for 120 steps under a **bitwise-shared** forcing
realization. The dissipation ledger starts at exactly №30's prediction
(`−1.80 %`), the energy ledger climbs from the shield level to `+0.11 %`
(the forward twin retains energy), the decoherent control sits ~40× lower
— the brake is the phase coherence with `ω̂`, not the perturbation size.

### 🌀 The gyre spinner

The atlas emblem: five plate arcs around the golden gyre, with the phase
wedge sweeping `θ`. One dot per plate, phase-locked.

<img src="brand/gyre-spinner.gif" alt="the Phase-Gyre spinner: five plate arcs, the golden gyre and the sweeping phase wedge" width="320"/>

### 🎬 The visual suite — animations and 3-D renders

The atlas's own visual suite (new editorial artifacts, marked ✨ in the
[MANIFEST](MANIFEST.md)): twelve animated GIFs, fourteen static 3-D
renders and twenty visual-pack charts. Every number drawn is the pinned
protocol's; the 3-D fields are the studies' own objects — and the №30
isosurfaces below are the **real pinned P4 cascade** (48³, seed 424242),
not an illustration.

| the plate | the animation (open the folder for the rest) |
|---|---|
| Ⅰ · №28 | ![the ABC Beltrami field rotating](docs/EN/P28EN/graphics/animations/field-abc-beltrami.gif) |
| Ⅱ · №29 | ![the Frenet trihedron T·N·B sweeping the pinned helix](docs/EN/P29EN/graphics/animations/frenet-trihedron.gif) |
| Ⅲ · №30 | ![the real cascade — vorticity isosurfaces of the pinned window](docs/EN/P30EN/graphics/animations/real-cascade-turbulence.gif) |
| Ⅳ · №31 | ![the measured response surface ΔΠ(θ, t) orbiting](docs/EN/P31EN/graphics/animations/response-surface_en.gif) |
| Ⅴ · №32 | ![the twins' dissipation ledger diverging](docs/EN/P32EN/graphics/animations/brake-twins_en.gif) |

Each plate folder carries its full suite — the second №28 animation
(Taylor–Green), the static renders (`graphics/renders/`), and the
visual-pack charts (`graphics/pack-*_en{A,B}`) — and the RU tree carries
the same, language-neutral renders plus the RU-labelled charts. The whole
suite regenerates from `code/` in every folder:

```bash
python3 phase-gyre-atlas/docs/EN/P30EN/code/animator_plate03_cascade.py    # the real-cascade GIF
python3 phase-gyre-atlas/docs/EN/P30EN/code/visualpack_plate03_cascade.py # the pack charts (EN + RU)
```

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
| **atlas total** | — | **54** | **53 pass · 1 filed · 0 failed** |

What "filed" means: gate DB10 asked whether the clean solenoidal twin
reproduces №30's forward Germano b-shift. It does not (ratio `0.993`, no
dynamical drift at `t = 60/120`) — the honest outcome is recorded as a
**finding with a registered continuation** (R14d: is the shift carried by
the compressive component the projection removes?), not as a pass, not as
a failure, and not swept under the rug. The brake sign claims themselves
hold **24/24**.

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
steps.** №30 proved only that `Ω₁/Ω₀` is a sensitivity coefficient — it
explicitly forbade reading it as braking. №31 measured the actual transport
diagnostics and found the forward rotation brake-signed at probe level
(`−1.52 %` core flux, odd, mirror-symmetric). №32 evolved the field and
converted the probe signature into a dynamical ledger: less dissipation,
weaker core flux, retained energy — under identical forcing, verified
bitwise by an identity twin, 40× above the decoherent control. The
operational definition of "brake" (three odd ledgers, mirror-flipped) was
fixed **before** the run.

**The compressive channel is a genuinely new object.** The rotated field is
not incompressible: `div(B_θu) = θ·[u·(∇×n) − |ω|] + O(θ²)`, an exact
twist-defect source, with an exact `θ²` energy law at `1.12×` that source
and an `O(θ)` exchange of `≈ 0.47·ε` with the solenoidal subsystem. №32
refines the picture further: the Leray engine does not strip the
compression on the first step — the compression **cannot be touched** by
the cascade at all (exact mode-by-mode law, verified to `3·10⁻¹⁴`) and
decays only viscously while feeding the solenoidal budget through
advection. Any future DNS continuation must carry this channel as a
diagnostic.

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
(Plate Ⅲ); R14a the dose ladder, R14b the chronic protocol, R14c the
long-term decorrelation beyond 0.48 turnover times, R14d the
compressible-carried hypothesis of the Germano b-shift (Plate Ⅴ).

### The program arc, as a timeline

The five plates stand on the module's pinned foundations — the operator of
№2, the DNS protocol of №4, the wave device of №26, the audited engine of
№27 — and walk from pure geometry to dynamics:

```mermaid
timeline
    title The B·BRIDGE program arc
    Foundations : №2 the operator B·θ — the two-route split : №4 the pinned DNS protocol (48³, seed 424242) : №26 the wave device — exact phase advance : №27 the audited v2-g0fix engine
    Geometry : №28 the response spectrum — 2 shields, 1 near-shield, 1 channel : №29 the Frenet torsion track — exact under torsion
    Reality : №30 the real cascade — the near-shield breaks (−0.289, 24/24)
    Transport : №31 the audit — brake-signed at probe level (−1.52%)
    Dynamics : №32 the dynamical brake — the twins verdict (−1.80%, 40× over floor)
```

---

## 8. How to read the atlas

| You have… | Read this | Time |
|---|---|---|
| one minute | the [sixty-second table](#1-the-atlas-in-sixty-seconds) + the [master table](#4-the-master-table-the-response-spectrum) | 1 min |
| one coffee | Plate Ⅲ ([P30EN](docs/EN/P30EN/README.md)), then Plate Ⅴ ([P32EN](docs/EN/P32EN/README.md)) — the break and the brake | 15 min |
| an evening | all five plates in order, following the arc map: [P28EN](docs/EN/P28EN/README.md) → [P29EN](docs/EN/P29EN/README.md) → [P30EN](docs/EN/P30EN/README.md) → [P31EN](docs/EN/P31EN/README.md) → [P32EN](docs/EN/P32EN/README.md) | 60–90 min |
| a navigator | the folder-by-folder map [docs/README.md](docs/README.md) — what is inside every `PXXEN/` and how the folders depend on each other | 5 min |
| an audit mandate | the [MANIFEST](MANIFEST.md) → the five `protocol/` JSONs → the gate tables → `bb claims` upstream | as long as it takes |

Every plate is self-contained: it opens with an info table (protocol,
engine, forge, scope), shows its figure, then walks the question, the
setup, the laws (all measured numbers), the headline table, the gate table,
the honest-calibration notes, the consequences and the reproduction
commands. Breadcrumbs on every plate return here or step to the next plate.

The atlas is scrollable end-to-end: five plates, five figures, five gate
tables, zero dead ends.

---

## 9. Provenance & honesty

* **Where everything came from.** Upstream studies №28–№32 of the B·BRIDGE
  module (authored upstream at `research_col_smar/research_b_bridge/docs/P28 … P32`
  and now carried, restructured, in this atlas's `docs/RU/P28 … P32`),
  authored within the pinned DNS protocol of №4 (48³, `ν = 0.0035`,
  seed 424242) and the audited v2-g0fix engine (№27). All five protocols
  are dated **2026-12-18** and were produced in single deterministic runs.
* **What this edition changed.** Structure, names, navigation, language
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

python3 phase-gyre-atlas/docs/EN/P28EN/code/protocolith_plate01_spectrum.py   # №28  (fast, 96³ audit)
python3 phase-gyre-atlas/docs/EN/P29EN/code/protocolith_plate02_torsion.py    # №29  (~77 s)
python3 phase-gyre-atlas/docs/EN/P30EN/code/protocolith_plate03_cascade.py    # №30  (~7 min, pinned DNS)
python3 phase-gyre-atlas/docs/EN/P31EN/code/protocolith_plate04_transport.py  # №31  (~6 min, pinned DNS)
python3 phase-gyre-atlas/docs/EN/P32EN/code/protocolith_plate05_brake.py      # №32  (twin evolution)

python3 phase-gyre-atlas/docs/EN/P28EN/code/gyreforge_plate01_spectrum.py     # redraw any folder's figure
python3 phase-gyre-atlas/docs/EN/P28EN/code/animator_plate01_spectrum.py      # redraw the visual suite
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
whirl of the field itself; *atlas* — five studies bound as five plates of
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
| edition | Phase-Gyre Atlas, **third release** — the `docs/RU + docs/EN` two-tree layout and the visual suite |
| source studies | B·BRIDGE №28–№32, protocols `p28x · p29y · p30z · p31a · p32b` |
| source date | 2026-12-18 |
| restructuring | editorial only — no protocol, figure or number altered |
| visual suite | 12 GIFs · 14 static 3-D renders · 20 pack charts — new editorial artifacts, protocols untouched |
| loss policy | zero — full ledger in [MANIFEST.md](MANIFEST.md) |
| language | English edition in `docs/EN/`, the upstream RU twins in `docs/RU/` |

<div align="center">

<sub><b>THE PHASE·GYRE ATLAS</b> — shields that hold, a shield that breaks,
a channel that carries, and a brake you can evolve. <i>Pinned, gated,
bitwise — and now, at last, readable.</i></sub>

**[↑ back to the top](#the-phasegyre-atlas)** ·
[Ⅰ](docs/EN/P28EN/README.md) ·
[Ⅱ](docs/EN/P29EN/README.md) ·
[Ⅲ](docs/EN/P30EN/README.md) ·
[Ⅳ](docs/EN/P31EN/README.md) ·
[Ⅴ](docs/EN/P32EN/README.md) ·
[📜 MANIFEST](MANIFEST.md)

</div>
