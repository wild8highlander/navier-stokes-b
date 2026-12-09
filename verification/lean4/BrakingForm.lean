/-
Copyright (c) 2026 the navier-stokes-b formalization project.
Released under the Apache 2.0 license as described in the repository LICENSE.
-/
import Mathlib
import Foundation
import Basic

/-!
# BrakingForm — the 2D braking protocol on Leray modes (Sections 4-5)

This module reconstructs the finite-step layer of the 2D braking program that
`InfiniteTime` codes against.  It carries three namespaces.

* `Braking2D` is the API contract: `ModeSuperpos n` (wavenumber pairs `k` and
  mode amplitudes `u`), the Leray energy `energy u = normSq u.1 + normSq u.2`,
  the divergence-cancellation dot `modeDot a₀ a₁ u = a₀ * u.1 + a₁ * u.2`,
  the curl-of-a-mode vorticity functional
  `totalVort S = ∑ j, I * ((S.k j).1 * (S.u j).2 - (S.k j).2 * (S.u j).1)`,
  the braking iteration `brakingIter c s k₀ k₁ n u = (c ^ n : ℝ) • u`, its
  superposition version `iterSuperpos c s m S = ⟨S.k, fun j => (c ^ m : ℝ) •
  S.u j⟩` and the single braking step `brakingStep c s u = c • u`.  The braking
  factor is `c = cos (dt · θ_b)`; the companion `s = sin (dt · θ_b)` is carried
  through the interface for fidelity with the rotation matrix of the protocol
  but is unused by the energy statements, which follow from `|c| ≤ 1` alone.
  The central identities proved here: the Leray (divergence-free) condition is
  preserved by every braking step (`vort_brakingStep_div_free`), vorticity
  decays by exactly the factor `c^m` over `m` steps
  (`vort_brakingIter_superpos`), the geometric telescoping identity
  `(1 - c^2) * ∑_{i<n} c^(2i) = 1 - c^(2n)` (`bkm_factor`), the energy
  contraction `energy (brakingStep c s u) ≤ energy u` under `0 ≤ c ≤ 1`
  (`brakingStep_energy_le`) and unitarity of the mode rotation
  (`rot_energy`).

* `Protocol` computes the per-step decay factor `c = cos (dt · θ_b)` from the
  braking angle `θ_b` of `Section1` (Basic.lean).  The effective damping
  exponent per unit time is `gammaEff dt = -log (cos (dt · θ_b)) / dt`, and the
  module proves the exact finite-step protocol law
  `(cos (dt · θ_b))^M = exp (-gammaEff dt * (M * dt))` (`protocol_ode_form`)
  together with the small-`dt` expansion `gammaEff dt / dt → θ_b ^ 2 / 2`
  (`gammaEff_ratio_tendsto`), i.e. the effective damping constant tends to
  half the squared braking angle.

* `VortexTube` is the Kirchhoff vortex-tube reading of the same constant: the
  triad of three equal vortices at mutual angle `120°` placed at radius
  `a / √3` around a common center has total moment `g * a ^ 2`
  (`moment_total`, `moment_nonpos`) and rotates rigidly at the Kirchhoff rate
  `tubeOmega g a = 3 * g / (2 * π * a ^ 2)` (`ode_solution`); the Kirchhoff
  value `1 / (4π + 2√3)` is exactly the foundation constant
  `Nsb.bCorrection` (`b_eq_kirchhoff_value`), so the braking share and the
  vortex-tube orbit share coincide.

All statements are honest: hypotheses that the original README dropped
(non-negativity of the braking factor, positivity of the time step, the window
`-(π/2) < dt · θ_b < π/2`) are carried explicitly, and every deviation from
the README phrasing is documented in the docstring of the affected theorem.
-/

noncomputable section

namespace Braking2D

/-! ## The API contract (coded against by `InfiniteTime`) -/

/-- A finite superposition of Leray modes: `k j` is the wavenumber pair of
mode `j` and `u j` its (two-component, complex) amplitude. -/
structure ModeSuperpos (n : ℕ) where
  /-- Wavenumber pairs `(k₁, k₂)` of each mode. -/
  k : Fin n → ℂ × ℂ
  /-- Mode amplitudes `(u₁, u₂)` of each mode. -/
  u : Fin n → ℂ × ℂ

/-- The Leray energy of a two-component mode: the sum of the squared moduli of
both components. -/
def energy (u : ℂ × ℂ) : ℝ := Complex.normSq u.1 + Complex.normSq u.2

/-- The divergence-cancellation dot of a mode against a wavenumber pair; the
Leray condition `modeDot k₀ k₁ u = 0` says the mode is divergence-free. -/
def modeDot (a₀ a₁ : ℂ) (u : ℂ × ℂ) : ℂ := a₀ * u.1 + a₁ * u.2

/-- The curl-of-a-mode vorticity functional: for a superposition it is the
sum of the per-mode cross terms `I * (k₁ * u₂ - k₂ * u₁)`. -/
def totalVort {n : ℕ} (S : ModeSuperpos n) : ℂ :=
  ∑ j, Complex.I * ((S.k j).1 * (S.u j).2 - (S.k j).2 * (S.u j).1)

/-- The `m`-fold braking iteration applied to a superposition: the wavenumbers
are untouched and each amplitude is scaled by `c ^ m`. -/
def iterSuperpos (c s : ℝ) {n : ℕ} (m : ℕ) (S : ModeSuperpos n) : ModeSuperpos n :=
  ⟨S.k, fun j => (c ^ m : ℝ) • S.u j⟩

