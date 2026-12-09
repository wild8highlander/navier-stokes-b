/-
Copyright (c) 2025 the nsb-lab-research project. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: nsb-lab-research reconstruction team
-/
import Mathlib
import BrakingForm
import LagrangeScrew

/-!
# Bridge3D — the discrete ↔ continuous ↔ uniform-vorticity bridge

This module is the bridge between three decay descriptions of the reconstructed
3D Navier–Stokes pipeline:

1. **Discrete per-cycle braking decay.**  The `Protocol` layer of `BrakingForm` shows
   that each capture cycle multiplies the amplitude by the braking factor
   `cos (dt · θ_b)`; `Protocol.protocol_ode_form` converts the `M`-th power of the
   per-step factor into a single exponential of the accumulated effective damping
   `Protocol.gammaEff dt = -log (cos (dt · θ_b)) / dt` — the log decrement per unit
   time (`discrete_decay_matches_exp`).

2. **Continuous exponential envelope.**  The canonical model is the envelope
   `ω t = ω₀ · e^(-γ t)` (`envelope`), and the predicate
   `HypothesisExpDecay ω` abstracts exactly what the BKM-style budget needs from a
   decay: a strictly positive damping rate `γ`, an amplitude `ω₀` and the pointwise
   bound `ω t ≤ ω₀ · e^(-γ t)` on the half-line.  Both `tube_model_satisfies_hypothesis`
   (the envelope itself) and `lag_screw_satisfies_hypothesis` (the driven-triad
   envelope with amplitude `ω_L = LagrangeScrew.lagrangeOmega g a`) are certified
   instances of the hypothesis.

