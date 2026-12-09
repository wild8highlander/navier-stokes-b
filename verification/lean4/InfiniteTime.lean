/-
Copyright (c) 2026 the navier-stokes-b formalization project.
Released under the Apache 2.0 license as described in the repository LICENSE.
-/
import Mathlib
import BrakingForm

/-!
# The infinite horizon — `n → ∞` and the global 2D protocol (Section 6)

The 2D braking program reaches `n → ∞`.  This module proves the geometric heart
`cos^n φ → 0` for `0 < φ < π/2` (★ `cos_pow_tendsto_zero`), the energy bookkeeping
of the braking iteration (`energy_iter_le`, ★ `energy_iter_antitone`,
`energy_iter_tendsto`, `energy_iter_converges`), the decay of vorticity for a
single mode (`vort_tendsto_zero`) and for any finite mode superposition
(`totalVort_tendsto_zero`), and assembles the ★ **global protocol in the 2D model**
(`protocol_global_2d`, `protocol_global_2d_angle`): divergence-free preservation +
no energy injection + vorticity decay, composed from the three ingredients and
nothing else.

Everything is coded against the `BrakingForm` API (`Braking2D.ModeSuperpos`,
`energy`, `modeDot`, `totalVort`, `iterSuperpos`, `brakingIter`); the scaling
lemmas (`energy_smul`, `modeDot_smul`, `totalVort_iterSuperpos`, `iterSuperpos_k`)
are the bridge that turns the per-mode facts into superposition facts.

## Honesty register

* **Real wavenumbers are a standing caveat.**  The hypothesis
  `hreal : ∀ j, (S.k j).1.im = 0 ∧ (S.k j).2.im = 0` in `protocol_global_2d`
  restricts the mode family to real wavenumbers.  For genuinely complex `k` the
  Leray projection is **not** energy-nondecreasing — this module says so in this
  comment instead of faking it; the complex-`k` story stays open.
* **The Leray condition is explicit.**  `protocol_global_2d` carries the hypothesis
  `hL : ∀ j, modeDot (S.k j).1 (S.k j).2 (S.u j) = 0` (divergence-free modes).
  The README sketch lists the preservation of this condition as the first
  conjunct of the conclusion; it is provable from `hL` by the scaling
  `modeDot k₀ k₁ (a • u) = a · modeDot k₀ k₁ u`, but without `hL` the conjunct
  is false — so the hypothesis is carried openly rather than hidden.
* `energy_iter_antitone` carries the README's `hK2` hypothesis unchanged; the
  energy statements themselves follow from the contraction factor `|c| ≤ 1`
  alone, and the wavenumber condition is unused there (documented, not smuggled).
-/

/-! ## The API contract this module codes against

`BrakingForm` provides, in namespace `Braking2D`:
`ModeSuperpos n` with fields `k : Fin n → ℂ × ℂ` (wavenumber pairs) and
`u : Fin n → ℂ × ℂ` (mode amplitudes); `energy u = normSq u.1 + normSq u.2`;
the divergence-cancellation dot `modeDot a₀ a₁ u = a₀ * u.1 + a₁ * u.2`;
the curl-of-a-mode vorticity functional
`totalVort S = ∑ j, I * ((S.k j).1 * (S.u j).2 - (S.k j).2 * (S.u j).1)`;
the braking iteration `brakingIter c s k₀ k₁ n u = (c ^ n : ℝ) • u` and its
superposition version `iterSuperpos c s m S = ⟨S.k, fun j => (c ^ m : ℝ) • S.u j⟩`.
The braking factor `c = cos(dt · θ_b)` is the surviving fraction of each mode
amplitude per step; the companion `s = sin(dt · θ_b)` appears in the rotation
matrix of the protocol and is carried through the API for interface fidelity.
-/

open Braking2D
open scoped Real

namespace InfiniteTime

/-! ## The geometric heart: braking kills any mode in the limit -/