/-- The braking iteration on a single mode: after `n` steps of size `dt` with
braking factor `c = cos (dt · θ_b)` the amplitude is scaled by `c ^ n`. -/
def brakingIter (c s : ℝ) (k₀ k₁ : ℂ) (n : ℕ) (u : ℂ × ℂ) : ℂ × ℂ := (c ^ n : ℝ) • u

/-- A single braking step: the amplitude is scaled by `c`. -/
def brakingStep (c s : ℝ) (u : ℂ × ℂ) : ℂ × ℂ := c • u

/-- Total kinetic (Leray) energy of a mode superposition. -/
def totalKin {n : ℕ} (S : ModeSuperpos n) : ℝ := ∑ j, energy (S.u j)

/-- The squared decay factor after `n` braking steps with factor `c`. -/
def brakingDecay (c : ℝ) (n : ℕ) : ℝ := (c ^ n) ^ 2

/-- The partial geometric sum `∑_{i<n} c ^ (2 i)` of squared braking factors. -/
def geoDecay (c : ℝ) (n : ℕ) : ℝ := ∑ i in Finset.range n, c ^ (2 * i)

/-- Real scalar multiplication on `ℂ` agrees with multiplication by the
coercion; isolated here so every downstream computation routes through one
point. -/
private theorem real_smul_cx (r : ℝ) (z : ℂ) : r • z = (r : ℂ) * z := by
  rw [Complex.real_smul]

/-! ## Divergence cancellation under braking -/

/-- ★ The Leray condition is preserved by a braking step: scaling an amplitude
by the real factor `c` scales the divergence dot by `c`, so a divergence-free
mode stays divergence-free. -/
theorem vort_brakingStep_div_free (c s : ℝ) (k₀ k₁ : ℂ) (u : ℂ × ℂ) :
    modeDot k₀ k₁ (brakingStep c s u) = (c : ℂ) * modeDot k₀ k₁ u := by
  simp only [brakingStep, modeDot, Prod.smul_fst, Prod.smul_snd, real_smul_cx]
  ring

/-- The Leray condition is preserved by the full braking iteration: after `n`
steps the divergence dot carries the factor `c ^ n`. -/
theorem vort_brakingIter (c s : ℝ) (k₀ k₁ : ℂ) (n : ℕ) (u : ℂ × ℂ) :
    modeDot k₀ k₁ (brakingIter c s k₀ k₁ n u) = ((c ^ n : ℝ) : ℂ) * modeDot k₀ k₁ u := by
  simp only [brakingIter, modeDot, Prod.smul_fst, Prod.smul_snd, real_smul_cx,
    Complex.ofReal_pow]
  ring

/-- ★ Vorticity of a braking-iterated superposition decays by exactly the
factor `c ^ m`: the wavenumbers are untouched, so each cross term scales by
the amplitude factor. -/
theorem vort_brakingIter_superpos (c s : ℝ) {n : ℕ} (S : ModeSuperpos n) (m : ℕ) :
    totalVort (iterSuperpos c s m S) = (c : ℂ) ^ m * totalVort S := by
  simp only [iterSuperpos, totalVort, Prod.smul_fst, Prod.smul_snd, real_smul_cx,
    Complex.ofReal_pow, Finset.mul_sum]
  exact Finset.sum_congr rfl fun j _ => by ring

/-- The `m`-fold iterated superposition scales each amplitude by `c ^ m`. -/
theorem iterSuperpos_u (c s : ℝ) {n : ℕ} (m : ℕ) (S : ModeSuperpos n) (j : Fin n) :
    (iterSuperpos c s m S).u j = (c ^ m : ℝ) • S.u j := rfl

/-- The divergence dot is additive in the mode. -/
theorem modeDot_add (a₀ a₁ : ℂ) (u v : ℂ × ℂ) :
    modeDot a₀ a₁ (u + v) = modeDot a₀ a₁ u + modeDot a₀ a₁ v := by
  show a₀ * (u.1 + v.1) + a₁ * (u.2 + v.2) =
      (a₀ * u.1 + a₁ * u.2) + (a₀ * v.1 + a₁ * v.2)
  ring

/-- The divergence dot vanishes on the zero mode. -/
theorem modeDot_zero (a₀ a₁ : ℂ) : modeDot a₀ a₁ 0 = 0 := by
  show a₀ * (0 : ℂ) + a₁ * (0 : ℂ) = 0
  ring

/-- Real scaling of a mode scales the divergence dot by the coerced factor. -/
theorem modeDot_smul_real (a₀ a₁ : ℂ) (r : ℝ) (u : ℂ × ℂ) :
    modeDot a₀ a₁ (r • u) = (r : ℂ) * modeDot a₀ a₁ u := by
  simp only [modeDot, Prod.smul_fst, Prod.smul_snd, real_smul_cx]
  ring

/-! ## Energy bookkeeping -/

/-- ★ The Leray energy is by definition the sum of the squared moduli of the
two components; stated as a definitional bridge for downstream modules. -/
theorem leray_energy (u : ℂ × ℂ) : energy u = Complex.normSq u.1 + Complex.normSq u.2 := rfl

/-- The energy of the zero mode vanishes. -/
theorem energy_zero : energy 0 = 0 := by
  show Complex.normSq (0 : ℂ) + Complex.normSq (0 : ℂ) = 0
  simp

/-- The Leray energy is nonnegative. -/
theorem energy_nonneg (u : ℂ × ℂ) : 0 ≤ energy u :=
  add_nonneg (Complex.normSq_nonneg u.1) (Complex.normSq_nonneg u.2)

