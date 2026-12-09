import Foundation
import Basic
import BrakingForm
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic

/-!
# FluxIdentity — the exact Jacobian-level flux identity of the b-kick

The research layer of `nsb-lab-research` (experiment H, the `Q/(θ_b·B)`
monitor) states the flux identity of the pointwise b-kick,

  `div(R_b u) = ± sin θ_b (n_b·ω) + (1 − cos θ_b) (n_b·∇)(n_b·u)`,

and the monitor bound `|m − sin θ_b/θ_b| ≤ tan(θ_b/2)·D(u)`.  Until now
both were confirmed numerically (pointwise regression R² = 1.00000000) and
on paper, but not in Lean.  This module machine-checks the exact
**algebraic (Jacobian) layer** of both statements:

* the curl of the LINEAR field `u(x) = A • x` is the constant
  `curlLinear A` (`ω_k = ε_{kij} A_{ji}` — the doubled axial vector of the
  skew part of the Jacobian `A`);
* `trace (K(n) · A) = −(n ⬝ᵥ ω)` — the skew channel of the flux
  (`trace_cross_mul`);
* `trace (K(n)² · A) = nᵀAn − (n·n)·div u` — the symmetric channel, with
  `nᵀAn` the Jacobian-level form of the directional derivative
  `(n·∇)(n·u)` (`trace_crossSq_mul`);
