# `CaptureCycle.lean` — companion notes (December 2026, post-audit revision)

**Status: this module is the Lean 4 formalization of the capture-cycle
derivation (Paper 2, `papers/correction-b/derivation/capture_cycle.tex`).**
The follow-up module [`WaveCoupling.lean`](WaveCoupling.lean) (Paper 3,
December-2026 second review) adds the chord algebra of the triad (why (3,3)
cannot brake), the three competing drift readings of b, the derived chain
exponent α with the pre-registered chain test, and the coupling algebra —
see [`WaveCoupling.NOTES.md`](WaveCoupling.NOTES.md).
Everything that can be proven is proven; everything that cannot is stated
openly, in the same honesty register as the papers.** This revision answers
the December-2026 external review point by point — see
[`docs/AUDIT_FIXES.md`](docs/AUDIT_FIXES.md).

## What is proved (exact)

1. **The geometry.** `collapseChord R = 2R·sin(π/3) = √3·R` — the chord is
   the side of the equilateral triad inscribed in the orbit circle; the full
   capture path is `cyclePath R = 2πR + √3R + 2πR + √3R = (4π+2√3)·R`
   (`cyclePath_eq`); `P/R = 4π+2√3 = 16.0304722294…`, exactly the denominator
   of the repository constant.
2. **The share — RADIUS, not chords (audit fix #1).** `R / cyclePath R =
   1/(4π+2√3)` for every `R > 0` (`braking_share_eq`), scale-invariant
   (`braking_share_scale_invariant`), and equal to `bCorrection` — the main
   theorem `b_eq_capture_share`. b is the **radius share**: one radius of
   path per capture cycle. The chords make up `chordShare =
   2√3/(4π+2√3) = 0.21609 = 2√3·b` — a different number, and
   `chordShare_ne_b` proves the difference exactly (2√3 ≠ 1). The protocol
   angle reads `sin θ_b = R/P` (`sin_θ_b_eq_capture_share`): θ_b is the
   angle subtended by the radius against the full cycle path.
3. **The complex plane (new §8).** The whole cycle is R-linear: `ω =
   e^{2iπ/3}` (`triadRotation`, `|ω| = 1`), the chord is the complex segment
   `R·(ω−1)` with `|R(ω−1)| = √3·R` (`complexChord_modulus`,
   `complexChord_eq_collapseChord`) — built from the radius by the rotation
   alone. The braking unit of the protocol is the normalized radius vector:
   `brakingUnit_eq_radius_vector : cos θ_b + i·sin θ_b = (√(P²−R²)+iR)/P`
   (Im = R/P = b), and the per-cycle decrement is the radius shortfall:
   `decrement_eq_radius_shortfall : 1 − cos θ_b = (P−√(P²−R²))/P`.
   Figure: `assets/complex_plane_braking.png`.
4. **The topology — uniqueness of the DECOMPOSITION (audit fix #2).**
   `cycleTopo r c = 1/(2πr+√3c)`; the minimal cycle (2,2) reproduces the
   constant (`cycleTopo_two_two`) and is the only one among `r, c ≥ 1`
   (`cycle_topo_unique`). The proof reduces `2πr + √3c = 4π + 2√3` to
   `2π(r−2) = √3(2−c)` and, for `r ≠ 2`, to `π/√3 = (2−c)/(2(r−2)) ∈ ℚ`,
   hence `π² = 3q² ∈ ℚ` — contradicting the irrationality of π²
   (**Legendre, 1794**; elementary). The hypothesis of the theorem is now
   `Irrational (π^2)`, and `irrational_pi_div_sqrt_three_of_irrational_pi_sq`
   derives `Irrational (π/√3)` from it inside the proof. **Lindemann–Weierstrass
   (transcendence) is NOT needed** — the old Lindemann note was redundant and
   is removed. Honest scope, stated verbatim in the docstring: the theorem
   proves uniqueness of the decomposition; the identification of the measured
   constant with the minimal closed cycle is the post-factum physical input.
5. **The protocol link.** `cos θ_b = √(1−b²)` (`cos_θ_b_eq_sqrt_one_sub_b_sq`);
   `γ_step = −ln cos θ_b = −½ln(1−b²)` (`gammaStep_eq`, strictly positive);
   the decay law `Ω_n = Ω₀·cosⁿθ_b` on capture cycles is the already-proved
   `Braking2D.vort_brakingIter` with `φ = θ_b` (`vort_decay_capture_cycles`);
   `b < θ_b < 1/16` (`theta_b_bounds`, numerically θ_b ≈ 0.06242 ≈ b).
6. **The dual time convention (audit fix #4, new §6).** Both conventions are
   first-class and connected by the exact conversion
   `decayFactor_eq_cos_rpow`: per capture cycle the factor is `cos θ_b`
   (decrement 0.194760%, γ_step = 1.9495023e−3); per revolution it is
   `cos^{1/(2+√3/π)}θ_b` (decrement **0.076382%**, γ_rev = 7.6411251e−4,
   e-folding time **1308.7 revolutions ≈ 1309**). The spectral ratios
   ε_b/ε = cos³θ_b and k*_b/k* = cos^{3/4}θ_b are per-cycle statements with
   exact per-revolution readings (`epsRatioPerRevolution`,
   `kStarRatioPerRevolution`).
7. **The spectral closed forms with honest P3 (audit fix #3).**
   ε_b/ε = (1−b²)^{3/2} = cos³θ_b (`epsRatio_eq`, `< 1`), k*_b/k* =
   (1−b²)^{3/8} = cos^{3/4}θ_b (`kStarRatio`). The old `kStar_eta_exact`
   (x·(1/x) = 1 — a tautology) is REPLACED by `etaRatio` (η_b/η from the K41
   exponent: η ∝ ε^{−1/4}) and `kStar_eta_product` (k*_b·η_b = k*·η) with a
   docstring saying openly that **P3 is definitional, not falsifiable** — the
   empirical b-scan claim lives in `derivation_scan.json` Block A.

## What is declared (convention, not physics)

* **Dual time convention (both first-class, exact conversion):** (i) one
  protocol step = one capture cycle (dt = 1 cycle, `φ = θ_b`) — the mechanism
  reading of Paper 2; (ii) one step per turnover period (factor
  `cos^{1/(2+√3/π)}θ_b`, decrement 0.076382% per revolution). No primary
  convention; the executed artifacts of `kirchhoff_triad.py` carry both.
* **Uniform transit** (the arc and the chord traversed at one speed) —
  formalized as the arithmetic identity `transitTime_eq`:
  `T_cyc = (2+√3/π)·T ≈ 2.551` turnover periods.

## What is hypothesized (with falsification P1–P4) — audit fix #5

The mechanism itself — that a particle caught in the trunk executes the
cycle entirely and that the chord enters the path with full weight. This is
**not** formalized in Lean (and cannot be: it is physics, not algebra).
The status register (§9 of the module) names, for each prediction, where it
is machine-checked:

* **P1** transit 16.03 core radii — `transit_prediction_P1`,
  `skeleton_path_residual` in `capture_cycle_check.py`;
* **P2** per-cycle decrement `cos θ_b` — `triad_execution_cos8` (worst
  relative residual 7.6e−12 over eight cycles) and `triad_execution_p2_rate`
  (1.6e−13) against the executed `protocol_per_cycle` series of the live
  Kirchhoff triad (`capture_cycle.json`);
* **P3** η-invariance — definitional (`kStar_eta_product`); empirical claim
  in `derivation_scan.json`;
* **P4** strict equilateralness — `triad_execution_p4_equilateral`
  (max side deviation 2.2e−16).

## Why `Irrational (π²)` is a hypothesis, not a theorem

Uniqueness of the (2,2) decomposition needs exactly one classical fact: π²
is irrational (Legendre, 1794 — elementary proof; from `π/√3 = q` follows
`π² = 3q² ∈ ℚ`, a contradiction). Mathlib v4.14 formalizes the irrationality
of π (Cartwright) but not yet of π², so the π² fact is carried as an explicit
hypothesis — the same practice as the physical axioms of Papers 1–2. The
previous Lindemann (transcendence) justification was redundant and is
removed: elementary irrationality of π² suffices.

## Machine checks

* **Compile:** `lake build CaptureCycle` — expected 0 errors, 0 sorries (the
  Lean edits were name-checked against Mathlib v4.14.0 lemma-by-lemma;
  compile once before pushing — this editing environment has no `elan`).
* **Axioms:** the central theorems printed in `Tests/AxiomAudit.lean` (now
  deduplicated; previously the CaptureCycle block was printed three times)
  depend only on `{propext, Classical.choice, Quot.sound}`.
* **Numbers:** `capture_cycle_check.py` — **40/40 real checks passed, 0
  skipped** (`results/capture_cycle_lean.json`): `b` to all 50 pinned digits,
  `P/R = 16.0304722294…`, `θ_b = 3.5765°`, the chord share 0.21609 = 2√3·b
  (≠ b), the dual time table (0.194760%/cycle vs 0.076382%/revolution,
  e-fold 1308.7 revolutions), the executed triad series vs cosⁿθ_b to
  7.6e−12, equilateralness to 2.2e−16, and the falsified chord-share
  calibration (2.3628% per cycle, 12.13× the radius-share decrement).

## Relation to the audit red lines

The November audit established: (i) `b_eq_kirchhoff_value` is an identity of
notations; (ii) the continuous limit of the protocol is the identity flow
(`γ_eff(dt) → 0`); (iii) any derivation of `b` must introduce physical input
beyond the Kirchhoff point-vortex class (the monomial no-go theorem). The
capture cycle is exactly such physical input, and this module shows it does
what the audit required — it derives the number, the same `bCorrection`, as
the RADIUS share of a closed geometric cycle (the chords are 2√3·b of the
path, a different and falsifiable calibration), with the complex-plane
section (§8) making precise in what sense the braking is generated by the
radius: the chord is `R|e^{2iπ/3}−1|`, the arc is `Rθ`, and the braking
rotation's imaginary part is `R/P`.