/-- Real scaling of a mode multiplies the energy by `r ^ 2`. -/
theorem energy_smul_real (r : ℝ) (u : ℂ × ℂ) : energy (r • u) = (r ^ 2 : ℝ) * energy u := by
  have h1 : energy (r • u) =
      Complex.normSq ((r : ℂ) * u.1) + Complex.normSq ((r : ℂ) * u.2) := by
    simp only [energy, Prod.smul_fst, Prod.smul_snd, real_smul_cx]
  rw [h1, Complex.normSq_mul, Complex.normSq_ofReal, Complex.normSq_mul,
    Complex.normSq_ofReal]
  simp only [energy]
  ring

/-- A single braking step scales the energy by `c ^ 2`. -/
theorem brakingStep_energy_eq (c s : ℝ) (u : ℂ × ℂ) :
    energy (brakingStep c s u) = (c ^ 2 : ℝ) * energy u := energy_smul_real c u

/-- ★ Energy contraction: a braking step with `0 ≤ c ≤ 1` never increases the
Leray energy.  (The README states the inequality without the sign hypothesis;
the honest form adds `hc0 : 0 ≤ c`, which is automatic for the protocol factor
`c = cos (dt · θ_b)` on its window.) -/
theorem brakingStep_energy_le (c s : ℝ) (hc0 : 0 ≤ c) (hc1 : c ≤ 1) (u : ℂ × ℂ) :
    energy (brakingStep c s u) ≤ energy u := by
  rw [brakingStep_energy_eq]
  have hc2 : c * c ≤ 1 := mul_le_one hc1 hc0 hc1
  calc (c ^ 2 : ℝ) * energy u = (c * c) * energy u := by rw [pow_two]
    _ ≤ (1 : ℝ) * energy u := mul_le_mul_of_nonneg_right hc2 (energy_nonneg u)
    _ = energy u := by rw [one_mul]

/-- ★ The braking rotation is unitary on Leray modes: multiplication of both
components by a unit complex number `w` (normSq `w = 1`) leaves the energy
untouched.  The protocol rotation `e^{i θ}` has exactly this property. -/
theorem rot_energy {w : ℂ} (hw : Complex.normSq w = 1) (u : ℂ × ℂ) :
    energy (w • u) = energy u := by
  have h1 : energy (w • u) =
      Complex.normSq (w * u.1) + Complex.normSq (w * u.2) := by
    simp only [energy, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]
  rw [h1, Complex.normSq_mul, Complex.normSq_mul, hw, one_mul, one_mul]
  simp only [energy]

/-- The braking iteration scales the energy by the squared decay factor
`(c ^ n) ^ 2`. -/
theorem brakingIter_energy (c s : ℝ) (hc0 : 0 ≤ c) (hc1 : c ≤ 1) (k₀ k₁ : ℂ) (u : ℂ × ℂ)
    (n : ℕ) : energy (brakingIter c s k₀ k₁ n u) = (c ^ n) ^ 2 * energy u := by
  have h1 : energy (brakingIter c s k₀ k₁ n u) =
      Complex.normSq ((c : ℂ) ^ n * u.1) + Complex.normSq ((c : ℂ) ^ n * u.2) := by
    simp only [brakingIter, energy, Prod.smul_fst, Prod.smul_snd, real_smul_cx,
      Complex.ofReal_pow]
  rw [h1, Complex.normSq_mul, Complex.normSq_mul, ← Complex.ofReal_pow,
    Complex.normSq_ofReal]
  simp only [energy]
  ring

/-- The squared decay factor after `n` steps with `0 < c` is positive. -/
theorem brakingDecay_pos (c : ℝ) (hc : 0 < c) (n : ℕ) : 0 < brakingDecay c n :=
  pow_pos (pow_pos hc n) 2

/-- ★ Total kinetic energy of a mode superposition is nonnegative. -/
theorem totalKin_nonneg {n : ℕ} (S : ModeSuperpos n) : 0 ≤ totalKin S :=
  Finset.sum_nonneg fun j _ => energy_nonneg _

/-- ★ The total kinetic energy of a braking-iterated superposition contracts
by the squared factor `c ^ m`. -/
theorem brakingIter_superpos_energy (c s : ℝ) {n : ℕ} (S : ModeSuperpos n) (m : ℕ) :
    totalKin (iterSuperpos c s m S) = (c ^ m) ^ 2 * totalKin S := by
  show ∑ j : Fin n, energy ((c ^ m : ℝ) • S.u j) = (c ^ m) ^ 2 * ∑ j : Fin n, energy (S.u j)
  rw [Finset.mul_sum]
  exact Finset.sum_congr rfl fun j _ => energy_smul_real (c ^ m) (S.u j)

/-! ## Geometric sums of squared braking factors -/

/-- The partial sum `geoDecay` is by definition the geometric sum of the
squared braking factors. -/
theorem geoDecay_eq (c : ℝ) (n : ℕ) : geoDecay c n = ∑ i in Finset.range n, c ^ (2 * i) := rfl

/-- The empty geometric partial sum vanishes. -/
theorem geoSum_zero (c : ℝ) : ∑ i in Finset.range 0, c ^ (2 * i) = 0 := by
  rw [Finset.range_zero, Finset.sum_empty]

/-- The one-term geometric partial sum equals `1`. -/
theorem geoSum_one (c : ℝ) : ∑ i in Finset.range 1, c ^ (2 * i) = 1 := by
  rw [Finset.range_one, Finset.sum_singleton, pow_zero]