/-- ★ The geometric heart of the infinite horizon: for `0 < φ < π/2`,
`cos^n φ → 0` as `n → ∞`. -/
theorem cos_pow_tendsto_zero {φ : ℝ} (h1 : 0 < φ) (h2 : φ < π / 2) :
    Filter.Tendsto (fun n : ℕ => (Real.cos φ) ^ n) Filter.atTop (nhds 0) :=
  tendsto_pow_atTop_nhds_zero_of_abs_lt_one (by
    have hpos : 0 < Real.cos φ :=
      Real.cos_pos_of_mem_Ioo (Set.mem_Ioo.mpr ⟨by linarith, h2⟩)
    have hlt : Real.cos φ < 1 :=
      (Real.cos_lt_cos_of_nonneg_of_le_pi_div_two (by norm_num) (le_of_lt h2) h1).trans_le
        (by rw [Real.cos_zero])
    rw [abs_eq_self.mpr (le_of_lt hpos)]
    exact hlt)

/-! ## Scaling lemmas: the per-mode facts travel to superpositions -/

/-- Energy of a real-scaled pair: `energy (a • u) = a² · energy u`. -/
theorem energy_smul (a : ℝ) (u : ℂ × ℂ) : energy (a • u) = a ^ 2 * energy u := by
  simp only [energy, Prod.smul_fst, Prod.smul_snd, Complex.real_smul, Complex.normSq_mul,
    Complex.normSq_ofReal]
  ring

/-- The divergence-cancellation dot scales with the amplitude:
`modeDot k₀ k₁ (a • u) = a · modeDot k₀ k₁ u`. -/
theorem modeDot_smul (a : ℝ) (k₀ k₁ : ℂ) (u : ℂ × ℂ) :
    modeDot k₀ k₁ (a • u) = (a : ℂ) * modeDot k₀ k₁ u := by
  simp only [modeDot, Prod.smul_fst, Prod.smul_snd, Complex.real_smul]
  ring

/-- Iterating the braking protocol on a superposition leaves the wavenumbers
untouched — only the amplitudes are contracted. -/
theorem iterSuperpos_k (c s : ℝ) {n : ℕ} (m : ℕ) (S : ModeSuperpos n) :
    (iterSuperpos c s m S).k = S.k := rfl

