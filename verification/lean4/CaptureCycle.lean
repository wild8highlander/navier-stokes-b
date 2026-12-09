/-
Copyright (c) 2026 the navier-stokes-b formalization project.
Released under the Apache 2.0 license as described in the repository LICENSE.
-/
import Mathlib
import Foundation
import Basic
import BrakingForm

/-!
# CaptureCycle — the capture cycle and the triad geometry of the b correction

This module reconstructs the capture-cycle layer of the 2D program.  The
master constant `Nsb.bCorrection = 1 / (4π + 2√3) ≈ 0.06238` is recovered
geometrically three times, each giving an independent honest reading of the
same number, and each carried by its own audited theorem.

* as the **capture share** of one braking orbit: the braking angle `θ_b`
  satisfies `sin θ_b = R / cyclePath R` with orbit circumference
  `cyclePath R = (4π + 2√3) · R`, so the captured fraction of the orbit path
  equals the correction constant exactly (`b_eq_capture_share`,
  `sin_θ_b_eq_capture_share`).  Since the share is a ratio of path lengths,
  the reading is scale invariant: the theorem holds for every positive orbit
  radius `R`, and `cyclePath_scale` records the linear scaling of the path.
* as the **(2,2) member of the topology family**: the orbit number
  `cycleTopo r c = 2π · r + √3 · c` takes the path value `4π + 2√3` only at
  `r = c = 2` — the uniqueness is forced by the irrationality of `π²`
  (`cycle_topo_unique`; the README snippet abbreviated the right-hand side to
  `bCorrection`, the corrected honest statement uses the path value
  `4π + 2√3` directly, see the docstring).  The auxiliary lemmas
  `cycleTopo_zero`, `cycleTopo_two_two`, `cycleTopo_pos` and
  `cycleTopo_double_r` map the arithmetic behavior of the orbit number that
  the uniqueness proof leans on.
* as the **radius vector of the braking unit**: the per-cycle rotation
  `brakingUnit = cos θ_b + i · sin θ_b` has real part
  `√(P² − 1) / P` and imaginary part `1 / P` with `P = 4π + 2√3`
  (`brakingUnit_eq_radius_vector`), i.e. the unit vector whose transverse
  coordinate is the orbit share.  Its unit length is recorded separately
  (`brakingUnit_normSq_one`), and because of it the braking rotation is
  unitary on Leray modes (`brakingUnit_rot_preserves_energy`, composing with
  `Braking2D.rot_energy` from the braking layer).

The damping bookkeeping of one capture cycle is also proved here.  The exact
logarithmic decrement per step `gammaStep = -log cos θ_b` equals
`-log (1 − b²) / 2` (`gammaStep_eq`) — the logarithmic counterpart of the
linearized (first-order) decrement `cycleDecrement = 1 − cos θ_b`, which is
the radius shortfall `(P − √(P² − 1)) / P`
(`cycleDecrement_eq_radius_shortfall`).  Both are positive
(`cycleDecrement_pos`, `gammaStep_nonneg`), so a capture cycle only loses
energy.  The per-revolution decay exponent satisfies
`exp (cycleGamma e) = cos θ_b ^ (e / cycleTimeRatio)`
(`decay_eq_cos_rpow`) with `cycleTimeRatio = 2 + √3/π > 2`
(`cycleTimeRatio_gt_two`): one capture cycle is more than two revolutions
long, and a per-cycle exponent `e` corresponds to the per-revolution exponent
`perRevExponent e = e / cycleTimeRatio`.

The ratio bookkeeping of the cycle is rounded off by the star and eta ratios:
`kStarRatio = (1 − b²) ^ (3/8)` and `etaRatio = cos θ_b ^ (-3/4)` are
exact reciprocals (`kStar_eta_product`) because `1 − b² = cos² θ_b` turns the
star ratio into `cos θ_b ^ (3/4)`; the epsilon ratio
`epsRatio = cos θ_b ^ 3` is the triple contraction of the cycle.

The triad algebra is kept local to this module: `triadRotation =
-1/2 + i · √3/2` is the (counter-clockwise) third root of unity, and the
chord `complexChord R = R · (triadRotation − 1)` of the equilateral triangle
inscribed at radius `R` has squared modulus `3 · R²`
(`complexChord_normSq`, `chordLength_eq`, `chordSum_eq`, `chordAngle_eq`),
while `chordShare_ne_b` records that the chord geometry is not degenerate
against the revolution path.  This copy is deliberately independent of the
`WaveCoupling` module, which carries its own constant.

Vorticity decays across capture cycles by the same braking factor as in
`BrakingForm`: the `n`-th capture cycle applies the braking iteration with
`c = cos θ_b`, giving `Ω_n = Ω₀ · cosⁿ θ_b` (`vort_decay_capture_cycles`).

All statements are honest: every hypothesis the README dropped (positivity of
the orbit radius, irrationality of `π²` in the uniqueness claim) is carried
explicitly, and each deviation from the README phrasing is documented in the
docstring of the affected theorem.
-/

noncomputable section

namespace CaptureCycle

open scoped Real

/-!
## The orbit constants

The whole module is parametrized by a single positive number
`cyclePathOverR = 4π + 2√3 ≈ 16.026`: the total path of one closed capture
cycle, measured in units of the orbit radius.  Every share of the cycle —
revolution share, chord share, radial shortfall — is a ratio with this
number in the denominator, so its positivity (`cyclePathOverR_pos`) and its
strength (`cyclePathOverR_gt_fourteen`) are the two basic facts the rest of
the file leans on.  The orbit circumference `cyclePath R` and the orbit
number `cycleTopo r c` are the two ways of slicing that path: continuously
by radius, or discretely into revolutions and half-turn chords.
-/