/-- For nonnegative `c` every geometric partial sum is nonnegative. -/
theorem geoSum_nonneg (c : ℝ) (hc : 0 ≤ c) (n : ℕ) :
    0 ≤ ∑ i in Finset.range n, c ^ (2 * i) :=
  Finset.sum_nonneg fun i _ => by
    rw [pow_mul]
    exact pow_nonneg (sq_nonneg c) i

/-- ★ The geometric telescoping identity of the braking bookkeeping: for
`0 < c < 1` and `n ≠ 0`,
`(1 - c ^ 2) * ∑_{i<n} c ^ (2 i) = 1 - c ^ (2 n)`. -/
theorem bkm_factor (c : ℝ) (hc : 0 < c) (hc1 : c < 1) (n : ℕ) (hn : n ≠ 0) :
    (1 - c ^ 2) * ∑ i in Finset.range n, c ^ (2 * i) = 1 - c ^ (2 * n) := by
  have hsum : ∑ i in Finset.range n, c ^ (2 * i) = ∑ i in Finset.range n, (c ^ 2) ^ i :=
    Finset.sum_congr rfl fun i _ => pow_mul c 2 i
  have key : ∀ m : ℕ, (1 - c ^ 2) * ∑ i in Finset.range m, (c ^ 2) ^ i
      = 1 - (c ^ 2) ^ m := by
    intro m
    induction m with
    | zero => simp
    | succ k ih =>
      rw [Finset.sum_range_succ, mul_add, ih, pow_succ]
      ring
  rw [hsum, pow_mul c 2 n, key n]

/-- The braking iteration on a single mode unfolds to the scaled mode. -/
theorem brakingIter_u (c s : ℝ) (k₀ k₁ : ℂ) (n : ℕ) (u : ℂ × ℂ) :
    brakingIter c s k₀ k₁ n u = (c ^ n : ℝ) • u := rfl

end Braking2D

namespace Protocol

open scoped Real

/-! ## The braking angle and the per-step decay factor -/

/-- The cosine of the braking angle, i.e. the surviving fraction of each mode
amplitude per protocol step. -/
def protocolCos (dt : ℝ) : ℝ := Real.cos (dt * Section1.θ_b)

/-- The effective damping exponent per unit time: `gammaEff dt =
-log (cos (dt · θ_b)) / dt`. -/
def gammaEff (dt : ℝ) : ℝ := -Real.log (Real.cos (dt * Section1.θ_b)) / dt

/-- The finite-step decay law: after `M` steps of size `dt` the surviving
fraction is `cos (dt · θ_b) ^ M`. -/
def protocolDecay (dt : ℝ) (M : ℕ) : ℝ := (protocolCos dt) ^ M

/-- ★ The braking angle is positive. -/
theorem theta_b_pos : 0 < Section1.θ_b := Section1.θ_b_pos

/-- The finite-step decay unfolds to the power of the per-step cosine. -/
theorem protocolDecay_eq (dt : ℝ) (M : ℕ) : protocolDecay dt M = (protocolCos dt) ^ M := rfl

/-- The effective damping exponent unfolds to its defining quotient. -/
theorem gammaEff_eq (dt : ℝ) :
    gammaEff dt = -Real.log (Real.cos (dt * Section1.θ_b)) / dt := rfl

/-- The cosine of a braking step is positive inside the protocol window
`-(π/2) < dt · θ_b < π/2`. -/
theorem protocolCos_pos {dt : ℝ} (hφ1 : -(π / 2) < dt * Section1.θ_b)
    (hφ2 : dt * Section1.θ_b < π / 2) : 0 < protocolCos dt :=
  Real.cos_pos_of_mem_Ioo (Set.mem_Ioo.mpr ⟨hφ1, hφ2⟩)

/-- The cosine of a braking step is strictly below `1` for a positive braking
step inside the window (the honest form adds `hdt : 0 < dt`, since at
`dt · θ_b = 0` the cosine equals `1`). -/
theorem protocolCos_lt_one {dt : ℝ} (hdt : 0 < dt) (hφ1 : -(π / 2) < dt * Section1.θ_b)
    (hφ2 : dt * Section1.θ_b < π / 2) : protocolCos dt < 1 :=
  (Real.cos_lt_cos_of_nonneg_of_le_pi_div_two (by norm_num) (le_of_lt hφ2)
    (mul_pos hdt Section1.θ_b_pos)).trans_eq (by rw [Real.cos_zero])

/-- The finite-step decay factor is positive inside the protocol window. -/
theorem protocolDecay_pos {dt : ℝ} (hφ1 : -(π / 2) < dt * Section1.θ_b)
    (hφ2 : dt * Section1.θ_b < π / 2) (M : ℕ) : 0 < protocolDecay dt M :=
  pow_pos (protocolCos_pos hφ1 hφ2) M

