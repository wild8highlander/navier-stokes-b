import Basic
import Soliton
import BrakingForm
import CaptureCycle
import WaveCoupling
import FluxIdentity
import ProofChain
import KleinQuartic
import InfiniteTime
import Bridge3D
import Screw3D
import LagrangeScrew
import Stability3D
import Weak3D

/- Tests/AxiomAudit.lean — print the axiom base of the central theorems.
   Each `#print axioms` line lists the axioms the theorem depends on.
   Admissible base — the built-in Lean/Mathlib axioms only:
   propext, Quot.sound, Classical.choice, Lean.ofReduceBool.
   Automatic control: verification/tests/test_lean_core.py
   (runs this file via `lake env lean` if lake is installed)
   and verification/tools/audit/audit_lean.py (static audit).
   CaptureCycle is printed ONCE (a December-2026 audit fix: the block was
   previously duplicated three times by a re-run script). -/

-- Section1 (Basic.lean): константа b и алгебра вращения Родрига
#print axioms Section1.rodrigues_orthogonal
#print axioms Section1.R_b_orthogonal
#print axioms Section1.R_b_det_one
#print axioms Section1.R_b_preserves_norm
#print axioms Section1.sin_θ_b_eq_b
#print axioms Section1.b_gt_062
#print axioms Section1.b_lt_063
#print axioms Section1.b_pos
#print axioms Section1.b_lt_one

-- Braking2D (BrakingForm.lean): тормозной протокол на модах
#print axioms Braking2D.vort_brakingStep_div_free

-- CaptureCycle (CaptureCycle.lean): capture cycle — derivation of the b correction
#print axioms CaptureCycle.b_eq_capture_share
#print axioms CaptureCycle.sin_θ_b_eq_capture_share
#print axioms CaptureCycle.chordShare_ne_b
#print axioms CaptureCycle.cycle_topo_unique
#print axioms CaptureCycle.gammaStep_eq
#print axioms CaptureCycle.theta_b_bounds
#print axioms CaptureCycle.vort_decay_capture_cycles
#print axioms CaptureCycle.brakingUnit_eq_radius_vector

-- WaveCoupling (WaveCoupling.lean): chord algebra, drift readings, chain vs parallel
#print axioms WaveCoupling.omega_sq_add_omega_add_one_eq_zero
#print axioms WaveCoupling.three_chords_sum_zero
#print axioms WaveCoupling.two_chords_modulus
#print axioms WaveCoupling.middle_chord_pure_vertical
#print axioms WaveCoupling.drift_candidates_pairwise_ne
#print axioms WaveCoupling.two_chords_drift_ratio
#print axioms WaveCoupling.alpha_derived
#print axioms WaveCoupling.chainAlpha_gt_third
#print axioms WaveCoupling.chainAlpha_lt_two_fifths
#print axioms WaveCoupling.chainFactor_eq_exp
#print axioms WaveCoupling.chain_decays_in_N
#print axioms WaveCoupling.parallel_independent_of_N
#print axioms WaveCoupling.cGamma_roundtrip
#print axioms WaveCoupling.bioSavart_halving

-- WaveCoupling §5 (one b): probe-invariance, family uniqueness, stability
#print axioms WaveCoupling.probe_invariance
#print axioms WaveCoupling.bFamily_eq_iff_path_eq
#print axioms WaveCoupling.bFamily_harmonic
#print axioms WaveCoupling.bFamily_two_two_eq_bCorrection
#print axioms WaveCoupling.bFamily_equal_legs_distinct
#print axioms WaveCoupling.bFamily_perturb_r
#print axioms WaveCoupling.bFamily_perturb_c
#print axioms WaveCoupling.bFamily_stability_r
#print axioms WaveCoupling.bFamily_stability_c
#print axioms WaveCoupling.mix_in_bounds
#print axioms WaveCoupling.mix1_eq_31_30
#print axioms WaveCoupling.mix2_eq_16_15

-- FluxIdentity (FluxIdentity.lean): the exact flux identity of the b-kick,
-- the Jacobian-level algebra of experiment H and the monitor bound
#print axioms FluxIdentity.trace_cross_mul
#print axioms FluxIdentity.trace_crossSq_mul
#print axioms FluxIdentity.flux_identity
#print axioms FluxIdentity.flux_identity_research
#print axioms FluxIdentity.flux_identity_Rb
#print axioms FluxIdentity.one_minus_cos_eq_tan_half_mul_sin
#print axioms FluxIdentity.monitor_bound
#print axioms FluxIdentity.theta_b_coef
#print axioms FluxIdentity.flux_monitor_bound_b

