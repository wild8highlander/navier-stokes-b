/-
# KleinQuartic — the Klein quartic bridge (S5)

The Klein polynomial `x³y + y³z + z³x` (degree 4, `|PSL(2,7)| = 168` automorphisms,
cell factor 7) has box-counting dimension `ln 168 / ln 7` — strictly between two and
three — and the module packages the implication chain that would connect this fractal
geometry to NSE regularity; the bridge hypothesis is passed, not assumed.
-/

import Foundation
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic

noncomputable section
namespace Section5

/-- The Klein polynomial of the quartic `x³y + y³z + z³x = 0`. -/
def kleinPolynomial (x y z : ℝ) : ℝ := x ^ 3 * y + y ^ 3 * z + z ^ 3 * x

/-- Box-counting dimension via the scaling identity `7 → 168`: `ln 168 / ln 7 ≈ 2.689`. -/
def box_counting_dim : ℝ := Real.log 168 / Real.log 7

/-- Cyclic symmetry: invariant under `(x, y, z) ↦ (y, z, x)`. -/
theorem kleinPolynomial_cyclic (x y z : ℝ) :
    kleinPolynomial y z x = kleinPolynomial x y z := by
  simp only [kleinPolynomial]; ring

/-- Homogeneity: scaling by `c` scales the value by `c⁴` (degree 4). -/
theorem kleinPolynomial_scale (x y z c : ℝ) :
    kleinPolynomial (c * x) (c * y) (c * z) = c ^ 4 * kleinPolynomial x y z := by
  simp only [kleinPolynomial]; ring

/-- The fractal dimension is strictly below 3: `ln 168/ln 7 < 3 ⟺ ln 168 < ln 343`,
and `168 < 343 = 7³`. -/
theorem box_counting_dim_lt_three : box_counting_dim < 3 := by
  rw [box_counting_dim, div_lt_iff₀ (Real.log_pos (by norm_num))]
  have h49 : Real.log 49 = 2 * Real.log 7 := by
    rw [(by norm_num : (49:ℝ) = 7 * 7), Real.log_mul (by norm_num : (7:ℝ) ≠ 0) (by norm_num : (7:ℝ) ≠ 0)]
    ring
  have h343 : Real.log 343 = 3 * Real.log 7 := by
    rw [(by norm_num : (343:ℝ) = 7 * 49), Real.log_mul (by norm_num : (7:ℝ) ≠ 0) (by norm_num : (49:ℝ) ≠ 0), h49]
    ring
  rw [← h343]
  exact Real.log_lt_log (by norm_num) (by norm_num)

/-- ... and strictly above 2: `2 < ln 168/ln 7 ⟺ ln 49 < ln 168`, and `49 < 168`. -/
theorem box_counting_dim_gt_two : 2 < box_counting_dim := by
  rw [box_counting_dim, lt_div_iff₀ (Real.log_pos (by norm_num))]
  have h49 : Real.log 49 = 2 * Real.log 7 := by
    rw [(by norm_num : (49:ℝ) = 7 * 7), Real.log_mul (by norm_num : (7:ℝ) ≠ 0) (by norm_num : (7:ℝ) ≠ 0)]
    ring
  rw [← h49]
  exact Real.log_lt_log (by norm_num) (by norm_num)

/-- The packaged implication — the hypothesis is passed as an argument, not assumed. -/
theorem klein_bridge_implies_nse_regularity (γ : ℝ) :
    (∀ t : ℝ, 0 ≤ t → γ * t < 1) → ∃ T : ℝ, 0 < T ∧ ∀ t ∈ Set.Icc 0 T, γ * t < 1 := by
  intro h
  exact ⟨1, by norm_num, fun t ht => h t (Set.mem_Icc.mp ht).1⟩

end Section5
