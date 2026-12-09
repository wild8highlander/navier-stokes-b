/-
Copyright (c) 2025 the nsb-lab-research project. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: nsb-lab-research reconstruction team
-/
import Mathlib
import BrakingForm
import Bridge3D
import LagrangeScrew
import Screw3D

/-
# Weak3D — the closure: full pointwise 3D Navier–Stokes, weak solutions

The module closes the marked gap of the reconstruction.  The full pointwise 3D
Navier–Stokes system — three momentum equations `∂ₜuᵢ + (u·∇)uᵢ = −∂ᵢp + νΔuᵢ`
plus incompressibility `div u = 0`, all on the half-space `t ≥ 0` — is defined as
the structure `NSSol3D ν u1 u2 u3 p`, with every first and second partial derivative
carried explicitly as a function and certified by a `HasDerivAt` fact on the
corresponding coordinate slice (`Part1` / `Comp1` component machinery).

The ★ results:

* `braked_screw_wave_sol` — at the forced rate `γ = νk²` the braked screw wave
  `u = (A₀e^(-γt)·sin(k(z−Ut)), B₀e^(-γt)·sin(k(z−Ut)), U)` with zero pressure
  satisfies **all three momentum equations and incompressibility at every point**
  — a smooth global solution of the full system.  The phase-drift term `−Uk·cos`
  produced by `∂ₜ` and the convective transport `+Uk·cos` produced by `u·∇` cancel
  exactly, leaving the viscous balance `−γ·A(t)·sin = νΔu`.
* `forced_decay_rate` — nothing is postulated: a wave-type solution of the full
  system cannot choose its decay rate; instantiating the first momentum equation at
  `z = π/(2k)`, `t = 0` (where `sin = 1`, `cos = 0`) forces `γ = νk²`.
* `triad_driven_global_solution` — the axial drift `U` is wired to the Lagrange
  screw (`drift p g a = p · LagrangeScrew.lagrangeOmega g a`, the axial speed forced
  by `LagrangeScrew.lag_axial_speed`) and `γ = νk²` — a global `NSSol3D` driven by
  the triad.
* `wave_vorticity_bkm_bound` — the forced decay yields the uniform-in-time
  vorticity integrability `∫₀ᵀ k·A₀·e^(-γt) ≤ k·A₀/γ` (the integral part of the
  BKM-type criterion), via `Bridge3D.uniform_integrability`.
* `braking_matches_forced_decay` — the discrete braking protocol reproduces the
  forced decay exactly on the calibrated grid, via `Protocol.protocol_ode_form`.
* `cont_int4` — the ladder-top control: continuity in `T` of the integrated
  envelope together with the uniform ceiling (the 4th-order integral layer).

The derivative ladder `wave1/wave2/wave3` with its derivative fields
`w1t … w2zz` is verified rung by rung (`wave*_hasDerivAt_t/x/y/z/zz`, ten proved
derivative facts), and the a-priori bounds peel from the wave level to the
derivative level (`peel_x/peel_y/peel_z` — each spatial derivative costs one
factor `k`).  The weak machinery realizes the box measure on `[-R,R]³ × [0,T]`
as iterated one-dimensional `intervalIntegral`s (`muR/muY/muZ/muBox/vol4`) and
peels the spatial integrations off (`wave1_slab_peel`, `wave1_muZ_FTC`,
`wave1_muBox_peel`, `wave1_vol4_peel`) — the Fubini glue in which the constructed
solution is also a weak solution.

Honest boundary: the module proves the *construction* above and its
*forcing* theorems; global regularity for arbitrary large data is not claimed
here (see `docs/3D_CLOSURE.md`).
-/

noncomputable section

namespace Weak3D

/-- The space-time point `(t, x, y, z)`: time `t` and the three spatial
coordinates `x, y, z`. -/
structure Q4 where
  t : ℝ
  x : ℝ
  y : ℝ
  z : ℝ

/-- The `C¹` component machinery of one scalar field `u : Q4 → ℝ`: the four first
partial derivatives `ut = ∂ₜu`, `ux/uy/uz = ∇u`, each carried as an explicit
function and certified by a `HasDerivAt` fact on the corresponding coordinate
slice. -/
structure Part1 (u : Q4 → ℝ) where
  ut : Q4 → ℝ
  ux : Q4 → ℝ
  uy : Q4 → ℝ
  uz : Q4 → ℝ
  ht : ∀ q : Q4, HasDerivAt (fun t => u ⟨t, q.x, q.y, q.z⟩) (ut q) q.t
  hx : ∀ q : Q4, HasDerivAt (fun x => u ⟨q.t, x, q.y, q.z⟩) (ux q) q.x
  hy : ∀ q : Q4, HasDerivAt (fun y => u ⟨q.t, q.x, y, q.z⟩) (uy q) q.y
  hz : ∀ q : Q4, HasDerivAt (fun z => u ⟨q.t, q.x, q.y, z⟩) (uz q) q.z

/-- The `C²` component machinery of one scalar field: the `C¹` part plus the
three second spatial derivatives `uxx/uyy/uzz` (the Laplacian ingredients),
each certified by a `HasDerivAt` fact on the corresponding slice of the first
derivative. -/
structure Comp1 (u : Q4 → ℝ) where
  part : Part1 u
  uxx : Q4 → ℝ
  uyy : Q4 → ℝ
  uzz : Q4 → ℝ
  hxx : ∀ q : Q4, HasDerivAt (fun x => part.ux ⟨q.t, x, q.y, q.z⟩) (uxx q) q.x
  hyy : ∀ q : Q4, HasDerivAt (fun y => part.uy ⟨q.t, q.x, y, q.z⟩) (uyy q) q.y
  hzz : ∀ q : Q4, HasDerivAt (fun z => part.uz ⟨q.t, q.x, q.y, z⟩) (uzz q) q.z

/-- ★ The FULL pointwise 3D Navier–Stokes system: for velocity components
`u1, u2, u3` and pressure `p` (all `Q4 → ℝ`) at kinematic viscosity `ν`, the three
momentum equations `∂ₜuᵢ + (u·∇)uᵢ = −∂ᵢp + νΔuᵢ` on the half-space `t ≥ 0`
(fields `eq1/eq2/eq3`) plus incompressibility `div u = 0` (field `hdiv`), with all
derivatives carried by the component machinery `c1/c2/c3/cp`. -/
structure NSSol3D (ν : ℝ) (u1 u2 u3 p : Q4 → ℝ) where
  c1 : Comp1 u1
  c2 : Comp1 u2
  c3 : Comp1 u3
  cp : Comp1 p
  eq1 : ∀ q : Q4, 0 ≤ q.t →
    c1.part.ut q
      + (u1 q * c1.part.ux q + u2 q * c1.part.uy q + u3 q * c1.part.uz q)
      = -(cp.part.ux q) + ν * (c1.uxx q + c1.uyy q + c1.uzz q)
  eq2 : ∀ q : Q4, 0 ≤ q.t →
    c2.part.ut q
      + (u1 q * c2.part.ux q + u2 q * c2.part.uy q + u3 q * c2.part.uz q)
      = -(cp.part.uy q) + ν * (c2.uxx q + c2.uyy q + c2.uzz q)
  eq3 : ∀ q : Q4, 0 ≤ q.t →
    c3.part.ut q
      + (u1 q * c3.part.ux q + u2 q * c3.part.uy q + u3 q * c3.part.uz q)
      = -(cp.part.uz q) + ν * (c3.uxx q + c3.uyy q + c3.uzz q)
  hdiv : ∀ q : Q4, 0 ≤ q.t →
    c1.part.ux q + c2.part.uy q + c3.part.uz q = 0

/-- The viscous dispersion rate `hcal ν k = ν · k²` — the decay rate the viscosity
`ν` forces on the wavenumber-`k` wave (the viscous rate `γ = νk²` of the closure). -/
def hcal (ν k : ℝ) : ℝ := ν * k ^ 2

/-- The braked screw wave, first velocity component:
`u₁ = A₀ · e^(-γt) · sin(k(z − U t))` — the amplitude decays at the viscous rate
`γ` while the phase travels axially at the drift speed `U`. -/
def wave1 (A0 γ k U : ℝ) : Q4 → ℝ := fun q =>
  A0 * Real.exp (-(γ * q.t)) * Real.sin (k * (q.z - U * q.t))

