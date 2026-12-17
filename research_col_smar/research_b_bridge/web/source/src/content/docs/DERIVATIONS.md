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


## D6. The two-stage (nested-ANOVA) interval **(Research No. 10)**

**Claim.** For a balanced design of `k` forcing streams × `n`
snapshots, the variance of the pooled mean is
`σ²_between/n + σ²_within/(kn)`, and the interval
`m̄ ± t(0.975, k−1)·SE` covers at least 95 % of the time. The
hierarchical (cluster) bootstrap does **not** reproduce that variance at
small `k`.

**Step 1 — the exact identity.** With `m_i` the mean of stream `i`:

```
SS_total   = Σ_i Σ_j (x_ij − m̄)²
SS_between = n · Σ_i (m_i − m̄)²
SS_within  = Σ_i Σ_j (x_ij − m_i)²
SS_total   = SS_between + SS_within          (exactly; gate E1: 1.7·10⁻¹⁴)
```

**Step 2 — the variance components.** The between-stream component is
estimated on `k − 1` degrees of freedom and the within-stream component
on `k(n − 1)`:

```
σ²_between = SS_between/(k − 1),   σ²_within = SS_within/(k(n − 1))
```

**Step 3 — the variance of the pooled mean.** Under the random-effects
reading (the streams are draws from a superpopulation of forcing
realizations), `Var(m_i) = σ²_between + σ²_within/n` and
`Cov(m_i, m_j) = σ²_between` for `i ≠ j`. Hence

```
Var(m̄) = (1/k²)·[ Σ_i Var(m_i) + Σ_{i≠j} Cov(m_i,m_j) ]
        = (1/k²)·[ k(σ²_b + σ²_w/n) + k(k−1)σ²_b ]
        = σ²_b/n + σ²_w/(kn).
```

**Step 4 — the interval.** The between component is estimated on `k − 1`
degrees of freedom, so the Student-`t` quantile with `k − 1` df
(`t(0.975,3) = 3.182446305284263`, checked in closed form against a
pinned constant, gate E1c) gives the conservative 95 % interval. For the
committed four-stream ensemble:

```
N_G(0):  m̄ = +1.84066·10⁻⁴,  SE = 1.1436·10⁻⁴  →  CI [−1.799·10⁻⁴, +5.480·10⁻⁴]
```

**Step 5 — why the cluster bootstrap fails at k = 4.** The cluster
bootstrap draws `k` clusters with replacement; the variance of that
mean-of-means is

```
Var*(m̄) = (k−1)σ²_b/k² + σ²_w/(kn)      vs   Var(m̄) = σ²_b/n + σ²_w/(kn)
```

i.e. the between-cluster component enters with the factor
`(k−1)/k² = 3/16` instead of `1/k = 1/4` — a factor 4/3 too small.
Measured over the six audited quantities of the original registration:
the bootstrap standard error was **0.430×** the recorded two-stage one
(gate E1b as originally registered). D6R below revises this reading: the recorded SE
was wrongly scaled, and under the correct estimator the bootstrap is
correct in leading order. The two-stage interval stays the recommended
one.

### D6R — revision (Research No. 22, 2026-12-14; the atlas audit)

