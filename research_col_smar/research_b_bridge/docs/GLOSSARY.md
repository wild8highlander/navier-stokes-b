# GLOSSARY.md — the vocabulary of the b-bridge module

One-page reference for the symbols and conventions used across the seven
researches. Each entry states the definition, where it is introduced, and
where it is measured. Conventions are the master-track's (README §12 of
`research_col_smar`): kinetic spectrum, zero-Nyquist derivatives,
ε-regularized vorticity direction.

---

## The geometric input

**`b` — the geometric constant of the parent program**
`b = 1/(4π + 2√3) = 0.0623811941…` — the single numeric input of the whole
module. Re-asserted by `make_figures.py` against all six pinned protocols
at startup. (Introduced: root README §2; used everywhere.)

**`θ_b` — the physical rotation angle**
`θ_b = arcsin(b) = 0.0624217236 rad ≈ 3.577°`; `sin θ_b = b` by
construction; `1 − cos θ_b = 1.9476·10⁻³ ≈ b²/2` is the size of the even
(compressive) channel at the physical angle.

**`B_θ` — the polarization rotation**
`B_θ[u](x) = u∥ + cos θ·u⊥ + sin θ·(ω̂×u⊥)` — a pointwise rotation of the
velocity by the angle θ about the **local vorticity axis** `ω̂ = ω/|ω|`
(ε-regularized: `ω̂ = ω/√(|ω|² + (10⁻¹²·rms|ω|)²)`, odd and O(3)-equivariant,
so it does not touch the symmetry theorems). The raw map is exactly
energy-neutral (`|B_θu| = |u|` pointwise); the protocol form applies the
Leray projection afterwards (No. 2 §1.3). Expanded:
`B_θ[u] = u + s·w − (1−cos θ)·u⊥` with `w = ω̂×u⊥` — **the coherence
generator**: every Route-B response in the module is a single insertion of
w into a kernel (No. 2 §3.5, No. 6 §2).

**`s` — the sweep variable**
`s = sin θ`; the response calculus is a Taylor expansion in s at s = 0;
odd/even selection rules (T3) govern which statistics respond at O(s) and
which at O(s²).

## The two routes

**Route A — Lilly flux matching (amplitude statistics)**
`C_s² = 1/(π²·(3C_K/2)^{3/2}·κ_S(Δ))` — the corrected master relation.
Lives on ⟨|S̄|³⟩ (the *absolute* third moment of the filtered strain).
Responds to B_θ only at O(b²) (shielded). (No. 1 §4; measured No. 5.)

**Route B — Germano a priori (signed third-order correlation)**
`C_s² = N_G/(Δ²⟨|S̄|³⟩)` with the Leonard numerator
`N_G = −⟨L_ij S̄_ij⟩`, `L_ij = wide(u_i u_j) − ū_i ū_j`. Vanishes
identically on random-phase fields; responds to B_θ at O(b) on any field
(the coherence channel). (No. 1 §7; measured No. 2–6.)

**Route-A/B consistency condition**
`−⟨L:S̄⟩/(Δ²⟨|S̄|³⟩) ≈ 1/(π²(3C_K/2)^{3/2}κ_S(Δ))` — the left side moves
at O(b), the right at O(b²): the quantified b-structure of the base
equation (No. 1 §7, No. 3 §4).

## The statistical objects

**`κ_S` — strain-amplitude intermittency**
`κ_S(Δ) = ⟨|S̄|³⟩/⟨|S̄|²⟩^{3/2} ≥ 1` (Lyapunov). Convention-free (the √2 of
`|S̄| = √(2S:S)` cancels). Exact Gaussian benchmark:
`2^{3/2}Γ(4)/(Γ(5/2)5^{3/2}) = 1.1418394` (No. 1 §4 — the filtered strain
has exactly 5 degrees of freedom). On the pinned DNS ensemble it sits on
the near-Gaussian plateau [1.1385, 1.1467] across Δ/dx ∈ [2, 6]
(No. 5 §3.1).

**`N_G` — the Germano numerator**
`−⟨L_ij S̄_ij⟩`, a signed third-order correlation; the carrier of the
dynamical phase coherence. On the DNS ensemble at Δ = 4 dx:
`+2.58·10⁻⁴`, positive on 24/24 snapshots (No. 4 §1.2). Response
coefficient `N⁽¹⁾ = −⟨𝓛[u,w]:S̄ + L:S̄^w⟩` (No. 2 §3.1).

