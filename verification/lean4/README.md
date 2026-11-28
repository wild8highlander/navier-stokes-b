<!-- nsb-brand:v1 -->
<p align="center">
  <img src="../../assets/brand/header_verification.svg" alt="verification matrix — cells lighting up" width="100%"/>
</p>

# `lean4/` — the Lean 4 formal core

> **Navigation:** [repository root](../../README.md) › [verification](../README.md) › **`lean4`**

![Language](https://img.shields.io/badge/Lean_4_·_Mathlib4_v4.14.0-blue?style=flat-square)
![Core](https://img.shields.io/badge/NsbCore-8_modules-2B579A?style=flat-square)
![Theorems](https://img.shields.io/badge/118_theorems_·_0_sorry-2EA043?style=flat-square)
![Trust base](https://img.shields.io/badge/AxiomAudit-48_prints-FF8C00?style=flat-square)
![License](https://img.shields.io/badge/License-IPL--RP--1.0-red?style=flat-square)

---

Lean 4 is the formal tier of the verification framework: the structural
facts behind the b-correction program are stated as named theorems and
machine-checked against Mathlib. The package `NsbCore` (defined in
[`lakefile.lean`](lakefile.lean)) is eight modules; the trust base is
honest and enumerable — there are **no `sorry`s, no `admit`s and no
project axioms** anywhere in the core, and the axiom dependencies of 48
central theorems are printed in
[`Tests/AxiomAudit.lean`](Tests/AxiomAudit.lean) so a reviewer can see
the full dependency set (only `propext`, `Quot.sound`,
`Classical.choice`) with one command.

Where a statement is *not* formalized, the module says so in a comment
instead of faking it — the empty placeholder axioms that once existed
were removed on 2026-11-07, together with the theorems that depended on
them. What remains is exactly what the kernel checked.


## Visual checks (generated from the formalized model)

![b-braking protocol](assets/braking_protocol.gif)
*The braking protocol on a divergence-free Fourier mode: the amplitude
factor is exactly `cos^n(dt·θ_b)` per step — machine-checked
(`Braking2D.vort_brakingIter`, `InfiniteTime.vort_tendsto_zero`).*

![KdV soliton](assets/kdv_soliton.gif)
*The sech² traveling wave — machine-checked to solve
`u_t + 6·u·u_x + u_xxx = 0` (`Section4.soliton_solves_kdv`).*

![Infinite horizon](assets/infinite_horizon.gif)
*Energy of iterations is antitone and converges; |vorticity| decays
geometrically to zero (`InfiniteTime.energy_iter_tendsto`,
`InfiniteTime.protocol_global_2d`).*

## Build

```bash
cd verification/lean4
lake build                              # type-check every module
lake env lean Tests/AxiomAudit.lean     # print the axiom bases (30 theorems)
lake exe check                          # the runtime banner + theorem count
```

Toolchain: Lean `v4.14.0` ([lean-toolchain](lean-toolchain)), Mathlib
pinned to `v4.14.0`. Install [elan](https://leanprover.github.io/lean4)
first; without it every `lake`-dependent check in this repository skips
honestly instead of pretending.

## Module map

| Module | Theorems | Content |
|---|---|---|
| [`Foundation.lean`](Foundation.lean) | 2 | the constant `bCorrection = π/(4π² + 2π√3) = 1/(4π + 2√3)`: positivity and `b < 1` (namespace `Nsb`) |
| [`Basic.lean`](Basic.lean) (S1) | 16 | `0.062 < b < 0.063`, `sin θ_b = b`, and the Rodrigues rotation algebra: `rodrigues_orthogonal`, `R_b_orthogonal`, `R_b_det_one`, `R_b_preserves_norm` |
| [`BrakingForm.lean`](BrakingForm.lean) | 47 | three namespaces: **`Braking2D`** — the braking protocol on Leray modes (div-free single step, iterated superposition, energy bounds, the BKM factor); **`Protocol`** — the protocol ODE form and the γ_eff limit theorems (`sin x/x`, `ln cos`, `γ_eff → b`); **`VortexTube`** — the vortex-tube identities, `sin θ_b` equals the Kirchhoff value |
| [`ProofChain.lean`](ProofChain.lean) (S2) | 6 | `α = √168/(2π)`, `L_min = 2π/√168 = 1/α`, `γ = α·b·L_min = b`, analytic bounds `2 < α < 2.1`, `L_min < 1` |
| [`Soliton.lean`](Soliton.lean) (S4) | 20 | the KdV soliton `u = (c/2)·sech²(√c(x−ct)/2)`: ★ **full machine-checked proof** that it solves `u_t + 6·u·u_x + u_xxx = 0` (`soliton_solves_kdv`) — elementary sech/tanh lemmas → profile derivatives → second-order ODE `F'' = cF − 3F²` → third order → KdV assembly; the Miura map remains open, stated openly |
| [`InfiniteTime.lean`](InfiniteTime.lean) (S6) | 13 | ★ **infinite horizon**: `cos^n φ → 0`; vorticity of a mode and of a finite mode superposition decays to zero as `n → ∞`; energy of iterations is antitone and converges; ★ global protocol theorem in the 2D model (div-free preservation + no energy injection + vorticity decay, with an honest real-wavenumber hypothesis — the complex-`k` Leray projection is *not* energy-nondecreasing, stated openly) |
| [`Bridge3D.lean`](Bridge3D.lean) (S7) | 3 | ★ **explicit bridge hypothesis** to 3D global regularity: exponential decay hypothesis (`HypothesisExpDecay`, passed as an argument — not an axiom) yields uniform-in-time vorticity integrability `∫₀ᵀ ω ≤ ω₀/γ` — the integral part of the BKM-type continuation criterion; the discrete protocol reproduces exponential decay via `γ_eff(dt)`; the gap to the full 3D Navier–Stokes equations remains open and is marked as such |
| [`KleinQuartic.lean`](KleinQuartic.lean) (S5) | 1 | the Klein polynomial `x³y + y³z + z³x`, box-counting dimension `ln 168/ln 7`, and `klein_bridge_implies_nse_regularity` |

Auxiliary files: [`Main.lean`](Main.lean) (the `check` executable —
prints the module list and `totalVerifiedTheorems = 72`, a count the
pytest suite re-derives from the sources), and
[`braking_symbolic_check.py`](braking_symbolic_check.py), a stdlib-only
symbolic spot-check of the braking-form algebra.

## The trust base, mechanically

```bash
$ lake env lean Tests/AxiomAudit.lean
```

Each of the 30 `#print axioms` lines reports the axiom dependencies of
one theorem. The allowed set is `{propext, Quot.sound,
Classical.choice, Lean.ofReduceBool}` — everything else is a red flag.
The check runs automatically inside `verification/tests/test_lean_core.py`
when `lake` is available (it parses the output and fails on any axiom
outside the allowed set), and the static part (counts, imports, no-sorry)
always runs via [`tools/audit/audit_lean.py`](../tools/audit/README.md)
and `make audit` — no toolchain required.

## License

Part of **navier-stokes-b**, license IPL-RP-1.0. ([LICENSE.md](../../LICENSE.md)).