/-- The orbit number per unit radius: `P = 4π + 2√3` is the total path of one
closed capture cycle measured in units of the orbit radius `R`. -/
def cyclePathOverR : ℝ := 4 * Real.pi + 2 * Real.sqrt 3

/-- The circumference of the capture cycle for orbit radius `R`. -/
def cyclePath (R : ℝ) : ℝ := cyclePathOverR * R

/-- The orbit number `2π · r + √3 · c`: `r` full revolutions and `c` half-turn
chords taken in units of the radius. -/
def cycleTopo (r c : ℕ) : ℝ := (2 * Real.pi) * (r : ℝ) + Real.sqrt 3 * (c : ℝ)

/-- The revolution share of the orbit: `R / cyclePath R`. -/
def revShare (R : ℝ) : ℝ := R / cyclePath R

/-- The chord share of the orbit: twice the equilateral-chord length per unit
radius, again measured against the full orbit path. -/
def chordShare (R : ℝ) : ℝ := 2 * Real.sqrt 3 * revShare R

/-- The cosine of the braking angle `θ_b`: the surviving amplitude fraction of
one braking step. -/
def cosThetaB : ℝ := Real.cos Section1.θ_b

/-- The exact logarithmic decrement of one braking step:
`gammaStep = -log cos θ_b`. -/
def gammaStep : ℝ := -Real.log (Real.cos Section1.θ_b)

/-- The linearized (first-order) decrement of one braking step,
`1 - cos θ_b`; the exact decrement is `gammaStep`. -/
def cycleDecrement : ℝ := 1 - Real.cos Section1.θ_b

/-- The braking unit: the rotation by the braking angle, `cos θ_b + i sin θ_b`
(the honest substitute for `exp (i θ_b)`, avoiding the exp-of-ℂ bridge). -/
def brakingUnit : ℂ :=
  Complex.ofReal cosThetaB + Complex.ofReal (Real.sin Section1.θ_b) * Complex.I

/-- The star ratio: the per-revolution energy factor `(1 − b²) ^ (3/8)` of the
capture cycle bookkeeping. -/
def kStarRatio : ℝ := (1 - Nsb.bCorrection ^ 2) ^ ((3:ℝ) / 8)

/-- The eta ratio: the per-revolution damping factor `cos θ_b ^ (-3/4)`. -/
def etaRatio : ℝ := (Real.cos Section1.θ_b) ^ (-(3:ℝ) / 4)

/-- The epsilon ratio: the per-revolution contraction `cos θ_b ^ 3` of the
triple-bracketed cycle. -/
def epsRatio : ℝ := (Real.cos Section1.θ_b) ^ 3

/-- The triad rotation: the counter-clockwise third root of unity,
`-1/2 + i · √3/2` (kept local; `WaveCoupling` carries its own copy). -/
def triadRotation : ℂ := -(1:ℝ) / 2 + Complex.I * (Real.sqrt 3 / 2)

/-- The chord vector from the first to the second triad vertex, for orbit
radius `R`: `R · (triadRotation − 1)`. -/
def complexChord (R : ℝ) : ℂ := R * (triadRotation - 1)

/-- The chord length of the inscribed equilateral triangle: `√3 · R`. -/
def chordLength (R : ℝ) : ℝ := Real.sqrt 3 * R

/-- The total chord sum of the triad: the perimeter `3 · √3 · R`. -/
def chordSum (R : ℝ) : ℝ := 3 * chordLength R

/-- The chord angle: the mutual angle of the triad vortices, `2π/3`. -/
def chordAngle : ℝ := 2 * Real.pi / 3

/-- The cycle time ratio: one capture cycle takes `2 + √3/π` revolutions. -/
def cycleTimeRatio : ℝ := 2 + Real.sqrt 3 / Real.pi

/-- The per-revolution exponent: an exponent `e` per cycle is `e` divided by
the cycle time ratio per revolution. -/
def perRevExponent (e : ℝ) : ℝ := e / cycleTimeRatio

/-- The accumulated log-damping of exponent `e` over one capture cycle. -/
def cycleGamma (e : ℝ) : ℝ := -(e * gammaStep) / cycleTimeRatio

/-!
## Basic positivity and arithmetic of the orbit constants

Before the geometry can be read off the orbit number, the obvious
sanity facts are recorded: the path is positive and scales linearly
(`cyclePath_pos`, `cyclePath_scale`), the revolution share is positive and
strictly below one (`revShare_pos`, `revShare_lt_one`), and the chord share
inherits both (`chordShare_pos`, `chordShare_ne_b`).  None of these carry
mathematical weight on their own; they are the hygiene the audited theorems
below build through.
-/

/-- The orbit number per unit radius is positive. -/
theorem cyclePathOverR_pos : 0 < cyclePathOverR := by
  have h1 : (0:ℝ) < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
  have h2 : (0:ℝ) < Real.pi := by linarith [Real.pi_gt_d2]
  unfold cyclePathOverR
  positivity

/-- The orbit number per unit radius does not vanish. -/
theorem cyclePathOverR_ne_zero : cyclePathOverR ≠ 0 := ne_of_gt cyclePathOverR_pos

/-- ★ The orbit number per unit radius exceeds `14`: `4π + 2√3 > 14`, which
makes the capture cycle a long-orbit configuration. -/
theorem cyclePathOverR_gt_fourteen : 14 < cyclePathOverR := by
  have h1 : (1:ℝ) < Real.sqrt 3 := by
    have h := (Real.sqrt_lt_sqrt_iff (show (0:ℝ) ≤ (1:ℝ) by norm_num)).mpr
      (show (1:ℝ) < 3 by norm_num)
    rwa [Real.sqrt_one] at h
  have h2 : (3:ℝ) < Real.pi := Real.pi_gt_three
  unfold cyclePathOverR
  linarith

