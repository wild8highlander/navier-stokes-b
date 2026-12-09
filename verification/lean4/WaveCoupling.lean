import Foundation
import Basic
import BrakingForm
import CaptureCycle
import Mathlib.Tactic

/-!
# Wave coupling: scope, chord algebra, drift readings, chain vs parallel

Formalization of the algebra behind Paper 3
(`papers/correction-b/derivation/wave_coupling.tex`) — the answer to the
December-2026 second review. This module carries the *exact* layer of four
review demands; the physical readings stay in the paper's honesty register
and are NOT formalized here (they are physics, not algebra):

* **the chord algebra of the triad on the orbit circle** (§1): with the triad
  rotation `ω = e^{2iπ/3}` of `CaptureCycle.triadRotation`, the three
  consecutive vertex-to-vertex chords sum to ZERO —
  `R(ω−1) + R(ω²−ω) + R(1−ω²) = 0`, equivalently `1+ω+ω² = 0` — so a (3,3)
  cycle has zero net displacement of the orbit centre: no drift, no braking
  (the first mechanism-internal argument against (3,3), never again only a
  post-factum selection by the measured constant). Two consecutive chords sum
  to `R(ω²−1)`: modulus exactly `√3·R`, real part `−3R/2`, imaginary part
  `−√3R/2` (argument −150°: the third vertex, "the other side of the trunk").
  The middle chord `ω²−ω = −√3·i·R` is PURELY VERTICAL — the charter's
  "up or down".
* **the three competing drift readings** (§2): in the orbit-centre reading of
  the review (R = displacement of the orbit centre per cycle; b = drift
  ratio = 1/(4π+2√3) = `bCorrection`), the per-cycle drift ratio is one of
  three exact, mutually exclusive values: T1 `b = 0.0624` (tangency: the
  orbit passes through the axis), T2 `√3·b = 0.108` (the two-chord
  displacement), T3 `(√3/2)·b = 0.054` (its vertical part). The theorem
  `drift_candidates_pairwise_ne` proves the three pairwise distinct; which
  one nature realizes is prediction P6 of Paper 3 (DNS tracers), NOT
  decidable by algebra.
* **chain vs parallel, pre-registered** (§3): the chain exponent is DERIVED
  from the dual time convention alone, `α = 1/(2+√3/π) ≈ 0.39195`
  (`chainAlpha`; Lean bounds `1/3 < α < 2/5`); the chain factor
  `cos^{αN}θ_b` strictly decays in N (`chain_decays_in_N`, `< 1` for N > 0),
  while the parallel (independent-braking) ensemble mean is `cos θ_b` for
  EVERY N (`parallel_independent_of_N`). The pre-registered chain test
  `C_S/C_S,Lilly = cos^{αN}θ_b` with N = L_coh/d measured independently is
  the physics input (Paper 3 §4, P5) — here only the exact algebra of the
  factor.
* **the coupling algebra** (§4): the U4 bridge conversion
  `ε = w³/(C_K^{3/2}k²)` (`fluxFromCK`), the reviewer's normalization
  `C_K = c_Γ²/(2π)^{10/3}` recorded as the exact algebraic inversion
  `c_Γ = (2π)^{5/3}√C_K` with its round-trip (`cGamma_roundtrip`) — status
  OPEN as a measurement (O1: the normalizing product is not yet fixed) —
  and the Biot–Savart side coupling `Γ/(2πd)` with its linearity marker
  (halving the distance doubles the speed).
* **one b: probe-invariance, uniqueness, stability** (§5): the three
  competing drift readings T1/T2/T3 are three exact PROBES of one constant —
  the probe ratios `T2/T1 = √3`, `T3/T1 = √3/2` are exact and `b` is
  recovered from every probe (`probe_invariance`); the family
  `b(r,c) = 1/(2πr+√3c)` carries one exact value per topology (equal value
  iff equal path, `bFamily_eq_iff_path_eq`), the equal-leg subfamily is
  harmonic `b(n,n) = b(1,1)/n` (`bFamily_harmonic`), the repository constant
  is the (2,2) member, the equal-leg values are pairwise distinct; relative
  perturbations of the geometry are DAMPED by the share of the changed part
  in the cycle path (`bFamily_stability_r/_c`; shares 0.784 / 0.216 at the
  base point); topology mixes stay inside the family span and the published
  mixes are exact rational multiples of the base constant, `+1/30` and
  `+1/15` (`mix1_eq_31_30`, `mix2_eq_16_15`) — the constant is ONE stable
  value, and every apparent multiplicity is an exact, determined probe
  normalization or topology label.

Status register: everything below is EXACT algebra over ℝ/ℂ from the same
definitions as `CaptureCycle.lean` (no new axioms; hypotheses are passed as
arguments). The physical claims attached to these numbers — vortical carriers
only, the pre-registered chain test, the drift measurement, the c_Γ
convention, the H-CK/H-CS placement question — are the hypotheses P5–P7,
O1, D-b of Paper 3 and are deliberately absent from this module.
-/

noncomputable section
open Real Nsb Section1 Protocol Braking2D CaptureCycle

namespace WaveCoupling

/-! Local helper lemmas: the corresponding computations are kept private in
`CaptureCycle`, so this module carries module-local copies (private, hence
outside the audited theorem census). -/

/-- The real part of the triad rotation `ω = −1/2 + i·√3/2`. -/
private theorem triadRotation_re : triadRotation.re = -(1:ℝ) / 2 := by
  simp [triadRotation, Complex.add_re, Complex.mul_re, Complex.I_re,
    Complex.ofReal_re]

/-- The imaginary part of the triad rotation. -/
private theorem triadRotation_im : triadRotation.im = Real.sqrt 3 / 2 := by
  simp [triadRotation, Complex.add_im, Complex.mul_im, Complex.I_im,
    Complex.ofReal_im]

/-- The orbit circumference unfolds to its defining product. -/
private theorem cyclePath_eq (R : ℝ) :
    cyclePath R = (4 * Real.pi + 2 * Real.sqrt 3) * R := rfl

