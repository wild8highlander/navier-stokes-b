# 06 — The coherence base N_G(0, Δ) across the test-filter axis: where the Germano numerator lives

> **Program:** b-bridge / Research No. 6 (the measurement No. 4 §7 item 3
> designated as "the next measurement axis": the filter-width dependence
> of the coherence base)
> **Status:** executed 2026-12-11; every number below is produced by
> `06_germano_filter_axis.py` and pinned in `p6f_germano_filter_axis.json`
> (`all_pass = true`; SHA-256 of the sources recorded).
> **Field:** the bitwise-same P4 DNS ensemble as No. 4/5 (48³, seed 424242,
> Re_λ = 167.6); trajectory determinism gated against the pinned E-track
> (max |ΔE| = 0.0e+00).
> **Machinery:** the No. 2 diagnostics and `germano_coefficients`
> (the unified functional), applied unchanged at five test filters.

---

## 0. Executive verdict

1. **The forward base is a property of the whole filter axis, not of one
   filter.** N_G(0, Δ) > 0 on **24/24 snapshots at every sharp test filter**
   Δ ∈ {2, 3, 4, 6, 8} dx (gate G1, pre-registered band ≥ 90 % — the
   measured fraction is 100 % everywhere). The ensemble base grows from
   **5.2·10⁻⁵ (Δ = 2 dx) through 1.7·10⁻⁴ (Δ = 3 dx) and 2.58·10⁻⁴
   (Δ = 4 dx, the pinned No. 4 value, reproduced exactly) to a peak of
   3.0·10⁻⁴ (Δ = 6 dx)** and collapses to 7.2·10⁻⁵ at Δ = 8 dx.
2. **Route B on the axis: C_s^B(Δ) = 0.0202 → 0.0276 → 0.0341 → 0.0542 →
   0.0334.** The a-priori constant rises with the filter width up to 6 dx
   (×1.6 of the No. 4 point) and turns over at 8 dx — the base numerator
   grows slower than Δ²·⟨|S̄|³⟩ beyond k_c ≈ 3–4.
3. **The b-shift ratio ρ(Δ) = b·N⁽¹⁾(Δ)/N_G(0, Δ) is strongly
   non-monotone: 1.93 → 1.88 → 1.10 → 0.33 → 0.57.** The O(1) regime is
   a *fine-filter* phenomenon: at Δ = 2–3 dx the manufactured channel
   DOUBLES the base (ρ ≈ 1.9); at Δ = 4 dx it rivals it (1.10, the No. 4
   value reproduced); at Δ = 6–8 dx the dynamical base dominates and the
   b-channel is a 33–57 % correction. The dynamic-procedure correction
   ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩) is O(1) precisely where a coarse-grid LES
   places its test filter relative to the forced scales — not everywhere.
4. **The response calculus holds across the axis.** The odd part at ±b
   matches b·N⁽¹⁾ to 0.7–5.2 % on all 20 (snapshot, Δ) pairs (gate G3,
   envelope 0.06; the deficit is the measured cubic channel, which grows
   toward fine filters). N_G(+b) > N_G(0) on all 20 pairs (gate G4).
5. **The Gaussian family halves the numerator.** At Δ = 4 dx the Gaussian
   filter gives N_G(0) = +1.22·10⁻⁴ against the sharp +2.58·10⁻⁴ (κ_S
   agrees to 0.03 %): the Leonard tensor is filter-family dependent, as
   it must be — the *sign* (forward) and the O(1) b-structure are not.

---

## 1. The axis measurement

### 1.1 Ensemble per filter (24 snapshots, sharp)

| Δ (dx) | k_c | N_G(0, Δ) | κ_S(Δ) | ⟨\|S̄\|³⟩(Δ) | B(0, Δ) | C_s^B(Δ) | C_K-implied | C_s,A prior |
|---|---|---|---|---|---|---|---|---|
| 2 | 12 | +5.18·10⁻⁵ | 1.1406 | 1.835 | 4.12·10⁻⁴ | **0.0202** [0.0191–0.0213] | 24.2 | 0.1622 |
| 3 | 8 | +1.67·10⁻⁴ | 1.1401 | 1.417 | 7.63·10⁻⁴ | **0.0276** [0.0274–0.0278] | 15.9 | 0.1623 |
| 4 | 6 | **+2.58·10⁻⁴** | 1.1385 | 0.812 | 1.161·10⁻³ | **0.0341** [0.0334–0.0347] | 12.0 | 0.1624 |
| 6 | 4 | +2.99·10⁻⁴ | 1.1467 | 0.165 | 2.94·10⁻³ | **0.0542** [0.0539–0.0546] | 6.4 | 0.1618 |
| 8 | 3 | +7.20·10⁻⁵ | 1.1523 | 0.059 | 1.12·10⁻³ | **0.0334** [0.0318–0.0353] | 12.3 | 0.1614 |

(C_s^B is the ensemble mean of the per-snapshot √(N_G/(Δ²⟨\|S̄\|³⟩)); the
bracketed band is the per-snapshot min–max. At Δ = 4 dx the value and the
band reproduce No. 4 §5 exactly.)

**Reading.** The base numerator peaks near k_c = 4 (Δ = 6 dx) at
+3.0·10⁻⁴ — 1.6× the No. 4 filter value — and is *smallest* at the
finest (Δ = 2 dx) and coarsest (Δ = 8 dx) ends of the axis; the filtered
strain amplitude ⟨\|S̄\|³⟩ falls steeply with Δ (1.84 → 0.059), so the
B(0, Δ) ratio peaks harder than the numerator itself (4.1·10⁻⁴ → 2.9·10⁻³,
×7). C_K-implied tracks the inverse: 6.4 at the peak, 24 at the fine end.
The Route-A prior is flat at 0.162 (No. 5) — the Route-A/Route-B mismatch
C_s,A/C_s^B = 3.0–8.0× across the axis, smallest where the base peaks.

