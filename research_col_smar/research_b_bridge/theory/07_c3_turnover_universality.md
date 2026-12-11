# 07 — Universality of the w³-turnover coefficient c₃ across synthetic protocol families

> **Program:** b-bridge / Research No. 7 (the measurement No. 3 §5 item 4
> explicitly designated: c₃ "— the same on all four fields — itself a
> universality candidate worth measuring")
> **Status:** executed 2026-12-11; every number below is produced by
> `07_c3_turnover_universality.py` and pinned in
> `p7g_c3_turnover_universality.json` (`all_pass = true`; SHA-256 of the
> sources recorded).
> **Machinery:** `02_b_response_experiment.py` imported unchanged
> (`germano_coefficients`, `b_transform`, `diagnostics`); the field
> construction is No. 2's `synth_uh` verbatim, with only the amplitude
> table re-normalized to the requested dissipation wavenumber.

---

## 0. Executive verdict

1. **The universality candidate survives the family enlargement.** The
   measured turnover coefficient of the Germano numerator's odd channel,
   **c₃ < 0 on all 12 fields** (gate G3): the w³-turnover of the
   universality curve (No. 3 §3.2) is sign-universal across the spectrum
   family k_η ∈ {8, 12, 16} and both field classes (gaussian and coherent).
2. **The magnitude is stable to ±16 %.** Per-family means:
   c₃ = −0.413 … −0.468 (k_η = 8), −0.414 … −0.424 (k_η = 12),
   −0.340 … −0.420 (k_η = 16); all-fields range **−0.338 … −0.468**,
   centered at −0.41 ± 0.065. The pinned No. 2 values (−0.459, −0.461,
   −0.423, −0.434 on the four k_η = 12 fields) sit inside the measured
   band.
3. **A mild k_η-trend exists:** |c₃| decreases as the dissipation scale
   moves to finer scales — per-k_η means (both classes)
   **−0.440 (k_η = 8) → −0.419 (k_η = 12) → −0.380 (k_η = 16)** (≈ −14 %
   per doubling-ish step). The turnover weakens as the protocol resolves
   more of the dissipation range; it does not disappear.
4. **The linear channel is machine-exact on every field.** The probe-window
   precision fit c₁ reproduces N⁽¹⁾ to **2.0–4.4·10⁻⁸ relative** on all 12
   fields (gate G1 ≤ 1e-4) — the manufactured Route-B channel
   `β₁ = N⁽¹⁾/(Δ²⟨|S̄|³⟩)` of No. 2/3 transfers across the whole spectrum
   family at machine grade.
5. **The exact invariants hold everywhere.** The raw rotation at s = b is
   energy-neutral to **≤ 6.7·10⁻¹⁶ relative** on all fields (gate G2) —
   the T1 theorem of No. 2, now verified on 12 independently built fields.

---

## 1. What was measured

### 1.1 The enlarged protocol

The pinned No. 2 protocol is one spectrum (K41-Pao, k_η = 12) × two field
classes × two realizations. Research No. 7 enlarges the *spectrum axis*
only:

| axis | values |
|---|---|
| dissipation wavenumber k_η | 8, 12, 16 (η = 1/k_η in the amplitude table; everything else identical) |
| field class | gauss (random-phase), coherent (+0.3 rms of P(u·∇u)) |
| realizations | 2 per (k_η, class) |
| total | **12 fields** |
| seed tree | `SeedSequence(20261210).spawn(12)`, consumed in the fixed order k_η ↑, gauss r0/r1, coherent r0/r1 |

The construction is No. 2's `synth_uh` line-for-line: independent complex
amplitudes per Cartesian component, Hermitian symmetrization on the full
spectrum, zeroed k = 0 and Nyquist planes, spectral Leray projection with
the k² = 0 guard; the coherent class adds γ·P(u·∇u) with γ = 0.30·rms
(exactly `make_coherent_field`). Only the amplitude table changes:
`|û(k)|² ∝ k^(−11/3) exp(−β (k/k_η)²)`.

### 1.2 The estimator (pinned to No. 2)

For each field: the 17-point sweep of the Germano numerator (b-family
±3b, wide ±0.15/±0.25, probes ±0.002/±0.01/±0.03); the odd part
`odd(s) = (N_G(s) − N_G(−s))/2`; the fit

```
odd(s) = c₁·s + c₃·s³   over the b-family window |s| ≤ 3b,
```

— the *identical* estimator that produced the pinned c₃ of No. 2
(`b_cut = 3·B_CONST` in `02_b_response_experiment.py`). The probe-window
cubic fit (3 parameters over 6 points, |s| ≤ 0.03) pins c₁ against N⁽¹⁾.

### 1.3 Results

**Per family (c₃ mean over 2 realizations):**

| family | c₃ | c₁/N⁽¹⁾ (max dev) |
|---|---|---|
| gauss_k8 | −0.413 | 4.4·10⁻⁸ |
| coherent_k8 | −0.468 | 3.9·10⁻⁸ |
| gauss_k12 | −0.424 | 3.0·10⁻⁸ |
| coherent_k12 | −0.414 | 2.5·10⁻⁸ |
| gauss_k16 | −0.420 | 2.8·10⁻⁸ |
| coherent_k16 | −0.340 | 2.2·10⁻⁸ |

**Per spectrum (both classes):**

| k_η | c₃ mean | N⁽¹⁾ mean |
|---|---|---|
| 8 | −0.440 | +5.19·10⁻² |
| 12 | −0.419 | +5.84·10⁻² |
| 16 | −0.380 | +5.95·10⁻² |

The per-realization spread within each family is ≤ 0.075; the
class-split at fixed k_η (gauss vs coherent) is ≤ 0.055 except at
k_η = 16 (−0.420 vs −0.340, 0.080) — the coherent admixture slightly
softens the turnover at fine dissipation scales.

---

## 2. Consequences for the b-bridge program

1. **The w³-turnover is a structural feature of the manufactured Route-B
   channel, not a protocol artifact.** It survives a 3× change of the
   dissipation wavenumber and the sign-breaking of the field class, with
   a stable sign and a ±16 % magnitude band. Any replacement theory of
   the b-channel must reproduce a negative cubic coefficient of this
   size (No. 3 §5 item 4's falsifiability list, item now measured at
   n = 12).
2. **The universality-curve turnover is bounded.** With c₃ ≥ −0.47, the
   peak of the positive branch of C_s(s) (No. 3 §3.2: reached at
   s ≈ 0.19–0.30 on the pinned fields) cannot move dramatically across
   the family: the ceiling of the pure-rotation channel stays at
   ~32–35 % of the Route-A constant for every synthetic protocol of
   this class.
3. **The k_η-trend is the first measured *systematic* of the turnover.**
   |c₃| falls ~14 % from k_η = 8 to 16. The natural extrapolation —
   toward the DNS (where No. 4 measured a far weaker cubic channel,
   c₃ ≈ −0.0100 at the probe fit convention) — suggests the turnover
   weakens with spectral resolution and with real-cascade structure;
   the DNS-side measurement on the filter axis (No. 6 §2 item 3: the
   ±b deficit grows toward fine test filters) is the complementary
   direction.
4. **The machine-grade linearity extends to the whole family.** The
   dynamic-procedure correction ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩) is now
   machine-verified (via c₁ = N⁽¹⁾) on 12 synthetic protocols — the
   linear law of No. 2/3 is protocol-independent.