/-- The exact per-step decrement is strictly positive (local copy: `0 < cos θ_b < 1`
makes `log cos θ_b < 0`). -/
private theorem gammaStep_pos : 0 < gammaStep := by
  have hpos : (0:ℝ) < 1 - Nsb.bCorrection ^ 2 := by
    rw [show (1:ℝ) - Nsb.bCorrection ^ 2
        = (1 - Nsb.bCorrection) * (1 + Nsb.bCorrection) from by ring]
    exact mul_pos (sub_pos.mpr Section1.b_lt_one) (by linarith [Section1.b_pos])
  have hlt : 1 - Nsb.bCorrection ^ 2 < 1 := by
    linarith [pow_pos Section1.b_pos 2]
  have hlog : Real.log (1 - Nsb.bCorrection ^ 2) < 0 := by
    have h := Real.log_lt_log hpos hlt
    rwa [Real.log_one] at h
  rw [CaptureCycle.gammaStep_eq]
  linarith

/-- The per-revolution decay law in the chain-factor shape: `cos θ_b^(e/(2+√3/π))
= exp(−e·γ_step/(2+√3/π))` (local restatement of `CaptureCycle.decay_eq_cos_rpow`
with the cycle time ratio unfolded). -/
private theorem decayFactor_eq_cos_rpow (e : ℝ) :
    Real.exp (-(e * gammaStep) / (2 + Real.sqrt 3 / Real.pi))
      = (Real.cos θ_b) ^ (e / (2 + Real.sqrt 3 / Real.pi)) := by
  have h := CaptureCycle.decay_eq_cos_rpow e
  rw [CaptureCycle.cycleGamma_eq] at h
  exact h

/-! ## 1. The chord algebra of the triad on the orbit circle (exact) -/

/-- The square of the triad rotation `ω² = e^{4iπ/3} = −1/2 − i·√3/2`:
real part. -/
theorem triadRotation_sq_re : (triadRotation ^ 2).re = -(1:ℝ) / 2 := by
  rw [pow_two, Complex.mul_re, triadRotation_re, triadRotation_im]
  have h3 : Real.sqrt 3 ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  linear_combination (-(1:ℝ) / 4) * h3

/-- The square of the triad rotation: imaginary part. -/
theorem triadRotation_sq_im : (triadRotation ^ 2).im = -Real.sqrt 3 / 2 := by
  rw [pow_two, Complex.mul_im, triadRotation_re, triadRotation_im]
  ring

/-- ★ The cube roots of unity identity: `ω² + ω + 1 = 0` for the triad
rotation `ω = e^{2iπ/3}`. Equivalently `1 + ω + ω² = 0` — the review's
identity, exact (the review quoted the 3e−16 floating-point residual; here
it is machine-exact by construction). -/
theorem omega_sq_add_omega_add_one_eq_zero :
    triadRotation ^ 2 + triadRotation + 1 = 0 := by
  have hr : (triadRotation ^ 2 + triadRotation + 1).re = 0 := by
    simp only [Complex.add_re, triadRotation_sq_re, triadRotation_re, Complex.one_re]
    ring
  have hi : (triadRotation ^ 2 + triadRotation + 1).im = 0 := by
    simp only [Complex.add_im, triadRotation_sq_im, triadRotation_im, Complex.one_im]
    ring
  exact Complex.ext (by rw [hr]; simp) (by rw [hi]; simp)

/-- The middle chord of the walk: from vertex `ω` to vertex `ω²`, the complex
segment `R·(ω²−ω)`. -/
def middleChord (R : ℝ) : ℂ := Complex.ofReal R * (triadRotation ^ 2 - triadRotation)

/-- The third chord: from vertex `ω²` back to vertex `1`, `R·(1−ω²)`. -/
def thirdChord (R : ℝ) : ℂ := Complex.ofReal R * (1 - triadRotation ^ 2)

/-- The net displacement of the TWO consecutive chords
`R(ω−1) + R(ω²−ω) = R·(ω²−1)` — the pair that replaces the closing third
chord. -/
def chordPairSum (R : ℝ) : ℂ := Complex.ofReal R * (triadRotation ^ 2 - 1)

/-- ★ The three consecutive chords telescope to ZERO: a (3,3) cycle — three
revolution legs, three crossings — has zero net displacement of the orbit
centre. In the drift reading (b = orbit-centre drift / particle speed) a
(3,3) cycle does not drift and therefore does not brake: the first
mechanism-internal argument against (3,3), independent of the measured
constant. -/
theorem three_chords_sum_zero (R : ℝ) :
    complexChord R + middleChord R + thirdChord R = 0 := by
  have hr : (complexChord R + middleChord R + thirdChord R).re = 0 := by
    simp only [complexChord, middleChord, thirdChord, Complex.add_re, Complex.mul_re,
      Complex.sub_re, Complex.one_re, triadRotation_re, triadRotation_sq_re,
      Complex.ofReal_re, Complex.ofReal_im, zero_mul, mul_zero, zero_add, add_zero,
      sub_zero]
    ring
  have hi : (complexChord R + middleChord R + thirdChord R).im = 0 := by
    simp only [complexChord, middleChord, thirdChord, Complex.add_im, Complex.mul_im,
      Complex.sub_im, Complex.one_im, triadRotation_im, triadRotation_sq_im,
      Complex.ofReal_im, Complex.ofReal_re, zero_mul, mul_zero, zero_add, add_zero,
      sub_zero]
    ring
  exact Complex.ext (by rw [hr]; simp) (by rw [hi]; simp)

/-- The two consecutive chords sum to the pair displacement
`R·(ω²−1)` (an exact ring identity). -/
theorem two_chords_add (R : ℝ) :
    complexChord R + middleChord R = chordPairSum R := by
  unfold complexChord middleChord chordPairSum
  ring

/-- Real part of the two-chord displacement: `−3R/2`. -/
theorem two_chords_re (R : ℝ) : (chordPairSum R).re = -3 / 2 * R := by
  unfold chordPairSum
  simp only [Complex.mul_re, Complex.sub_re, Complex.one_re, triadRotation_sq_re,
    Complex.ofReal_re, Complex.ofReal_im, zero_mul, mul_zero, zero_add, sub_zero]
  ring

/-- Imaginary part of the two-chord displacement: `−√3/2·R` — the axial
(axial-downward) component of the pair displacement. -/
theorem two_chords_im (R : ℝ) : (chordPairSum R).im = -Real.sqrt 3 / 2 * R := by
  unfold chordPairSum
  simp only [Complex.mul_im, Complex.sub_im, Complex.one_im, triadRotation_sq_im,
    Complex.ofReal_im, Complex.ofReal_re, zero_mul, mul_zero, zero_add, sub_zero]
  ring