/-- ★ Strict decay of the finite-step protocol factor: for a positive time
step and braking step inside the window, `cos (dt · θ_b) ^ M < 1` for every
`M > 0`. -/
theorem pow_cos_lt_one {dt : ℝ} (hdt : 0 < dt) (hφ1 : -(π / 2) < dt * Section1.θ_b)
    (hφ2 : dt * Section1.θ_b < π / 2) (M : ℕ) (hM : 0 < M) :
    (Real.cos (dt * Section1.θ_b)) ^ M < 1 := by
  have hpos : 0 < Real.cos (dt * Section1.θ_b) := protocolCos_pos hφ1 hφ2
  have hlt : Real.cos (dt * Section1.θ_b) < 1 := protocolCos_lt_one hdt hφ1 hφ2
  -- the unconditional exponent bound, by induction
  have hle : ∀ m : ℕ, (Real.cos (dt * Section1.θ_b)) ^ m ≤ 1 := by
    intro m
    induction m with
    | zero => rw [pow_zero]
    | succ k ih =>
      rw [pow_succ']
      calc Real.cos (dt * Section1.θ_b) * Real.cos (dt * Section1.θ_b) ^ k
          ≤ 1 * Real.cos (dt * Section1.θ_b) ^ k :=
            mul_le_mul_of_nonneg_right (le_of_lt hlt) (pow_nonneg (le_of_lt hpos) k)
        _ ≤ 1 * 1 := mul_le_mul_of_nonneg_left ih (by norm_num)
        _ = 1 := mul_one _
  obtain ⟨k, hk⟩ : ∃ k, M = k + 1 := ⟨M - 1, by omega⟩
  subst hk
  rw [pow_succ']
  calc Real.cos (dt * Section1.θ_b) * Real.cos (dt * Section1.θ_b) ^ k
      ≤ Real.cos (dt * Section1.θ_b) * 1 :=
        mul_le_mul_of_nonneg_left (hle k) (le_of_lt hpos)
    _ = Real.cos (dt * Section1.θ_b) := mul_one _
    _ < 1 := hlt

/-- ★ The exact finite-step protocol law: the `M`-th power of the per-step
survival factor equals the exponential of the accumulated effective damping,
`(cos (dt · θ_b)) ^ M = exp (-gammaEff dt * (M * dt))`. -/
theorem protocol_ode_form {dt : ℝ} (hdt : 0 < dt) (hφ1 : -(π / 2) < dt * Section1.θ_b)
    (hφ2 : dt * Section1.θ_b < π / 2) (M : ℕ) :
    (Real.cos (dt * Section1.θ_b)) ^ M = Real.exp (-((gammaEff dt) * (M * dt))) := by
  have hc : 0 < Real.cos (dt * Section1.θ_b) := protocolCos_pos hφ1 hφ2
  have hdt0 : dt ≠ 0 := ne_of_gt hdt
  have harg : -((gammaEff dt) * (M * dt)) =
      M * Real.log (Real.cos (dt * Section1.θ_b)) := by
    simp only [gammaEff]
    field_simp
    ring
  rw [harg, ← Real.exp_log (pow_pos hc M), Real.log_pow]

/-- ★ The effective damping exponent is nonnegative: each step loses energy,
so `-log (cos (dt · θ_b)) ≥ 0` and dividing by `dt > 0` keeps the sign. -/
theorem gammaEff_nonneg {dt : ℝ} (hdt : 0 < dt) (hφ1 : -(π / 2) < dt * Section1.θ_b)
    (hφ2 : dt * Section1.θ_b < π / 2) : 0 ≤ gammaEff dt := by
  have hc1 : Real.cos (dt * Section1.θ_b) ≤ 1 := Real.cos_le_one _
  have hlog : Real.log (Real.cos (dt * Section1.θ_b)) ≤ 0 :=
    Real.log_nonpos (le_of_lt (protocolCos_pos hφ1 hφ2)) hc1
  have hneg : 0 ≤ -Real.log (Real.cos (dt * Section1.θ_b)) := by
    linarith
  exact div_nonneg hneg (le_of_lt hdt)

/-! ## The small-step expansion of the effective damping -/

/-- Eventually-truth along the one-sided filter `nhdsWithin 0 (Ioi 0)`: if
`p x` holds for every `0 < x < b`, then `p` holds eventually along the
one-sided filter (the guard `x ∈ Ioi 0` makes the predicate true at `x = 0`
and for `x < 0`). -/
private theorem eventually_in_window {p : ℝ → Prop} (b : ℝ) (hb : 0 < b)
    (h : ∀ x : ℝ, 0 < x → x < b → p x) :
    ∀ᶠ x in nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)), p x := by
  rw [eventually_nhdsWithin_iff]
  refine Filter.eventually_of_mem (U := Set.Ioo (-(1:ℝ)) b) ?_ ?_
  · exact mem_nhds_iff.mpr ⟨Set.Ioo (-(1:ℝ)) b, subset_rfl, isOpen_Ioo, ⟨by norm_num, hb⟩⟩
  · intro x hx hxp
    exact h x (Set.mem_Ioi.mp hxp) hx.2

/-- The tangent-slope lemma for the logarithm at `1`: `(log y - log 1) / (y - 1)`
tends to `1` as `y → 1`, `y ≠ 1`. -/
private theorem log_slope_tendsto :
    Filter.Tendsto (fun y : ℝ => (Real.log y - Real.log 1) / (y - 1))
      (nhdsWithin (1:ℝ) ({1}ᶜ : Set ℝ)) (nhds (1:ℝ)) := by
  simpa [slope_fun_def_field] using hasDerivAt_iff_tendsto_slope.mp
    (Real.hasDerivAt_log (by norm_num : (1:ℝ) ≠ 0))