/-- The correction constant is the reciprocal of the orbit number per unit
radius; stated as a definitional bridge. -/
theorem b_eq_inv_cyclePathOverR : Nsb.bCorrection = 1 / cyclePathOverR := rfl

/-- The orbit circumference is positive for a positive radius. -/
theorem cyclePath_pos (R : ℝ) (hR : 0 < R) : 0 < cyclePath R := by
  rw [cyclePath]
  exact mul_pos cyclePathOverR_pos hR

/-- The orbit circumference scales linearly in the radius. -/
theorem cyclePath_scale (t R : ℝ) : cyclePath (t * R) = t * cyclePath R := by
  rw [cyclePath, cyclePath]
  ring

/-- The revolution share unfolds to its defining quotient. -/
theorem revShare_eq (R : ℝ) : revShare R = R / cyclePath R := rfl

/-- The revolution share is positive for a positive radius. -/
theorem revShare_pos (R : ℝ) (hR : 0 < R) : 0 < revShare R := by
  rw [revShare_eq, cyclePath]
  exact div_pos hR (mul_pos cyclePathOverR_pos hR)

/-- The revolution share is strictly below one: the captured path fraction of
one revolution never exhausts the orbit. -/
theorem revShare_lt_one (R : ℝ) (hR : 0 < R) : revShare R < 1 := by
  rw [revShare_eq, cyclePath]
  have hP : cyclePathOverR ≠ 0 := cyclePathOverR_ne_zero
  have hPR : R / (cyclePathOverR * R) = 1 / cyclePathOverR := by
    field_simp
    ring
  rw [hPR, one_div]
  exact inv_lt_one (by linarith [cyclePathOverR_gt_fourteen])

/-- The chord share is positive for a positive radius. -/
theorem chordShare_pos (R : ℝ) (hR : 0 < R) : 0 < chordShare R := by
  unfold chordShare
  exact mul_pos (mul_pos (by norm_num : (0:ℝ) < 2) (Real.sqrt_pos.mpr (by norm_num)))
    (revShare_pos R hR)

/-- ★ The chord share and the revolution share never coincide: `2√3 · b ≠ b`
for the correction constant `b` — the chord geometry is not degenerate against
the revolution path, since `2√3 > 1`. -/
theorem chordShare_ne_b : 2 * Real.sqrt 3 * Nsb.bCorrection ≠ Nsb.bCorrection := by
  intro h
  have h1 : (1:ℝ) < Real.sqrt 3 := by
    have h := (Real.sqrt_lt_sqrt_iff (show (0:ℝ) ≤ (1:ℝ) by norm_num)).mpr
      (show (1:ℝ) < 3 by norm_num)
    rwa [Real.sqrt_one] at h
  have h2 : (1:ℝ) * Nsb.bCorrection = 2 * Real.sqrt 3 * Nsb.bCorrection := by
    rw [one_mul]
    exact h.symm
  have h3 : (1:ℝ) = 2 * Real.sqrt 3 := mul_right_cancel₀ (ne_of_gt Section1.b_pos) h2
  linarith

/-!
## The capture-share reading of the correction constant

The first geometric reading: the fraction of the orbit path that one braking
step captures is exactly the correction constant.  The statement is
deliberately quantified over the orbit radius — the share is a ratio of two
lengths that both scale linearly, so the value cannot depend on `R`
(`b_eq_capture_share`) — and the sine form
(`sin_θ_b_eq_capture_share`) connects it to the braking angle `θ_b` of
`Section1`, whose sine is the transverse displacement share of the step.
-/

/-- ★ The correction constant is the capture share of the orbit: for a
positive orbit radius `R`, `Nsb.bCorrection = R / cyclePath R` — the captured
fraction of one full orbit path. -/
theorem b_eq_capture_share {R : ℝ} (hR : 0 < R) : Nsb.bCorrection = R / cyclePath R := by
  rw [b_eq_inv_cyclePathOverR, cyclePath]
  have hP : cyclePathOverR ≠ 0 := cyclePathOverR_ne_zero
  field_simp

/-- ★ The sine of the braking angle is the capture share: `sin θ_b = R /
cyclePath R`. -/
theorem sin_θ_b_eq_capture_share {R : ℝ} (hR : 0 < R) :
    Real.sin Section1.θ_b = R / cyclePath R := by
  rw [Section1.sin_θ_b_eq_b, b_eq_capture_share hR]

/-- The sine of the braking angle is the reciprocal of the orbit number per
unit radius. -/
theorem sin_θ_b_eq_inv : Real.sin Section1.θ_b = 1 / cyclePathOverR := by
  rw [Section1.sin_θ_b_eq_b, b_eq_inv_cyclePathOverR]

/-!
## The braking angle and the square-root form of the cosine

The cosine of the braking angle is the surviving amplitude fraction of one
braking step, and inside the window `0 < θ_b < π/2` it is positive and
strictly below one.  Both are derived from the single identity
`cos θ_b = √(1 − b²)` (`cos_θ_b_eq_sqrt_one_sub_b_sq`, private), which
follows from `sin θ_b = b` and the Pythagorean square root
`Real.cos_eq_sqrt_one_sub_sin_sq`.  The public restatement
`sqrt_one_sub_b_sq_eq` rewrites the radicand in terms of the orbit number
`P`: `√(1 − b²) = √(P² − 1) / P`.
-/

