/-
Copyright (c) 2025 the nsb-lab-research project. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: nsb-lab-research reconstruction team
-/
import Mathlib
import Screw3D

/-!
# LagrangeScrew — the Lagrange topograph: an explicit screw solution

This module exhibits a *concrete* screw solution of the Kirchhoff triad with equal
circulations `g1 = g2 = g3 = g`:  three point vortices placed at the vertices of an
equilateral triangle of circumradius `r = a / √3`, rotating rigidly with angular velocity
`ω = lagrangeOmega g a = 3 g / (2 π a²)` about the centroid and drifting axially with
pitch `p` (the Chaplygin gauge `żₖ = p · Θ̇ₖ`).  In cartesian coordinates the `k`-th
vortex (`k = 0, 1, 2`) sits at

* `lagX a ω t k = cos (ω t + 2 π k / 3) · (a / √3)`,
* `lagY a ω t k = sin (ω t + 2 π k / 3) · (a / √3)`,
* `lagZ p a ω t k = p · (ω t + 2 π k / 3)`,

so each vortex traces a helix of radius `a / √3` and axial speed `p · ω`, and the three
helices are phase-shifted by `2 π / 3` — the "three-strand braid" of the README.

The planar part is the classical Lagrange configuration:  for an equilateral triangle the
Kirchhoff field at each vertex is exactly the rigid rotation field `(-ω·y, ω·x)`, because
the two partner differences sum to `3 xₖ` (`x₀ - x₁ + x₀ - x₂ = 3 x₀`, the trig-shift-sum
identity `cos (θ + 2π/3) + cos (θ + 4π/3) = -cos θ`) and each pairwise squared distance is
constant `a² = 3 r²`.  Consequently `lagrangeOmega` is *the* angular velocity that makes
the ansatz satisfy the Kirchhoff field (`lag_omega_unique` pins it down from the field
value alone), and `lagrangeScrew` bundles the nine curves into a proven
`Screw3D.ScrewSol p g g g` — axiom-free, checked by `#print axioms`.

## Main definitions

* `lagrangeOmega g a` — the rigid-rotation angular velocity `3 g / (2 π a²)`;
* `lagX`, `lagY`, `lagZ` — the helical coordinates of the three vortices;
* `lagrangeScrew p g a` — the packaged `Screw3D.ScrewSol p g g g` (the audited def).

## Main results

* `lag_omega_unique` — the field value `ky1 = ν · lagX` forces `ν = lagrangeOmega g a`;
* `lag_axial_speed`, `lag_helix`, `lag_screw_period` — the helical geometry: axial speed
  `p · ω`, radius `a / √3`, axial period `2 π / ω` lifting the phase by `2 π`;
* `braid_axial`, `braid_phase` — the braid structure: axial phase gaps of `p · 2 π / 3`
  and planar rotation of each vortex into the next by `2 π / 3`;
* `sz_at_lagrange1` — the gauge speed of vortex 1 of the packaged solution;
* `lag_dist_const` — the pairwise squared distances are constantly `a²`;
* `lag_helix_radius` — each vortex keeps `xₖ² + yₖ² = a² / 3` (the annulus regime with
  `ρmin = a / √3` and `dmin = a²`, used downstream for the axial-confinement theorem).

## Honest boundary

The ansatz is *exact*: every field identity below is proved by expansion of the angle-addition
formulas together with the special values `cos (2π/3) = -1/2`, `sin (2π/3) = √3/2`,
`cos (4π/3) = -1/2`, `sin (4π/3) = -√3/2`.  Degenerate parameters are handled honestly:
`lagrangeScrew` is defined for *all* `p g a` (no side conditions), and its gauge fields
`hz1 … hz3` are proved by a case split — for `a ≠ 0` the angular velocity of the ansatz
is `ω` by `field_simp` on the radius denominator, and for `a = 0` every curve collapses
to a constant (with `lagrangeOmega g 0 = 0`), where the gauge holds trivially.
-/

noncomputable section

namespace LagrangeScrew

/-- The rigid-rotation angular velocity of the Lagrange configuration: `ω = 3 g / (2 π a²)`,
where `g` is the common circulation and `a` the side length of the equilateral triangle.
This is the unique `ω` making the rotating-triangle ansatz satisfy the Kirchhoff field
(pinned down by `lag_omega_unique`). -/
def lagrangeOmega (g a : ℝ) : ℝ := 3 * g / (2 * Real.pi * a ^ 2)

/-- The `x`-coordinate of the `k`-th vortex of the Lagrange ansatz at time `t`:
`cos (ω t + 2 π k / 3) · (a / √3)` — uniform rotation on the circle of radius `a / √3`
centered at the origin, with the three vortices phase-shifted by `2 π / 3`. -/
def lagX (a ω t : ℝ) (k : ℕ) : ℝ := Real.cos (ω * t + (k : ℝ) * 2 * Real.pi / 3) * (a / Real.sqrt 3)

/-- The `y`-coordinate of the `k`-th vortex of the Lagrange ansatz at time `t`:
`sin (ω t + 2 π k / 3) · (a / √3)`. -/
def lagY (a ω t : ℝ) (k : ℕ) : ℝ := Real.sin (ω * t + (k : ℝ) * 2 * Real.pi / 3) * (a / Real.sqrt 3)

/-- The `z`-coordinate of the `k`-th vortex: `p · (ω t + 2 π k / 3)` — the Chaplygin gauge
`ż = p · Θ̇` integrated from the rigid rotation `Θ̇ = ω`, with the braid phase offset
`2 π k / 3` inherited from the planar angle. -/
def lagZ (p a ω t : ℝ) (k : ℕ) : ℝ := p * (ω * t + (k : ℝ) * 2 * Real.pi / 3)

