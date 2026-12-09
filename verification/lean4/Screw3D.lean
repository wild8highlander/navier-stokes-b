/-
Copyright (c) 2025 the nsb-lab-research project. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: nsb-lab-research reconstruction team
-/
import Mathlib

/-!
# Screw3D — the screw-coupled Kirchhoff triad

Three point vortices with circulations `g1, g2, g3` evolving under the Kirchhoff
dynamics in the plane, with axial coordinates slaved to the angular velocity of each
vortex by the Chaplygin gauge `ż_k = p · Θ̇_k`.  A *screw solution* is a `ScrewSol p g1 g2 g3`:
nine curves `x1, y1, …, z3` whose planar components satisfy the Kirchhoff field equations
and whose axial components satisfy the gauge.

## Main definitions

* `d2`, `vortexDist`, `r2` — pairwise squared distances, distances and squared radii;
* `kx1 … ky3` — the Kirchhoff velocity field of the three vortices (six functions);
* `angularVel` — the angular velocity `Θ̇ = (x ẏ - y ẋ) / (x² + y²)` of a point;
* `Hvortex` — the Kirchhoff Hamiltonian `-1/(2π) Σ_{i<j} gᵢgⱼ log rᵢⱼ`;
* `Pinv`, `Qinv`, `Iinv` — the Kirchhoff invariants as coordinate functions;
* `polarAngle` — the planar polar-angle chart `arctan (y / x)`;
* `confineConst` — the axial-confinement constant of the annulus regime;
* `ScrewSol` — the structure bundling a screw-coupled solution.

## Main results

* `screw_invariant_deriv1` / `screw_invariant_const1` — the transport invariant
  `z1 - p · arctan (y1 / x1)` is constant along a screw solution (the helical pitch);
* `P_screw_conserved`, `Q_screw_conserved`, `I_screw_conserved` — the three Kirchhoff
  invariants are constant along every screw solution, by pairwise cancellation of the
  antisymmetric field contributions;
* `H_screw_conserved` — the Kirchhoff Hamiltonian is conserved (log derivatives need
  the honest hypothesis `dᵢⱼ² > 0` along the solution);
* `sz1_abs_le`, `sz2_abs_le`, `sz3_abs_le` — the axial speed is bounded on the annulus
  regime by exactly the README constant;
* `axial_confinement_1 … axial_confinement_3` — `|z_k(T) - z_k(0)| ≤ C · T` on the annulus.

## Honest boundary

The Kirchhoff field is an arbitrary smooth vector field condition here: a `ScrewSol`
bundles *any* curves satisfying it, and all conservation laws are proved for that
bundled data.  Existence/uniqueness for the Kirchhoff ODE is not claimed in this module.
For `H_screw_conserved` the hypotheses `hd12 hd13 hd23` (non-coincidence of the three
vortices along the solution) are added honestly; the log derivative `d/du log rᵢⱼ =
(dᵢⱼ²)' / (2 dᵢⱼ²)` needs them.
-/

noncomputable section

namespace Screw3D

/-- Pairwise squared distance of two planar points. -/
def d2 (x1 y1 x2 y2 : ℝ) : ℝ := (x1 - x2) ^ 2 + (y1 - y2) ^ 2

/-- Pairwise Euclidean distance of two planar points. -/
def vortexDist (x1 y1 x2 y2 : ℝ) : ℝ := Real.sqrt (d2 x1 y1 x2 y2)

/-- Squared distance of a planar point from the origin. -/
def r2 (x y : ℝ) : ℝ := x ^ 2 + y ^ 2

/-- Kirchhoff `x`-velocity of vortex 1: `ẋ1 = -(1/2π) Σ_{j≠1} gⱼ (y1 - yⱼ) / d1ⱼ²`. -/
def kx1 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  -((g2 * (y1 - y2) / d2 x1 y1 x2 y2 + g3 * (y1 - y3) / d2 x1 y1 x3 y3) / (2 * Real.pi))

/-- Kirchhoff `y`-velocity of vortex 1: `ẏ1 = (1/2π) Σ_{j≠1} gⱼ (x1 - xⱼ) / d1ⱼ²`. -/
def ky1 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  (g2 * (x1 - x2) / d2 x1 y1 x2 y2 + g3 * (x1 - x3) / d2 x1 y1 x3 y3) / (2 * Real.pi)

/-- Kirchhoff `x`-velocity of vortex 2. -/
def kx2 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  -((g1 * (y2 - y1) / d2 x1 y1 x2 y2 + g3 * (y2 - y3) / d2 x2 y2 x3 y3) / (2 * Real.pi))

/-- Kirchhoff `y`-velocity of vortex 2. -/
def ky2 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  (g1 * (x2 - x1) / d2 x1 y1 x2 y2 + g3 * (x2 - x3) / d2 x2 y2 x3 y3) / (2 * Real.pi)

/-- Kirchhoff `x`-velocity of vortex 3. -/
def kx3 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  -((g1 * (y3 - y1) / d2 x1 y1 x3 y3 + g2 * (y3 - y2) / d2 x2 y2 x3 y3) / (2 * Real.pi))

/-- Kirchhoff `y`-velocity of vortex 3. -/
def ky3 (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  (g1 * (x3 - x1) / d2 x1 y1 x3 y3 + g2 * (x3 - x2) / d2 x2 y2 x3 y3) / (2 * Real.pi)

/-- Angular velocity of a planar point `(x, y)` with velocity `(vx, vy)`. -/
def angularVel (x y vx vy : ℝ) : ℝ := (x * vy - y * vx) / r2 x y

/-- Kirchhoff Hamiltonian `H = -(1/2π) Σ_{i<j} gᵢgⱼ log rᵢⱼ` of the triad. -/
def Hvortex (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  -((g1 * g2 * Real.log (vortexDist x1 y1 x2 y2)
      + g1 * g3 * Real.log (vortexDist x1 y1 x3 y3)
      + g2 * g3 * Real.log (vortexDist x2 y2 x3 y3)) / (2 * Real.pi))

/-- The Kirchhoff invariant `P = Σ gᵢ xᵢ` (first linear momentum coordinate). -/
def Pinv (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ := g1 * x1 + g2 * x2 + g3 * x3

/-- The Kirchhoff invariant `Q = Σ gᵢ yᵢ` (second linear momentum coordinate). -/
def Qinv (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ := g1 * y1 + g2 * y2 + g3 * y3

/-- The Kirchhoff invariant `I = Σ gᵢ (xᵢ² + yᵢ²)` (angular-momentum coordinate). -/
def Iinv (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) : ℝ :=
  g1 * (x1 ^ 2 + y1 ^ 2) + g2 * (x2 ^ 2 + y2 ^ 2) + g3 * (x3 ^ 2 + y3 ^ 2)

/-- The planar polar-angle chart used by the Chaplygin gauge: `arctan (y / x)`.
Defined only where `x ≠ 0`, which the transport theorems assume honestly. -/
def polarAngle (x y : ℝ) : ℝ := Real.arctan (y / x)

/-- The axial-confinement constant `|p| · (|g2| + |g3|) / (π √dmin) / ρmin` of the
annulus regime: the exact bound the README states for the axial drift speed. -/
def confineConst (p g2 g3 ρmin dmin : ℝ) : ℝ :=
  |p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin

/-- A screw-coupled Kirchhoff solution: planar curves satisfying the Kirchhoff field
and axial curves slaved to them by the Chaplygin gauge `ż = p · Θ̇`, where `Θ̇ =
angularVel x y ẋ ẏ = (x ẏ - y ẋ)/(x² + y²)` is the angular velocity of the plane
projection (the field values `kx1 …` are passed as the velocity arguments `(vx, vy)`). -/
structure ScrewSol (p g1 g2 g3 : ℝ) where
  x1 : ℝ → ℝ
  y1 : ℝ → ℝ
  x2 : ℝ → ℝ
  y2 : ℝ → ℝ
  x3 : ℝ → ℝ
  y3 : ℝ → ℝ
  z1 : ℝ → ℝ
  z2 : ℝ → ℝ
  z3 : ℝ → ℝ
  hx1 : ∀ u : ℝ, HasDerivAt x1 (kx1 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u)) u
  hy1 : ∀ u : ℝ, HasDerivAt y1 (ky1 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u)) u
  hx2 : ∀ u : ℝ, HasDerivAt x2 (kx2 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u)) u
  hy2 : ∀ u : ℝ, HasDerivAt y2 (ky2 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u)) u
  hx3 : ∀ u : ℝ, HasDerivAt x3 (kx3 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u)) u
  hy3 : ∀ u : ℝ, HasDerivAt y3 (ky3 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u)) u
  hz1 : ∀ u : ℝ, HasDerivAt z1 (p * angularVel (x1 u) (y1 u)
      (kx1 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u))
      (ky1 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u))) u
  hz2 : ∀ u : ℝ, HasDerivAt z2 (p * angularVel (x2 u) (y2 u)
      (kx2 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u))
      (ky2 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u))) u
  hz3 : ∀ u : ℝ, HasDerivAt z3 (p * angularVel (x3 u) (y3 u)
      (kx3 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u))
      (ky3 g1 g2 g3 (x1 u) (y1 u) (x2 u) (y2 u) (x3 u) (y3 u))) u

/-! ### Elementary distance lemmas -/

/-- The squared distance is symmetric under exchanging the two points. -/
theorem d2_symm (x1 y1 x2 y2 : ℝ) : d2 x1 y1 x2 y2 = d2 x2 y2 x1 y1 := by
  unfold d2; ring

/-- Any lower bound `dmin > 0` for a squared distance makes the squared distance
strictly positive. -/
theorem d2_pos_of_le (x1 y1 x2 y2 dmin : ℝ) (hd : 0 < dmin) (hle : dmin ≤ d2 x1 y1 x2 y2) :
    0 < d2 x1 y1 x2 y2 :=
  lt_of_lt_of_le hd hle

