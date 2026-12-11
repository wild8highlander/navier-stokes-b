# DERIVATIONS.md — the worked derivations of the b-bridge module

Step-by-step derivations of the four load-bearing results, at the level of
detail the theory documents state and the protocols verify. Notation
follows docs/GLOSSARY.md; every numbered equation here is machine-checked
by the corresponding gate in `code/`.

---

## D1. The corrected master relation (Research No. 1)

**Claim.** Exact flux matching of the Smagorinsky closure gives
`C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)` with
`κ_S = ⟨|S̄|³⟩/⟨|S̄|²⟩^{3/2} ≥ 1`.

**Step 1 — the second-moment integral.** With the kinetic convention
`∫E dk = ½⟨u²⟩` and the strain norm `|S̄|² = 2S̄_ijS̄_ij`:

```
⟨|S̄|²⟩ = ⟨∂_j u_i ∂_j u_i⟩ = 2∫₀^∞ k² E(k) dk.
```

(The factor 2 is the "factor-2 trap" of the master README §12: the trace
double-counts the two index contractions; the repo handles it correctly.)

**Step 2 — the sharp cutoff.** Insert `E = C_K ε^{2/3} k^{−5/3}` with a
sharp cutoff `k_c = π/Δ`:

```
2·C_K ε^{2/3} ∫₀^{k_c} k^{2−5/3} dk = 2·C_K ε^{2/3} · k_c^{4/3}/(4/3)
                                     = (3/2)·C_K ε^{2/3} k_c^{4/3}.
```

**Step 3 — the sgs dissipation, exact algebra.** From `ν_t = (C_sΔ)²|S̄|`
and `τ_ij = −2ν_t S̄_ij`:

```
ε_sgs = −⟨τ_ij S̄_ij⟩ = 2(C_sΔ)²⟨|S̄|·S̄_ijS̄_ij⟩ = (C_sΔ)²⟨|S̄|³⟩,
```

using `|S̄|·S̄_ijS̄_ij = |S̄|³/2` (the single factor 2 is absorbed by the
norm convention of step 1 — this is why the norm choice matters).

**Step 4 — the closure, made explicit.** Stationarity (`ε_sgs = ε`) with
`k_c = π/Δ` requires

```
1 = (C_sΔ)² · κ_S · ⟨|S̄|²⟩^{3/2} / ε,  ⟨|S̄|²⟩^{3/2} = [(3/2)C_K]^{3/2} ε k_c²,
⟹ C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S).
```

The historical chain silently set κ_S = 1 (site 1: `lilly_cs`; site 2: the
P3 proxy). Lyapunov's inequality `⟨X³⟩^{1/3} ≥ ⟨X²⟩^{1/2}` on `X = |S̄| ≥ 0`
gives κ_S ≥ 1, equality iff the amplitude is ensemble-constant — so
0.17327 is an upper bound, not a universal constant.

**Step 5 — the Gaussian benchmark.** For a Gaussian incompressible field
with `G_L = ⟨(∂₁u₁)²⟩` the nine strain components decompose into a
traceless diagonal triple `(S₁₁, S₂₂, S₃₃)` with covariance matrix having
eigenvalues `G_L, G_L, −G_L − G_L` (tracelessness), and three independent
off-diagonals with variance `3G_L/4`. The weighted sum
`|S|² = 3G_L·χ²₅` has exactly 5 degrees of freedom, hence

```
κ_S^G = ⟨χ₅³⟩/⟨χ₅²⟩^{3/2} = 2^{3/2}Γ(4)/(Γ(5/2)5^{3/2}) = 1.1418394.
```

*Verified:* `kappa_s_gaussian_monte_carlo` (MC 1.141818, rel err 1.9e-05)
and the pinned tensor snapshot (1.1381). Gate: protocol `p1a`, section
`gaussian_benchmark`.

---

## D2. The odd–even selection rules (Research No. 2, T3)

**Claim.** Under `u → −u` the map `B_θ` splits as
`B_θ[−u] = −V_odd + s·W_even` with `V_odd = u∥ + cos θ·u⊥` (odd) and
`W_even = ω̂×u⊥` (even); therefore every third-order statistic responds
oddly in s and every second-order statistic evenly, on sign-symmetric
ensembles.

**Step 1 — the parity of ω̂.** `ω = ∇×u` is linear in u, hence odd;
`ω̂ = ω/|ω|` is odd (the ε-regularizer is even: it uses `|ω|²`).

**Step 2 — the split.** `u∥ = (u·ω̂)ω̂` is a product of two odd factors →
odd. `u⊥ = u − u∥` → odd. `ω̂×u⊥` = odd × odd → even. With
`B_θ = u∥ + cos θ·u⊥ + sin θ·(ω̂×u⊥)`:

```
B_θ[−u] = −[u∥ + cos θ·u⊥] + sin θ·(ω̂×u⊥) = −V_odd + s·W_even.
```

Equivalently: `B_θ[u] = −B_{−θ}[−u]` — the rotation family is odd in the
*pair* (u, θ).

**Step 3 — the ensemble consequence.** If the ensemble is invariant under
`u → −u`, the statistics at +θ and −θ are related by pointwise negation:
for any functional `𝓕` of degree n in u,

```
⟨𝓕[B_θ u]⟩ ± ⟨𝓕[B_{−θ} u]⟩ : the odd-in-s part is
⟨𝓕[B_θ u] − 𝓕[B_{−θ} u]⟩/2 = ⟨𝓕^{odd}[B_θ u]⟩,
```