/-- `|R(ω²−1)|² = 3R²`: the two-chord displacement squared over R² is 3. -/
theorem two_chords_normSq (R : ℝ) : Complex.normSq (chordPairSum R) = 3 * R ^ 2 := by
  rw [Complex.normSq_apply, two_chords_re, two_chords_im]
  linear_combination (R ^ 2 / 4) * Real.mul_self_sqrt (show (0:ℝ) ≤ 3 by norm_num)

/-- ★ The modulus of the two-chord displacement is EXACTLY `√3·R` — the same
length as one chord, and NOT the tangency shift `R` of the drift reading.
This is the precise form of the review's tension: the chords give `√3·R`,
the tangency gives `R`. -/
theorem two_chords_modulus (R : ℝ) (hR : 0 < R) :
    Real.sqrt (Complex.normSq (chordPairSum R)) = Real.sqrt 3 * R := by
  rw [two_chords_normSq R]
  have hsq : (Real.sqrt 3 * R) ^ 2 = 3 * R ^ 2 := by
    linear_combination R ^ 2 * Real.mul_self_sqrt (show (0:ℝ) ≤ 3 by norm_num)
  exact (Real.sqrt_eq_iff_eq_sq (mul_nonneg (by norm_num) (sq_nonneg R))
    (mul_nonneg (Real.sqrt_nonneg 3) (le_of_lt hR))).mpr hsq.symm

/-- ★ The middle chord is PURELY VERTICAL: `ω²−ω = −√3·i·R` — real part
machine-exact zero, imaginary part `−√3·R`. The charter's "up or down". -/
theorem middle_chord_pure_vertical (R : ℝ) :
    (middleChord R).re = 0 ∧ (middleChord R).im = -Real.sqrt 3 * R := by
  constructor
  · unfold middleChord
    simp only [Complex.mul_re, Complex.sub_re, triadRotation_sq_re, triadRotation_re,
      Complex.ofReal_re, Complex.ofReal_im, zero_mul, mul_zero, zero_add]
    ring
  · unfold middleChord
    simp only [Complex.mul_im, Complex.sub_im, triadRotation_sq_im, triadRotation_im,
      Complex.ofReal_im, Complex.ofReal_re, zero_mul, mul_zero, zero_add]
    ring

/-! ## 2. The three competing drift readings (exact, pairwise distinct) -/

/-- T1 — the repository reading: the drift ratio is the tangency value
`b = 1/(4π+2√3)` (the orbit centre displaced by exactly R per cycle so the
orbit passes through the trunk axis). -/
def driftTangency : ℝ := bCorrection

/-- T2 — the chord-sum reading: the drift ratio is the two-chord
displacement over the path, `√3·b = 0.108…`. -/
def driftChordSum : ℝ := Real.sqrt 3 * bCorrection

/-- T3 — the axial reading: the drift ratio is the vertical part of the
two-chord displacement over the path, `(√3/2)·b = 0.054…`. -/
def driftVertical : ℝ := Real.sqrt 3 / 2 * bCorrection

/-- The two-chord displacement measured as a share of the cycle path is
exactly T2: `√3·R/P = √3·b`. -/
theorem two_chords_drift_ratio (R : ℝ) (hR : 0 < R) :
    Real.sqrt (Complex.normSq (chordPairSum R)) / cyclePath R = driftChordSum := by
  have hP : cyclePath R = (4 * Real.pi + 2 * Real.sqrt 3) * R := cyclePath_eq R
  have hD0 : (4 * Real.pi + 2 * Real.sqrt 3) ≠ 0 := ne_of_gt (by positivity)
  rw [two_chords_modulus R hR, hP]
  unfold driftChordSum
  rw [VortexTube.b_eq_kirchhoff_value, VortexTube.kirchhoffValue]
  field_simp
  ring

/-- The vertical part of the two-chord displacement measured as a share of
the cycle path is exactly T3: `(√3/2)·R/P = (√3/2)·b`. -/
theorem vertical_drift_ratio (R : ℝ) (hR : 0 < R) :
    (-(chordPairSum R).im) / cyclePath R = driftVertical := by
  have hP : cyclePath R = (4 * Real.pi + 2 * Real.sqrt 3) * R := cyclePath_eq R
  have hD0 : (4 * Real.pi + 2 * Real.sqrt 3) ≠ 0 := ne_of_gt (by positivity)
  rw [two_chords_im, hP]
  unfold driftVertical
  rw [VortexTube.b_eq_kirchhoff_value, VortexTube.kirchhoffValue]
  field_simp
  ring

/-- ★ The three competing drift readings are pairwise distinct — one clean
measurement of the orbit-centre drift (P6 of Paper 3) separates them:
T2/T1 = √3, T3/T1 = √3/2. -/
theorem drift_candidates_pairwise_ne :
    driftChordSum ≠ driftTangency
      ∧ driftVertical ≠ driftTangency
      ∧ driftVertical ≠ driftChordSum := by
  have hsqrt3pos : (0:ℝ) < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
  have hsqrt3gt1 : (1:ℝ) < Real.sqrt 3 :=
    (Real.lt_sqrt (show (0:ℝ) ≤ 1 by norm_num)).mpr (by norm_num)
  have hsqrt3lt2 : Real.sqrt 3 < 2 :=
    (Real.sqrt_lt (show (0:ℝ) ≤ 3 by norm_num)
      (show (0:ℝ) ≤ 2 by norm_num)).mpr (by norm_num)
  refine ⟨?_, ?_, ?_⟩
  · -- T2 ≠ T1: √3·b > b strictly (b > 0, √3 > 1)
    intro h
    rw [driftChordSum, driftTangency] at h
    exact absurd h (by
      intro heq
      have hlt := mul_lt_mul_of_pos_right hsqrt3gt1 bCorrection_pos
      rw [one_mul] at hlt
      linarith)
  · -- T3 ≠ T1: (√3/2)·b < b strictly (b > 0, √3 < 2)
    intro h
    rw [driftVertical, driftTangency] at h
    have h1 : Real.sqrt 3 / 2 < 1 := by linarith
    have hlt : Real.sqrt 3 / 2 * bCorrection < bCorrection := by
      calc Real.sqrt 3 / 2 * bCorrection < 1 * bCorrection :=
          mul_lt_mul_of_pos_right h1 bCorrection_pos
        _ = bCorrection := by rw [one_mul]
    linarith
  · -- T3 ≠ T2: (√3/2)·b < √3·b strictly (b > 0, √3/2 < √3)
    intro h
    rw [driftVertical, driftChordSum] at h
    have h1 : Real.sqrt 3 / 2 < Real.sqrt 3 := by linarith
    have hlt : Real.sqrt 3 / 2 * bCorrection < Real.sqrt 3 * bCorrection :=
      mul_lt_mul_of_pos_right h1 bCorrection_pos
    linarith