**Registered, not silently repaired.** Research No. 22
(`code/22_inferential_reaudit.py`, protocol `p22x`) identified the
recorded interval conventions **bitwise** and found that the derivation
above contains a niche between its steps: with the step-2 definitions
(`σ²_between = SS_between/(k−1)`, which already carries the factor `n`),
the object computed in Step 3's last line, `σ²_between/n +
σ²_within/(kn)`, is exactly `Var(m_i)` — the variance of **one** stream
mean — not `Var(m̄)`. The correct grand-mean variance under the same
definitions is

```
Var(m̄) = (σ²_between/n + σ²_within/n) / k
```

i.e. the recorded №10 SE is √k too large (measured factor 1.99960 at
k = 4, bitwise), and the recorded №12/№14 SEs carry a further
√(24/16) = 1.224745 because the code divided by the number of audited
quantities (16) instead of the number of snapshots (24).

The consequences, all recorded in `p22x` with gates I1–I6 green:

* on the k = 4 pool (m̄ = +1.84066·10⁻⁴) the corrected SE was
  5.71922·10⁻⁵ and the corrected interval [+2.054·10⁻⁶; +3.661·10⁻⁴]
  excluded zero (t = 3.2184 > 3.1824); on the committed protocols the
  re-audit identifies the recorded SE bitwise and the corrected k = 4
closure is t = 27.9 (p22x stages[0]) — the closure happens under the
  correct estimator in both generations;
* the cluster bootstrap is **correct** in leading order: its variance
  matches `(k−1)/k² · s²_mean + σ²_within/(kn)` within 2 % at k = 4, 10,
  16, carrying only the standard finite-cluster factor √((k−1)/k) —
  the "0.430× anti-conservative" reading compared the bootstrap with a
  wrongly scaled SE;
* every pinned closure survives and strengthens (the errors were
  conservative); the №15 sampling plan used the correct formula and
  needs no revision.

The pinned protocols are not edited; chapters 9–10 of the monograph are
re-written by the atlas part VII (chapter 23) on top of this note.

---

## D7. The b-response along the filter-width axis **(Research No. 11)**

**Claim.** The coherence channel is a property of the *field*, not of the
test filter: at every resolved filter width the odd insertion
`b·N⁽¹⁾(Δ)` is of the order of the dynamical base `N_G(Δ)` — and it
*decays* with the filter width rather than growing with it.

**Step 1 — the two functionals at a given Δ.** For a test filter `Δ`
(sharp or Gaussian), with `ū = G_Δ u` and `S̄ = strain(ū)`:

```
N_G(Δ)    = −⟨L_ij(Δ) S̄_ij⟩,          L_ij(Δ) = G_Δ*(u_i u_j) − ū_i ū_j
N⁽¹⁾(Δ)  = d N_G(Δ)/ds |_{s=0},  the ODD insertion of the generator
                                     w = ω̂ × u⊥ into the L and S̄ kernels
r(Δ)      = b · N⁽¹⁾(Δ) / N_G(Δ)
```

**Step 2 — the odd part is measured symmetrically.** The even channel
cancels in `[N_G(+s) − N_G(−s)]/2`, so

```
odd(s) = s·N⁽¹⁾(Δ) + O(s³),      even(s) = (s²/2)·N⁽²⁾(Δ) + O(s⁴)
```

which is the convention of No. 4 (the `NG_odd_b` / `ng_odd_ratio`
diagnostics) and the reason the odd channel is measurable at all.

**Step 3 — the measured curve.** On the pinned 48³ trajectory
(24 snapshots, eight test-filter configurations):

```
Δ/dx :      1        2        3        4        6
sharp  r : 24.09*    1.93     1.87     1.10     0.33
gauss  r :    —      0.88       —      0.94     0.91
```

(*` the `Δ = dx` entry is the Leonard structural zero: the base
`N_G = +5.3·10⁻⁹` and the odd coefficient vanish together, so the ratio
is a ratio of two zeros and is reported, never gated.)

**Step 4 — the reading.** The channel is O(1) over the resolved range
(`r ≈ 1.9, 1.9, 1.1` for sharp 2/3/4 dx; `r ≈ 0.9` flat for the
Gaussian family) and decays to `r = 0.33` at 6 dx sharp — it does not
vanish, but it does not grow with the filter width either. The
filter-width axis therefore *reduces* the relative size of the coherence
channel instead of amplifying it, which is the opposite of what a naive
"the coarse filter is where the phase coherence lives" picture would
predict.


## D8. The viscosity ladder: the resolution trade-off **(Research No. 9)**

**Step 1 — the two identifiers.** The Kolmogorov length in grid units is

```
k_η = (ε/ν³)^{1/4},        k_max/k_η = (N/2)·(ν³/ε)^{1/4} = (N/2)/k_η
```

so the *resolution* of a run is a statement about `k_max/k_η`, and the
viscosity appears in it only through `ε` and `ν³`.

**Step 2 — the prediction.** Between two rungs,