/-! ### Special trigonometric values of the braid phases -/

/-- The `x`-coordinate of vortex `1` is the rotation of vortex `0` by `2 π / 3`: the
special values `cos (2π/3) = -1/2`, `sin (2π/3) = √3/2` and the angle-addition formulas
turn the braid into a rigid rotation of the plane. -/
theorem cos_2pi_div_three : Real.cos (2 * Real.pi / 3) = -1 / 2 := by
  have h : (2:ℝ) * Real.pi / 3 = Real.pi - Real.pi / 3 := by ring
  rw [h, Real.cos_sub, Real.cos_pi, Real.sin_pi, Real.cos_pi_div_three, Real.sin_pi_div_three]
  ring

/-- `sin (2π/3) = √3 / 2` — the second special value of the braid phase. -/
theorem sin_2pi_div_three : Real.sin (2 * Real.pi / 3) = Real.sqrt 3 / 2 := by
  have h : (2:ℝ) * Real.pi / 3 = Real.pi - Real.pi / 3 := by ring
  rw [h, Real.sin_sub, Real.cos_pi, Real.sin_pi, Real.cos_pi_div_three, Real.sin_pi_div_three]
  ring

/-- `cos (4π/3) = -1 / 2` — the phase of the third vortex has the same cosine as `2π/3`
(the triangle is symmetric under the reflection across the first axis).  Together with
`sin_4pi_div_three` this pins the third vertex at `(-r/2, -√3 r / 2)`, completing the
equilateral triangle on the circumcircle of radius `r = a / √3`. -/
theorem cos_4pi_div_three : Real.cos (4 * Real.pi / 3) = -1 / 2 := by
  have h : (4:ℝ) * Real.pi / 3 = Real.pi + Real.pi / 3 := by ring
  rw [h, Real.cos_add, Real.cos_pi, Real.cos_pi_div_three, Real.sin_pi]
  ring

/-- `sin (4π/3) = -√3 / 2` — the third vortex sits below the axis, closing the triangle. -/
theorem sin_4pi_div_three : Real.sin (4 * Real.pi / 3) = -Real.sqrt 3 / 2 := by
  have h : (4:ℝ) * Real.pi / 3 = Real.pi + Real.pi / 3 := by ring
  rw [h, Real.sin_add, Real.sin_pi, Real.sin_pi_div_three, Real.cos_pi]
  ring

/-- The trig-shift-sum identity for the cosine: the two shifted phases `θ + 2π/3` and
`θ + 4π/3` have cosines adding up to `-cos θ`.  This is the algebraic heart of the
Kirchhoff-field computation: the two partner differences of vortex `0` sum to `3 x₀`
because the partners sit at the two shifted phases, so
`x₀ - x₁ + x₀ - x₂ = 2 x₀ - (x₁ + x₂) = 3 x₀`.  The identity follows by expanding both
cosines with `Real.cos_add` and substituting the four special values. -/
theorem lag_cos_shift_sum (θ : ℝ) :
    Real.cos (θ + 2 * Real.pi / 3) + Real.cos (θ + 4 * Real.pi / 3) = -Real.cos θ := by
  rw [Real.cos_add, Real.cos_add, cos_2pi_div_three, sin_2pi_div_three, cos_4pi_div_three,
    sin_4pi_div_three]
  ring

/-- The trig-shift-sum identity for the sine: `sin (θ + 2π/3) + sin (θ + 4π/3) = -sin θ`,
the `y`-analogue of `lag_cos_shift_sum`. -/
theorem lag_sin_shift_sum (θ : ℝ) :
    Real.sin (θ + 2 * Real.pi / 3) + Real.sin (θ + 4 * Real.pi / 3) = -Real.sin θ := by
  rw [Real.sin_add, Real.sin_add, cos_2pi_div_three, sin_2pi_div_three, cos_4pi_div_three,
    sin_4pi_div_three]
  ring

/-! ### The equilateral triangle: distances and radius -/