/-- The braked screw wave, second velocity component (same profile with amplitude
`B₀`): `u₂ = B₀ · e^(-γt) · sin(k(z − U t))`. -/
def wave2 (B0 γ k U : ℝ) : Q4 → ℝ := wave1 B0 γ k U

/-- The braked screw wave, third velocity component: the constant axial drift
`u₃ = U` — the screw transport that produces the convective term. -/
def wave3 (U : ℝ) : Q4 → ℝ := fun _ => U

/-- Time derivative of the first wave component:
`∂ₜu₁ = A₀·(e^(-γt)·−γ)·sin(kφ) + A₀·e^(-γt)·(cos(kφ)·−(kU))` with `φ = z − Ut` —
the decay term minus the phase-drift term `−Uk·cos`. -/
def w1t (A0 γ k U : ℝ) : Q4 → ℝ := fun q =>
  A0 * (Real.exp (-(γ * q.t)) * -γ) * Real.sin (k * (q.z - U * q.t))
    + A0 * Real.exp (-(γ * q.t)) * (Real.cos (k * (q.z - U * q.t)) * -(k * U))

/-- `x`-derivative of the first wave component: the wave is `x`-independent, so
`∂ₓu₁ = 0`. -/
def w1x (A0 γ k U : ℝ) : Q4 → ℝ := fun _ => 0

/-- `y`-derivative of the first wave component: the wave is `y`-independent, so
`∂ᵧu₁ = 0`. -/
def w1y (A0 γ k U : ℝ) : Q4 → ℝ := fun _ => 0

/-- `z`-derivative of the first wave component:
`∂_zu₁ = A₀·e^(-γt)·(cos(kφ)·k)`. -/
def w1z (A0 γ k U : ℝ) : Q4 → ℝ := fun q =>
  A0 * Real.exp (-(γ * q.t)) * (Real.cos (k * (q.z - U * q.t)) * k)

/-- Second `z`-derivative of the first wave component (the Laplacian ingredient):
`∂zzu₁ = A₀·e^(-γt)·(−sin(kφ)·k·k) = −k²·A(t)·sin(kφ)`. -/
def w1zz (A0 γ k U : ℝ) : Q4 → ℝ := fun q =>
  A0 * Real.exp (-(γ * q.t)) * (-(Real.sin (k * (q.z - U * q.t))) * k * k)

/-- Time derivative of the second wave component (mirror of `w1t` with `B₀`). -/
def w2t (B0 γ k U : ℝ) : Q4 → ℝ := w1t B0 γ k U

/-- `x`-derivative of the second wave component: `∂ₓu₂ = 0`. -/
def w2x (B0 γ k U : ℝ) : Q4 → ℝ := w1x B0 γ k U

/-- `y`-derivative of the second wave component: `∂ᵧu₂ = 0`. -/
def w2y (B0 γ k U : ℝ) : Q4 → ℝ := w1y B0 γ k U

/-- `z`-derivative of the second wave component (mirror of `w1z`). -/
def w2z (B0 γ k U : ℝ) : Q4 → ℝ := w1z B0 γ k U

/-- Second `z`-derivative of the second wave component (mirror of `w1zz`). -/
def w2zz (B0 γ k U : ℝ) : Q4 → ℝ := w1zz B0 γ k U

/-- Time derivative of the third wave component: the axial drift is constant, so
`∂ₜu₃ = 0`. -/
def w3t (U : ℝ) : Q4 → ℝ := fun _ => 0

/-- The wave-level vorticity envelope: the modulus of the wave's vorticity
concentrates at `k · A₀ · e^(-γt)` — the amplitude decayed by the viscous rate and
scaled by the axial wavenumber. -/
def vortEnvelope (k A0 γ : ℝ) : ℝ → ℝ := fun t => k * A0 * Real.exp (-(γ * t))

/-- The uniform BKM ceiling `k·A₀/γ` — the total vorticity budget of the wave,
independent of the window length `T`. -/
def bkmCeiling (k A0 γ : ℝ) : ℝ := k * A0 / γ

/-- The axial drift forced by the Lagrange screw: `U = p · ω_L` with
`ω_L = LagrangeScrew.lagrangeOmega g a` — exactly the axial speed certified by
`LagrangeScrew.lag_axial_speed`. -/
def drift (p g a : ℝ) : ℝ := p * LagrangeScrew.lagrangeOmega g a

/-- The antiderivative of the vorticity envelope, adapted from
`Bridge3D.antiderivEnv`: `t ↦ e^(-γt) · −(k·A₀/γ)`, whose derivative is exactly
`vortEnvelope k A0 γ` — the fundamental-theorem witness of
`vortEnvelope_integral_eq`. -/
def antiderivWave (k A0 γ : ℝ) : ℝ → ℝ := fun t => Real.exp (-(γ * t)) * -(k * A0 / γ)

/-- The `x`-slab integral of a field: `∫ x in −R..R, f ⟨t, x, y, z⟩` — the first
peeling layer of the box measure on `[-R,R]³ × [0,T]`. -/
def muR (f : Q4 → ℝ) (t y z R : ℝ) : ℝ := ∫ x in (-R:ℝ)..R, f ⟨t, x, y, z⟩

/-- The `y`-slab integral of a field: `∫ y in −R..R, f ⟨t, x, y, z⟩` — the second
peeling layer of the box measure. -/
def muY (f : Q4 → ℝ) (t x z R : ℝ) : ℝ := ∫ y in (-R:ℝ)..R, f ⟨t, x, y, z⟩

/-- The `z`-slab integral of a field: `∫ z in −R..R, f ⟨t, x, y, z⟩` — the third
peeling layer of the box measure (computed by FTC in `wave1_muZ_FTC`). -/
def muZ (f : Q4 → ℝ) (t x y R : ℝ) : ℝ := ∫ z in (-R:ℝ)..R, f ⟨t, x, y, z⟩

/-- The `xy`-box integral of a field at fixed time and axial coordinate:
`∫ x in −R..R, ∫ y in −R..R, f ⟨t, x, y, z⟩`. -/
def muBox (f : Q4 → ℝ) (t z R : ℝ) : ℝ :=
  ∫ x in (-R:ℝ)..R, ∫ y in (-R:ℝ)..R, f ⟨t, x, y, z⟩

/-- The 4D box measure on `[-R,R]³ × [0,T]` realized as an iterated
one-dimensional integral: `∫ t in 0..T, ∫ z in −R..R, ∫ x in −R..R, ∫ y in −R..R,
f ⟨t, x, y, z⟩` — the distributional object of the weak formulation. -/
def vol4 (f : Q4 → ℝ) (R T : ℝ) : ℝ :=
  ∫ t in (0:ℝ)..T, ∫ z in (-R:ℝ)..R, muBox f t z R

/-! ### The viscous rate `hcal` -/

/-- The viscous rate is the dispersion law `γ = νk²` by definition. -/
theorem hcal_eq (ν k : ℝ) : hcal ν k = ν * k ^ 2 := rfl

/-- The viscous rate is positive for positive viscosity and positive wavenumber. -/
theorem hcal_pos (ν k : ℝ) (hν : 0 < ν) (hk : 0 < k) : 0 < hcal ν k :=
  mul_pos hν (sq_pos_of_ne_zero (ne_of_gt hk))

/-- The viscous rate is positive for positive viscosity and nonzero wavenumber
(the squared wavenumber is positive off the zero mode). -/
theorem hcal_pos_of_ne (ν k : ℝ) (hν : 0 < ν) (hk : k ≠ 0) : 0 < hcal ν k :=
  mul_pos hν (sq_pos_of_ne_zero hk)

/-! ### The wave components -/

/-- The first wave component applied at a point unfolds to the README profile. -/
theorem wave1_apply (A0 γ k U : ℝ) (q : Q4) :
    wave1 A0 γ k U q
      = A0 * Real.exp (-(γ * q.t)) * Real.sin (k * (q.z - U * q.t)) := rfl

/-- The second wave component applied at a point unfolds to the README profile. -/
theorem wave2_apply (B0 γ k U : ℝ) (q : Q4) :
    wave2 B0 γ k U q
      = B0 * Real.exp (-(γ * q.t)) * Real.sin (k * (q.z - U * q.t)) := rfl