```
(k_max/k_η)₂/(k_max/k_η)₁ = (ν₂/ν₁)^{3/4}·(ε₁/ε₂)^{1/4}
```

— a pure number, with no free parameter, computed from the two measured
quantities of each rung.

**Step 3 — the check.** On the ladder of №9, between ν = 0.0035 and
ν = 0.01:

| | value |
|---|---|
| ν₂/ν₁ | 2.857143 |
| ε₂/ε₁ | 0.452986 |
| **predicted** (k_max/k_η)₂/(k_max/k_η)₁ | **2.678723** |
| **measured** | **2.678707** |
| relative deviation | **5.9·10⁻⁶** |

The ladder is therefore internally consistent to six digits: the
resolution axis is not a free parameter, it is a *consequence* of the
measured dissipation and viscosity. (The same identity reproduces each
stored `k_η` from its `ε` and `ν` to ~10⁻⁴ relative.)

**Step 4 — the reading.** The ladder trades two things against each
other, and the trade-off is directed:

* raising ν moves `k_max/k_η` up by `ν^{3/4}` (the dissipation range
  enters the box — at ν = 0.005 it does, 1.24 → 1.73),
* and the price is paid in the Reynolds number: Re_λ falls 166.9 →
  61.7 over the ladder, because the viscosity that buys the resolution
  also damps the fluctuating velocity.

**Step 5 — the consequence that closes the axis.** Resolving the
dissipation range does *not* produce an inertial range: the free band
k ∈ [4, 9] steepens from −3.34 to −9.73 (always steeper than −5/3 =
−1.67), and the C_K fit of that band collapses from 3.19 to 0.11 while
its residual rms grows from 0.50 to 2.29. The band is dissipation at
every rung. At 48³ the Route-A side of the universality curve is
therefore not reachable by raising ν — only by enlarging the grid
(ROADMAP R1).

Conventions: those of №4 (kinetic E(k), `|S̄| = √(2 S:S)`), the fit
window k ∈ [4, 9] of `p4_dns_les.fit_kolmogorov_constant`, and the
same DNS engine (`p4_dns_les.py`, pinned byte-identical copy).

---

## D9. The operator decomposition and the linearity of even/odd **(Research No. 23; atlas chain A1)**

**Claim.** For any field functional F, the rotation operator
`B_θ[u] = u + s·w − (1 − cos θ)·u_⊥` with `w = ω̂ × u_⊥`, `s = sin θ`,
has exactly one source of even orders in s: the compression
`(1 − cos θ)·u_⊥ = (s²/2)·u_⊥ + O(s⁴)`. Consequently the channel ratio
of any third-order functional is **linear in s**:

```
even(s)/odd(s) = s · (N3 − N2/2)/N1
```

**Step 1.** cos θ = √(1 − s²) = 1 − s²/2 − s⁴/8 + …, so
`B_θ = Id + s·W − (s²/2)·P_⊥ + O(s⁴)`: all higher powers of the
generator W are odd in s; the only even contribution is the compression
projection P_⊥.

**Step 2.** N_G(s) is a signed third-order functional → odd in s up to
the compression admixture: `N_G(s) = N1·s + E·s² + N3·s³` with
`E = N3 − N2/2` — the quadratic term comes entirely from the
compression, hence the factor N2/2. Measured on the pinned DNS ensemble
(p4d, 24 snapshots): N1 = 8.346610·10⁻⁴, E = +5.655567·10⁻⁴;
even/odd at θ_b = +4.236646·10⁻² (`p23x`; the numbers above are the
committed-protocol values; the superseded p4d vintage printed
4.566·10⁻³/−3.75·10⁻⁵ and is not used anywhere).

**Falsifier.** even/odd measured at 2b not equal to twice the value at
b (5 %): kills the linearity law and with it the (1 − cos θ) form.

---

## D10. The turnover angle as the root of a quadratic **(Research No. 24; atlas chain A5)**

**Claim.** If `N_G(s) = c0 + c1·s + c2·s² + c3·s³` (the pinned No. 2
fits), the injected constant `C_s^B(s) ∝ √N_G(s)` turns over where
`N_G(s)` itself has its interior maximum — the positive root of