/-! ## 3. Chain vs parallel: the derived exponent and the two factors -/

/-- ★ The DERIVED chain exponent: `α = 1/(2+√3/π) ≈ 0.39195` — per one
turnover period a link executes `T/T_cyc = 1/(2+√3/π)` capture cycles
(`T_cyc = (2+√3/π)·T`, the uniform transit of `CaptureCycle.transitTime_eq`).
Derived from the dual time convention ALONE: no flow data enter. -/
def chainAlpha : ℝ := 1 / (2 + Real.sqrt 3 / Real.pi)

/-- Record theorem: the exponent as fixed in the pre-registration. -/
theorem alpha_derived : chainAlpha = 1 / (2 + Real.sqrt 3 / Real.pi) := rfl

theorem chainAlpha_pos : 0 < chainAlpha := by
  rw [chainAlpha]
  positivity

/-- `α < 1`: one link brakes less than one cycle per turnover. -/
theorem chainAlpha_lt_one : chainAlpha < 1 := by
  have hπ : (0:ℝ) < Real.pi := Real.pi_pos
  have hs : (0:ℝ) < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
  have hquot : (0:ℝ) < Real.sqrt 3 / Real.pi := div_pos hs hπ
  have hD : (0:ℝ) < 2 + Real.sqrt 3 / Real.pi := by linarith
  have hgt : (1:ℝ) < 2 + Real.sqrt 3 / Real.pi := by linarith
  rw [chainAlpha]
  exact (div_lt_one hD).mpr hgt

/-- Numeric sanity of the derived exponent, lower bound: `α > 1/3`
(numerically α = 0.39195). -/
theorem chainAlpha_gt_third : (1:ℝ) / 3 < chainAlpha := by
  have hπ : (3:ℝ) < Real.pi := Real.pi_gt_three
  have hsqrt3lt2 : Real.sqrt 3 < 2 :=
    (Real.sqrt_lt (show (0:ℝ) ≤ 3 by norm_num)
      (show (0:ℝ) ≤ 2 by norm_num)).mpr (by norm_num)
  -- √3/π < 1 (indeed √3 < 2 < π)
  have h1 : Real.sqrt 3 / Real.pi < 1 := by
    rw [div_lt_one (by positivity)]
    linarith
  have hD : (2:ℝ) + Real.sqrt 3 / Real.pi < 3 := by linarith
  have hDpos : (0:ℝ) < 2 + Real.sqrt 3 / Real.pi := by positivity
  rw [chainAlpha]
  exact (one_div_lt_one_div (by norm_num : (0:ℝ) < 3) hDpos).mpr hD

/-- Numeric sanity, upper bound: `α < 2/5` (numerically α = 0.39195). -/
theorem chainAlpha_lt_two_fifths : chainAlpha < (2:ℝ) / 5 := by
  have hπ : Real.pi < (3.15:ℝ) := Real.pi_lt_d2
  have hs : (1.73 : ℝ) < Real.sqrt 3 :=
    (Real.lt_sqrt (show (0:ℝ) ≤ 1.73 by norm_num)).mpr (by norm_num)
  have h2s3 : (3.15:ℝ) < 2 * Real.sqrt 3 := by linarith
  have hgt : Real.pi < 2 * Real.sqrt 3 := by linarith
  -- √3/π > 1/2
  have h1 : (1:ℝ) / 2 < Real.sqrt 3 / Real.pi := by
    rw [lt_div_iff₀ (by positivity)]
    linarith
  have hD : (2:ℝ) + Real.sqrt 3 / Real.pi > 5 / 2 := by linarith
  have hDpos : (0:ℝ) < 2 + Real.sqrt 3 / Real.pi := by positivity
  rw [chainAlpha, lt_div_iff₀ (by norm_num : (0:ℝ) < 5)]
  rw [div_mul_eq_mul_div, one_mul]
  rw [div_lt_iff₀ hDpos]
  linarith

/-- The chain factor over `N` links per one turnover of the carrier:
`cos^{α·N}θ_b`. This is the exact factor of the pre-registered relation
`C_S/C_S,Lilly = cos^{αN}θ_b` (Paper 3, Postulate 3.2) — the physics input
(the independent measurement of `N = L_coh/d`) is NOT part of Lean. -/
def chainFactor (N : ℕ) : ℝ := (Real.cos θ_b) ^ (chainAlpha * (N:ℝ))

/-- Helper: `α·N = N/(2+√3/π)` exactly. -/
theorem chainAlpha_mul_nat (N : ℕ) :
    chainAlpha * (N:ℝ) = (N:ℝ) / (2 + Real.sqrt 3 / Real.pi) := by
  rw [chainAlpha]
  field_simp
  ring

/-- The chain factor in exponential form: `cos^{αN}θ_b =
exp(−N·γ_step/(2+√3/π))` — the exact composition of the per-revolution
conversion `decayFactor_eq_cos_rpow` with the cycle count. -/
theorem chainFactor_eq_exp (N : ℕ) :
    chainFactor N = Real.exp (-((N:ℝ) * gammaStep) / (2 + Real.sqrt 3 / Real.pi)) := by
  rw [chainFactor, chainAlpha_mul_nat, ← decayFactor_eq_cos_rpow]

/-- The chain factor is strictly below one for every nonempty chain:
`cos^{αN}θ_b < 1` for `N ≥ 1`. -/
theorem chainFactor_lt_one {N : ℕ} (hN : 0 < N) : chainFactor N < 1 := by
  rw [chainFactor_eq_exp N]
  have hγ : 0 < gammaStep := gammaStep_pos
  have hD : (0:ℝ) < 2 + Real.sqrt 3 / Real.pi := by positivity
  have hpos : (0:ℝ) < (N:ℝ) * gammaStep / (2 + Real.sqrt 3 / Real.pi) :=
    div_pos (mul_pos (by exact_mod_cast hN) hγ) hD
  have hneg : (-((N:ℝ) * gammaStep)) / (2 + Real.sqrt 3 / Real.pi) < 0 := by
    rw [neg_div]
    linarith
  exact Real.exp_lt_one_iff.mpr hneg

