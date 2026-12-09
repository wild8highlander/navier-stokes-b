/-
# Foundation — the one constant the whole program hangs on

`Nsb.bCorrection = 1 / (4π + 2√3) ≈ 0.06238` is the single parametrizing constant
of NsbCore — the minimal closed-cycle drift share of the 2D braking protocol,
recovered downstream by `VortexTube.b_eq_kirchhoff_value` and as the (2,2) member
of the topology family.  This module fixes the constant and its two bounds:
positive, and strictly below one.
-/

import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.Data.Real.Pi.Bounds
import Mathlib.Tactic

noncomputable section
namespace Nsb

/-- The correction constant of the whole program: `b = 1 / (4π + 2√3) ≈ 0.06238`. -/
def bCorrection : ℝ := 1 / (4 * Real.pi + 2 * Real.sqrt 3)

/-- `b` is positive: the denominator `4π + 2√3` is. -/
theorem bCorrection_pos : 0 < bCorrection := by rw [bCorrection]; exact div_pos one_pos (by positivity)

/-- `b < 1`: `4π + 2√3 > 4` since `π > 3` and `√3 > 1`. -/
theorem bCorrection_lt_one : bCorrection < 1 := by
  rw [bCorrection, div_lt_one (by positivity)]
  linarith [Real.pi_gt_three, (Real.lt_sqrt (show (0:ℝ) ≤ 1 by norm_num)).mpr (by norm_num : (1:ℝ) ^ 2 < 3)]
end Nsb