```
3·c3·s² + 2·c2·s + c1 = 0,
```

an analytic quantity. Stage A of №24 (`p24x`): roots 0.18667, 0.20482,
0.23436, 0.22334 over the four pinned synthetic realizations; mean
0.2123, spread 0.0477. Gates T1/T2 filed (the sweep grid is too coarse;
the amplitude, not the position, is class-dependent). Registered
prediction for the DNS class: s* = 0.19336 (from N1, E and
c3 = −0.432/46 = −9.391304·10⁻³).

---

## D11. The selection percentile in closed form **(Research No. 25; atlas chain B3)**

**Claim.** The admissible controls under the tolerance
`|c/c* − 1| ≤ |b/c* − 1|` form the segment
`[(2 − b/c*)·c*, b]`; its measure on [0, 3b] gives the exact percentile

```
percentile = measure{c ∈ [0, 3b] : |c − c*| ≤ |b − c*|} / (3b), saturated
at 2/3 whenever c* ≥ 2b; c* = 0.5145219 = 8.25·b ≥ 2b (p18r), so
percentile = 2/3 = 0.666667 exactly (p25x); Monte-Carlo 0.6715 ± 0.0066.
```

**The honest uncertainty.** At saturation the percentile is locally
constant in c*: 1σ(percentile) = 0 and the saturation margin is 163σ
(p25x). The estimator's sampling error (SE(r) = 0.454057, p15o) moves
the percentile only through the saturation edge r_hi, and the budget
chain B4 converts a target relative SE of r into a number of forward
streams, SE ∝ k^(−1/2). That is the printed result (`p25x`, gates
Y1–Y6, all pass).

---

## D12. The wave device: track invariance, pure-phase action, bilinear tilt law **(Research No. 26)**

The lemniscate track audit (`code/26_lemniscate_track.py`, protocol
`p26x`) realizes the operator on **guided waves** — the geometric
analogue of the coherence channel. The full derivation lives in
`theory/26_lemniscate_track.md`; here are the three laws.

**W1 — track invariance.** A guided wave on a tube around a curve γ
(carrier `C·cos φ·T` along the tangent, transverse polarization
`a·(cos φ·N + sin φ·B)`) has `u_⊥ ⊥ T` and `w = ω̂ × u_⊥ ⊥ T` for the
axis `ω̂ = T`; therefore `(B_θ[u]·T) = (u·T)` **identically in θ**. The
guided path is unchanged by the correction for every angle: the
correction walks the track exactly — under constant offset Δθ and under
jitter δθ(τ) alike (gates L1–L3 of `p26x`: envelope deviation at
integrator tolerance across 8 curves × jitter σ up to 0.20 rad × offset
up to 0.50 rad).

**W2 — pure-phase action.** For the circular polarization locked to the
carrier, `B_θ[u] = C·cos φ·T + a·p(φ + θ)` with `p(ψ) = cos ψ·N +
sin ψ·B`: the correction is **exactly a phase advance of the transverse
helix**. Norm, amplitude, speed and track are invariant; a
sign-sensitive third-order functional along the track sees the odd
channel, amplitude statistics see nothing at O(s) — the geometric image
of the Route-A shield (chain A3). Under jitter the helix phase
diffuses, ⟨(Δχ)²⟩ = n·σ²; the track does not move.

**W3 — the bilinear tilt law.** With a constant axis tilt ε in the
osculating plane (`ω̂ = cos ε·T + sin ε·N`), the T-component picks up
`s·a·sin(φ + χ₀)·sin ε` at first order, so the packet acquires a
cross-track velocity bilinear in (s, ε): the deviation vanishes at s = 0
**and** at ε = 0, and scales as sin θ·sin ε (gates L4–L5 of `p26x`:
measured exponents |dev| ∝ s^α·ε^β with α, β = 1 within the registered
tolerance; at θ_b the drift is ∝ b·ε·L_eff — the quantitative answer to
"does the correction leave the track under angle displacement": **no,
for angle jitter/offset alone; only through the axis-tilt channel, and
there bilinearly**).