/-- ★ The chain factor strictly DECAYS in the link count: for `N < M` the
transmission through `M` links is strictly weaker than through `N`
(`γ_step > 0`, the per-cycle braking is real). This is the exact form of the
review's product table. -/
theorem chain_decays_in_N {N M : ℕ} (h : N < M) :
    chainFactor M < chainFactor N := by
  rw [chainFactor_eq_exp M, chainFactor_eq_exp N]
  have hγ : 0 < gammaStep := gammaStep_pos
  have hD : (0:ℝ) < 2 + Real.sqrt 3 / Real.pi := by positivity
  have h1 : (N:ℝ) * gammaStep < (M:ℝ) * gammaStep := by
    exact mul_lt_mul_of_pos_right (by exact_mod_cast h) hγ
  have h2 : (N:ℝ) * gammaStep / (2 + Real.sqrt 3 / Real.pi)
      < (M:ℝ) * gammaStep / (2 + Real.sqrt 3 / Real.pi) :=
    (div_lt_div_iff_of_pos_right hD).mpr h1
  have h3 : (-((M:ℝ) * gammaStep)) / (2 + Real.sqrt 3 / Real.pi)
      < (-((N:ℝ) * gammaStep)) / (2 + Real.sqrt 3 / Real.pi) := by
    rw [neg_div, neg_div]
    linarith
  exact Real.exp_lt_exp.mpr h3

/-- The PARALLEL factor: the ensemble mean of N independent vortices, each
braking by `cos θ_b` per cycle, is `cos θ_b` — for EVERY N. This is the
exact algebra behind the review's parallel column (≈ −0.2 % at any N): the
Biot–Savart side coupling superposes linearly, so independent braking gives
the arithmetic mean of the factors, not their product. -/
def parallelMean (_N : ℕ) : ℝ := Real.cos θ_b

/-- ★ The parallel reading is independent of N: the mean factor over N
vortices equals the mean factor over M vortices, identically. -/
theorem parallel_independent_of_N (N M : ℕ) : parallelMean N = parallelMean M := rfl

/-- The parallel factor IS the per-cycle factor `cos θ_b` (for any chain
length N the ensemble mean does not decay). -/
theorem parallelMean_eq (N : ℕ) : parallelMean N = Real.cos θ_b := rfl

/-! ## 4. The coupling algebra: bridge, c_Γ normalization, Biot–Savart -/

/-- The U4 triad-to-flux bridge conversion (as fixed in the review and in the
`triad_lab` theory document): the energy flux from the turnover rate `w` at
wavenumber `k` through the Kolmogorov constant `C_K`:
`ε = w³/(C_K^{3/2}·k²)`. -/
def fluxFromCK (CK k w : ℝ) : ℝ := w ^ 3 / (CK ^ ((3:ℝ) / 2) * k ^ 2)

