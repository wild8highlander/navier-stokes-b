/-
Copyright (c) 2025 the nsb-lab-research project. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: nsb-lab-research reconstruction team
-/
import Foundation
import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Matrix.Notation
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.DotProduct
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic

/-!
# Basic — the rotation algebra of the b-correction (S1)

The b-correction rotates vorticity by the angle `θ_b` with `sin θ_b = b`.  This module
first pins the constant numerically (`0.062 < b < 0.063`) and then builds the rotation
algebra around the axis `e_z`: the Rodrigues matrix `R_b` is orthogonal, has determinant
exactly 1, and preserves norms — the facts that make the braking protocol divergence-free.

## Main definitions

* `θ_b` — the braking angle `Real.arcsin (Nsb.bCorrection)`, so `sin θ_b = b`;
* `eZ` — the unit rotation axis `e_z = (0, 0, 1)`;
* `crossMatrix n` — the skew cross-product matrix `[n]_×`, the generator of
  rotations about the axis `n`;
* `outer3 n` — the outer product `n ⊗ n`, entrywise `n i * n j`;
* `rodrigues n θ` — the Rodrigues rotation matrix
  `cos θ · I + (1 − cos θ) · n nᵀ + sin θ · [n]_×`;
* `R_b` — the braking rotation `rodrigues eZ θ_b` itself;
* `sqNorm u` — the squared Euclidean norm `u ⬝ᵥ u` of a 3-vector.

## Main results

* `b_gt_062`, `b_lt_063` — the constant is pinned away from 0 and away from 1;
* `sin_θ_b_eq_b` — the defining property `sin θ_b = b`;
* `rodrigues_eZ_entries` — the braking rotation family unfolded into explicit entries
  (the planar rotation `[[cos θ, -sin θ], [sin θ, cos θ]]` with fixed third coordinate);
* `rodrigues_orthogonal` — the `e_z`-Rodrigues matrix is orthogonal, `Rᵀ R = 1`:
  a 3×3 entry chase that reduces to `sin² + cos² = 1`;
* `R_b_det_one` — `det R_b = 1` exactly, via `rodrigues_eZ_det`;
* `R_b_preserves_norm` — `sqNorm (R_b *ᵥ u) = sqNorm u` for every `u`, so the braking
  step is an isometry and the energy bookkeeping stays exact.

## Honest boundary

Orthogonality and the determinant are proved for the braking axis `e_z` only; the
general-axis cross-matrix identities of the research write-up (`crossMatrix_pow_four`,
`rodrigues_det_sq`) are not needed by the modules that consume `R_b`.
-/

noncomputable section

open Matrix

namespace Section1

/-- The braking angle `θ_b`: `arcsin` of the b-correction, so that `sin θ_b = b`
(`sin_θ_b_eq_b`). -/
def θ_b : ℝ := Real.arcsin Nsb.bCorrection

/-- The rotation axis `e_z = (0, 0, 1)` as a vector over `Fin 3`. -/
def eZ : Fin 3 → ℝ := fun i => if i = 2 then 1 else 0

/-- The cross-product matrix `[n]_×`, the skew-symmetric generator of rotations about
the axis `n` (it acts as `u ↦ n × u`). -/
def crossMatrix (n : Fin 3 → ℝ) : Matrix (Fin 3) (Fin 3) ℝ :=
  !![0, -n 2, n 1; n 2, 0, -n 0; -n 1, n 0, 0]

/-- The outer product `n ⊗ n`, entrywise `n i * n j`. -/
def outer3 (n : Fin 3 → ℝ) : Matrix (Fin 3) (Fin 3) ℝ := Matrix.of fun i j => n i * n j

/-- The Rodrigues rotation about the axis `n` through the angle `θ`:
`cos θ · I + (1 − cos θ) · n nᵀ + sin θ · [n]_×`. -/
def rodrigues (n : Fin 3 → ℝ) (θ : ℝ) : Matrix (Fin 3) (Fin 3) ℝ :=
  Real.cos θ • (1 : Matrix (Fin 3) (Fin 3) ℝ) + (1 - Real.cos θ) • outer3 n +
    Real.sin θ • crossMatrix n

/-- The braking rotation `R_b`: the Rodrigues matrix about `e_z` through `θ_b`. -/
def R_b : Matrix (Fin 3) (Fin 3) ℝ := rodrigues eZ θ_b

/-- Squared Euclidean norm of a 3-vector: `sqNorm u = u ⬝ᵥ u`. -/
def sqNorm (u : Fin 3 → ℝ) : ℝ := dotProduct u u

/-! ### The constant, pinned numerically -/

