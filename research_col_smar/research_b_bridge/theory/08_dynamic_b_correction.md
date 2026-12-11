# 08 — The dynamic-procedure b-correction ΔC_s² on the full P4 ensemble: the deliverable measured

> **Program:** b-bridge / Research No. 8 (the promotion of No. 4 §7 item 1
> — "the dynamic-procedure correction is the deliverable" — from a
> 4-snapshot measurement to the full 24-snapshot ensemble)
> **Status:** executed 2026-12-11; every number below is produced by
> `08_dynamic_b_correction.py` and pinned in
> `p8h_dynamic_b_correction.json` (`all_pass = true`; SHA-256 of the
> sources recorded).
> **Field:** the bitwise-same P4 DNS ensemble as No. 4/5/6 (48³, seed
> 424242, Re_λ = 167.6); trajectory determinism gated against the pinned
> E-track (max |ΔE| = 0.0e+00).
> **Machinery:** the No. 2 diagnostics and the unified functional
> (`germano_coefficients`), applied unchanged, plus the direct ±b
> rotations.

---

## 0. Executive verdict

1. **The O(1) b-shift is an ensemble property, not a snapshot fluke.** On
   all 24 stationary snapshots at Δ = 4 dx:
   **ρ = b·N⁽¹⁾/N_G(0) = 1.1025 ensemble mean, range 1.076–1.134, ρ > 1
   on 24/24** (gates G1, G2, G4). Applying B_{θ_b} to a DNS snapshot more
   than doubles its Germano numerator, in the forward direction, on every
   member of the ensemble.
2. **The dynamic-procedure deliverable, in constants.** The corrected
   Route-B constant moves
   **C_s^B: 0.0341 → 0.0494** (linear prediction) vs **0.0493** (directly
   measured N_G(+b)/(Δ²⟨|S̄|³⟩(+b)) — linear and direct agree to 0.2 %).
   The correction ΔB = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩) is **1.10 × the base B(0)**:
   any dynamic-Smagorinsky evaluation at a coarse test filter that ignores
   the coherence channel misses an O(1) term.
3. **The linear response calculus carries the whole effect.** The odd part
   at ±b reproduces b·N⁽¹⁾ to **≤ 0.83 %** on all 24 snapshots (gate G3)
   — the cubic channel measured in No. 4 (0.8 %) is ensemble-tight.
4. **New structure: ρ anti-correlates with Re_λ.** Within the stationary
   window, **corr(ρ, Re_λ): Pearson −0.93, Spearman −0.96**; and
   corr(ρ, ε): Spearman +0.97 (the stationary ε and Re_λ fluctuate in
   antiphase snapshot-to-snapshot). The relative weight of the coherence
   channel is largest in the *less* intermittently dissipating states —
   the base numerator N_G(0) responds to the instantaneous cascade state
   faster than the manufactured channel does. This is the first
   ensemble-level structure of the partition N⁽¹⁾/N_G(0), beyond its mean.
5. **Trajectory determinism carried through.** The spin-up E-track
   reproduces the pinned No. 4 trajectory bitwise (gate G5, max
   |ΔE| = 0.0e+00); the four No. 4 sweep snapshots reappear inside the
   full-ensemble rows with identical values (ρ = 1.134/1.108/1.094/1.076
   at snapshots 0/8/16/23 — the No. 4 §3 table, reproduced exactly).

---

## 1. The measurement

### 1.1 Per-snapshot dynamic bookkeeping (Δ = 4 dx, sharp)

Per snapshot: `N_G(0)`, `⟨|S̄|³⟩`, `κ_S(Δ)` (diagnostics), the θ = 0
coefficients `N⁽¹⁾, N⁽²⁾, N⁽³⁾` (germano_coefficients), the direct
rotations `N_G(±b)`, and the bookkeeping

```
B(0) = N_G(0) / (Δ² ⟨|S̄|³⟩),       ΔB = b·N⁽¹⁾ / (Δ² ⟨|S̄|³⟩),
B(b) = B(0) + ΔB   (linear),       B(b)_dir = N_G(+b)/(Δ² ⟨|S̄|³⟩(+b)),
C_s^B(0) = √B(0),                  C_s^B(b) = √B(b).
```

**Ensemble:**