**`M3` — the one-point triad density**
`⟨(∂_j u_i)(∂_j u_l) u_l⟩` — the 4/5-law carrier at zero separation;
response coefficient `M3⁽¹⁾` (No. 2 §3.3).

**`c_s^{inj}` — the manufactured constant**
`√(b·N⁽¹⁾/(Δ²⟨|S̄|³⟩))` — the a-priori constant B_θ manufactures from a
field with zero Germano correlation. Ensemble value on the synthetic
protocol class: `0.208 ± 0.011` of Route A, 16/16 realizations in the
pre-registered band [0.15, 0.30], forward sign 16/16 (No. 7 §3.1).

**`c₃` — the w³-turnover coefficient**
The odd cubic coefficient of the Route-B curve `C_s(s)`; the rotation
family's manufactured constant peaks at `C_s ≈ 0.052–0.056` near
s ≈ 0.19–0.30 and turns over. Ensemble universal:
`c₃ = −0.432 ± 0.030` (No. 7 §3.2); on DNS it is 46× weaker
(No. 4 §2) — a measured structural difference between the synthetic class
and real turbulence.

**`C_K-implied` — the universality-curve inversion**
`(2/3)·[π²·κ_S·B]^{−2/3}` — the Kolmogorov constant Route A *would* need
for the measured Route-B pair to lie on the curve (No. 3 J1). Per filter
width it falls 4562 → 6.4 across Δ = 1…6 dx (No. 5 §3.3); at Δ = 4 dx it
is 11.7–12.4 (No. 4 §5).

## The dynamic procedure (No. 6)

**`C_dyn² = ⟨LM⟩/⟨MM⟩`** — the Germano-Lilly dynamic constant, repo
convention: `L = wide_{2Δ}(uu) − narrow_{Δ}(ū ū)`,
`M = 2(2Δ)²(widehat_{2Δ}(|S̄|S̄) − 4|S_test|S_test)`, Gaussian test filter
2Δ, raw (unclamped) least-squares coefficient — negative values mean
detected backscatter. On the DNS ensemble: `−5.82·10⁻⁶ ± 5.1·10⁻⁶`,
negative on 21/24 snapshots.

**`dC` — the dynamic-response insertion theorem (T-6B)**
`(A₁D − AD₁)/D²` with `A = ⟨LM⟩, D = ⟨MM⟩`, `A₁ = ⟨L⁽¹⁾M⟩ + ⟨L·M⁽¹⁾⟩`,
`D₁ = 2⟨M·M⁽¹⁾⟩` — the exact O(s) response of the dynamic constant;
verified to 1.1·10⁻⁷ on DNS. The measured shift `dC·b ≈ −10⁻⁴` exceeds
the base magnitude by factors 8.4–136: the coherence channel is the
leading response of the procedure at coarse test filters.

## Verification vocabulary

**Gate** — a pre-registered threshold on a measured quantity; a gate that
cannot be computed fails honestly (no clamping, no substitution). All
gates live in the protocol JSONs next to `all_pass`.

**Pinned protocol** — the JSON in `data/` produced by exactly one script;
records its constants, conventions, gates, per-measurement rows and the
SHA-256 of its own source. The committed copies were produced
byte-identically by the committed code (verified: №2/3/4 byte-identical,
№1 content-identical on rerun).

**Bitwise reproduction (G1)** — No. 5's gate: the five shared quantities
per snapshot match the pinned №4 ensemble rows with max abs diff = 0.0 —
the strongest reproducibility statement in the module.

**T-D0** — the reproducibility finding of No. 4: the shipped `p4_run.log`
of the master track is *not* reproducible from the committed
`p4_dns_les.py` (a build-tree variant); documented in the protocol, not
hidden; the committed-code trajectory is canonical.

## The inferential vocabulary (No. 10)

**Nested (two-level) ANOVA** — the decomposition of a balanced design of
`k` forcing streams × `n` snapshots: `SS_total = SS_between +
SS_within` exactly, with the variance components
`σ²_between = SS_between/(k−1)` and
`σ²_within = SS_within/(k(n−1))`. The variance of the pooled mean is
`σ²_between/n + σ²_within/(kn)` — the analytic standard error of §1 of
No. 10.

**`η²` (between-stream share)** — `SS_between/SS_total`: the fraction of
the total sum of squares that lives *between* the forcing streams. It is
the module's measure of "how much of this number is a property of the
realization rather than of the protocol": η² = 0.98–1.00 for every
coherence-side quantity, 0.056 for ε (No. 10).