/-- The reviewer's normalization recorded as exact algebra: `c_Γ =
(2π)^{5/3}·√C_K` — the inversion of `C_K = c_Γ²/(2π)^{10/3}`. As a
MEASUREMENT this stays OPEN (O1 of Paper 3): the normalizing product fixing
c_Γ as a dimensionless circulation is not yet fixed (the bare triad
benchmark `w/(Γ_tot k_a²) = 1/(8π³)` does not match under that reading). -/
def cGammaFromCK (CK : ℝ) : ℝ := (2 * Real.pi) ^ ((5:ℝ) / 3) * Real.sqrt CK

/-- `c_Γ > 0` for `C_K > 0`. -/
theorem cGammaFromCK_pos {CK : ℝ} (hCK : 0 < CK) : 0 < cGammaFromCK CK := by
  have hbase : (0:ℝ) < 2 * Real.pi := by linarith [Real.pi_gt_three]
  unfold cGammaFromCK
  exact mul_pos (Real.rpow_pos_of_pos hbase ((5:ℝ) / 3)) (Real.sqrt_pos.mpr hCK)

/-- ★ The round-trip: the inversion `c_Γ = (2π)^{5/3}√C_K` reproduces
`C_K = c_Γ²/(2π)^{10/3}` identically for every `c > 0` — the normalization
is self-consistent algebra; what it is NOT (yet) is a measurement (O1). -/
theorem cGamma_roundtrip (c : ℝ) (hc : 0 < c) :
    cGammaFromCK (c ^ 2 / (2 * Real.pi) ^ ((10:ℝ) / 3)) = c := by
  have hbase : (0:ℝ) < 2 * Real.pi := by linarith [Real.pi_gt_three]
  have hpowpos : (0:ℝ) ≤ (2 * Real.pi) ^ ((10:ℝ) / 3) :=
    Real.rpow_nonneg (le_of_lt hbase) ((10:ℝ) / 3)
  have hfifthpos : (0:ℝ) ≤ (2 * Real.pi) ^ ((5:ℝ) / 3) :=
    Real.rpow_nonneg (le_of_lt hbase) ((5:ℝ) / 3)
  have hpowsq : ((2 * Real.pi) ^ ((5:ℝ) / 3)) ^ 2 = (2 * Real.pi) ^ ((10:ℝ) / 3) := by
    have hs2 : (2 * Real.pi) ^ ((5:ℝ) / 3 + (5:ℝ) / 3)
        = (2 * Real.pi) ^ ((5:ℝ) / 3) * (2 * Real.pi) ^ ((5:ℝ) / 3) :=
      Real.rpow_add hbase _ _
    rw [pow_two, ← hs2]
    congr 1
    norm_num
  have hsqrtX : Real.sqrt ((2 * Real.pi) ^ ((10:ℝ) / 3))
      = (2 * Real.pi) ^ ((5:ℝ) / 3) :=
    (Real.sqrt_eq_iff_eq_sq hpowpos hfifthpos).mpr hpowsq.symm
  have hfifthne : (2 * Real.pi) ^ ((5:ℝ) / 3) ≠ 0 :=
    ne_of_gt (Real.rpow_pos_of_pos hbase ((5:ℝ) / 3))
  unfold cGammaFromCK
  rw [Real.sqrt_div (sq_nonneg c), Real.sqrt_sq hc.le, hsqrtX]
  field_simp

/-- The Biot–Savart side coupling: the speed induced at distance `d` by a
line vortex of circulation `Γ` is `Γ/(2πd)`. -/
def bioSavartSpeed (G d : ℝ) : ℝ := G / (2 * Real.pi * d)

/-- The induced speed is positive for positive circulation and distance. -/
theorem bioSavart_pos {G d : ℝ} (hG : 0 < G) (hd : 0 < d) : 0 < bioSavartSpeed G d := by
  unfold bioSavartSpeed
  exact div_pos hG (by positivity)

/-- The linearity marker of the side coupling: halving the distance doubles
the induced speed — the coupling is algebraically linear in `1/d`
(Biot–Savart), NOT multiplicative: this is why parallel vortices superpose
as a mean (§3) rather than as a product. -/
theorem bioSavart_halving {G d : ℝ} (_hd : d ≠ 0) :
    bioSavartSpeed G (2 * d) = bioSavartSpeed G d / 2 := by
  unfold bioSavartSpeed
  rw [div_div]
  ring

/-! ## 5. One `b`: probe-invariance, family uniqueness, and stability -/

/-- The `b(r,c)` family of Paper 3 §7: one exact value per topology
`(r,c)` = (revolution legs, crossings) of the capture cycle. -/
def bFamily (r c : ℝ) : ℝ := 1 / (2 * Real.pi * r + Real.sqrt 3 * c)

/-- The family is well-defined: `b(r,c) > 0` for positive legs and crossings. -/
theorem bFamily_pos {r c : ℝ} (hr : 0 < r) (hc : 0 < c) : 0 < bFamily r c := by
  unfold bFamily
  positivity

/-- ★ Uniqueness within the family: two topologies carry the same value IFF
they have the same cycle path `2πr + √3·c`. In particular each topology
`(r,c)` holds exactly ONE value — the family is a relabeling of paths, not
an ambiguity of the constant. -/
theorem bFamily_eq_iff_path_eq {r r' c c' : ℝ} (hr : 0 < r) (hc : 0 < c)
    (hr' : 0 < r') (hc' : 0 < c') :
    bFamily r c = bFamily r' c' ↔
      2 * Real.pi * r + Real.sqrt 3 * c = 2 * Real.pi * r' + Real.sqrt 3 * c' := by
  have h1 : (0:ℝ) < 2 * Real.pi * r + Real.sqrt 3 * c := by positivity
  have h2 : (0:ℝ) < 2 * Real.pi * r' + Real.sqrt 3 * c' := by positivity
  have hD0 : (2 * Real.pi * r + Real.sqrt 3 * c) ≠ 0 := ne_of_gt h1
  have hD0' : (2 * Real.pi * r' + Real.sqrt 3 * c') ≠ 0 := ne_of_gt h2
  unfold bFamily
  constructor
  · intro h
    field_simp at h ⊢
    linarith
  · intro h
    field_simp at h ⊢
    try linarith

/-- ★ The equal-leg subfamily is HARMONIC: `b(n,n) = b(1,1)/n` — the legs
divide the whole cycle path by `n`. -/
theorem bFamily_harmonic {n : ℝ} (hn : 0 < n) :
    bFamily n n = bFamily 1 1 / n := by
  have hD : (0:ℝ) < 2 * Real.pi + Real.sqrt 3 := by positivity
  unfold bFamily
  field_simp
  ring

/-- Corollary: the repository constant IS the (2,2) member —
`b(2,2) = bCorrection = 1/(4π+2√3)`, the minimal closed cycle of
`CaptureCycle` (its decomposition uniqueness is proved there; the family
adds resolution, it does not move the constant). -/
theorem bFamily_two_two_eq_bCorrection : bFamily 2 2 = bCorrection := by
  have hD : (0:ℝ) < 4 * Real.pi + 2 * Real.sqrt 3 := by positivity
  unfold bFamily
  rw [VortexTube.b_eq_kirchhoff_value]
  unfold VortexTube.kirchhoffValue
  ring

/-- ★ The equal-leg values are pairwise distinct — each topology has its own
exact value, no two coincide: 0.1248, 0.0624, 0.0416. -/
theorem bFamily_equal_legs_distinct :
    bFamily 1 1 ≠ bFamily 2 2 ∧ bFamily 2 2 ≠ bFamily 3 3
      ∧ bFamily 1 1 ≠ bFamily 3 3 := by
  have h2 : bFamily 2 2 = bFamily 1 1 / 2 := bFamily_harmonic (by norm_num)
  have h3 : bFamily 3 3 = bFamily 1 1 / 3 := bFamily_harmonic (by norm_num)
  have hpos : (0:ℝ) < bFamily 1 1 := bFamily_pos (by norm_num) (by norm_num)
  refine ⟨?_, ?_, ?_⟩
  · intro h; rw [h2] at h; field_simp at h; try linarith
  · intro h; rw [h2, h3] at h; field_simp at h; try linarith
  · intro h; rw [h3] at h; field_simp at h; try linarith

/-- ★ PROBE INVARIANCE — the exact answer to "is `b` one value, not several
different ones?". The three competing drift readings T1/T2/T3 are three
PROBES of ONE constant, not three constants: each reading is the same `b`
times an exact known factor (the part of the displacement the measurement
reads) — T1 = b (tangency), T2 = √3·b (chord sum), T3 = (√3/2)·b (axial
part). Hence `b` is recovered from every probe exactly, and the probe
ratios T2/T1 = √3, T3/T1 = √3/2 are exact internal consistency checks: a
measurement violating them refutes the chord algebra, NOT the value of b.
The multiplicity proved in `drift_candidates_pairwise_ne` is the
multiplicity of the probe normalizations — the constant underneath is one
and the same. -/
theorem probe_invariance :
    driftTangency = driftChordSum / Real.sqrt 3
      ∧ driftTangency = driftVertical / (Real.sqrt 3 / 2)
      ∧ driftChordSum / driftTangency = Real.sqrt 3
      ∧ driftVertical / driftTangency = Real.sqrt 3 / 2 := by
  have hs : (0:ℝ) < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
  have hb : (0:ℝ) < bCorrection := bCorrection_pos
  refine ⟨?_, ?_, ?_, ?_⟩
  · unfold driftChordSum driftTangency; field_simp
  · unfold driftVertical driftTangency; field_simp
  · unfold driftChordSum driftTangency; field_simp; try ring
  · unfold driftVertical driftTangency; field_simp; try ring

/-- General damping lemma: rescaling a positive quantity as `q ↦ q/(1+x)`
with `0 < x < ε` changes it by strictly less than the relative `ε`. -/
theorem abs_rescale_lt {q x ε : ℝ} (hq : 0 < q) (hx : 0 < x) (hxe : x < ε) :
    |q / (1 + x) - q| < q * ε := by
  have h1x : (0:ℝ) < 1 + x := by linarith
  have hε : (0:ℝ) < ε := by linarith
  have hlt : q / (1 + x) < q := by
    rw [div_lt_iff₀ h1x]
    nlinarith
  have hneg : q / (1 + x) - q < 0 := by linarith
  have hexp : -(q / (1 + x) - q) = q * x / (1 + x) := by
    field_simp
    ring
  have hεx : (0:ℝ) < ε - x := by linarith
  have hstep1 : q * x < q * ε := by nlinarith [mul_pos hq hεx]
  have hstep2 : (0:ℝ) < q * ε * x := mul_pos (mul_pos hq hε) hx
  have hkey : q * x / (1 + x) < q * ε := by
    have hexp2 : q * ε * (1 + x) = q * ε + q * ε * x := by ring
    rw [div_lt_iff₀ h1x, hexp2]
    linarith
  rw [abs_of_neg hneg, hexp]
  exact hkey

/-- ★ The exact perturbation identity (legs): perturbing the leg count `r`
by a relative `ε` rescales `b` through the SHARE of the `r`-part in the
cycle path:
`b(r(1+ε),c) = b(r,c)/(1 + ε·2πr/(2πr+√3c))`. -/
theorem bFamily_perturb_r (r c ε : ℝ) (hr : 0 < r) (hc : 0 < c) (hε : 0 < ε) :
    bFamily (r * (1 + ε)) c
      = bFamily r c
          / (1 + ε * (2 * Real.pi * r) / (2 * Real.pi * r + Real.sqrt 3 * c)) := by
  have hD : (0:ℝ) < 2 * Real.pi * r + Real.sqrt 3 * c := by positivity
  have h1 : (0:ℝ)
      < 1 + ε * (2 * Real.pi * r) / (2 * Real.pi * r + Real.sqrt 3 * c) := by
    positivity
  unfold bFamily
  field_simp
  ring

/-- The exact perturbation identity (crossings): same statement for the
crossing count `c`, through the share of the `√3·c`-part in the path. -/
theorem bFamily_perturb_c (r c ε : ℝ) (hr : 0 < r) (hc : 0 < c) (hε : 0 < ε) :
    bFamily r (c * (1 + ε))
      = bFamily r c
          / (1 + ε * (Real.sqrt 3 * c) / (2 * Real.pi * r + Real.sqrt 3 * c)) := by
  have hD : (0:ℝ) < 2 * Real.pi * r + Real.sqrt 3 * c := by positivity
  have h1 : (0:ℝ)
      < 1 + ε * (Real.sqrt 3 * c) / (2 * Real.pi * r + Real.sqrt 3 * c) := by
    positivity
  unfold bFamily
  field_simp
  ring

/-- ★ STABILITY (legs): the relative change of `b` under a relative
perturbation of the leg count is strictly LESS than the relative
perturbation itself — the share `2πr/(2πr+√3c) < 1` damps the noise. At the
base point the share is `4π/(4π+2√3) = 0.784`: a 1 % error in `r` moves `b`
by at most 0.784 %. The constant is a contraction of its geometry —
parameter noise is damped, never amplified. -/
theorem bFamily_stability_r (r c ε : ℝ) (hr : 0 < r) (hc : 0 < c) (hε : 0 < ε) :
    |bFamily (r * (1 + ε)) c - bFamily r c| < bFamily r c * ε := by
  have hD : (0:ℝ) < 2 * Real.pi * r + Real.sqrt 3 * c := by positivity
  have hs3c : (0:ℝ) < Real.sqrt 3 * c := by positivity
  have h1 : (2 * Real.pi * r) / (2 * Real.pi * r + Real.sqrt 3 * c) < 1 := by
    rw [div_lt_one hD]
    linarith
  have hx_lt : ε * (2 * Real.pi * r) / (2 * Real.pi * r + Real.sqrt 3 * c) < ε := by
    rw [mul_div_assoc]
    simpa using mul_lt_mul_of_pos_left h1 hε
  rw [bFamily_perturb_r r c ε hr hc hε]
  exact abs_rescale_lt (bFamily_pos hr hc) (by positivity) hx_lt

/-- ★ STABILITY (crossings): same damping for the crossing count — the
share `√3c/(2πr+√3c) < 1` is `0.216` at the base point: a 1 % error in `c`
moves `b` by at most 0.216 %. -/
theorem bFamily_stability_c (r c ε : ℝ) (hr : 0 < r) (hc : 0 < c) (hε : 0 < ε) :
    |bFamily r (c * (1 + ε)) - bFamily r c| < bFamily r c * ε := by
  have hD : (0:ℝ) < 2 * Real.pi * r + Real.sqrt 3 * c := by positivity
  have hπr : (0:ℝ) < 2 * Real.pi * r := by positivity
  have h1 : (Real.sqrt 3 * c) / (2 * Real.pi * r + Real.sqrt 3 * c) < 1 := by
    rw [div_lt_one hD]
    linarith
  have hx_lt : ε * (Real.sqrt 3 * c) / (2 * Real.pi * r + Real.sqrt 3 * c) < ε := by
    rw [mul_div_assoc]
    simpa using mul_lt_mul_of_pos_left h1 hε
  rw [bFamily_perturb_c r c ε hr hc hε]
  exact abs_rescale_lt (bFamily_pos hr hc) (by positivity) hx_lt

/-- Boundedness of the mix: for weights `w ∈ [0,1]` the two-topology
effective value stays between the two family members — a mix can never
leave the family span. -/
theorem mix_in_bounds {b1 b2 w : ℝ} (h12 : b1 ≤ b2) (hw0 : 0 ≤ w) (hw1 : w ≤ 1) :
    b1 ≤ w * b1 + (1 - w) * b2 ∧ w * b1 + (1 - w) * b2 ≤ b2 := by
  constructor
  · have h : w * b1 + (1 - w) * b2 - b1 = (1 - w) * (b2 - b1) := by ring
    have h2 : 0 ≤ (1 - w) * (b2 - b1) := mul_nonneg (by linarith) (by linarith)
    linarith
  · have h : b2 - (w * b1 + (1 - w) * b2) = w * (b2 - b1) := by ring
    have h2 : 0 ≤ w * (b2 - b1) := mul_nonneg (by linarith) (by linarith)
    linarith

/-- ★ The published topology mix (0.7, 0.2, 0.1) over {(2,2),(3,3),(1,1)}
is an EXACT rational multiple of the base constant: `(31/30)·b(2,2)` — the
deviation `+1/30 = +3.33 %` is a determined rational function of the
weights, not a scatter. -/
theorem mix1_eq_31_30 :
    (7:ℝ) / 10 * bFamily 2 2 + (2:ℝ) / 10 * bFamily 3 3 + (1:ℝ) / 10 * bFamily 1 1
      = (31:ℝ) / 30 * bFamily 2 2 := by
  have h22 : bFamily 2 2 = bFamily 1 1 / 2 := bFamily_harmonic (by norm_num)
  have h33 : bFamily 3 3 = bFamily 1 1 / 3 := bFamily_harmonic (by norm_num)
  rw [h22, h33]
  field_simp
  ring

/-- ★ The published topology mix (0.4, 0.4, 0.2) is `(16/15)·b(2,2)` — the
deviation `+1/15 = +6.67 %` is exact, same mechanism. -/
theorem mix2_eq_16_15 :
    (4:ℝ) / 10 * bFamily 2 2 + (4:ℝ) / 10 * bFamily 3 3 + (2:ℝ) / 10 * bFamily 1 1
      = (16:ℝ) / 15 * bFamily 2 2 := by
  have h22 : bFamily 2 2 = bFamily 1 1 / 2 := bFamily_harmonic (by norm_num)
  have h33 : bFamily 3 3 = bFamily 1 1 / 3 := bFamily_harmonic (by norm_num)
  rw [h22, h33]
  field_simp
  ring

/-- The published mixes stay inside the family span:
`b(3,3) ≤ mix ≤ b(1,1)` for both. -/
theorem mix1_in_family_bounds :
    bFamily 3 3 ≤ (7:ℝ) / 10 * bFamily 2 2 + (2:ℝ) / 10 * bFamily 3 3
        + (1:ℝ) / 10 * bFamily 1 1
      ∧ (7:ℝ) / 10 * bFamily 2 2 + (2:ℝ) / 10 * bFamily 3 3
          + (1:ℝ) / 10 * bFamily 1 1 ≤ bFamily 1 1 := by
  have h22 : bFamily 2 2 = bFamily 1 1 / 2 := bFamily_harmonic (by norm_num)
  have h33 : bFamily 3 3 = bFamily 1 1 / 3 := bFamily_harmonic (by norm_num)
  have hpos : (0:ℝ) < bFamily 1 1 := bFamily_pos (by norm_num) (by norm_num)
  rw [h22, h33]
  constructor <;> linarith

/-- The single constant is the pure case: weight 1 on (2,2) returns exactly
the repository constant — the family adds resolution, not ambiguity. -/
theorem mix_pure_two_two :
    (0:ℝ) * bFamily 3 3 + 0 * bFamily 1 1 + 1 * bFamily 2 2 = bFamily 2 2 := by
  ring

/-! ## 6. Status register: what is and is not proved here -/

/-!
**Exact (proved above).** The cube-roots identity `ω²+ω+1 = 0`; the zero net
displacement of the three consecutive chords (the (3,3) cycle does not drift
and, in the drift reading, does not brake); the two-chord displacement
`R(ω²−1)` with modulus exactly `√3·R`, real part `−3R/2`, imaginary part
`−√3R/2`; the purely vertical middle chord `ω²−ω = −√3·i·R`; the two-chord
and vertical drift ratios `√3·b` and `(√3/2)·b` as exact shares of the cycle
path; the pairwise distinctness of the three competing drift readings T1/T2/T3;
**the probe invariance of the readings** — T2/T1 = √3, T3/T1 = √3/2 exactly
with `b` recovered from every probe (`probe_invariance`): the three readings
are three PROBES of one constant, not three constants;
the derived chain exponent `α = 1/(2+√3/π)` with the exact bounds
`1/3 < α < 2/5`; the strict decay of the chain factor `cos^{αN}θ_b` in N
(`< 1` for N ≥ 1) against the N-independence of the parallel mean; the
bridge conversion `ε = w³/(C_K^{3/2}k²)`; the exact round-trip of the
reviewer's normalization `c_Γ = (2π)^{5/3}√C_K`; the Biot–Savart side
coupling `Γ/(2πd)` with its halving linearity marker;
**the uniqueness and stability of the family value** — equal value iff equal
cycle path (`bFamily_eq_iff_path_eq`), the harmonic equal-leg subfamily
`b(n,n) = b(1,1)/n` with the (2,2) member equal to the repository constant
(`bFamily_two_two_eq_bCorrection`) and pairwise-distinct equal-leg values;
the exact perturbation identity (`bFamily_perturb_r/_c`) with the damping
bound — the relative change of `b` is strictly less than the relative change
of the input (`bFamily_stability_r/_c`, shares 0.784 / 0.216 at the base
point); the boundedness of topology mixes (`mix_in_bounds`) and the EXACT
mix deviations `+1/30` and `+1/15` (`mix1_eq_31_30`, `mix2_eq_16_15`) with
the pure (2,2) case returning the constant (`mix_pure_two_two`).

**Registered (physics, NOT formalized here).** The vortical-carrier scope
(breaking-wave barrel, Langmuir cells); the pre-registered chain test
`C_S/C_S,Lilly = cos^{αN}θ_b` with `N = L_coh/d` measured independently (P5);
the drift-ratio measurement separating T1 = 0.0624, T2 = 0.108, T3 = 0.054
(P6) — the measurement selects the displacement CHANNEL, the exact probe
ratios √3 and √3/2 of `probe_invariance` serve as internal consistency
checks, a violation refutes the chord algebra and not the value of `b` —
with its caveats (perturbed trunk required — stationary-triad orbits
are closed in the co-rotating frame; the drift belongs to the tracer orbit
centre, not to the rigid triad of `LagrangeScrew.lean`); the topology-mix
signature `b_eff(flow) = Σ w_j·b(r_j,c_j)` (P7; per the exact mixes the
deviations +1/30 and +1/15 are determined predictions, and the pure (2,2)
case is the repository constant); the OPEN convention item O1
for `c_Γ` as a measured dimensionless circulation (the bare triad benchmark
`w/(Γ_tot k_a²) = 1/(8π³)` does not match `(2π)^{5/3}√C_K` under that
reading); the OPEN placement question (H-CK vs H-CS) with its discriminator
D-b (the Version-A exponents ±1 vs ∓3/4 channels, the amplified-b b-scan).
-/

end WaveCoupling