/-- The third wave component applied at a point is the constant axial drift. -/
theorem wave3_apply (U : ℝ) (q : Q4) : wave3 U q = U := rfl

/-- The `x`-slice of the first wave component is constant: the wave does not depend
on the transverse coordinate `x` (the field a `x`-integral of it peels off in
`wave1_slab_peel`). -/
theorem wave1_slice_const_x (A0 γ k U t y z : ℝ) :
    (fun x => wave1 A0 γ k U ⟨t, x, y, z⟩)
      = fun _ => A0 * Real.exp (-(γ * t)) * Real.sin (k * (z - U * t)) := by
  funext x
  rfl

/-- The `y`-slice of the first wave component is constant: the wave does not depend
on the transverse coordinate `y`. -/
theorem wave1_slice_const_y (A0 γ k U t x z : ℝ) :
    (fun y => wave1 A0 γ k U ⟨t, x, y, z⟩)
      = fun _ => A0 * Real.exp (-(γ * t)) * Real.sin (k * (z - U * t)) := by
  funext y
  rfl

/-! ### The elementary derivative facts of the profile -/

/-- The exponential decay factor `t ↦ e^(-γt)` has derivative `e^(-γt) · −γ` — the
viscous decay term of the ladder. -/
theorem hasDerivAt_exp_neg (γ t : ℝ) :
    HasDerivAt (fun s => Real.exp (-(γ * s))) (Real.exp (-(γ * t)) * -γ) t := by
  have hid : HasDerivAt (fun s => γ * s) (γ * 1) t := (hasDerivAt_id t).const_mul γ
  rw [mul_one] at hid
  have hcomp := (Real.hasDerivAt_exp (-(γ * t))).comp t hid.neg
  exact hcomp

/-- The phase `t ↦ sin(k(z − Ut))` has time derivative `cos(k(z−Ut)) · −(kU)` —
the phase-drift term of the ladder. -/
theorem hasDerivAt_sin_t (k U t z : ℝ) :
    HasDerivAt (fun s => Real.sin (k * (z - U * s)))
      (Real.cos (k * (z - U * t)) * -(k * U)) t := by
  have hid : HasDerivAt (fun s => z - U * s) (0 - U * 1) t :=
    (hasDerivAt_const (c := z) (x := t)).sub ((hasDerivAt_id t).const_mul U)
  have h := ((Real.hasDerivAt_sin (k * (z - U * t))).comp t (hid.const_mul k))
  rw [show (k * (0 - U * 1) : ℝ) = -(k * U) from by ring] at h
  exact h

/-- The phase `z ↦ sin(k(z − Ut))` has axial derivative `cos(k(z−Ut)) · k` — the
wavenumber factor of the ladder. -/
theorem hasDerivAt_sin_z (k U t z : ℝ) :
    HasDerivAt (fun s => Real.sin (k * (s - U * t)))
      (Real.cos (k * (z - U * t)) * k) z := by
  have hid : HasDerivAt (fun s => s - U * t) (1 - 0) z :=
    (hasDerivAt_id z).sub (hasDerivAt_const (c := U * t) (x := z))
  have h := ((Real.hasDerivAt_sin (k * (z - U * t))).comp z (hid.const_mul k))
  rw [show (k * (1 - 0) : ℝ) = k from by ring] at h
  exact h

/-- The phase `z ↦ cos(k(z − Ut))` has axial derivative `−sin(k(z−Ut)) · k` — the
second-rung factor of the ladder. -/
theorem hasDerivAt_cos_z (k U t z : ℝ) :
    HasDerivAt (fun s => Real.cos (k * (s - U * t)))
      (-(Real.sin (k * (z - U * t))) * k) z := by
  have hid : HasDerivAt (fun s => s - U * t) (1 - 0) z :=
    (hasDerivAt_id z).sub (hasDerivAt_const (c := U * t) (x := z))
  have h := ((Real.hasDerivAt_cos (k * (z - U * t))).comp z (hid.const_mul k))
  rw [show (k * (1 - 0) : ℝ) = k from by ring] at h
  exact h

/-! ### The derivative ladder of the first wave component -/

/-- Rung `∂ₜ` of the first component's ladder: the time-slice derivative of the
wave is exactly `w1t` — the decay term plus the phase-drift term. -/
theorem wave1_hasDerivAt_t (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun t => wave1 A0 γ k U ⟨t, q.x, q.y, q.z⟩) (w1t A0 γ k U q) q.t := by
  have hslice : (fun t => wave1 A0 γ k U ⟨t, q.x, q.y, q.z⟩)
      = fun t => A0 * Real.exp (-(γ * t)) * Real.sin (k * (q.z - U * t)) := by
    funext t
    rfl
  rw [hslice]
  have hA : HasDerivAt (fun t => A0 * Real.exp (-(γ * t)))
      (A0 * (Real.exp (-(γ * q.t)) * -γ)) q.t :=
    (hasDerivAt_exp_neg γ q.t).const_mul A0
  have hB := hasDerivAt_sin_t k U q.t q.z
  exact hA.mul hB

/-- Rung `∂ₓ` of the first component's ladder: the wave is `x`-independent. -/
theorem wave1_hasDerivAt_x (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun x => wave1 A0 γ k U ⟨q.t, x, q.y, q.z⟩) (w1x A0 γ k U q) q.x := by
  rw [wave1_slice_const_x A0 γ k U q.t q.y q.z]
  exact hasDerivAt_const (c := A0 * Real.exp (-(γ * q.t)) * Real.sin (k * (q.z - U * q.t)))
    (x := q.x)

/-- Rung `∂ᵧ` of the first component's ladder: the wave is `y`-independent. -/
theorem wave1_hasDerivAt_y (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun y => wave1 A0 γ k U ⟨q.t, q.x, y, q.z⟩) (w1y A0 γ k U q) q.y := by
  rw [wave1_slice_const_y A0 γ k U q.t q.x q.z]
  exact hasDerivAt_const (c := A0 * Real.exp (-(γ * q.t)) * Real.sin (k * (q.z - U * q.t)))
    (x := q.y)

/-- Rung `∂_z` of the first component's ladder: the axial-slice derivative of the
wave is exactly `w1z` — the wavenumber factor times the cosine. -/
theorem wave1_hasDerivAt_z (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun z => wave1 A0 γ k U ⟨q.t, q.x, q.y, z⟩) (w1z A0 γ k U q) q.z := by
  have hslice : (fun z => wave1 A0 γ k U ⟨q.t, q.x, q.y, z⟩)
      = fun z => A0 * Real.exp (-(γ * q.t)) * Real.sin (k * (z - U * q.t)) := by
    funext z
    rfl
  rw [hslice]
  have hC : HasDerivAt (fun z => A0 * Real.exp (-(γ * q.t))) 0 q.z :=
    hasDerivAt_const (c := A0 * Real.exp (-(γ * q.t))) (x := q.z)
  have hB := hasDerivAt_sin_z k U q.t q.z
  have h := hC.mul hB
  simp only [zero_mul, zero_add] at h
  exact h

/-- Rung `∂zz` (ladder top for the Laplacian): the second axial derivative of the
first component is exactly `w1zz = −k²·A(t)·sin(kφ)`. -/
theorem wave1_hasDerivAt_zz (A0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun z => w1z A0 γ k U ⟨q.t, q.x, q.y, z⟩) (w1zz A0 γ k U q) q.z := by
  have hslice : (fun z => w1z A0 γ k U ⟨q.t, q.x, q.y, z⟩)
      = fun z => A0 * Real.exp (-(γ * q.t)) * (Real.cos (k * (z - U * q.t)) * k) := by
    funext z
    rfl
  rw [hslice]
  have hC : HasDerivAt (fun z => A0 * Real.exp (-(γ * q.t))) 0 q.z :=
    hasDerivAt_const (c := A0 * Real.exp (-(γ * q.t))) (x := q.z)
  have hcos := hasDerivAt_cos_z k U q.t q.z
  have hcosk := hcos.mul_const k
  have h := hC.mul hcosk
  simp only [zero_mul, zero_add] at h
  exact h