**Two-stage interval** — the recommended interval of the module: the
pooled mean ± `t(0.975, k−1)·SE` with the two-stage standard error and
`k−1` degrees of freedom (3 for the committed four-stream ensemble).
Conservative by construction, unlike the cluster bootstrap at k = 4.

**Cluster (hierarchical) bootstrap** — resample the `k` forcing streams
with replacement, then the snapshots inside each drawn stream. Correct in
the limit `k → ∞`; at k = 4 it underestimates the error by a factor
≈ 1/√(k−1)/k — measured 0.43 relative to the two-stage estimator
(No. 10, gate E1b).

**Leave-one-stream-out (LOO) jackknife** — recompute the pooled estimate
with each stream removed in turn: the cheapest honest test of whether a
result is carried by a single realization (No. 10, gate E3).

**`r(Δ) = b·N⁽¹⁾/N_G(0)`** — the b-shift ratio: the size of the
coherence insertion (the odd channel, `b·N⁽¹⁾`) relative to the
dynamical base it has to compete with at the same test filter. It is the
axis of No. 11: the channel stays O(1) at every *resolved* width
(sharp 2/3/4 dx: 1.93 / 1.87 / 1.10; Gaussian 2/4/6 dx: 0.88 / 0.94 /
0.91) and **decays** as the filter is coarsened (0.334 at 6 dx sharp).
At Δ = dx it is a ratio of two structural zeros (the Leonard zero of
No. 5) and is reported, never gated.

**Viscosity ladder** — the re-measurement of the whole protocol at a
sequence of viscosities ν, trading the Reynolds number for the
resolution: `k_η = (ε/ν³)^{1/4}` moves down, so `k_max/k_η` moves up.
No. 9 walks ν = 0.0035 → 0.01 and finds the trade-off monotone and
steep (Re_λ 166.9 → 61.7 against k_max/k_η 1.24 → 3.32).

**`k_max/k_η`** — the number of grid points per Kolmogorov length: the
resolution indicator of the module. `k_max/k_η ≥ 1` means the
dissipation range is inside the box. The committed protocol has 1.24
(unresolved), the second rung of the ladder 1.73 (resolved) — and the
price is the Reynolds number.

**Free band** — the fit window k ∈ [4, 9] in grid units used for the
Kolmogorov-constant fit. At 48³ it is dissipation-dominated at every
rung of the ladder (slope −3.34 → −9.73, always steeper than −5/3), so
the `C_K` of the fit is a diagnostic of the band, not a measurement of
the constant (No. 9, §3).

## The studies (one line each)

| № | file | question | headline |
|---|---|---|---|
| 1 | `01_audit_kappa.py` | where is the hidden moment closure? | corrected master relation; κ_S^G = 1.1418394 |
| 2 | `02_b_response_experiment.py` | what does B_θ change? | odd–even selection rules; unified coherence functional |
| 3 | `03_joint_universality.py` | what does b determine? | two-route curve, separation theorem, verdict at θ_b |
| 4 | `04_dns_unified_functional.py` | does it survive a real cascade? | O(1) b-shift of N_G on DNS; κ_S shield; resolution limit |
| 5 | `05_filter_scaling.py` | how do the routes scale with Δ? | Route-B share grows 0.125→0.335; plateau κ_S(Δ) |
| 6 | `06_dynamic_b_procedure.py` | what does b do to the dynamic procedure? | insertion theorem to 1.1·10⁻⁷; O(10) shift of C_dyn² |
| 7 | `07_ensemble_robustness.py` | are the numbers ensemble facts? | c_s^{inj} 0.208 ± 0.011; c₃ universal at −0.432 ± 0.030 |
| 8 | `08_multistream_ensemble.py` | do the numbers survive a different forcing draw? | 96/96 forward across four streams; the base is stream-dependent (η² = 0.98–1.00) |
| 9 | `09_viscosity_ladder.py` | how do resolution and Re_λ trade off? | Re_λ 166.9 → 61.7 against k_max/k_η 1.24 → 3.32; the band gets *steeper*, not Kolmogorov-like |
| 10 | `10_error_budget.py` | what are the honest intervals? | the cluster bootstrap is anti-conservative at k = 4; the **sign** of the coherent base is resolved, its **magnitude is not** |
| 11 | `11_b_response_filter_axis.py` | does the channel survive the whole filter family? | O(1) at every resolved width, decaying to r = 0.334 at 6 dx sharp |
