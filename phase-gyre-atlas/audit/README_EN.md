<div align="center">

<img src="../brand/modules/audit-header.svg" alt="audit" width="100%"/>

</div>

## The audit, as one diagram

```mermaid
flowchart LR
    P["the pinned protocols<br/>No. 28 - No. 35, byte-identical"] --> E["the audit engines<br/>crosschecks · independent B_theta · proofs"]
    E --> D["the reproduced protocols<br/>diffed against the pins"]
    D --> G["the gate ledger<br/>71 pass - 3 filed - 0 failed"]
    G --> S["the six studies S1-S6<br/>sweeps · proofs · 3-D"]
    classDef src fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    classDef mid fill:#1E293B,stroke:#94A3B8,stroke-width:1.5px,color:#F1F5F9;
    classDef this fill:#2EA043,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    class P src
    class E this
    class D mid
    class G mid
    class S mid
```
# Phase·Gyre — Full Creative Pack

**github.com/wild8highlander/navier-stokes-b · phase-gyre-atlas**

This pack is the complete collection: a scientific audit of the atlas plus a
creative continuation with full 3-D models. Bilingual: RU / EN.

---

## 📦 Pack map

```
phase-gyre-creative-pack/
├── README.md · README.ru.md · README_EN.md   ← you are here
├── REPORT_RU.md · REPORT_EN.md               ← the full audit report
├── audit/                                    ← the evidence base
│   ├── results/    checksum_audit, numbers_crosscheck (26/26),
│   │               independent_btheta (laws G1–G7), reproduction_audit,
│   │               response_surface, fig_misalignment_sweep
│   ├── reproduced/ reproduced protocols P28–P34
│   └── pinned/     8 canonical protocols (P28–P34 + real-gyre)
├── studies/                                  ← creative studies
│   ├── S1_misalignment_sweep/    F₁(µ) ≈ k·µ√(1−µ²)  (NEW law)
│   ├── S2_response_surface/      Ω(µ, θ) — the response surface
│   ├── S3_models3d/              the 3D model catalog
│   └── S4_braking_law/           FULL proof of the braking law of water
│                                 and air from NS via the b-correction
│   └── S5_real_physics/          the proof on REAL physics: Biot–Savart,
│                                 J₀ derived, Lamb–Oseen, measured vortices
│   └── S6_scifi_3d_engine/       full-scale 3D engine of the proof +
│                                 sci-fi 3D video (real physics only)
├── models3d/                                 ← full 3D models
│   ├── stl/ obj/    7 printable / 3D-suite models
│   ├── renders/     10 renders
│   ├── scifi_video/          sci-fi 3D video: mp4 + gif + 30 stills
│   ├── scifi_engine/index.html  ← interactive 3D engine of the proof (offline)
│   └── viewer/index.html  ← INTERACTIVE 3D viewer (offline)
├── art/                                      ← the creative poster & streamlines
└── code/                                     ← all reproducibility code
    ├── creative_lab.py · meshkit.py          ← the model & art builder
    ├── braking_law_proof.py · real_physics_proof.py · scifi_engine.py
    │                                 ← S4/S5 proofs + the 3D engine
    └── audit scripts (verify_checksums, rerun_engine, compare_protocols,
        independent_btheta, crosscheck_numbers, make_sweep_figure …)
```

## 🧪 Key scientific results (details in REPORT_EN.md)

- **Provenance:** 513/513 atlas hashes match; EN/RU pairs byte-identical.
- **Reproduction:** P29 — bitwise; P30–P34 — reproduced; P28 — reproduced
  (2 noisy 0/0 metrics); **zero divergence** across 74 gates.
- **26/26** headline atlas numbers independently cross-checked.
- **Independent B_θ implementation** (from scratch): G1–G7 confirmed;
  linearity in µ (G7b) **falsified**.
- **NEW law (S1):** F₁(µ) ≈ −0.252·µ√(1−µ²), R² = 0.909;
  the response is exactly 0 at µ = 0 — the family-level Beltrami no-go.
- **The braking law of water and air (S4):** from NS via the b-correction —
  Ω_n = Ω₀·cosⁿ(θ_b); decrement 0.194760 % of vorticity per capture cycle
  (e-fold = 1308.7 revolutions); dissipation ledger Δε_odd = θ_b·Ω₁/Ω₀ = −1.80 %;
  water and air differ only in their clock T = L/U.
- **Real physics (S5):** the unit J₀ is DERIVED from the Biot–Savart field
  (raw exchange 12.7 %/cycle → tangential channel 1.5 % → 1 − cos θ_b);
  the full law **Ω(t) = Ω₀·cosⁿθ_b · c₀²/(c₀² + 4νt)** — the exact
  Lamb–Oseen spin-down × brake; checked against Chelton 2011 (eddies, 32
  weeks), radar tornadoes (~20 min), P35 and SWOT.
- **3D engine + sci-fi video (S6):** full-scale engine
  `code/scifi_engine.py` — 5 scenes on REAL physics (Biot–Savart RK2,
  Kirchhoff triad, capture cycle, Lamb–Oseen); video
  `models3d/scifi_video/phase_gyre_scifi.mp4` (44 s, constants HUD)
  and the interactive engine `models3d/scifi_engine/index.html` (offline).

## 🎨 The creative part

- **7 full 3-D models** (STL + OBJ): vortex tubes before/after B_θ, the
  Beltrami fixed-point sculpture, the Phase-Gyre ribbon, the holonomy torus,
  the response-surface sculpture, plus the exaggerated gyre twist (θ = 25°).
- **Interactive viewer** `models3d/viewer/index.html` — offline, drag-rotate,
  wheel-zoom, all meshes embedded.
- **Art:** the poster `art/phase_gyre_creative_poster.png`, before/after
  streamlines.
- **Studies S1–S3** — with atlas-style protocols (gates, honesty sections).

## ▶️ Quick start

1. Open `REPORT_EN.md` — the full audit report.
2. Open `models3d/viewer/index.html` in a browser — the 3-D models.
3. `studies/S1_misalignment_sweep/` — the new F₁(µ) law.
4. Printing: `models3d/stl/*.stl` (see `studies/S3_models3d/README_EN.md`).

Reproduction: `python3 code/creative_lab.py` (~70 s) rebuilds the models,
renders, art and viewer.

## ⚖️ Honesty

All gates are pre-registered; falsified predictions are published as
falsifications. Exaggerated visuals are labelled. The audit is independent of
the atlas authors; no divergence was found in any of the 74 gates.