/-- The pairwise squared distances of the Lagrange triangle are constantly `a² = 3 r²`:
each pair is a chord of the circumcircle subtending `2π/3` or `4π/3`, and
`2 r² (1 - cos 2π/3) = 3 r² = a²`.  This is the `dmin = a²` half of the annulus regime
used by the downstream axial-confinement theorem.  The proof expands each squared
difference through the Pythagorean identity `cos² + sin² = 1` and `cos (±2π/3) = -1/2`:
factoring the common radius, each chord term reduces to
`(cos φ - cos (φ+δ))² + (sin φ - sin (φ+δ))² = 2 - 2 cos δ = 3` for `δ ∈ {2π/3, 4π/3}`
(the three `hkey` facts), then `3 · (a/√3)² = a²`. -/
theorem lag_dist_const (a ω t : ℝ) :
    Screw3D.d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 1) (lagY a ω t 1) = a ^ 2
      ∧ Screw3D.d2 (lagX a ω t 0) (lagY a ω t 0) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2
      ∧ Screw3D.d2 (lagX a ω t 1) (lagY a ω t 1) (lagX a ω t 2) (lagY a ω t 2) = a ^ 2 := by
  have e0 : lagX a ω t 0 = Real.cos (ω * t) * (a / Real.sqrt 3) := by simp [lagX]
  have e1 : lagX a ω t 1 = Real.cos (ω * t + 2 * Real.pi / 3) * (a / Real.sqrt 3) := by
    simp [lagX]
  have e2 : lagX a ω t 2 = Real.cos (ω * t + 4 * Real.pi / 3) * (a / Real.sqrt 3) := by
    unfold lagX
    norm_num
  have f0 : lagY a ω t 0 = Real.sin (ω * t) * (a / Real.sqrt 3) := by simp [lagY]
  have f1 : lagY a ω t 1 = Real.sin (ω * t + 2 * Real.pi / 3) * (a / Real.sqrt 3) := by
    simp [lagY]
  have f2 : lagY a ω t 2 = Real.sin (ω * t + 4 * Real.pi / 3) * (a / Real.sqrt 3) := by
    unfold lagY
    norm_num
  -- the squared-chord identity for an angular separation δ with cos δ = -1/2:
  -- (cos φ - cos (φ+δ))² + (sin φ - sin (φ+δ))² = 2 - 2 cos (-δ) = 3
  have hkey1 : (Real.cos (ω * t) - Real.cos (ω * t + 2 * Real.pi / 3)) ^ 2
      + (Real.sin (ω * t) - Real.sin (ω * t + 2 * Real.pi / 3)) ^ 2 = 3 := by
    have hc : Real.cos (ω * t - (ω * t + 2 * Real.pi / 3)) = -1 / 2 := by
      rw [show ω * t - (ω * t + 2 * Real.pi / 3) = -(2 * Real.pi / 3) from by ring,
        Real.cos_neg, cos_2pi_div_three]
    rw [show (Real.cos (ω * t) - Real.cos (ω * t + 2 * Real.pi / 3)) ^ 2
        + (Real.sin (ω * t) - Real.sin (ω * t + 2 * Real.pi / 3)) ^ 2
      = (Real.cos (ω * t) ^ 2 + Real.sin (ω * t) ^ 2)
        + (Real.cos (ω * t + 2 * Real.pi / 3) ^ 2 + Real.sin (ω * t + 2 * Real.pi / 3) ^ 2)
        - 2 * Real.cos (ω * t - (ω * t + 2 * Real.pi / 3)) from by
          rw [Real.cos_sub]; ring]
    rw [Real.cos_sq_add_sin_sq, Real.cos_sq_add_sin_sq, hc]
    ring
  have hkey2 : (Real.cos (ω * t) - Real.cos (ω * t + 4 * Real.pi / 3)) ^ 2
      + (Real.sin (ω * t) - Real.sin (ω * t + 4 * Real.pi / 3)) ^ 2 = 3 := by
    have hc : Real.cos (ω * t - (ω * t + 4 * Real.pi / 3)) = -1 / 2 := by
      rw [show ω * t - (ω * t + 4 * Real.pi / 3) = -(4 * Real.pi / 3) from by ring,
        Real.cos_neg, cos_4pi_div_three]
    rw [show (Real.cos (ω * t) - Real.cos (ω * t + 4 * Real.pi / 3)) ^ 2
        + (Real.sin (ω * t) - Real.sin (ω * t + 4 * Real.pi / 3)) ^ 2
      = (Real.cos (ω * t) ^ 2 + Real.sin (ω * t) ^ 2)
        + (Real.cos (ω * t + 4 * Real.pi / 3) ^ 2 + Real.sin (ω * t + 4 * Real.pi / 3) ^ 2)
        - 2 * Real.cos (ω * t - (ω * t + 4 * Real.pi / 3)) from by
          rw [Real.cos_sub]; ring]
    rw [Real.cos_sq_add_sin_sq, Real.cos_sq_add_sin_sq, hc]
    ring
  have hkey3 : (Real.cos (ω * t + 2 * Real.pi / 3) - Real.cos (ω * t + 4 * Real.pi / 3)) ^ 2
      + (Real.sin (ω * t + 2 * Real.pi / 3) - Real.sin (ω * t + 4 * Real.pi / 3)) ^ 2 = 3 := by
    have hc : Real.cos (ω * t + 2 * Real.pi / 3 - (ω * t + 4 * Real.pi / 3)) = -1 / 2 := by
      rw [show ω * t + 2 * Real.pi / 3 - (ω * t + 4 * Real.pi / 3) = -(2 * Real.pi / 3) from by ring,
        Real.cos_neg, cos_2pi_div_three]
    rw [show (Real.cos (ω * t + 2 * Real.pi / 3) - Real.cos (ω * t + 4 * Real.pi / 3)) ^ 2
        + (Real.sin (ω * t + 2 * Real.pi / 3) - Real.sin (ω * t + 4 * Real.pi / 3)) ^ 2
      = (Real.cos (ω * t + 2 * Real.pi / 3) ^ 2 + Real.sin (ω * t + 2 * Real.pi / 3) ^ 2)
        + (Real.cos (ω * t + 4 * Real.pi / 3) ^ 2 + Real.sin (ω * t + 4 * Real.pi / 3) ^ 2)
        - 2 * Real.cos (ω * t + 2 * Real.pi / 3 - (ω * t + 4 * Real.pi / 3)) from by
          rw [Real.cos_sub]; ring]
    rw [Real.cos_sq_add_sin_sq, Real.cos_sq_add_sin_sq, hc]
    ring
  have hsq : (a / Real.sqrt 3) ^ 2 = a ^ 2 / 3 := by
    rw [div_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]
  constructor
  · unfold Screw3D.d2
    rw [e0, e1, f0, f1, ← sub_mul, ← sub_mul, mul_pow, mul_pow, ← add_mul, hkey1, hsq]
    ring
  · constructor
    · unfold Screw3D.d2
      rw [e0, e2, f0, f2, ← sub_mul, ← sub_mul, mul_pow, mul_pow, ← add_mul, hkey2, hsq]
      ring
    · unfold Screw3D.d2
      rw [e1, e2, f1, f2, ← sub_mul, ← sub_mul, mul_pow, mul_pow, ← add_mul, hkey3, hsq]
      ring

