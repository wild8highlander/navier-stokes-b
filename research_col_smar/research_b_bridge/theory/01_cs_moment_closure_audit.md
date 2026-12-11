# 01 — Audit of the Smagorinsky moment closure: the hidden κ_S

> **Program:** b-bridge / Research No. 1 (priority 1)
> **Status:** executed 2026-12-10, all numbers verified in `01_audit_kappa.py`
> against the pinned data of `research_col_smar/results/`
> **Deliverable:** the corrected base equation of the constants program

---

## 0. Executive verdict

The P1–P5 chain of `research_col_smar` is **algebraically correct up to one
silent closure step**: the replacement

```
⟨|S̄|³⟩  →  ⟨|S̄|²⟩^(3/2)          (implicit κ_S = 1)
```

which is applied in **two places** and never stated as an assumption:

1. `code/python/sk_core.py`, `lilly_cs()` — the docstring calls the mean
   "(quasi-Gaussian mean)", but the closed form actually implements
   **κ_S = 1**, i.e. a *delta-distributed* strain amplitude. This is not the
   Gaussian value either: for a Gaussian incompressible field the exact
   value is **κ_S = 2^(3/2)·Γ(4)/(Γ(5/2)·5^(3/2)) = 1.14184…** (proved and
   verified below). The label "quasi-Gaussian" is therefore wrong *and*
   the closure itself is uncontrolled.
2. `code/python/p3_synthetic_apriori.py`, the implied-constant estimator
   `cs_implied = eps^(1/2)/(Delta * s2_meas**0.75)` — the second moment is
   used where the exact flux-matching requires `⟨|S̄|³⟩^(1/2)`. Because the
   analytic reference value in P1 uses the same κ_S = 1 closure, **the P3
   "verification" cancels κ_S by construction**: it tests the second-moment
   identity only and is blind to the third-moment step.

**The corrected base equation** (the deliverable of this audit):

```
C_s = 1 / ( π · (3·C_K/2)^(3/4) · √κ_S ),        κ_S ≡ ⟨|S̄|³⟩ / ⟨|S̄|²⟩^(3/2) ≥ 1
```

It reduces exactly to the repo's master relation at κ_S = 1 (deviation
5.96·10⁻⁶ from the `CS_LILLY = 0.17326` anchor, same as before), and it
promotes κ_S from a hidden constant to an **explicit, measurable physics
input** — the quantity the b-program must connect to the geometry.

Numbers at `C_K = 1.5`, sharp cutoff:

| closure for κ_S | κ_S | C_s |
|---|---|---|
| κ_S = 1 (repo, implicit) | 1.0000 | 0.17327 |
| Gaussian field, exact closed form | 1.1418 | 0.16215 |
| Gaussian field, measured on pinned `p5c_tensors_gauss.f64` | 1.1381 | 0.16241 |
| DNS Taylor–Green t = 6, measured on pinned `p5c_tensors_dns.f64` | 1.6058 | 0.13673 |

The spread 0.137…0.173 (≈ 21 %) is the entire size of the classical
"universal constant" — quantified for the first time inside this program.

---

## 1. What was audited

* `research_col_smar/code/python/sk_core.py` (analytical core, `lilly_cs`)
* `research_col_smar/code/python/p1_lilly.py` (derivation chain P1)
* `research_col_smar/code/python/p3_synthetic_apriori.py` (implied C_s)
* `research_col_smar/code/python/p4_dns_les.py` (`a_priori`, route B)
* README §3 (derivation-chain table), §12 (conventions, factor-2 trap),
  §15 (relation to the parent b-program)
* pinned tensor snapshots `results/p5c_tensors_dns.f64`,
  `results/p5c_tensors_gauss.f64` (48³, P5C layout `[Sxx,Syy,Szz,Sxy,Sxz,
  Syz,wx,wy,wz]`, produced by `strain_and_vorticity(u).transpose(1,2,3,0)`)

## 2. The audited chain, link by link