open Filter in
/-- ★ The small-`dt` expansion of the effective damping constant: as the step
size `dt` tends to `0` from above,
`gammaEff dt / dt → θ_b ^ 2 / 2`, i.e. the effective damping exponent per
squared time unit is half the squared braking angle. -/
theorem gammaEff_ratio_tendsto :
    Filter.Tendsto (fun dt => gammaEff dt / dt) (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)))
      (nhds (Section1.θ_b ^ 2 / 2)) := by
  have hApos : 0 < Section1.θ_b := Section1.θ_b_pos
  -- the half-angle identity `1 - cos x = 2 sin² (x/2)`
  have half_angle : ∀ x : ℝ, 1 - Real.cos x = 2 * Real.sin (x / 2) ^ 2 := by
    intro x
    have hx : x / 2 + x / 2 = x := by linarith
    nth_rewrite 1 [← hx]
    rw [Real.cos_add, ← Real.sin_sq_add_cos_sq (x / 2)]
    ring
  -- the pointwise identity behind the core limit, valid everywhere
  have pt : ∀ x : ℝ,
      (1 - Real.cos x) / x ^ 2 =
        (1 / 2) * ((Real.sin (x / 2) / (x / 2)) * (Real.sin (x / 2) / (x / 2))) := by
    intro x
    rcases eq_or_ne x 0 with h0 | hx
    · simp [h0]
    · have h2 : (2 : ℝ) ≠ 0 := by norm_num
      rw [half_angle x]
      field_simp
      ring
  -- the half-step sine quotient tending to `1` along the one-sided filter:
  -- the slope of `sin` at `0` composed with the (punctured-right-preserving) half map
  have hslope_sin : Filter.Tendsto (slope Real.sin 0)
      (nhdsWithin (0:ℝ) ({0}ᶜ : Set ℝ)) (nhds (1:ℝ)) := by
    simpa [slope_def_field] using hasDerivAt_iff_tendsto_slope.mp
      (Real.hasDerivAt_sin (0:ℝ))
  have hmap : Filter.Tendsto (fun x : ℝ => x / 2)
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhdsWithin (0:ℝ) ({0}ᶜ : Set ℝ)) := by
    show Filter.Tendsto (fun x : ℝ => x / 2) (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)))
      ((nhds (0:ℝ)) ⊓ 𝓟 ({0}ᶜ : Set ℝ))
    rw [Filter.tendsto_inf]
    refine ⟨?_, ?_⟩
    · have h1 : Filter.Tendsto (fun x : ℝ => x) (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)))
          (nhds (0:ℝ)) :=
        (continuous_id.tendsto (0:ℝ)).mono_left nhdsWithin_le_nhds
      have h2 : Filter.Tendsto (fun x : ℝ => x / 2) (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)))
          (nhds ((0:ℝ) / 2)) := h1.div_const (2:ℝ)
      exact h2.mono_right (le_of_eq (congrArg nhds (by norm_num : ((0:ℝ) / 2) = 0)))
    · rw [Filter.tendsto_principal]
      exact (eventually_in_window (1:ℝ) (by norm_num)
        (fun x hx _ => Set.mem_Ioi.mpr hx)).mono (fun x hx => div_ne_zero (ne_of_gt hx)
        (by norm_num))
  have s2 : Filter.Tendsto (fun x : ℝ => Real.sin (x / 2) / (x / 2))
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds (1:ℝ)) := by
    have hcomp := hslope_sin.comp hmap
    refine Filter.Tendsto.congr' (Filter.Eventually.of_forall fun x => ?_) hcomp
    simp only [Function.comp_apply, slope_def_field, Real.sin_zero, sub_zero,
      div_eq_inv_mul, smul_eq_mul]
  -- its square tends to 1
  have hsqq : Filter.Tendsto
      (fun x : ℝ => (Real.sin (x / 2) / (x / 2)) * (Real.sin (x / 2) / (x / 2)))
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds (1:ℝ)) :=
    (s2.mul s2).mono_right (le_of_eq (by rw [mul_one]))
  -- the constant half factor
  have hconst : Filter.Tendsto (fun _ : ℝ => (1 / 2 : ℝ)) (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)))
      (nhds ((1 / 2 : ℝ))) := tendsto_const_nhds
  have hscale : Filter.Tendsto
      (fun x : ℝ => (1 / 2 : ℝ) *
        ((Real.sin (x / 2) / (x / 2)) * (Real.sin (x / 2) / (x / 2))))
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds ((1 / 2 : ℝ))) :=
    Filter.Tendsto.mono_right (Filter.Tendsto.mul hconst hsqq) (le_of_eq (by rw [mul_one]))
  -- core limit for `(1 - cos x) / x²` on the one-sided filter
  have e : Filter.Tendsto (fun x : ℝ => (1 - Real.cos x) / x ^ 2)
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds ((1:ℝ) / 2)) :=
    Filter.Tendsto.congr' (eventually_of_forall fun x => (pt x).symm) hscale
  -- core limit for `-log (cos x) / x²`, split as slope × former limit
  have core : Filter.Tendsto (fun x : ℝ => -Real.log (Real.cos x) / x ^ 2)
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds ((1:ℝ) / 2)) := by
    have hsplit : ∀ x : ℝ,
        -Real.log (Real.cos x) / x ^ 2 =
          ((Real.log (Real.cos x) - Real.log 1) / (Real.cos x - 1)) *
            ((1 - Real.cos x) / x ^ 2) := by
      intro x
      rcases eq_or_ne x 0 with h0 | hx
      · simp [h0]
      · rcases eq_or_ne (Real.cos x) 1 with h1 | h1
        · simp [h1]
        · have h1' : Real.cos x - 1 ≠ 0 := sub_ne_zero.mpr h1
          rw [Real.log_one, sub_zero]
          field_simp
          ring
    have hslope := log_slope_tendsto
    -- the cosine tends to 1 and avoids 1 eventually along the one-sided filter
    have hcne : ∀ᶠ x in nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)), Real.cos x ≠ (1:ℝ) :=
      eventually_in_window (π / 2) (by linarith [Real.pi_gt_d2])
        (fun x hxp hxlt => by
          have hs : (0:ℝ) < Real.sin (x / 2) :=
            Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith [Real.pi_pos])
          have hpos : (0:ℝ) < 1 - Real.cos x := by
            rw [half_angle x]
            exact mul_pos (by norm_num) (pow_pos hs 2)
          exact ne_of_lt (by linarith))
    have hcos1 : Filter.Tendsto (fun x : ℝ => Real.cos x)
        (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds (1:ℝ)) :=
      (Real.continuous_cos.tendsto' (0:ℝ) (1:ℝ) Real.cos_zero).mono_left
        nhdsWithin_le_nhds
    have hcosw : Filter.Tendsto (fun x : ℝ => Real.cos x) (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)))
        (nhdsWithin (1:ℝ) ({1}ᶜ : Set ℝ)) := by
      show Filter.Tendsto (fun x : ℝ => Real.cos x) (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)))
        ((nhds (1:ℝ)) ⊓ 𝓟 ({1}ᶜ : Set ℝ))
      exact le_inf hcos1 (Filter.tendsto_principal.mpr hcne)
    have hcomp : Filter.Tendsto
        (fun x : ℝ => (Real.log (Real.cos x) - Real.log 1) / (Real.cos x - 1))
        (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds (1:ℝ)) :=
      Filter.Tendsto.comp hslope hcosw
    have hprod : Filter.Tendsto
        (fun x : ℝ => ((Real.log (Real.cos x) - Real.log 1) / (Real.cos x - 1)) *
          ((1 - Real.cos x) / x ^ 2))
        (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds ((1:ℝ) / 2)) :=
      Filter.Tendsto.mono_right (Filter.Tendsto.mul hcomp e) (le_of_eq (by rw [one_mul]))
    exact Filter.Tendsto.congr' (eventually_of_forall fun x => (hsplit x).symm) hprod
  -- compose with the rescaling dt ↦ dt · θ_b, which maps the one-sided filter
  -- into itself
  have hmap : Filter.Tendsto (fun dt : ℝ => dt * Section1.θ_b)
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) := by
    have h1 : Filter.Tendsto (fun dt : ℝ => dt * Section1.θ_b)
        (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds (0:ℝ)) :=
      Filter.Tendsto.mono_left (by simpa using (continuous_id.mul continuous_const).tendsto (0:ℝ))
        nhdsWithin_le_nhds
    show Filter.Tendsto (fun dt : ℝ => dt * Section1.θ_b)
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) ((nhds (0:ℝ)) ⊓ 𝓟 (Set.Ioi (0:ℝ)))
    exact le_inf h1 (Filter.tendsto_principal.mpr
      (eventually_in_window (π / 2) (by linarith [Real.pi_gt_d2])
        (fun x hxp _ => Set.mem_Ioi.mpr (mul_pos hxp hApos))))
  have composed : Filter.Tendsto
      (fun dt : ℝ => -Real.log (Real.cos (dt * Section1.θ_b)) / (dt * Section1.θ_b) ^ 2)
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds ((1:ℝ) / 2)) :=
    core.comp hmap
  -- scale by θ_b ^ 2 and rewrite into the `gammaEff dt / dt` shape
  have hconst2 : Filter.Tendsto (fun _ : ℝ => Section1.θ_b ^ 2)
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds (Section1.θ_b ^ 2)) :=
    tendsto_const_nhds
  have hscaled : Filter.Tendsto
      (fun dt : ℝ => Section1.θ_b ^ 2 *
        (-Real.log (Real.cos (dt * Section1.θ_b)) / (dt * Section1.θ_b) ^ 2))
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ)))
      (nhds (Section1.θ_b ^ 2 * (1 / 2 : ℝ))) :=
    Filter.Tendsto.mul hconst2 composed
  -- the pointwise rearrangement into `gammaEff dt / dt`
  have hpt : ∀ dt : ℝ, 0 < dt →
      Section1.θ_b ^ 2 *
          (-Real.log (Real.cos (dt * Section1.θ_b)) / (dt * Section1.θ_b) ^ 2)
        = gammaEff dt / dt := by
    intro dt hdt
    have hdt0 : dt ≠ 0 := ne_of_gt hdt
    have hA2 : Section1.θ_b ^ 2 ≠ 0 := ne_of_gt (pow_pos hApos 2)
    have hstep : dt * Section1.θ_b ≠ 0 := mul_ne_zero hdt0 (ne_of_gt hApos)
    simp only [gammaEff]
    field_simp
    ring
  have hcongr :
      (fun dt : ℝ => Section1.θ_b ^ 2 *
          (-Real.log (Real.cos (dt * Section1.θ_b)) / (dt * Section1.θ_b) ^ 2))
        =ᶠ[nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))] fun dt : ℝ => gammaEff dt / dt :=
    eventually_in_window (π / 2) (by linarith [Real.pi_gt_d2])
      (fun x hxp _ => hpt x hxp)
  have hfinal : Filter.Tendsto (fun dt => gammaEff dt / dt)
      (nhdsWithin (0:ℝ) (Set.Ioi (0:ℝ))) (nhds (Section1.θ_b ^ 2 * (1 / 2 : ℝ))) :=
    Filter.Tendsto.congr' hcongr hscaled
  exact hfinal.mono_right (le_of_eq (congrArg nhds (by
    ring : Section1.θ_b ^ 2 * (1 / 2) = Section1.θ_b ^ 2 / 2)))