---

## 3. Gates (protocol `gates` block)

| gate | content | threshold | result |
|---|---|---|---|
| G1 | probe-window c₁ vs N⁽¹⁾ on all 12 fields | ≤ 1e-4 rel | OK (max 4.4·10⁻⁸) |
| G2 | T1E energy neutrality of the raw rotation at s = b | ≤ 1e-12 rel | OK (max 6.7·10⁻¹⁶) |
| G3 | c₃ < 0 on all 12 fields | sign | OK (min −0.468, max −0.338) |

`all_pass = true`.

---

## 4. Reproduction

```
cd research_b_bridge/code
python3 07_c3_turnover_universality.py     # ~40 s, numpy-only, deterministic
```

writes `p7g_c3_turnover_universality.json` (protocol: constants, method
incl. the seed-tree mapping and the pinned No. 2 reference values, 12
per-field rows with full sweeps, family and k_η summaries, gates,
`all_pass`, SHA-256 of the sources). Reference output of the 2026-12-11
run:

```
[P7-G] universality of c3 across synthetic protocol families;
       k_eta in (8.0, 12.0, 16.0), 12 fields
[P7-G] gate G1_probe_lin: OK
[P7-G] gate G2_energy_neutrality: OK
[P7-G] gate G3_c3_negative: OK
[P7-G] c3 across families: gauss_k8=-0.413, coherent_k8=-0.468,
       gauss_k12=-0.424, coherent_k12=-0.414, gauss_k16=-0.420,
       coherent_k16=-0.340
[P7-G] ALL_PASS = True
```

Conventions: those of No. 2 (kinetic E(k), repo strain norm, sharp test
filter Δ = 4 dx, Leonard-form N_G, zero-Nyquist derivatives,
ε-regularized ω̂, grid 48³).
