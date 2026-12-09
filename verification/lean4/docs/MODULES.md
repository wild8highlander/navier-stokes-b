# MODULES.md — a guided tour of every Lean file

> **Navigation:** [lean4](../README.md) › [docs](README.md) › **MODULES.md**

The package `NsbCore` is thirteen modules over Mathlib `v4.14.0`
(`autoImplicit = false`, `relaxedAutoImplicit = false` — every binder is
explicit). Together they carry **352 `theorem` declarations**, counted
independently by three mechanisms that must agree:
`Main.totalVerifiedTheorems` (static, in-source),
`test_theorem_count_matches_main` (pytest, re-derived from the sources),
and `tools/audit/audit_lean.py` (repository audit). The table below is
the live inventory; each module section then walks through the
definitions and the role of every theorem group.

| # | Module | Theorems | Chained from | Provides |
|---|---|---|---|---|
| 1 | [`Foundation.lean`](../Foundation.lean) | 2 | — | the constant `b` |
| 2 | [`Basic.lean`](../Basic.lean) (S1) | 22 | Foundation | rotation algebra of `R_b` |
| 3 | [`BrakingForm.lean`](../BrakingForm.lean) | 47 | Foundation, Basic | the braking protocol, γ_eff, Kirchhoff value |
| 5 | [`ProofChain.lean`](../ProofChain.lean) (S2) | 6 | Foundation | `α`, `L_min`, `γ = α·b·L_min = b` |
| 6 | [`Soliton.lean`](../Soliton.lean) (S4) | 20 | Foundation | KdV soliton, full KdV proof |
| 7 | [`KleinQuartic.lean`](../KleinQuartic.lean) (S5) | 5 | Foundation | Klein quartic dimension bridge |
| 8 | [`InfiniteTime.lean`](../InfiniteTime.lean) (S6) | 13 | Foundation, Basic, BrakingForm | `n → ∞` limits, global 2D protocol |
| 9 | [`Screw3D.lean`](../Screw3D.lean) | 32 | Mathlib only | the screw triad, invariants, confinement |
| 10 | [`LagrangeScrew.lean`](../LagrangeScrew.lean) | 26 | Screw3D | the exact 3D choreography |
| 11 | [`Stability3D.lean`](../Stability3D.lean) | 15 | Screw3D, LagrangeScrew | 6-mode table, bifurcation detector |
| 12 | [`Bridge3D.lean`](../Bridge3D.lean) (S7) | 5 | Foundation…LagrangeScrew | decay hypothesis ⇒ BKM integral part |
| 13 | [`Weak3D.lean`](../Weak3D.lean) (S8) | 56 | Screw3D, LagrangeScrew, Bridge3D | ★ closure: full 3D NS solution |
| — | [`Main.lean`](../Main.lean) | 0 | all | the `check` executable, counter 352 |
| — | [`Tests/AxiomAudit.lean`](../Tests/AxiomAudit.lean) | 0 | all | 91 `#print axioms` lines |

```mermaid
graph LR
  subgraph "2D storey"
    F[Foundation] --> B[Basic] --> BF[BrakingForm] --> CC[CaptureCycle] --> IT[InfiniteTime]
    F --> PC[ProofChain] & SOL[Soliton] & KQ[KleinQuartic]
  end
  subgraph "3D storey"
    S[Screw3D] --> LS[LagrangeScrew] --> ST[Stability3D]
    S & LS & F & B & BF & IT --> BR[Bridge3D] --> W[Weak3D]
    S & LS --> W
  end
```

---

## 1. `Foundation.lean` — the constant (2 theorems)

Namespace `Nsb`. The whole program hangs on one closed-form constant:

```lean
def bCorrection : ℝ := π / (4 * π ^ 2 + 2 * π * √3)   -- = 1/(4π + 2√3)
```

* `bCorrection_pos`, `bCorrection_lt_one` — `0 < b < 1`.