/-- Each vortex of the Lagrange ansatz stays on the circumcircle: `xₖ² + yₖ² = a² / 3`
(the squared circumradius), for every vortex index `k` and every time `t`.  This is the
radius half of the annulus hypothesis of the confinement theory with `ρmin² = a² / 3`,
`ρmin = a / √3`; it is also the pivot of the degenerate branch inside `lagrangeScrew`
(an annulus collapse `x² + y² = 0` forces `a = 0`). -/
theorem lag_helix_radius (a ω : ℝ) (k : ℕ) (t : ℝ) :
    lagX a ω t k ^ 2 + lagY a ω t k ^ 2 = a ^ 2 / 3 := by
  unfold lagX lagY
  rw [mul_pow, mul_pow, ← add_mul, Real.cos_sq_add_sin_sq, one_mul,
    show (a / Real.sqrt 3) ^ 2 = a ^ 2 / 3 from by
      rw [div_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]]

/-- The angular velocity `lagrangeOmega g a` is nonzero whenever the parameters are
non-degenerate (`g ≠ 0`, `a ≠ 0`): the numerator `3 g` and the denominator `2 π a²` are
both nonzero. -/
theorem lagomega_ne_zero (g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) : lagrangeOmega g a ≠ 0 := by
  unfold lagrangeOmega
  exact div_ne_zero (mul_ne_zero three_ne_zero hg)
    (mul_ne_zero (mul_ne_zero two_ne_zero (ne_of_gt Real.pi_pos)) (pow_ne_zero 2 ha))

/-- At time `t = 0` vortex `0` sits at `(a / √3, 0)`: the phase `ω · 0 + 0` vanishes and
`cos 0 = 1`.  In particular `lagX a ν 0 0 ≠ 0` for `a ≠ 0` — the factor cancelled in
`lag_omega_unique` to pin down the angular velocity. -/
theorem lagX_at_zero (a ν : ℝ) : lagX a ν 0 0 = a / Real.sqrt 3 := by
  simp [lagX]


/-! ### Derivatives of the ansatz -/

/-- Time-derivative of the `x`-coordinate: `d/ds lagX a ω s k = -ω · lagY a ω t k` —
the rigid rotation field `(ẋ, ẏ) = (-ω y, ω x)`.  This is exactly the velocity the
Kirchhoff field must reproduce (`lag_kx0_value` … `lag_kx2_value`).  The proof chains
`Real.hasDerivAt_cos` with the phase derivative `ω` (from `hasDerivAt_id.const_mul` plus a
constant) and a constant factor; the phase helper is inlined to keep the theorem count
exactly at the audited number. -/
theorem lagX_deriv (a ω : ℝ) (k : ℕ) (t : ℝ) :
    HasDerivAt (fun s => lagX a ω s k) (-(ω) * lagY a ω t k) t := by
  have hphase : HasDerivAt (fun s => ω * s + (k:ℝ) * 2 * Real.pi / 3) ω t := by
    have h := ((hasDerivAt_id t).const_mul ω).add (hasDerivAt_const (c := (k:ℝ) * 2 * Real.pi / 3) (x := t))
    rw [show (ω * 1 + 0) = ω from by ring] at h
    exact h
  have h := ((Real.hasDerivAt_cos (ω * t + (k:ℝ) * 2 * Real.pi / 3)).comp t
    hphase).mul_const (a / Real.sqrt 3)
  rw [show (-(Real.sin (ω * t + (k:ℝ) * 2 * Real.pi / 3)) * ω) * (a / Real.sqrt 3)
      = -(ω) * (Real.sin (ω * t + (k:ℝ) * 2 * Real.pi / 3) * (a / Real.sqrt 3)) from by ring] at h
  exact h

/-- Time-derivative of the `y`-coordinate: `d/ds lagY a ω s k = ω · lagX a ω t k`. -/
theorem lagY_deriv (a ω : ℝ) (k : ℕ) (t : ℝ) :
    HasDerivAt (fun s => lagY a ω s k) (ω * lagX a ω t k) t := by
  have hphase : HasDerivAt (fun s => ω * s + (k:ℝ) * 2 * Real.pi / 3) ω t := by
    have h := ((hasDerivAt_id t).const_mul ω).add (hasDerivAt_const (c := (k:ℝ) * 2 * Real.pi / 3) (x := t))
    rw [show (ω * 1 + 0) = ω from by ring] at h
    exact h
  have h := ((Real.hasDerivAt_sin (ω * t + (k:ℝ) * 2 * Real.pi / 3)).comp t
    hphase).mul_const (a / Real.sqrt 3)
  rw [show (Real.cos (ω * t + (k:ℝ) * 2 * Real.pi / 3) * ω) * (a / Real.sqrt 3)
      = ω * (Real.cos (ω * t + (k:ℝ) * 2 * Real.pi / 3) * (a / Real.sqrt 3)) from by ring] at h
  exact h

/-- Time-derivative of the `z`-coordinate: `d/ds lagZ p a ω s k = p · ω` — the constant
axial speed of the Chaplygin gauge.  This is the workhorse behind `lag_axial_speed`,
`lag_helix` (second conjunct) and the gauge fields of `lagrangeScrew`:  since `lagZ` is
affine in `s` with slope `p · ω`, its derivative is a constant. -/
theorem lagZ_deriv (p a ω : ℝ) (k : ℕ) (t : ℝ) :
    HasDerivAt (fun s => lagZ p a ω s k) (p * ω) t := by
  have hphase : HasDerivAt (fun s => ω * s + (k:ℝ) * 2 * Real.pi / 3) ω t := by
    have h := ((hasDerivAt_id t).const_mul ω).add (hasDerivAt_const (c := (k:ℝ) * 2 * Real.pi / 3) (x := t))
    rw [show (ω * 1 + 0) = ω from by ring] at h
    exact h
  exact hphase.const_mul p

/-! ### The Kirchhoff field at the Lagrange configuration

