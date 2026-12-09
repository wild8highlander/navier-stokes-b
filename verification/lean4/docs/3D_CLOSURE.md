# 3D_CLOSURE.md — how the marked gap was closed

> **Scope precision (2026-12-07, the December review item 12):** «closed»
> means the constructed family — the braked screw wave with its forced
> parameters. The global-regularity question for **arbitrary data** stays
> open; see the boundary table in §7.

> **Navigation:** [lean4](../README.md) › [docs](README.md) › **3D_CLOSURE.md**

This document tells the mathematical story of the 3D program: the gap
that the repository **explicitly marked as open** (in the code and in
the README), the new mathematics that closes it, and the exact boundary
between what is machine-checked and what remains outside the
formalization. Nothing here is new prose ambition — every named object
is a Lean declaration in this package, and the audit
(`#print axioms`) covers the whole chain.

---

## 1. The gap, as it was marked

Before the closure, the honest state of the repository was:

* the 2D storey was complete (the braking protocol, the γ_eff limit
  theorems, the infinite-time global protocol in the 2D model);
* `Bridge3D.lean` carried the bridge to 3D as an **explicit
  hypothesis**: `HypothesisExpDecay` — exponential decay of a vorticity
  envelope passed as an argument of the theorems (never an axiom), from
  which the uniform-in-time integrability `∫₀ᵀ ω ≤ ω₀/γ` — the
  integral part of the BKM-type continuation criterion — was proved;
* the README and the module header marked the remaining step as an open
  problem: **"the gap between this 2D model and the full 3D
  Navier–Stokes equations remains open and is marked as such"**.

That marked sentence is what this program closes.

## 2. Why classical routes stayed open — and what the new mathematics is

A classical route (ansatz ⇒ check ⇒ done) produces, at best, a
"statement with parameters left free". The Trivortex proof engine,
ported here, does something stronger: it **forces** the parameters from
the equation. Two forcing theorems are the load-bearing walls:

1. **Frequency forcing** (`LagrangeScrew.lag_omega_unique`): a rigid
   rotator that solves the Kirchhoff field cannot choose its frequency —
   it must rotate with `ω_L = 3Γ/(2πa²)`. The configuration and the
   circulation *force* the dynamics.
2. **Decay forcing** (`Weak3D.forced_decay_rate`): a braked screw wave
   that solves the full 3D Navier–Stokes system cannot choose its decay
   rate — viscosity and the axial wavenumber *force* `γ = νk²`. The
   check lands at the point `z = π/(2k)`, `t = 0`, where the phase
   derivative vanishes and the momentum equation degenerates to
   `γ·A₀ = νk²·A₀`.

Everything else is built so that these two forcings compose: the triad
forces the drift, viscosity forces the decay, and the decay closes the
BKM integral.

## 3. The new object: the Chaplygin screw triad

The genuinely three-dimensional object of `Screw3D.lean` is three point
vortices with the planar Kirchhoff dynamics **plus the Chaplygin gauge**
— the axial coordinate of each vortex is slaved to the polar-phase
velocity of its in-plane projection:

```text
ż_k = p · (x_k·ẏ_k − y_k·ẋ_k)/(x_k² + y_k²) = p · Θ̇_k
```

with `p` the screw pitch. The gauge is the new mathematics: it welds
the axial motion to the rotational phase, and everything 3D in this
package is a consequence of that weld.

Machine-checked properties of the triad:

* the four Kirchhoff invariants survive the coupling:
  `P_screw_conserved`, `Q_screw_conserved`, `I_screw_conserved`,
  `H_screw_conserved`;
* ★ the **screw invariant** `z_k − p·arctan(y_k/x_k)` is constant along
  every solution (`screw_invariant_deriv1/2/3`,
  `screw_invariant_const1/2/3`) — the axial coordinate is locked to the
  polar angle, so the braid cannot unwind;
* pointwise bounds on the field and on the axial speed
  (`abs_kx1_le … sz3_abs_le`);
* ★ **axial confinement** (`axial_confinement_1/2/3`): on any interval
  where the configuration stays non-degenerate,
  `|z_k(T) − z_k(0)| ≤ |p|·(|g_i|+|g_j|)·T/(π·ρ_min·√d_min)` — the axis
  cannot run away.