/-- On the annulus regime (`dᵢⱼ² ≥ dmin > 0`) each coordinate difference divided by the
squared distance is bounded by `1 / √dmin`: indeed `|y1 - y2| ≤ √dᵢⱼ` and
`√dᵢⱼ / dᵢⱼ² = 1 / √dᵢⱼ ≤ 1 / √dmin`.  Stated as a conjunction because both the
`y`-difference (used by the `kx` field bound) and the `x`-difference (used by the
`ky` field bound) are needed. -/
theorem abs_coord_diff_div_le (x1 y1 x2 y2 dmin : ℝ) (hd : 0 < dmin)
    (hle : dmin ≤ d2 x1 y1 x2 y2) :
    |y1 - y2| / d2 x1 y1 x2 y2 ≤ 1 / Real.sqrt dmin ∧
      |x1 - x2| / d2 x1 y1 x2 y2 ≤ 1 / Real.sqrt dmin := by
  have hd2 : 0 < d2 x1 y1 x2 y2 := d2_pos_of_le x1 y1 x2 y2 dmin hd hle
  have hsqr2 : Real.sqrt (d2 x1 y1 x2 y2) ^ 2 = d2 x1 y1 x2 y2 := Real.sq_sqrt (le_of_lt hd2)
  have hsqdmin : Real.sqrt dmin ^ 2 = dmin := Real.sq_sqrt (le_of_lt hd)
  have hsqrtne : Real.sqrt (d2 x1 y1 x2 y2) ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hd2)
  have hsqrtminne : Real.sqrt dmin ≠ 0 := ne_of_gt (Real.sqrt_pos.mpr hd)
  have hy2 : (y1 - y2) ^ 2 ≤ d2 x1 y1 x2 y2 := by
    unfold d2; exact le_add_of_nonneg_left (sq_nonneg (x1 - x2))
  have hx2' : (x1 - x2) ^ 2 ≤ d2 x1 y1 x2 y2 := by
    unfold d2; exact le_add_of_nonneg_right (sq_nonneg (y1 - y2))
  have hy3 : |y1 - y2| ≤ Real.sqrt (d2 x1 y1 x2 y2) :=
    (Real.le_sqrt (abs_nonneg _) (le_of_lt hd2)).mpr (by rw [sq_abs]; exact hy2)
  have hx3 : |x1 - x2| ≤ Real.sqrt (d2 x1 y1 x2 y2) :=
    (Real.le_sqrt (abs_nonneg _) (le_of_lt hd2)).mpr (by rw [sq_abs]; exact hx2')
  constructor
  · rw [div_le_div_iff hd2 (Real.sqrt_pos.mpr hd)]
    calc |y1 - y2| * Real.sqrt dmin
        ≤ Real.sqrt (d2 x1 y1 x2 y2) * Real.sqrt dmin :=
          mul_le_mul_of_nonneg_right hy3 (le_of_lt (Real.sqrt_pos.mpr hd))
      _ = Real.sqrt dmin * Real.sqrt (d2 x1 y1 x2 y2) := by ring
      _ ≤ d2 x1 y1 x2 y2 := by
          have hsqle : Real.sqrt dmin ≤ Real.sqrt (d2 x1 y1 x2 y2) :=
            Real.sqrt_le_sqrt hle
          calc Real.sqrt dmin * Real.sqrt (d2 x1 y1 x2 y2)
              ≤ Real.sqrt (d2 x1 y1 x2 y2) * Real.sqrt (d2 x1 y1 x2 y2) :=
                mul_le_mul_of_nonneg_right hsqle (le_of_lt (Real.sqrt_pos.mpr hd2))
            _ = d2 x1 y1 x2 y2 := Real.mul_self_sqrt (le_of_lt hd2)
      _ ≤ 1 * d2 x1 y1 x2 y2 := by rw [one_mul]
  · rw [div_le_div_iff hd2 (Real.sqrt_pos.mpr hd)]
    calc |x1 - x2| * Real.sqrt dmin
        ≤ Real.sqrt (d2 x1 y1 x2 y2) * Real.sqrt dmin :=
          mul_le_mul_of_nonneg_right hx3 (le_of_lt (Real.sqrt_pos.mpr hd))
      _ = Real.sqrt dmin * Real.sqrt (d2 x1 y1 x2 y2) := by ring
      _ ≤ d2 x1 y1 x2 y2 := by
          have hsqle : Real.sqrt dmin ≤ Real.sqrt (d2 x1 y1 x2 y2) :=
            Real.sqrt_le_sqrt hle
          calc Real.sqrt dmin * Real.sqrt (d2 x1 y1 x2 y2)
              ≤ Real.sqrt (d2 x1 y1 x2 y2) * Real.sqrt (d2 x1 y1 x2 y2) :=
                mul_le_mul_of_nonneg_right hsqle (le_of_lt (Real.sqrt_pos.mpr hd2))
            _ = d2 x1 y1 x2 y2 := Real.mul_self_sqrt (le_of_lt hd2)
      _ ≤ 1 * d2 x1 y1 x2 y2 := by rw [one_mul]

/-! ### Annulus bounds for the Kirchhoff field -/

/-- On the annulus regime, `|kx1| ≤ (|g2| + |g3|) / (2π √dmin)`: each term
`|gⱼ (y1 - yⱼ)| / d1ⱼ² ≤ |gⱼ| / √dmin`. -/
theorem abs_field_x_le (g1 g2 g3 x1 y1 x2 y2 x3 y3 dmin : ℝ) (hd : 0 < dmin)
    (h1 : dmin ≤ d2 x1 y1 x2 y2) (h2 : dmin ≤ d2 x1 y1 x3 y3) :
    |kx1 g1 g2 g3 x1 y1 x2 y2 x3 y3| ≤ (|g2| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by
  have hd12 : 0 < d2 x1 y1 x2 y2 := d2_pos_of_le x1 y1 x2 y2 dmin hd h1
  have hd13 : 0 < d2 x1 y1 x3 y3 := d2_pos_of_le x1 y1 x3 y3 dmin hd h2
  have key12 := (abs_coord_diff_div_le x1 y1 x2 y2 dmin hd h1).1
  have key13 := (abs_coord_diff_div_le x1 y1 x3 y3 dmin hd h2).1
  have hA : |g2 * (y1 - y2) / d2 x1 y1 x2 y2| ≤ |g2| / Real.sqrt dmin := by
    calc |g2 * (y1 - y2) / d2 x1 y1 x2 y2|
        = |g2| * (|y1 - y2| / d2 x1 y1 x2 y2) := by
          rw [abs_div, abs_mul, abs_of_pos hd12]; ring
      _ ≤ |g2| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key12 (abs_nonneg g2)
      _ = |g2| / Real.sqrt dmin := by ring
  have hB : |g3 * (y1 - y3) / d2 x1 y1 x3 y3| ≤ |g3| / Real.sqrt dmin := by
    calc |g3 * (y1 - y3) / d2 x1 y1 x3 y3|
        = |g3| * (|y1 - y3| / d2 x1 y1 x3 y3) := by
          rw [abs_div, abs_mul, abs_of_pos hd13]; ring
      _ ≤ |g3| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key13 (abs_nonneg g3)
      _ = |g3| / Real.sqrt dmin := by ring
  have hsum : |g2 * (y1 - y2) / d2 x1 y1 x2 y2 + g3 * (y1 - y3) / d2 x1 y1 x3 y3|
      ≤ (|g2| + |g3|) / Real.sqrt dmin := by
    calc |g2 * (y1 - y2) / d2 x1 y1 x2 y2 + g3 * (y1 - y3) / d2 x1 y1 x3 y3|
        ≤ |g2 * (y1 - y2) / d2 x1 y1 x2 y2| + |g3 * (y1 - y3) / d2 x1 y1 x3 y3| := abs_add _ _
      _ ≤ |g2| / Real.sqrt dmin + |g3| / Real.sqrt dmin := add_le_add hA hB
      _ = (|g2| + |g3|) / Real.sqrt dmin := by ring
  calc |kx1 g1 g2 g3 x1 y1 x2 y2 x3 y3|
      = |g2 * (y1 - y2) / d2 x1 y1 x2 y2 + g3 * (y1 - y3) / d2 x1 y1 x3 y3|
          / (2 * Real.pi) := by
        rw [kx1, abs_neg, abs_div, abs_of_pos Real.two_pi_pos]
    _ ≤ (|g2| + |g3|) / Real.sqrt dmin / (2 * Real.pi) := by
        rw [div_le_div_iff Real.two_pi_pos Real.two_pi_pos]
        exact mul_le_mul_of_nonneg_right hsum (le_of_lt Real.two_pi_pos)
    _ = (|g2| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by ring

/-- On the annulus regime, `|ky1| ≤ (|g2| + |g3|) / (2π √dmin)`. -/
theorem abs_field_y_le (g1 g2 g3 x1 y1 x2 y2 x3 y3 dmin : ℝ) (hd : 0 < dmin)
    (h1 : dmin ≤ d2 x1 y1 x2 y2) (h2 : dmin ≤ d2 x1 y1 x3 y3) :
    |ky1 g1 g2 g3 x1 y1 x2 y2 x3 y3| ≤ (|g2| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by
  have hd12 : 0 < d2 x1 y1 x2 y2 := d2_pos_of_le x1 y1 x2 y2 dmin hd h1
  have hd13 : 0 < d2 x1 y1 x3 y3 := d2_pos_of_le x1 y1 x3 y3 dmin hd h2
  have key12 := (abs_coord_diff_div_le x1 y1 x2 y2 dmin hd h1).2
  have key13 := (abs_coord_diff_div_le x1 y1 x3 y3 dmin hd h2).2
  have hA : |g2 * (x1 - x2) / d2 x1 y1 x2 y2| ≤ |g2| / Real.sqrt dmin := by
    calc |g2 * (x1 - x2) / d2 x1 y1 x2 y2|
        = |g2| * (|x1 - x2| / d2 x1 y1 x2 y2) := by
          rw [abs_div, abs_mul, abs_of_pos hd12]; ring
      _ ≤ |g2| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key12 (abs_nonneg g2)
      _ = |g2| / Real.sqrt dmin := by ring
  have hB : |g3 * (x1 - x3) / d2 x1 y1 x3 y3| ≤ |g3| / Real.sqrt dmin := by
    calc |g3 * (x1 - x3) / d2 x1 y1 x3 y3|
        = |g3| * (|x1 - x3| / d2 x1 y1 x3 y3) := by
          rw [abs_div, abs_mul, abs_of_pos hd13]; ring
      _ ≤ |g3| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key13 (abs_nonneg g3)
      _ = |g3| / Real.sqrt dmin := by ring
  have hsum : |g2 * (x1 - x2) / d2 x1 y1 x2 y2 + g3 * (x1 - x3) / d2 x1 y1 x3 y3|
      ≤ (|g2| + |g3|) / Real.sqrt dmin := by
    calc |g2 * (x1 - x2) / d2 x1 y1 x2 y2 + g3 * (x1 - x3) / d2 x1 y1 x3 y3|
        ≤ |g2 * (x1 - x2) / d2 x1 y1 x2 y2| + |g3 * (x1 - x3) / d2 x1 y1 x3 y3| := abs_add _ _
      _ ≤ |g2| / Real.sqrt dmin + |g3| / Real.sqrt dmin := add_le_add hA hB
      _ = (|g2| + |g3|) / Real.sqrt dmin := by ring
  calc |ky1 g1 g2 g3 x1 y1 x2 y2 x3 y3|
      = |g2 * (x1 - x2) / d2 x1 y1 x2 y2 + g3 * (x1 - x3) / d2 x1 y1 x3 y3|
          / (2 * Real.pi) := by
        rw [ky1, abs_div, abs_of_pos Real.two_pi_pos]
    _ ≤ (|g2| + |g3|) / Real.sqrt dmin / (2 * Real.pi) := by
        rw [div_le_div_iff Real.two_pi_pos Real.two_pi_pos]
        exact mul_le_mul_of_nonneg_right hsum (le_of_lt Real.two_pi_pos)
    _ = (|g2| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by ring

/-- On the annulus regime, `|kx2| ≤ (|g1| + |g3|) / (2π √dmin)`. -/
theorem abs_field_x2_le (g1 g2 g3 x1 y1 x2 y2 x3 y3 dmin : ℝ) (hd : 0 < dmin)
    (h1 : dmin ≤ d2 x1 y1 x2 y2) (h2 : dmin ≤ d2 x2 y2 x3 y3) :
    |kx2 g1 g2 g3 x1 y1 x2 y2 x3 y3| ≤ (|g1| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by
  have hd12 : 0 < d2 x1 y1 x2 y2 := d2_pos_of_le x1 y1 x2 y2 dmin hd h1
  have hd23 : 0 < d2 x2 y2 x3 y3 := d2_pos_of_le x2 y2 x3 y3 dmin hd h2
  have key21 : |y2 - y1| / d2 x1 y1 x2 y2 ≤ 1 / Real.sqrt dmin := by
    rw [abs_sub_comm y2 y1]
    exact (abs_coord_diff_div_le x1 y1 x2 y2 dmin hd h1).1
  have key23 := (abs_coord_diff_div_le x2 y2 x3 y3 dmin hd h2).1
  have hA : |g1 * (y2 - y1) / d2 x1 y1 x2 y2| ≤ |g1| / Real.sqrt dmin := by
    calc |g1 * (y2 - y1) / d2 x1 y1 x2 y2|
        = |g1| * (|y2 - y1| / d2 x1 y1 x2 y2) := by
          rw [abs_div, abs_mul, abs_of_pos hd12]; ring
      _ ≤ |g1| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key21 (abs_nonneg g1)
      _ = |g1| / Real.sqrt dmin := by ring
  have hB : |g3 * (y2 - y3) / d2 x2 y2 x3 y3| ≤ |g3| / Real.sqrt dmin := by
    calc |g3 * (y2 - y3) / d2 x2 y2 x3 y3|
        = |g3| * (|y2 - y3| / d2 x2 y2 x3 y3) := by
          rw [abs_div, abs_mul, abs_of_pos hd23]; ring
      _ ≤ |g3| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key23 (abs_nonneg g3)
      _ = |g3| / Real.sqrt dmin := by ring
  have hsum : |g1 * (y2 - y1) / d2 x1 y1 x2 y2 + g3 * (y2 - y3) / d2 x2 y2 x3 y3|
      ≤ (|g1| + |g3|) / Real.sqrt dmin := by
    calc |g1 * (y2 - y1) / d2 x1 y1 x2 y2 + g3 * (y2 - y3) / d2 x2 y2 x3 y3|
        ≤ |g1 * (y2 - y1) / d2 x1 y1 x2 y2| + |g3 * (y2 - y3) / d2 x2 y2 x3 y3| := abs_add _ _
      _ ≤ |g1| / Real.sqrt dmin + |g3| / Real.sqrt dmin := add_le_add hA hB
      _ = (|g1| + |g3|) / Real.sqrt dmin := by ring
  calc |kx2 g1 g2 g3 x1 y1 x2 y2 x3 y3|
      = |g1 * (y2 - y1) / d2 x1 y1 x2 y2 + g3 * (y2 - y3) / d2 x2 y2 x3 y3|
          / (2 * Real.pi) := by
        rw [kx2, abs_neg, abs_div, abs_of_pos Real.two_pi_pos]
    _ ≤ (|g1| + |g3|) / Real.sqrt dmin / (2 * Real.pi) := by
        rw [div_le_div_iff Real.two_pi_pos Real.two_pi_pos]
        exact mul_le_mul_of_nonneg_right hsum (le_of_lt Real.two_pi_pos)
    _ = (|g1| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by ring

/-- On the annulus regime, `|ky2| ≤ (|g1| + |g3|) / (2π √dmin)`. -/
theorem abs_field_y2_le (g1 g2 g3 x1 y1 x2 y2 x3 y3 dmin : ℝ) (hd : 0 < dmin)
    (h1 : dmin ≤ d2 x1 y1 x2 y2) (h2 : dmin ≤ d2 x2 y2 x3 y3) :
    |ky2 g1 g2 g3 x1 y1 x2 y2 x3 y3| ≤ (|g1| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by
  have hd12 : 0 < d2 x1 y1 x2 y2 := d2_pos_of_le x1 y1 x2 y2 dmin hd h1
  have hd23 : 0 < d2 x2 y2 x3 y3 := d2_pos_of_le x2 y2 x3 y3 dmin hd h2
  have key21 : |x2 - x1| / d2 x1 y1 x2 y2 ≤ 1 / Real.sqrt dmin := by
    rw [abs_sub_comm x2 x1]
    exact (abs_coord_diff_div_le x1 y1 x2 y2 dmin hd h1).2
  have key23 := (abs_coord_diff_div_le x2 y2 x3 y3 dmin hd h2).2
  have hA : |g1 * (x2 - x1) / d2 x1 y1 x2 y2| ≤ |g1| / Real.sqrt dmin := by
    calc |g1 * (x2 - x1) / d2 x1 y1 x2 y2|
        = |g1| * (|x2 - x1| / d2 x1 y1 x2 y2) := by
          rw [abs_div, abs_mul, abs_of_pos hd12]; ring
      _ ≤ |g1| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key21 (abs_nonneg g1)
      _ = |g1| / Real.sqrt dmin := by ring
  have hB : |g3 * (x2 - x3) / d2 x2 y2 x3 y3| ≤ |g3| / Real.sqrt dmin := by
    calc |g3 * (x2 - x3) / d2 x2 y2 x3 y3|
        = |g3| * (|x2 - x3| / d2 x2 y2 x3 y3) := by
          rw [abs_div, abs_mul, abs_of_pos hd23]; ring
      _ ≤ |g3| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key23 (abs_nonneg g3)
      _ = |g3| / Real.sqrt dmin := by ring
  have hsum : |g1 * (x2 - x1) / d2 x1 y1 x2 y2 + g3 * (x2 - x3) / d2 x2 y2 x3 y3|
      ≤ (|g1| + |g3|) / Real.sqrt dmin := by
    calc |g1 * (x2 - x1) / d2 x1 y1 x2 y2 + g3 * (x2 - x3) / d2 x2 y2 x3 y3|
        ≤ |g1 * (x2 - x1) / d2 x1 y1 x2 y2| + |g3 * (x2 - x3) / d2 x2 y2 x3 y3| := abs_add _ _
      _ ≤ |g1| / Real.sqrt dmin + |g3| / Real.sqrt dmin := add_le_add hA hB
      _ = (|g1| + |g3|) / Real.sqrt dmin := by ring
  calc |ky2 g1 g2 g3 x1 y1 x2 y2 x3 y3|
      = |g1 * (x2 - x1) / d2 x1 y1 x2 y2 + g3 * (x2 - x3) / d2 x2 y2 x3 y3|
          / (2 * Real.pi) := by
        rw [ky2, abs_div, abs_of_pos Real.two_pi_pos]
    _ ≤ (|g1| + |g3|) / Real.sqrt dmin / (2 * Real.pi) := by
        rw [div_le_div_iff Real.two_pi_pos Real.two_pi_pos]
        exact mul_le_mul_of_nonneg_right hsum (le_of_lt Real.two_pi_pos)
    _ = (|g1| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := by ring

/-- On the annulus regime, `|kx3| ≤ (|g1| + |g2|) / (2π √dmin)`. -/
theorem abs_field_x3_le (g1 g2 g3 x1 y1 x2 y2 x3 y3 dmin : ℝ) (hd : 0 < dmin)
    (h1 : dmin ≤ d2 x1 y1 x3 y3) (h2 : dmin ≤ d2 x2 y2 x3 y3) :
    |kx3 g1 g2 g3 x1 y1 x2 y2 x3 y3| ≤ (|g1| + |g2|) / (2 * Real.pi * Real.sqrt dmin) := by
  have hd13 : 0 < d2 x1 y1 x3 y3 := d2_pos_of_le x1 y1 x3 y3 dmin hd h1
  have hd23 : 0 < d2 x2 y2 x3 y3 := d2_pos_of_le x2 y2 x3 y3 dmin hd h2
  have key31 : |y3 - y1| / d2 x1 y1 x3 y3 ≤ 1 / Real.sqrt dmin := by
    rw [abs_sub_comm y3 y1]
    exact (abs_coord_diff_div_le x1 y1 x3 y3 dmin hd h1).1
  have key32 : |y3 - y2| / d2 x2 y2 x3 y3 ≤ 1 / Real.sqrt dmin := by
    rw [abs_sub_comm y3 y2]
    exact (abs_coord_diff_div_le x2 y2 x3 y3 dmin hd h2).1
  have hA : |g1 * (y3 - y1) / d2 x1 y1 x3 y3| ≤ |g1| / Real.sqrt dmin := by
    calc |g1 * (y3 - y1) / d2 x1 y1 x3 y3|
        = |g1| * (|y3 - y1| / d2 x1 y1 x3 y3) := by
          rw [abs_div, abs_mul, abs_of_pos hd13]; ring
      _ ≤ |g1| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key31 (abs_nonneg g1)
      _ = |g1| / Real.sqrt dmin := by ring
  have hB : |g2 * (y3 - y2) / d2 x2 y2 x3 y3| ≤ |g2| / Real.sqrt dmin := by
    calc |g2 * (y3 - y2) / d2 x2 y2 x3 y3|
        = |g2| * (|y3 - y2| / d2 x2 y2 x3 y3) := by
          rw [abs_div, abs_mul, abs_of_pos hd23]; ring
      _ ≤ |g2| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key32 (abs_nonneg g2)
      _ = |g2| / Real.sqrt dmin := by ring
  have hsum : |g1 * (y3 - y1) / d2 x1 y1 x3 y3 + g2 * (y3 - y2) / d2 x2 y2 x3 y3|
      ≤ (|g1| + |g2|) / Real.sqrt dmin := by
    calc |g1 * (y3 - y1) / d2 x1 y1 x3 y3 + g2 * (y3 - y2) / d2 x2 y2 x3 y3|
        ≤ |g1 * (y3 - y1) / d2 x1 y1 x3 y3| + |g2 * (y3 - y2) / d2 x2 y2 x3 y3| := abs_add _ _
      _ ≤ |g1| / Real.sqrt dmin + |g2| / Real.sqrt dmin := add_le_add hA hB
      _ = (|g1| + |g2|) / Real.sqrt dmin := by ring
  calc |kx3 g1 g2 g3 x1 y1 x2 y2 x3 y3|
      = |g1 * (y3 - y1) / d2 x1 y1 x3 y3 + g2 * (y3 - y2) / d2 x2 y2 x3 y3|
          / (2 * Real.pi) := by
        rw [kx3, abs_neg, abs_div, abs_of_pos Real.two_pi_pos]
    _ ≤ (|g1| + |g2|) / Real.sqrt dmin / (2 * Real.pi) := by
        rw [div_le_div_iff Real.two_pi_pos Real.two_pi_pos]
        exact mul_le_mul_of_nonneg_right hsum (le_of_lt Real.two_pi_pos)
    _ = (|g1| + |g2|) / (2 * Real.pi * Real.sqrt dmin) := by ring

/-- On the annulus regime, `|ky3| ≤ (|g1| + |g2|) / (2π √dmin)`. -/
theorem abs_field_y3_le (g1 g2 g3 x1 y1 x2 y2 x3 y3 dmin : ℝ) (hd : 0 < dmin)
    (h1 : dmin ≤ d2 x1 y1 x3 y3) (h2 : dmin ≤ d2 x2 y2 x3 y3) :
    |ky3 g1 g2 g3 x1 y1 x2 y2 x3 y3| ≤ (|g1| + |g2|) / (2 * Real.pi * Real.sqrt dmin) := by
  have hd13 : 0 < d2 x1 y1 x3 y3 := d2_pos_of_le x1 y1 x3 y3 dmin hd h1
  have hd23 : 0 < d2 x2 y2 x3 y3 := d2_pos_of_le x2 y2 x3 y3 dmin hd h2
  have key31 : |x3 - x1| / d2 x1 y1 x3 y3 ≤ 1 / Real.sqrt dmin := by
    rw [abs_sub_comm x3 x1]
    exact (abs_coord_diff_div_le x1 y1 x3 y3 dmin hd h1).2
  have key32 : |x3 - x2| / d2 x2 y2 x3 y3 ≤ 1 / Real.sqrt dmin := by
    rw [abs_sub_comm x3 x2]
    exact (abs_coord_diff_div_le x2 y2 x3 y3 dmin hd h2).2
  have hA : |g1 * (x3 - x1) / d2 x1 y1 x3 y3| ≤ |g1| / Real.sqrt dmin := by
    calc |g1 * (x3 - x1) / d2 x1 y1 x3 y3|
        = |g1| * (|x3 - x1| / d2 x1 y1 x3 y3) := by
          rw [abs_div, abs_mul, abs_of_pos hd13]; ring
      _ ≤ |g1| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key31 (abs_nonneg g1)
      _ = |g1| / Real.sqrt dmin := by ring
  have hB : |g2 * (x3 - x2) / d2 x2 y2 x3 y3| ≤ |g2| / Real.sqrt dmin := by
    calc |g2 * (x3 - x2) / d2 x2 y2 x3 y3|
        = |g2| * (|x3 - x2| / d2 x2 y2 x3 y3) := by
          rw [abs_div, abs_mul, abs_of_pos hd23]; ring
      _ ≤ |g2| * (1 / Real.sqrt dmin) :=
          mul_le_mul_of_nonneg_left key32 (abs_nonneg g2)
      _ = |g2| / Real.sqrt dmin := by ring
  have hsum : |g1 * (x3 - x1) / d2 x1 y1 x3 y3 + g2 * (x3 - x2) / d2 x2 y2 x3 y3|
      ≤ (|g1| + |g2|) / Real.sqrt dmin := by
    calc |g1 * (x3 - x1) / d2 x1 y1 x3 y3 + g2 * (x3 - x2) / d2 x2 y2 x3 y3|
        ≤ |g1 * (x3 - x1) / d2 x1 y1 x3 y3| + |g2 * (x3 - x2) / d2 x2 y2 x3 y3| := abs_add _ _
      _ ≤ |g1| / Real.sqrt dmin + |g2| / Real.sqrt dmin := add_le_add hA hB
      _ = (|g1| + |g2|) / Real.sqrt dmin := by ring
  calc |ky3 g1 g2 g3 x1 y1 x2 y2 x3 y3|
      = |g1 * (x3 - x1) / d2 x1 y1 x3 y3 + g2 * (x3 - x2) / d2 x2 y2 x3 y3|
          / (2 * Real.pi) := by
        rw [ky3, abs_div, abs_of_pos Real.two_pi_pos]
    _ ≤ (|g1| + |g2|) / Real.sqrt dmin / (2 * Real.pi) := by
        rw [div_le_div_iff Real.two_pi_pos Real.two_pi_pos]
        exact mul_le_mul_of_nonneg_right hsum (le_of_lt Real.two_pi_pos)
    _ = (|g1| + |g2|) / (2 * Real.pi * Real.sqrt dmin) := by ring

/-- The angular velocity satisfies `|Θ̇| ≤ (|ẋ| + |ẏ|) / r`: the numerator is bounded by
`r (|ẋ| + |ẏ|)` since `|x|, |y| ≤ r` for `r = √(x² + y²)`, and the denominator is `r²`. -/
theorem abs_angularVel_le (x y vx vy : ℝ) (h : 0 < r2 x y) :
    |angularVel x y vx vy| ≤ (|vx| + |vy|) / Real.sqrt (r2 x y) := by
  have hsqrt : 0 < Real.sqrt (r2 x y) := Real.sqrt_pos.mpr h
  have hxle : |x| ≤ Real.sqrt (r2 x y) :=
    (Real.le_sqrt (abs_nonneg x) (le_of_lt h)).mpr (by
      rw [sq_abs]; unfold r2; exact le_add_of_nonneg_right (sq_nonneg y))
  have hyle : |y| ≤ Real.sqrt (r2 x y) :=
    (Real.le_sqrt (abs_nonneg y) (le_of_lt h)).mpr (by
      rw [sq_abs]; unfold r2; exact le_add_of_nonneg_left (sq_nonneg x))
  have hnum : |x * vy - y * vx| ≤ Real.sqrt (r2 x y) * (|vx| + |vy|) := by
    have e2 : |x * vy| ≤ Real.sqrt (r2 x y) * |vy| := by
      rw [abs_mul]; exact mul_le_mul_of_nonneg_right hxle (abs_nonneg vy)
    have e3 : |y * vx| ≤ Real.sqrt (r2 x y) * |vx| := by
      rw [abs_mul]; exact mul_le_mul_of_nonneg_right hyle (abs_nonneg vx)
    calc |x * vy - y * vx| ≤ |x * vy| + |y * vx| := abs_sub _ _
      _ ≤ Real.sqrt (r2 x y) * |vy| + Real.sqrt (r2 x y) * |vx| := add_le_add e2 e3
      _ = Real.sqrt (r2 x y) * (|vx| + |vy|) := by ring
  calc |angularVel x y vx vy|
      = |x * vy - y * vx| / r2 x y := by
        rw [angularVel, abs_div, abs_of_pos h]
    _ ≤ (|vx| + |vy|) / Real.sqrt (r2 x y) := by
        rw [div_le_div_iff h hsqrt]
        calc |x * vy - y * vx| * Real.sqrt (r2 x y)
            ≤ Real.sqrt (r2 x y) * (|vx| + |vy|) * Real.sqrt (r2 x y) :=
              mul_le_mul_of_nonneg_right hnum (le_of_lt hsqrt)
          _ = (|vx| + |vy|) * (Real.sqrt (r2 x y) * Real.sqrt (r2 x y)) := by ring
          _ = (|vx| + |vy|) * r2 x y := by
              rw [Real.mul_self_sqrt (le_of_lt h)]

/-- From `ρmin² ≤ x² + y²` with `0 < ρmin` we get `ρmin ≤ √(x² + y²)`: the radius of a
point in the annulus dominates the inner radius. -/
theorem rad_le_rad_of_sq (x y ρmin : ℝ) (hρ : 0 < ρmin) (h : ρmin ^ 2 ≤ r2 x y) :
    ρmin ≤ Real.sqrt (r2 x y) := by
  calc ρmin = Real.sqrt (ρmin ^ 2) := by rw [Real.sqrt_sq hρ.le]
    _ ≤ Real.sqrt (r2 x y) := Real.sqrt_le_sqrt h
/-! ### Transport of the gauge along a solution -/

/-- If a real function has derivative `0` everywhere then it is constant: the
endpoint values agree.  Proof by the interval fundamental theorem,
`∫ f' = f t - f s = ∫ 0 = 0`, with a case split on `s ≤ t` because the integral
lemma needs oriented endpoints. -/
theorem const_of_hasDerivAt_zero (F : ℝ → ℝ) (s t : ℝ) (h : ∀ u : ℝ, HasDerivAt F 0 u) :
    F s = F t := by
  rcases le_total s t with hst | hst
  · have hF := intervalIntegral.integral_eq_sub_of_hasDerivAt (f := F)
      (f' := fun _ => (0:ℝ)) (a := s) (b := t)
      (fun x (_ : x ∈ Set.uIcc s t) => h x) intervalIntegrable_const
    simp only [intervalIntegral.integral_const, smul_zero] at hF
    linarith
  · have hF := intervalIntegral.integral_eq_sub_of_hasDerivAt (f := F)
      (f' := fun _ => (0:ℝ)) (a := t) (b := s)
      (fun x (_ : x ∈ Set.uIcc t s) => h x) intervalIntegrable_const
    simp only [intervalIntegral.integral_const, smul_zero] at hF
    linarith

/-! ### Pairwise cancellation in the Kirchhoff field -/

/-- The Kirchhoff `x`-field carries no net circulation-weighted flux: the `(i, j)`
and `(j, i)` pair contributions `gᵢgⱼ (yᵢ - yⱼ)/dᵢⱼ²` cancel pairwise, so
`Σ gᵢ kxᵢ = 0`.  This is the algebraic core of the conservation of `P`. -/
theorem field_x_sum_zero (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) :
    g1 * kx1 g1 g2 g3 x1 y1 x2 y2 x3 y3
      + g2 * kx2 g1 g2 g3 x1 y1 x2 y2 x3 y3
      + g3 * kx3 g1 g2 g3 x1 y1 x2 y2 x3 y3 = 0 := by
  unfold kx1 kx2 kx3
  ring

/-- The Kirchhoff `y`-field analogue: `Σ gᵢ kyᵢ = 0`, the algebraic core of the
conservation of `Q`. -/
theorem field_y_sum_zero (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) :
    g1 * ky1 g1 g2 g3 x1 y1 x2 y2 x3 y3
      + g2 * ky2 g1 g2 g3 x1 y1 x2 y2 x3 y3
      + g3 * ky3 g1 g2 g3 x1 y1 x2 y2 x3 y3 = 0 := by
  unfold ky1 ky2 ky3
  ring

/-- The Hamiltonian bracket of the Kirchhoff field: the symplectic form evaluated
on the field and on the Hamiltonian gradient vanishes identically.  Expanding the
pair terms `(xᵢ - xⱼ)(kxᵢ - kxⱼ) + (yᵢ - yⱼ)(kyᵢ - kyⱼ)`, the coefficient of each
field component `kxᵢ` (resp. `kyᵢ`) is `2π·gᵢ·kyᵢ` (resp. `-2π·gᵢ·kxᵢ`), so the
bracket is `2π Σᵢ gᵢ (kxᵢ kyᵢ - kyᵢ kxᵢ) = 0`.  This is the algebraic core of the
conservation of the Kirchhoff Hamiltonian `H`. -/
theorem hamiltonian_bracket_zero (g1 g2 g3 x1 y1 x2 y2 x3 y3 : ℝ) :
    g1 * g2 * ((2 * (x1 - x2) * (kx1 g1 g2 g3 x1 y1 x2 y2 x3 y3
            - kx2 g1 g2 g3 x1 y1 x2 y2 x3 y3)
          + 2 * (y1 - y2) * (ky1 g1 g2 g3 x1 y1 x2 y2 x3 y3
            - ky2 g1 g2 g3 x1 y1 x2 y2 x3 y3)) / (2 * d2 x1 y1 x2 y2))
      + g1 * g3 * ((2 * (x1 - x3) * (kx1 g1 g2 g3 x1 y1 x2 y2 x3 y3
            - kx3 g1 g2 g3 x1 y1 x2 y2 x3 y3)
          + 2 * (y1 - y3) * (ky1 g1 g2 g3 x1 y1 x2 y2 x3 y3
            - ky3 g1 g2 g3 x1 y1 x2 y2 x3 y3)) / (2 * d2 x1 y1 x3 y3))
      + g2 * g3 * ((2 * (x2 - x3) * (kx2 g1 g2 g3 x1 y1 x2 y2 x3 y3
            - kx3 g1 g2 g3 x1 y1 x2 y2 x3 y3)
          + 2 * (y2 - y3) * (ky2 g1 g2 g3 x1 y1 x2 y2 x3 y3
            - ky3 g1 g2 g3 x1 y1 x2 y2 x3 y3)) / (2 * d2 x2 y2 x3 y3))
      = 0 := by
  have e : g1 * g2 * ((2 * (x1 - x2) * (kx1 g1 g2 g3 x1 y1 x2 y2 x3 y3
          - kx2 g1 g2 g3 x1 y1 x2 y2 x3 y3)
        + 2 * (y1 - y2) * (ky1 g1 g2 g3 x1 y1 x2 y2 x3 y3
          - ky2 g1 g2 g3 x1 y1 x2 y2 x3 y3)) / (2 * d2 x1 y1 x2 y2))
      + g1 * g3 * ((2 * (x1 - x3) * (kx1 g1 g2 g3 x1 y1 x2 y2 x3 y3
          - kx3 g1 g2 g3 x1 y1 x2 y2 x3 y3)
        + 2 * (y1 - y3) * (ky1 g1 g2 g3 x1 y1 x2 y2 x3 y3
          - ky3 g1 g2 g3 x1 y1 x2 y2 x3 y3)) / (2 * d2 x1 y1 x3 y3))
      + g2 * g3 * ((2 * (x2 - x3) * (kx2 g1 g2 g3 x1 y1 x2 y2 x3 y3
          - kx3 g1 g2 g3 x1 y1 x2 y2 x3 y3)
        + 2 * (y2 - y3) * (ky2 g1 g2 g3 x1 y1 x2 y2 x3 y3
          - ky3 g1 g2 g3 x1 y1 x2 y2 x3 y3)) / (2 * d2 x2 y2 x3 y3))
      = kx1 g1 g2 g3 x1 y1 x2 y2 x3 y3
          * (g1 * (g2 * (x1 - x2) / d2 x1 y1 x2 y2
            + g3 * (x1 - x3) / d2 x1 y1 x3 y3))
        + ky1 g1 g2 g3 x1 y1 x2 y2 x3 y3
          * (g1 * (g2 * (y1 - y2) / d2 x1 y1 x2 y2
            + g3 * (y1 - y3) / d2 x1 y1 x3 y3))
        + kx2 g1 g2 g3 x1 y1 x2 y2 x3 y3
          * (g2 * (g1 * (x2 - x1) / d2 x1 y1 x2 y2
            + g3 * (x2 - x3) / d2 x2 y2 x3 y3))
        + ky2 g1 g2 g3 x1 y1 x2 y2 x3 y3
          * (g2 * (g1 * (y2 - y1) / d2 x1 y1 x2 y2
            + g3 * (y2 - y3) / d2 x2 y2 x3 y3))
        + kx3 g1 g2 g3 x1 y1 x2 y2 x3 y3
          * (g3 * (g1 * (x3 - x1) / d2 x1 y1 x3 y3
            + g2 * (x3 - x2) / d2 x2 y2 x3 y3))
        + ky3 g1 g2 g3 x1 y1 x2 y2 x3 y3
          * (g3 * (g1 * (y3 - y1) / d2 x1 y1 x3 y3
            + g2 * (y3 - y2) / d2 x2 y2 x3 y3)) := by
    ring
  rw [e]
  -- the coefficient of `kxᵢ` is `gᵢ · (2π · kyᵢ)` and that of `kyᵢ` is `-gᵢ · (2π · kxᵢ)`
  -- definitionally, so after unfolding the six field components the bracket is
  -- `Σᵢ gᵢ (A_xᵢ A_yᵢ - A_yᵢ A_xᵢ)/(2π) = 0`, a pure rational identity.
  unfold kx1 kx2 kx3 ky1 ky2 ky3
  ring

/-! ### Derivatives of the Kirchhoff invariants along a screw solution -/

/-- Along a screw solution the Kirchhoff invariant `P = Σ gᵢ xᵢ` has vanishing
derivative: `dP/du = Σ gᵢ kxᵢ = 0` by pairwise cancellation
(`field_x_sum_zero`). -/
theorem P_deriv_zero (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (u : ℝ) :
    HasDerivAt (fun w => Pinv g1 g2 g3 (sol.x1 w) (sol.y1 w) (sol.x2 w) (sol.y2 w)
      (sol.x3 w) (sol.y3 w)) 0 u := by
  have hsum : HasDerivAt (fun w => g1 * sol.x1 w + g2 * sol.x2 w + g3 * sol.x3 w)
      (g1 * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
        + g2 * kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
        + g3 * kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) u :=
    (sol.hx1 u).const_mul g1 |>.add ((sol.hx2 u).const_mul g2) |>.add ((sol.hx3 u).const_mul g3)
  rw [field_x_sum_zero g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
    (sol.y3 u)] at hsum
  unfold Pinv
  exact hsum

/-- Along a screw solution the Kirchhoff invariant `Q = Σ gᵢ yᵢ` has vanishing
derivative: `dQ/du = Σ gᵢ kyᵢ = 0` by pairwise cancellation
(`field_y_sum_zero`). -/
theorem Q_deriv_zero (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (u : ℝ) :
    HasDerivAt (fun w => Qinv g1 g2 g3 (sol.x1 w) (sol.y1 w) (sol.x2 w) (sol.y2 w)
      (sol.x3 w) (sol.y3 w)) 0 u := by
  have hsum : HasDerivAt (fun w => g1 * sol.y1 w + g2 * sol.y2 w + g3 * sol.y3 w)
      (g1 * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
        + g2 * ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
        + g3 * ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) u :=
    (sol.hy1 u).const_mul g1 |>.add ((sol.hy2 u).const_mul g2) |>.add ((sol.hy3 u).const_mul g3)
  rw [field_y_sum_zero g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
    (sol.y3 u)] at hsum
  unfold Qinv
  exact hsum

/-- Along a screw solution the Kirchhoff invariant `I = Σ gᵢ (xᵢ² + yᵢ²)` has
vanishing derivative: `dI/du = 2 Σᵢ gᵢ (xᵢ kxᵢ + yᵢ kyᵢ)`, and the pair terms
cancel because for each pair `(i, j)` the `x`- and `y`-contributions are
`(xᵢyⱼ - xⱼyᵢ)` and its negative. -/
theorem I_deriv_zero (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (u : ℝ) :
    HasDerivAt (fun w => Iinv g1 g2 g3 (sol.x1 w) (sol.y1 w) (sol.x2 w) (sol.y2 w)
      (sol.x3 w) (sol.y3 w)) 0 u := by
  have hsum : HasDerivAt
      (fun w => g1 * (sol.x1 w ^ 2 + sol.y1 w ^ 2) + g2 * (sol.x2 w ^ 2 + sol.y2 w ^ 2)
        + g3 * (sol.x3 w ^ 2 + sol.y3 w ^ 2))
      (g1 * (2 * sol.x1 u * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u)
        + 2 * sol.y1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u))
        + g2 * (2 * sol.x2 u * kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u)
        + 2 * sol.y2 u * ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u))
        + g3 * (2 * sol.x3 u * kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u)
        + 2 * sol.y3 u * ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u))) u := by
    have hfun : (fun w => g1 * (sol.x1 w ^ 2 + sol.y1 w ^ 2)
          + g2 * (sol.x2 w ^ 2 + sol.y2 w ^ 2) + g3 * (sol.x3 w ^ 2 + sol.y3 w ^ 2))
        = fun w => g1 * (sol.x1 w * sol.x1 w + sol.y1 w * sol.y1 w)
          + g2 * (sol.x2 w * sol.x2 w + sol.y2 w * sol.y2 w)
          + g3 * (sol.x3 w * sol.x3 w + sol.y3 w * sol.y3 w) := by
      funext w; ring
    rw [hfun]
    have h := ((sol.hx1 u).mul (sol.hx1 u)).add ((sol.hy1 u).mul (sol.hy1 u)) |>.const_mul g1
      |>.add ((((sol.hx2 u).mul (sol.hx2 u)).add ((sol.hy2 u).mul (sol.hy2 u))).const_mul g2)
      |>.add ((((sol.hx3 u).mul (sol.hx3 u)).add ((sol.hy3 u).mul (sol.hy3 u))).const_mul g3)
    rw [show (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
          * sol.x1 u + sol.x1 u
        * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
        + (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
          * sol.y1 u + sol.y1 u
        * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        = 2 * sol.x1 u * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u)
        + 2 * sol.y1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u) from by ring,
      show (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
          * sol.x2 u + sol.x2 u
        * kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
        + (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
          * sol.y2 u + sol.y2 u
        * ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        = 2 * sol.x2 u * kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u)
        + 2 * sol.y2 u * ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u) from by ring,
      show (kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
          * sol.x3 u + sol.x3 u
        * kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
        + (ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
          * sol.y3 u + sol.y3 u
        * ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        = 2 * sol.x3 u * kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u)
        + 2 * sol.y3 u * ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
          (sol.y3 u) from by ring] at h
    exact h
  have hzero : g1 * (2 * sol.x1 u * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
        (sol.x3 u) (sol.y3 u)
      + 2 * sol.y1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
        (sol.y3 u))
    + g2 * (2 * sol.x2 u * kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
        (sol.y3 u)
      + 2 * sol.y2 u * ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
        (sol.y3 u))
    + g3 * (2 * sol.x3 u * kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
        (sol.y3 u)
      + 2 * sol.y3 u * ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u)
        (sol.y3 u)) = 0 := by
    unfold kx1 ky1 kx2 ky2 kx3 ky3
    ring
  rw [hzero] at hsum
  unfold Iinv
  exact hsum

/-- Along a screw solution the Kirchhoff Hamiltonian `H = -(1/2π) Σ_{i<j} gᵢgⱼ log rᵢⱼ`
has vanishing derivative: `d log rᵢⱼ/du = (dᵢⱼ²)'/2dᵢⱼ²`, the squared-distance
derivatives expand through the Kirchhoff field, and `hamiltonian_bracket_zero`
cancels the bracket.  The three hypotheses say the three pairwise squared
distances are nonzero at `u` (no collisions), which the log differentiability
needs. -/
theorem H_deriv_zero (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (u : ℝ)
    (hd12 : 0 < d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u))
    (hd13 : 0 < d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u))
    (hd23 : 0 < d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    HasDerivAt (fun w => Hvortex g1 g2 g3 (sol.x1 w) (sol.y1 w) (sol.x2 w) (sol.y2 w)
      (sol.x3 w) (sol.y3 w)) 0 u := by
  -- the shape of `Hvortex` as an explicit scalar multiple of the log sum
  have hshape : (fun w => Hvortex g1 g2 g3 (sol.x1 w) (sol.y1 w) (sol.x2 w) (sol.y2 w)
      (sol.x3 w) (sol.y3 w))
      = fun w => -(1 / (2 * Real.pi)) * (g1 * g2 * Real.log (vortexDist (sol.x1 w) (sol.y1 w)
          (sol.x2 w) (sol.y2 w))
        + g1 * g3 * Real.log (vortexDist (sol.x1 w) (sol.y1 w) (sol.x3 w) (sol.y3 w))
        + g2 * g3 * Real.log (vortexDist (sol.x2 w) (sol.y2 w) (sol.x3 w) (sol.y3 w))) := by
    funext w
    unfold Hvortex
    ring
  -- squared-distance derivatives along the solution
  have hd2'12 : HasDerivAt (fun w => d2 (sol.x1 w) (sol.y1 w) (sol.x2 w) (sol.y2 w))
      (2 * ((sol.x1 u) - (sol.x2 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y2 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) u := by
    have hfun : (fun w => d2 (sol.x1 w) (sol.y1 w) (sol.x2 w) (sol.y2 w))
        = fun w => ((sol.x1 w) - (sol.x2 w))
            * ((sol.x1 w) - (sol.x2 w))
          + ((sol.y1 w) - (sol.y2 w))
            * ((sol.y1 w) - (sol.y2 w)) := by
      funext w
      unfold d2
      ring
    rw [hfun]
    have h := ((sol.hx1 u).sub (sol.hx2 u)).mul ((sol.hx1 u).sub (sol.hx2 u)) |>.add
      (((sol.hy1 u).sub (sol.hy2 u)).mul ((sol.hy1 u).sub (sol.hy2 u)))
    rw [show (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) * ((sol.x1 u) - (sol.x2 u))
        + ((sol.x1 u) - (sol.x2 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + ((ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) * ((sol.y1 u) - (sol.y2 u))
        + ((sol.y1 u) - (sol.y2 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        = 2 * ((sol.x1 u) - (sol.x2 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y2 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) from by ring] at h
    exact h
  -- distance and log derivatives for pair (1,2)
  have hvne12 : vortexDist (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) ≠ 0 :=
    ne_of_gt (Real.sqrt_pos.mpr hd12)
  have hvd12 : d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) ≠ 0 := ne_of_gt hd12
  have hv12 : HasDerivAt (fun w => vortexDist (sol.x1 w) (sol.y1 w) (sol.x2 w) (sol.y2 w))
      ((2 * ((sol.x1 u) - (sol.x2 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y2 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * Real.sqrt (d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)))) u := by
    have h := (Real.hasDerivAt_sqrt hvd12).comp u hd2'12
    rw [show (1 / (2 * Real.sqrt (d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)))) * (2 * ((sol.x1 u) - (sol.x2 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y2 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        = (2 * ((sol.x1 u) - (sol.x2 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y2 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * Real.sqrt (d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u))) from by
        ring] at h
    exact h
  have hl12 : HasDerivAt (fun w => Real.log (vortexDist (sol.x1 w) (sol.y1 w) (sol.x2 w) (sol.y2 w)))
      ((2 * ((sol.x1 u) - (sol.x2 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y2 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u))) u := by
    have h1 := hv12.log hvne12
    simp only [] at h1
    have h2 : vortexDist (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) ^ 2 = d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) := by
      unfold vortexDist; exact Real.sq_sqrt (le_of_lt hd12)
    rw [show ((2 * ((sol.x1 u) - (sol.x2 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y2 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * Real.sqrt (d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u))))
        / vortexDist (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
        = (2 * ((sol.x1 u) - (sol.x2 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y2 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * vortexDist (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) ^ 2) from by
        unfold vortexDist
        ring, h2] at h1
    exact h1
  have hd2'13 : HasDerivAt (fun w => d2 (sol.x1 w) (sol.y1 w) (sol.x3 w) (sol.y3 w))
      (2 * ((sol.x1 u) - (sol.x3 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y3 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) u := by
    have hfun : (fun w => d2 (sol.x1 w) (sol.y1 w) (sol.x3 w) (sol.y3 w))
        = fun w => ((sol.x1 w) - (sol.x3 w))
            * ((sol.x1 w) - (sol.x3 w))
          + ((sol.y1 w) - (sol.y3 w))
            * ((sol.y1 w) - (sol.y3 w)) := by
      funext w
      unfold d2
      ring
    rw [hfun]
    have h := ((sol.hx1 u).sub (sol.hx3 u)).mul ((sol.hx1 u).sub (sol.hx3 u)) |>.add
      (((sol.hy1 u).sub (sol.hy3 u)).mul ((sol.hy1 u).sub (sol.hy3 u)))
    rw [show (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) * ((sol.x1 u) - (sol.x3 u))
        + ((sol.x1 u) - (sol.x3 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + ((ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) * ((sol.y1 u) - (sol.y3 u))
        + ((sol.y1 u) - (sol.y3 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        = 2 * ((sol.x1 u) - (sol.x3 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y3 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) from by ring] at h
    exact h
  -- distance and log derivatives for pair (1,3)
  have hvne13 : vortexDist (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u) ≠ 0 :=
    ne_of_gt (Real.sqrt_pos.mpr hd13)
  have hvd13 : d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u) ≠ 0 := ne_of_gt hd13
  have hv13 : HasDerivAt (fun w => vortexDist (sol.x1 w) (sol.y1 w) (sol.x3 w) (sol.y3 w))
      ((2 * ((sol.x1 u) - (sol.x3 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y3 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * Real.sqrt (d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)))) u := by
    have h := (Real.hasDerivAt_sqrt hvd13).comp u hd2'13
    rw [show (1 / (2 * Real.sqrt (d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)))) * (2 * ((sol.x1 u) - (sol.x3 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y3 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        = (2 * ((sol.x1 u) - (sol.x3 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y3 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * Real.sqrt (d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u))) from by
        ring] at h
    exact h
  have hl13 : HasDerivAt (fun w => Real.log (vortexDist (sol.x1 w) (sol.y1 w) (sol.x3 w) (sol.y3 w)))
      ((2 * ((sol.x1 u) - (sol.x3 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y3 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u))) u := by
    have h1 := hv13.log hvne13
    simp only [] at h1
    have h2 : vortexDist (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u) ^ 2 = d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u) := by
      unfold vortexDist; exact Real.sq_sqrt (le_of_lt hd13)
    rw [show ((2 * ((sol.x1 u) - (sol.x3 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y3 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * Real.sqrt (d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u))))
        / vortexDist (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)
        = (2 * ((sol.x1 u) - (sol.x3 u)) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y1 u) - (sol.y3 u)) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * vortexDist (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u) ^ 2) from by
        unfold vortexDist
        ring, h2] at h1
    exact h1
  have hd2'23 : HasDerivAt (fun w => d2 (sol.x2 w) (sol.y2 w) (sol.x3 w) (sol.y3 w))
      (2 * ((sol.x2 u) - (sol.x3 u)) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y2 u) - (sol.y3 u)) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) u := by
    have hfun : (fun w => d2 (sol.x2 w) (sol.y2 w) (sol.x3 w) (sol.y3 w))
        = fun w => ((sol.x2 w) - (sol.x3 w))
            * ((sol.x2 w) - (sol.x3 w))
          + ((sol.y2 w) - (sol.y3 w))
            * ((sol.y2 w) - (sol.y3 w)) := by
      funext w
      unfold d2
      ring
    rw [hfun]
    have h := ((sol.hx2 u).sub (sol.hx3 u)).mul ((sol.hx2 u).sub (sol.hx3 u)) |>.add
      (((sol.hy2 u).sub (sol.hy3 u)).mul ((sol.hy2 u).sub (sol.hy3 u)))
    rw [show (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) * ((sol.x2 u) - (sol.x3 u))
        + ((sol.x2 u) - (sol.x3 u)) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + ((ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) * ((sol.y2 u) - (sol.y3 u))
        + ((sol.y2 u) - (sol.y3 u)) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        = 2 * ((sol.x2 u) - (sol.x3 u)) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y2 u) - (sol.y3 u)) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) from by ring] at h
    exact h
  -- distance and log derivatives for pair (2,3)
  have hvne23 : vortexDist (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) ≠ 0 :=
    ne_of_gt (Real.sqrt_pos.mpr hd23)
  have hvd23 : d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) ≠ 0 := ne_of_gt hd23
  have hv23 : HasDerivAt (fun w => vortexDist (sol.x2 w) (sol.y2 w) (sol.x3 w) (sol.y3 w))
      ((2 * ((sol.x2 u) - (sol.x3 u)) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y2 u) - (sol.y3 u)) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * Real.sqrt (d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))) u := by
    have h := (Real.hasDerivAt_sqrt hvd23).comp u hd2'23
    rw [show (1 / (2 * Real.sqrt (d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))) * (2 * ((sol.x2 u) - (sol.x3 u)) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y2 u) - (sol.y3 u)) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        = (2 * ((sol.x2 u) - (sol.x3 u)) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y2 u) - (sol.y3 u)) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * Real.sqrt (d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) from by
        ring] at h
    exact h
  have hl23 : HasDerivAt (fun w => Real.log (vortexDist (sol.x2 w) (sol.y2 w) (sol.x3 w) (sol.y3 w)))
      ((2 * ((sol.x2 u) - (sol.x3 u)) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y2 u) - (sol.y3 u)) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) u := by
    have h1 := hv23.log hvne23
    simp only [] at h1
    have h2 : vortexDist (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) ^ 2 = d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) := by
      unfold vortexDist; exact Real.sq_sqrt (le_of_lt hd23)
    rw [show ((2 * ((sol.x2 u) - (sol.x3 u)) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y2 u) - (sol.y3 u)) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * Real.sqrt (d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))))
        / vortexDist (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
        = (2 * ((sol.x2 u) - (sol.x3 u)) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * ((sol.y2 u) - (sol.y3 u)) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))) / (2 * vortexDist (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) ^ 2) from by
        unfold vortexDist
        ring, h2] at h1
    exact h1
  -- assemble: the log-sum derivative is the Hamiltonian bracket, which vanishes
  have hsum : HasDerivAt (fun w => g1 * g2 * Real.log (vortexDist (sol.x1 w) (sol.y1 w)
        (sol.x2 w) (sol.y2 w))
      + g1 * g3 * Real.log (vortexDist (sol.x1 w) (sol.y1 w) (sol.x3 w) (sol.y3 w))
      + g2 * g3 * Real.log (vortexDist (sol.x2 w) (sol.y2 w) (sol.x3 w) (sol.y3 w)))
      (g1 * g2 * ((2 * (sol.x1 u - sol.x2 u) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u)
            (sol.y2 u) (sol.x3 u) (sol.y3 u)
          - kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * (sol.y1 u - sol.y2 u) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
            (sol.x3 u) (sol.y3 u)
          - ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        / (2 * d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)))
        + g1 * g3 * ((2 * (sol.x1 u - sol.x3 u) * (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u)
            (sol.y2 u) (sol.x3 u) (sol.y3 u)
          - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * (sol.y1 u - sol.y3 u) * (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
            (sol.x3 u) (sol.y3 u)
          - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        / (2 * d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)))
        + g2 * g3 * ((2 * (sol.x2 u - sol.x3 u) * (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u)
            (sol.y2 u) (sol.x3 u) (sol.y3 u)
          - kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        + 2 * (sol.y2 u - sol.y3 u) * (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
            (sol.x3 u) (sol.y3 u)
          - ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))
        / (2 * d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)))) u :=
    (hl12.const_mul (g1 * g2)).add (hl13.const_mul (g1 * g3)) |>.add (hl23.const_mul (g2 * g3))
  rw [hshape]
  have hc := hsum.const_mul (-(1 / (2 * Real.pi)))
  rw [hamiltonian_bracket_zero g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
    (sol.x3 u) (sol.y3 u), mul_zero] at hc
  exact hc
/-! ### Continuity of the axial speed on an annulus interval -/

/-! ### Continuity of the axial speed on an annulus interval -/
/-- On an annulus interval `[0, T]` all three axial speeds `ż₁, ż₂, ż₃` are continuous:
each is `p · Θ̇ₖ`, where the Kirchhoff field is a quotient of the (continuous) solution
curves whose squared-distance denominators stay `≥ dmin > 0` on the interval and whose
radius denominators stay `≥ ρmin² > 0`.  The annulus hypothesis constrains all three
vortices at once (this is the regularity input for `axial_confinement_1 … 3`). -/
theorem continuousOn_zderiv (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (T ρmin dmin : ℝ)
    (hρminpos : 0 < ρmin) (hdminpos : 0 < dmin)
    (hannulus : ∀ u ∈ Set.uIcc 0 T, ρmin ^ 2 ≤ sol.x1 u ^ 2 + sol.y1 u ^ 2
      ∧ ρmin ^ 2 ≤ sol.x2 u ^ 2 + sol.y2 u ^ 2 ∧ ρmin ^ 2 ≤ sol.x3 u ^ 2 + sol.y3 u ^ 2
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)
      ∧ dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    ContinuousOn (fun x => deriv sol.z1 x) (Set.uIcc 0 T)
      ∧ ContinuousOn (fun x => deriv sol.z2 x) (Set.uIcc 0 T)
      ∧ ContinuousOn (fun x => deriv sol.z3 x) (Set.uIcc 0 T) := by
  have hx1 := HasDerivAt.continuousOn (fun x (_ : x ∈ Set.uIcc 0 T) => sol.hx1 x)
  have hy1 := HasDerivAt.continuousOn (fun x (_ : x ∈ Set.uIcc 0 T) => sol.hy1 x)
  have hx2 := HasDerivAt.continuousOn (fun x (_ : x ∈ Set.uIcc 0 T) => sol.hx2 x)
  have hy2 := HasDerivAt.continuousOn (fun x (_ : x ∈ Set.uIcc 0 T) => sol.hy2 x)
  have hx3 := HasDerivAt.continuousOn (fun x (_ : x ∈ Set.uIcc 0 T) => sol.hx3 x)
  have hy3 := HasDerivAt.continuousOn (fun x (_ : x ∈ Set.uIcc 0 T) => sol.hy3 x)
  have hd12c : ContinuousOn (fun x => d2 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x)) (Set.uIcc 0 T) := ((hx1.sub hx2).pow 2).add ((hy1.sub hy2).pow 2)
  have hd13c : ContinuousOn (fun x => d2 (sol.x1 x) (sol.y1 x) (sol.x3 x) (sol.y3 x)) (Set.uIcc 0 T) := ((hx1.sub hx3).pow 2).add ((hy1.sub hy3).pow 2)
  have hd23c : ContinuousOn (fun x => d2 (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) (Set.uIcc 0 T) := ((hx2.sub hx3).pow 2).add ((hy2.sub hy3).pow 2)
  have hD : ∀ x ∈ Set.uIcc 0 T, d2 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) ≠ 0
      ∧ d2 (sol.x1 x) (sol.y1 x) (sol.x3 x) (sol.y3 x) ≠ 0
      ∧ d2 (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x) ≠ 0 := by
    intro x hx
    obtain ⟨_, _, _, hd12, hd13, hd23⟩ := hannulus x hx
    exact ⟨ne_of_gt (lt_of_lt_of_le hdminpos hd12), ne_of_gt (lt_of_lt_of_le hdminpos hd13), ne_of_gt (lt_of_lt_of_le hdminpos hd23)⟩
  have hR : ∀ x ∈ Set.uIcc 0 T, sol.x1 x ^ 2 + sol.y1 x ^ 2 ≠ 0
      ∧ sol.x2 x ^ 2 + sol.y2 x ^ 2 ≠ 0 ∧ sol.x3 x ^ 2 + sol.y3 x ^ 2 ≠ 0 := by
    intro x hx
    obtain ⟨hr1, hr2, hr3, _, _, _⟩ := hannulus x hx
    exact ⟨ne_of_gt (lt_of_lt_of_le (pow_pos hρminpos 2) hr1), ne_of_gt (lt_of_lt_of_le (pow_pos hρminpos 2) hr2), ne_of_gt (lt_of_lt_of_le (pow_pos hρminpos 2) hr3)⟩
  have h2pi : ContinuousOn (fun _ : ℝ => (2:ℝ) * Real.pi) (Set.uIcc 0 T)
      ∧ ∀ x ∈ Set.uIcc 0 T, (2:ℝ) * Real.pi ≠ 0 :=
    ⟨continuousOn_const, fun x _ => ne_of_gt Real.two_pi_pos⟩
  have hkx1 : ContinuousOn (fun x => kx1 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) (Set.uIcc 0 T) := by
    unfold kx1
    refine ContinuousOn.neg ?_
    exact ((((continuousOn_const).mul (hy1.sub hy2)).div hd12c (fun x hx => (hD x hx).1)).add (((continuousOn_const).mul (hy1.sub hy3)).div hd13c (fun x hx => (hD x hx).2.1))).div h2pi.1 h2pi.2
  have hky1 : ContinuousOn (fun x => ky1 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) (Set.uIcc 0 T) := by
    unfold ky1
    exact ((((continuousOn_const).mul (hx1.sub hx2)).div hd12c (fun x hx => (hD x hx).1)).add (((continuousOn_const).mul (hx1.sub hx3)).div hd13c (fun x hx => (hD x hx).2.1))).div h2pi.1 h2pi.2
  have hkx2 : ContinuousOn (fun x => kx2 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) (Set.uIcc 0 T) := by
    unfold kx2
    refine ContinuousOn.neg ?_
    exact ((((continuousOn_const).mul (hy2.sub hy1)).div hd12c (fun x hx => (hD x hx).1)).add (((continuousOn_const).mul (hy2.sub hy3)).div hd23c (fun x hx => (hD x hx).2.2))).div h2pi.1 h2pi.2
  have hky2 : ContinuousOn (fun x => ky2 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) (Set.uIcc 0 T) := by
    unfold ky2
    exact ((((continuousOn_const).mul (hx2.sub hx1)).div hd12c (fun x hx => (hD x hx).1)).add (((continuousOn_const).mul (hx2.sub hx3)).div hd23c (fun x hx => (hD x hx).2.2))).div h2pi.1 h2pi.2
  have hkx3 : ContinuousOn (fun x => kx3 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) (Set.uIcc 0 T) := by
    unfold kx3
    refine ContinuousOn.neg ?_
    exact ((((continuousOn_const).mul (hy3.sub hy1)).div hd13c (fun x hx => (hD x hx).2.1)).add (((continuousOn_const).mul (hy3.sub hy2)).div hd23c (fun x hx => (hD x hx).2.2))).div h2pi.1 h2pi.2
  have hky3 : ContinuousOn (fun x => ky3 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) (Set.uIcc 0 T) := by
    unfold ky3
    exact ((((continuousOn_const).mul (hx3.sub hx1)).div hd13c (fun x hx => (hD x hx).2.1)).add (((continuousOn_const).mul (hx3.sub hx2)).div hd23c (fun x hx => (hD x hx).2.2))).div h2pi.1 h2pi.2
  have hfun1 : (fun x => deriv sol.z1 x) = fun x => p * ((sol.x1 x * ky1 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x) - sol.y1 x * kx1 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) / (sol.x1 x ^ 2 + sol.y1 x ^ 2)) := by
    funext x; rw [(sol.hz1 x).deriv]; simp only [angularVel, r2]
  have hfun2 : (fun x => deriv sol.z2 x) = fun x => p * ((sol.x2 x * ky2 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x) - sol.y2 x * kx2 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) / (sol.x2 x ^ 2 + sol.y2 x ^ 2)) := by
    funext x; rw [(sol.hz2 x).deriv]; simp only [angularVel, r2]
  have hfun3 : (fun x => deriv sol.z3 x) = fun x => p * ((sol.x3 x * ky3 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x) - sol.y3 x * kx3 g1 g2 g3 (sol.x1 x) (sol.y1 x) (sol.x2 x) (sol.y2 x) (sol.x3 x) (sol.y3 x)) / (sol.x3 x ^ 2 + sol.y3 x ^ 2)) := by
    funext x; rw [(sol.hz3 x).deriv]; simp only [angularVel, r2]
  rw [hfun1, hfun2, hfun3]
  exact ⟨(continuousOn_const).mul (((hx1.mul hky1).sub (hy1.mul hkx1)).div ((hx1.pow 2).add (hy1.pow 2)) (fun x hx => (hR x hx).1)),
    (continuousOn_const).mul (((hx2.mul hky2).sub (hy2.mul hkx2)).div ((hx2.pow 2).add (hy2.pow 2)) (fun x hx => (hR x hx).2.1)),
    (continuousOn_const).mul (((hx3.mul hky3).sub (hy3.mul hkx3)).div ((hx3.pow 2).add (hy3.pow 2)) (fun x hx => (hR x hx).2.2))⟩
/-! ### The screw invariant: the gauge locks the axis to the phase -/
/-- The transport lemma: along a screw solution the quantity `z₁ - p · arctan (y₁/x₁)`
has vanishing derivative.  Indeed `d/du arctan (y₁/x₁) = (x₁ ẏ₁ - y₁ ẋ₁)/(x₁² + y₁²)`
(the polar-angle rate `Θ̇₁`), which is exactly `angularVel (x₁ u) (y₁ u) ẋ₁ ẏ₁` with the
field values as velocities — the Chaplygin gauge `ż₁ = p · Θ̇₁`.  The hypothesis
`hchart` keeps the polar chart defined (`x₁ ≠ 0` everywhere). -/
theorem screw_invariant_deriv1 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (u : ℝ)
    (hchart : ∀ v : ℝ, sol.x1 v ≠ 0) :
    HasDerivAt (fun w => sol.z1 w - p * Real.arctan (sol.y1 w / sol.x1 w)) 0 u := by
  have hne : sol.x1 u ≠ 0 := hchart u
  have hx2ne : sol.x1 u ^ 2 ≠ 0 := pow_ne_zero 2 hne
  have hq : HasDerivAt (fun w => sol.y1 w / sol.x1 w)
      ((sol.x1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
        - sol.y1 u * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
        / sol.x1 u ^ 2) u := by
    have h := HasDerivAt.div (sol.hy1 u) (sol.hx1 u) hne
    rw [show ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) * sol.x1 u = sol.x1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) from by ring] at h
    exact h
  have harctan : HasDerivAt (fun w => p * Real.arctan (sol.y1 w / sol.x1 w))
      (p * ((1 / (1 + (sol.y1 u / sol.x1 u) ^ 2))
        * ((sol.x1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)
          - sol.y1 u * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))
          / sol.x1 u ^ 2))) u :=
    HasDerivAt.const_mul p ((Real.hasDerivAt_arctan (sol.y1 u / sol.x1 u)).comp u hq)
  have hz2 : HasDerivAt sol.z1 (p * ((sol.x1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - sol.y1 u * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) / (sol.x1 u ^ 2 + sol.y1 u ^ 2))) u := by
    have h := sol.hz1 u
    rw [show p * angularVel (sol.x1 u) (sol.y1 u) (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) = p * ((sol.x1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - sol.y1 u * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) / (sol.x1 u ^ 2 + sol.y1 u ^ 2)) from by simp only [angularVel, r2]] at h
    exact h
  have hzero : p * ((sol.x1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - sol.y1 u * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) / (sol.x1 u ^ 2 + sol.y1 u ^ 2)) - p * ((1 / (1 + (sol.y1 u / sol.x1 u) ^ 2)) * ((sol.x1 u * ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) - sol.y1 u * kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) / sol.x1 u ^ 2)) = 0 := by
    field_simp
    ring
  have hfinal := HasDerivAt.sub hz2 harctan
  rw [hzero] at hfinal
  exact hfinal
/-- The screw invariant is constant: `z₁(s) - p · arctan (y₁(s)/x₁(s))` agrees with its
value at `t`.  This is the ★ Chaplygin-gauge transport statement: the axis is locked to
the rotation phase (the helical pitch of the screw). -/
theorem screw_invariant_const1 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ)
    (hchart : ∀ u : ℝ, sol.x1 u ≠ 0) :
    sol.z1 s - p * Real.arctan (sol.y1 s / sol.x1 s)
      = sol.z1 t - p * Real.arctan (sol.y1 t / sol.x1 t) :=
  const_of_hasDerivAt_zero _ s t
    (fun u => screw_invariant_deriv1 p g1 g2 g3 sol u hchart)
/-! ### Conservation of the Kirchhoff invariants -/
/-- `P = Σ gᵢ xᵢ` is conserved along every screw solution: its derivative vanishes
identically (`P_deriv_zero`), so the endpoint values agree (`const_of_hasDerivAt_zero`). -/
theorem P_screw_conserved (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ) :
    Pinv g1 g2 g3 (sol.x1 s) (sol.y1 s) (sol.x2 s) (sol.y2 s) (sol.x3 s) (sol.y3 s)
      = Pinv g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) :=
  const_of_hasDerivAt_zero _ s t (P_deriv_zero p g1 g2 g3 sol)
/-- `Q = Σ gᵢ yᵢ` is conserved along every screw solution (derivative vanishes by
`Q_deriv_zero`). -/
theorem Q_screw_conserved (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ) :
    Qinv g1 g2 g3 (sol.x1 s) (sol.y1 s) (sol.x2 s) (sol.y2 s) (sol.x3 s) (sol.y3 s)
      = Qinv g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) :=
  const_of_hasDerivAt_zero _ s t (Q_deriv_zero p g1 g2 g3 sol)
/-- `I = Σ gᵢ (xᵢ² + yᵢ²)` is conserved along every screw solution (derivative vanishes
by `I_deriv_zero`, the pairwise cancellation of the angular-momentum flux). -/
theorem I_screw_conserved (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ) :
    Iinv g1 g2 g3 (sol.x1 s) (sol.y1 s) (sol.x2 s) (sol.y2 s) (sol.x3 s) (sol.y3 s)
      = Iinv g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) :=
  const_of_hasDerivAt_zero _ s t (I_deriv_zero p g1 g2 g3 sol)
/-- The Kirchhoff Hamiltonian `H = -(1/2π) Σ_{i<j} gᵢgⱼ log rᵢⱼ` is conserved along every
screw solution.  **Honest boundary:** the three hypotheses require the pairwise squared
distances to stay strictly positive along the solution — the log derivative
`d log rᵢⱼ/du = (dᵢⱼ²)'/(2 dᵢⱼ²)` needs them; a collision makes `H` undefined, so the
hypotheses only exclude degenerate intervals (the README's unconditioned form silently
does the same). -/
theorem H_screw_conserved (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (s t : ℝ)
    (hd12 : ∀ u : ℝ, 0 < d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u))
    (hd13 : ∀ u : ℝ, 0 < d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u))
    (hd23 : ∀ u : ℝ, 0 < d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    Hvortex g1 g2 g3 (sol.x1 s) (sol.y1 s) (sol.x2 s) (sol.y2 s) (sol.x3 s) (sol.y3 s)
      = Hvortex g1 g2 g3 (sol.x1 t) (sol.y1 t) (sol.x2 t) (sol.y2 t) (sol.x3 t) (sol.y3 t) :=
  const_of_hasDerivAt_zero _ s t (fun u => H_deriv_zero p g1 g2 g3 sol u (hd12 u) (hd13 u)
    (hd23 u))
/-! ### Pointwise axial-speed bounds on the annulus -/
/-- On the annulus regime the axial speed of vortex 1 is bounded pointwise by the README
constant `|p| · (|g2| + |g3|)/(π √dmin) / ρmin`:  `|ż₁| = |p|·|Θ̇₁|` (the gauge),
`|Θ̇₁| ≤ (|kx₁| + |ky₁|)/ρ₁` (`abs_angularVel_le`), the field bounds sum to
`(|g2| + |g3|)/(π √dmin)`, and the radius dominates `ρmin` (`rad_le_rad_of_sq`). -/
theorem sz1_abs_le (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (u ρmin dmin : ℝ)
    (hρ : 0 < ρmin) (hd : 0 < dmin)
    (hr2 : ρmin ^ 2 ≤ sol.x1 u ^ 2 + sol.y1 u ^ 2)
    (hd12 : dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u))
    (hd13 : dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u))
    (hd23 : dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    |deriv sol.z1 u| ≤ |p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin := by
  have hr2pos : 0 < sol.x1 u ^ 2 + sol.y1 u ^ 2 := lt_of_lt_of_le (pow_pos hρ 2) hr2
  have hsum : |kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| + |ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| ≤ (|g2| + |g3|) / (Real.pi * Real.sqrt dmin) := by
    calc |kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| + |ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| ≤ (|g2| + |g3|) / (2 * Real.pi * Real.sqrt dmin) + (|g2| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := add_le_add (abs_field_x_le g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) dmin hd hd12 hd13) (abs_field_y_le g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) dmin hd hd12 hd13)
      _ = (|g2| + |g3|) / (Real.pi * Real.sqrt dmin) := by ring
  have hΘ := abs_angularVel_le (sol.x1 u) (sol.y1 u) (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) hr2pos
  have hRle : ρmin ≤ Real.sqrt (sol.x1 u ^ 2 + sol.y1 u ^ 2) := rad_le_rad_of_sq (sol.x1 u) (sol.y1 u) ρmin hρ hr2
  have hRpos : 0 < Real.sqrt (sol.x1 u ^ 2 + sol.y1 u ^ 2) := Real.sqrt_pos.mpr hr2pos
  have hS : 0 ≤ (|g2| + |g3|) / (Real.pi * Real.sqrt dmin) := div_nonneg (add_nonneg (abs_nonneg g2) (abs_nonneg g3)) (le_of_lt (mul_pos Real.pi_pos (Real.sqrt_pos.mpr hd)))
  rw [(sol.hz1 u).deriv, abs_mul]
  calc |p| * |angularVel (sol.x1 u) (sol.y1 u) (kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) (ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))| ≤ |p| * ((|kx1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| + |ky1 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)|) / Real.sqrt (sol.x1 u ^ 2 + sol.y1 u ^ 2)) := mul_le_mul_of_nonneg_left hΘ (abs_nonneg p)
    _ ≤ |p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin) / Real.sqrt (sol.x1 u ^ 2 + sol.y1 u ^ 2)) := by refine mul_le_mul_of_nonneg_left ?_ (abs_nonneg p); rw [div_le_div_iff hRpos hRpos]; exact mul_le_mul_of_nonneg_right hsum (le_of_lt hRpos)
    _ ≤ |p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin) / ρmin) := by refine mul_le_mul_of_nonneg_left ?_ (abs_nonneg p); rw [div_le_div_iff hRpos hρ]; exact mul_le_mul_of_nonneg_left hRle hS
    _ = |p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin := by ring