Everything downstream consumes `bCorrection` through `Basic`.

## 2. `Basic.lean` (S1) — rotation algebra (22 theorems)

Numerics and the linear algebra of the braking rotation.

* **Numerics:** `b_pos`, `b_lt_one`, `b_gt_062`, `b_lt_063`
  (`0.062 < b < 0.063`), `sin_` (`sin θ_b = b` with `θ_b = arcsin b`).
* **Cross-product matrix:** `eZ_unit`, `rodrigues_zero`, `eZ_euclid`,
  `crossMatrix_transpose`, `crossMatrix_mul_self`, `crossMatrix_pow_four`,
  `crossMatrix_eZ`, `crossMatrix_eZ_mul_self` — the skew matrix `[eZ]_×`
  behind Rodrigues' formula.
* **Rodrigues rotation:** `rodrigues_orthogonal`, `rodrigues_det_sq`,
  `rodrigues_det_continuous`, `rodrigues_eZ_det` (a determinant identity
  proved by `linear_combination`, replacing a `nlinarith` that did not
  close), `R_b_orthogonal`, `R_b_det_one`, `R_b_preserves_norm` — the
  braking rotation `R_b` is orthogonal with determinant 1.
* **Head/tail identity:** `vecHead_vecTail_zero_scalar`,
  `vecHead_vecTail_zero_row`.

## 3. `BrakingForm.lean` — the protocol algebra (47 theorems)

Three namespaces; this is the largest 2D module.

* **`Braking2D`** (Leray-mode braking): `leray_div_free`,
  `vort_leray`, `vort_brakingStep`, `vort_brakingStep_div_free`,
  `brakingStep_div_free`, `brakingIter_div_free`, `vort_brakingIter`,
  `vort_brakingStep_superpos`, `vort_brakingIter_superpos` — one braking
  step preserves divergence-freeness and the iterated protocol acts on a
  mode by the exact factor `cos^n(dt·θ_b)`; `modeDot_rotVal`,
  `rot_energy`, `leray_energy_mul`, `leray_energy`,
  `brakingStep_energy`, `brakingStep_energy_le`, `geoSum_eq`,
  `bkm_factor` — the geometric-sum energy bound (the BKM factor).
* **`Protocol`** (ODE form and limits): `protocol_ode_form` (the
  amplitude on the grid is exactly `cos(dt·θ_b)^N` — reused verbatim by
  `Weak3D.braking_matches_forced_decay`), `gammaEff_pos`,
  `pow_cos_lt_one`, `cos_pos`, `cos_lt_one`, `theta_b_pos`, and the full
  `sin x / x`, `ln cos` limit chain:
  `tendsto_sin_div_at_zero`, `tendsto_sin_half_div_half`,
  `one_sub_cos_div_sq_eq`, `tendsto_one_sub_cos_div_sq`,
  `tendsto_log_div_sub_one`, `tendsto_log_cos_div_sub_one`,
  `tendsto_log_cos_div_sq`, `tendsto_log_cos_dt_div_sq`,
  `gammaEff_ratio_core`, `gammaEff_ratio_tendsto` —
  `γ_eff(dt)/dt → θ_b²/2`, hence `γ_eff(dt) → 0` as `dt → 0` (the step artifact).
* **`VortexTube`** (the Kirchhoff value): `moment_total`,
  `moment_nonpos`, `b_eq_kirchhoff_value` (`sin θ_b` equals the
  Kirchhoff vortex-tube value), `ode_solution`, `gammaOfSlip_pos`.

## 4. `CaptureCycle.lean` — the capture-cycle derivation of b (48 theorems, 20 definitions)