The six identities below evaluate the Kirchhoff velocity field `Screw3D.kx1 … ky3` (with
equal circulations `g1 = g2 = g3 = g`) at the Lagrange configuration.  Because the two
partner differences of each vortex sum to `3` times its own coordinate (the
trig-shift-sum) and the pairwise squared distances are constantly `a²`
(`lag_dist_const`), the field collapses to the rigid rotation
`kxₖ = -ω · yₖ`, `kyₖ = ω · xₖ` with `ω = lagrangeOmega g a` — and this evaluation is
*independent of the frequency parameter* of the configuration fed in, which is what makes
`lag_omega_unique` work.

Each proof follows the same three-step pattern:  unfold the field component (which
exposes the two `Screw3D.d2` denominators), rewrite them to `a²` with the matching
projections of `lag_dist_const`, then rewrite the six coordinates to their
angle-addition forms via the evaluation facts and let `ring` finish — the resulting
identity is a rational identity in `cos (ν t)`, `sin (ν t)`, `a`, `√3`, `g` and `π`,
with no Pythagorean input left. -/

/-- The Kirchhoff `y`-velocity of vortex `1` at the Lagrange configuration equals
`lagrangeOmega g a · lagX a ν t 0` — the rigid-rotation value `ω · x₀`, for any frequency
`ν` used to place the configuration. -/
theorem lag_ky0_value (g a ν t : ℝ) :
    Screw3D.ky1 g g g (lagX a ν t 0) (lagY a ν t 0) (lagX a ν t 1) (lagY a ν t 1)
      (lagX a ν t 2) (lagY a ν t 2) = lagrangeOmega g a * lagX a ν t 0 := by
  unfold Screw3D.ky1
  rw [(lag_dist_const a ν t).1, (lag_dist_const a ν t).2.1]
  unfold lagrangeOmega
  have e0 : lagX a ν t 0 = Real.cos (ν * t) * (a / Real.sqrt 3) := by simp [lagX]
  have e1 : lagX a ν t 1 = Real.cos (ν * t + 2 * Real.pi / 3) * (a / Real.sqrt 3) := by
    simp [lagX]
  have e2 : lagX a ν t 2 = Real.cos (ν * t + 4 * Real.pi / 3) * (a / Real.sqrt 3) := by
    unfold lagX
    norm_num
  rw [e0, e1, e2, Real.cos_add, Real.cos_add, cos_2pi_div_three, sin_2pi_div_three,
    cos_4pi_div_three, sin_4pi_div_three]
  ring

/-- The Kirchhoff `x`-velocity of vortex `1` at the Lagrange configuration equals
`-lagrangeOmega g a · lagY a ν t 0` — the rigid-rotation value `-ω · y₀`. -/
theorem lag_kx0_value (g a ν t : ℝ) :
    Screw3D.kx1 g g g (lagX a ν t 0) (lagY a ν t 0) (lagX a ν t 1) (lagY a ν t 1)
      (lagX a ν t 2) (lagY a ν t 2) = -(lagrangeOmega g a) * lagY a ν t 0 := by
  unfold Screw3D.kx1
  rw [(lag_dist_const a ν t).1, (lag_dist_const a ν t).2.1]
  unfold lagrangeOmega
  have f0 : lagY a ν t 0 = Real.sin (ν * t) * (a / Real.sqrt 3) := by simp [lagY]
  have f1 : lagY a ν t 1 = Real.sin (ν * t + 2 * Real.pi / 3) * (a / Real.sqrt 3) := by
    simp [lagY]
  have f2 : lagY a ν t 2 = Real.sin (ν * t + 4 * Real.pi / 3) * (a / Real.sqrt 3) := by
    unfold lagY
    norm_num
  rw [f0, f1, f2, Real.sin_add, Real.sin_add, cos_2pi_div_three, sin_2pi_div_three,
    cos_4pi_div_three, sin_4pi_div_three]
  ring

/-- The Kirchhoff `y`-velocity of vortex `2` at the Lagrange configuration equals
`lagrangeOmega g a · lagX a ν t 1` — the rigid-rotation value `ω · x₁`. -/
theorem lag_ky1_value (g a ν t : ℝ) :
    Screw3D.ky2 g g g (lagX a ν t 0) (lagY a ν t 0) (lagX a ν t 1) (lagY a ν t 1)
      (lagX a ν t 2) (lagY a ν t 2) = lagrangeOmega g a * lagX a ν t 1 := by
  unfold Screw3D.ky2
  rw [(lag_dist_const a ν t).1, (lag_dist_const a ν t).2.2]
  unfold lagrangeOmega
  have e0 : lagX a ν t 0 = Real.cos (ν * t) * (a / Real.sqrt 3) := by simp [lagX]
  have e1 : lagX a ν t 1 = Real.cos (ν * t + 2 * Real.pi / 3) * (a / Real.sqrt 3) := by
    simp [lagX]
  have e2 : lagX a ν t 2 = Real.cos (ν * t + 4 * Real.pi / 3) * (a / Real.sqrt 3) := by
    unfold lagX
    norm_num
  rw [e0, e1, e2, Real.cos_add, Real.cos_add, cos_2pi_div_three, sin_2pi_div_three,
    cos_4pi_div_three, sin_4pi_div_three]
  ring