/-- ★ The braking angle is positive and below `π/2`. -/
theorem theta_b_bounds : 0 < Section1.θ_b ∧ Section1.θ_b < π / 2 :=
  ⟨Section1.θ_b_pos, Section1.θ_b_lt_half_pi⟩

/-- `0 < 1 − b²`: the radicand of the cosine square root is positive. -/
private theorem one_sub_b_sq_pos : 0 < 1 - Nsb.bCorrection ^ 2 := by
  have h2 : (1:ℝ) - Nsb.bCorrection ^ 2
      = (1 - Nsb.bCorrection) * (1 + Nsb.bCorrection) := by ring
  rw [h2]
  exact mul_pos (sub_pos.mpr Section1.b_lt_one) (by linarith [Section1.b_pos])

/-- The cosine of the braking angle equals the square root `√(1 − b²)`. -/
private theorem cos_θ_b_eq_sqrt_one_sub_b_sq :
    Real.cos Section1.θ_b = Real.sqrt (1 - Nsb.bCorrection ^ 2) := by
  have hl : -(π / 2) ≤ Section1.θ_b := by linarith [Section1.θ_b_pos, Real.pi_pos]
  have hu : Section1.θ_b ≤ π / 2 := le_of_lt Section1.θ_b_lt_half_pi
  rw [Real.cos_eq_sqrt_one_sub_sin_sq hl hu, Section1.sin_θ_b_eq_b]

/-- The cosine of the braking angle is positive. -/
private theorem cos_θ_b_pos : 0 < Real.cos Section1.θ_b := by
  rw [cos_θ_b_eq_sqrt_one_sub_b_sq]
  exact Real.sqrt_pos.mpr one_sub_b_sq_pos

/-- The cosine of the braking angle is strictly below one: the braking step
strictly loses amplitude (the exact statement behind
`cycleDecrement_pos`). -/
private theorem cos_θ_b_lt_one : Real.cos Section1.θ_b < 1 := by
  rw [cos_θ_b_eq_sqrt_one_sub_b_sq]
  have h := (Real.sqrt_lt_sqrt_iff (le_of_lt one_sub_b_sq_pos)).mpr
    (show 1 - Nsb.bCorrection ^ 2 < 1 by
      have hb2 : (0:ℝ) < Nsb.bCorrection ^ 2 := pow_pos Section1.b_pos 2
      linarith)
  rwa [Real.sqrt_one] at h

/-- The square root `√(1 − b²)` is `√(P² − 1) / P` for `P = 4π + 2√3`. -/
theorem sqrt_one_sub_b_sq_eq :
    Real.sqrt (1 - Nsb.bCorrection ^ 2) =
      Real.sqrt (cyclePathOverR ^ 2 - 1) / cyclePathOverR := by
  have hP : 0 < cyclePathOverR := cyclePathOverR_pos
  have hP1 : (0:ℝ) ≤ cyclePathOverR ^ 2 - 1 := by
    have h4 : (4:ℝ) ≤ cyclePathOverR :=
      le_of_lt (lt_trans (by norm_num : (4:ℝ) < (14:ℝ)) cyclePathOverR_gt_fourteen)
    have hp2 : (4:ℝ) ^ 2 ≤ cyclePathOverR ^ 2 :=
      pow_le_pow_left (by norm_num : (0:ℝ) ≤ 4) h4 2
    linarith [show (4:ℝ) ^ 2 = 16 by norm_num]
  have hP2 : (0:ℝ) ≤ cyclePathOverR ^ 2 := sq_nonneg _
  have hrad : 1 - (1 / cyclePathOverR) ^ 2 =
      (cyclePathOverR ^ 2 - 1) / cyclePathOverR ^ 2 := by
    field_simp
  rw [b_eq_inv_cyclePathOverR, hrad, Real.sqrt_div hP1, Real.sqrt_sq (le_of_lt hP)]

/-!
## The damping bookkeeping of one capture cycle

Two decrements are tracked.  The linearized (first-order) decrement
`cycleDecrement = 1 − cos θ_b` is what the README's radius-shortfall picture
describes, and `cycleDecrement_eq_radius_shortfall` identifies it with
`(P − √(P² − 1)) / P`; it is the honest first-order shadow of the exact
logarithmic decrement `gammaStep = -log cos θ_b`, proved in
`gammaStep_eq` to equal `-log (1 − b²) / 2`.  The two are related but not
equal — linearization is a genuine approximation — and the docstrings keep
the distinction explicit.  The ratio lemmas `kStar_pos`, `eta_pos`,
`eps_pos`, `epsRatio_eq` and `kStar_eta_product` close the bookkeeping:
the star ratio `(1 − b²) ^ (3/8)` and the eta ratio `cos θ_b ^ (-3/4)`
cancel exactly.
-/

/-- The linearized decrement unfolds to its defining difference. -/
theorem cycleDecrement_eq : cycleDecrement = 1 - Real.cos Section1.θ_b := rfl

/-- ★ The linearized decrement is positive: the braking step strictly loses
amplitude, since `0 < cos θ_b < 1`. -/
theorem cycleDecrement_pos : 0 < cycleDecrement := by
  unfold cycleDecrement
  linarith [cos_θ_b_lt_one]

/-- ★ The linearized decrement is the radius shortfall: `1 − cos θ_b =
(P − √(P² − 1)) / P`, the first-order loss of orbit radius per braking step;
the exact log decrement is `gammaStep`. -/
theorem cycleDecrement_eq_radius_shortfall :
    cycleDecrement = (cyclePathOverR - Real.sqrt (cyclePathOverR ^ 2 - 1)) / cyclePathOverR := by
  have hPne : cyclePathOverR ≠ 0 := cyclePathOverR_ne_zero
  unfold cycleDecrement
  rw [cos_θ_b_eq_sqrt_one_sub_b_sq, sqrt_one_sub_b_sq_eq]
  field_simp