Formalization of Paper 2 (`papers/correction-b/derivation/capture_cycle.tex`);
revised after the December-2026 audit review — see `docs/AUDIT_FIXES.md`.
The geometry: `revolutionArc R = 2πR`, `collapseChord R = 2R·sin(π/3) = √3R`
(the side of the equilateral triad), `cyclePath R = (4π+2√3)·R`; the constant
is the **radius share** `R / cyclePath R = 1/(4π+2√3) = bCorrection` (one
radius of path per cycle) for every radius — `b_eq_capture_share` is the
main theorem, `braking_share_scale_invariant` is its scale-free form, and
`sin_θ_b_eq_capture_share` gives the protocol angle its geometric meaning
(`sin θ_b` = the radius share R/P: the angle subtended by the radius against
the full cycle path). The chord share is a DIFFERENT number:
`chordShare_eq` pins `2√3/(4π+2√3) = 0.21609 = 2√3·b`, and
`chordShare_ne_b` proves it is not the constant.

* complex plane (§8): `triadRotation` (`ω = e^{2iπ/3}`, `|ω| = 1`),
  `complexChord_modulus` (`|R(ω−1)| = √3·R` — the chord built from the
  radius by the rotation alone), `brakingUnit_eq_radius_vector`
  (`cos θ_b + i·sin θ_b = (√(P²−R²)+iR)/P`, Im = R/P),
  `decrement_eq_radius_shortfall` (`1 − cos θ_b = (P−√(P²−R²))/P`);
* topology: `cycleTopo r c = 1/(2πr+√3c)`; `cycleTopo_two_two` matches the
  constant, and `cycle_topo_unique` proves uniqueness of the DECOMPOSITION —
  via the explicit hypothesis `Irrational (π²)` (**Legendre, 1794**;
  `irrational_pi_div_sqrt_three_of_irrational_pi_sq` derives
  `Irrational (π/√3)` from it; transcendence of π is NOT needed);
  the (2,2) identification itself is the post-factum physical input;
* protocol link: `cos_θ_b_eq_sqrt_one_sub_b_sq` (`cos θ_b = √(1−b²)`),
  `gammaStep_eq` (`γ_step = −½ln(1−b²)`), `gammaStep_pos`,
  `vort_decay_capture_cycles` (the decay law `Ω_n = Ω₀cosⁿθ_b` from
  `Braking2D.vort_brakingIter` with one step = one cycle),
  `theta_b_bounds` (`b < θ_b < 1/16`, numerically θ_b ≈ 0.06242 ≈ b);
* dual time convention (§6): `decayFactor_eq_cos_rpow` (the exact conversion
  `cos^{e/(2+√3/π)}θ_b`), `gammaPerRevolution`, `decayPerRevolution`,
  `epsRatioPerRevolution`, `kStarRatioPerRevolution`, `eFoldRevolutions` —
  per cycle: decrement 0.194760%, per revolution: 0.076382%, e-folding
  1308.7 ≈ 1309 revolutions;
* time: `transitTime_eq` (`T_cyc = (2+√3/π)·T ≈ 2.551` turnovers) under the
  declared uniform-transit convention;
* spectral closed forms: `epsRatio_eq` (`ε_b/ε = cos³θ_b`, per cycle),
  `epsRatio_lt_one`, `kStarRatio_pos`, and `kStar_eta_product`
  (`k*_b·η_b = k*·η` — DEFINITIONAL: η_b/η is the K41 exponent
  (1−b²)^{−3/8}; the old `kStar_eta_exact` tautology x·(1/x) = 1 is removed).

Honesty register (mirrors Paper 2): everything above is **exact** algebra;
the time convention is **declared** (both readings first-class, exact
conversion); the capture mechanism itself stays a **hypothesis** with the
falsifiable predictions P1–P4, each with its named machine check in
`capture_cycle_check.py`.

## 5. `WaveCoupling.lean` — the Paper-3 module: scope algebra, drift readings, chain vs parallel, one-b stability (44 theorems, 13 definitions)