### 1.2 The b-shift across the axis (snapshots 0/8/16/23)

| Δ (dx) | N⁽¹⁾(Δ) range | odd(b)/b·N⁽¹⁾ | ρ(Δ) ensemble |
|---|---|---|---|
| 2 | +1.19…+2.09·10⁻³ | 0.948–0.962 | **1.93** |
| 3 | +4.4…+5.7·10⁻³ | 0.987–0.989 | **1.88** |
| 4 | +4.2…+5.0·10⁻³ | 0.992 | **1.10** |
| 6 | +1.6·10⁻³ | 0.994 | 0.33 |
| 8 | +6.5·10⁻⁴ | 0.994 | 0.57 |

The linear-response machinery is exact at every filter (the odd part
reproduces b·N⁽¹⁾ within the cubic envelope; gate G3). The *ratio* to the
base is what moves: at fine filters the manufactured channel doubles the
base; at Δ = 6 dx the base triples over the b-channel.

---

## 2. Consequences for the b-bridge program

1. **The dynamic-procedure correction is filter-localized.** No. 4's
   O(1) verdict at Δ = 4 dx generalizes as: ρ(Δ) > 1 for Δ ≤ 4 dx,
   ρ(Δ) < 1 for Δ ≥ 6 dx, on this run. A dynamic-Smagorinsky
   implementation at test-filter ratio Δ_test/Δ_grid = 4 (the standard)
   sits exactly at the crossover — the coherence channel and the
   dynamical base are *comparable there*, which is the worst case for
   any procedure that ignores one of them.
2. **The Route-B curve position is now a function, not a point.** With
   No. 5 (Route A flat at 0.162) and No. 6 (Route B moving 0.020–0.054),
   the two-route consistency condition of No. 1 §7 can be evaluated on
   the whole axis: it fails everywhere on this 48³ grid by a factor
   3.0–8.0 in C_s — the resolution statement of No. 4 §5, now
   quantified along Δ.
3. **The cubic channel grows at fine filters.** The ±b deficit against
   b·N⁽¹⁾: 0.7–0.8 % at Δ = 4–8 dx, 1.2–1.3 % at Δ = 3 dx, 4.7–5.2 % at
   Δ = 2 dx. The w³-channel (c₃, No. 7) strengthens as the test filter
   approaches the grid scale — consistent with the DNS cubic coefficient
   (c₃ = −0.0100 at 4 dx, No. 4 §2) being filter-dependent.
4. **The Gaussian cross-check anchors the filter-family dependence.**
   κ_S identical (1.1388 vs 1.1385), N_G halved (1.22 vs 2.58·10⁻⁴): the
   base numerator is a *filtered* object through and through — only the
   selection rules and the O(b) structure survive the family change,
   exactly as the theory demands.

---

## 3. Gates (protocol `gates` block)

| gate | content | threshold | result |
|---|---|---|---|
| G1 | forward base: N_G(0, Δ) > 0 fraction | ≥ 0.90 ∀Δ | OK (1.000 ∀Δ) |
| G2 | cross-protocol at Δ = 4 dx: N_G(0), κ_S | 1e-9 rel | OK (exact) |
| G3 | odd part vs b·N⁽¹⁾ across 20 pairs | ≤ 0.06 | OK (max 0.052) |
| G4 | forward shift N_G(+b) > N_G(0) | 20/20 | OK |
| G5 | trajectory determinism vs pinned E-track | 1e-12 abs | OK (0.0e+00) |

`all_pass = true`. (G3's envelope is the measured cubic channel: 0.8 %
at the No. 4 filter, growing to 5.2 % at Δ = 2 dx — documented in the
script docstring and in §1.2 above; the gate verifies the O(s) machinery,
which any machinery error would break at O(1).)

---

## 4. Reproduction

```
cd research_b_bridge/code
python3 06_germano_filter_axis.py     # ~6 min, numpy-only, deterministic
```

writes `p6f_germano_filter_axis.json` (protocol: constants, provenance,
24 per-snapshot rows × 5 filters + Gaussian cross-check, ensemble block,
20 b-shift rows, gates, `all_pass`, SHA-256 of the sources). Reference
output of the 2026-12-11 run:

```
[P6-F] spin-up done; determinism vs pinned No.4 track: max|dE| = 0.0e+00
[P6-F] gate G1_forward_base: OK
[P6-F] gate G2_cross_protocol: OK
[P6-F] gate G3_odd_part: OK
[P6-F] gate G4_forward_shift: OK
[P6-F] gate G5_determinism: OK
[P6-F] ensemble C_s^B(Delta): 2dx=0.0202, 3dx=0.0276, 4dx=0.0341,
       6dx=0.0542, 8dx=0.0334
[P6-F] ensemble rho(Delta): 2dx=1.925, 3dx=1.879, 4dx=1.103, 6dx=0.334,
       8dx=0.568
[P6-F] gaussian 4dx cross-check: NG0=+1.2206e-04 (sharp +2.5823e-04)
[P6-F] ALL_PASS = True
```

Conventions: those of No. 2/4 (repo `|S̄| = √(2 S:S)`, Leonard-form
N_G, sharp test filters in grid units × dx, zero-Nyquist derivatives,
ε-regularized ω̂), applied to the bitwise-pinned P4 trajectory.
