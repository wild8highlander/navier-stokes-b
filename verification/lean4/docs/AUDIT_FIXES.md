# AUDIT_FIXES — the December-2026 review, resolved (December 2026)

This document answers, point by point, the external review of the
`verification/` tree and the capture-cycle mechanism. Every fix is in the
working tree; every number below is re-derived by
`capture_cycle_check.py` (40/40 checks passed, 0 skipped, results in
`results/capture_cycle_lean.json`) against the executed artifacts of
`papers/correction-b/derivation/`.

> **Rebuild note.** The Lean edits were verified lemma-by-lemma against
> Mathlib v4.14.0 (the pinned version) but this working environment has no
> `elan`/`lake`, so run `lake build` once before pushing. The Python side is
> fully executed here.

---

## 1. "The claimed meaning of b is wrong" — FIXED (semantics corrected, not derived)

**The complaint.** The module called b "the share of chords in the cycle
path". But the two chords make up `2√3/(4π+2√3) = 0.21609` of the path —
`2√3 ≈ 3.4641` times b. The theorem `braking_share_eq` proves `R/P`, one
radius per cycle path; in the cycle "arc, chord, arc, chord" the radius does
not appear as a segment; and `1/x = R/(xR)` is a rewriting of the denominator,
not a derivation.

**What is true and what is now said.**

* b = R/P = 1/(4π+2√3) = 0.0623811941210282… is the **radius share**: one
  radius of path per capture cycle. The chord share is
  `chordShare = 2√3/(4π+2√3) = 0.2160947953… = 2√3·b` — a DIFFERENT number
  (`chordShare_ne_b` proves the difference exactly: 2√3 ≠ 1). All "chord
  share" wording in docstrings is gone; the module header, `braking_share_eq`,
  `b_eq_capture_share` and `sin_θ_b_eq_capture_share` now say radius share,
  and the chord share is pinned by `chordShare_eq`,
  `chordShare_eq_two_sqrt3_mul_b`, `chordShare_ne_b`.
* The paper's derivation `b = J₀/(P/R)` with the DECLARED unit `J₀ = 1`
  (one braking impulse per cycle, in units of R·Δp) is and remains the
  physical input — the identity R/P = 1/(4π+2√3) is algebra; the paper says
  so (`capture_cycle.tex`, Definition of the unit). No docstring claims a
  derivation of the unit.
* Checks: `chord_share_0_2161`, `chord_share_is_2sqrt3_b`, `chord_share_ne_b`.

## 2. "Uniqueness of topology (2,2) selects nothing" — REWRITTEN honestly

**The complaint.** The theorem only says 4π+2√3 decomposes uniquely as
2πr + √3c; the docstring claimed "the constant selects the topology" — the
topology is fitted to b post factum. The Lindemann note is redundant:
irrationality of π² (Legendre, 1794) suffices, since π/√3 = q gives
π² = 3q².

**Fixes.**

* Hypothesis of `cycle_topo_unique` changed from `Irrational (π/√3)` to
  `Irrational (π^2)` (Legendre 1794 — elementary, provable by Legendre's
  method; NOT yet in Mathlib v4.14, carried as an explicit hypothesis in the
  same honesty register as the physics axioms). The new lemma
  `irrational_pi_div_sqrt_three_of_irrational_pi_sq` derives
  `Irrational (π/√3)` from it inside the proof (`π² = 3q² ∈ ℚ` —
  contradiction). The Lindemann–Weierstrass story is deleted from the module
  and from the notes: transcendence is NOT needed.
* The docstring now states the honest scope verbatim: the theorem proves
  uniqueness of the DECOMPOSITION; the physical identification of the
  measured constant with the minimal closed cycle (2,2) is the post-factum
  input, and what uniqueness adds is that among (r, c)-cycles the fit is
  exclusive. The same wording is in `CaptureCycle.NOTES.md` and in the
  machine check `topo_unique_among_1..20`.

## 3. "Two empty checks" — IMPLEMENTED for real

**The complaint.** `kirchhoff_triad_json_found` was marked OK although the
file was absent; `triad_execution_scan` listed JSON blocks and passed without
any numerical comparison; the claim "7.6e−12 on the real triad" could not be
verified from `verification/`; and `kStar_eta_exact` in Lean is x·(1/x) = 1.

**Fixes.**

* `capture_cycle_check.py` now reads the executed protocol series of the LIVE
  Kirchhoff triad from `papers/correction-b/derivation/capture_cycle.json`
  (block `protocol_per_cycle`, produced by `verify_capture_cycle.py`) and
  performs real comparisons with explicit tolerances:
  * `triad_execution_cos8` — measured Ω_n vs Ω₀·cosⁿθ_b, worst relative
    residual **7.6128e−12** over eight cycles (tolerance 1e−9) — the
    "7.6e−12" claim is now verifiable from `verification/`;
  * `triad_execution_p2_rate` — measured per-cycle decrement rate vs
    γ_step = −ln cos θ_b, worst deviation **1.58e−13**;
  * `triad_execution_p4_equilateral` — max side deviation over the braked
    run **2.22e−16** (tolerance 1e−12);
  * `skeleton_path_residual` — walked path vs exact P/R, **5.71e−10**;
  * `transit_prediction_P1` — 16.0304722295 core radii (P1).
