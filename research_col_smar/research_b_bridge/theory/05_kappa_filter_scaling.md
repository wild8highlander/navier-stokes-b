# 05 — The filtered-strain intermittency κ_S(Δ): the scaling function behind the corrected master relation

> **Program:** b-bridge / Research No. 5 (the measurement No. 1 §5
> designated as "the natural follow-up experiment" and No. 4 §1.2 already
> promised as the Δ = 2, 3, 4, 6 dx axis)
> **Status:** executed 2026-12-11; every number below is produced by
> `05_kappa_filter_scaling.py` and pinned in `p5e_kappa_filter_scaling.json`
> (`all_pass = true`; SHA-256 of the sources recorded).
> **Field:** the bitwise-same P4 DNS ensemble as No. 4 (48³, ν = 0.0035,
> seed 424242, 1600-step spin-up + 24 snapshots × 10 steps, Re_λ = 167.6);
> trajectory determinism gated against the pinned No. 4 E-track
> (max |ΔE| = 0.0e+00).
> **Machinery:** the No. 2 diagnostics (`strain_tensor`,
> `kappa_s_of_s2`, `filter_field`) and the DNS engine's Gaussian filter
> (`p4.gauss_hat`), applied unchanged.

---

## 0. Executive verdict

1. **The scaling function κ_S(Δ) is flat on this grid.** Across the whole
   accessible test-filter axis, Δ ∈ {1, 2, 3, 4, 6, 8, 12} dx (k_c = 24 … 2,
   k_c·η = 1.26 … 0.10), both filter families give
   **κ_S(Δ) = 1.132 … 1.152** — a ±1 % band around the exact Gaussian
   benchmark 1.141839 (No. 1 §4). The log-log power-law fit over
   k_c·η ∈ [0.10, 0.63] gives **γ = −0.0001 (sharp) and +0.0027 (Gaussian)**
   with residuals ≤ 9.3·10⁻³ — *zero* slope to within the shell-binning
   noise floor.
2. **The Route-A constant is filter-stable.** The corrected master relation
   evaluated per filter,
   `C_s(Δ) = 1/(π(3C_K/2)^{3/4}√κ_S(Δ))` at `C_K = 1.5`, spans
   **0.1614–0.1629** (sharp) and **0.1618–0.1624** (Gaussian) — a 0.9 %
   band centered on the Gaussian-benchmark value 0.16215. On this grid the
   master relation does not care which test filter Route A is evaluated at.
3. **The intermittency that lowers the Lilly constant is sub-grid.** The raw
   (unfiltered) field carries κ_S = 1.1421 — statistically identical to the
   Gaussian benchmark 1.141839, and the filtered values never leave
   1.13–1.15. At Re_λ ≈ 168 with k_η = 19.1, the strong intermittency of
   the TG demonstration field of No. 1 (κ_S = 1.6058) is nowhere in the
   resolvable band: **the Lilly-lowering intermittency lives at k·η ≳ 1,
   below every cutoff this run can resolve.** This quantifies, on the
   filter axis, the resolution statement No. 4 made on the spectrum.
4. **The two filter families agree.** |κ_S^Gauss(Δ) − κ_S^sharp(Δ)| ≤ 0.011
   at every Δ of the ensemble mean (gate G5, pre-registered band 0.10) —
   the measurement is a property of the field, not of the filter.
5. **Cross-protocol determinism.** The ensemble mean
   κ_S(Δ = 4 dx, sharp) = **1.138495** reproduces the pinned No. 4 value
   exactly (gate G2 at 1e-9); the spin-up E-track matches the pinned
   trajectory bitwise (gate G3, max |ΔE| = 0.0e+00).

---

## 1. The measurement

### 1.1 Protocol

* **Field:** the pinned P4 ensemble (No. 4 §1.1), unchanged: 48³, ν = 0.0035,
  dt = 0.004, seed 424242, 1600-step spin-up, 24 snapshots × 10 steps.
* **Filters:** sharp `k̂_c = π/Δ` (the No. 2 machinery) and Gaussian
  (`p4.gauss_hat`), at Δ ∈ {1, 2, 3, 4, 6, 8, 12} dx
  → k_c = 24, 12, 8, 6, 4, 3, 2 (grid units),
  k_c·η = 1.26, 0.63, 0.42, 0.31, 0.21, 0.16, 0.10 (η = 0.0524 from the
  ensemble ε = 5.70·10⁻³).
* **Conventions:** repo `|S̄| = √(2 S:S)`; κ_S = ⟨|S̄|³⟩/⟨|S̄|²⟩^{3/2};
  η = (ν³/ε)^{1/4} per snapshot from `dns.dissipation()`.

### 1.2 The ensemble curve

| Δ (dx) | k_c | k_c·η | κ_S sharp | κ_S gauss | C_s,A sharp | C_s,A gauss |
|---|---|---|---|---|---|---|
| 1 | 24 | 1.26 | 1.1421 | 1.1416 | 0.16213 | 0.16217 |
| 2 | 12 | 0.63 | 1.1406 | 1.1405 | 0.16224 | 0.16224 |
| 3 | 8 | 0.42 | 1.1401 | 1.1395 | 0.16227 | 0.16231 |
| 4 | 6 | 0.31 | **1.1385** | 1.1388 | **0.16239** | 0.16236 |
| 6 | 4 | 0.21 | 1.1467 | 1.1389 | 0.16180 | 0.16235 |
| 8 | 3 | 0.16 | 1.1523 | 1.1407 | 0.16141 | 0.16223 |
| 12 | 2 | 0.10 | 1.1319 | 1.1472 | 0.16286 | 0.16177 |
| raw | — | — | **1.1421** | — | — | — |