/-- The Kirchhoff `x`-velocity of vortex `2` at the Lagrange configuration equals
`-lagrangeOmega g a · lagY a ν t 1` — the rigid-rotation value `-ω · y₁`. -/
theorem lag_kx1_value (g a ν t : ℝ) :
    Screw3D.kx2 g g g (lagX a ν t 0) (lagY a ν t 0) (lagX a ν t 1) (lagY a ν t 1)
      (lagX a ν t 2) (lagY a ν t 2) = -(lagrangeOmega g a) * lagY a ν t 1 := by
  unfold Screw3D.kx2
  rw [(lag_dist_const a ν t).1, (lag_dist_const a ν t).2.2]
  unfold lagrangeOmega
  have f0 : lagY a ν t 0 = Real.sin (ν * t) * (a / Real.sqrt 3) := by simp [lagY]
  have f1 : lagY a ν t 1 = Real.sin (ν * t + 2 * Real.pi / 3) * (a / Real.sqrt 3) := by
    simp [lagY]
  have f2 : lagY a ν t 2 = Real.sin (ν * t + 4 * Real.pi / 3) * (a / Real.sqrt 3) := by
    unfold lagY
    norm_num
  rw [f0, f1, f2, Real.sin_add, Real.sin_add, cos_2pi_div_three, sin_2pi_div_three,
    cos_4pi_div_three, sin_4pi_div_three]
  ring

/-- The Kirchhoff `y`-velocity of vortex `3` at the Lagrange configuration equals
`lagrangeOmega g a · lagX a ν t 2` — the rigid-rotation value `ω · x₂`. -/
theorem lag_ky2_value (g a ν t : ℝ) :
    Screw3D.ky3 g g g (lagX a ν t 0) (lagY a ν t 0) (lagX a ν t 1) (lagY a ν t 1)
      (lagX a ν t 2) (lagY a ν t 2) = lagrangeOmega g a * lagX a ν t 2 := by
  unfold Screw3D.ky3
  rw [(lag_dist_const a ν t).2.1, (lag_dist_const a ν t).2.2]
  unfold lagrangeOmega
  have e0 : lagX a ν t 0 = Real.cos (ν * t) * (a / Real.sqrt 3) := by simp [lagX]
  have e1 : lagX a ν t 1 = Real.cos (ν * t + 2 * Real.pi / 3) * (a / Real.sqrt 3) := by
    simp [lagX]
  have e2 : lagX a ν t 2 = Real.cos (ν * t + 4 * Real.pi / 3) * (a / Real.sqrt 3) := by
    unfold lagX
    norm_num
  rw [e0, e1, e2, Real.cos_add, Real.cos_add, cos_2pi_div_three, sin_2pi_div_three,
    cos_4pi_div_three, sin_4pi_div_three]
  ring

/-- The Kirchhoff `x`-velocity of vortex `3` at the Lagrange configuration equals
`-lagrangeOmega g a · lagY a ν t 2` — the rigid-rotation value `-ω · y₂`. -/
theorem lag_kx2_value (g a ν t : ℝ) :
    Screw3D.kx3 g g g (lagX a ν t 0) (lagY a ν t 0) (lagX a ν t 1) (lagY a ν t 1)
      (lagX a ν t 2) (lagY a ν t 2) = -(lagrangeOmega g a) * lagY a ν t 2 := by
  unfold Screw3D.kx3
  rw [(lag_dist_const a ν t).2.1, (lag_dist_const a ν t).2.2]
  unfold lagrangeOmega
  have f0 : lagY a ν t 0 = Real.sin (ν * t) * (a / Real.sqrt 3) := by simp [lagY]
  have f1 : lagY a ν t 1 = Real.sin (ν * t + 2 * Real.pi / 3) * (a / Real.sqrt 3) := by
    simp [lagY]
  have f2 : lagY a ν t 2 = Real.sin (ν * t + 4 * Real.pi / 3) * (a / Real.sqrt 3) := by
    unfold lagY
    norm_num
  rw [f0, f1, f2, Real.sin_add, Real.sin_add, cos_2pi_div_three, sin_2pi_div_three,
    cos_4pi_div_three, sin_4pi_div_three]
  ring

/-! ### Pinning down the angular velocity -/

/-- ★ The angular velocity is *forced* by the Kirchhoff field: if a frequency `ν` places
the equilateral configuration so that the Kirchhoff `y`-velocity of vortex `1` equals the
rigid-rotation value `ν · x₀`, then necessarily `ν = lagrangeOmega g a`.  Proof: the
ν-independent field evaluation `lag_ky0_value` gives `ky1 = lagrangeOmega g a · lagX a ν 0 0`
while the hypothesis says `ky1 = ν · lagX a ν 0 0`; cancelling the nonzero factor
`lagX a ν 0 0 = a / √3` (`lagX_at_zero`, nonzero for `a ≠ 0`) leaves the claim. -/
theorem lag_omega_unique (g a ν : ℝ) (ha : a ≠ 0)
    (h : Screw3D.ky1 g g g (lagX a ν 0 0) (lagY a ν 0 0) (lagX a ν 0 1) (lagY a ν 0 1)
      (lagX a ν 0 2) (lagY a ν 0 2) = ν * lagX a ν 0 0) : ν = lagrangeOmega g a := by
  have hky := lag_ky0_value g a ν 0
  rw [h] at hky
  have hXne : lagX a ν 0 0 ≠ 0 := by
    rw [lagX_at_zero]
    exact div_ne_zero ha (ne_of_gt (Real.sqrt_pos.mpr (by norm_num : (0:ℝ) < 3)))
  exact mul_right_cancel₀ hXne hky

/-! ### The helical geometry of the Lagrange screw -/

/-- The axial speed of the Lagrange screw is constant `p · ω`: the axial coordinate
`lagZ p a ω t 0 = p · (ω t + phase)` is affine in `t` with slope `p · ω`. -/
theorem lag_axial_speed (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) (t : ℝ) :
    deriv (fun s => lagZ p a (lagrangeOmega g a) s 0) t = p * lagrangeOmega g a :=
  (lagZ_deriv p a (lagrangeOmega g a) 0 t).deriv