/-- The axial speed of vortex 2 is bounded pointwise on the annulus regime by
`|p| · (|g1| + |g3|)/(π √dmin) / ρmin` — the sz1_abs_le chain with the vortex-2 field
bounds `abs_field_x2_le`/`abs_field_y2_le` (partners: circulations `g1, g3` over the
pairs `(1,2)`, `(2,3)`) and the radius of vortex 2. -/
theorem sz2_abs_le (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (u ρmin dmin : ℝ)
    (hρ : 0 < ρmin) (hd : 0 < dmin)
    (hr2 : ρmin ^ 2 ≤ sol.x2 u ^ 2 + sol.y2 u ^ 2)
    (hd12 : dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u))
    (hd13 : dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u))
    (hd23 : dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    |deriv sol.z2 u| ≤ |p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin := by
  have hr2pos : 0 < sol.x2 u ^ 2 + sol.y2 u ^ 2 := lt_of_lt_of_le (pow_pos hρ 2) hr2
  have hsum : |kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| + |ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| ≤ (|g1| + |g3|) / (Real.pi * Real.sqrt dmin) := by
    calc |kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| + |ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| ≤ (|g1| + |g3|) / (2 * Real.pi * Real.sqrt dmin) + (|g1| + |g3|) / (2 * Real.pi * Real.sqrt dmin) := add_le_add (abs_field_x2_le g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) dmin hd hd12 hd23) (abs_field_y2_le g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) dmin hd hd12 hd23)
      _ = (|g1| + |g3|) / (Real.pi * Real.sqrt dmin) := by ring
  have hΘ := abs_angularVel_le (sol.x2 u) (sol.y2 u) (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) hr2pos
  have hRle : ρmin ≤ Real.sqrt (sol.x2 u ^ 2 + sol.y2 u ^ 2) := rad_le_rad_of_sq (sol.x2 u) (sol.y2 u) ρmin hρ hr2
  have hRpos : 0 < Real.sqrt (sol.x2 u ^ 2 + sol.y2 u ^ 2) := Real.sqrt_pos.mpr hr2pos
  have hS : 0 ≤ (|g1| + |g3|) / (Real.pi * Real.sqrt dmin) := div_nonneg (add_nonneg (abs_nonneg g1) (abs_nonneg g3)) (le_of_lt (mul_pos Real.pi_pos (Real.sqrt_pos.mpr hd)))
  rw [(sol.hz2 u).deriv, abs_mul]
  calc |p| * |angularVel (sol.x2 u) (sol.y2 u) (kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) (ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))| ≤ |p| * ((|kx2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| + |ky2 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)|) / Real.sqrt (sol.x2 u ^ 2 + sol.y2 u ^ 2)) := mul_le_mul_of_nonneg_left hΘ (abs_nonneg p)
    _ ≤ |p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin) / Real.sqrt (sol.x2 u ^ 2 + sol.y2 u ^ 2)) := by refine mul_le_mul_of_nonneg_left ?_ (abs_nonneg p); rw [div_le_div_iff hRpos hRpos]; exact mul_le_mul_of_nonneg_right hsum (le_of_lt hRpos)
    _ ≤ |p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin) / ρmin) := by refine mul_le_mul_of_nonneg_left ?_ (abs_nonneg p); rw [div_le_div_iff hRpos hρ]; exact mul_le_mul_of_nonneg_left hRle hS
    _ = |p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin := by ring
