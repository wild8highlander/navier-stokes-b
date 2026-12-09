/-
Copyright (c) 2026 the navier-stokes-b formalization project.
Released under the Apache 2.0 license as described in the repository LICENSE.
-/
import Mathlib

/-!
# The KdV soliton — the first full PDE proof of the program (Section 4)

This module machine-checks, pointwise and as functions, that the traveling wave
`u = (c/2) · sech²(√c (x − c t) / 2)` solves the Korteweg–de Vries equation
`u_t + 6 · u · u_x + u_xxx = 0`.  All three spatial derivatives and the time
derivative are constructed via `HasDerivAt`; the final assembly
(`soliton_solves_kdv`, ★) rewrites each `deriv` through its `HasDerivAt.deriv`
slope and watches `−c·F' + 6·F·F' + F'''` cancel to `0` by `ring` once the ODE
form `F'' = c·F − 3·F²` is differentiated into `F''' = c·F' − 6·F·F'`.

The working definitions:
* `sechR y = (cosh y)⁻¹` — the hyperbolic secant (README form), with the working
  identity `sechR y ^ 2 = 1 − tanh y ^ 2` proved from `cosh² − sinh² = 1`;
* `profile c y = (c/2) · sechR (√c y / 2)²` — the soliton profile `F`, with `u = F(x − c t)`;
* `profileDeriv c y` — the explicit first derivative `F'(y) = −(c√c/2)·tanh(√c y/2)·sech²(√c y/2)`;
* `profile1 c y = c · F − 3 · F²` — the ODE form (the value of `F''`, per the README);
* `profile2 c y = c · F' − 6 · F · F'` — the differentiated ODE form (the value of `F'''`);
* `soliton c x t = profile c (x − c·t)` — the traveling wave itself.

The proof ladder: elementary sech/tanh lemmas → the tanh chain rule
(`hasDerivAt_tanh`) and the affine shifts (`hasDerivAt_shift`, `hasDerivAt_travel`)
→ three composition rungs along an arbitrary inner curve → the audited rungs
`profile_hasDeriv2` / `profile_hasDeriv3` at the profile itself → the soliton
`HasDerivAt` facts in `x` and in `t` → ★ `soliton_solves_kdv`.

## Honesty register

* **The Miura map is open.** The inverse-scattering route to KdV (the map
  `u ↦ 3·u − ∂_x(u)²` carrying Schrödinger potentials to KdV potentials) is NOT
  formalized in this module, and no theorem here claims it.  It is the documented
  gap of Section 4, kept open on purpose — honesty over completeness.
* **Note on the README sketch** `deriv (profile c) = profile1 c`: as written that
  equation is false (`F'` is odd in `y`, while `c·F − 3·F²` is even).  The audited
  rung is therefore stated in its true second-derivative form
  `HasDerivAt (deriv (profile c)) (profile1 c y) y` (`profile_hasDeriv2`), and its
  pointwise reading `deriv (deriv (profile c)) y = profile1 c y` (`profile_ode`)
  is exactly the README's ODE form `F'' = c·F − 3·F²`.
-/

namespace Section4

/-! ## The hyperbolic secant and its working form -/

/-- `sechR y` is the hyperbolic secant of `y`, in the README form `sechR y = (cosh y)⁻¹`. -/
noncomputable def sechR (y : ℝ) : ℝ := 1 / Real.cosh y

/-- The working identity `sech² y = 1 − tanh² y`, proved from `cosh² y − sinh² y = 1`. -/
theorem sechR_sq_eq (y : ℝ) : sechR y ^ 2 = 1 - Real.tanh y ^ 2 := by
  have hcs : Real.cosh y ^ 2 - Real.sinh y ^ 2 = 1 := Real.cosh_sq_sub_sinh_sq y
  have hc0 : Real.cosh y ≠ 0 := ne_of_gt (Real.cosh_pos y)
  have key : (1 - Real.sinh y ^ 2 / Real.cosh y ^ 2) * Real.cosh y ^ 2 = 1 := by
    rw [sub_mul, one_mul, div_mul_cancel₀ _ (pow_ne_zero 2 hc0)]
    exact hcs
  simp only [sechR]
  rw [div_pow, one_pow, Real.tanh_eq_sinh_div_cosh, div_pow, div_eq_iff (pow_ne_zero 2 hc0)]
  exact key.symm