/-- The b-correction is pinned away from 0: `0.062 < b`.  The route is
`4π + 2√3 < 4·3.1416 + 2·1.7321 = 16.0306 < 1/0.062 ≈ 16.129`, from the Mathlib
rational bound `Real.pi_lt_d4` and `√3 ≤ 1.7321` (squaring: `1.7321² > 3`). -/
theorem b_gt_062 : (0.062 : ℝ) < Nsb.bCorrection := by
  have hsqrt : Real.sqrt 3 ≤ 1.7321 := by
    have h := Real.sqrt_le_sqrt (show (3 : ℝ) ≤ (1.7321 : ℝ) ^ 2 by norm_num)
    rwa [Real.sqrt_sq (show (0 : ℝ) ≤ 1.7321 by norm_num)] at h
  have hkey : (0.062 : ℝ) * (4 * Real.pi + 2 * Real.sqrt 3) < 1 := by
    have htarget : (0.062 : ℝ) * (4 * 3.1416 + 2 * 1.7321) < 1 := by norm_num
    linarith [Real.pi_lt_d4]
  have hpos : 0 < 4 * Real.pi + 2 * Real.sqrt 3 := by
    linarith [Real.pi_gt_three, Real.sqrt_nonneg 3]
  show (0.062 : ℝ) < 1 / (4 * Real.pi + 2 * Real.sqrt 3)
  rw [lt_div_iff hpos]
  linarith

/-- …and away from 1: `b < 0.063`.  The route is `1/0.063 ≈ 15.873 < 4·3.14 + 2·1.73
= 16.02 < 4π + 2√3`, from `Real.pi_gt_d2` and `1.73 ≤ √3` (squaring: `1.73² < 3`). -/
theorem b_lt_063 : Nsb.bCorrection < 0.063 := by
  have hsqrt : 1.73 ≤ Real.sqrt 3 := by
    have h := Real.sqrt_le_sqrt (show (1.73 : ℝ) ^ 2 ≤ (3 : ℝ) by norm_num)
    rwa [Real.sqrt_sq (show (0 : ℝ) ≤ 1.73 by norm_num)] at h
  have hkey : (1 : ℝ) < 0.063 * (4 * Real.pi + 2 * Real.sqrt 3) := by
    have htarget : (1 : ℝ) < 0.063 * (4 * 3.14 + 2 * 1.73) := by norm_num
    linarith [Real.pi_gt_d2]
  have hpos : 0 < 4 * Real.pi + 2 * Real.sqrt 3 := by
    linarith [Real.pi_gt_three, Real.sqrt_nonneg 3]
  show 1 / (4 * Real.pi + 2 * Real.sqrt 3) < 0.063
  rw [div_lt_iff hpos]
  linarith

/-- The constant is positive (indeed `> 0.062`). -/
theorem b_pos : 0 < Nsb.bCorrection :=
  lt_trans (by norm_num : (0 : ℝ) < 0.062) b_gt_062

/-- The constant stays below 1, so the braking angle `θ_b = arcsin b` lands in
`(-π/2, π/2)`. -/
theorem b_lt_one : Nsb.bCorrection < 1 := by
  have hkey : (1 : ℝ) < 4 * Real.pi + 2 * Real.sqrt 3 := by
    linarith [Real.pi_gt_d2, Real.sqrt_nonneg 3]
  have hpos : 0 < 4 * Real.pi + 2 * Real.sqrt 3 := by
    linarith [Real.pi_gt_three, Real.sqrt_nonneg 3]
  show 1 / (4 * Real.pi + 2 * Real.sqrt 3) < 1
  rw [div_lt_iff hpos]
  linarith

/-- The constant is nonzero. -/
theorem bCorrection_ne_zero : Nsb.bCorrection ≠ 0 := ne_of_gt b_pos

/-- The braking angle is positive: `arcsin` reflects order on the positives. -/
theorem θ_b_pos : 0 < θ_b := by
  show 0 < Real.arcsin Nsb.bCorrection
  exact (Real.arcsin_pos).mpr b_pos

/-- The braking angle stays below `π/2` because `b < 1`. -/
theorem θ_b_lt_half_pi : θ_b < Real.pi / 2 := by
  show Real.arcsin Nsb.bCorrection < Real.pi / 2
  exact (Real.arcsin_lt_pi_div_two).mpr b_lt_one

/-- The defining property of the braking angle: `sin θ_b = b`. -/
theorem sin_θ_b_eq_b : Real.sin θ_b = Nsb.bCorrection := by
  show Real.sin (Real.arcsin Nsb.bCorrection) = Nsb.bCorrection
  exact Real.sin_arcsin (by linarith [b_pos]) b_lt_one.le

/-! ### The axis `e_z` and its two generators -/

/-- The cross-product matrix of the braking axis `e_z` is the standard skew generator
of rotations about `e_z`. -/
theorem crossMatrix_eZ : crossMatrix eZ = !![0, -1, 0; 1, 0, 0; 0, 0, 0] := by
  simp [crossMatrix, eZ]

/-- The outer product `e_z ⊗ e_z` is the diagonal projector onto the third coordinate. -/
theorem outer3_eZ : outer3 eZ = Matrix.diagonal ![0, 0, 1] := by
  funext i j
  fin_cases i <;> fin_cases j <;>
    simp [outer3, eZ, Matrix.of_apply, Matrix.diagonal_apply]

/-- The axis lies in the kernel of its own cross-product matrix: `[e_z]_× e_z = 0`
(a vector is orthogonal to its own cross product). -/
theorem crossMatrix_eZ_self : crossMatrix eZ *ᵥ eZ = 0 := by
  funext i
  fin_cases i <;>
    simp [Matrix.mulVec, dotProduct, Fin.sum_univ_three, crossMatrix_eZ, eZ]

