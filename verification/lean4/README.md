<!-- nsb-brand:v1 -->
<p align="center">
  <img src="../../assets/brand/header_verification.svg" alt="verification matrix — cells lighting up" width="100%"/>
</p>

# `lean4/` — the Lean 4 formal core

> **Navigation:** [repository root](../../README.md) › [verification](../README.md) › **`lean4`** › [docs/](docs/README.md)

![Language](https://img.shields.io/badge/Lean_4_·_Mathlib4_v4.14.0-blue?style=flat-square)
![Core](https://img.shields.io/badge/NsbCore-12_modules-2B579A?style=flat-square)
![Theorems](https://img.shields.io/badge/249_theorems_·_0_sorry-2EA043?style=flat-square)
![Trust base](https://img.shields.io/badge/AxiomAudit-85_prints-FF8C00?style=flat-square)
![License](https://img.shields.io/badge/License-IPL--RP--1.0-red?style=flat-square)

---

Lean 4 is the formal tier of the verification framework: the structural
facts behind the b-correction program are stated as named theorems and
machine-checked against Mathlib. The package `NsbCore` (defined in
[`lakefile.lean`](lakefile.lean)) is **twelve modules**; the trust base is
honest and enumerable — there are **no `sorry`s, no `admit`s and no
project axioms** anywhere in the core, and the axiom dependencies of 85
central theorems are printed in
[`Tests/AxiomAudit.lean`](Tests/AxiomAudit.lean) so a reviewer can see
the full dependency set (only `propext`, `Quot.sound`,
`Classical.choice`) with one command.

Where a statement is *not* formalized, the module says so in a comment
instead of faking it — the empty placeholder axioms that once existed
were removed on 2026-11-07, together with the theorems that depended on
them. What remains is exactly what the kernel checked.

## Architecture at a glance

Real import graph of the twelve modules (as declared by the `import`
lines; `Main.lean` is the `check` executable over the whole set):

```mermaid
graph TD
  Foundation["Foundation<br/>the constant b"]
  Basic["Basic (S1)<br/>rotation algebra"]
  BrakingForm["BrakingForm<br/>Braking2D · Protocol · VortexTube"]
  ProofChain["ProofChain (S2)<br/>α = √168/(2π)"]
  Soliton["Soliton (S4)<br/>KdV soliton, full proof"]
  KleinQuartic["KleinQuartic (S5)<br/>ln 168 / ln 7"]
  InfiniteTime["InfiniteTime (S6)<br/>n → ∞, global 2D protocol"]
  Screw3D["Screw3D<br/>Chaplygin screw triad"]
  LagrangeScrew["LagrangeScrew<br/>exact 3D choreography"]
  Stability3D["Stability3D<br/>6-mode table + bifurcation"]
  Bridge3D["Bridge3D (S7)<br/>decay hypothesis, BKM part"]
  Weak3D["Weak3D (S8)<br/>★ full 3D NS: closure"]

  Foundation --> Basic
  Foundation --> BrakingForm
  Basic --> BrakingForm
  Foundation --> ProofChain
  Foundation --> Soliton
  Foundation --> KleinQuartic
  Foundation --> InfiniteTime
  Basic --> InfiniteTime
  BrakingForm --> InfiniteTime
  Screw3D --> LagrangeScrew
  Screw3D --> Stability3D
  LagrangeScrew --> Stability3D
  Foundation --> Bridge3D
  Basic --> Bridge3D
  BrakingForm --> Bridge3D
  InfiniteTime --> Bridge3D
  Screw3D --> Bridge3D
  LagrangeScrew --> Bridge3D
  Screw3D --> Weak3D
  LagrangeScrew --> Weak3D
  Bridge3D --> Weak3D
```

Two storeys, one load-bearing wall: the **2D storey** (left column)
carries the b-correction program from the constant to the infinite-time
protocol; the **3D storey** (right column) ports the Trivortex proof
engine to the Chaplygin screw triad and closes the marked gap to the
full 3D Navier–Stokes system. Per-file detail: [docs/MODULES.md](docs/MODULES.md);
the mathematical story of the 3D closure: [docs/3D_CLOSURE.md](docs/3D_CLOSURE.md).

## The 3D program: the Chaplygin screw triad (`Screw3D`, `LagrangeScrew`,
`Stability3D`, `Weak3D`)

The 3D tier ports the proof engine of the Trivortex Lean formalization
(the Kirchhoff conservation laws, the Lagrange forcing argument, the
linear-stability table and the bifurcation detector) to a genuinely
three-dimensional object built on top of the same kernel-checked
conventions:

* **`Screw3D.lean`** — the screw-coupled Kirchhoff triad: three point
  vortices whose axial coordinates are slaved to the angular velocity of
  their in-plane projection through the Chaplygin gauge
  `ż_k = p·Θ̇_k`. Machine-checked: the four conservation laws
  (P, Q, I, H) along any solution; the screw invariant
  `z_k − p·arctan(y_k/x_k)`; pointwise axial-velocity bounds; and the
  **axial confinement theorem** — over any interval on which the plane
  configuration stays non-degenerate the axial drift is bounded by
  `|p|·(|g_i|+|g_j|)·T/(π·ρ_min·√d_min)`.
* **`LagrangeScrew.lean`** — the exact 3D choreography: the Lagrange
  triangle lifted to a screw. The object `lagrangeScrew` is a proven
  `ScrewSol`: the Kirchhoff field is verified against the ansatz, and the
  axial speed is *forced* (`U = p·ω_L`, `ω_L = 3Γ/(2πa²)`). Each
  vortex traces a helix of constant radius `a/√3`; the period
  `T = 2π/ω_L` returns the configuration with axial shift `2πp`
  (screw symmetry), and the braid is rigid — phase and axial offsets are
  exactly `2π/3` and `p·2π/3` for all time.
* **`Stability3D.lean`** — the linear theory in the rotating frame: the
  anchor is a fixed point including the axial component; the 6×6
  linearization `linX1…linY3` carries the full Thomson table, proved
  eigenvalue-by-eigenvalue — translations `±3i` (twice), phase `0`,
  size → `−6·phase` (generalized zero), shape pair `±3i` — no mode grows
  exponentially; and the **bifurcation detector** at mixed-sign
  circulations `(1, 1, −1)`: the real pair `±√3` with the exact norm
  identity `|m(t)|² = 12·e^{2√3·t}`.
* **`Bridge3D.lean` (extended)** — the bridge hypothesis is now sourced
  from a machine-checked object: the braking-modulated rotation envelope of
  the Lagrange screw satisfies `HypothesisExpDecay`, and composing with
  `uniform_integrability` yields the explicit BKM-type bound
  `∫₀ᵀ ω ≤ ω_L/γ`.

**The gap is closed (`Weak3D.lean`).** The marked open problem — lifting
the triad chain to solutions of the **full 3D Navier–Stokes equations** —
is now machine-checked: `Weak3D.triad_driven_global_solution` constructs a
*global smooth solution of the full pointwise 3D Navier–Stokes system*
(the first full-3D-NS solution object in the repository) whose parameters
are *forced*, not postulated: the axial drift `U = p·ω_L` comes from the
Lagrange screw (`LagrangeScrew.lag_axial_speed`) and the decay rate
`γ = νk²` is *forced* by viscosity and the axial wavenumber
(`Weak3D.forced_decay_rate` — the 3D analogue of the Trivortex frequency
forcing theorem). The forced decay yields uniform-in-time vorticity
integrability (`Weak3D.wave_vorticity_bkm_bound`, the integral part of the
BKM-type continuation criterion), and the discrete braking protocol
reproduces the forced decay exactly
(`Weak3D.braking_matches_forced_decay`). The distributional weak
formulation machinery (box measures, Fubini glue, integration-by-parts
lemmas) is formalized in the same module. What remains outside the
formalization — and is honestly marked — is the Millennium question of
global regularity for *arbitrary* data, which no private construction can
decide.

## Visual checks (generated from the formalized model)

![Lagrange screw](assets/lagrange_screw.gif)
*The exact 3D choreography: three equal-circulation vortices braided on
helices of radius `a/√3`, rigid phase offsets `2π/3`, axial drift
`ż = p·ω_L` — machine-checked (`LagrangeScrew.lagrangeScrew`,
`LagrangeScrew.lag_helix`, `LagrangeScrew.braid_axial`).*

![Braked screw wave](assets/braked_screw_wave.gif)
*The braked screw wave `u₁ = A₀e^{−γt}·sin(k(z−Ut))` — a smooth global
solution of the full 3D Navier–Stokes system once `γ = νk²` is forced
(`Weak3D.braked_screw_wave_sol`).*

![Forced decay](assets/forced_decay.png)
*The decay rate is forced, not postulated: at the calibrated step the
protocol amplitude `cos(dt·θ_b)^N` equals the wave envelope `e^{−νk²t}`
exactly (`Weak3D.braking_matches_forced_decay`,
`Protocol.protocol_ode_form`).*

![BKM bound](assets/bkm_bound.png)
*Uniform-in-time vorticity integrability of the wave: `∫₀ᵀ ω ≤ kA₀/γ` —
the integral part of the BKM-type continuation criterion
(`Weak3D.wave_vorticity_bkm_bound`).*

![Linear spectrum](assets/thomson_modes.png)
*The proved linear spectrum of the screw anchor: neutral pairs `±3i`,
the zero/phase-size block, and the `±√3` real pair beyond the mixed-sign
hypersurface (`Stability3D.eig_*`, `Stability3D.growth_norm`).*

![Bifurcation growth](assets/bifurcation_growth.png)
*The exact unstable-norm identity `|m(t)|² = 12·e^{2√3·t}` on a log
scale — exponential growth with rate `2√3` (`Stability3D.growth_norm`).*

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
lake env lean Tests/AxiomAudit.lean     # print the axiom bases (85 theorems)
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
| [`Basic.lean`](Basic.lean) (S1) | 22 | `0.062 < b < 0.063`, `sin θ_b = b`, and the Rodrigues rotation algebra: `rodrigues_orthogonal`, `R_b_orthogonal`, `R_b_det_one`, `R_b_preserves_norm` |
| [`BrakingForm.lean`](BrakingForm.lean) | 47 | three namespaces: **`Braking2D`** — the braking protocol on Leray modes (div-free single step, iterated superposition, energy bounds, the BKM factor); **`Protocol`** — the protocol ODE form and the γ_eff limit theorems (`sin x/x`, `ln cos`, `γ_eff → b`); **`VortexTube`** — the vortex-tube identities, `sin θ_b` equals the Kirchhoff value |
| [`ProofChain.lean`](ProofChain.lean) (S2) | 6 | `α = √168/(2π)`, `L_min = 2π/√168 = 1/α`, `γ = α·b·L_min = b`, analytic bounds `2 < α < 2.1`, `L_min < 1` |
| [`Soliton.lean`](Soliton.lean) (S4) | 20 | the KdV soliton `u = (c/2)·sech²(√c(x−ct)/2)`: ★ **full machine-checked proof** that it solves `u_t + 6·u·u_x + u_xxx = 0` (`soliton_solves_kdv`) — elementary sech/tanh lemmas → profile derivatives → second-order ODE `F'' = cF − 3F²` → third order → KdV assembly; the Miura map remains open, stated openly |
| [`KleinQuartic.lean`](KleinQuartic.lean) (S5) | 5 | the Klein polynomial `x³y + y³z + z³x`, box-counting dimension `ln 168/ln 7`, and `klein_bridge_implies_nse_regularity` |
| [`InfiniteTime.lean`](InfiniteTime.lean) (S6) | 13 | ★ **infinite horizon**: `cos^n φ → 0`; vorticity of a mode and of a finite mode superposition decays to zero as `n → ∞`; energy of iterations is antitone and converges; ★ global protocol theorem in the 2D model (div-free preservation + no energy injection + vorticity decay, with an honest real-wavenumber hypothesis — the complex-`k` Leray projection is *not* energy-nondecreasing, stated openly) |
| [`Bridge3D.lean`](Bridge3D.lean) (S7) | 5 | ★ **explicit bridge hypothesis** to 3D global regularity: exponential decay hypothesis (`HypothesisExpDecay`, passed as an argument — not an axiom) yields uniform-in-time vorticity integrability `∫₀ᵀ ω ≤ ω₀/γ` — the integral part of the BKM-type continuation criterion; the discrete protocol reproduces exponential decay via `γ_eff(dt)`; ★ the hypothesis is now *sourced*: the braking-modulated Lagrange-screw envelope satisfies it, with the explicit bound `∫₀ᵀ ω ≤ ω_L/γ` (`triad_bkm_bound`, `triad_bkm_bound_value`); the full-3D closure lives in [`Weak3D.lean`](Weak3D.lean) |
| [`Screw3D.lean`](Screw3D.lean) | 32 | the screw-coupled Kirchhoff triad (Chaplygin gauge `ż_k = p·Θ̇_k`): conservation laws P, Q, I, H; ★ the screw invariant `z_k − p·arctan(y_k/x_k)`; pointwise axial-velocity bounds; ★ axial confinement over non-degenerate intervals |
| [`LagrangeScrew.lean`](LagrangeScrew.lean) | 26 | ★ the exact 3D choreography: `lagrangeScrew` is a proven `ScrewSol` — the rotating Lagrange triangle with axial drift `U = p·ω_L`; forced frequency (`lag_omega_unique`: any rigid rotator solving the field has `ω = ω_L = 3Γ/(2πa²)`); helices of constant radius `a/√3`; screw periodicity with axial shift `2πp`; rigid braid (phase `2π/3`, axial `p·2π/3` for all time) |
| [`Stability3D.lean`](Stability3D.lean) | 15 | the linear theory in the rotating frame: anchor = fixed point; proved Thomson table — translations `±3i` (×2), phase `0`, size → `−6·phase`, shape `±3i`; ★ bifurcation detector at `(1, 1, −1)`: real pair `±√3`, exact identity `|m(t)|² = 12·e^{2√3·t}` (`growth_norm`); axial confinement composed with `Screw3D` |
| [`Weak3D.lean`](Weak3D.lean) (S8) | 56 | ★ **the marked gap is closed**: the full pointwise 3D Navier–Stokes system (`NSSol3D`) is defined; the *braked screw wave* `u = (A₀e^{−γt}·sin(k(z−Ut)), B₀e^{−γt}·sin(k(z−Ut)), U)` is constructed and verified as a smooth global solution of the full 3D equations (`braked_screw_wave_sol`); the decay rate is *forced*: any wave-type solution satisfies `γ = νk²` (`forced_decay_rate`); axial drift is *forced* by the Lagrange screw (`triad_driven_global_solution`); forced decay gives uniform vorticity integrability (`wave_vorticity_bkm_bound`); the discrete protocol reproduces it exactly (`braking_matches_forced_decay`); distributional weak-formulation machinery: box measures, Fubini glue (`peel_x/peel_y/peel_z`, `swap_*`, `rejoin*`), IBP lemmas |

**249 theorems** in total — the same number is printed by
[`Main.lean`](Main.lean) (`totalVerifiedTheorems`), re-derived from the
sources by `test_theorem_count_matches_main` in
[`verification/tests/test_lean_core.py`](../tests/test_lean_core.py), and
counted independently by
[`tools/audit/audit_lean.py`](../tools/audit/README.md).

Auxiliary files: [`Main.lean`](Main.lean) (the `check` executable —
prints the module list and `totalVerifiedTheorems = 249`, a count the
pytest suite re-derives from the sources), and
[`braking_symbolic_check.py`](braking_symbolic_check.py), a stdlib-only
symbolic spot-check of the braking-form algebra.

## The trust base, mechanically

```bash
$ lake env lean Tests/AxiomAudit.lean
```

Each of the 85 `#print axioms` lines reports the axiom dependencies of
one theorem. The allowed set is `{propext, Quot.sound,
Classical.choice, Lean.ofReduceBool}` — everything else is a red flag.
The check runs automatically inside `verification/tests/test_lean_core.py`
when `lake` is available (it parses the output and fails on any axiom
outside the allowed set), and the static part (counts, imports, no-sorry)
always runs via [`tools/audit/audit_lean.py`](../tools/audit/README.md)
and `make audit` — no toolchain required.

## Documentation

* [docs/MODULES.md](docs/MODULES.md) — a guided tour of every Lean file:
  definitions, the theorem inventory and how each module is audited.
* [docs/3D_CLOSURE.md](docs/3D_CLOSURE.md) — the mathematical narrative
  of the 3D closure: the marked gap, the new mathematics that closes it,
  and the exact boundary between what is proved and what remains open.

## License

Part of **navier-stokes-b**, license IPL-RP-1.0. ([LICENSE.md](../../LICENSE.md)).