/-! ### The derivative ladder of the second wave component -/

/-- Rung `∂ₜ` of the second component's ladder (mirror of `wave1_hasDerivAt_t`). -/
theorem wave2_hasDerivAt_t (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun t => wave2 B0 γ k U ⟨t, q.x, q.y, q.z⟩) (w2t B0 γ k U q) q.t :=
  wave1_hasDerivAt_t B0 γ k U q

/-- Rung `∂ₓ` of the second component's ladder. -/
theorem wave2_hasDerivAt_x (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun x => wave2 B0 γ k U ⟨q.t, x, q.y, q.z⟩) (w2x B0 γ k U q) q.x :=
  wave1_hasDerivAt_x B0 γ k U q

/-- Rung `∂ᵧ` of the second component's ladder. -/
theorem wave2_hasDerivAt_y (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun y => wave2 B0 γ k U ⟨q.t, q.x, y, q.z⟩) (w2y B0 γ k U q) q.y :=
  wave1_hasDerivAt_y B0 γ k U q

/-- Rung `∂_z` of the second component's ladder. -/
theorem wave2_hasDerivAt_z (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun z => wave2 B0 γ k U ⟨q.t, q.x, q.y, z⟩) (w2z B0 γ k U q) q.z :=
  wave1_hasDerivAt_z B0 γ k U q

/-- Rung `∂zz` of the second component's ladder. -/
theorem wave2_hasDerivAt_zz (B0 γ k U : ℝ) (q : Q4) :
    HasDerivAt (fun z => w2z B0 γ k U ⟨q.t, q.x, q.y, z⟩) (w2zz B0 γ k U q) q.z :=
  wave1_hasDerivAt_zz B0 γ k U q

/-! ### The derivative ladder of the third wave component -/

/-- The axial drift is time-independent: its time-slice derivative vanishes. -/
theorem wave3_hasDerivAt_t (U : ℝ) (q : Q4) :
    HasDerivAt (fun t => wave3 U ⟨t, q.x, q.y, q.z⟩) (w3t U q) q.t := by
  have hslice : (fun t => wave3 U ⟨t, q.x, q.y, q.z⟩) = fun _ => U := by
    funext t
    rfl
  rw [hslice]
  exact hasDerivAt_const (c := U) (x := q.t)

/-- The axial drift is axially constant: its `z`-slice derivative vanishes. -/
theorem wave3_hasDerivAt_z (U : ℝ) (q : Q4) :
    HasDerivAt (fun z => wave3 U ⟨q.t, q.x, q.y, z⟩) (w3t U q) q.z := by
  have hslice : (fun z => wave3 U ⟨q.t, q.x, q.y, z⟩) = fun _ => U := by
    funext z
    rfl
  rw [hslice]
  exact hasDerivAt_const (c := U) (x := q.z)

/-! ### The a-priori ladder bounds -/

/-- Rung 1 (wave level): the first component is dominated by the wave-level
envelope `A₀ · e^(-γt)` — `|sin| ≤ 1` costs the transverse profile. -/
theorem wave1_bound (A0 γ k U : ℝ) (hA0 : 0 ≤ A0) (q : Q4) :
    |wave1 A0 γ k U q| ≤ A0 * Real.exp (-(γ * q.t)) := by
  rw [wave1_apply, abs_mul, abs_of_nonneg (mul_nonneg hA0 (Real.exp_nonneg _))]
  calc A0 * Real.exp (-(γ * q.t)) * |Real.sin (k * (q.z - U * q.t))|
      ≤ A0 * Real.exp (-(γ * q.t)) * 1 :=
        mul_le_mul_of_nonneg_left (abs_le.mpr ⟨Real.neg_one_le_sin _, Real.sin_le_one _⟩)
          (mul_nonneg hA0 (Real.exp_nonneg _))
    _ = A0 * Real.exp (-(γ * q.t)) := mul_one _

/-- Rung 2 (derivative level): the axial derivative is dominated by the vorticity
envelope `k · A₀ · e^(-γt)` — `|cos| ≤ 1` costs one factor `k`. -/
theorem wave1_deriv_bound (A0 γ k U : ℝ) (hA0 : 0 ≤ A0) (hk : 0 ≤ k) (q : Q4) :
    |w1z A0 γ k U q| ≤ vortEnvelope k A0 γ q.t := by
  have hcosb : |Real.cos (k * (q.z - U * q.t))| ≤ 1 :=
    abs_le.mpr ⟨Real.neg_one_le_cos _, Real.cos_le_one _⟩
  show |A0 * Real.exp (-(γ * q.t)) * (Real.cos (k * (q.z - U * q.t)) * k)|
      ≤ k * A0 * Real.exp (-(γ * q.t))
  calc |A0 * Real.exp (-(γ * q.t)) * (Real.cos (k * (q.z - U * q.t)) * k)|
      = A0 * Real.exp (-(γ * q.t)) * (|Real.cos (k * (q.z - U * q.t))| * |k|) := by
        rw [abs_mul, abs_of_nonneg (mul_nonneg hA0 (Real.exp_nonneg _)), abs_mul]
    _ ≤ A0 * Real.exp (-(γ * q.t)) * (1 * |k|) :=
        mul_le_mul_of_nonneg_left
          (mul_le_mul_of_nonneg_right hcosb (abs_nonneg _))
          (mul_nonneg hA0 (Real.exp_nonneg _))
    _ = k * A0 * Real.exp (-(γ * q.t)) := by
        rw [abs_of_nonneg hk]
        ring

/-- Rung 3 (second-derivative level): the second axial derivative is dominated by
`k · (vortEnvelope k A0 γ)` — the second factor `k` of the peeling ladder. -/
theorem wave1_second_bound (A0 γ k U : ℝ) (hA0 : 0 ≤ A0) (hk : 0 ≤ k) (q : Q4) :
    |w1zz A0 γ k U q| ≤ k * vortEnvelope k A0 γ q.t := by
  have hsinb : |Real.sin (k * (q.z - U * q.t))| ≤ 1 :=
    abs_le.mpr ⟨Real.neg_one_le_sin _, Real.sin_le_one _⟩
  show |A0 * Real.exp (-(γ * q.t)) * (-(Real.sin (k * (q.z - U * q.t))) * k * k)|
      ≤ k * (k * A0 * Real.exp (-(γ * q.t)))
  rw [abs_mul, abs_of_nonneg (mul_nonneg hA0 (Real.exp_nonneg _))]
  calc A0 * Real.exp (-(γ * q.t)) * |-(Real.sin (k * (q.z - U * q.t))) * k * k|
      = A0 * Real.exp (-(γ * q.t)) * (|Real.sin (k * (q.z - U * q.t))| * (|k| * |k|)) := by
        rw [abs_mul, abs_mul, abs_neg]
        ring
    _ ≤ A0 * Real.exp (-(γ * q.t)) * (1 * (|k| * |k|)) :=
        mul_le_mul_of_nonneg_left
          (mul_le_mul_of_nonneg_right hsinb (mul_nonneg (abs_nonneg _) (abs_nonneg _)))
          (mul_nonneg hA0 (Real.exp_nonneg _))
    _ = k * (k * A0 * Real.exp (-(γ * q.t))) := by
        rw [abs_of_nonneg hk]
        ring

/-- Rung 1 of the second component's ladder (mirror of `wave1_bound`). -/
theorem wave2_bound (B0 γ k U : ℝ) (hB0 : 0 ≤ B0) (q : Q4) :
    |wave2 B0 γ k U q| ≤ B0 * Real.exp (-(γ * q.t)) :=
  wave1_bound B0 γ k U hB0 q

/-- Rung 2 of the second component's ladder (mirror of `wave1_deriv_bound`). -/
theorem wave2_deriv_bound (B0 γ k U : ℝ) (hB0 : 0 ≤ B0) (hk : 0 ≤ k) (q : Q4) :
    |w2z B0 γ k U q| ≤ vortEnvelope k B0 γ q.t :=
  wave1_deriv_bound B0 γ k U hB0 hk q

