# Delivery manifest — the capture-cycle mechanism (December 2026)

Companion delivery to `navier-stokes-b_derivation-audit_2026-12.zip`.
Restores the complete derivation folder (both papers) and adds Paper 2.

## What this delivery adds

**Paper 2 — `papers/correction-b/derivation/capture_cycle.pdf`** (7 pages,
source `capture_cycle.tex`): the physical derivation demanded by the audit —
the capture-cycle mechanism of the whirl with the strong trunk.

* trunk cross-section = equilateral triad (Lagrange relative equilibrium;
  rigidity executed to 3.8e−15; impacts cause bounded oscillation only);
* capture cycle = revolution down (2πR) + collapse chord (√3R, exact) +
  revolution up (2πR) + exit chord (√3R);
* cycle invariant P/R = 4π+2√3 = 16.0304722294… — **exactly** the denominator
  of the repository constant; braking share b = R/P = 1/(4π+2√3), matched to
  **all fifty pinned digits** of the root README;
* topology table b(r,c) = 1/(2πr+√3c): only the minimal closed cycle (2,2)
  reproduces the constant → the constant selects the topology; the
  dimensionless transit path 16.03 core radii is a DNS-falsifiable prediction;
* the protocol step is physical: one step = one capture cycle
  (T_cyc = (2+√3/π)·T ≈ 2.551 turnover periods); executed end-to-end on the
  real Kirchhoff triad: Ω_n = Ω₀·cosⁿθ_b to 7.6e−12 over eight cycles, the
  triad stays equilateral (2.2e−16);
* honest status register: exact / declared (one impulse unit per cycle, like
  ℓ in H1) / hypothesis (with named falsification measurements P1–P4).

## Files

| File | Role |
|---|---|
| `papers/correction-b/README.md` | updated post-audit note and reading path (both papers) |
| `papers/correction-b/derivation/README.md` | the derivation folder guide (both papers) |
| `papers/correction-b/derivation/capture_cycle.tex/.pdf` | **Paper 2 — the mechanism** |
| `papers/correction-b/derivation/verify_capture_cycle.py` | the mechanism check (writes `capture_cycle.json`) |
| `papers/correction-b/derivation/capture_cycle.json` | pinned numbers of Paper 2 |
| `papers/correction-b/derivation/main.tex/.pdf` | Paper 1 — the audit (unchanged from the audit delivery) |
| `papers/correction-b/derivation/derive_b_scan.py`, `kirchhoff_triad.py`, `derivation_scan.json`, `kirchhoff_triad.json`, `fig_*` | Paper 1 artifacts (unchanged) |

## Reproduce

```bash
python3 papers/correction-b/derivation/verify_capture_cycle.py   # ok = true
tectonic  papers/correction-b/derivation/capture_cycle.tex        # rebuild Paper 2
```

Integrity: `unzip -t navier-stokes-b_capture-cycle_2026-12.zip`.

## Addendum — the Lean 4 formalization of the capture cycle (same day)

The construction of Paper 2 is now machine-checked: **13 modules, 272
kernel-checked theorems, 0 `sorry`, 0 project axioms** (`lake build` clean;
the axiom base of 91 central theorems printed by `Tests/AxiomAudit.lean`
is only `{propext, Quot.sound, Classical.choice}`).

| File | Role |
|---|---|
| `verification/lean4/CaptureCycle.lean` | **the formalization**: path `2πR+√3R+2πR+√3R = (4π+2√3)R`, the braking share `b = R/P` with scale invariance, the topology table `b(r,c)` with the uniqueness of the minimal cycle (2,2), `cos θ_b = √(1−b²)`, `γ_step = −½ln(1−b²)`, `T_cyc = (2+√3/π)T`, the decay law `Ω_n = Ω₀cosⁿθ_b`, the closed forms `ε_b/ε = cos³θ_b`, `k*_b/k* = (1−b²)^{3/8}`, `k*_b·η_b = k*·η` |
| `verification/lean4/CaptureCycle.NOTES.md` | companion notes: exact / declared / hypothesis register, why `Irrational (π/√3)` is an explicit hypothesis (Lindemann is not in Mathlib v4.14) |
| `verification/lean4/capture_cycle_check.py` | 80-digit re-derivation of every numeric claim — 25/25 |
| `verification/lean4/results/capture_cycle_lean.json` | the pinned check results |

Honesty register (mirrored from Paper 2 into the module docstring): the
algebra is **exact**; "one protocol step = one capture cycle" and uniform
transit are **declared**; the capture mechanism itself remains a
**hypothesis** under the falsifiable predictions P1–P4.

Reproduce:

```bash
cd verification/lean4 && lake build CaptureCycle       # 0 errors, 0 sorries
lake env lean Tests/AxiomAudit.lean                    # clean axiom base
python3 verification/lean4/capture_cycle_check.py      # 25/25, ALL OK
```