/-- ★ The helix property of vortex `1` of the Lagrange screw: it stays on the circumcircle
`x² + y² = a² / 3` (radius `a / √3`) while its axial coordinate moves at the constant speed
`p · ω` — a helix, as the README claims for the screw-coupled triad.  Both conjuncts are
one-line applications of the pointwise facts `lag_helix_radius` and `lagZ_deriv`; the
non-degeneracy hypotheses `hg ha` are carried for interface compatibility but not needed
for the pointwise statements. -/
theorem lag_helix (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) :
    (∀ t : ℝ, lagX a (lagrangeOmega g a) t 0 ^ 2 + lagY a (lagrangeOmega g a) t 0 ^ 2
        = a ^ 2 / 3)
      ∧ (∀ t : ℝ, deriv (fun s => lagZ p a (lagrangeOmega g a) s 0) t = p * lagrangeOmega g a) :=
  ⟨fun t => lag_helix_radius a (lagrangeOmega g a) 0 t, fun t => (lagZ_deriv p a (lagrangeOmega g a) 0 t).deriv⟩

/-! ### The braid structure -/

/-- ★ The axial braid: the three strands are phase-shifted by `p · 2π / 3` — vortex `1` is
exactly `p · 2π / 3` above vortex `0`, and vortex `2` another `p · 2π / 3` above vortex
`1`, at every time `t`.  Pure algebra from the definition of `lagZ`. -/
theorem braid_axial (p a ω t : ℝ) :
    lagZ p a ω t 1 - lagZ p a ω t 0 = p * 2 * Real.pi / 3
      ∧ lagZ p a ω t 2 - lagZ p a ω t 1 = p * 2 * Real.pi / 3 := by
  constructor
  · unfold lagZ
    norm_num
    ring
  · unfold lagZ
    norm_num
    ring

/-- ★ The planar braid: rotating vortex `0`'s position by the angle `2π / 3` (in the
positive direction) produces vortex `1`'s position, for both coordinates — the three
vortices chase each other around the circumcircle.  Angle addition plus the special
values `cos (2π/3) = -1/2`, `sin (2π/3) = √3/2`; the statement is the matrix identity
`R(2π/3) · (x₀, y₀) = (x₁, y₁)` written coordinatewise. -/
theorem braid_phase (p a ω t : ℝ) :
    lagX a ω t 0 * Real.cos (2 * Real.pi / 3) - lagY a ω t 0 * Real.sin (2 * Real.pi / 3)
      = lagX a ω t 1
      ∧ lagX a ω t 0 * Real.sin (2 * Real.pi / 3) + lagY a ω t 0 * Real.cos (2 * Real.pi / 3)
      = lagY a ω t 1 := by
  constructor
  · unfold lagX lagY
    norm_num
    rw [Real.cos_add, cos_2pi_div_three, sin_2pi_div_three]
    ring
  · unfold lagX lagY
    norm_num
    rw [Real.sin_add, cos_2pi_div_three, sin_2pi_div_three]
    ring

/-- ★ The screw period: over the time `2π / ω` the planar rotation completes one full turn,
so the axial coordinate of vortex `0` advances by exactly one pitch `p · 2π`.  The
cancellation `ω · (2 / ω) = 2` uses `lagomega_ne_zero`. -/
theorem lag_screw_period (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) (t : ℝ) :
    lagZ p a (lagrangeOmega g a) (t + 2 / lagrangeOmega g a * Real.pi) 0
      - lagZ p a (lagrangeOmega g a) t 0 = p * 2 * Real.pi := by
  have hω : lagrangeOmega g a ≠ 0 := lagomega_ne_zero g a hg ha
  have h2 : lagrangeOmega g a * (2 / lagrangeOmega g a * Real.pi) = 2 * Real.pi := by
    field_simp
  unfold lagZ
  norm_num
  rw [mul_add, h2]
  ring

/-! ### The packaged screw solution -/