and `𝓕^{odd} ≠ 0` only for sign-odd functionals (odd degree: third-order
statistics), which vanish at s = 0 exactly on sign-symmetric ensembles.
Sign-even functionals (second order: κ_S, E(k), ⟨|S|²⟩) respond only
through the even channel, i.e. at O(s²) at leading order.

**Step 4 — why this matters.** The Germano numerator is degree 3 and
sign-odd: on a random-phase field it is zero at s = 0 (P3), and B_θ
manufactures it linearly: `N_G[s] = s·N⁽¹⁾ + O(s²)`. This is the
coherence-injection mechanism — the entire Route-B response of the
module. *Verified to 3·10⁻⁸* (gate T3/T5, protocol `p2b`).

---

## D3. The dynamic-procedure insertion theorem (Research No. 6, T-6B)

**Claim.** `C_dyn²(s) = C_dyn²(0) + s·dC + O(s²)` with
`dC = (A₁D − AD₁)/D²`, `A = ⟨LM⟩`, `D = ⟨MM⟩`, and `A₁, D₁` the single
insertion functionals of `w = ω̂×u⊥`.

**Step 1 — the L kernel.** `L_ij = wide_{2Δ}(u_i u_j) − narrow_{Δ}(ū_i ū_j)`
is a sum of two filtered bilinear terms. Under `u → u + s·w`:

```
(u_i + s w_i)(u_j + s w_j) = u_i u_j + s(u_i w_j + w_i u_j) + O(s²),
```

and the filters are linear, so

```
L⁽¹⁾_ij = wide_{2Δ}(u_i w_j + w_i u_j) − narrow_{Δ}(ū_i w̄_j + w̄_i ū_j),
w̄ = G_Δ w.
```

(The two terms carry different filters — the repo's wide-narrow variant;
the insertion respects each kernel term by term.)

**Step 2 — the M kernel.** `M_ij = 2(2Δ)²[widehat_{2Δ}(|S̄|S̄_ij) −
4|S_test|S_test,ij]`. The insertion acts on `|S|S_ij` through

```
d(|S|S_ij)[w] = d|S|·S_ij + |S|·S^w_ij,   d|S| = (S:S^w)·2/|S|,
```

(the derivative of `|S| = √(2S:S)`; the √2 cancels), applied at the grid
level with `w̄ = G_Δ w` and at the test level with `w_test = G_{2Δ} w`:

```
M⁽¹⁾_ij = 2(2Δ)²[wide_{2Δ}(ds̄ S̄_ij + |S̄| S^w̄_ij)
          − 4(ds_test S_test,ij + |S_test| S^wtest,ij)].
```

**Step 3 — the ratio.** `A(s) = ⟨L(s)M(s)⟩ = A + s(⟨L⁽¹⁾M⟩ + ⟨LM⁽¹⁾⟩)`;
`D(s) = ⟨M(s)M(s)⟩ = D + 2s⟨MM⁽¹⁾⟩`. The quotient rule to first order:

```
C_dyn²(s) = (A + sA₁)/(D + sD₁) = A/D + s·(A₁D − AD₁)/D² + O(s²).
```

Everything on the right is a functional of the *unrotated* snapshot — no
sweeping required. *Verified to 1.1·10⁻⁷* (gate T-6B, protocol `p6f`).

---

## D4. The two-route inversion (Research No. 3, J1)

**Claim.** The system `{Route A: C_s² = 1/(π²(3C_K/2)^{3/2}κ_S)`,
`Route B: C_s² = B}` has the unique solution
`C_s = √B, C_K = (2/3)(π²κ_S B)^{−2/3}`.

**Proof.** Fix κ_S > 0 and B > 0. Route A maps `C_K ↦ A = 1/(π²(3C_K/2)^{3/2}κ_S)`;
`C_K ↦ (3C_K/2)^{3/2}` is a strictly increasing bijection of (0, ∞) onto
(0, ∞), hence so is `C_K ↦ A`. The pre-image of B is therefore the single
value `C_K* = (2/3)(π²κ_S B)^{−2/3}`, and `C_s = √B` follows from Route B.
∎ (Verified as an arithmetic identity to 6.7·10⁻¹⁶ on all curve points —
gate `J1_max_inversion_rel`.)

**Consequence.** The pair (C_s, C_K) is a *function* of the coherence
state (κ_S, B) — one parametrized curve — and any mechanism that moves the
coherence state moves the pair along it. The b-rotation moves it strictly
in the C_s direction at O(b) (κ_S shielded at O(b²), B at O(b)) — the
separation theorem.

---

## D5. The Gaussian-benchmark χ²₅ decomposition (detail)

Why exactly 5 degrees of freedom: the three diagonal strains are
correlated by incompressibility (∂₁u₁ + ∂₂u₂ + ∂₃u₃ = 0), contributing a
rank-2 quadratic form with weights (3/2, 3/2, 0)·G_L; the three
off-diagonals are mutually independent with variance (3/4)G_L each.
Collecting the nonzero weights: 3/2 + 3/2 = 3 (diagonal, 2 dof) and
3/4 + 3/4 + 3/4 = 9/4 (off-diagonal, 3 dof) — but the norm convention
`|S|² = 2S:S` doubles the diagonal contribution: `2·(3/2) = 3` per unit
G_L and `4·(3/4) = 3` for the off-diagonals — the weights become exactly
(3, 3)·G_L, i.e. `|S|² = 3G_L(χ²₂ + χ²₃) = 3G_L·χ²₅`. The traceless
structure is what collapses six correlated Gaussians into five
independent ones — the Gaussian benchmark is a statement about the
*incompressible* strain, which is why it is the right random-phase anchor
for a solenoidal Route A.