/-- The rotation axis is a unit vector: `‖e_z‖² = 1`. -/
theorem eZ_sqNorm_one : sqNorm eZ = 1 := by
  simp [sqNorm, dotProduct, Fin.sum_univ_three, eZ]

/-- The squared norm is a sum of squares, hence nonnegative. -/
theorem sqNorm_nonneg (u : Fin 3 → ℝ) : 0 ≤ sqNorm u := by
  simp only [sqNorm, dotProduct]
  exact Finset.sum_nonneg fun i _ => mul_self_nonneg (u i)

/-- The squared norm vanishes exactly at the zero vector. -/
theorem sqNorm_eq_zero_iff (u : Fin 3 → ℝ) : sqNorm u = 0 ↔ u = 0 :=
  dotProduct_self_eq_zero

/-! ### The Rodrigues rotation algebra about `e_z` -/

/-- The Rodrigues matrix about `e_z`, unfolded into explicit entries: the planar
rotation `[[cos θ, -sin θ], [sin θ, cos θ]]` on the first two coordinates and a fixed
third coordinate (the `sin² + cos² = 1` identity makes the (2,2) entry exactly 1). -/
theorem rodrigues_eZ_entries (θ : ℝ) :
    rodrigues eZ θ = !![Real.cos θ, -Real.sin θ, 0; Real.sin θ, Real.cos θ, 0; 0, 0, 1] := by
  funext i j
  fin_cases i <;> fin_cases j <;>
    simp [rodrigues, crossMatrix_eZ, outer3_eZ, Matrix.add_apply, Matrix.smul_apply,
      smul_eq_mul, Matrix.one_apply, Matrix.diagonal_apply, vecHead, vecTail] <;>
    ring

/-- The (0,0) entry of the `e_z`-rotation family is `cos θ`. -/
theorem rodrigues_eZ_cos (θ : ℝ) : (rodrigues eZ θ) 0 0 = Real.cos θ := by
  simp [rodrigues_eZ_entries θ]

/-- The (1,0) entry of the `e_z`-rotation family is `sin θ`. -/
theorem rodrigues_eZ_sin (θ : ℝ) : (rodrigues eZ θ) 1 0 = Real.sin θ := by
  simp [rodrigues_eZ_entries θ]

/-- Determinant of the `e_z`-Rodrigues matrix: `cos² θ + sin² θ = 1`, so rotations
about one axis have determinant exactly 1. -/
theorem rodrigues_eZ_det (θ : ℝ) : (rodrigues eZ θ).det = 1 := by
  rw [rodrigues_eZ_entries θ, Matrix.det_fin_three]
  simp
  linarith [Real.sin_sq_add_cos_sq θ]

/-- The `e_z`-Rodrigues matrix is orthogonal: `R(θ)ᵀ R(θ) = 1` for every `θ`.  The
proof unfolds the product into the nine explicit entries; the diagonal ones reduce to
`sin² + cos² = 1` and the off-diagonal ones cancel. -/
theorem rodrigues_orthogonal (θ : ℝ) : (rodrigues eZ θ)ᵀ * rodrigues eZ θ = 1 := by
  rw [rodrigues_eZ_entries θ]
  funext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.mul_apply, Matrix.transpose_apply, Matrix.one_apply, Fin.sum_univ_three,
      vecHead, vecTail] <;>
    nlinarith [Real.sin_sq_add_cos_sq θ]

/-- The braking rotation is orthogonal: `R_bᵀ R_b = 1`. -/
theorem R_b_orthogonal : R_bᵀ * R_b = 1 := rodrigues_orthogonal θ_b

/-- The determinant of the braking rotation is exactly 1. -/
theorem R_b_det_one : R_b.det = 1 := rodrigues_eZ_det θ_b

/-- Rotations preserve norms — energy bookkeeping under the braking protocol stays
exact: `‖R_b u‖² = ‖u‖²` for every `u`. -/
theorem R_b_preserves_norm (u : Fin 3 → ℝ) : sqNorm (R_b *ᵥ u) = sqNorm u := by
  calc sqNorm (R_b *ᵥ u) = dotProduct (R_b *ᵥ u) (R_b *ᵥ u) := rfl
    _ = dotProduct ((R_b *ᵥ u) ᵥ* R_b) u := Matrix.dotProduct_mulVec (R_b *ᵥ u) R_b u
    _ = dotProduct (R_bᵀ *ᵥ (R_b *ᵥ u)) u := by rw [← Matrix.mulVec_transpose]
    _ = dotProduct ((R_bᵀ * R_b) *ᵥ u) u := by rw [Matrix.mulVec_mulVec]
    _ = dotProduct ((1 : Matrix (Fin 3) (Fin 3) ℝ) *ᵥ u) u := by rw [R_b_orthogonal]
    _ = dotProduct u u := by rw [Matrix.one_mulVec]
    _ = sqNorm u := rfl

end Section1

end