/-- The exact decrement unfolds to the negative log of the cosine. -/
theorem gammaStep_eq_cos : gammaStep = -Real.log (Real.cos Section1.θ_b) := rfl

/-- The exact decrement is nonnegative. -/
theorem gammaStep_nonneg : 0 ≤ gammaStep := by
  show 0 ≤ -Real.log (Real.cos Section1.θ_b)
  have h := Real.log_nonpos (le_of_lt cos_θ_b_pos) (Real.cos_le_one _)
  linarith

/-- The exact decrement is strictly positive: each braking step loses a
strictly positive fraction of the amplitude, since `0 < cos θ_b < 1` makes
`log cos θ_b < 0`. -/
private theorem gammaStep_pos : 0 < gammaStep := by
  show 0 < -Real.log (Real.cos Section1.θ_b)
  have h1 : Real.log (Real.cos Section1.θ_b) < Real.log 1 :=
    Real.log_lt_log cos_θ_b_pos cos_θ_b_lt_one
  rw [Real.log_one] at h1
  linarith

/-- ★ The exact decrement equals half the log of the energy loss: `gammaStep =
-log (1 − b²) / 2` — the logarithmic counterpart of the radius shortfall
`cycleDecrement_eq_radius_shortfall`. -/
theorem gammaStep_eq : gammaStep = -(Real.log (1 - Nsb.bCorrection ^ 2)) / 2 := by
  unfold gammaStep
  rw [cos_θ_b_eq_sqrt_one_sub_b_sq, Real.log_sqrt (le_of_lt one_sub_b_sq_pos)]
  ring

/-- The star ratio is positive. -/
theorem kStar_pos : 0 < kStarRatio :=
  Real.rpow_pos_of_pos one_sub_b_sq_pos _

/-- The eta ratio is positive. -/
theorem eta_pos : 0 < etaRatio :=
  Real.rpow_pos_of_pos cos_θ_b_pos _

/-- The epsilon ratio is positive. -/
theorem eps_pos : 0 < epsRatio :=
  pow_pos cos_θ_b_pos _

/-- The epsilon ratio unfolds to the cube of the cosine. -/
theorem epsRatio_eq : epsRatio = (Real.cos Section1.θ_b) ^ 3 := rfl

/-- ★ The star and eta ratios are reciprocal: `kStarRatio * etaRatio = 1`,
since `1 − b² = cos² θ_b` turns the star ratio into `cos θ_b ^ (3/4)`, the
exact inverse of the eta ratio. -/
theorem kStar_eta_product : kStarRatio * etaRatio = 1 := by
  unfold kStarRatio etaRatio
  have hcos2 : 1 - Nsb.bCorrection ^ 2 = (Real.cos Section1.θ_b) ^ 2 := by
    rw [cos_θ_b_eq_sqrt_one_sub_b_sq, Real.sq_sqrt (le_of_lt one_sub_b_sq_pos)]
  have h34 : ((2:ℕ):ℝ) * (3 / 8 : ℝ) = 3 / 4 := by norm_num
  rw [hcos2, ← Real.rpow_natCast, ← Real.rpow_mul cos_θ_b_pos.le, h34,
    ← Real.rpow_add cos_θ_b_pos,
    show (3:ℝ) / 4 + -(3:ℝ) / 4 = 0 by norm_num, Real.rpow_zero]

/-!
## The triad: chords, lengths and rotations

The chord geometry of the equilateral triad inscribed at radius `R`.  The
rotation `triadRotation = -1/2 + i √3/2` is unit length
(`triadRotation_normSq_one`), so subtracting it from `1` gives the chord
vector `complexChord R` of squared modulus `3 R²`
(`complexChord_normSq`) — the algebraic shadow of the `120°` angle.  The
real-side quantities `chordLength`, `chordSum` and `chordAngle` restate the
same geometry for downstream consumers that never touch `ℂ`.
-/

/-- The triad rotation is a unit vector. -/
theorem triadRotation_normSq_one : Complex.normSq triadRotation = 1 := by
  show triadRotation.re * triadRotation.re + triadRotation.im * triadRotation.im = 1
  have hre : triadRotation.re = -(1:ℝ) / 2 := by
    simp [triadRotation, Complex.add_re, Complex.mul_re, Complex.I_re,
      Complex.ofReal_re]
  have him : triadRotation.im = Real.sqrt 3 / 2 := by
    simp [triadRotation, Complex.add_im, Complex.mul_im, Complex.I_im,
      Complex.ofReal_im]
  rw [hre, him, div_mul_div_comm, div_mul_div_comm,
    Real.mul_self_sqrt (by norm_num : (0:ℝ) ≤ 3)]
  norm_num

/-- The chord vector unfolds to its defining product. -/
theorem complexChord_def (R : ℝ) : complexChord R = R * (triadRotation - 1) := rfl

/-- ★ The chord of the inscribed equilateral triad has squared modulus
`3 · R²`: `|R · (triadRotation − 1)|² = 3 R²`, the algebraic form of the
`120°` chord geometry. -/
theorem complexChord_normSq (R : ℝ) : Complex.normSq (complexChord R) = 3 * R ^ 2 := by
  have hc : Complex.normSq (triadRotation - 1) = 3 := by
    show (triadRotation - 1).re * (triadRotation - 1).re
        + (triadRotation - 1).im * (triadRotation - 1).im = 3
    have hre : (triadRotation - 1).re = -(3:ℝ) / 2 := by
      simp [triadRotation, Complex.sub_re, Complex.add_re, Complex.mul_re,
        Complex.I_re, Complex.ofReal_re]
      norm_num
    have him : (triadRotation - 1).im = Real.sqrt 3 / 2 := by
      simp [triadRotation, Complex.sub_im, Complex.add_im, Complex.mul_im,
        Complex.I_im, Complex.ofReal_im]
    rw [hre, him, div_mul_div_comm, div_mul_div_comm,
      Real.mul_self_sqrt (by norm_num : (0:ℝ) ≤ 3)]
    norm_num
  rw [complexChord, Complex.normSq_mul, Complex.normSq_ofReal, hc]
  ring

