# Research No.1–2 (b-bridge): κ_S closure audit + response theory of B_θ

This PR lands the first two studies of the **b-bridge** program: deriving the
Smagorinsky constant from the geometric correction `b = 1/(4π + 2√3) ≈ 0.0624`
(`θ_b ≈ 0.06242 rad`) through the chain

> `b → phase coherence → transport statistics → (C_K, C_s)`,

with the master relation `C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)` as the hub.

## Files

| File | Role |
|------|------|
| `01_cs_moment_closure_audit.md` | Research No.1: audit of the hidden κ_S moment closure; Routes A (Lilly flux) vs B (Germano a priori) |
| `01_audit_kappa.py` | Research No.1: executable moment-closure audit |
| `p1a_kappa_audit.json` | Research No.1: pinned audit protocol |
| `sk_core_kappa.py` | Research No.1: additive κ_S-explicit patch of the master-relation core |
| `02_b_theta_response.md` | Research No.2: response theory of the polarization rotation B_θ — triads, κ_S, Germano numerator |
| `02_b_response_experiment.py` | Research No.2: numerical experiment validating the response theory |
| `p2b_b_response.json` | Research No.2: pinned protocol, `all_pass = true`, code SHA-256 locked |
| `README.md` | documentation of the research track in `code/python` |

## What Research No.1 establishes

The κ_S moment-closure audit splits the constants program into two
independent estimators of C_s: **Route A** (Lilly flux matching, lives on the
amplitude statistics `⟨|S̄|³⟩` summarized by κ_S) and **Route B** (Germano
a priori, lives on the signed third-order correlation `−⟨L_ij S̄_ij⟩`, which
vanishes identically on random-phase fields and is rebuilt only by the phase
coherence of the cascade).

## What Research No.2 establishes

The polarization rotation `B_θ` (Rodrigues point-wise rotation, L2 spectrum
`{1, e^{±iθ}}`, identity `div B_θ[u] = −sin θ·ω`) acts **asymmetrically** on
the two routes:

1. **Route B is injected at O(b).** With the decomposition
   `B_θ = V_odd + sin θ·W_even` (generator `W_even = ω̂×u⊥`, even under
   `u → −u`), every third-order statistic of `B_θ u` — Germano numerator,
   triad density, skewness — acquires an O(sin θ) ≈ O(b) response **on any
   field, including a Gaussian random-phase field**, with sign flipping
   under `θ → −θ`. Verified to **3·10⁻⁸ relative** by an explicit response
   calculus (all first-order coefficient tensors `A₂, A₃, B₂, B₃, Λ₁, Λ₂`,
   `M3⁽¹⁾` derived in closed form).
2. **Route A responds only at O(b²).** κ_S, `E(k)` and `⟨|S|²⟩` are
   sign-even functionals; measured at the physical angle
   **Δκ_S/κ_S ≤ 0.32 %**, hence **ΔC_s/C_s ≤ 0.16 %** through Route A.
3. **Unified coherence functional.** All O(s) coefficients reduce to one
   operation — replacing a single field factor in the functional kernel by
   the vorticity-conditioned generator `w = ω̂×u⊥` — which is the analytic
   input prepared for Research No.3 (joint universality theorem).

## Numerical validation

Protocol `p2b_b_response.json`: grid 48³, seed 20261210,
`s ∈ {±1, ±2, ±3}·b` plus probes `{±0.002, ±0.01, ±0.03}`,
`all_pass = true`; the odd/even split identities (Germano numerator, M₃,
skewness) hold to machine precision. The pinned protocol locks the code by
SHA-256, so every number above is reproducible from the committed source.

## Reviewer notes

- The research artifacts are additive: no existing file under
  `research_col_smar/code/python/` is modified except `README.md`
  (one documentation table).
- Known numerical conventions fixed during validation: independent scalar
  synthesis fields per component; full `fftn` spectrum with Hermitian
  symmetry for the half-plane Leray projection; Nyquist bin
  `_KF[N//2] = 0.0` in `fftfreq` (error ≤ 8·10⁻¹⁶).