/-- The axial speed of vortex 3 is bounded pointwise on the annulus regime by
`|p| · (|g1| + |g2|)/(π √dmin) / ρmin` — the sz1_abs_le chain with the vortex-3 field
bounds `abs_field_x3_le`/`abs_field_y3_le` (partners: circulations `g1, g2` over the
pairs `(1,3)`, `(2,3)`) and the radius of vortex 3. -/
theorem sz3_abs_le (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (u ρmin dmin : ℝ)
    (hρ : 0 < ρmin) (hd : 0 < dmin)
    (hr2 : ρmin ^ 2 ≤ sol.x3 u ^ 2 + sol.y3 u ^ 2)
    (hd12 : dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u))
    (hd13 : dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u))
    (hd23 : dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    |deriv sol.z3 u| ≤ |p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin)) / ρmin := by
  have hr2pos : 0 < sol.x3 u ^ 2 + sol.y3 u ^ 2 := lt_of_lt_of_le (pow_pos hρ 2) hr2
  have hsum : |kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| + |ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| ≤ (|g1| + |g2|) / (Real.pi * Real.sqrt dmin) := by
    calc |kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| + |ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| ≤ (|g1| + |g2|) / (2 * Real.pi * Real.sqrt dmin) + (|g1| + |g2|) / (2 * Real.pi * Real.sqrt dmin) := add_le_add (abs_field_x3_le g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) dmin hd hd13 hd23) (abs_field_y3_le g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u) dmin hd hd13 hd23)
      _ = (|g1| + |g2|) / (Real.pi * Real.sqrt dmin) := by ring
  have hΘ := abs_angularVel_le (sol.x3 u) (sol.y3 u) (kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) (ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) hr2pos
  have hRle : ρmin ≤ Real.sqrt (sol.x3 u ^ 2 + sol.y3 u ^ 2) := rad_le_rad_of_sq (sol.x3 u) (sol.y3 u) ρmin hρ hr2
  have hRpos : 0 < Real.sqrt (sol.x3 u ^ 2 + sol.y3 u ^ 2) := Real.sqrt_pos.mpr hr2pos
  have hS : 0 ≤ (|g1| + |g2|) / (Real.pi * Real.sqrt dmin) := div_nonneg (add_nonneg (abs_nonneg g1) (abs_nonneg g2)) (le_of_lt (mul_pos Real.pi_pos (Real.sqrt_pos.mpr hd)))
  rw [(sol.hz3 u).deriv, abs_mul]
  calc |p| * |angularVel (sol.x3 u) (sol.y3 u) (kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) (ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u))| ≤ |p| * ((|kx3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)| + |ky3 g1 g2 g3 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)|) / Real.sqrt (sol.x3 u ^ 2 + sol.y3 u ^ 2)) := mul_le_mul_of_nonneg_left hΘ (abs_nonneg p)
    _ ≤ |p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin) / Real.sqrt (sol.x3 u ^ 2 + sol.y3 u ^ 2)) := by refine mul_le_mul_of_nonneg_left ?_ (abs_nonneg p); rw [div_le_div_iff hRpos hRpos]; exact mul_le_mul_of_nonneg_right hsum (le_of_lt hRpos)
    _ ≤ |p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin) / ρmin) := by refine mul_le_mul_of_nonneg_left ?_ (abs_nonneg p); rw [div_le_div_iff hRpos hρ]; exact mul_le_mul_of_nonneg_left hRle hS
    _ = |p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin)) / ρmin := by ring