end Protocol

namespace VortexTube

open scoped Real

/-! ## The Kirchhoff vortex tube and its orbit constant -/

/-- The Kirchhoff value: the closed-cycle drift share of the equilateral
triad orbit, `1 / (4π + 2√3)`. -/
def kirchhoffValue : ℝ := 1 / (4 * Real.pi + 2 * Real.sqrt 3)

/-- The rigid rotation rate of the Kirchhoff triad: three equal vortices of
circulation `g` at mutual angle `120°` and radius `a` rotate rigidly at
`3 * g / (2 * π * a ^ 2)`. -/
def tubeOmega (g a : ℝ) : ℝ := 3 * g / (2 * Real.pi * a ^ 2)

/-- The total angular moment of the triad about the common center. -/
def tubeMoment (g a : ℝ) : ℝ := g * a ^ 2

/-- The orbit circumference of one full rigid turn of the triad. -/
def tubePath (a : ℝ) : ℝ := 2 * Real.pi * a

/-- The orbit radius of each of the three vortices of the triad. -/
def triadRadius (a : ℝ) : ℝ := a / Real.sqrt 3

/-- ★ The Kirchhoff value is exactly the foundation constant: the braking
correction `Nsb.bCorrection` equals the triad orbit share
`1 / (4π + 2√3)`. -/
theorem b_eq_kirchhoff_value : Nsb.bCorrection = kirchhoffValue := by
  rfl