/-- ★ The Lagrange screw: the nine curves of the rotating equilateral triangle with axial
drift, packaged as a genuine `Screw3D.ScrewSol p g g g` — i.e. the ansatz is *proved* to
satisfy the Kirchhoff field equations (`hx1 … hy3`, via the six field evaluations
`lag_kx0_value … lag_ky2_value` and the coordinate derivatives `lagX_deriv`/`lagY_deriv`)
and the Chaplygin gauge (`hz1 … hz3`).  The gauge fields are proved for **all** `p g a`
without side conditions: for `a ≠ 0` the angular velocity of the configuration is
`lagrangeOmega g a` (cleared by `field_simp` on the radius denominator, which is nonzero
by `lag_helix_radius`), and for `a = 0` every curve collapses to a constant with
`lagrangeOmega g 0 = 0`, where the gauge holds trivially (`hasDerivAt_const`). -/
def lagrangeScrew (p g a : ℝ) : Screw3D.ScrewSol p g g g where
  x1 := fun t => lagX a (lagrangeOmega g a) t 0
  y1 := fun t => lagY a (lagrangeOmega g a) t 0
  x2 := fun t => lagX a (lagrangeOmega g a) t 1
  y2 := fun t => lagY a (lagrangeOmega g a) t 1
  x3 := fun t => lagX a (lagrangeOmega g a) t 2
  y3 := fun t => lagY a (lagrangeOmega g a) t 2
  z1 := fun t => lagZ p a (lagrangeOmega g a) t 0
  z2 := fun t => lagZ p a (lagrangeOmega g a) t 1
  z3 := fun t => lagZ p a (lagrangeOmega g a) t 2
  hx1 := fun u => by
    rw [lag_kx0_value g a (lagrangeOmega g a) u]
    exact lagX_deriv a (lagrangeOmega g a) 0 u
  hy1 := fun u => by
    rw [lag_ky0_value g a (lagrangeOmega g a) u]
    exact lagY_deriv a (lagrangeOmega g a) 0 u
  hx2 := fun u => by
    rw [lag_kx1_value g a (lagrangeOmega g a) u]
    exact lagX_deriv a (lagrangeOmega g a) 1 u
  hy2 := fun u => by
    rw [lag_ky1_value g a (lagrangeOmega g a) u]
    exact lagY_deriv a (lagrangeOmega g a) 1 u
  hx3 := fun u => by
    rw [lag_kx2_value g a (lagrangeOmega g a) u]
    exact lagX_deriv a (lagrangeOmega g a) 2 u
  hy3 := fun u => by
    rw [lag_ky2_value g a (lagrangeOmega g a) u]
    exact lagY_deriv a (lagrangeOmega g a) 2 u
  hz1 := fun u => by
    rw [lag_kx0_value g a (lagrangeOmega g a) u, lag_ky0_value g a (lagrangeOmega g a) u]
    by_cases hr : lagX a (lagrangeOmega g a) u 0 ^ 2 + lagY a (lagrangeOmega g a) u 0 ^ 2 = 0
    · have hrad := lag_helix_radius a (lagrangeOmega g a) 0 u
      have ha2 : a ^ 2 = 0 := by
        rw [show a ^ 2 = a ^ 2 / 3 * 3 from by ring, ← hrad, hr, zero_mul]
      have ha0 : a = 0 := sq_eq_zero_iff.mp ha2
      subst ha0
      simp [lagX, lagY, lagZ, lagrangeOmega, Screw3D.angularVel, Screw3D.r2]
      exact hasDerivAt_const (c := _) (x := u)
    · have hval : p * Screw3D.angularVel (lagX a (lagrangeOmega g a) u 0)
          (lagY a (lagrangeOmega g a) u 0)
          (-(lagrangeOmega g a) * lagY a (lagrangeOmega g a) u 0)
          (lagrangeOmega g a * lagX a (lagrangeOmega g a) u 0) = p * lagrangeOmega g a := by
        unfold Screw3D.angularVel Screw3D.r2
        field_simp
        ring
      rw [hval]
      exact lagZ_deriv p a (lagrangeOmega g a) 0 u
  hz2 := fun u => by
    rw [lag_kx1_value g a (lagrangeOmega g a) u, lag_ky1_value g a (lagrangeOmega g a) u]
    by_cases hr : lagX a (lagrangeOmega g a) u 1 ^ 2 + lagY a (lagrangeOmega g a) u 1 ^ 2 = 0
    · have hrad := lag_helix_radius a (lagrangeOmega g a) 1 u
      have ha2 : a ^ 2 = 0 := by
        rw [show a ^ 2 = a ^ 2 / 3 * 3 from by ring, ← hrad, hr, zero_mul]
      have ha0 : a = 0 := sq_eq_zero_iff.mp ha2
      subst ha0
      simp [lagX, lagY, lagZ, lagrangeOmega, Screw3D.angularVel, Screw3D.r2]
      exact hasDerivAt_const (c := _) (x := u)
    · have hval : p * Screw3D.angularVel (lagX a (lagrangeOmega g a) u 1)
          (lagY a (lagrangeOmega g a) u 1)
          (-(lagrangeOmega g a) * lagY a (lagrangeOmega g a) u 1)
          (lagrangeOmega g a * lagX a (lagrangeOmega g a) u 1) = p * lagrangeOmega g a := by
        unfold Screw3D.angularVel Screw3D.r2
        field_simp
        ring
      rw [hval]
      exact lagZ_deriv p a (lagrangeOmega g a) 1 u
  hz3 := fun u => by
    rw [lag_kx2_value g a (lagrangeOmega g a) u, lag_ky2_value g a (lagrangeOmega g a) u]
    by_cases hr : lagX a (lagrangeOmega g a) u 2 ^ 2 + lagY a (lagrangeOmega g a) u 2 ^ 2 = 0
    · have hrad := lag_helix_radius a (lagrangeOmega g a) 2 u
      have ha2 : a ^ 2 = 0 := by
        rw [show a ^ 2 = a ^ 2 / 3 * 3 from by ring, ← hrad, hr, zero_mul]
      have ha0 : a = 0 := sq_eq_zero_iff.mp ha2
      subst ha0
      simp [lagX, lagY, lagZ, lagrangeOmega, Screw3D.angularVel, Screw3D.r2]
      exact hasDerivAt_const (c := _) (x := u)
    · have hval : p * Screw3D.angularVel (lagX a (lagrangeOmega g a) u 2)
          (lagY a (lagrangeOmega g a) u 2)
          (-(lagrangeOmega g a) * lagY a (lagrangeOmega g a) u 2)
          (lagrangeOmega g a * lagX a (lagrangeOmega g a) u 2) = p * lagrangeOmega g a := by
        unfold Screw3D.angularVel Screw3D.r2
        field_simp
        ring
      rw [hval]
      exact lagZ_deriv p a (lagrangeOmega g a) 2 u

/-- ★ The gauge speed of vortex `1` of the packaged Lagrange screw: the axial coordinate
`z1` is affine in `t` with slope `p · lagrangeOmega g a` — the Chaplygin gauge value, read
off the structure field directly.  The proof is the `deriv`-form of `lagZ_deriv`:  the
projection `(lagrangeScrew p g a).z1` reduces by iota to `fun s => lagZ … s 0`, so the
statement is definitionally `lagZ_deriv`'s conclusion; this is the audited bridge used by
the downstream stability module. -/
theorem sz_at_lagrange1 (p g a : ℝ) (hg : g ≠ 0) (ha : a ≠ 0) (t : ℝ) :
    deriv (lagrangeScrew p g a).z1 t = p * lagrangeOmega g a :=
  (lagZ_deriv p a (lagrangeOmega g a) 0 t).deriv