| link | statement | status |
|---|---|---|
| 1 | `E(k) = C_K ε^(2/3) k^(−5/3)` (kinetic convention, `∫E dk = ½⟨u²⟩`) | phenomenology, input |
| 2 | `⟨|S̄|²⟩ = ⟨∂_ju_i∂_ju_i⟩ = 2∫k²E dk` | **exact** (kinetic convention; the "variance-shell" convention would give a factor 2 — the README §12 factor-2 trap is real and correctly handled) |
| 3 | sharp cutoff: `2∫₀^{k_c}k²·C_K ε^(2/3) k^(−5/3) dk = (3/2)·C_K·ε^(2/3)·k_c^(4/3)` | **exact** (matches `strain_factor_sharp = 1.5·ck`) |
| 4 | `ε_sgs = (C_sΔ)²⟨|S̄|³⟩` from `τ_ij = −2ν_t S̄_ij`, `ν_t = (C_sΔ)²|S̄|`, `|S̄|²S̄_ij/…` | **exact** algebra (`|S̄|·S̄_ijS̄_ij = |S̄|³/2`; single factor 2 absorbed by `|S̄|² = 2S_ijS_ij`) |
| 5 | `⟨|S̄|³⟩ = ⟨|S̄|²⟩^(3/2)` | **hidden closure, κ_S = 1 — the only uncontrolled step** |
| 6 | `C_s = 1/(π(3C_K/2)^(3/4))` | follows from 3+4+5; numerically 0.17327 ✓ |

Every link except 5 is exact arithmetic and was re-verified here. Link 5
is exactly the moment-closure problem flagged in the b-bridge strategy.

## 3. The two error sites (exact locations)

**Site 1 — `sk_core.py`, lines 37–59 (`lilly_cs`).**
The docstring of the module (line 14) says `eps_sgs = (C_s Delta)^2
<|Sbar|^3> (quasi-Gaussian mean)`, and the sharp-filter branch returns
`1/(π(1.5·ck)^0.75)`. The only way to reach this closed form from the
exact link 4 is to set `⟨|S̄|³⟩ = ⟨|S̄|²⟩^(3/2)`, i.e. κ_S = 1. Two problems:
(a) the assumption is never stated in the protocol JSON
(`results/p1_lilly.json` records `sgs_dissipation` but not the closure);
(b) the name "quasi-Gaussian" is wrong — see §4.

**Site 2 — `p3_synthetic_apriori.py`, line 241.**
`cs_implied = np.sqrt(eps_field) / (delta * s2_meas**0.75)` measures the
second moment of the synthetic field and applies the same κ_S = 1 closure.
The comparison "0.16994 vs 0.17327" therefore validates link 2–3 (the
strain identity — genuinely measured) but **not** link 5: both sides carry
the identical closure, so any κ_S ≠ 1 cancels. The claimed 1.9 % agreement
is an agreement of *proxy formulas*, not a test of the third-moment step.

**P4 is already clean:** the a priori estimator
`C_s² = −⟨L_ij S̄_ij⟩/(Δ²⟨|S̄|³⟩)` (p4_dns_les.py, `a_priori`) uses the true
third moment in the denominator. No correction needed there — but see §8:
route A and route B measure *different* things, and only their consistency
condition is a physical statement.

## 4. The corrected master relation and the exact Gaussian benchmark

With the definition

```
κ_S ≡ ⟨|S̄|³⟩ / ⟨|S̄|²⟩^(3/2),
```

links 3–4 give `ε = (C_sΔ)² κ_S (3/2)^(3/2) C_K^(3/2) ε k_c²` and, with
`k_c = π/Δ`:

```
C_s = 1 / ( π · (3C_K/2)^(3/4) · √κ_S ).
```

* Lyapunov's inequality (`⟨X³⟩^(1/3) ≥ ⟨X²⟩^(1/2)` for `X = |S̄| ≥ 0`)
  gives **κ_S ≥ 1**, equality iff `|S̄|` is (ensemble-)constant — i.e. the
  repo value 0.17327 is the *upper bound* of the corrected family, attained
  only by a mean-field (deterministic-amplitude) strain.
* κ_S is the **strain-amplitude intermittency**: it measures how strongly
  the amplitude of the filtered deformation fluctuates relative to its rms.

