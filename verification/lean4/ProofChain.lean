/-
# ProofChain — the analytic chain (S2): γ collapses to b

`α = √168/(2π)`, `L_min = 2π/√168`, `γ = α·b·L_min` — tied together so that the
damping rate γ collapses to the bridge constant b itself; analytic bounds
`2 < α < 2.1` and `L_min < 1` keep the chain quantitative.
-/

import Foundation
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Data.Real.Pi.Bounds
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic

noncomputable section
namespace Section2

open Real Nsb
/-- The order of `PSL(2,7) ≅ GL(3,2)` — the automorphism group of the Klein quartic. -/
def PSL2_7_order : ℕ := 168

/-- The wave number: `α = √168 / (2π)`, analytically between `2` and `2.1`. -/
def α : ℝ := sqrt 168 / (2 * π)

/-- The minimal length scale: `L_min = 2π / √168 = 1/α < 1`. -/
def L_min : ℝ := 2 * π / sqrt 168

/-- The damping rate of the chain: `γ = α · b · L_min` — collapses to `b`. -/
def γ : ℝ := α * bCorrection * L_min

theorem α_pos : 0 < α := by rw [α]; exact div_pos (Real.sqrt_pos.mpr (by norm_num)) (by positivity)

theorem L_min_times_α_eq_one : L_min * α = 1 := by
  rw [L_min, α, div_mul_div_comm, mul_comm (sqrt 168) (2 * π)]
  exact div_self (by positivity)

/-- The minimal length is the inverse wave number — exactly. -/
theorem L_min_eq_inv_α : L_min = 1 / α := by
  rw [L_min, α, one_div_div]

/-- ★ The damping rate collapses to the bridge constant: `γ = b`. -/
theorem γ_eq_b : γ = bCorrection := by
  show α * bCorrection * L_min = bCorrection
  rw [mul_comm (α * bCorrection) L_min, ← mul_assoc, L_min_times_α_eq_one, one_mul]

theorem α_bounds : (2:ℝ) < α ∧ α < 2.1 := by
  have h2 : (0:ℝ) < 2 * π := by positivity
  constructor
  · rw [α, lt_div_iff₀ h2]
    have hB : (12.9:ℝ) < sqrt 168 := (Real.lt_sqrt (show (0:ℝ) ≤ 12.9 by norm_num)).mpr (by norm_num)
    linarith [hB, Real.pi_lt_d2]
  · rw [α, div_lt_iff₀ h2]
    have hC : sqrt 168 < 13 :=
      (Real.sqrt_lt (show (0:ℝ) ≤ 168 by norm_num) (show (0:ℝ) ≤ 13 by norm_num)).mpr (by norm_num)
    linarith [hC, Real.pi_gt_d2]

theorem L_min_lt_one : L_min < 1 := by
  have hs : (0:ℝ) < sqrt 168 := Real.sqrt_pos.mpr (by norm_num)
  rw [L_min, div_lt_one hs]
  have hB : (12.5:ℝ) < sqrt 168 := (Real.lt_sqrt (show (0:ℝ) ≤ 12.5 by norm_num)).mpr (by norm_num)
  linarith [hB, Real.pi_lt_d2]
end Section2