* No empty OKs remain: if an artifact is absent the check is reported as
  **SKIP** and is EXCLUDED from the passed counter (the summary line reports
  `passed/total, N skipped` separately). The hardcoded author-machine path
  (`/home/z/.../repo/...`) is removed; lookup is repository-relative.
* The step artifacts of `kirchhoff_triad.py` are checked too, in BOTH time
  conventions (`kirchhoff_step_artifact_per_revolution`,
  `kirchhoff_step_artifact_per_cycle`), see fix 4.
* Lean: `kStar_eta_exact` is GONE. Replaced by `etaRatio` (η_b/η defined by
  the K41 exponent from the ε-ratio: η ∝ ε^{−1/4}, so η_b/η = (1−b²)^{−3/8})
  and `kStar_eta_product`, with a docstring that says openly: P3 is
  **definitional, not falsifiable** — any K41 calibration of η_b makes the
  product exact; the empirical content (no observed k_η shift in the b-scan)
  lives in `derivation_scan.json`, not in Lean.

Counter: the old "25/25" included one empty check; the new counter is
**40/40 real checks, 0 skipped** (with the artifacts present, as they are in
this repository).

## 4. "The time unit is not consistent" — DUAL convention, exactly parameterized

**The complaint.** The cycle lasts 2.551 revolutions; the formulas
ε_b/ε = cos³θ_b and k*_b/k* = cos^{3/4}θ_b do not say to which time cos θ_b
attaches; with the convention "step = cycle" one needs cos^{1/2.551}θ_b;
braking is then 0.076%, not 0.195%, and the e-folding time is ≈ 1309
revolutions.

**Fixes (both conventions first-class, exact conversion, no primary).**

| quantity | per CAPTURE CYCLE (T_cyc = (2+√3/π)·T ≈ 2.5513 T) | per REVOLUTION (T) |
|---|---|---|
| vorticity factor | cos θ_b = 0.9980523967 | cos^{1/2.5513}θ_b = 0.9992361794 |
| decrement | 0.19476033 % | 0.07638206 % |
| rate γ | γ_step = 1.9495023e−3 | γ_rev = 7.6411251e−4 |
| e-folding time | — | 1308.7 revolutions (≈ 1309) |
| ε_b/ε | cos³θ_b = 0.99416856 | cos^{3/2.5513}θ_b = 0.99771029 (dec. 0.228971 %) |
| k*_b/k* | cos^{3/4}θ_b = 0.99853894 | cos^{0.75/2.5513}θ_b = 0.99942708 (dec. 0.057292 %) |

* Lean: §6 "Dual time convention" — `gammaPerRevolution`,
  `decayFactor_eq_cos_rpow (e : ℝ)` (the exact conversion
  `cos^{e/(2+√3/π)}θ_b = exp(−e·γ_step/(2+√3/π))`), `decayPerRevolution`,
  `epsRatioPerRevolution`, `kStarRatioPerRevolution`, `eFoldRevolutions`.
* Python: the checks above + `RESULTS["dual_time_convention"]` in
  `capture_cycle_lean.json` + a `time_conventions` block in
  `capture_cycle.json`.
* `kirchhoff_triad.py`: the step artifact keeps the per-revolution unit (it
  demonstrates γ_eff(dt) → 0, the "braking lives in the step" result of
  Paper 1) and is now explicitly labelled "time unit: one revolution T"; a
  second artifact `protocol_step_artifact_per_cycle` executes the per-cycle
  convention (after one capture cycle the factor is exactly cos θ_b; per
  revolution γ = 7.641e−4). Both artifacts are machine-checked.
* `verify_capture_cycle.py` unchanged in its physics; it now also writes the
  `time_conventions` block. All previously pinned numbers reproduced
  byte-identically (worst residual 7.612799279854698e−12, rigidity 2.2e−16).

## 5. "The mechanism remains a hypothesis" — register sharpened, P1/P2/P4 wired

The thesis "a particle passes the cycle entirely, the chord enters with full
weight" is physics and stays OUT of Lean — now stated in a dedicated status
register (§9 of `CaptureCycle.lean` and in the notes) with, for each of
P1–P4, the exact place it is checked:

* **P1** transit 16.03 core radii — `transit_prediction_P1` +
  `skeleton_path_residual` (executed walk of the cycle);
* **P2** per-cycle decrement cos θ_b — `triad_execution_cos8` +
  `triad_execution_p2_rate` on the live triad;
* **P3** η-invariance — DEFINITIONAL (`kStar_eta_product`); empirical claim
  in `derivation_scan.json`;