**Theorem (Gaussian benchmark).** For a Gaussian, homogeneous, isotropic,
incompressible velocity field with `G_L ≡ ⟨(∂₁u₁)²⟩`:

```
Var(S_ii) = G_L,   Cov(S_11, S_22) = −G_L/2   (traceless diagonal triple),
Var(S_ij) = (3/4)·G_L  (i<j, mutually independent),
|S̄|² = 2(S₁₁²+S₂₂²+S₃₃²) + 4(S₁₂²+S₁₃²+S₂₃²)
     = 2·(3/2)G_L·χ²₂ + 4·(3/4)G_L·χ²₃
     = 3·G_L·χ²₅            (exactly 5 degrees of freedom).
```

Hence `|S̄|/√(3G_L) ~ χ₅` (χ-distribution with 5 dof) and

```
κ_S^G = ⟨χ₅³⟩/⟨χ₅²⟩^(3/2) = 2^(3/2)·Γ(4)/(Γ(5/2)·5^(3/2)) = 1.141839…
```

*Verification:* Monte-Carlo on the weighted-χ² decomposition gives
1.141818 (rel. err 1.9·10⁻⁵); direct measurement on the pinned Gaussian
tensor snapshot gives 1.1381 (0.33 % off the closed form — within the
shell-binning band the repo already documents for the strain identity).
Isotropy diagnostics on the same snapshot: `⟨Sxy²⟩/⟨Sxx²⟩ = 0.805`
(theory 0.75), `⟨|S|²⟩/(15G_L) = 1.049` (theory 1) — the estimator and the
file layout are validated at the repo's own accuracy level.

Note what the theorem rules out: κ_S = 1 is *not* the Gaussian value. A
Gaussian field already lowers the flux-matched constant from 0.17327 to
**0.16215**. The repo's implicit closure is stricter than even the
random-phase benchmark — it is a mean-field approximation, not a
"Gaussian" one.

## 5. Measurement on the pinned DNS snapshot

`p5c_tensors_dns.f64` (Taylor–Green run A, t = 6, 48³):

```
κ_S^DNS = 1.6058   →   C_s = 0.13673
```

Caveats, stated honestly:

* Taylor–Green at t = 6 is still coherent and anisotropic
  (`⟨Sxy²⟩/⟨Sxx²⟩ = 0.20` vs 0.75 for isotropy), so this value mixes
  intermittency with anisotropy. It demonstrates the machinery on real
  fields; it is not a universal number.
* The right object for the master relation is the **filtered** moment
  `κ_S(Δ, Re)` of the band-limited field below `k_c` — a *scaling
  function*, not a constant. The P3/P4 machinery can measure it directly
  per filter width (one added diagnostic line); that measurement is the
  natural follow-up experiment (see §9).
* At Re_λ ≈ 150 (P4 DNS) the intermittency correction is moderate; the
  1.61 of the coherent TG field is an upper-range demonstration.

## 6. Consequences for the pinned numbers

| item | was | becomes (κ_S-explicit) |
|---|---|---|
| P1 master relation at C_K = 1.5 | 0.17327 (κ_S = 1) | 0.16215 at the Gaussian benchmark; 0.17327 survives as the mean-field upper bound |
| P3 implied C_s, Δ/η = 25, sharp | 0.16994 ("−1.9 % from Lilly") | 0.15929 with the third moment handled exactly — a **−8.1 %** systematic offset that the proxy hid |
| P3 "convergence to Lilly as Δ/η → ∞" | supported by the proxy | conclusion unchanged in *form*, but the limit value shifts: the chain must state which κ_S is being assumed |
| P4 a priori C_s | already κ_S-consistent (true ⟨|S̄|³⟩ in the denominator) | additionally report `κ_S(Δ)` per filter width as a first-class diagnostic |
| factor-2 trap (README §12) | 0.29 vs 0.17 | unchanged — the conventions are correct as pinned |

The 6.7 % proxy bias at the Gaussian point
(`√κ_S = 1.0668`) is exactly the size of the unquantified systematic error
that the P3 protocol did not carry.