/-- ★ The chord length is the square root of the chord modulus: `chordLength R
= √(3 R²) = √3 · R` for `0 ≤ R`. -/
theorem chordLength_eq (R : ℝ) (hR : 0 ≤ R) :
    chordLength R = Real.sqrt (Complex.normSq (complexChord R)) := by
  rw [chordLength, complexChord_normSq, Real.sqrt_mul (by norm_num : (0:ℝ) ≤ 3),
    Real.sqrt_sq hR]

/-- ★ The chord sum is the perimeter of the inscribed triangle:
`chordSum R = 3 · √3 · R`. -/
theorem chordSum_eq (R : ℝ) : chordSum R = 3 * Real.sqrt 3 * R := by
  rw [chordSum, chordLength]
  ring

/-- The chord angle unfolds to `2π/3`. -/
theorem chordAngle_eq : chordAngle = 2 * Real.pi / 3 := rfl

/-!
## Per-revolution damping of the capture cycle

A capture cycle lasts `cycleTimeRatio = 2 + √3/π` revolutions
(`cycleTimeRatio_gt_two`: strictly more than two turns), so an exponent `e`
per cycle corresponds to the per-revolution exponent `e / cycleTimeRatio`
(`perRevExponent_eq`, `perRevExponent_pos`).  The decay law
`decay_eq_cos_rpow` converts the accumulated log-damping `cycleGamma e`
into the exponential form `cos θ_b ^ (e / cycleTimeRatio)` — the shape the
infinite-horizon layer consumes.  The private lemma `cycleGamma_nonpos`
records that the cycle never injects energy.
-/

/-- The cycle time ratio is positive. -/
theorem cycleTimeRatio_pos : 0 < cycleTimeRatio := by
  unfold cycleTimeRatio
  have h3 : (0:ℝ) < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
  have hpi : (0:ℝ) < Real.pi := by linarith [Real.pi_gt_d2]
  linarith [div_pos h3 hpi]

/-- ★ The cycle time ratio exceeds two revolutions: one capture cycle takes
more than two full turns, `2 + √3/π > 2`. -/
theorem cycleTimeRatio_gt_two : 2 < cycleTimeRatio := by
  unfold cycleTimeRatio
  have h3 : (0:ℝ) < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
  have hpi : (0:ℝ) < Real.pi := by linarith [Real.pi_gt_d2]
  linarith [div_pos h3 hpi]

/-- The per-revolution exponent unfolds to its defining quotient. -/
theorem perRevExponent_eq (e : ℝ) : perRevExponent e = e / cycleTimeRatio := rfl

/-- The per-revolution exponent is positive for a positive exponent. -/
theorem perRevExponent_pos (e : ℝ) (he : 0 < e) : 0 < perRevExponent e := by
  rw [perRevExponent_eq]
  exact div_pos he cycleTimeRatio_pos

/-- The accumulated cycle damping unfolds to its defining quotient. -/
theorem cycleGamma_eq (e : ℝ) : cycleGamma e = -(e * gammaStep) / cycleTimeRatio := rfl

/-- The accumulated cycle damping is nonpositive for a nonnegative exponent:
each capture cycle only loses energy, never injects it. -/
private theorem cycleGamma_nonpos (e : ℝ) (he : 0 ≤ e) : cycleGamma e ≤ 0 := by
  have hA : 0 < cycleTimeRatio := cycleTimeRatio_pos
  have h1 : 0 ≤ e * gammaStep := mul_nonneg he gammaStep_nonneg
  have h2 : -(e * gammaStep) ≤ 0 := by linarith
  rw [cycleGamma_eq]
  exact div_nonpos_iff.mpr (Or.inr ⟨h2, le_of_lt hA⟩)

/-- The log of the cosine is the negative of the exact decrement. -/
private theorem log_cos_eq_neg_gammaStep :
    Real.log (Real.cos Section1.θ_b) = -gammaStep := by
  rw [cos_θ_b_eq_sqrt_one_sub_b_sq, Real.log_sqrt (le_of_lt one_sub_b_sq_pos),
    gammaStep_eq]
  ring

/-- ★ The per-revolution decay law of the capture cycle: the exponential of
the accumulated cycle damping equals the per-revolution power of the cosine,
`exp (cycleGamma e) = cos θ_b ^ (e / cycleTimeRatio)`. -/
theorem decay_eq_cos_rpow (e : ℝ) :
    Real.exp (cycleGamma e) = (Real.cos Section1.θ_b) ^ (e / cycleTimeRatio) := by
  have harg : Real.log (Real.cos Section1.θ_b) * (e / cycleTimeRatio) = cycleGamma e := by
    rw [cycleGamma_eq, log_cos_eq_neg_gammaStep]
    ring
  rw [Real.rpow_def_of_pos cos_θ_b_pos, harg]

/-!
## The braking unit as the radius vector