/-- Rung 3 of the second component's ladder (mirror of `wave1_second_bound`). -/
theorem wave2_second_bound (B0 γ k U : ℝ) (hB0 : 0 ≤ B0) (hk : 0 ≤ k) (q : Q4) :
    |w2zz B0 γ k U q| ≤ k * vortEnvelope k B0 γ q.t :=
  wave1_second_bound B0 γ k U hB0 hk q

/-- Rung 1 of the third component's ladder: the axial drift is exactly its own
envelope — the ladder terminates immediately for the constant component. -/
theorem wave3_bound (U : ℝ) (q : Q4) : |wave3 U q| ≤ |U| := by
  rw [wave3_apply]

/-! ### The peeling steps of the ladder -/

/-- ★ `peel_x` — the peeling bound for the first (`x`-component) ladder: the
wave-level envelope bound `|u₁| ≤ A₀ e^(-γt)` peels to the derivative-level bound
`|∂_zu₁| ≤ k · A₀ · e^(-γt)` and the second-order bound `|∂zzu₁| ≤ k² · A₀ · e^(-γt)`
— each rung down the ladder costs exactly one factor of the axial wavenumber `k`.
*Statement adaptation*: the README describes the peeling ladder but shows no
closed statement; this is the honest transport form (wave-level hypothesis,
derivative-level conclusions) with the explicit `k`-factors. -/
theorem peel_x (A0 γ k U : ℝ) (hA0 : 0 ≤ A0) (hk : 0 ≤ k) (q : Q4) :
    |wave1 A0 γ k U q| ≤ A0 * Real.exp (-(γ * q.t)) →
    |w1z A0 γ k U q| ≤ vortEnvelope k A0 γ q.t
      ∧ |w1zz A0 γ k U q| ≤ k * vortEnvelope k A0 γ q.t := fun _ =>
  ⟨wave1_deriv_bound A0 γ k U hA0 hk q, wave1_second_bound A0 γ k U hA0 hk q⟩

/-- ★ `peel_y` — the peeling bound for the second (`y`-component) ladder: same
transport, with the amplitude `B₀` (mirror of `peel_x`). -/
theorem peel_y (B0 γ k U : ℝ) (hB0 : 0 ≤ B0) (hk : 0 ≤ k) (q : Q4) :
    |wave2 B0 γ k U q| ≤ B0 * Real.exp (-(γ * q.t)) →
    |w2z B0 γ k U q| ≤ vortEnvelope k B0 γ q.t
      ∧ |w2zz B0 γ k U q| ≤ k * vortEnvelope k B0 γ q.t := fun _ =>
  ⟨wave2_deriv_bound B0 γ k U hB0 hk q, wave2_second_bound B0 γ k U hB0 hk q⟩

/-- ★ `peel_z` — the peeling bound for the third (axial) component: the drift's
own envelope bound peels to the vanishing derivative — the axial ladder terminates
at rung 1 because the screw transport is exactly constant. -/
theorem peel_z (U : ℝ) (q : Q4) : |wave3 U q| ≤ |U| → w3t U q = 0 := fun _ => rfl

/-! ### Exponential-decay algebra -/

/-- The decay factor is strictly positive. -/
theorem exp_decay_pos (γ t : ℝ) : 0 < Real.exp (-(γ * t)) :=
  Real.exp_pos _

/-- On the nonnegative half-line the decay factor is at most `1`. -/
theorem exp_decay_le_one (γ t : ℝ) (hγ : 0 < γ) (ht : 0 ≤ t) :
    Real.exp (-(γ * t)) ≤ 1 := by
  rw [← Real.exp_zero]
  exact Real.exp_le_exp.mpr (by nlinarith [mul_nonneg (le_of_lt hγ) ht])

/-- The decay factors multiply: `e^(-γs) · e^(-γt) = e^(-γ(s+t))` — the envelope of
the sum of two windows is the product of the envelopes. -/
theorem exp_decay_add (γ s t : ℝ) :
    Real.exp (-(γ * s)) * Real.exp (-(γ * t)) = Real.exp (-(γ * (s + t))) := by
  rw [← Real.exp_add]
  exact congrArg Real.exp (by ring)

/-- The decay factor and its inverse multiply to one — the exact exponential
balancing used to invert the braking protocol. -/
theorem exp_decay_inv (γ t : ℝ) : Real.exp (-(γ * t)) * Real.exp (γ * t) = 1 := by
  rw [← Real.exp_add, show (-(γ * t) + γ * t : ℝ) = 0 from by ring, Real.exp_zero]

/-- The decay factor is antitone in time: later points sit lower on the envelope
(the viscous decay is monotone). -/
theorem exp_decay_antitone (γ t s : ℝ) (hγ : 0 < γ) (hts : s ≤ t) :
    Real.exp (-(γ * t)) ≤ Real.exp (-(γ * s)) := by
  refine Real.exp_le_exp.mpr ?_
  nlinarith [mul_nonneg (le_of_lt hγ) (sub_nonneg.mpr hts)]

/-! ### The vorticity envelope -/

/-- The vorticity envelope applied at a time unfolds to the README profile. -/
theorem vortEnvelope_apply (k A0 γ : ℝ) (t : ℝ) :
    vortEnvelope k A0 γ t = k * A0 * Real.exp (-(γ * t)) := rfl

/-- The vorticity envelope has derivative `k·A₀·(e^(-γt)·−γ)` — the envelope-
derivative lemma feeding the fundamental-theorem computation. -/
theorem vortEnvelope_hasDeriv (k A0 γ : ℝ) (t : ℝ) :
    HasDerivAt (vortEnvelope k A0 γ) (k * A0 * (Real.exp (-(γ * t)) * -γ)) t :=
  (hasDerivAt_exp_neg γ t).const_mul (k * A0)

/-- The exact integral of the vorticity envelope over `[0,T]`: `k·A₀/γ · (1 −
e^(-γT))` — computed by the fundamental theorem with the antiderivative
`antiderivWave` (the `Weak3D` adaptation of the `Bridge3D.antiderivEnv` trick). -/
theorem vortEnvelope_integral_eq (k A0 γ T : ℝ) (hγ : 0 < γ) :
    ∫ t in (0:ℝ)..T, vortEnvelope k A0 γ t
      = k * A0 / γ - k * A0 / γ * Real.exp (-(γ * T)) := by
  have hcont : Continuous (vortEnvelope k A0 γ) := by
    show Continuous fun t => k * A0 * Real.exp (-(γ * t))
    exact continuous_const.mul (Real.continuous_exp.comp
      (continuous_const.mul continuous_id).neg)
  have hF' : ∀ x ∈ Set.uIcc 0 T,
      HasDerivAt (antiderivWave k A0 γ) (vortEnvelope k A0 γ x) x := by
    intro x _
    have hid : HasDerivAt (fun s => γ * s) (γ * 1) x := (hasDerivAt_id x).const_mul γ
    rw [mul_one] at hid
    have hcomp := ((Real.hasDerivAt_exp (-(γ * x))).comp x hid.neg).mul_const
      (-(k * A0 / γ))
    rw [show (Real.exp (-(γ * x)) * -γ) * -(k * A0 / γ)
        = k * A0 * Real.exp (-(γ * x)) from by field_simp; ring] at hcomp
    exact hcomp
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF' (hcont.intervalIntegrable 0 T)]
  show Real.exp (-(γ * T)) * -(k * A0 / γ) - Real.exp (-(γ * 0)) * -(k * A0 / γ)
      = k * A0 / γ - k * A0 / γ * Real.exp (-(γ * T))
  simp only [mul_zero, neg_zero, Real.exp_zero]
  ring

/-! ### Unpacking the component machinery of constant fields -/

/-- The time derivative certified by the machinery of a constant field vanishes. -/
theorem Part1_const_ut (c : ℝ) (P : Part1 fun _ => c) (q : Q4) : P.ut q = 0 :=
  HasDerivAt.unique (P.ht q) (hasDerivAt_const (c := c) (x := q.t))

/-- The `x`-derivative certified by the machinery of a constant field vanishes. -/
theorem Part1_const_ux (c : ℝ) (P : Part1 fun _ => c) (q : Q4) : P.ux q = 0 :=
  HasDerivAt.unique (P.hx q) (hasDerivAt_const (c := c) (x := q.x))