| quantity | value |
|---|---|
| N_G(0) | +2.58·10⁻⁴ (24/24 forward) |
| b·N⁽¹⁾ | +2.85·10⁻⁴ (24/24 forward) |
| ρ = b·N⁽¹⁾/N_G(0) | **1.1025** [1.076 … 1.134] |
| B(0) | 1.161·10⁻³ |
| ΔB | 1.28·10⁻³ (1.10 × B(0)) |
| C_s^B(0) | **0.0341** |
| C_s^B(b) linear | **0.0494** |
| C_s^B(b) direct | **0.0493** (0.2 % from linear) |
| odd(b)/b·N⁽¹⁾ | 0.9917–0.9922 (max dev 0.83 %) |
| corr(ρ, Re_λ) | Pearson −0.93 / Spearman −0.96 |
| corr(ρ, ε) | Spearman +0.97 |

### 1.2 The No. 4 subset, reproduced inside the full table

| snapshot | ρ (No. 4 §3) | ρ (this protocol) |
|---|---|---|
| 0 | 1.134 | 1.1342 |
| 8 | 1.108 | 1.1083 |
| 16 | 1.094 | 1.0938 |
| 23 | 1.076 | 1.0764 |

— the 4-snapshot measurement and the full-ensemble measurement agree to
the displayed precision (the same deterministic ensemble, the same
machinery).

---

## 2. Consequences for the b-bridge program

1. **The deliverable of the b-bridge program is now an ensemble statistic.**
   The phase-coherence correction to the dynamic procedure,
   `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)`, is measured forward-signed and O(1) on
   24/24 snapshots, with the linear calculus verified to 0.8 % and the
   linear-vs-direct bookkeeping agreeing to 0.2 %. The number any LES
   dynamic-procedure paper needs at coarse test filters is **ΔC_s²/C_s² =
   +1.10** on this protocol.
2. **The partition is a state diagnostic.** ρ tracks the instantaneous
   cascade state (Spearman −0.96 with Re_λ): the coherence channel is
   relatively stronger in smoother states. The partition N⁽¹⁾/N_G(0) —
   which No. 4 already showed is field-class dependent (27.8 on DNS vs
   2.0/0.44 on synthetics) — now acquires a measured *intra-ensemble*
   structure. Whether the ρ(Re_λ) trend extrapolates beyond the narrow
   stationary window (Re_λ 165–170 here) is a P5b-96³ question.
3. **The universality-curve position moves with the correction.** The
   b-corrected pair at Δ = 4 dx: B(b) = 2.44·10⁻³, C_s^B(b) = 0.0494 with
   C_K-implied ≈ 7.3 (from 12.0 at the base B(0), the No. 6 curve
   machinery) — still short of the Route-A prior 0.162 (the J3 ceiling of
   No. 3 applies to the dynamic correction as well: the b-channel is a
   correction, not a closure).
4. **The measurement is reproducible end-to-end.** One command, ~5 min,
   bitwise-deterministic, self-gated; the protocol cross-references the
   pinned No. 4 sources by SHA-256.

---

## 3. Gates (protocol `gates` block)

| gate | content | threshold | result |
|---|---|---|---|
| G1 | forward base: N_G(0) > 0 | 24/24 | OK |
| G2 | forward shift: N_G(+b) > N_G(0) | 24/24 | OK |
| G3 | odd part vs b·N⁽¹⁾ | ≤ 0.05 | OK (max 0.0083) |
| G4 | ρ in the O(1) band | [0.7, 1.5] | OK (1.1025) |
| G5 | trajectory determinism vs pinned E-track | 1e-12 abs | OK (0.0e+00) |

`all_pass = true`.

---

## 4. Reproduction

```
cd research_b_bridge/code
python3 08_dynamic_b_correction.py     # ~5 min, numpy-only, deterministic
```

writes `p8h_dynamic_b_correction.json` (protocol: constants, provenance,
24 per-snapshot rows with the full bookkeeping, ensemble block incl. the
correlations, gates, `all_pass`, SHA-256 of the sources). Reference
output of the 2026-12-11 run:

```
[P8-H] spin-up done; determinism vs pinned No.4 track: max|dE| = 0.0e+00
[P8-H] gate G1_forward_base: OK
[P8-H] gate G2_forward_shift: OK
[P8-H] gate G3_odd_part: OK
[P8-H] gate G4_rho_O1: OK
[P8-H] gate G5_determinism: OK
[P8-H] ensemble: rho mean 1.102 [1.076..1.134], rho>1 on 100%;
       C_s^B(0)=0.0341 -> C_s^B(b)=0.0494 (direct 0.0493)
[P8-H] corr(rho, Re_lambda): pearson -0.927, spearman -0.956
[P8-H] ALL_PASS = True
```

Conventions: those of No. 2/4 (repo `|S̄| = √(2 S:S)`, Leonard-form N_G,
sharp test filter Δ = 4 dx, zero-Nyquist derivatives, ε-regularized ω̂),
applied to the bitwise-pinned P4 trajectory.