/-! ### Axial confinement on non-degenerate intervals -/
/-- ★ The axis cannot run away while the plane configuration stays non-degenerate on
`[0, T]`: `|z₁(T) - z₁(0)| ≤ |p| · (|g₂|+|g₃|)/(π √dmin) / ρmin · T` on the annulus
regime.  Proof: fundamental theorem of calculus along the solution, the bound
`abs_integral_le_integral_abs`, `integral_mono_on` with the pointwise speed bound
`sz1_abs_le`, and `integral_const`.  The annulus hypothesis constrains all three
vortices because `continuousOn_zderiv` needs all three radii. -/
theorem axial_confinement_1 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (T ρmin dmin : ℝ)
    (hT : 0 ≤ T) (hρminpos : 0 < ρmin) (hdminpos : 0 < dmin)
    (hannulus : ∀ u ∈ Set.uIcc 0 T, ρmin ^ 2 ≤ sol.x1 u ^ 2 + sol.y1 u ^ 2
      ∧ ρmin ^ 2 ≤ sol.x2 u ^ 2 + sol.y2 u ^ 2 ∧ ρmin ^ 2 ≤ sol.x3 u ^ 2 + sol.y3 u ^ 2
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)
      ∧ dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    |sol.z1 T - sol.z1 0|
      ≤ (|p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin) * T := by
  have hcont := continuousOn_zderiv p g1 g2 g3 sol T ρmin dmin hρminpos hdminpos hannulus
  set C : ℝ := |p| * ((|g2| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin with hCdef
  have hint := intervalIntegral.integral_eq_sub_of_hasDerivAt (f := sol.z1) (f' := fun x => deriv sol.z1 x) (a := 0) (b := T) (fun x (_ : x ∈ Set.uIcc 0 T) => by show HasDerivAt sol.z1 (deriv sol.z1 x) x; rw [(sol.hz1 x).deriv]; exact sol.hz1 x) (ContinuousOn.intervalIntegrable hcont.1)
  have hbound : ∀ x ∈ Set.Icc 0 T, |deriv sol.z1 x| ≤ C := by
    intro x hx
    obtain ⟨r1, _, _, d12, d13, d23⟩ := hannulus x (Set.mem_uIcc.mpr (Or.inl ⟨(Set.mem_Icc.mp hx).1, (Set.mem_Icc.mp hx).2⟩))
    rw [hCdef]
    exact sz1_abs_le p g1 g2 g3 sol x ρmin dmin hρminpos hdminpos r1 d12 d13 d23
  have hint2 : |sol.z1 T - sol.z1 0| ≤ ∫ x in (0)..T, |deriv sol.z1 x| := by
    rw [← hint]; exact intervalIntegral.abs_integral_le_integral_abs hT
  have hint3 : ∫ x in (0)..T, |deriv sol.z1 x| ≤ ∫ x in (0)..T, C :=
    intervalIntegral.integral_mono_on hT (ContinuousOn.intervalIntegrable hcont.1.abs) intervalIntegrable_const hbound
  calc |sol.z1 T - sol.z1 0| ≤ ∫ x in (0)..T, |deriv sol.z1 x| := hint2
    _ ≤ ∫ x in (0)..T, C := hint3
    _ = C * T := by rw [intervalIntegral.integral_const, smul_eq_mul]; ring
/-- The axial confinement of vortex 2: `|z₂(T) - z₂(0)| ≤ |p|·(|g₁|+|g₃|)/(π √dmin) / ρmin · T`
on the annulus regime — the axial_confinement_1 route with the vortex-2 speed bound
`sz2_abs_le` and the second component of the continuity conjunction. -/
theorem axial_confinement_2 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (T ρmin dmin : ℝ)
    (hT : 0 ≤ T) (hρminpos : 0 < ρmin) (hdminpos : 0 < dmin)
    (hannulus : ∀ u ∈ Set.uIcc 0 T, ρmin ^ 2 ≤ sol.x1 u ^ 2 + sol.y1 u ^ 2
      ∧ ρmin ^ 2 ≤ sol.x2 u ^ 2 + sol.y2 u ^ 2 ∧ ρmin ^ 2 ≤ sol.x3 u ^ 2 + sol.y3 u ^ 2
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)
      ∧ dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    |sol.z2 T - sol.z2 0|
      ≤ (|p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin) * T := by
  have hcont := continuousOn_zderiv p g1 g2 g3 sol T ρmin dmin hρminpos hdminpos hannulus
  set C : ℝ := |p| * ((|g1| + |g3|) / (Real.pi * Real.sqrt dmin)) / ρmin with hCdef
  have hint := intervalIntegral.integral_eq_sub_of_hasDerivAt (f := sol.z2) (f' := fun x => deriv sol.z2 x) (a := 0) (b := T) (fun x (_ : x ∈ Set.uIcc 0 T) => by show HasDerivAt sol.z2 (deriv sol.z2 x) x; rw [(sol.hz2 x).deriv]; exact sol.hz2 x) (ContinuousOn.intervalIntegrable hcont.2.1)
  have hbound : ∀ x ∈ Set.Icc 0 T, |deriv sol.z2 x| ≤ C := by
    intro x hx
    obtain ⟨_, r2', _, d12, d13, d23⟩ := hannulus x (Set.mem_uIcc.mpr (Or.inl ⟨(Set.mem_Icc.mp hx).1, (Set.mem_Icc.mp hx).2⟩))
    rw [hCdef]
    exact sz2_abs_le p g1 g2 g3 sol x ρmin dmin hρminpos hdminpos r2' d12 d13 d23
  have hint2 : |sol.z2 T - sol.z2 0| ≤ ∫ x in (0)..T, |deriv sol.z2 x| := by
    rw [← hint]; exact intervalIntegral.abs_integral_le_integral_abs hT
  have hint3 : ∫ x in (0)..T, |deriv sol.z2 x| ≤ ∫ x in (0)..T, C :=
    intervalIntegral.integral_mono_on hT (ContinuousOn.intervalIntegrable hcont.2.1.abs) intervalIntegrable_const hbound
  calc |sol.z2 T - sol.z2 0| ≤ ∫ x in (0)..T, |deriv sol.z2 x| := hint2
    _ ≤ ∫ x in (0)..T, C := hint3
    _ = C * T := by rw [intervalIntegral.integral_const, smul_eq_mul]; ring
/-- The axial confinement of vortex 3: `|z₃(T) - z₃(0)| ≤ |p|·(|g₁|+|g₂|)/(π √dmin) / ρmin · T`
on the annulus regime — the axial_confinement_1 route with the vortex-3 speed bound
`sz3_abs_le` and the third component of the continuity conjunction. -/
theorem axial_confinement_3 (p g1 g2 g3 : ℝ) (sol : ScrewSol p g1 g2 g3) (T ρmin dmin : ℝ)
    (hT : 0 ≤ T) (hρminpos : 0 < ρmin) (hdminpos : 0 < dmin)
    (hannulus : ∀ u ∈ Set.uIcc 0 T, ρmin ^ 2 ≤ sol.x1 u ^ 2 + sol.y1 u ^ 2
      ∧ ρmin ^ 2 ≤ sol.x2 u ^ 2 + sol.y2 u ^ 2 ∧ ρmin ^ 2 ≤ sol.x3 u ^ 2 + sol.y3 u ^ 2
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x2 u) (sol.y2 u)
      ∧ dmin ≤ d2 (sol.x1 u) (sol.y1 u) (sol.x3 u) (sol.y3 u)
      ∧ dmin ≤ d2 (sol.x2 u) (sol.y2 u) (sol.x3 u) (sol.y3 u)) :
    |sol.z3 T - sol.z3 0|
      ≤ (|p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin)) / ρmin) * T := by
  have hcont := continuousOn_zderiv p g1 g2 g3 sol T ρmin dmin hρminpos hdminpos hannulus
  set C : ℝ := |p| * ((|g1| + |g2|) / (Real.pi * Real.sqrt dmin)) / ρmin with hCdef
  have hint := intervalIntegral.integral_eq_sub_of_hasDerivAt (f := sol.z3) (f' := fun x => deriv sol.z3 x) (a := 0) (b := T) (fun x (_ : x ∈ Set.uIcc 0 T) => by show HasDerivAt sol.z3 (deriv sol.z3 x) x; rw [(sol.hz3 x).deriv]; exact sol.hz3 x) (ContinuousOn.intervalIntegrable hcont.2.2)
  have hbound : ∀ x ∈ Set.Icc 0 T, |deriv sol.z3 x| ≤ C := by
    intro x hx
    obtain ⟨_, _, r3', d12, d13, d23⟩ := hannulus x (Set.mem_uIcc.mpr (Or.inl ⟨(Set.mem_Icc.mp hx).1, (Set.mem_Icc.mp hx).2⟩))
    rw [hCdef]
    exact sz3_abs_le p g1 g2 g3 sol x ρmin dmin hρminpos hdminpos r3' d12 d13 d23
  have hint2 : |sol.z3 T - sol.z3 0| ≤ ∫ x in (0)..T, |deriv sol.z3 x| := by
    rw [← hint]; exact intervalIntegral.abs_integral_le_integral_abs hT
  have hint3 : ∫ x in (0)..T, |deriv sol.z3 x| ≤ ∫ x in (0)..T, C :=
    intervalIntegral.integral_mono_on hT (ContinuousOn.intervalIntegrable hcont.2.2.abs) intervalIntegrable_const hbound
  calc |sol.z3 T - sol.z3 0| ≤ ∫ x in (0)..T, |deriv sol.z3 x| := hint2
    _ ≤ ∫ x in (0)..T, C := hint3
    _ = C * T := by rw [intervalIntegral.integral_const, smul_eq_mul]; ring