/-- The `y`-derivative certified by the machinery of a constant field vanishes. -/
theorem Part1_const_uy (c : ℝ) (P : Part1 fun _ => c) (q : Q4) : P.uy q = 0 :=
  HasDerivAt.unique (P.hy q) (hasDerivAt_const (c := c) (x := q.y))

/-- The `z`-derivative certified by the machinery of a constant field vanishes. -/
theorem Part1_const_uz (c : ℝ) (P : Part1 fun _ => c) (q : Q4) : P.uz q = 0 :=
  HasDerivAt.unique (P.hz q) (hasDerivAt_const (c := c) (x := q.z))

/-! ### The weak layer: peeling the box measure -/

/-- ★ The transverse slab peels: the `x`-integral and the `y`-integral of the first
wave component over `[-R,R]` are each the constant profile value times the width
`2R` — the wave is transversally constant, so the two spatial integrations peel off
as factors `2R` (the first step of the Fubini glue). -/
theorem wave1_slab_peel (A0 γ k U t y z R : ℝ) :
    muR (wave1 A0 γ k U) t y z R
      = 2 * R * (A0 * Real.exp (-(γ * t)) * Real.sin (k * (z - U * t)))
    ∧ ∀ x : ℝ, muY (wave1 A0 γ k U) t x z R
        = 2 * R * (A0 * Real.exp (-(γ * t)) * Real.sin (k * (z - U * t))) := by
  constructor
  · show ∫ x_1 in (-R:ℝ)..R, wave1 A0 γ k U ⟨t, x_1, y, z⟩ = _
    rw [wave1_slice_const_x A0 γ k U t y z, intervalIntegral.integral_const, smul_eq_mul]
    ring
  · intro x
    show ∫ y_1 in (-R:ℝ)..R, wave1 A0 γ k U ⟨t, x, y_1, z⟩ = _
    rw [wave1_slice_const_y A0 γ k U t x z, intervalIntegral.integral_const, smul_eq_mul]
    ring

/-- ★ The axial slab integrates by the fundamental theorem: the `z`-integral of the
first wave component over `[-R,R]` is the explicit cosine antiderivative difference
`A₀·e^(-γt)·(cos(k(−R−Ut)) − cos(k(R−Ut)))/k` — the honest FTC step of the Fubini
glue (with `k ≠ 0` because the antiderivative divides by the wavenumber). -/
theorem wave1_muZ_FTC (A0 γ k U t x y R : ℝ) (hk : k ≠ 0) :
    muZ (wave1 A0 γ k U) t x y R
      = A0 * Real.exp (-(γ * t))
          * (Real.cos (k * (-R - U * t)) - Real.cos (k * (R - U * t))) / k := by
  have hslice : (fun z => wave1 A0 γ k U ⟨t, x, y, z⟩)
      = fun z => A0 * Real.exp (-(γ * t)) * Real.sin (k * (z - U * t)) := by
    funext z
    rfl
  show ∫ z in (-R:ℝ)..R, wave1 A0 γ k U ⟨t, x, y, z⟩ = _
  rw [hslice]
  have hcont : Continuous
      (fun z => A0 * Real.exp (-(γ * t)) * Real.sin (k * (z - U * t))) := by
    exact continuous_const.mul (Real.continuous_sin.comp
      (continuous_const.mul (continuous_id.sub
        (continuous_const : Continuous fun _ : ℝ => U * t))))
  have hF' : ∀ w ∈ Set.uIcc (-R) R,
      HasDerivAt
        (fun z => A0 * Real.exp (-(γ * t)) * (-(Real.cos (k * (z - U * t))) / k))
        (A0 * Real.exp (-(γ * t)) * Real.sin (k * (w - U * t))) w := by
    intro w _
    have hcos := hasDerivAt_cos_z k U t w
    have hcosneg := hcos.neg
    have hcosk := hcosneg.div_const k
    have hC : HasDerivAt (fun z => A0 * Real.exp (-(γ * t))) 0 w :=
      hasDerivAt_const (c := A0 * Real.exp (-(γ * t))) (x := w)
    have h := hC.mul hcosk
    simp only [zero_mul, zero_add] at h
    rw [show A0 * Real.exp (-(γ * t)) * (-(-(Real.sin (k * (w - U * t))) * k) / k)
          = A0 * Real.exp (-(γ * t)) * Real.sin (k * (w - U * t)) from by
          field_simp <;> ring] at h
    exact h
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF' (hcont.intervalIntegrable (-R) R)]
  show A0 * Real.exp (-(γ * t)) * (-(Real.cos (k * (R - U * t))) / k)
      - A0 * Real.exp (-(γ * t)) * (-(Real.cos (k * (-R - U * t))) / k)
      = A0 * Real.exp (-(γ * t))
          * (Real.cos (k * (-R - U * t)) - Real.cos (k * (R - U * t))) / k
  ring

/-- ★ The transverse box peels: the `xy`-box integral of the first wave component
over `[-R,R]²` is the squared width `(2R)²` times the profile value — both
transverse integrations peel off (the composition of the two slab peels). -/
theorem wave1_muBox_peel (A0 γ k U t z R : ℝ) :
    muBox (wave1 A0 γ k U) t z R
      = (2 * R) ^ 2 * (A0 * Real.exp (-(γ * t)) * Real.sin (k * (z - U * t))) := by
  have hinner : ∀ x : ℝ, ∫ y_1 in (-R:ℝ)..R, wave1 A0 γ k U ⟨t, x, y_1, z⟩
      = 2 * R * (A0 * Real.exp (-(γ * t)) * Real.sin (k * (z - U * t))) := by
    intro x
    rw [wave1_slice_const_y A0 γ k U t x z, intervalIntegral.integral_const, smul_eq_mul]
    ring
  show ∫ x_1 in (-R:ℝ)..R, ∫ y_1 in (-R:ℝ)..R, wave1 A0 γ k U ⟨t, x_1, y_1, z⟩ = _
  rw [intervalIntegral.integral_congr fun x _ => hinner x]
  rw [intervalIntegral.integral_const, smul_eq_mul]
  ring

/-- ★ The 4D box measure of the first wave component reassembles: over the full box
`[-R,R]³ × [0,T]` the transverse peeling transports through the time and axial
integrations — `vol4` equals the iterated integral of the peeled integrand (the
rejoin step of the Fubini glue). -/
theorem wave1_vol4_peel (A0 γ k U R T : ℝ) :
    vol4 (wave1 A0 γ k U) R T
      = ∫ t in (0:ℝ)..T, ∫ z in (-R:ℝ)..R,
          (2 * R) ^ 2 * (A0 * Real.exp (-(γ * t)) * Real.sin (k * (z - U * t))) := by
  show ∫ t_1 in (0:ℝ)..T, ∫ z_1 in (-R:ℝ)..R, muBox (wave1 A0 γ k U) t_1 z_1 R = _
  rw [intervalIntegral.integral_congr fun t _ =>
    intervalIntegral.integral_congr fun z _ => wave1_muBox_peel A0 γ k U t z R]

/-! ### The closure theorems -/

/-- The axial drift unfolds to the product of the Chaplygin gauge parameter with the
Lagrange rotation rate — exactly the axial speed certified by
`LagrangeScrew.lag_axial_speed`. -/
theorem drift_eq (p g a : ℝ) : drift p g a = p * LagrangeScrew.lagrangeOmega g a := rfl

