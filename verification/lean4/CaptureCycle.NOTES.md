# `CaptureCycle.lean` — companion notes (December 2026)

**Status: this module is the Lean 4 formalization of the capture-cycle
derivation (Paper 2, `papers/correction-b/derivation/capture_cycle.tex`)
— the mechanism that the November audit demanded and the December delivery
supplied.** Everything that can be proven is proven; everything that cannot
is stated openly, in the same honesty register as the papers.

## What is proved (exact)

1. **The geometry.** `collapseChord R = 2R·sin(π/3) = √3·R` — the chord is
   the side of the equilateral triad inscribed in the orbit circle; the full
   capture path is `cyclePath R = 2πR + √3R + 2πR + √3R = (4π+2√3)·R`
   (`cyclePath_eq`); `P/R = 4π+2√3 = 16.0304722294…`, exactly the denominator
   of the repository constant.
2. **The share.** `R / cyclePath R = 1/(4π+2√3)` for every `R > 0`
   (`braking_share_eq`), scale-invariant (`braking_share_scale_invariant`),
   and equal to `bCorrection` — the main theorem `b_eq_capture_share`.
   The protocol angle gets its geometric meaning:
   `sin_θ_b_eq_capture_share` (`sin θ_b` = the chord share).
3. **The topology.** `cycleTopo r c = 1/(2πr+√3c)`; the minimal cycle (2,2)
   reproduces the constant (`cycleTopo_two_two`) and is the **only** one
   among `r, c ≥ 1` (`cycle_topo_unique`). The proof reduces
   `2πr + √3c = 4π + 2√3` to `2π(r−2) = √3(2−c)` and, for `r ≠ 2`,
   to `π/√3 = (2−c)/(2(r−2))` — a rational number — contradicting
   `Irrational (π/√3)` via `Irrational.ne_rat`.
4. **The protocol link.** `cos θ_b = √(1−b²)` (`cos_θ_b_eq_sqrt_one_sub_b_sq`);
   `γ_step = −ln cos θ_b = −½ln(1−b²)` (`gammaStep_eq`, strictly positive);
   the decay law `Ω_n = Ω₀·cosⁿθ_b` on capture cycles is the already-proved
   `Braking2D.vort_brakingIter` with `φ = θ_b`
   (`vort_decay_capture_cycles`); `b < θ_b < 1/16`
   (`theta_b_bounds`, numerically θ_b ≈ 0.06242 ≈ b).
5. **The spectral closed forms.** `ε_b/ε = (1−b²)^{3/2} = cos³θ_b` (`epsRatio_eq`,
   `< 1`), `k*_b/k* = (1−b²)^{3/8} = cos^{3/4}θ_b` (`kStarRatio`), and the exact
   η-invariance `k*_b·η_b = k*·η` (`kStar_eta_exact`) — the same closed forms
   the audit pinned in `derivation_scan.json` Block A.

## What is declared (convention, not physics)

* **One protocol step = one capture cycle** (dt = 1, `φ = θ_b`) — the same
  honest footing as `ℓ` in hypothesis H1 of Paper 1.
* **Uniform transit** (the arc and the chord traversed at one speed) —
  formalized as the arithmetic identity `transitTime_eq`:
  `T_cyc = (2+√3/π)·T ≈ 2.551` turnover periods.

## What is hypothesized (with falsification P1–P4)

The mechanism itself — that a particle caught in the trunk executes the
cycle entirely and that the chord enters the path with full weight. This is
**not** formalized in Lean (and cannot be: it is physics, not algebra).
It stands under the falsifiable predictions P1–P4 of Paper 2: the transit of
16.03 core radii, the per-cycle decrement `cos θ_b`, the η-invariance, the
strict equilateral triad. The module docstring mirrors this register
explicitly.

## Why `Irrational (π/√3)` is a hypothesis, not a theorem

Uniqueness of (2,2) genuinely needs **transcendence** of π (Lindemann, 1882):
one irrationality of π does not exclude `π = √3·q` with rational `q`, because
a rational multiple of an irrational number is irrational, not rational. If
`π/√3 = q ∈ ℚ`, then `π = q·√3` is algebraic — contradicting Lindemann.
Mathlib v4.14 does not formalize Lindemann–Weierstrass, so the theorem carries
`Irrational (π/√3)` as an explicit hypothesis — the same practice as the
physical axioms of Papers 1–2. The hypothesis is discharged by known
mathematics, not by this repository.

## Machine checks

* **Compile:** `lake build CaptureCycle` — 0 errors, 0 sorries; the full
  package (`lake build`, 13 modules) builds clean.
* **Axioms:** all six central theorems printed in `Tests/AxiomAudit.lean`
  depend only on `{propext, Classical.choice, Quot.sound}`.
* **Numbers:** `capture_cycle_check.py` re-derives every numeric claim at
  80-digit precision — 25/25 checks (`results/capture_cycle_lean.json`):
  `b` to all 50 pinned digits, `P/R = 16.0304722294…`, `θ_b = 3.5765°`,
  `cos θ_b = 0.9980523967…`, `γ_step = 0.0019495023…`, `T_cyc = 2.5513…`,
  `ε_b/ε = 0.99416856…`, `k*_b/k* = 0.99853894…`, uniqueness of (2,2)
  among `1 ≤ r, c ≤ 20` (nearest miss b(1,6), 3.87 % away).

## Relation to the audit red lines

The November audit established: (i) `b_eq_kirchhoff_value` is an identity of
notations; (ii) the continuous limit of the protocol is the identity flow
(`γ_eff(dt) → 0`); (iii) any derivation of `b` must introduce physical input
beyond the Kirchhoff point-vortex class (the monomial no-go theorem). The
capture cycle is exactly such physical input, and this module shows it does
what the audit required: it derives the number — the same `bCorrection`,
now as the chord share of a closed geometric cycle — from stated mechanics,
without touching the point-vortex algebra the no-go theorem protects.
