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

## Addendum 2 — Paper 3: the wave coupling (the December-2026 second review)

The December-2026 second review accepted the hierarchy *b local and
universal; C_K couples along the wave; C_S is the population of the flow*
and demanded precision in eight places. **Paper 3 —
`papers/correction-b/derivation/wave_coupling.pdf`** (10 pages, source
`wave_coupling.tex`; Russian summary `wave_coupling.ru.md`) answers all
eight, with the exact layer machine-checked:

* **scope (D1):** a wave is not a vortex — the capture cycle is claimed only
  for the vortical carriers (breaking-wave barrel, Langmuir cells); the
  potential wave enters as the sweep only;
* **coupling semantics (D2):** the U4 bridge `ε = w³/(C_K^{3/2}k²)` vs the
  measured C_K (spectral amplitude) vs the Biot–Savart side coupling
  `Γ/(2πd)` — linear, superposing; the reviewer normalization
  `C_K = c_Γ²/(2π)^{10/3}` recorded as the exact round-trip
  `c_Γ = (2π)^{5/3}√C_K = 26.203` (OPEN as a measurement — O1);
* **chain vs parallel, pre-registered before any C_S data (D3):**
  `C_S/C_S,Lilly = cos^{αN}θ_b` with the DERIVED exponent
  `α = 1/(2+√3/π) = 0.39195` (exact Lean bounds `1/3 < α < 2/5`) and
  `N = L_coh/d` measured independently; the parallel mean is `cos θ_b` for
  any N; the review's α = 1 fit through N ≈ 280 is one free parameter
  (N ≈ 714 at the derived α); prediction P5;
* **the drift reading (D4, D5):** R = the orbit-centre displacement;
  the ω-algebra `1+ω+ω² = 0` (machine-exact) proves the three consecutive
  chords telescope to zero — (3,3) cannot brake; the two-chord displacement
  is `√3·R` with a purely vertical middle chord; the honest tension is three
  exact, pairwise distinct readings T1 `b = 0.0624` / T2 `√3·b = 0.108` /
  T3 `(√3/2)·b = 0.054`, separated by one DNS measurement (P6);
* **when braking (D6):** one law, two clocks — per cycle `0.194760 %`,
  per revolution `0.076382 %` (exact conversion); the mechanism reading is
  the per-cycle one;
* **the b-family (D8):** `b(r,c) = 1/(2πr+√3c)` with the constant as the
  minimal closed member; the topology mix `b_eff = Σ w_j·b(r_j,c_j)`
  (+3.33 % / +6.67 % in the worked examples); both placements of b (into C_K
  vs into the multiplier inside C_S) carried OPEN with the discriminator
  D-b; transcendence and "fluid-only" caveats recorded (D7).

### Files

| File | Role |
|---|---|
| `papers/correction-b/derivation/wave_coupling.tex/.pdf` | **Paper 3 — the wave coupling** |
| `papers/correction-b/derivation/wave_coupling.ru.md` | Russian summary of Paper 3 |
| `papers/correction-b/derivation/verify_wave_coupling.py` | the Paper-3 check (writes `wave_coupling.json`) |
| `papers/correction-b/derivation/wave_coupling.json` | pinned numbers of Paper 3 |
| `verification/lean4/WaveCoupling.lean` | **the formalization**: the chord algebra (`1+ω+ω²=0`, three chords → 0, two-chord modulus `√3·R`, the vertical middle chord), the three drift readings (pairwise distinct), the derived exponent `α` with exact bounds, the chain factor `cos^{αN}θ_b` vs the N-independent parallel mean, the coupling algebra (`fluxFromCK`, the `c_Γ` round-trip, Biot–Savart) — 28 theorems, 0 `sorry` |
| `verification/lean4/WaveCoupling.NOTES.md` / `.ru.md` | companion notes (EN/RU): exact / registered / open register |
| `verification/lean4/wave_coupling_check.py` | 80-digit re-derivation of every numeric claim — 29/29 |
| `verification/lean4/results/wave_coupling_lean.json` | the pinned check results |
| `verification/lean4/Tests/AxiomAudit.lean` | now 128 `#print axioms` lines (14 WaveCoupling + 12 one-b stability + 9 flux-identity theorems printed) |

Lean core after the delivery: **15 modules, 350 kernel-checked theorems,
0 `sorry`, 0 project axioms** (`lake build` clean on the real Mathlib
v4.14.0 toolchain; the axiom base of the 128 printed central theorems is
only `{propext, Quot.sound, Classical.choice}`). Note: the theorem counter
in `Main.lean` had drifted (declared 272, actual 297 before this delivery);
it is re-pinned to the audited 350 and the census tables of
`verification/lean4/README.md` and `verification/README.md` are re-derived
from the sources.

Reproduce:

```bash
python3 papers/correction-b/derivation/verify_wave_coupling.py   # ok = true
python3 verification/lean4/wave_coupling_check.py                # 29/29, ALL OK
tectonic papers/correction-b/derivation/wave_coupling.tex        # rebuild Paper 3
cd verification/lean4 && lake build && lake env lean Tests/AxiomAudit.lean
```