## 7. Route A vs route B — where the phase coherence enters

The audit sharpens the structure of the whole constants program into two
independent estimators of C_s:

* **Route A (flux matching, Lilly):** uses `⟨|S̄|³⟩` — the *absolute third
  moment* of the strain amplitude. Sensitive to the amplitude statistics
  (κ_S). Works even on Gaussian fields (κ_S^G = 1.1418). This is where the
  corrected master relation lives.
* **Route B (Germano a priori / dynamic):** uses `−⟨L_ij S̄_ij⟩` — a *signed
  third-order correlation*. This is the quantity that **vanishes identically
  on Gaussian fields** (repo result P3 — verified) and is rebuilt only by
  the phase coherence of the nonlinear cascade. The a priori constant of a
  random-phase field is exactly zero; the physical value lives in the
  numerator, i.e. in the phase structure.

**Consistency condition** (the bridge to Research No. 3): a dynamically
correct closure must satisfy

```
−⟨L_ij S̄_ij⟩ / (Δ²⟨|S̄|³⟩)  ≈  1 / (π²(3C_K/2)^(3/2)·κ_S(Δ))
```

The left side is carried by phase coherence (b-candidate), the right side
by amplitude intermittency (κ_S). These are two *different* statistical
fingerprints of the same cascade mechanism — which is precisely why a
single geometric input `b` must be tested against **both**: it must
reproduce the strain-amplitude intermittency κ_S(b) *and* the signed
Germano correlation. If it reproduces only one, the master relation will
expose the mismatch quantitatively — that is the diagnostic power of the
corrected base equation.

## 8. What this means for the b-program

1. **κ_S(b) is a well-posed target.** The corrected master relation needs
   one new function of the b-transformed dynamics. The b-rotation is
   energy-neutral and isometric, so it cannot change `⟨|S̄|²⟩` pointwise —
   but it *can* change the third moment and the phase structure, i.e.
   exactly the two objects κ_S and `⟨L_ij S̄_ij⟩`. This makes the audit
   result the cleanest possible entry point for Research No. 2 (triadic
   transfer under B_θ).
2. **The master relation is now falsifiable per mechanism.** Any claim
   "b determines C_s" must now deliver numbers for κ_S(b) and for the
   Germano numerator separately — the base equation quantifies their
   separate contributions (0.17327 → 0.162 → 0.137 across the measured
   closures).
3. **No-go branch is still open and cheap.** If B_θ leaves both route-A
   and route-B statistics invariant (a plausible outcome — the rotation is
   an isometry), the correct conclusion is *b does not enter the universal
   constants at leading statistical order*, which is itself a publishable
   structural result and stops the program honestly (outcome C of the
   strategy).

## 9. Patch proposal (minimal, non-breaking)

Additive changes to `code/python/sk_core.py` (full diff in
`code_patch/sk_core_kappa.py`):

```python
def lilly_cs(ck: float, filter_type: str = "sharp", kappa_s: float = 1.0) -> float:
    """... kappa_s: strain-amplitude intermittency
    kappa_S = <|Sbar|^3>/<|Sbar|^2>^(3/2) >= 1.
    kappa_s = 1 (mean-field closure) reproduces the historical Lilly value;
    kappa_s = kappa_s_gaussian() is the exact random-phase benchmark;
    real fields: measure with kappa_s_from_tensors()."""
    if filter_type == "sharp":
        return 1.0 / (math.pi * (1.5 * ck) ** 0.75 * math.sqrt(kappa_s))
    if filter_type == "gaussian":
        return (ck * GAMMA_23 * 12.0 ** (2.0 / 3.0)) ** -0.75 / math.sqrt(kappa_s)
    if filter_type == "box":
        return _strain_integral_box(ck) ** -0.75 / math.sqrt(kappa_s)
    raise ValueError(f"unknown filter_type: {filter_type}")

def kappa_s_gaussian() -> float:
    """Exact kappa_S of a Gaussian incompressible isotropic field:
    2^(3/2) Gamma(4) / (Gamma(5/2) 5^(3/2)) = 1.141839..."""
    return 2.0**1.5 * math.gamma(4.0) / (math.gamma(2.5) * 5.0**1.5)

def kappa_s_from_tensors(t: np.ndarray) -> float:
    """kappa_S from a strain tensor field (P5C layout (...,9))."""
    s2 = (2*(t[...,0]**2+t[...,1]**2+t[...,2]**2)
          + 4*(t[...,3]**2+t[...,4]**2+t[...,5]**2))
    return float(np.mean(np.sqrt(s2)**3) / np.mean(s2)**1.5)
```

