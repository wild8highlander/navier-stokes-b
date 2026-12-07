# `WaveCoupling.lean` — companion notes (December 2026, second review)

**Status: this module is the Lean 4 formalization of the exact layer of
Paper 3 (`papers/correction-b/derivation/wave_coupling.tex`) — the answer to
the December-2026 second review. Everything that can be proven is proven;
everything that cannot is stated openly, in the same honesty register as the
papers.** Russian version: [`WaveCoupling.NOTES.ru.md`](WaveCoupling.NOTES.ru.md).

## What is proved (exact)

1. **The chord algebra of the triad on the orbit circle (§1).** With
   `ω = CaptureCycle.triadRotation = e^{2iπ/3}`:
   `omega_sq_add_omega_add_one_eq_zero` (`ω² + ω + 1 = 0` — the review's
   identity, machine-exact; the review quoted the 3e−16 double-precision
   residual), `three_chords_sum_zero` (the three consecutive chords
   `R(ω−1) + R(ω²−ω) + R(1−ω²) = 0` — a (3,3) cycle has ZERO net
   displacement of the orbit centre: no drift, no braking in the drift
   reading — the first mechanism-internal argument against (3,3)),
   `two_chords_add` / `two_chords_re` / `two_chords_im` (two consecutive
   chords sum to `R(ω²−1)`: real part `−3R/2`, imaginary part `−√3R/2`,
   argument −150°: the third vertex, "the other side of the trunk"),
   `two_chords_normSq` / `two_chords_modulus` (`|R(ω²−1)|² = 3R²`, modulus
   EXACTLY `√3·R`), `middle_chord_pure_vertical` (`ω²−ω = −√3·i·R` — the
   charter's "up or down").
2. **The three competing drift readings (§2).** The review's reading of R
   (the displacement of the orbit centre per cycle; the orbit passes through
   the trunk axis) gives `driftTangency = bCorrection = 0.0624…` (T1); the
   chord-sum reading gives `driftChordSum = √3·b = 0.108…` (T2) and its
   vertical part `driftVertical = (√3/2)·b = 0.054…` (T3);
   `two_chords_drift_ratio` and `vertical_drift_ratio` pin both as exact
   shares of the cycle path; `drift_candidates_pairwise_ne` proves the three
   pairwise distinct. Which one nature realizes is prediction P6 (DNS
   tracers) — NOT decidable by algebra. The connection between the tangency
   and the chord sum stays OPEN (the two arguments are distinct; P6 decides).
3. **Chain vs parallel, pre-registered (§3).** `chainAlpha` is DERIVED from
   the dual time convention alone: `α = 1/(2+√3/π) ≈ 0.39195` — per one
   turnover a link executes `T/T_cyc` capture cycles; exact Lean bounds
   `chainAlpha_gt_third` / `chainAlpha_lt_two_fifths` (`1/3 < α < 2/5`);
   `chainFactor_eq_exp` (the exact exponential form via
   `CaptureCycle.decayFactor_eq_cos_rpow`); `chainFactor_lt_one`
   (`cos^{αN}θ_b < 1` for `N ≥ 1`); `chain_decays_in_N` (strict decay in the
   link count — the exact form of the review's product table);
   `parallelMean_eq` / `parallel_independent_of_N` (the parallel ensemble
   mean is `cos θ_b` for EVERY N — the review's parallel column, ≈ −0.2 %
   at any N). The pre-registered relation
   `C_S/C_S,Lilly = cos^{αN}θ_b` with `N = L_coh/d` measured independently
   is the physics input (Paper 3, Postulate 3.2, fixed before any C_S
   comparison) and is deliberately NOT formalized here.
4. **The coupling algebra (§4).** `fluxFromCK` (the U4 bridge conversion
   `ε = w³/(C_K^{3/2}k²)` as fixed in the review and in the `triad_lab`
   theory document); `cGammaFromCK` / `cGammaFromCK_pos` /
   `cGamma_roundtrip` (the reviewer's normalization
   `C_K = c_Γ²/(2π)^{10/3}` recorded as the exact inversion
   `c_Γ = (2π)^{5/3}√C_K` = 26.203 at C_K = 1.5 — OPEN as a measurement,
   O1: the bare triad benchmark `w/(Γ_tot k_a²) = 1/(8π³) = 4.0314e−3`
   does NOT match under the `w/(Γ_tot k²)` reading, so the reviewer's `c_Γ`
   is a different, spectrum-amplitude normalization);
   `bioSavartSpeed` / `bioSavart_pos` / `bioSavart_halving` (the side
   coupling `Γ/(2πd)`; halving the distance doubles the induced speed —
   linear in `1/d`, NOT multiplicative: the algebraic reason parallel
   vortices average rather than multiply).

## What is registered (physics, not formalized)

* the **scope**: the capture cycle applies to the vortical carriers of the
  wave field (breaking-wave barrel, Langmuir cells), not to the potential
  wave (irrotational, orbits without circulation) — Paper 3 §2, Postulate 1;
  prediction P1 carries the null control;
* the **chain pre-registration** (P5): correlate published
  `C_S/C_S,Lilly` with the independently measured `N = L_coh/d` against
  `cos^{αN}θ_b`; no correlation refutes the chain reading; the parallel
  universal 0.195 %/cycle stands either way; the review's α = 1 fit through
  N ≈ 280 (`cos²⁸⁰θ_b = 0.5793`) is one free parameter — at the derived α
  the same ratio needs N ≈ 714;
* the **drift measurement** (P6): the orbit-centre drift per cycle over the
  mean particle speed separates T1/T2/T3; caveats: the perturbed trunk is
  required (stationary-triad orbits are closed in the co-rotating frame),
  the drift belongs to the tracer orbit centre, not to the rigid triad
  (`LagrangeScrew.lean` proves the configuration rigid — a measured drift
  of the triad itself would refute this branch);
* the **topology mix** (P7): per-flow transit-path distributions peak at the
  dominant topology (16.03 / 8.02 / 24.05); the measured weights predict
  `b_eff(flow) = Σ w_j·b(r_j,c_j)` before the C_S comparison; mix examples:
  70/20/10 gives +3.33 %, 40/40/20 gives +6.67 % vs the pure (2,2) constant;
* the **placement question** (D-b): does b attach to C_K (the universal
  part) or to the multiplier inside C_S — carried OPEN with the
  discriminator (Version-A exponents ±1 vs ∓3/4 in different channels; the
  amplified-b b-scan of `derive_b_scan.py` Block A, or the per-flow
  `b_eff` measurement).

## Machine checks

* **Compile:** `lake build` — clean (0 errors, 0 sorries; verified with the
  real Mathlib v4.14.0 toolchain). 14 central theorems are printed in
  `Tests/AxiomAudit.lean` (107 prints total); trust base
  `{propext, Classical.choice, Quot.sound}` only.
* **Numbers:** `wave_coupling_check.py` — 29/29 checks at 80-digit working
  precision (`results/wave_coupling_lean.json`): the ω-identity and chord
  residuals, the two-chord modulus/re/im, the three drift values with their
  exact path shares, α with its bounds, the chain table (parallel vs α = 1
  vs derived), the dual-time conversion that α is derived from, the c_Γ
  round-trip and the O1 triad benchmark, the U4 bridge consistency, the
  Biot–Savart halving linearity, the b-family members and the mix examples.
* **Paper layer:** `verify_wave_coupling.py` → `wave_coupling.json` — every
  number of Paper 3 at fifty digits.

## Relation to the review red lines

The second review accepted the hierarchy "b local and universal; C_K couples
along the wave; C_S is the population of the flow" and demanded precision in
five places. This module supplies the exact layer of all five: the scope
register (Postulate 1 of Paper 3), the coupling semantics (three meanings
separated; §4 here), the pre-registered chain test with the derived α (§3
here, Postulate 2 of Paper 3), the drift reading with its three competing
values (§2 here, §5 of Paper 3), and the b-family/topology-mix
reconciliation (Paper 3 §7). The transcendence and "fluid-only" caveats are
recorded in Paper 3 §8 and mirrored in the status register of the module.
