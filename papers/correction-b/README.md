<!-- nsb-brand:v1 -->
<p align="center">
  <img src="../../assets/brand/header_core.svg" alt="the b-correction — unit circle with the theta_b angle" width="100%"/>
</p>

# `papers/correction-b/` — the Full NSE Regularity Paper

> **Navigation:** [`papers`](../README.md) › **`correction-b`**

![Format](https://img.shields.io/badge/Format-PDF-D0021B?style=flat-square&logo=adobeacrobatreader&logoColor=white) ![License](https://img.shields.io/badge/License-IPL--RP--1.0-red?style=flat-square)

The full journal-style article of the program: the derivation of
`b = 1/(4π + 2√3)` from the Kirchhoff point-vortex system, the polarization
twist and its Rodrigues form, the analytical proof of global regularity of
the 3D Navier–Stokes equations without artificial dissipation, and the
numerical stress tests that cross-reference the pinned protocols.

## Files

| File | Size | Role |
|---|---|---|
| [`main.pdf`](main.pdf) | ~2.3 MB | the circulating copy under the plain name (the same document as `main_v2`, independently compiled — differs only in the embedded timestamp) |
| [`main_v2.pdf`](main_v2.pdf) | ~2.3 MB | the revision-stamped name — quote and cite this one |
| [`derivation/`](derivation/README.md) | ~900 KB | **Papers 2–3 — the capture-cycle mechanism and the wave coupling** (December 2026): `b = 1/(4π+2√3)` as the radius share of the closed cycle (one radius of path per cycle; the chords themselves are `2√3·b ≈ 0.216` of the path), `main.pdf` (the audit) + `capture_cycle.pdf` (the mechanism), scripts and pinned JSON |

**Lean 4 formalization.** The capture-cycle construction is machine-checked
in [`verification/lean4/CaptureCycle.lean`](../../verification/lean4/CaptureCycle.lean)
(48 theorems, 20 definitions, 0 `sorry`): the path `2πR+√3R+2πR+√3R = (4π+2√3)R`, the radius
share `b = R/P` with scale invariance (and the exact disambiguation
`chordShare_ne_b`: the chord share `2√3·b ≈ 0.216` is not the constant), the
uniqueness of the decomposition `4π+2√3 = 2πr+√3c` (via the classical
irrationality of `π²`, Legendre 1794), the complex-plane section (the chord
is `R|e^{2iπ/3}−1|`, the braking unit is `(√(P²−R²)+iR)/P` with `Im = R/P`),
the dual time convention (per cycle: decrement 0.194760%; per revolution:
`cos^{1/2.5513}θ_b`, decrement 0.076382%, e-folding 1308.7 revolutions), the
closed forms `cos θ_b = √(1−b²)`,
`γ_step = −½ln(1−b²)`, `T_cyc = (2+√3/π)T`, the decay law `Ω_n = Ω₀cosⁿθ_b`,
and the spectral corrections — with the honesty register (exact / declared /
hypothesis) mirrored from Paper 2. Companion notes:
[`CaptureCycle.NOTES.md`](../../verification/lean4/CaptureCycle.NOTES.md),
fix log: [`docs/AUDIT_FIXES.md`](../../verification/lean4/docs/AUDIT_FIXES.md).

## Reading path

1. Skim the introduction and the statement of the main theorem;
2. read the Kirchhoff derivation — where the constant comes from and why
   it is what it is;
3. read the regularity argument with
   [`verification/section2_preprint/`](../../verification/section2_preprint/README.md)
   open beside it — every estimate in the text is an assertion there;
4. finish with the numerical section and
   [`data/results/`](../../data/results/README.md).

## Source and traceability

The compilable LaTeX source is [`src/main/main_v2.tex`](../../src/main/README.md)
(the twin `main.pdf`/`main_v2.pdf` names resolve to the same bytes; the
source tracks the stamped name). Any wording can be diffed against the
source, and any number against the JSON protocols — the PDF is a
projection, not an authority.

---

---

Navigation: [repository root](../../README.md) · [papers](../README.md) · [src/main](../../src/main/README.md) · [IPL-RP-1.0](../../LICENSE.md)

*Part of [wild8highlander/navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) - (c) 2026 Isaev Iskhak Khamzatovich, all rights reserved.*