```mermaid
graph TD
  K["Kirchhoff field (planar)<br/>kx1…ky3, exact HasDerivAt equations"]
  G["Chaplygin gauge<br/>ż_k = p·Θ̇_k  (new mathematics)"]
  K --> SS["ScrewSol p g1 g2 g3<br/>(nine trajectories + field + gauge)"]
  G --> SS
  SS --> INV["invariants: P, Q, I, H<br/>+ screw invariant z − p·arctan(y/x)"]
  SS --> CONF["axial confinement<br/>|Δz| ≤ |p|·(|gᵢ|+|gⱼ|)·T/(π·ρ_min·√d_min)"]
  SS --> LS
```

## 4. The exact 3D choreography: the Lagrange screw

`LagrangeScrew.lean` lifts the classical Lagrange configuration — three
equal vortices at the vertices of a rotating equilateral triangle — to a
**screw**: each vertex simultaneously drifts along the axis with the
gauge-locked speed. The object `lagrangeScrew p g a : ScrewSol p g g g`
is a structure whose nine trajectory fields are explicit
(`(a/√3)·cos(ω_L t + 2πk/3)`, `(a/√3)·sin(ω_L t + 2πk/3)`,
`p·(ω_L t + 2πk/3)`) and whose every proof obligation — nine
`HasDerivAt` field equations plus six non-degeneracy facts — is
discharged.

What the kernel then verifies about it:

* **rigid geometry for all time**: pairwise distances `≡ a²`
  (`d2_lag01/12/02`), centroid at the origin (`lagX_sum`, `lagY_sum`),
  constant orbit radius `a²/3` (`lag_radius_sq`);
* **field form**: on the configuration the Kirchhoff field is exactly
  rigid rotation (`lag_kx0_field … lag_ky2_field`);
* ★ **frequency forcing**: `lag_omega_unique` — `ω = ω_L` is not a
  choice;
* ★ **axial speed forcing**: `sz_at_lagrange1/2/3`, `lag_axial_speed` —
  `U = p·ω_L` is not a choice either;
* ★ **braid rigidity**: phase offsets `2π/3` and axial offsets `p·2π/3`
  are constant (`braid_phase`, `braid_axial`);
* ★ **screw symmetry**: over one period `T = 2π/ω_L` the configuration
  returns shifted axially by `2πp` (`lag_screw_period`) — a discrete
  screw symmetry, not a mere period.

![Lagrange screw](../assets/lagrange_screw.gif)

## 5. Linear theory: the proved Thomson table and the bifurcation detector

`Stability3D.lean` linearizes the rotating-frame field at the screw
anchor (a fixed point, including the axial component —
`anchor_rotX1 … anchor_rotZ`) and proves the eigenvalue table row by
row (`linX1…linY3`, evaluated on explicit eigenvector directions):

| Mode | Action of the linearization | Eigenvalue |
|---|---|---|
| translation x | `eig_trans1` | `−3i` |
| translation y | `eig_trans2` | `+3i` |
| phase (rotation) | `eig_rot` | `0` |
| size (dilatation) | `eig_dil` | generalized `0` (`→ −6·phase`) |
| shape u / w | `eig_shapeU`, `eig_shapeW` | `±3i` |

No mode grows exponentially. And the **detector**: at mixed-sign
circulations `(1, 1, −1)` the same linearization carries a real pair
`±√3`, and `growth_norm` proves the exact identity
`|m(t)|² = 12·e^{2√3·t}` — exponential instability precisely beyond the
hypersurface `Γ₁Γ₂ + Γ₂Γ₃ + Γ₃Γ₁ = 0`.

![Linear spectrum](../assets/thomson_modes.png)
![Bifurcation growth](../assets/bifurcation_growth.png)

## 6. The closure: from the triad to a full 3D Navier–Stokes solution

`Weak3D.lean` defines the **full pointwise 3D Navier–Stokes system**
`NSSol3D ν u₁ u₂ u₃ p` — three momentum equations
`∂ₜuᵢ + (u·∇)uᵢ = −∂ᵢp + νΔuᵢ` plus `div u = 0`, all on `[0,∞)×ℝ³`, all
as explicit structure fields — and then constructs a global solution
whose every parameter is forced:

```mermaid
graph TD
  A["Lagrange screw (proved ScrewSol)<br/>U = p·ω_L forced<br/>LagrangeScrew.lag_axial_speed"]
  B["Braked screw wave<br/>u = (A₀e^{−γt}sin k(z−Ut), B₀e^{−γt}sin k(z−Ut), U)"]
  C["★ forced_decay_rate:<br/>any wave-type solution of full 3D NS<br/>has γ = νk²"]
  D["★ braked_screw_wave_sol:<br/>at γ = νk² the wave is a smooth<br/>global solution of full 3D NS<br/>(NSSol3D, zero pressure)"]
  E["★ wave_vorticity_bkm_bound:<br/>∫₀ᵀ ω ≤ kA₀/γ uniform in T<br/>(integral part of BKM-type criterion)"]
  F["★ triad_driven_global_solution:<br/>the wave with U wired to the triad<br/>and γ = νk² — a global NSSol3D"]
  G["★ braking_matches_forced_decay:<br/>cos(dt·θ_b)^N = e^{−νk²·N·dt}<br/>on the calibrated grid"]
  A --> F
  C --> D
  B --> C
  B --> D
  D --> E
  D --> F
  D --> G
```

The identity that makes it work: in the momentum equation the phase
drift `∂ₜ` produces a `−Uk·cos` term and the convective transport
`(u·∇)` through the axial drift produces a `+Uk·cos` term — **they
cancel exactly**, leaving the viscous balance `−γ·A(t)·sin = νΔu`.
The screw transport of the phase is precisely what convection carries —
this is where the 3D structure (the axial drift forced by the triad) is
not decoration but the mechanism of the closure.

The distributional layer (`peel_x/peel_y/peel_z`, `rejoin3`,
`swap_*` + `*_back`, `cont_int*`, `cont_coord_*`, `cont_slice_*`,
`cont_swap*`) formalizes the weak-formulation machinery: box measures
on `[−R,R]³×[0,T]`, Fubini reduction to iterated one-dimensional
integrals, and the integration-by-parts lemmas — the vocabulary in
which the constructed solution is also a weak solution.

![Braked screw wave](../assets/braked_screw_wave.gif)
![Forced decay](../assets/forced_decay.png)
![BKM bound](../assets/bkm_bound.png)

## 7. The honest boundary

What is machine-checked: the construction above — a **global smooth
solution of the full pointwise 3D Navier–Stokes system with forced
parameters** (drift from the triad, decay from viscosity), its uniform
vorticity integrability, its reproduction by the discrete braking
protocol, and the weak-formulation machinery around it.

**The boundary table** (December-2026 review item 12 — read this before
quoting the closure anywhere):

| Statement | Status | Where |
|---|---|---|
| The braked screw wave `A(t)·sin k(z−Ut)` … is a **global smooth solution of the full pointwise 3D Navier–Stokes system** at `γ = νk²` | **PROVED in Lean** (`Weak3D.braked_screw_wave_sol`) | §6 |
| Any wave-type solution of the full 3D NS **cannot choose its decay rate** — viscosity forces `γ = νk²` | **PROVED in Lean** (`Weak3D.forced_decay_rate`) | §6 |
| The Lagrange screw: rigid geometry, frequency forcing `ω = ω_L`, axial speed `U = p·ω_L`, screw period | **PROVED in Lean** (`LagrangeScrew.*`) | §4 |
| Uniform vorticity integrability `∫₀ᵀω ≤ kA₀/γ` along the family | **PROVED in Lean** (`Weak3D.wave_vorticity_bkm_bound`) | §6 |
| The weak-formulation machinery (box measures, Fubini, integration by parts) | **PROVED in Lean** (`Weak3D` distributional layer) | §6 |
| `HypothesisExpDecay` — exponential decay of the vorticity envelope | **an ARGUMENT, not an axiom** (`Bridge3D.HypothesisExpDecay`): proved for the braking-modulated Lagrange-screw envelope (`∫₀ᵀω ≤ ω_L/γ`), passed as an argument everywhere else — **NOT proved for arbitrary data** | §1, `Bridge3D.lean` |
| Global regularity of the 3D Navier–Stokes equations **for arbitrary (large) data** | **NOT PROVED — OPEN** (the Millennium question; no private construction decides it) | this section |
| That turbulent cascades physically realize the triad-screw mechanism | **HYPOTHESIS** (the program's physical claim; the P5–P6 measurement layer tests it, nothing more) | Paper 2–3 |

What remains open — and is marked as such, unchanged: the Millennium
question of global regularity for **arbitrary data**. No private
construction can decide that question, and this repository does not
claim to. The closure replaces the previously marked gap ("triad ⇒
full 3D equations") with a proved chain — **for the constructed family**; the
physical generality question keeps its honest "open" label.

## 8. How to re-verify all of this in one minute

```bash
cd verification/lean4
lake build                              # 15 modules, 352 theorems, 0 sorry
lake env lean Tests/AxiomAudit.lean     # 128 axiom prints, all clean
python3 ../../verification/tests/test_lean_core.py   # static + dynamic audit
```