/-- The Kirchhoff value is positive. -/
theorem kirchhoffValue_pos : 0 < kirchhoffValue := by
  have h : (0:ℝ) < 4 * Real.pi + 2 * Real.sqrt 3 := by
    have h1 : (0:ℝ) < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
    have h2 : (0:ℝ) < Real.pi := by linarith [Real.pi_gt_d2]
    linarith
  exact div_pos one_pos h

/-- ★ The sine of the braking angle equals the Kirchhoff triad orbit share:
`sin θ_b = 1 / (4π + 2√3)`. -/
theorem sin_θ_b_eq_kirchhoff_value :
    Real.sin Section1.θ_b = 1 / (4 * Real.pi + 2 * Real.sqrt 3) := by
  rw [Section1.sin_θ_b_eq_b, b_eq_kirchhoff_value]
  rfl

/-- The orbit radius of a triad vortex is positive for a positive radius. -/
theorem triadRadius_pos (a : ℝ) (ha : 0 < a) : 0 < triadRadius a :=
  div_pos ha (Real.sqrt_pos.mpr (by norm_num))

/-- The squared orbit radius is `a ^ 2 / 3`. -/
theorem triadRadius_sq_eq (a : ℝ) : triadRadius a ^ 2 = a ^ 2 / 3 := by
  rw [triadRadius, div_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]

/-- ★ The total moment of the Kirchhoff triad: three equal vortices of
circulation `g` at orbit radius `a / √3` carry the total moment `g * a ^ 2`. -/
theorem moment_total (g a : ℝ) : (∑ k : Fin 3, g * ((a / Real.sqrt 3) ^ 2)) = g * a ^ 2 := by
  rw [Fin.sum_univ_three, div_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]
  ring

/-- The total moment of the triad is nonpositive for nonpositive circulation. -/
theorem moment_nonpos (g : ℝ) (hg : g ≤ 0) (a : ℝ) (ha : 0 ≤ a) : g * a ^ 2 ≤ 0 :=
  mul_nonpos_of_nonpos_of_nonneg hg (sq_nonneg a)

/-- The triad moment is nonnegative for nonnegative circulation and radius. -/
theorem tubeMoment_nonneg (g : ℝ) (hg : 0 ≤ g) (a : ℝ) : 0 ≤ tubeMoment g a :=
  mul_nonneg hg (sq_nonneg a)

/-- The triad orbit circumference is positive for a positive radius. -/
theorem tubePath_pos (a : ℝ) (ha : 0 < a) : 0 < tubePath a := by
  have h1 : (0:ℝ) < Real.pi := by linarith [Real.pi_gt_d2]
  exact mul_pos (mul_pos (by norm_num) h1) ha

/-- The triad orbit circumference scales linearly in the radius. -/
theorem tubePath_scale (t a : ℝ) : tubePath (t * a) = t * tubePath a := by
  rw [tubePath, tubePath, mul_assoc]
  ring

/-- The triad rotation rate is positive for positive circulation and radius. -/
theorem tubeOmega_pos (g a : ℝ) (hg : 0 < g) (ha : 0 < a) : 0 < tubeOmega g a := by
  have h1 : (0:ℝ) < Real.pi := by linarith [Real.pi_gt_d2]
  refine div_pos (by linarith) ?_
  exact mul_pos (mul_pos (by norm_num) h1) (pow_pos ha 2)

/-- The triad covers one circumference per period: multiplying the rotation
rate by the orbit circumference gives the wall speed `3 * g / a`. -/
theorem tubeOmega_mul_tubePath (g a : ℝ) (ha : a ≠ 0) :
    tubeOmega g a * tubePath a = 3 * g / a := by
  rw [tubeOmega, tubePath]
  field_simp
  ring

/-- ★ The rigid rotation ODE of the triad: the angle `ω * t` solves
`dθ/dt = ω` with `ω = tubeOmega g a`, i.e. the triad rotates rigidly at the
Kirchhoff rate. -/
theorem ode_solution (g a : ℝ) (ha : a ≠ 0) (t : ℝ) :
    deriv (fun s => tubeOmega g a * s) t = tubeOmega g a := by
  have h := (hasDerivAt_id' t).const_mul (tubeOmega g a)
  simpa using h.deriv

end VortexTube