#print axioms Braking2D.vort_brakingIter
#print axioms Braking2D.vort_brakingIter_superpos
#print axioms Braking2D.bkm_factor
#print axioms Braking2D.brakingStep_energy_le
#print axioms Braking2D.leray_energy
#print axioms Braking2D.rot_energy

-- Protocol (BrakingForm.lean): протокол ODE и γ_eff
#print axioms Protocol.protocol_ode_form
#print axioms Protocol.gammaEff_ratio_tendsto
#print axioms Protocol.theta_b_pos
#print axioms Protocol.pow_cos_lt_one

-- VortexTube (BrakingForm.lean): вихревая трубка и точные значения
#print axioms VortexTube.moment_total
#print axioms VortexTube.moment_nonpos
#print axioms VortexTube.sin_θ_b_eq_kirchhoff_value
#print axioms VortexTube.b_eq_kirchhoff_value
#print axioms VortexTube.ode_solution

-- Section2 (ProofChain.lean): цепочка α, L_min, γ
#print axioms Section2.γ_eq_b
#print axioms Section2.L_min_times_α_eq_one
#print axioms Section2.α_bounds
#print axioms Section2.L_min_lt_one

-- Section5 (KleinQuartic.lean): мост Клейна → регулярность
#print axioms Section5.klein_bridge_implies_nse_regularity
#print axioms Section5.kleinPolynomial_cyclic
#print axioms Section5.kleinPolynomial_scale
#print axioms Section5.box_counting_dim_lt_three
#print axioms Section5.box_counting_dim_gt_two

-- Section4 (Soliton.lean): KdV soliton, full substitution proof
#print axioms Section4.soliton_solves_kdv
#print axioms Section4.profile_hasDeriv2
#print axioms Section4.profile_hasDeriv3

-- InfiniteTime: infinite-horizon theorems
#print axioms InfiniteTime.vort_tendsto_zero
#print axioms InfiniteTime.totalVort_tendsto_zero
#print axioms InfiniteTime.energy_iter_le
#print axioms InfiniteTime.energy_iter_antitone
#print axioms InfiniteTime.energy_iter_tendsto
#print axioms InfiniteTime.protocol_global_2d
#print axioms InfiniteTime.protocol_global_2d_angle

-- Bridge3D: explicit bridge hypothesis theorems
#print axioms Bridge3D.uniform_integrability
#print axioms Bridge3D.bkm_style_bound
#print axioms Bridge3D.discrete_decay_matches_exp
#print axioms Bridge3D.tube_model_satisfies_hypothesis

-- Screw3D: винтовая тройная система Чаплыгина (3D)
#print axioms Screw3D.screw_invariant_deriv1
#print axioms Screw3D.screw_invariant_const1
#print axioms Screw3D.P_screw_conserved
#print axioms Screw3D.Q_screw_conserved
#print axioms Screw3D.I_screw_conserved
#print axioms Screw3D.H_screw_conserved
#print axioms Screw3D.sz1_abs_le
#print axioms Screw3D.axial_confinement_1
#print axioms Screw3D.axial_confinement_2
#print axioms Screw3D.axial_confinement_3

-- LagrangeScrew: лагранжев винт (3D)
#print axioms LagrangeScrew.lagrangeScrew
#print axioms LagrangeScrew.sz_at_lagrange1
#print axioms LagrangeScrew.lag_omega_unique
#print axioms LagrangeScrew.lag_axial_speed
#print axioms LagrangeScrew.lag_helix
#print axioms LagrangeScrew.braid_phase
#print axioms LagrangeScrew.braid_axial
#print axioms LagrangeScrew.lag_screw_period

-- Stability3D: устойчивость, бифуркация, удержание (3D)
#print axioms Stability3D.anchor_rotX1
#print axioms Stability3D.anchor_rotZ
#print axioms Stability3D.eig_trans1
#print axioms Stability3D.eig_rot
#print axioms Stability3D.eig_dil
#print axioms Stability3D.eig_shapeU
#print axioms Stability3D.eig_shapeW
#print axioms Stability3D.growth_norm
#print axioms Stability3D.lag_screw_axial_confinement_1

-- Bridge3D: мостовые теоремы для лагранжева винта
#print axioms Bridge3D.lag_screw_satisfies_hypothesis
#print axioms Bridge3D.triad_bkm_bound
#print axioms Bridge3D.triad_bkm_bound_value

-- Weak3D: замыкание разрыва до слабых решений полных 3D NS
#print axioms Weak3D.braked_screw_wave_sol
#print axioms Weak3D.forced_decay_rate
#print axioms Weak3D.wave_vorticity_bkm_bound
#print axioms Weak3D.triad_driven_global_solution
#print axioms Weak3D.braking_matches_forced_decay
#print axioms Weak3D.cont_int4
#print axioms Weak3D.peel_x