Formalization of the exact layer of Paper 3
(`papers/correction-b/derivation/wave_coupling.tex`, the answer to the
December-2026 second review). The physical readings of the review — the
vortical-carrier scope, the pre-registered chain test with an independently
measured `N`, the DNS drift measurement, the `c_Γ` convention, the H-CK/H-CS
placement question — stay in the paper's honesty register and are
deliberately NOT formalized here; this module carries the algebra they rest on.

* **the chord algebra of the triad on the orbit circle (§1):**
  `omega_sq_add_omega_add_one_eq_zero` (`ω² + ω + 1 = 0` for
  `ω = CaptureCycle.triadRotation = e^{2iπ/3}` — the review's identity,
  machine-exact), `three_chords_sum_zero` (`R(ω−1) + R(ω²−ω) + R(1−ω²) = 0`
  — a (3,3) cycle has ZERO net displacement of the orbit centre: no drift,
  no braking in the drift reading; the first mechanism-internal argument
  against (3,3), independent of the measured constant),
  `two_chords_add` / `two_chords_re` / `two_chords_im` (the two consecutive
  chords sum to `R(ω²−1)`: real part `−3R/2`, imaginary part `−√3R/2`),
  `two_chords_normSq` / `two_chords_modulus` (`|R(ω²−1)|² = 3R²`, modulus
  EXACTLY `√3·R` — the review's tension: the chords give `√3·R`, the
  tangency gives `R`), `middle_chord_pure_vertical`
  (`ω²−ω = −√3·i·R`, the charter's "up or down");
* **the three competing drift readings (§2):** `driftTangency` (T1, the
  repository reading: the orbit centre displaced by exactly `R` per cycle,
  the orbit passes through the trunk axis), `driftChordSum` (T2, `√3·b`),
  `driftVertical` (T3, `(√3/2)·b`);
  `two_chords_drift_ratio` (`√3·R/P = √3·b` exactly),
  `vertical_drift_ratio` (`(√3/2)·R/P = (√3/2)·b` exactly),
  `drift_candidates_pairwise_ne` (the three values are pairwise distinct —
  one clean measurement of the orbit-centre drift, prediction P6 of Paper 3,
  separates them);
* **chain vs parallel, pre-registered (§3):** `chainAlpha`
  (`α = 1/(2+√3/π) ≈ 0.39195`, DERIVED from the dual time convention alone —
  per one turnover a link executes `T/T_cyc = 1/(2+√3/π)` capture cycles),
  `alpha_derived`, `chainAlpha_pos`, `chainAlpha_lt_one`,
  `chainAlpha_gt_third` / `chainAlpha_lt_two_fifths` (the exact Lean bounds
  `1/3 < α < 2/5`), `chainFactor` (`cos^{α·N}θ_b` — the exact factor of the
  pre-registered relation `C_S/C_S,Lilly = cos^{αN}θ_b`; the independent
  measurement of `N = L_coh/d` is the physics input, not Lean),
  `chainAlpha_mul_nat`, `chainFactor_eq_exp` (the exponential form
  `exp(−N·γ_step/(2+√3/π))` via `CaptureCycle.decayFactor_eq_cos_rpow`),
  `chainFactor_lt_one` (`cos^{αN}θ_b < 1` for `N ≥ 1`),
  `chain_decays_in_N` (strict decay in the link count — the exact form of
  the review's product table), `parallelMean` / `parallelMean_eq` /
  `parallel_independent_of_N` (the parallel ensemble mean is `cos θ_b` for
  EVERY N — the Biot–Savart side coupling superposes linearly, so
  independent braking averages the factors rather than multiplying them);
* **the coupling algebra (§4):** `fluxFromCK` (the U4 bridge conversion
  `ε = w³/(C_K^{3/2}k²)` as fixed in the review and in the `triad_lab`
  theory document), `cGammaFromCK` / `cGammaFromCK_pos` / `cGamma_roundtrip`
  (the reviewer's normalization `C_K = c_Γ²/(2π)^{10/3}` recorded as the
  exact inversion `c_Γ = (2π)^{5/3}√C_K` with its round-trip — OPEN as a
  measurement, O1: the normalizing product fixing `c_Γ` as a dimensionless
  circulation is not yet fixed, and the bare triad benchmark
  `w/(Γ_tot k_a²) = 1/(8π³)` does not match under that reading),
  `bioSavartSpeed` / `bioSavart_pos` / `bioSavart_halving` (the Biot–Savart
  side coupling `Γ/(2πd)` with the linearity marker: halving the distance
  doubles the induced speed — linear in `1/d`, NOT multiplicative);
* **one b: probe-invariance, family uniqueness, stability (§5):**
  `probe_invariance` (the three readings share ONE constant:
  `T2/T1 = √3`, `T3/T1 = √3/2`, `T2/T3 = 2` exact, `b` recovered from
  every probe — the multiplicity of `drift_candidates_pairwise_ne` is the
  multiplicity of the probe normalizations, not of the constant);
  `bFamily` / `bFamily_pos` / `bFamily_eq_iff_path_eq` (the family value
  is unique per topology: equal values iff equal cycle paths),
  `bFamily_harmonic` (`b(n,n) = b(1,1)/n` exactly),
  `bFamily_two_two_eq_bCorrection` (the repository constant IS the (2,2)
  member), `bFamily_equal_legs_distinct`, `bFamily_perturb_r` /
  `bFamily_perturb_c` (the exact perturbation identity through the share
  of the changed part in the cycle path), `bFamily_stability_r` /
  `bFamily_stability_c` (`|Δb/b| < ε` strictly — geometry noise is damped,
  never amplified; shares 0.784/0.216 at the base point),
  `mix_in_bounds`, `mix1_eq_31_30` / `mix2_eq_16_15` (the published mixes
  are EXACT rational multiples: `+1/30` and `+1/15`), `mix_pure_two_two`
  (weight 1 on (2,2) returns the repository constant identically);

Honesty register (mirrors Paper 3 §9): everything above is **exact**;
the scope, the chain pre-registration, the drift measurement (T1/T2/T3 —
the channel choice; the value is probe-invariant), the topology mix and
both placements of b are **registered / open** with named measurements
P5–P7, O1 and D-b.

## 6. `ProofChain.lean` (S2) — the closed-form chain (6 theorems)

`α = √168/(2π)`, `L_min = 2π/√168 = 1/α`, `γ = α·b·L_min = b`:
`L_min_eq_inv_`, `L_min_times_`, `L_min_lt_one`, plus the analytic
bounds (`2 < α < 2.1` in comments, machine-checked inequalities in
`Basic`). The chain needs no numerics: `γ = b` follows symbolically.

## 7. `Soliton.lean` (S4) — a fully proved KdV soliton (20 theorems)

`u = (c/2)·sech²(√c·(x−ct)/2)`:

* elementary layer: `sechR_eq_inv_cosh`, `sechR_pos`, `coshR_ne_zero`,
  `tanh_sq_add_sechR_sq`, `hasDerivAt_tanh`, `hasDerivAt_sechR`,
  `hasDerivAt_const_mulL`, `hasDerivAt_shift`;
* profile ODE: `soliton_eq_profile`, `profile_hasDeriv`,
  `profile_deriv_eq`, `profile_hasDeriv2`, `profile_hasDeriv3` —
  the profile satisfies `F'' = cF − 3F²`;
* assembly: `soliton_x_hasDeriv`, `soliton_t_hasDeriv`,
  `soliton_x1_deriv_eq`, `soliton_x2_hasDeriv`, `soliton_x2_deriv_eq`,
  `soliton_x3_hasDeriv`, and ★ `soliton_solves_kdv` — the full PDE proof.
  The Miura map is not claimed anywhere; the header says so openly.

## 8. `KleinQuartic.lean` (S5) — the spectral bridge (5 theorems)

`kleinPolynomial_cyclic`, `kleinPolynomial_scale`,
`box_counting_dim_lt_three`, `box_counting_dim_gt_two`
(box-counting dimension `ln 168/ln 7 ∈ (2,3)`), and
`klein_bridge_implies_nse_regularity` — the implication *if* the Klein
quartic spectral condition holds *then* NSE regularity; the hypothesis
itself is honest input, not an axiom.

## 9. `InfiniteTime.lean` (S6) — the infinite horizon (13 theorems)

* `ofReal_eq_of_im_zero`, `K2c_ofReal` — the real-wavenumber
  discipline (the complex-`k` Leray projection is not
  energy-nondecreasing; the module states this openly and restricts to
  real `k`).
* Decay: `cos_pow_tendsto_zero`, `vort_abs_eq`, `vort_tendsto_zero`,
  `totalVort_tendsto_zero` — vorticity of the iterated protocol → 0.
* Energy: `energy_iter_le`, `brakingIter_add`, `energy_iter_antitone`,
  `energy_iter_tendsto`, `iterSuperpos_k`.
* ★ Global 2D protocol: `protocol_global_2d`,
  `protocol_global_2d_angle` — div-free preservation + no energy
  injection + vorticity decay, for all time in the 2D model.

## 10. `Screw3D.lean` — the Chaplygin screw triad (32 theorems)

The genuinely new 3D object. **Definitions** (17): the planar Kirchhoff
field `d2`, `vortexDist`, `kx1…ky3`; the Chaplygin gauge
`omegaPlane(x, y, ẋ, ẏ) = (x·ẏ − y·ẋ)/(x² + y²)` and the axial law
`sz1…sz3 = p·omegaPlane`; the solution structure `ScrewSol p g₁ g₂ g₃`
(nine trajectories + exact `HasDerivAt` field equations + non-degeneracy
`hr1…hd23`).

* **Calculus helpers:** `const_of_deriv_zero`,
  `abs_sub_le_of_deriv_bound`, `abs_kfield_le`, `polar_deriv`.
* ★ **Screw invariant** (the 3D generalization of the Chaplygin
  integral): `screw_invariant_deriv1/2/3` —
  `d/dt (z_k − p·arctan(y_k/x_k)) = 0` along any `ScrewSol` — and
  `screw_invariant_const1/2/3`. The axial coordinate is *gauge-locked*
  to the polar angle: the braid cannot unwind without violating the
  Kirchhoff field.
* **Conservation laws:** `P_screw_deriv/conserved` (momentum `P`),
  `Q_screw_deriv/conserved` (momentum `Q`), `I_screw_deriv/conserved`
  (moment of inertia `I`), `H_screw_deriv/conserved` (Hamiltonian `H`)
  — the four classical Kirchhoff invariants survive the screw coupling.
* **Geometry:** `chaplygin_shape`, `gauge_inverse`.
* **Axial bounds:** `abs_kx1_le … abs_ky3_le` (the field components are
  bounded by `(|g_i|+|g_j|)/(π·d_min)`), `sz1_abs_le … sz3_abs_le`
  (axial velocity bounded through `omegaPlane`), and ★
  `axial_confinement_1/2/3` — over any interval on which the
  configuration stays non-degenerate, the axial drift of each vortex is
  bounded by `|p|·(|g_i|+|g_j|)·T/(π·ρ_min·√d_min)`: **the axis does not
  run away**.

## 11. `LagrangeScrew.lean` — the exact 3D choreography (26 theorems)

**Definitions** (5): `lagrangeOmega g a = 3Γ/(2πa²)`, the rotating
triangle `lagX/lagY`, the gauge-locked axial coordinate `lagZ`, and the
solution object `lagrangeScrew p g a : ScrewSol p g g g` — a structure
instance whose every field is a proof.

* **Trigonometric core** (private): exact values at `2π/3`, `4π/3`,
  three-phase sums `sin_sum`/`cos_sum = 0`, `trig_pair_dist`.
* **Geometry:** `d2_lag01/12/02` — all pairwise distances equal `a²`
  for all `t`; `lagX_sum`, `lagY_sum` — the centroid sits at the origin;
  `lag_radius_sq` — every vortex keeps radius `a²/3`.
* **Kinematics:** `lagX_deriv`, `lagY_deriv`, `lagZ_deriv`
  (`ż = p·ω`).
* **Field form:** `lag_kx0_field … lag_ky2_field` — on the Lagrange
  configuration the Kirchhoff field is exactly rigid rotation
  `(kx, ky) = (−ω_L·y, ω_L·x)`: six `linear_combination` proofs off the
  centroid identities.
* **Assembly:** `lagomega_ne_zero`, `sz_at_lagrange1/2/3` (the gauge
  yields `U = p·ω_L` on the configuration), then the structure
  `lagrangeScrew` itself.
* ★ **Forcing theorems:** `lag_omega_unique` — any rigid rotator that
  solves the field at `t = 0` must rotate with exactly `ω_L` (the
  Trivortex frequency-forcing argument, ported); `lag_axial_speed`,
  `lag_helix` (constant-radius helix with constant axial speed).
* ★ **Braid rigidity and screw symmetry:** `braid_phase`,
  `braid_axial` (phase offsets `2π/3`, axial offsets `p·2π/3` — for all
  time), `lag_xy_periodic`, `lag_screw_period` (period `T = 2π/ω_L`
  returns the configuration shifted axially by `2πp`).

## 12. `Stability3D.lean` — the linear theory (15 theorems)

**Definitions** (12): the rotating-frame field `rotX1…rotY3`, the 6×6
linearization rows `linX1…linY3`, and the mixed-sign witness for the
bifurcation detector.

* **Anchor:** `anchor_rotX1 … anchor_rotZ` — the Lagrange anchor
  (including the axial component) is a fixed point of the
  rotating-frame field.
* **Proved Thomson table:** `eig_trans1` (translation-x → `−3·`…),
  `eig_trans2` (translation-y → `+3·`…) — the pair `±3i`;
  `eig_rot` — the rotation (phase) mode is killed exactly;
  `eig_dil` — the size mode maps to `−6·`the phase direction
  (generalized zero); `eig_shapeU`, `eig_shapeW` — the shape pair `±3i`.
  No eigenvalue has a positive real part.
* ★ **Bifurcation detector:** `growth_norm` — at circulations
  `(1, 1, −1)` the linearization carries the mode
  `m(t) = e^{√3·t}·v` with the exact norm identity
  `|m(t)|² = 12·e^{2√3·t}`.
* **Confinement:** `lag_screw_axial_confinement_1` — composition of the
  triad confinement with the Lagrange screw.

## 13. `Bridge3D.lean` (S7) — the bridge hypothesis, sourced (5 theorems)

**Definitions** (3): `HypothesisExpDecay` (the exponential-decay
hypothesis: positive amplitude, positive rate, continuity, decay —
passed as an *argument*, never as an axiom), `tube_model_satisfies_hypothesis`
(the braking-modulated envelope is an instance), and
`lag_screw_satisfies_hypothesis` (★ the Lagrange-screw envelope
`ω(t) = ω_L·e^{−γt}` is an instance — the hypothesis is now *sourced*
from a machine-checked object).

* `uniform_integrability` — the hypothesis yields `∫₀ᵀ ω ≤ ω₀/γ` for
  every `T` (the integral part of the BKM-type continuation criterion);
* `bkm_style_bound` — the existence form of the same bound;
* `discrete_decay_matches_exp` — the discrete protocol reproduces the
  exponential envelope via `γ_eff(dt)`;
* ★ `triad_bkm_bound`, `triad_bkm_bound_value` — composing the
  screw-sourced instance with `uniform_integrability`: the explicit
  bound `∫₀ᵀ ω ≤ ω_L/γ` for the triad.

## 14. `Weak3D.lean` (S8) — the closure (56 theorems)

**Definitions** (20): `Q4` (the space-time point), `Part1`/`Comp1`
(C¹ smoothness structures), ★ `NSSol3D` — the **full pointwise 3D
Navier–Stokes system** (three momentum equations
`∂ₜuᵢ + (u·∇)uᵢ = −∂ᵢp + νΔuᵢ` on `[0,∞)×ℝ³` plus `div u = 0`); the
braked screw wave `wave1/wave2/wave3` with its derivative fields
`w1t…w2zz`; box-measure machinery `muR/muT/…`.

* **Derivatives:** `hasDerivAt_exp_neg`, `hasDerivAt_sin_z`,
  `hasDerivAt_sin_t`, `hasDerivAt_cos_z`, `wave1_hasDerivAt_t/x/y/z/zz`,
  `wave2_hasDerivAt_t/x/y/z/zz` — every derivative the momentum
  equations need, as `HasDerivAt`.
* ★ **The solution:** `braked_screw_wave_sol` — at the forced rate
  `γ = νk²` the wave `(A₀e^{−γt}sin(k(z−Ut)), B₀e^{−γt}sin(k(z−Ut)), U)`
  with zero pressure satisfies **all three momentum equations and
  incompressibility at every point with `t ≥ 0`**. The phase-drift term
  `−Uk·cos` and the convective transport `+Uk·cos` cancel exactly —
  the screw transport compensates convection, leaving the viscous
  balance `−γ·A(t)·sin = νΔu`.
* ★ **Forcing the decay:** `forced_decay_rate` — if a braked screw wave
  solves the full 3D system, then necessarily `γ = νk²` (checked at the
  point `z = π/(2k)`, `t = 0`, where `sin = 1`, `cos = 0`): the rate is
  *forced* by viscosity and the axial wavenumber, not chosen.
* **Measure/integrability layer:** `muR_ae_mem … vol4_ae_mem`,
  `cont_int*` (continuity of the box integrals),
  `muR_to_interval`, `muT_to_interval`, `peel_x/peel_y/peel_z`,
  `rejoin3`, `swap_x/swap_y/swap_z` (+ `*_back`) — the Fubini glue that
  realizes box integrals as iterated one-dimensional integrals.
* **Continuity of coordinates:** `cont_coord_t/x/y/z`, `cont_slice_*`,
  `cont_swap*` — the regularity glue for the iterated-integral forms.
* ★ **Closure:** `wave_vorticity_bkm_bound`
  (`∫₀ᵀ k·A₀·e^{−γt} ≤ k·A₀/γ`, uniform in `T` — from *forced* decay,
  not a postulate), `triad_driven_global_solution` (the wave with
  `U = p·ω_L` wired to `LagrangeScrew.lag_axial_speed` and
  `γ = νk²` — a `NSSol3D` global solution driven by the triad),
  `braking_matches_forced_decay` (the discrete protocol amplitude equals
  the wave envelope exactly on the calibrated grid).

## Audit files

* [`Main.lean`](../Main.lean) — the `check` executable: imports all
  fourteen modules, prints the module list and
  `totalVerifiedTheorems = 325`.
* [`Tests/AxiomAudit.lean`](../Tests/AxiomAudit.lean) — 107
  `#print axioms` lines over the central theorems of every module; the
  allowed trust base is `{propext, Quot.sound, Classical.choice}` (plus
  the compiler-only `Lean.ofReduceBool`).
* [`braking_symbolic_check.py`](../braking_symbolic_check.py) — a
  stdlib-only symbolic spot-check of the braking-form algebra (mirrors
  `Braking2D`/`Protocol` identities in exact rational arithmetic).