/-- `tanh² y < 1` — the strict contraction underlying the soliton's decay. -/
theorem tanh_sq_lt_one (y : ℝ) : Real.tanh y ^ 2 < 1 := by
  have hcs : Real.cosh y ^ 2 - Real.sinh y ^ 2 = 1 := Real.cosh_sq_sub_sinh_sq y
  have hlt : Real.sinh y ^ 2 < Real.cosh y ^ 2 := by linarith
  rw [Real.tanh_eq_sinh_div_cosh, div_pow]
  exact (div_lt_one (pow_pos (Real.cosh_pos y) 2)).mpr hlt

/-! ## The soliton profile and the ODE data -/

/-- The soliton profile `F`: `profile c y = (c/2) · sech²(√c · y / 2)`, with `u = F(x − c·t)`. -/
noncomputable def profile (c y : ℝ) : ℝ := c / 2 * sechR (Real.sqrt c * y / 2) ^ 2

/-- The explicit first derivative of the profile:
`F'(y) = −(c·√c/2) · tanh(√c·y/2) · sech²(√c·y/2)`. -/
noncomputable def profileDeriv (c y : ℝ) : ℝ :=
  -(c * Real.sqrt c / 2) * (Real.tanh (Real.sqrt c * y / 2) * sechR (Real.sqrt c * y / 2) ^ 2)

/-- The ODE form `F'' = c·F − 3·F²` (README): the right-hand side of the profile ODE. -/
noncomputable def profile1 (c y : ℝ) : ℝ := c * profile c y - 3 * profile c y ^ 2

/-- The differentiated ODE form `F''' = c·F' − 6·F·F'`. -/
noncomputable def profile2 (c y : ℝ) : ℝ :=
  c * profileDeriv c y - 6 * profile c y * profileDeriv c y

/-- The traveling wave: `soliton c x t = F(x − c·t)` with `F = profile c`. -/
noncomputable def soliton (c x t : ℝ) : ℝ := profile c (x - c * t)

/-! ## The tanh chain rule and the affine shifts -/

/-- The derivative of `Real.tanh`: `tanh' w = 1 − tanh² w`, from `tanh = sinh / cosh`. -/
theorem hasDerivAt_tanh (w : ℝ) : HasDerivAt Real.tanh (1 - Real.tanh w ^ 2) w := by
  have hc0 : Real.cosh w ≠ 0 := ne_of_gt (Real.cosh_pos w)
  have hdiv : HasDerivAt (fun z => Real.sinh z / Real.cosh z)
      ((Real.cosh w * Real.cosh w - Real.sinh w * Real.sinh w) / Real.cosh w ^ 2) w :=
    (Real.hasDerivAt_sinh w).div (Real.hasDerivAt_cosh w) hc0
  have hfun : (fun z => Real.sinh z / Real.cosh z) = Real.tanh :=
    funext fun z => (Real.tanh_eq_sinh_div_cosh z).symm
  rw [hfun] at hdiv
  have hEq : (1 : ℝ) - Real.tanh w ^ 2
      = (Real.cosh w * Real.cosh w - Real.sinh w * Real.sinh w) / Real.cosh w ^ 2 := by
    rw [Real.tanh_eq_sinh_div_cosh, div_pow, eq_div_iff (pow_ne_zero 2 hc0), sub_mul, one_mul,
      div_mul_cancel₀ _ (pow_ne_zero 2 hc0), pow_two, pow_two]
  rw [hEq]
  exact hdiv