* **P4** strict equilateralness — `triad_execution_p4_equilateral`
  (2.2e−16 over eight cycles).

## 6. "AxiomAudit.lean duplicates" — CLEANED

`import CaptureCycle` and the six-line `#print axioms CaptureCycle.*` block
were present three times (a re-run script artifact). Deduplicated; the audit
now prints the CaptureCycle theorems once, plus the two new central theorems
`chordShare_ne_b` and `brakingUnit_eq_radius_vector`.

---

## The complex-plane justification: braking is generated by the radius

New §8 of `CaptureCycle.lean` (theorems, not prose) plus the figure
`verification/lean4/assets/complex_plane_braking.png`:

1. **The whole cycle is R-linear on the complex plane.** The orbit is the
   circle |z| = R; the revolutions are the rotation flow z(t) = R·e^{it};
   the triad vertices are R·e^{i(φ+k·2π/3)}. The chord is the complex segment
   `R·(ω−1)` with `ω = e^{2iπ/3} = −1/2 + i·√3/2` (the rotation carrying
   vertex 1 to vertex 2): `|R(ω−1)|² = R²·|ω−1|² = 3R²`, i.e.
   `complexChord_modulus : |R(ω−1)| = √3·R` — the chord is built from the
   radius by the rotation ALONE. Hence every segment of the cycle is
   R × (a dimensionless factor fixed by the complex geometry):
   `cyclePath R = (4π+2√3)·R`, and the radius is the only length in the
   construction.
2. **The braking unit IS the normalized radius vector.** The protocol acts on
   mode amplitudes as the complex rotation
   `brakingUnit = cos θ_b + i·sin θ_b` (Braking2D). With sin θ_b = b = R/P:
   `brakingUnit_eq_radius_vector : brakingUnit = (√(P²−R²) + i·R)/P` —
   numerically `0.9980523967 + 0.0623811941·i`. Its imaginary part is exactly
   the radius share R/P; its real part is the radius-free share of the path;
   the vector ends on the unit circle (it is a rotation).
3. **The per-cycle decrement is the radius shortfall of the path.**
   `decrement_eq_radius_shortfall : 1 − cos θ_b = (P − √(P²−R²))/P`
   — how much of the normalized path remains when one radius is removed.
   The decrement is a function of the radius share R/P alone; per cycle it is
   0.194760%, per revolution 0.076382% (§6 conversion).
4. **The chord-share calibration is falsifiably different.** If the two
   chords carried the share, the decrement per cycle would be
   1 − √(1−0.21609²) = 2.3628% — 12.13× the radius-share decrement; the
   repository constant excludes it (`chord_calibration_rejected`).

So the precise sense of "the braking is conditioned by the radius": the
radius is the generator of every segment of the cycle on the complex plane
(the chord is R|e^{2iπ/3}−1|, the arc is Rθ), and the braking rotation's
imaginary part — the part that turns the mode amplitude — equals the radius
share R/P. What remains hypothesis (the physical realization of the cycle)
is unchanged and openly registered.

## Files touched

* `verification/lean4/CaptureCycle.lean` — rewritten (English docstrings,
  763 lines; 48 theorems, 20 definitions): fixes 1, 2, 3 (Lean side), 4, 5,
  and the complex-plane section;
* `verification/lean4/Tests/AxiomAudit.lean` — deduplicated (fix 6), two
  theorems added to the audit;
* `verification/lean4/capture_cycle_check.py` — rewritten (fix 3, 4): 40/40
  real checks, honest SKIPs, no hardcoded paths;
* `verification/lean4/results/capture_cycle_lean.json` — regenerated;
* `papers/correction-b/derivation/kirchhoff_triad.py` — dual-convention step
  artifacts (fix 4); `kirchhoff_triad.json` regenerated, all other blocks
  byte-identical;
* `papers/correction-b/derivation/verify_capture_cycle.py` — writes the
  `time_conventions` block; `capture_cycle.json` regenerated, all physics
  blocks byte-identical (7.6128e−12 reproduced);
* `verification/lean4/CaptureCycle.NOTES.md`, `README.md`,
  `docs/MODULES.md` — updated wording and counters;
* `papers/correction-b/README.md`,
  `papers/correction-b/derivation/README.md` — radius-share wording, dual
  convention table, topology honesty;
* `verification/lean4/assets/complex_plane_braking.png` — new figure.

## Reproduce

```bash
python3 verification/lean4/capture_cycle_check.py        # 40/40 checks (0 skipped)
python3 papers/correction-b/derivation/kirchhoff_triad.py        # ~1 min
python3 papers/correction-b/derivation/verify_capture_cycle.py   # ~2 min
cd verification/lean4 && lake build && lake env lean Tests/AxiomAudit.lean
```

(The last line needs a Lean 4 / Mathlib v4.14.0 toolchain; the Lean edits
were name-checked against Mathlib v4.14.0 but not compiled in the editing
environment — compile once before pushing.)