* ★ **the flux identity** (`flux_identity`):
  `trace (R(θ,n) · A) = cos θ · div u + (1 − cos θ) · (n·∇)(n·u) − sin θ · (n·ω)`
  — for a divergence-free field the `cos θ` term drops.  The theorem is
  sign-convention transparent: the research matrix of
  `B_VOLUME_RESEARCH.md` (`cos I + (1−cos) nnᵀ − sin [n]×`) is
  `rodriguesRotation (−θ) n`, so the `+ sin θ_b (n_b·ω)` sign of the
  research identity is `flux_identity` at `θ := −θ_b`
  (`flux_identity_research`); the Lean core's `R_b =
  rodriguesRotation θ_b eZ` carries the opposite convention and yields the
  `−` sign (`flux_identity_Rb`).  The monitor integrates |div| and is
  sign-insensitive — which is exactly why the monitor masked the sign
  discrepancy in the research prose (fixed there to `+` per the recorded
  matrix `− sin θ [n]×`);
* ★ **the monitor bound** (`monitor_bound`): with the measured flux total
  `M`, the b-charge `S = ∫|n·ω|`, the gradient total
  `G = ∫|(n·∇)(n·u)|` and the monitor `m = M/(θ·S)`, the
  triangle-inequality consequence `|M − sin θ·S| ≤ (1 − cos θ)·G` gives
  `|m − sin θ/θ| ≤ tan(θ/2)·D`, `D = G/S` — the sharp coefficient is
  `(1−cosθ)/θ = tan(θ/2)·(sinθ/θ)` by the exact half-angle identity
  `1 − cos θ = tan(θ/2)·sin θ` (`one_minus_cos_eq_tan_half_mul_sin`); the
  concrete θ_b instance holds because `sin θ_b = b ≤ θ_b`
  (`theta_b_coef`, `flux_monitor_bound_b`).

Honest boundary: the pointwise identity for a GENERAL smooth field involves
the directional derivative `(n·∇)(n·u)` of an arbitrary field — analysis
beyond this module.  What is machine-checked here is the exact algebraic
(Jacobian) layer, which is what the monitor's bound consumes together with
the triangle inequality (a hypothesis, as in the research write-up).
-/

noncomputable section
open Matrix Real Nsb Section1

namespace FluxIdentity

/-- The Rodrigues rotation in the original repo's argument order `(θ, n)` —
compatibility alias for `Section1.rodrigues` (whose v4.14 port uses the
argument order `(n, θ)`); consumers keep the audited statement shapes. -/
def rodriguesRotation (θ : ℝ) (n : Fin 3 → ℝ) : Matrix (Fin 3) (Fin 3) ℝ :=
  Section1.rodrigues n θ

/-- The curl of the LINEAR field `u(x) = A • x` (constant in `x`):
`ω_k = ε_{kij} A_{ji}` — the doubled axial vector of the skew part of the
Jacobian `A`. -/
def curlLinear (A : Matrix (Fin 3) (Fin 3) ℝ) : Fin 3 → ℝ :=
  ![A 2 1 - A 1 2, A 0 2 - A 2 0, A 1 0 - A 0 1]

/-- The Jacobian-level divergence of the rotated linear field:
`div(R(θ,n) • u) = trace (R(θ,n) * A)` for `u(x) = A • x` (the Jacobian of
`u` is the constant matrix `A`, rotation composes as `R * A`). -/
def divRot (θ : ℝ) (n : Fin 3 → ℝ) (A : Matrix (Fin 3) (Fin 3) ℝ) : ℝ :=
  (rodriguesRotation θ n * A).trace

/-- ★ The skew channel: `trace (K(n)·A) = −(n ⬝ᵥ ω)` — the cross-product
matrix couples the Jacobian exactly to the (constant) curl of the linear
field. -/
theorem trace_cross_mul (n : Fin 3 → ℝ) (A : Matrix (Fin 3) (Fin 3) ℝ) :
    (crossMatrix n * A).trace = -dotProduct n (curlLinear A) := by
  simp [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, Matrix.vecMul,
    dotProduct, crossMatrix, curlLinear, Fin.sum_univ_three]
  ring

/-- ★ The symmetric channel: `trace (K(n)²·A) = nᵀAn − (n·n)·div u` —
`dotProduct n (A.mulVec n) = nᵀAn` is the Jacobian-level form of the
directional derivative `(n·∇)(n·u)`. -/
theorem trace_crossSq_mul (n : Fin 3 → ℝ) (A : Matrix (Fin 3) (Fin 3) ℝ) :
    ((crossMatrix n * crossMatrix n) * A).trace
      = dotProduct n (A.mulVec n) - dotProduct n n * A.trace := by
  have hK2 : crossMatrix n * crossMatrix n
      = outer3 n - dotProduct n n • (1 : Matrix (Fin 3) (Fin 3) ℝ) := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [Matrix.mul_apply, Matrix.sub_apply, Matrix.smul_apply, Matrix.one_apply,
        dotProduct, crossMatrix, outer3, Fin.sum_univ_three] <;> ring
  rw [hK2]
  simp [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, Matrix.vecMul,
    Matrix.mulVec, outer3, dotProduct, Fin.sum_univ_three]
  ring

/-- ★ THE FLUX IDENTITY (Jacobian level): for the linear field
`u(x) = A • x`,
`div(R(θ,n) u) = cos θ · div u + (1 − cos θ) · (n·∇)(n·u) − sin θ · (n·ω)`.
Divergence-free (`A.trace = 0`) kills the `cos θ` term.  Both sign
conventions of the program are covered: the research matrix
(`cos I + (1−cos) nnᵀ − sin [n]×`, experiment H) is `rodriguesRotation (−θ) n`
and carries the `+ sin θ (n·ω)` sign; `Section1.R_b` carries `−`. -/
theorem flux_identity (θ : ℝ) {n : Fin 3 → ℝ} (A : Matrix (Fin 3) (Fin 3) ℝ)
    (hnn : dotProduct n n = 1) :
    (rodriguesRotation θ n * A).trace
      = Real.cos θ * A.trace
        + (1 - Real.cos θ) * dotProduct n (A.mulVec n)
        - Real.sin θ * dotProduct n (curlLinear A) := by
  have h2 : (crossMatrix n * A).trace = -dotProduct n (curlLinear A) :=
    trace_cross_mul n A
  have hnnA : (outer3 n * A).trace = dotProduct n (A.mulVec n) := by
    simp [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, Matrix.vecMul,
      Matrix.mulVec, outer3, dotProduct, Fin.sum_univ_three]
    ring
  simp only [rodriguesRotation, Section1.rodrigues, Matrix.add_mul, Matrix.smul_mul,
    Matrix.trace_add, Matrix.trace_smul, smul_eq_mul, Matrix.one_mul]
  rw [h2, hnnA]
  ring

/-- The research reading: with the research matrix `rodriguesRotation (−θ) n`
(the Rodrigues form `cos I + (1−cos) nnᵀ − sin [n]×` of
`B_VOLUME_RESEARCH.md`), the divergence-free flux identity carries the
`+ sin θ (n·ω)` term — experiment H's slope-1 regression. -/
theorem flux_identity_research {A : Matrix (Fin 3) (Fin 3) ℝ} {n : Fin 3 → ℝ}
    {θ : ℝ} (hnn : dotProduct n n = 1) (hdiv : A.trace = 0) :
    (rodriguesRotation (-θ) n * A).trace
      = (1 - Real.cos θ) * dotProduct n (A.mulVec n)
        + Real.sin θ * dotProduct n (curlLinear A) := by
  have h := flux_identity (-θ) A hnn
  rw [h, Real.cos_neg, Real.sin_neg, hdiv]
  ring

/-- The Lean-core reading: `Section1.R_b = rodriguesRotation θ_b eZ` carries
the `+ sin θ [n]×` convention, so its div-free identity carries the
`− b·(n·ω)` term — the same algebra at `θ := θ_b` (the two conventions are
`θ ↦ −θ`; the monitor is sign-insensitive). -/
theorem flux_identity_Rb (A : Matrix (Fin 3) (Fin 3) ℝ) (hdiv : A.trace = 0) :
    (R_b * A).trace
      = (1 - Real.cos θ_b) * dotProduct eZ (A.mulVec eZ)
        - bCorrection * dotProduct eZ (curlLinear A) := by
  have h := flux_identity θ_b A eZ_sqNorm_one
  have hR : R_b = rodriguesRotation θ_b eZ := rfl
  rw [hR, h, hdiv, Section1.sin_θ_b_eq_b]
  ring

/-- ★ The exact half-angle identity behind the monitor bound:
`1 − cos θ = tan(θ/2)·sin θ`. -/
theorem one_minus_cos_eq_tan_half_mul_sin {θ : ℝ} (h : Real.cos (θ / 2) ≠ 0) :
    1 - Real.cos θ = Real.tan (θ / 2) * Real.sin θ := by
  have hcos : Real.cos θ = 2 * Real.cos (θ / 2) ^ 2 - 1 := by
    have hc := Real.cos_two_mul (θ / 2)
    rw [show (2:ℝ) * (θ / 2) = θ from by ring] at hc
    exact hc
  have hsin : Real.sin θ = 2 * Real.sin (θ / 2) * Real.cos (θ / 2) := by
    have hs := Real.sin_two_mul (θ / 2)
    rw [show (2:ℝ) * (θ / 2) = θ from by ring] at hs
    exact hs
  rw [Real.tan_eq_sin_div_cos, hsin, hcos]
  have h2 : 1 - (2 * Real.cos (θ / 2) ^ 2 - 1) = 2 * Real.sin (θ / 2) ^ 2 := by
    have hsq : Real.sin (θ / 2) ^ 2 + Real.cos (θ / 2) ^ 2 = 1 :=
      Real.sin_sq_add_cos_sq (θ / 2)
    linarith
  rw [h2]
  field_simp
  ring

/-- ★ The flux-identity monitor bound (experiment H): the triangle
inequality turns the flux identity into
`|M − sin θ·S| ≤ (1 − cos θ)·G`, hence the monitor `m = M/(θ·S)` obeys
`|m − sin θ/θ| ≤ tan(θ/2)·D`, `D = G/S`.  The sharp coefficient is
`(1 − cos θ)/θ = tan(θ/2)·(sin θ/θ)`; the stated bound is the research
form. -/
theorem monitor_bound (m S G M θ D : ℝ) (hS : 0 < S) (hθ : 0 < θ) (hG : 0 ≤ G)
    (hM : |M - Real.sin θ * S| ≤ (1 - Real.cos θ) * G)
    (hm : m = M / (θ * S)) (hD : D = G / S)
    (hcoef : 1 - Real.cos θ ≤ θ * Real.tan (θ / 2)) :
    |m - Real.sin θ / θ| ≤ Real.tan (θ / 2) * D := by
  have hcos : Real.cos θ ≤ 1 := cos_le_one θ
  have hnonneg : 0 ≤ 1 - Real.cos θ := by linarith
  have hDS : 0 ≤ D * S := by
    have hD0 : 0 ≤ D := by rw [hD]; exact div_nonneg hG (le_of_lt hS)
    exact mul_nonneg hD0 (le_of_lt hS)
  have hden : 0 < θ * S := mul_pos hθ hS
  have hstep : m - Real.sin θ / θ = (M - Real.sin θ * S) / (θ * S) := by
    rw [eq_div_iff (ne_of_gt hden), hm]
    field_simp
    ring
  have hident : Real.tan (θ / 2) * D * (θ * S) = Real.tan (θ / 2) * θ * G := by
    rw [hD, ← mul_div_assoc, div_mul_eq_mul_div]
    have hnum : Real.tan (θ / 2) * G * (θ * S) = Real.tan (θ / 2) * θ * G * S := by
      ring
    rw [hnum, mul_div_assoc (Real.tan (θ / 2) * θ * G) S S,
      div_self (ne_of_gt hS), mul_one]
  have hcoef' : 1 - Real.cos θ ≤ Real.tan (θ / 2) * θ := by
    rw [mul_comm]
    exact hcoef
  have hchain : (1 - Real.cos θ) * G ≤ Real.tan (θ / 2) * D * (θ * S) := by
    rw [hident]
    exact mul_le_mul_of_nonneg_right hcoef' hG
  have hstep2 : |m - Real.sin θ / θ| = |M - Real.sin θ * S| / (θ * S) := by
    rw [hstep, abs_div, abs_of_pos hden]
  rw [hstep2, div_le_iff₀ hden]
  calc |M - Real.sin θ * S|
      ≤ (1 - Real.cos θ) * G := hM
    _ ≤ Real.tan (θ / 2) * D * (θ * S) := hchain

/-- The b-kick coefficient: `1 − cos θ_b ≤ θ_b·tan(θ_b/2)` — the exact
half-angle identity `1 − cos θ = tan(θ/2)·sin θ` plus `sin θ_b = b ≤ θ_b`
(`Real.sin_le`), with `cos(θ_b/2) > 0` from the arcsin range. -/
theorem theta_b_coef : 1 - Real.cos θ_b ≤ θ_b * Real.tan (θ_b / 2) := by
  have hle : θ_b ≤ Real.pi / 2 := Real.arcsin_le_pi_div_two bCorrection
  have hge : 0 ≤ θ_b / 2 := by linarith [Protocol.theta_b_pos]
  have hlt : θ_b / 2 < Real.pi / 2 := by
    linarith [hle, Real.pi_pos]
  have hcospos : 0 < Real.cos (θ_b / 2) :=
    Real.cos_pos_of_mem_Ioo ⟨by linarith [hge, Real.pi_pos], hlt⟩
  have hsinnonneg : 0 ≤ Real.sin (θ_b / 2) :=
    Real.sin_nonneg_of_nonneg_of_le_pi hge (by linarith [hle, Real.pi_pos])
  have h1 : 1 - Real.cos θ_b = Real.tan (θ_b / 2) * Real.sin θ_b :=
    one_minus_cos_eq_tan_half_mul_sin (ne_of_gt hcospos)
  have hle2 : Real.sin θ_b ≤ θ_b := Real.sin_le (le_of_lt Protocol.theta_b_pos)
  have htanneg : 0 ≤ Real.tan (θ_b / 2) := by
    rw [Real.tan_eq_sin_div_cos]
    exact div_nonneg hsinnonneg hcospos.le
  calc 1 - Real.cos θ_b = Real.tan (θ_b / 2) * Real.sin θ_b := h1
    _ ≤ Real.tan (θ_b / 2) * θ_b := mul_le_mul_of_nonneg_left hle2 htanneg
    _ = θ_b * Real.tan (θ_b / 2) := mul_comm _ _

/-- ★ The monitor bound for the b-kick — the exact Lean form of the
research bound `|m − sin θ_b/θ_b| ≤ tan(θ_b/2)·D(u)` (experiment H, the
`Q/(θ_b·B)` monitor of the b-Lab audit v2.2.0). -/
theorem flux_monitor_bound_b (m S G M D : ℝ) (hS : 0 < S) (hG : 0 ≤ G)
    (hM : |M - bCorrection * S| ≤ (1 - Real.cos θ_b) * G)
    (hm : m = M / (θ_b * S)) (hD : D = G / S) :
    |m - bCorrection / θ_b| ≤ Real.tan (θ_b / 2) * D := by
  have hM' : |M - Real.sin θ_b * S| ≤ (1 - Real.cos θ_b) * G := by
    rw [Section1.sin_θ_b_eq_b]
    exact hM
  have h := monitor_bound m S G M θ_b D hS Protocol.theta_b_pos hG hM' hm hD theta_b_coef
  rw [Section1.sin_θ_b_eq_b] at h
  exact h

end FluxIdentity