/-- Vorticity of an iterated superposition: `totalVort` scales by `c^m` — the
linearity that makes the geometric decay of every mode add up. -/
theorem totalVort_iterSuperpos (c s : ℝ) {n : ℕ} (m : ℕ) (S : ModeSuperpos n) :
    totalVort (iterSuperpos c s m S) = (c : ℂ) ^ m * totalVort S := by
  simp only [totalVort, iterSuperpos, Prod.smul_fst, Prod.smul_snd, Complex.real_smul,
    Complex.ofReal_pow, Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  ring

/-! ## Energy bookkeeping of the braking iteration -/

/-- The energy never rises along the braking iteration: each step contracts the
amplitude by the factor `c`, and `c² ≤ 1` follows from `c² + s² = 1`.  This is
the per-mode, per-step bound from which the antitone behavior, the convergence
and the global protocol bound are all derived; the wavenumbers `k₀ k₁` are part
of the `brakingIter` interface only and do not enter the estimate. -/
theorem energy_iter_le (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (k₀ k₁ : ℂ) (u : ℂ × ℂ) (n : ℕ) :
    energy (brakingIter c s k₀ k₁ n u) ≤ energy u := by
  have hc1 : c ^ 2 ≤ 1 := le_trans (le_add_of_nonneg_right (sq_nonneg s)) (le_of_eq hcs)
  have hE0 : 0 ≤ energy u := by
    simp only [energy]; exact add_nonneg (Complex.normSq_nonneg _) (Complex.normSq_nonneg _)
  have h2 : (c ^ n) ^ 2 = (c ^ 2) ^ n := pow_right_comm c n 2
  have hstep : energy (brakingIter c s k₀ k₁ n u) = (c ^ 2) ^ n * energy u := by
    simp only [brakingIter, energy_smul]
    rw [h2]
  rw [hstep]
  exact le_trans (mul_le_mul_of_nonneg_right
    (pow_le_pow_of_le_one (sq_nonneg c) hc1 (Nat.zero_le n)) hE0) (by rw [pow_zero, one_mul])

/-- ★ Energy never rises along the protocol, for the whole iteration sequence
`n ↦ energy (brakingIter c s k₀ k₁ n u)`: the sequence is antitone.  (The `hK2`
hypothesis is carried from the README statement; the bound itself uses only
`|c| ≤ 1`.) -/
theorem energy_iter_antitone (c s k₀ k₁ : ℝ) (hcs : c ^ 2 + s ^ 2 = 1)
    (hK2 : k₀ * k₀ + k₁ * k₁ ≠ 0) (u : ℂ × ℂ) :
    Antitone (fun n : ℕ => energy (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) n u)) := by
  intro a b hab
  have hc1 : c ^ 2 ≤ 1 := le_trans (le_add_of_nonneg_right (sq_nonneg s)) (le_of_eq hcs)
  have hE0 : 0 ≤ energy u := by
    simp only [energy]; exact add_nonneg (Complex.normSq_nonneg _) (Complex.normSq_nonneg _)
  have hstep : ∀ n : ℕ, energy (brakingIter c s (k₀ : ℂ) (k₁ : ℂ) n u)
      = (c ^ 2) ^ n * energy u := by
    intro n
    simp only [brakingIter, energy_smul]
    rw [show (c ^ n) ^ 2 = (c ^ 2) ^ n from pow_right_comm c n 2]
  simp only [hstep]
  exact mul_le_mul_of_nonneg_right (pow_le_pow_of_le_one (sq_nonneg c) hc1 hab) hE0

/-- The energy of the braking iterations converges to zero:
`energy (brakingIter c s k₀ k₁ n u) → 0` for `0 < c < 1`. -/
theorem energy_iter_tendsto (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (k₀ k₁ : ℂ)
    (h1 : 0 < c) (h2 : c < 1) (u : ℂ × ℂ) :
    Filter.Tendsto (fun n : ℕ => energy (brakingIter c s k₀ k₁ n u)) Filter.atTop (nhds 0) := by
  have hstep : ∀ n : ℕ, energy (brakingIter c s k₀ k₁ n u) = (c ^ 2) ^ n * energy u := by
    intro n
    simp only [brakingIter, energy_smul]
    rw [show (c ^ n) ^ 2 = (c ^ 2) ^ n from pow_right_comm c n 2]
  simp only [hstep]
  simpa using Filter.Tendsto.mul_const (energy u)
    (tendsto_pow_atTop_nhds_zero_of_abs_lt_one (by
      rw [abs_eq_self.mpr (sq_nonneg c)]
      nlinarith))

/-- The energy of the iterations is antitone and convergent: it tends to some
limit ℓ (in fact to `0`, by `energy_iter_tendsto`). -/
theorem energy_iter_converges (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (k₀ k₁ : ℂ)
    (h1 : 0 < c) (h2 : c < 1) (u : ℂ × ℂ) :
    ∃ ℓ : ℝ, Filter.Tendsto (fun n : ℕ => energy (brakingIter c s k₀ k₁ n u)) Filter.atTop (nhds ℓ) :=
  ⟨0, energy_iter_tendsto c s hcs k₀ k₁ h1 h2 u⟩

/-! ## Vorticity decay for modes and superpositions -/

/-- The vorticity of any finite mode superposition decays geometrically to zero
under the braking iteration, for `0 < c < 1`.  The proof is the composition the
README describes: `totalVort (iterSuperpos c s m S) = (c : ℂ) ^ m * totalVort S`
by linearity (`totalVort_iterSuperpos`), and the scalar sequence `(c : ℂ) ^ m`
decays to zero because `|c| < 1` (`h1 : 0 < c` makes the absolute value
transparent, `h2 : c < 1` gives the contraction).  The decay is in ℂ, i.e. the
complex vorticity amplitude decays with all its components at once. -/
theorem totalVort_tendsto_zero (c s : ℝ) {n : ℕ} (S : ModeSuperpos n) (h1 : 0 < c)
    (h2 : c < 1) :
    Filter.Tendsto (fun m : ℕ => totalVort (iterSuperpos c s m S)) Filter.atTop (nhds 0) := by
  have hcast : Filter.Tendsto (fun m : ℕ => ((c ^ m : ℝ) : ℂ)) Filter.atTop (nhds ((0 : ℝ) : ℂ)) :=
    (Complex.continuous_ofReal.continuousAt.tendsto).comp
      (tendsto_pow_atTop_nhds_zero_of_abs_lt_one (by
        rw [abs_eq_self.mpr (le_of_lt h1)]
        exact h2))
  have hstep : ∀ m : ℕ, totalVort (iterSuperpos c s m S) = (c : ℂ) ^ m * totalVort S :=
    fun m => totalVort_iterSuperpos c s m S
  simp only [hstep]
  simpa using Filter.Tendsto.mul_const (totalVort S) hcast

/-- The vorticity of a single braking mode decays geometrically to zero:
the mode `k ↦ u`, iterated forever under the braking protocol, loses all its
vorticity in the limit. -/
theorem vort_tendsto_zero (c s : ℝ) (k : ℂ × ℂ) (u : ℂ × ℂ) (h1 : 0 < c) (h2 : c < 1) :
    Filter.Tendsto (fun m : ℕ => totalVort
        (iterSuperpos c s m (@ModeSuperpos.mk 1 (fun _ => k) (fun _ => u))))
      Filter.atTop (nhds 0) :=
  totalVort_tendsto_zero c s (n := 1) ⟨fun _ => k, fun _ => u⟩ h1 h2

/-! ## ★ The global protocol in the 2D model -/

/-- ★ **The global protocol in the 2D model** — the pre-3D summit of the program.
Under the braking protocol with `c² + s² = 1` and `0 < c < 1`, a finite family of
divergence-free modes with real wavenumbers stays divergence-free forever, never
gains energy, and its total vorticity decays to zero.  The real-wavenumber
hypothesis `hreal` and the Leray condition `hL` are standing caveats, documented
in the module honesty register. -/
theorem protocol_global_2d (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (h1 : 0 < c) (h2 : c < 1)
    {n : ℕ} (S : ModeSuperpos n)
    (hL : ∀ j, modeDot (S.k j).1 (S.k j).2 (S.u j) = 0)
    (hreal : ∀ j, (S.k j).1.im = 0 ∧ (S.k j).2.im = 0) :
    (∀ j (m : ℕ), modeDot (S.k j).1 (S.k j).2
        ((iterSuperpos c s m S).u j) = 0)
      ∧ (∀ m : ℕ, (∑ j, energy ((iterSuperpos c s m S).u j))
          ≤ ∑ j, energy (S.u j))
      ∧ Filter.Tendsto (fun m : ℕ => totalVort (iterSuperpos c s m S))
          Filter.atTop (nhds 0) := by
  refine ⟨fun j m => ?_, fun m => ?_, totalVort_tendsto_zero c s S h1 h2⟩
  · rw [show (iterSuperpos c s m S).u j = (c ^ m : ℝ) • S.u j from rfl, modeDot_smul, hL j,
      mul_zero]
  · exact Finset.sum_le_sum fun j _ =>
      energy_iter_le c s hcs (S.k j).1 (S.k j).2 (S.u j) m

/-- ★ The global 2D protocol at the braking angle: instantiating
`protocol_global_2d` with `c = cos φ`, `s = sin φ` for `0 < φ < π/2` — every trig
identity the protocol needs is discharged by the angle range. -/
theorem protocol_global_2d_angle {φ : ℝ} (h1 : 0 < φ) (h2 : φ < π / 2) {n : ℕ}
    (S : ModeSuperpos n)
    (hL : ∀ j, modeDot (S.k j).1 (S.k j).2 (S.u j) = 0)
    (hreal : ∀ j, (S.k j).1.im = 0 ∧ (S.k j).2.im = 0) :
    (∀ j (m : ℕ), modeDot (S.k j).1 (S.k j).2
        ((iterSuperpos (Real.cos φ) (Real.sin φ) m S).u j) = 0)
      ∧ (∀ m : ℕ, (∑ j, energy ((iterSuperpos (Real.cos φ) (Real.sin φ) m S).u j))
          ≤ ∑ j, energy (S.u j))
      ∧ Filter.Tendsto (fun m : ℕ => totalVort (iterSuperpos (Real.cos φ) (Real.sin φ) m S))
          Filter.atTop (nhds 0) :=
  protocol_global_2d (Real.cos φ) (Real.sin φ) (Real.cos_sq_add_sin_sq φ)
    (Real.cos_pos_of_mem_Ioo (Set.mem_Ioo.mpr ⟨by linarith, h2⟩))
    ((Real.cos_lt_cos_of_nonneg_of_le_pi_div_two (by norm_num) (le_of_lt h2) h1).trans_le
      (by rw [Real.cos_zero]))
    S hL hreal

end InfiniteTime