/-- Shift by a constant has slope `1`: `d/ds (s − k) = 1`. -/
theorem hasDerivAt_shift (k z : ℝ) : HasDerivAt (fun s => s - k) 1 z :=
  (hasDerivAt_id' z).sub_const k

/-- The traveling-wave argument `s ↦ x − c·s` has slope `−c`. -/
theorem hasDerivAt_travel (x c z : ℝ) :
    HasDerivAt (fun s => x - c * s) (0 - c * 1) z :=
  (hasDerivAt_const z x).sub ((hasDerivAt_id z).const_mul c)

/-! ## The composition rungs along an arbitrary inner curve -/

/-- Rung 1: `d/dz [F(w z)] = F'(w z) · w'` for the soliton profile `F`. -/
theorem profile_comp_deriv (c : ℝ) {W : ℝ → ℝ} {W' : ℝ} {x : ℝ} (hw : HasDerivAt W W' x) :
    HasDerivAt (fun z => profile c (W z)) (profileDeriv c (W x) * W') x := by
  have hW2 : HasDerivAt (fun z => Real.sqrt c * W z / 2) (Real.sqrt c * W' / 2) x :=
    (hw.const_mul (Real.sqrt c)).div_const 2
  have hu : HasDerivAt (fun z => Real.tanh (Real.sqrt c * W z / 2))
      ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2) * (Real.sqrt c * W' / 2)) x :=
    (hasDerivAt_tanh (Real.sqrt c * W x / 2)).comp x hW2
  have hsq : HasDerivAt (fun z => Real.tanh (Real.sqrt c * W z / 2) * Real.tanh (Real.sqrt c * W z / 2))
      ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2) * (Real.sqrt c * W' / 2) * Real.tanh (Real.sqrt c * W x / 2)
        + Real.tanh (Real.sqrt c * W x / 2) * ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2)
          * (Real.sqrt c * W' / 2))) x :=
    hu.mul hu
  have hsub : HasDerivAt (fun z => 1 - Real.tanh (Real.sqrt c * W z / 2) * Real.tanh (Real.sqrt c * W z / 2))
      (0 - ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2) * (Real.sqrt c * W' / 2)
          * Real.tanh (Real.sqrt c * W x / 2)
        + Real.tanh (Real.sqrt c * W x / 2) * ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2)
          * (Real.sqrt c * W' / 2)))) x :=
    (hasDerivAt_const x (1 : ℝ)).sub hsq
  simp only [profile, sechR_sq_eq]
  simp only [pow_two]
  have hEq : profileDeriv c (W x) * W'
      = c / 2 * (0 - ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2) * (Real.sqrt c * W' / 2)
            * Real.tanh (Real.sqrt c * W x / 2)
          + Real.tanh (Real.sqrt c * W x / 2) * ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2)
            * (Real.sqrt c * W' / 2)))) := by
    simp only [profileDeriv, sechR_sq_eq]
    ring
  rw [hEq]
  exact hsub.const_mul (c / 2)

/-- Rung 2: `d/dz [F'(w z)] = F''(w z) · w'`, i.e. the ODE form travels down the chain.
(The `0 ≤ c` hypothesis is the exact domain of validity: the ODE identity uses
`√c·√c = c`, which for `Real.sqrt` holds iff `c ≥ 0`; for `c < 0` the profile is the
constant `c/2` while `profile1 c y = −c²/4 ≠ 0`, so the unhypothesized statement is
false. Every use of this rung in the module instantiates it with `c > 0`.) -/
theorem profileDeriv_comp_deriv (c : ℝ) {W : ℝ → ℝ} {W' : ℝ} {x : ℝ}
    (hw : HasDerivAt W W' x) (hc : 0 ≤ c) :
    HasDerivAt (fun z => profileDeriv c (W z)) (profile1 c (W x) * W') x := by
  have hW2 : HasDerivAt (fun z => Real.sqrt c * W z / 2) (Real.sqrt c * W' / 2) x :=
    (hw.const_mul (Real.sqrt c)).div_const 2
  have hu : HasDerivAt (fun z => Real.tanh (Real.sqrt c * W z / 2))
      ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2) * (Real.sqrt c * W' / 2)) x :=
    (hasDerivAt_tanh (Real.sqrt c * W x / 2)).comp x hW2
  have hsq : HasDerivAt (fun z => Real.tanh (Real.sqrt c * W z / 2) * Real.tanh (Real.sqrt c * W z / 2))
      ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2) * (Real.sqrt c * W' / 2) * Real.tanh (Real.sqrt c * W x / 2)
        + Real.tanh (Real.sqrt c * W x / 2) * ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2)
          * (Real.sqrt c * W' / 2))) x :=
    hu.mul hu
  have hsub : HasDerivAt (fun z => 1 - Real.tanh (Real.sqrt c * W z / 2) * Real.tanh (Real.sqrt c * W z / 2))
      (0 - ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2) * (Real.sqrt c * W' / 2)
          * Real.tanh (Real.sqrt c * W x / 2)
        + Real.tanh (Real.sqrt c * W x / 2) * ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2)
          * (Real.sqrt c * W' / 2)))) x :=
    (hasDerivAt_const x (1 : ℝ)).sub hsq
  have hprod : HasDerivAt (fun z => Real.tanh (Real.sqrt c * W z / 2)
      * (1 - Real.tanh (Real.sqrt c * W z / 2) * Real.tanh (Real.sqrt c * W z / 2)))
      (((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2) * (Real.sqrt c * W' / 2))
          * (1 - Real.tanh (Real.sqrt c * W x / 2) * Real.tanh (Real.sqrt c * W x / 2))
        + Real.tanh (Real.sqrt c * W x / 2) * (0 - ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2)
            * (Real.sqrt c * W' / 2) * Real.tanh (Real.sqrt c * W x / 2)
          + Real.tanh (Real.sqrt c * W x / 2) * ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2)
            * (Real.sqrt c * W' / 2))))) x :=
    hu.mul hsub
  simp only [profileDeriv, sechR_sq_eq]
  simp only [pow_two]
  have hEq : profile1 c (W x) * W'
      = -(c * Real.sqrt c / 2) * (((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2) * (Real.sqrt c * W' / 2))
            * (1 - Real.tanh (Real.sqrt c * W x / 2) * Real.tanh (Real.sqrt c * W x / 2))
          + Real.tanh (Real.sqrt c * W x / 2) * (0 - ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2)
              * (Real.sqrt c * W' / 2) * Real.tanh (Real.sqrt c * W x / 2)
            + Real.tanh (Real.sqrt c * W x / 2) * ((1 - Real.tanh (Real.sqrt c * W x / 2) ^ 2)
              * (Real.sqrt c * W' / 2))))) := by
    simp only [profile1, profile, sechR_sq_eq]
    ring_nf
    rw [Real.sq_sqrt hc]
    ring
  rw [hEq]
  exact hprod.const_mul (-(c * Real.sqrt c / 2))

/-- Rung 3: `d/dz [(c·F − 3·F²)(w z)] = (c·F' − 6·F·F')(w z) · w'` — the ODE form,
differentiated once more, travels down the chain. -/
theorem profile1_comp_deriv (c : ℝ) {W : ℝ → ℝ} {W' : ℝ} {x : ℝ}
    (hw : HasDerivAt W W' x) :
    HasDerivAt (fun z => profile1 c (W z)) (profile2 c (W x) * W') x := by
  have hF : HasDerivAt (fun z => profile c (W z)) (profileDeriv c (W x) * W') x :=
    profile_comp_deriv c hw
  have hA : HasDerivAt (fun z => c * profile c (W z)) (c * (profileDeriv c (W x) * W')) x :=
    hF.const_mul c
  have hB : HasDerivAt (fun z => profile c (W z) ^ 2)
      (2 * profile c (W x) ^ 1 * (profileDeriv c (W x) * W')) x := hF.pow 2
  have hC : HasDerivAt (fun z => 3 * profile c (W z) ^ 2)
      (3 * (2 * profile c (W x) ^ 1 * (profileDeriv c (W x) * W'))) x := hB.const_mul 3
  have hD : HasDerivAt (fun z => c * profile c (W z) - 3 * profile c (W z) ^ 2)
      (c * (profileDeriv c (W x) * W')
        - 3 * (2 * profile c (W x) ^ 1 * (profileDeriv c (W x) * W'))) x :=
    hA.sub hC
  have hEq : profile2 c (W x) * W'
      = c * (profileDeriv c (W x) * W')
        - 3 * (2 * profile c (W x) ^ 1 * (profileDeriv c (W x) * W')) := by
    simp only [profile2, profileDeriv, profile, sechR_sq_eq, pow_one]
    ring
  rw [hEq]
  exact hD

/-! ## The audited rungs at the profile itself -/

/-- The profile is differentiable, with the explicit slope `profileDeriv c y`. -/
theorem profile_hasDeriv (c : ℝ) (hc : 0 < c) (y : ℝ) :
    HasDerivAt (profile c) (profileDeriv c y) y := by
  have h := profile_comp_deriv c (x := y) (hasDerivAt_id y)
  have hEq : profileDeriv c y = profileDeriv c (id y) * 1 := by
    rw [id_eq, mul_one]
  rw [hEq]
  exact h

/-- ★ The second-derivative rung: the function `deriv (profile c)` has derivative
`profile1 c y` at `y` — the ODE form `F'' = c·F − 3·F²` read through `HasDerivAt`.
(This is the audited rung; see the honesty register for the README's first-derivative
typo `deriv (profile c) = profile1 c`.) -/
theorem profile_hasDeriv2 (c : ℝ) (hc : 0 < c) (y : ℝ) :
    HasDerivAt (deriv (profile c)) (profile1 c y) y := by
  have hfun : deriv (profile c) = fun z => profileDeriv c z :=
    funext fun z => (profile_hasDeriv c hc z).deriv
  rw [hfun]
  have h := profileDeriv_comp_deriv c (x := y) (hasDerivAt_id y) hc.le
  have hEq : profile1 c y = profile1 c (id y) * 1 := by
    rw [id_eq, mul_one]
  rw [hEq]
  exact h

/-- ★ The third-derivative rung: `deriv (deriv (profile c))` has derivative
`profile2 c y` at `y` — the differentiated ODE form `F''' = c·F' − 6·F·F'`. -/
theorem profile_hasDeriv3 (c : ℝ) (hc : 0 < c) (y : ℝ) :
    HasDerivAt (deriv (deriv (profile c))) (profile2 c y) y := by
  have hfun : deriv (deriv (profile c)) = fun z => profile1 c z :=
    funext fun z => (profile_hasDeriv2 c hc z).deriv
  rw [hfun]
  have h := profile1_comp_deriv c (x := y) (hasDerivAt_id y)
  have hEq : profile2 c y = profile2 c (id y) * 1 := by
    rw [id_eq, mul_one]
  rw [hEq]
  exact h

/-- The pointwise ODE form of the profile: `deriv (deriv (profile c)) y = profile1 c y`,
i.e. `F'' = c·F − 3·F²` exactly as the README states it. -/
theorem profile_ode (c : ℝ) (hc : 0 < c) (y : ℝ) :
    deriv (deriv (profile c)) y = profile1 c y :=
  (profile_hasDeriv2 c hc y).deriv

/-! ## The soliton as a function of space and time -/

/-- The soliton, as a function of the spatial variable, has derivative `F'(x − c·t)`. -/
theorem soliton_hasDerivAt_x (c : ℝ) (hc : 0 < c) (x t : ℝ) :
    HasDerivAt (fun ξ => soliton c ξ t) (profileDeriv c (x - c * t)) x := by
  have hEq : profileDeriv c (x - c * t) = profileDeriv c (x - c * t) * 1 := by
    rw [mul_one]
  rw [hEq]
  exact (profile_comp_deriv c (x := x) (hasDerivAt_shift (c * t) x))

/-- The soliton, as a function of time, has derivative `−c · F'(x − c·t)`. -/
theorem soliton_hasDerivAt_t (c : ℝ) (hc : 0 < c) (x t : ℝ) :
    HasDerivAt (fun τ => soliton c x τ) (-(c * profileDeriv c (x - c * t))) t := by
  have hEq : -(c * profileDeriv c (x - c * t))
      = profileDeriv c (x - c * t) * (0 - c * 1) := by
    rw [zero_sub, mul_one, ← neg_mul, mul_comm]
  rw [hEq]
  exact (profile_comp_deriv c (x := t) (hasDerivAt_travel x c t))

/-- The third spatial derivative rung for the soliton: `deriv (deriv (fun ξ => soliton c ξ t))`
has derivative `F'''(x − c·t)` at `x`. -/
theorem soliton_hasDerivAt_xxx (c : ℝ) (hc : 0 < c) (x t : ℝ) :
    HasDerivAt (deriv (deriv (fun ξ => soliton c ξ t))) (profile2 c (x - c * t)) x := by
  have hfun1 : deriv (fun ξ => soliton c ξ t) = fun ξ => profileDeriv c (ξ - c * t) :=
    funext fun ξ => (soliton_hasDerivAt_x c hc ξ t).deriv
  have hfun2 : deriv (deriv (fun ξ => soliton c ξ t)) = fun ξ => profile1 c (ξ - c * t) := by
    rw [hfun1]
    funext ξ
    have heq : profile1 c (ξ - c * t) = profile1 c (ξ - c * t) * 1 := by
      rw [mul_one]
    rw [heq]
    exact (profileDeriv_comp_deriv c (x := ξ) (hasDerivAt_shift (c * t) ξ) hc.le).deriv
  rw [hfun2]
  have hEq : profile2 c (x - c * t) = profile2 c (x - c * t) * 1 := by
    rw [mul_one]
  rw [hEq]
  exact (profile1_comp_deriv c (x := x) (hasDerivAt_shift (c * t) x))

/-! ## ★ The KdV equation -/

/-- ★ **The KdV soliton, verified pointwise.**  For every `c > 0` and every `(x, t)`,
the traveling wave `soliton c x t = F(x − c·t)` with
`F(y) = (c/2) · sech²(√c·y/2)` satisfies
`u_t + 6·u·u_x + u_xxx = 0`, where `u_t` is the time derivative, `u_x` the first
spatial derivative and `u_xxx` the third spatial derivative, all constructed via
`HasDerivAt`. -/
theorem soliton_solves_kdv (c : ℝ) (hc : 0 < c) (x t : ℝ) :
    deriv (fun τ => soliton c x τ) t
      + 6 * soliton c x t * deriv (fun ξ => soliton c ξ t) x
      + deriv (deriv (deriv (fun ξ => soliton c ξ t))) x = 0 := by
  rw [(soliton_hasDerivAt_t c hc x t).deriv, (soliton_hasDerivAt_x c hc x t).deriv,
    (soliton_hasDerivAt_xxx c hc x t).deriv]
  simp only [soliton, profile2]
  ring

/-! ## Positivity, sharpness and symmetries of the profile -/

/-- The profile is strictly positive: `0 < F(y)` for `c > 0`. -/
theorem profile_pos (c : ℝ) (hc : 0 < c) (y : ℝ) : 0 < profile c y := by
  have h1 : profile c y = c / 2 * (1 - Real.tanh (Real.sqrt c * y / 2) ^ 2) := by
    simp only [profile, sechR_sq_eq]
  rw [h1]
  exact mul_pos (div_pos hc two_pos) (sub_pos.mpr (tanh_sq_lt_one _))

/-- The profile never exceeds its amplitude: `F(y) ≤ c/2`. -/
theorem profile_le (c : ℝ) (hc : 0 < c) (y : ℝ) : profile c y ≤ c / 2 := by
  have h1 : profile c y = c / 2 * (1 - Real.tanh (Real.sqrt c * y / 2) ^ 2) := by
    simp only [profile, sechR_sq_eq]
  have hX : 1 - Real.tanh (Real.sqrt c * y / 2) ^ 2 ≤ 1 := by
    linarith [sq_nonneg (Real.tanh (Real.sqrt c * y / 2))]
  rw [h1]
  exact le_trans (mul_le_mul_of_nonneg_left hX (div_nonneg hc.le (by norm_num)))
    (by rw [mul_one])

/-- The amplitude is attained at the wave center: `F(0) = c/2`. -/
theorem profile_max_at_zero (c : ℝ) : profile c 0 = c / 2 := by
  simp only [profile, sechR_sq_eq, mul_zero, zero_div, Real.tanh_zero,
    zero_pow (show (2:ℕ) ≠ 0 by norm_num), sub_zero, mul_one]

/-- The profile is even: `F(−y) = F(y)` — the soliton is symmetric about its crest. -/
theorem profile_even (c y : ℝ) : profile c (-y) = profile c y := by
  simp only [profile, sechR, mul_neg, neg_div, Real.cosh_neg]

end Section4