3. **Uniform vorticity budget.**  On any time window `[0, T]` the time integral of the
   vorticity envelope is bounded *uniformly in `T`* by the `BKM (Babenko–Kalandiya–
   Mukhamadiev / Beale–Kato–Majda-style) ceiling `ω₀ / γ`
   (`uniform_integrability`), and the same bound transports to *any* function
   satisfying the hypothesis (`bkm_style_bound`): no blow-up of the time-integrated
   vorticity as `T → ∞`.

Chain:  discrete cycle decrement → log decrement `γ_eff` → exponential envelope →
`∫₀ᵀ ω ≤ ω₀/γ` uniformly in `T` — the BKM-style bound.
-/

noncomputable section

namespace Bridge3D

/-- The exponential-decay hypothesis on a vorticity envelope `ω : ℝ → ℝ`: the damping
rate `γ` is strictly positive, the amplitude is `ω₀`, and `ω` is dominated by the
canonical envelope `ω₀ · e^(-γ t)` pointwise on the nonnegative half-line.  This is
the interface consumed by `bkm_style_bound`; the canonical instance is certified in
`tube_model_satisfies_hypothesis` and the screw instance in
`lag_screw_satisfies_hypothesis`. -/
structure HypothesisExpDecay (ω : ℝ → ℝ) where
  ω₀ : ℝ
  γ : ℝ
  hγ : 0 < γ
  prop : ∀ t : ℝ, 0 ≤ t → ω t ≤ ω₀ * Real.exp (-(γ * t))

/-- The canonical exponential envelope `t ↦ ω₀ · e^(-γ t)` — the model whose time
integral is computed exactly in `uniform_integrability` (via the antiderivative
`antiderivEnv`) and which witnesses the hypothesis in
`tube_model_satisfies_hypothesis`. -/
def envelope (ω₀ γ : ℝ) : ℝ → ℝ := fun t => ω₀ * Real.exp (-(γ * t))

/-- The antiderivative of the envelope used for the fundamental-theorem computation in
`uniform_integrability`: `t ↦ e^(-γ t) · (-(ω₀ / γ))`, whose derivative is exactly
`envelope ω₀ γ t = ω₀ · e^(-γ t)`. -/
def antiderivEnv (ω₀ γ : ℝ) : ℝ → ℝ := fun t => Real.exp (-(γ * t)) * -(ω₀ / γ)

/-- ★ Uniform integrability of the exponential envelope: `∫₀ᵀ ω₀ e^(-γ t) dt ≤ ω₀ / γ`
with a bound *independent of the window length `T`* — the BKM-style uniform vorticity
budget (no blow-up as `T → ∞`).  Proof: elementary fundamental theorem of calculus,
no measure-theoretic input beyond `intervalIntegral.integral_eq_sub_of_hasDerivAt` —
the antiderivative `antiderivEnv ω₀ γ` has derivative `envelope ω₀ γ` everywhere, so
the integral equals `ω₀(1 - e^(-γ T))/γ`, and the last term is nonnegative. -/
theorem uniform_integrability (ω₀ γ T : ℝ) (hω₀ : 0 ≤ ω₀) (hγ : 0 < γ) (hT : 0 ≤ T) :
    ∫ t in (0:ℝ)..T, envelope ω₀ γ t ≤ ω₀ / γ := by
  have hcont : Continuous (envelope ω₀ γ) := by
    show Continuous fun t => ω₀ * Real.exp (-(γ * t))
    exact continuous_const.mul (Real.continuous_exp.comp
      (continuous_const.mul continuous_id).neg)
  have hF' : ∀ x ∈ Set.uIcc 0 T, HasDerivAt (antiderivEnv ω₀ γ) (envelope ω₀ γ x) x := by
    intro x _
    have hid : HasDerivAt (fun t => γ * t) (γ * 1) x := (hasDerivAt_id x).const_mul γ
    rw [show (γ * 1 : ℝ) = γ from by ring] at hid
    have hcomp := ((Real.hasDerivAt_exp (-(γ * x))).comp x hid.neg).mul_const (-(ω₀ / γ))
    have hgam : γ ≠ 0 := ne_of_gt hγ
    rw [show (Real.exp (-(γ * x)) * -γ) * -(ω₀ / γ) = ω₀ * Real.exp (-(γ * x)) from by
      field_simp
      ring] at hcomp
    exact hcomp
  have hint : ∫ t in (0:ℝ)..T, envelope ω₀ γ t
      = (ω₀ / γ) - (ω₀ / γ) * Real.exp (-(γ * T)) := by
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF' (hcont.intervalIntegrable 0 T)]
    simp only [antiderivEnv]
    simp [Real.exp_zero]
    ring
  calc ∫ t in (0:ℝ)..T, envelope ω₀ γ t
      = (ω₀ / γ) - (ω₀ / γ) * Real.exp (-(γ * T)) := hint
    _ ≤ ω₀ / γ := (sub_le_self_iff _).2
        (mul_nonneg (div_nonneg hω₀ (le_of_lt hγ)) (Real.exp_nonneg _))

/-- ★ The BKM-style bound for an abstract decay: any vorticity `ω` satisfying
`HypothesisExpDecay ω` obeys `∫₀ᵀ ω ≤ ω₀ / γ` on every window `[0, T]`, uniformly in
`T`.  Proof: pointwise domination `ω ≤ envelope ω₀ γ` on the window (the hypothesis
`prop`) feeds `intervalIntegral.integral_mono_on`, then `uniform_integrability` bounds
the envelope integral.
*Statement adaptations*: (i) the extra hypothesis `hω₀ : 0 ≤ H.ω₀` — without a
nonnegative amplitude the audited conclusion is false for `ω = envelope` itself
(negative `ω₀` makes `ω₀(1 - e^(-γ T))/γ > ω₀/γ`); (ii) the integrability hypothesis
`hωi : IntervalIntegrable ω 0 T` — pointwise domination alone does not give Bochner
integrability of the dominated function, and `integral_mono` requires it. -/
theorem bkm_style_bound {ω : ℝ → ℝ} (H : HypothesisExpDecay ω) (T : ℝ) (hT : 0 ≤ T)
    (hω₀ : 0 ≤ H.ω₀) (hωi : IntervalIntegrable ω MeasureTheory.volume 0 T) :
    ∫ t in (0:ℝ)..T, ω t ≤ H.ω₀ / H.γ := by
  have henvcont : Continuous (envelope H.ω₀ H.γ) := by
    show Continuous fun t => H.ω₀ * Real.exp (-(H.γ * t))
    exact continuous_const.mul (Real.continuous_exp.comp
      (continuous_const.mul continuous_id).neg)
  have henv : ∫ t in (0:ℝ)..T, ω t ≤ ∫ t in (0:ℝ)..T, envelope H.ω₀ H.γ t :=
    intervalIntegral.integral_mono_on hT hωi (henvcont.intervalIntegrable 0 T)
      (fun t ht => H.prop t (Set.mem_Icc.mp ht).1)
  exact le_trans henv (uniform_integrability H.ω₀ H.γ T hω₀ H.hγ hT)

/-- ★ The discrete per-cycle braking decay matches the exponential envelope law:
`(cos (dt · θ_b))^M = exp (-γ_eff · (M · dt))` with the effective damping constant
`γ_eff = Protocol.gammaEff dt = -log (cos (dt · θ_b)) / dt` — the README's "log
decrement" identity.  Proof: direct application of `Protocol.protocol_ode_form`, the
audited finite-step protocol law of `BrakingForm`. -/
theorem discrete_decay_matches_exp (dt : ℝ) (hdt : 0 < dt)
    (hφ1 : -(Real.pi / 2) < dt * Section1.θ_b) (hφ2 : dt * Section1.θ_b < Real.pi / 2) (M : ℕ) :
    Real.cos (dt * Section1.θ_b) ^ M
      = Real.exp (-(Protocol.gammaEff dt * (M * dt))) :=
  Protocol.protocol_ode_form hdt hφ1 hφ2 M

/-- ★ The canonical tube model satisfies the decay hypothesis: the exponential
envelope `t ↦ ω₀ · e^(-γ t)` is a `HypothesisExpDecay` with amplitude `ω₀` and rate
`γ` — the pointwise bound is `e^(-γ t) ≤ e^(-γ t)`, i.e. reflexivity.
*Statement adaptation*: `HypothesisExpDecay` is a data structure (not a `Prop`), so the
audited theorem is stated as the existence of the certified witness with the amplitude
and rate pinned by the conjunction `H.ω₀ = ω₀ ∧ H.γ = γ`. -/
theorem tube_model_satisfies_hypothesis (ω₀ γ : ℝ) (hγ : 0 < γ) :
    ∃ H : HypothesisExpDecay (envelope ω₀ γ), H.ω₀ = ω₀ ∧ H.γ = γ := by
  refine ⟨⟨ω₀, γ, hγ, fun t _ => le_refl _⟩, rfl, rfl⟩

/-- ★ The driven-triad envelope enters the BKM budget with amplitude
`ω_L = LagrangeScrew.lagrangeOmega g a = 3g/(2πa²)` (the Lagrange rotation rate of
the screw): the exponential envelope `t ↦ ω_L · e^(-γ t)` is a
`HypothesisExpDecay` — again the pointwise bound is reflexivity.  This is the hookup
between the screw dynamics of `LagrangeScrew` and the uniform vorticity budget of
this module. -/
theorem lag_screw_satisfies_hypothesis (g a γ : ℝ) (hg : 0 < g) (ha : a ≠ 0) (hγ : 0 < γ) :
    ∃ H : HypothesisExpDecay
        (fun t => LagrangeScrew.lagrangeOmega g a * Real.exp (-(γ * t))),
      H.ω₀ = LagrangeScrew.lagrangeOmega g a ∧ H.γ = γ := by
  refine ⟨⟨LagrangeScrew.lagrangeOmega g a, γ, hγ, fun t _ => le_refl _⟩, rfl, rfl⟩

/-- ★ The triad BKM bound, existence form: there is a finite ceiling `B` for the
time-integrated vorticity of the driven-triad envelope `t ↦ ω_L · e^(-γ t)` with
`ω_L = LagrangeScrew.lagrangeOmega g a`, uniformly in the window length `T` — no
blow-up of the time-integrated vorticity as `T → ∞`.  Proof: `uniform_integrability`
provides the explicit witness `B = ω_L / γ`, which is positive because `ω_L` is
(positive numerator `3g`, positive denominator `2πa²`). -/
theorem triad_bkm_bound (g a γ : ℝ) (hg : 0 < g) (ha : a ≠ 0) (hγ : 0 < γ) :
    ∃ B : ℝ, 0 < B ∧ ∀ T : ℝ, 0 ≤ T →
      ∫ t in (0:ℝ)..T, LagrangeScrew.lagrangeOmega g a * Real.exp (-(γ * t)) ≤ B := by
  have ha2 : 0 < a ^ 2 := sq_pos_of_ne_zero ha
  have hωL : 0 < LagrangeScrew.lagrangeOmega g a := by
    simp only [LagrangeScrew.lagrangeOmega]
    exact div_pos (mul_pos (by norm_num) hg)
      (mul_pos (by linarith [Real.pi_pos]) ha2)
  refine ⟨LagrangeScrew.lagrangeOmega g a / γ, div_pos hωL hγ, fun T hT => ?_⟩
  show ∫ t in (0:ℝ)..T, envelope (LagrangeScrew.lagrangeOmega g a) γ t
      ≤ LagrangeScrew.lagrangeOmega g a / γ
  exact uniform_integrability _ γ T (le_of_lt hωL) hγ hT

/-- ★ The triad BKM bound, value form: the uniform ceiling is exactly
`ω_L / γ` with `ω_L = LagrangeScrew.lagrangeOmega g a = 3g/(2πa²)` — the explicit
uniform vorticity budget of the driven triad.  Proof: the integrand is
definitionally `envelope ω_L γ`, and `uniform_integrability` gives the bound with
the explicit value (the positivity hypotheses feed the nonnegative-amplitude side
condition). -/
theorem triad_bkm_bound_value (g a γ : ℝ) (hg : 0 < g) (ha : a ≠ 0) (hγ : 0 < γ)
    (T : ℝ) (hT : 0 ≤ T) :
    ∫ t in (0:ℝ)..T, LagrangeScrew.lagrangeOmega g a * Real.exp (-(γ * t))
      ≤ LagrangeScrew.lagrangeOmega g a / γ := by
  have ha2 : 0 < a ^ 2 := sq_pos_of_ne_zero ha
  have hωL : 0 < LagrangeScrew.lagrangeOmega g a := by
    simp only [LagrangeScrew.lagrangeOmega]
    exact div_pos (mul_pos (by norm_num) hg)
      (mul_pos (by linarith [Real.pi_pos]) ha2)
  show ∫ t in (0:ℝ)..T, envelope (LagrangeScrew.lagrangeOmega g a) γ t
      ≤ LagrangeScrew.lagrangeOmega g a / γ
  exact uniform_integrability _ γ T (le_of_lt hωL) hγ hT

end Bridge3D