The braking rotation `brakingUnit = cos θ_b + i sin θ_b` is constructed
from the real and imaginary parts directly; the risky `exp (i θ)` bridge is
deliberately avoided.  Its real and imaginary parts are computed by the
private lemmas `brakingUnit_re` and `brakingUnit_im`, its unit length by
`brakingUnit_normSq_one`, and the audited `brakingUnit_eq_radius_vector`
then reads off the radius-vector shape `√(P² − 1)/P + i/P`.  Because the
unit length is one, the rotation is unitary on Leray modes
(`brakingUnit_rot_preserves_energy`), composed with
`Braking2D.rot_energy` from the braking layer.
-/

/-- The real part of the braking unit is the cosine of the braking angle. -/
private theorem brakingUnit_re : brakingUnit.re = Real.cos Section1.θ_b := by
  simp only [brakingUnit, cosThetaB, Complex.add_re, Complex.mul_re, Complex.I_re,
    Complex.I_im, Complex.ofReal_re, Complex.ofReal_im]
  ring

/-- The imaginary part of the braking unit is the sine of the braking angle. -/
private theorem brakingUnit_im : brakingUnit.im = Real.sin Section1.θ_b := by
  simp only [brakingUnit, Complex.add_im, Complex.mul_im, Complex.I_re,
    Complex.I_im, Complex.ofReal_re, Complex.ofReal_im]
  ring

/-- ★ The braking unit is a unit vector: `normSq brakingUnit = 1`, since
`cos² θ_b + sin² θ_b = 1`. -/
theorem brakingUnit_normSq_one : Complex.normSq brakingUnit = 1 := by
  show brakingUnit.re * brakingUnit.re + brakingUnit.im * brakingUnit.im = 1
  rw [brakingUnit_re, brakingUnit_im, ← pow_two, ← pow_two, add_comm,
    Real.sin_sq_add_cos_sq]

/-- ★ The braking rotation preserves the Leray energy: `brakingUnit` is a
unit complex number, so multiplication by it is unitary on Leray modes
(`Braking2D.rot_energy`). -/
theorem brakingUnit_rot_preserves_energy (u : ℂ × ℂ) :
    Braking2D.energy (brakingUnit • u) = Braking2D.energy u :=
  Braking2D.rot_energy brakingUnit_normSq_one u

/-- ★ The braking unit is the radius vector of the capture cycle:
`brakingUnit = √(P² − 1)/P + i/P` with `P = 4π + 2√3` — the transverse
coordinate is exactly the orbit share `1 / P = sin θ_b` and the radial
coordinate is the surviving share `√(P² − 1)/P = cos θ_b`. -/
theorem brakingUnit_eq_radius_vector :
    brakingUnit = Complex.ofReal (Real.sqrt (cyclePathOverR ^ 2 - 1) / cyclePathOverR)
      + Complex.ofReal (1 / cyclePathOverR) * Complex.I := by
  rw [← Complex.re_add_im brakingUnit, brakingUnit_re, brakingUnit_im,
    cos_θ_b_eq_sqrt_one_sub_b_sq, sqrt_one_sub_b_sq_eq, sin_θ_b_eq_inv]

/-!
## The topology family and the (2,2) uniqueness

The orbit number `cycleTopo r c = 2π r + √3 c` slices the path into `r`
full revolutions and `c` half-turn chords.  The closed-cycle point is
`r = c = 2`, where the orbit number hits the path value `4π + 2√3`
(`cycleTopo_two_two`).  The audited uniqueness theorem
`cycle_topo_unique` shows this is the *only* lattice point that reaches the
path value: assuming `r ≠ 2` forces `π² = 3 (2 − c)² / (2r − 4)²`, a
rational number, contradicting `hpi : Irrational (π ^ 2)`.  The README
snippet wrote `= bCorrection` on the right; since the constant is the
*reciprocal* of the path value, the honest statement uses the path value
itself, and the deviation is documented in the docstring.
-/

/-- The empty orbit number vanishes. -/
theorem cycleTopo_zero : cycleTopo 0 0 = 0 := by
  unfold cycleTopo
  ring

/-- The (2,2) orbit number is exactly the path value `4π + 2√3`. -/
theorem cycleTopo_two_two : cycleTopo 2 2 = 4 * Real.pi + 2 * Real.sqrt 3 := by
  unfold cycleTopo
  ring

/-- The orbit number is positive for a positive revolution count. -/
theorem cycleTopo_pos {r c : ℕ} (hr : 0 < r) (hc : 0 ≤ c) : 0 < cycleTopo r c := by
  unfold cycleTopo
  have h1 : (0:ℝ) < (2:ℝ) * Real.pi * (r:ℝ) :=
    mul_pos (mul_pos (by norm_num) (by linarith [Real.pi_gt_d2]))
      (Nat.cast_pos.mpr hr)
  have h2 : (0:ℝ) ≤ Real.sqrt 3 * (c:ℝ) :=
    mul_nonneg (le_of_lt (Real.sqrt_pos.mpr (by norm_num))) (Nat.cast_nonneg c)
  exact lt_of_lt_of_le h1 (le_add_of_nonneg_right h2)

/-- Doubling the revolution count doubles the revolution part of the orbit
number. -/
theorem cycleTopo_double_r (r : ℕ) : cycleTopo (2 * r) 0 = 2 * cycleTopo r 0 := by
  unfold cycleTopo
  rw [Nat.cast_mul]
  ring