(κ_S raw = 1.14205 ensemble mean, range 1.1420–1.1421 — the unfiltered
field's strain amplitude is statistically Gaussian in this run.)

**Reading.** The Gaussian family is flat to ±0.4 % over the whole axis
(1.1388–1.1472). The sharp family is equally flat over Δ ≤ 4 dx and
k_c·η ≥ 0.1 down to k_c = 4, then wobbles (1.1467 → 1.1523 → 1.1319) —
exactly the shell-binning regime No. 1 §4 already documented (few modes
per shell below k_c = 4; the deviation band 1.1319–1.1523 brackets the
Gaussian value from both sides). No trend survives.

### 1.3 Power-law diagnostic

Fit `κ_S ~ (k_c·η)^(−γ)` over the 6 axis points with k_c·η ∈ [0.10, 0.63]
(Δ = 2…12 dx):

| family | γ | max abs residual (log-log) |
|---|---|---|
| sharp | −0.00010 | 9.3·10⁻³ |
| Gaussian | +0.00267 | 3.1·10⁻³ |

**γ = 0 to within the shell-binning noise floor** on both families. Any
genuine intermittency scaling would need |γ| ≳ 0.05 to matter for the
master relation (a 2.5 % κ_S change per filter step); the measurement
rules that out on this grid.

---

## 2. Consequences for the constants program

1. **Route A is now a *measured, filter-stable* input.** The corrected
   master relation of No. 1 can be evaluated at any test filter this run
   resolves, and the answer is C_s,A = 0.162 ± 0.001 (Gaussian benchmark
   0.16215). The two-route structure of No. 3/4 acquires a stable Route-A
   side: the 4.8× mismatch between C_s,A = 0.1624 and C_s^B = 0.0341 at
   Δ = 4 dx (No. 4 §5) is **not** a filter artifact — it persists with the
   same magnitude across the whole axis (C_s,A ∈ [0.1614, 0.1629] vs
   C_s^B ∈ [0.0202, 0.0542], No. 6).
2. **The κ_S shield gains a corollary: κ_S is not only b-shielded (No. 2/3),
   it is also *filter-flat* on this run.** The Route-A sector is doubly
   rigid — in θ and in Δ. Any b-candidate must therefore move Route B
   (as it does, O(b)), never Route A.
3. **The intermittency deficit is sub-grid, quantified.** The TG
   demonstration value κ_S = 1.6058 (No. 1 §5) would give C_s = 0.1367;
   the DNS ensemble sits at κ_S ≈ 1.142 at *every* resolvable filter. The
   intermittency that the classical Lilly debate is about is a
   k·η ≳ 1 phenomenon on this run — reachable only at the P5b 96³
   resolution (k_η → 38 at the same Re_λ scaling), where the axis can be
   extended into k·η ≥ 1.
4. **The measurement protocol is reusable.** `05_kappa_filter_scaling.py`
   recomputes the whole table from the pinned trajectory in one pass
   (~5.5 min) and gates itself against the pinned No. 4 protocol; any
   future DNS track (96³, different ν) reruns it unchanged.

---

## 3. Gates (protocol `gates` block)

| gate | content | threshold | result |
|---|---|---|---|
| G1 | Lyapunov: κ_S(Δ) ≥ 1 everywhere | 1 − 1e-12 | OK (min 1.1319) |
| G2 | cross-protocol: κ_S(4dx, sharp) = pinned No. 4 | 1e-9 rel | OK (exact) |
| G3 | trajectory determinism vs pinned E-track | 1e-12 abs | OK (0.0e+00) |
| G4 | well-posedness: ⟨|S̄|²⟩(Δ) > 0 | — | OK |
| G5 | family consistency sharp vs Gaussian | 0.10 abs | OK (max 0.011) |

`all_pass = true`.

---

## 4. Reproduction

```
cd research_b_bridge/code
python3 05_kappa_filter_scaling.py     # ~5.5 min, numpy-only, deterministic
```

writes `p5e_kappa_filter_scaling.json` next to the script (protocol:
constants, provenance incl. the pinned references, 24 per-snapshot rows ×
15 filter points, ensemble block, power-law fits, gates, `all_pass`,
SHA-256 of the sources). Reference output of the 2026-12-11 run:

```
[P5-E] pinned No.4 reference: kappa_S(4dx) = 1.138495, E-track keys [0..1400]
[P5-E] spin-up done; determinism vs pinned No.4 track: max|dE| = 0.0e+00
[P5-E] ensemble kappa_S(Delta), sharp: 1dx=1.1421, 2dx=1.1406, 3dx=1.1401,
       4dx=1.1385, 6dx=1.1467, 8dx=1.1523, 12dx=1.1319
[P5-E] ensemble kappa_S(Delta), gauss: 1dx=1.1416, 2dx=1.1405, 3dx=1.1395,
       4dx=1.1388, 6dx=1.1389, 8dx=1.1407, 12dx=1.1472
[P5-E] power law (sharp): kappa_S ~ (kc*eta)^(+0.000) over 0.10..0.63
[P5-E] ALL_PASS = True
```

Conventions: those of No. 1/2 (repo `|S̄| = √(2 S:S)`, sharp cutoff
k_c = π/Δ, Gaussian filter of the DNS engine, η per snapshot from
`dns.dissipation()`), applied to the bitwise-pinned P4 trajectory of No. 4.