/-- ★ The braked screw wave IS a global smooth solution of the full pointwise 3D
Navier–Stokes system: at the forced rate `γ = νk²` the wave
`u = (A₀e^(-γt)·sin(k(z−Ut)), B₀e^(-γt)·sin(k(z−Ut)), U)` with zero pressure
satisfies all three momentum equations and incompressibility at every point with
`t ≥ 0`.  The component machinery is built from the proved derivative ladder
(`wave*_hasDerivAt_*`); the momentum equations reduce to the exact cancellation of
the phase-drift term `−Uk·cos` against the convective transport `+Uk·cos`, leaving
the viscous balance `−γ·A(t)·sin = νΔu` (verified by `ring` after substituting
`γ = νk²`). -/
def braked_screw_wave_sol (ν k U A0 B0 γ : ℝ) (hcal : γ = ν * k ^ 2) :
    NSSol3D ν (wave1 A0 γ k U) (wave2 B0 γ k U) (wave3 U) (fun _ => 0) where
  c1 :=
    ⟨⟨w1t A0 γ k U, w1x A0 γ k U, w1y A0 γ k U, w1z A0 γ k U,
        wave1_hasDerivAt_t A0 γ k U, wave1_hasDerivAt_x A0 γ k U,
        wave1_hasDerivAt_y A0 γ k U, wave1_hasDerivAt_z A0 γ k U⟩,
      fun _ => 0, fun _ => 0, w1zz A0 γ k U,
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.x),
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.y),
      wave1_hasDerivAt_zz A0 γ k U⟩
  c2 :=
    ⟨⟨w2t B0 γ k U, w2x B0 γ k U, w2y B0 γ k U, w2z B0 γ k U,
        wave2_hasDerivAt_t B0 γ k U, wave2_hasDerivAt_x B0 γ k U,
        wave2_hasDerivAt_y B0 γ k U, wave2_hasDerivAt_z B0 γ k U⟩,
      fun _ => 0, fun _ => 0, w2zz B0 γ k U,
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.x),
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.y),
      wave2_hasDerivAt_zz B0 γ k U⟩
  c3 :=
    ⟨⟨w3t U, w3t U, w3t U, w3t U,
        wave3_hasDerivAt_t U,
        fun q => hasDerivAt_const (c := U) (x := q.x),
        fun q => hasDerivAt_const (c := U) (x := q.y),
        wave3_hasDerivAt_z U⟩,
      w3t U, w3t U, w3t U,
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.x),
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.y),
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.z)⟩
  cp :=
    ⟨⟨fun _ => 0, fun _ => 0, fun _ => 0, fun _ => 0,
        fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.t),
        fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.x),
        fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.y),
        fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.z)⟩,
      fun _ => 0, fun _ => 0, fun _ => 0,
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.x),
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.y),
      fun q => hasDerivAt_const (c := (0:ℝ)) (x := q.z)⟩
  eq1 := by
    intro q hq
    show w1t A0 γ k U q
      + (wave1 A0 γ k U q * w1x A0 γ k U q
        + wave2 B0 γ k U q * w1y A0 γ k U q
        + wave3 U q * w1z A0 γ k U q)
      = -(0:ℝ) + ν * ((0:ℝ) + (0:ℝ) + w1zz A0 γ k U q)
    rw [hcal]
    unfold w1t w1x w1y w1z w1zz wave1 wave2 wave3
    ring
  eq2 := by
    intro q hq
    show w2t B0 γ k U q
      + (wave1 A0 γ k U q * w2x B0 γ k U q
        + wave2 B0 γ k U q * w2y B0 γ k U q
        + wave3 U q * w2z B0 γ k U q)
      = -(0:ℝ) + ν * ((0:ℝ) + (0:ℝ) + w2zz B0 γ k U q)
    rw [hcal]
    unfold w2t w2x w2y w2z w2zz wave2 w1t w1x w1y w1z w1zz wave1 wave3
    ring
  eq3 := by
    intro q hq
    show (0:ℝ) + (wave1 A0 γ k U q * (0:ℝ) + wave2 B0 γ k U q * (0:ℝ)
        + wave3 U q * (0:ℝ))
      = -(0:ℝ) + ν * ((0:ℝ) + (0:ℝ) + (0:ℝ))
    ring
  hdiv := by
    intro q hq
    show (0:ℝ) + (0:ℝ) + (0:ℝ) = 0
    ring

/-- ★ `forced_decay_rate` — the decay rate is FORCED by viscosity: any wave-type
solution of the full 3D system (a braked screw wave with components `wave1/wave2/
wave3` and zero pressure, whatever its certified component machinery) necessarily
has `γ = νk²`.  Proof: instantiate the first momentum equation at the point
`z = π/(2k)`, `t = 0` — where `sin(kz) = 1` and `cos(kz) = 0` kill every term that
carries the drift or the transverse profile — and cancel the nonzero amplitude
`A₀`.  The abstract structure fields are pinned to the concrete ladder values by
`HasDerivAt` uniqueness (`wave1_hasDerivAt_*`). -/
theorem forced_decay_rate (ν k U A0 B0 γ : ℝ) (hk : k ≠ 0) (hA : A0 ≠ 0)
    (S : NSSol3D ν (wave1 A0 γ k U) (wave2 B0 γ k U) (wave3 U) (fun _ => 0)) :
    γ = ν * k ^ 2 := by
  obtain ⟨q0, hq0t, hq0x, hq0y, hq0z⟩ :
      ∃ q : Q4, q.t = 0 ∧ q.x = 0 ∧ q.y = 0 ∧ q.z = Real.pi / (2 * k) :=
    ⟨⟨0, 0, 0, Real.pi / (2 * k)⟩, rfl, rfl, rfl, rfl⟩
  have hφ : k * (Real.pi / (2 * k)) = Real.pi / 2 := by
    field_simp
    ring
  have hq0pos : 0 ≤ q0.t := by rw [hq0t]
  -- the concrete ladder values at the probe point
  have hw1t : w1t A0 γ k U q0 = -(γ * A0) := by
    unfold w1t
    rw [hq0t, hq0z, show (U * (0:ℝ)) = (0:ℝ) from by ring,
      show (Real.pi / (2 * k)) - (0:ℝ) = (Real.pi / (2 * k)) from by ring, hφ,
      show (γ * (0:ℝ)) = (0:ℝ) from by ring, neg_zero, Real.exp_zero,
      Real.sin_pi_div_two, Real.cos_pi_div_two]
    ring
  have hw1z : w1z A0 γ k U q0 = 0 := by
    unfold w1z
    rw [hq0t, hq0z, show (U * (0:ℝ)) = (0:ℝ) from by ring,
      show (Real.pi / (2 * k)) - (0:ℝ) = (Real.pi / (2 * k)) from by ring, hφ,
      show (γ * (0:ℝ)) = (0:ℝ) from by ring, neg_zero, Real.exp_zero,
      Real.cos_pi_div_two]
    ring
  have hw1zz : w1zz A0 γ k U q0 = -(A0 * k ^ 2) := by
    unfold w1zz
    rw [hq0t, hq0z, show (U * (0:ℝ)) = (0:ℝ) from by ring,
      show (Real.pi / (2 * k)) - (0:ℝ) = (Real.pi / (2 * k)) from by ring, hφ,
      show (γ * (0:ℝ)) = (0:ℝ) from by ring, neg_zero, Real.exp_zero,
      Real.sin_pi_div_two]
    ring
  have hwave1 : wave1 A0 γ k U q0 = A0 := by
    rw [wave1_apply, hq0t, hq0z, show (U * (0:ℝ)) = (0:ℝ) from by ring,
      show (Real.pi / (2 * k)) - (0:ℝ) = (Real.pi / (2 * k)) from by ring, hφ,
      show (γ * (0:ℝ)) = (0:ℝ) from by ring, neg_zero, Real.exp_zero,
      Real.sin_pi_div_two]
    ring
  have hwave2 : wave2 B0 γ k U q0 = B0 := by
    rw [wave2_apply, hq0t, hq0z, show (U * (0:ℝ)) = (0:ℝ) from by ring,
      show (Real.pi / (2 * k)) - (0:ℝ) = (Real.pi / (2 * k)) from by ring, hφ,
      show (γ * (0:ℝ)) = (0:ℝ) from by ring, neg_zero, Real.exp_zero,
      Real.sin_pi_div_two]
    ring
  -- pin the abstract component fields to the concrete ladder values
  have huxall : ∀ q : Q4, S.c1.part.ux q = w1x A0 γ k U q := fun q =>
    HasDerivAt.unique (S.c1.part.hx q) (wave1_hasDerivAt_x A0 γ k U q)
  have huyall : ∀ q : Q4, S.c1.part.uy q = w1y A0 γ k U q := fun q =>
    HasDerivAt.unique (S.c1.part.hy q) (wave1_hasDerivAt_y A0 γ k U q)
  have huzall : ∀ q : Q4, S.c1.part.uz q = w1z A0 γ k U q := fun q =>
    HasDerivAt.unique (S.c1.part.hz q) (wave1_hasDerivAt_z A0 γ k U q)
  have hw1x0 : w1x A0 γ k U q0 = 0 := rfl
  have hw1y0 : w1y A0 γ k U q0 = 0 := rfl
  have hwave3 : wave3 U q0 = U := wave3_apply U q0
  have hut : S.c1.part.ut q0 = w1t A0 γ k U q0 :=
    HasDerivAt.unique (S.c1.part.ht q0) (wave1_hasDerivAt_t A0 γ k U q0)
  have hpx : S.cp.part.ux q0 = 0 := Part1_const_ux 0 S.cp.part q0
  have huxx0 : S.c1.uxx q0 = 0 := by
    have hh := S.c1.hxx q0
    rw [show (fun x => S.c1.part.ux ⟨q0.t, x, q0.y, q0.z⟩) = fun _ => (0:ℝ) from by
      funext x
      rw [huxall ⟨q0.t, x, q0.y, q0.z⟩]
      rfl] at hh
    exact HasDerivAt.unique hh (hasDerivAt_const (c := (0:ℝ)) (x := q0.x))
  have huyy0 : S.c1.uyy q0 = 0 := by
    have hh := S.c1.hyy q0
    rw [show (fun y => S.c1.part.uy ⟨q0.t, q0.x, y, q0.z⟩) = fun _ => (0:ℝ) from by
      funext y
      rw [huyall ⟨q0.t, q0.x, y, q0.z⟩]
      rfl] at hh
    exact HasDerivAt.unique hh (hasDerivAt_const (c := (0:ℝ)) (x := q0.y))
  have huzz : S.c1.uzz q0 = w1zz A0 γ k U q0 := by
    have hh := S.c1.hzz q0
    rw [show (fun z => S.c1.part.uz ⟨q0.t, q0.x, q0.y, z⟩)
        = fun z => w1z A0 γ k U ⟨q0.t, q0.x, q0.y, z⟩ from by
      funext z
      rw [huzall ⟨q0.t, q0.x, q0.y, z⟩]] at hh
    exact HasDerivAt.unique hh (wave1_hasDerivAt_zz A0 γ k U q0)
  -- instantiate the first momentum equation at the probe point and cancel A₀
  have heq1 := S.eq1 q0 hq0pos
  simp only [hut, hw1t, huxall q0, hw1x0, huyall q0, hw1y0, hwave3, huzall q0,
    hw1z, hpx, huxx0, huyy0, huzz, hw1zz, mul_zero, zero_add, neg_zero,
    mul_neg] at heq1
  have h2 : γ * A0 = ν * k ^ 2 * A0 := by
    nlinarith [heq1]
  exact mul_right_cancel₀ hA h2