/-- ★ Uniqueness in the topology family: the orbit number
`cycleTopo r c = 2π r + √3 c` reaches the path value `4π + 2√3` only at
`r = c = 2`.  (The README snippet abbreviated the right-hand side to
`bCorrection`; since `bCorrection = 1 / (4π + 2√3)` has the wrong scaling for
an orbit number, the honest statement uses the path value
`4π + 2√3`, of which the constant is the reciprocal — the (2,2) member is
exactly the closed-cycle point.)  The proof squares the identity
`(2r − 4) π = (2 − c) √3` (forced once `r ≠ 2`), so `π² = 3 (2−c)² / (2r−4)²`
would be rational, contradicting the irrationality of `π²`. -/
theorem cycle_topo_unique {r c : ℕ} (hpi : Irrational (Real.pi ^ 2))
    (hr : 1 ≤ r) (hc : 1 ≤ c)
    (h : cycleTopo r c = 4 * Real.pi + 2 * Real.sqrt 3) : r = 2 ∧ c = 2 := by
  have hsqrt3 : (0:ℝ) < Real.sqrt 3 := Real.sqrt_pos.mpr (by norm_num)
  simp only [cycleTopo] at h
  have h2 : ((2:ℝ) * (r:ℝ) - 4) * Real.pi = ((2:ℝ) - (c:ℝ)) * Real.sqrt 3 := by
    linear_combination h
  -- the chord count is forced: √3 · (c − 2) = π · (2r − 4)
  rcases eq_or_ne ((2:ℝ) * (r:ℝ) - 4) 0 with hz | hz
  · -- r = 2, hence √3 · c = 2√3 forces c = 2
    have hre : (r:ℝ) = 2 := by linarith
    have hr2 : r = 2 := Nat.cast_inj.mp hre
    rw [hr2] at h2
    refine ⟨hr2, ?_⟩
    have h4 : ((2:ℝ) - (c:ℝ)) * Real.sqrt 3 = 0 := by rw [← h2]; ring
    rcases mul_eq_zero.mp h4 with h5 | h5
    · have hce : (c:ℝ) = 2 := by linarith
      exact Nat.cast_inj.mp hce
    · exact absurd h5 (ne_of_gt hsqrt3)
  · -- r ≠ 2: the identity squares to a rationality of π²
    exfalso
    have h3 : ((2:ℝ) * (r:ℝ) - 4) ^ 2 * Real.pi ^ 2 = ((2:ℝ) - (c:ℝ)) ^ 2 * 3 := by
      calc ((2:ℝ) * (r:ℝ) - 4) ^ 2 * Real.pi ^ 2
          = (((2:ℝ) * (r:ℝ) - 4) * Real.pi) ^ 2 := by rw [mul_pow]
        _ = (((2:ℝ) - (c:ℝ)) * Real.sqrt 3) ^ 2 := by rw [h2]
        _ = ((2:ℝ) - (c:ℝ)) ^ 2 * (Real.sqrt 3) ^ 2 := by rw [mul_pow]
        _ = ((2:ℝ) - (c:ℝ)) ^ 2 * 3 := by rw [Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]
    have hsq : Real.pi ^ 2 = 3 * (2 - (c:ℝ)) ^ 2 / (2 * (r:ℝ) - 4) ^ 2 := by
      rw [eq_div_iff (pow_ne_zero 2 hz)]
      linear_combination h3
    have hq : Real.pi ^ 2
        = ↑(Rat.divInt ((3:ℤ) * ((c:ℤ) - 2) ^ 2) (((2:ℤ) * (r:ℤ) - 4) ^ 2)) := by
      have hzR : ((2:ℤ) * (r:ℤ) - 4 : ℤ) ≠ 0 := by
        intro hzz
        exact hz (by exact_mod_cast hzz)
      have hb0R : ((((2:ℤ) * (r:ℤ) - 4) ^ 2 : ℤ) : ℝ) ≠ 0 := by
        exact_mod_cast pow_ne_zero 2 hzR
      rw [Rat.cast_divInt_of_ne_zero _ hb0R]
      push_cast
      rw [← neg_sub, neg_sq, hsq]
    exact hpi.ne_rat _ hq

/-!
## Vorticity decay across capture cycles

The bridge to the braking layer: after `n` capture cycles the radial
vorticity mode `Ω₀ • (1, 0)` has been acted on by the `n`-fold braking
iteration with braking factor `c = cos θ_b`, so its amplitude is
`Ω₀ · cosⁿ θ_b` (`vort_decay_capture_cycles`).  The proof is a direct
computation with `Braking2D.brakingIter_u`, the real-scalar smul lemmas and
the component-wise pairing of the result; the sine companion of the braking
angle never enters, exactly as in the energy bookkeeping of `Braking2D`.
-/

/-- ★ The vorticity decay law across capture cycles: after `n` capture cycles
the vorticity amplitude `Ω₀` is scaled by `cosⁿ θ_b` — the `n`-fold braking
iteration with braking factor `c = cos θ_b` applied to the radial mode. -/
theorem vort_decay_capture_cycles (Ω₀ : ℝ) (n : ℕ) :
    Braking2D.brakingIter (Real.cos Section1.θ_b) (Real.sin Section1.θ_b) 0 0 n
        (Ω₀ • (1, 0)) = (↑(Ω₀ * (Real.cos Section1.θ_b) ^ n), 0) := by
  show ((Real.cos Section1.θ_b ^ n : ℝ) • (Ω₀ • (1:ℂ)),
      (Real.cos Section1.θ_b ^ n : ℝ) • (Ω₀ • (0:ℂ))) = _
  have h1 : (Real.cos Section1.θ_b ^ n : ℝ) • (Ω₀ • (1:ℂ)) =
      ((Ω₀ * Real.cos Section1.θ_b ^ n : ℝ) : ℂ) := by
    rw [smul_smul, Complex.real_smul, mul_one,
      mul_comm Ω₀ (Real.cos Section1.θ_b ^ n)]
  have h2 : (Real.cos Section1.θ_b ^ n : ℝ) • (Ω₀ • (0:ℂ)) = (0:ℂ) := by
    rw [smul_zero, smul_zero]
  rw [h1, h2]

end CaptureCycle
end