And in `p3_synthetic_apriori.py`, next to the existing estimator:

```python
s3_meas = float(np.mean(snorm**3))                     # exact third moment
cs_implied_third = np.sqrt(eps_field) / (delta * s3_meas**0.5)
```

reporting `cs_implied` (proxy, legacy) and `cs_implied_third` (exact
flux-matching) side by side, so the κ_S bias becomes a measured output
instead of a hidden assumption. All defaults keep the legacy numbers
bit-compatible (kappa_s = 1 → identical JSON values), so the three-language
verification gates remain green until the κ_S tracking is switched on
deliberately.

## 10. Reproduction

```
cd <repo root>
python3 research_col_smar/analytical_derivation/01_audit_kappa.py
```

writes `research_col_smar/results/p1a_kappa_audit.json` (protocol with all
numbers above, conventions block, and the SHA-256 of its own source —
same integrity pattern as P1–P5). Reference outputs from the audit run of
2026-12-10:

```
[P1-A] kappa_S^G exact = 1.141839, MC = 1.141818 (rel err 1.9e-05)
[P1-A] measured: DNS(TG t6) = 1.6058, Gaussian = 1.1381
[P1-A] C_s: kappa=1 -> 0.17327, kappa^G -> 0.16215, kappa^DNS -> 0.13673
```

---

## 11. v2 extension (2026-12-11): the audit's designated follow-ups, executed

The audit designated two follow-up measurements (§5, §9): κ_S as a
*scaling function* of the filter width, and the third-moment-exact
reporting beside the legacy proxy. Both are now executed inside this
module:

* **κ_S(Δ) measured** (Research No. 5, `05_filter_scaling.md`): on the
  pinned DNS ensemble the filtered strain intermittency sits on a
  near-Gaussian plateau — κ_S(Δ) ∈ [1.1385, 1.1467] across
  Δ/dx ∈ [2, 6], both filter families, snapshot spread at the fourth
  decimal. The master-relation input is therefore an ensemble-stable
  number on this grid, and the intermittency that would lower C_s below
  the Gaussian benchmark demonstrably lives below the resolved cutoff —
  the No. 1 §5 caveat, now a measurement.
* **The corrected-constants table gains its DNS-ensemble row.** With
  κ_S^DNS-ensemble(4 dx sharp) = 1.1385: C_s = 0.16242 — bracketing the
  Gaussian-exact row (0.16215) from above, exactly the ordering the
  Lyapunov inequality demands (κ_S ≥ κ_S^G on near-Gaussian filtered
  fields is *not* guaranteed; the measurement says the two coincide to
  0.3 % at this filter).
* **The third-moment discipline propagated.** Every Route-B object in
  Research No. 2–7 uses the exact ⟨|S̄|³⟩ in its denominator; the
  proxy-bias systematic (√κ_S = 1.0668 at the Gaussian point) that the
  P3 protocol carried silently is now documented at every consumer.
* **The rerun path fixed (v2).** `code/01_audit_kappa.py` (this module's
  copy) locates the pinned tensor dumps `p5c_tensors_{dns,gauss}.f64` by
  an upward search from its own placement (see `locate_results_dir`),
  so the audit rerun works from `research_b_bridge/code/` — previously
  the hardcoded two-level-up resolution assumed the (nonexistent)
  `research_col_smar/analytical_derivation/` placement. The pinned
  protocol `data/p1a_kappa_audit.json` was regenerated from the fixed
  source; all reported numbers are unchanged (verified content-identical
  modulo the code hash).