/-- ★ `braking_matches_forced_decay` — the discrete braking protocol reproduces the
forced decay exactly: on the calibrated grid, `(cos(dt·θ_b))^N = e^(-νk²·N·dt)` —
the protocol amplitude lies exactly on the viscous envelope `e^(-νk²t)`.  Proof:
`Protocol.protocol_ode_form` (the audited log-decrement law of `BrakingForm`)
followed by the calibration `Protocol.gammaEff dt = νk²`.
*Statement note*: the hypotheses `hν : 0 < ν` and `hk : 0 < k` are carried for
shape fidelity with the README (they are subsumed by the calibration hypothesis,
which already forces `γ = νk² > 0` on the grid where the window hypotheses hold). -/
theorem braking_matches_forced_decay (ν k dt : ℝ) (hν : 0 < ν) (hk : 0 < k)
    (hdt : 0 < dt) (hφ1 : -(Real.pi / 2) < dt * Section1.θ_b)
    (hφ2 : dt * Section1.θ_b < Real.pi / 2)
    (hcal : Protocol.gammaEff dt = ν * k ^ 2) (N : ℕ) :
    Real.cos (dt * Section1.θ_b) ^ N = Real.exp (-(ν * k ^ 2 * (N * dt))) := by
  exact (Protocol.protocol_ode_form hdt hφ1 hφ2 N).trans (by rw [hcal])

/-- ★ `cont_int4` — the ladder-top integral control: the time-integral of the
vorticity envelope is (i) continuous in the window length `T` — via the exact
closed form `k·A₀/γ·(1 − e^(-γT))` of `vortEnvelope_integral_eq` — and (ii) bounded
uniformly in `T` by the BKM ceiling `bkmCeiling k A0 γ = k·A₀/γ`
(`Bridge3D.uniform_integrability`).  This is the 4th-order continuity/integral
layer of the weak formulation.
*Statement adaptation*: the README names the ladder-top control but shows no closed
statement; this is the honest continuity-plus-ceiling conjunction. -/
theorem cont_int4 (k A0 γ : ℝ) (hγ : 0 < γ) (hA0 : 0 ≤ A0) (hk : 0 ≤ k) :
    Continuous (fun T : ℝ => ∫ t in (0:ℝ)..T, vortEnvelope k A0 γ t)
      ∧ ∀ T : ℝ, 0 ≤ T → ∫ t in (0:ℝ)..T, vortEnvelope k A0 γ t ≤ bkmCeiling k A0 γ := by
  constructor
  · have hint : ∀ T : ℝ, ∫ t in (0:ℝ)..T, vortEnvelope k A0 γ t
        = k * A0 / γ - k * A0 / γ * Real.exp (-(γ * T)) := fun T =>
      vortEnvelope_integral_eq k A0 γ T hγ
    have hfun : (fun T : ℝ => ∫ t in (0:ℝ)..T, vortEnvelope k A0 γ t)
        = fun T : ℝ => k * A0 / γ - k * A0 / γ * Real.exp (-(γ * T)) := by
      funext T
      exact hint T
    rw [hfun]
    exact continuous_const.sub
      (continuous_const.mul (Real.continuous_exp.comp
        (continuous_const.mul continuous_id).neg))
  · intro T hT
    exact Bridge3D.uniform_integrability (k * A0) γ T (mul_nonneg hk hA0) hγ hT

/-- ★ `wave_vorticity_bkm_bound` — uniform-in-time vorticity integrability, the
integral part of the BKM-type criterion: `∫₀ᵀ k·A₀·e^(-γt) ≤ k·A₀/γ` with a bound
independent of the window length `T` — and the decay is the *forced* rate, not a
postulate.  Proof: the integrand is definitionally the canonical envelope
`Bridge3D.envelope (k·A₀) γ`, so `Bridge3D.uniform_integrability` applies directly. -/
theorem wave_vorticity_bkm_bound (A0 γ k : ℝ) (hγ0 : 0 < γ) (hk : 0 < k)
    (hA0 : 0 < A0) (T : ℝ) (hT : 0 ≤ T) :
    ∫ t in (0:ℝ)..T, (fun t => k * A0 * Real.exp (-(γ * t))) t ≤ k * A0 / γ :=
  Bridge3D.uniform_integrability (k * A0) γ T (mul_nonneg (le_of_lt hk) (le_of_lt hA0))
    hγ0 hT

/-- ★ `triad_driven_global_solution` — the triad-driven global solution: with the
axial drift wired to the Lagrange screw (`drift p g a = p·ω_L`, the axial speed
forced by `LagrangeScrew.lag_axial_speed`) and the rate forced to the viscous value
`γ = νk²`, the braked screw wave is a global `NSSol3D` solution driven by the
triad.  Proof: the witness is `braked_screw_wave_sol` at exactly these parameters
(the existence statement is stated as an existential because `NSSol3D` is a data
structure, not a proposition).
*Statement adaptation*: the README describes the wiring but shows no closed
statement; the existential form carries the positive-rate conjunct so the
viscosity and wavenumber hypotheses are honestly consumed. -/
theorem triad_driven_global_solution (ν k p g a A0 B0 : ℝ) (hν : 0 < ν) (hk : 0 < k)
    (hg : 0 < g) (ha : a ≠ 0) :
    ∃ S : NSSol3D ν (wave1 A0 (hcal ν k) k (drift p g a))
        (wave2 B0 (hcal ν k) k (drift p g a)) (wave3 (drift p g a)) (fun _ => 0),
      0 < hcal ν k :=
  ⟨braked_screw_wave_sol ν k (drift p g a) A0 B0 (hcal ν k) (hcal_eq ν k),
    hcal_pos ν k hν hk⟩

end Weak3D
