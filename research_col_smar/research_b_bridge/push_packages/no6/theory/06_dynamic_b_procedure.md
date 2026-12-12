# 06 — The b-response of the dynamic Germano-Lilly procedure: the exact O(s) insertion theorem and the measured b-shift of the dynamic constant

> **Program:** b-bridge / Research No. 6 (the deliverable No. 4 §7.1
> called "the dynamic-procedure correction")
> **Status:** executed 2026-12-11; every number below is produced by
> `06_dynamic_b_procedure.py` and pinned in `p6f_dynamic_b_procedure.json`
> (`all_pass = true`; SHA-256 of the sources recorded).
> **Field:** the pinned P4 DNS ensemble (48³, ν = 0.0035, dt = 0.004,
> seed 424242, 24 snapshots × 10 steps) — the same trajectory as No. 4/5.
> **Machinery:** the repo's Germano-Lilly dynamic procedure
> (`p4_dns_les.py` convention) extended with the exact O(s) insertion
> coefficients of the No. 2 response calculus.

---

## 0. Executive verdict

No. 4 measured the O(1) b-shift of the *static* a-priori numerator at
Δ = 4 dx (`b·N⁽¹⁾/N_G(0) = 1.08–1.13`) and named the dynamic-procedure
correction the deliverable. No. 6 completes that program: it derives the
**exact O(s) response of the dynamic constant** as an insertion functional
of the unrotated field, verifies the theorem to machine precision on DNS
fields, and measures the b-shift of the dynamic constant on the ensemble.

1. **Theorem T-6B (dynamic-response insertion theorem).** The dynamic
   constant `C_dyn² = ⟨LM⟩/⟨MM⟩` (repo convention, test filter 2Δ,
   Gaussian) responds to the coherence rotation B_θ at
   ```
   C_dyn²(s) = C_dyn²(0) + s·dC + O(s²),
   dC = (A₁·D − A·D₁)/D²,     A = ⟨LM⟩,  D = ⟨MM⟩,
   A₁ = ⟨L⁽¹⁾M⟩ + ⟨L·M⁽¹⁾⟩,   D₁ = 2⟨M·M⁽¹⁾⟩,
   ```
   where `L⁽¹⁾, M⁽¹⁾` are the single-insertion functionals of the unified
   coherence generator `w = ω̂×u⊥` (exact kernel formulas in §2). **Every
   object the dynamic procedure consumes — L and M at both filter levels —
   is fed by the same single coherence insertion** that drives the Route-B
   sector of No. 2/3/4. Verified on all four swept DNS snapshots to
   **1.1·10⁻⁷ relative** (probe window) — machine precision, the same
   grade as the No. 2 calculus on synthetic fields.
2. **The coherence channel dominates the dynamic response window.** The
   measured b-shift of the dynamic constant, `dC·b ≈ −(0.96–1.11)·10⁻⁴`,
   exceeds the magnitude of the dynamic base `|C_dyn²(0)| ≈ (0.2–11)·10⁻⁶`
   by factors **8.4–136** across the swept snapshots: applying B_{θ_b} to a
   DNS snapshot moves the dynamic coefficient an order of magnitude more
   than its own base value. Whatever sign convention a dynamic-Smagorinsky
   evaluation adopts, at coarse test filters the phase-coherence term is
   not a correction — it is the leading response of the procedure to
   handedness.
3. **The dynamic procedure detects backscatter on this run — honestly.**
   The raw least-squares coefficient `C_dyn²(0) = −5.82·10⁻⁶ ± 5.1·10⁻⁶`
   (range −1.57·10⁻⁵ … +3.33·10⁻⁶) is negative on **21/24 snapshots**
   (fraction 0.875): the fixed Smagorinsky closure over-dissipates at this
   resolution, and the repo's unclamped convention reports it. No. 6 does
   not clamp, gate or hide the sign — the b-shift is measured on the raw
   coefficient (T-6D honesty convention of `p4_dns_les.py`).
4. **The dynamic response is essentially purely linear at θ_b.** The even
   (O(s²)) channel of the dynamic coefficient stays at ≤ **0.3 %** of the
   odd channel on all four swept snapshots (T-6C ≤ 1.0, measured 0.002–
   0.003) — the O(1)-dominance statement of §0.2 is a *linear-response*
   effect: the odd b-channel of the coherence generator acts on L and M
   directly, with negligible quadratic contamination.
5. **The static numerator at the test filter is insertion-exact too
   (T-6A).** The No. 2 machinery applied at the test filter 2Δ verifies
   `N_G^{2Δ}[s] = N_G^{2Δ}[0] + s·N⁽¹⁾^{2Δ} + O(s²)` to **6.9·10⁻⁹** —
   the response calculus transfers to the second filter level without any
   modification, which is what makes the T-6B kernel formulas trustworthy
   at both levels simultaneously.

---

## 1. The dynamic procedure and its kernel structure

The repo's Germano-Lilly convention (pinned in `p4_dns_les.py`, reused
unchanged):

```
L_ij = wide_{2Δ}(u_i u_j) − narrow_{Δ}(ū_i ū_j),          ū = G_Δ u
M_ij = 2·(2Δ)² · ( widehat_{2Δ}(|S̄| S̄_ij) − 4·|S_test| S_test,ij )
C_dyn² = ⟨LM⟩ / ⟨MM⟩  ≡  A / D,                            test filter 2Δ (Gaussian)
```

Two structural facts drive the derivation. First, **both L and M are
bilinear or trilinear kernels of the velocity field passed through
linear filters** — exactly the class of statistics the No. 2 insertion
calculus handles: under `u → u + s·w`, every such kernel responds at O(s)
with the single factor u replaced by the generator w (filter commutation
makes filtered and differentiated quantities reorder freely). Second, the
two filter levels *couple* through the generator: the grid-level objects
carry `w̄ = G_Δ w`, the test-level objects `w_test = G_{2Δ} w`, and the
theorem below is exact at both levels simultaneously because it is exact
at the unrotated-field level.

## 2. The insertion theorem (T-6B), kernel by kernel

### 2.1 The L-response

Under `u → u + s·w` the two Germano terms respond independently:

```
L_ij(s) = L_ij + s·L⁽¹⁾_ij + O(s²),
L⁽¹⁾_ij = wide_{2Δ}(u_i w_j + w_i u_j) − narrow_{Δ}(ū_i w̄_j + w̄_i ū_j).
```

Note the two terms carry *different* filters (2Δ wide, Δ narrow) — the
repo's wide-narrow Leonard variant; the insertion respects the kernel
exactly, term by term.

### 2.2 The M-response

`M_ij` contains `|S̄| S̄_ij` at the grid level and `|S_test| S_test,ij` at
the test level. The insertion of w into `|S|S_ij` is

```
d(|S|S_ij)[w] = ds·S_ij + |S|·S^w_ij,      ds = 2·(S:S^w)_F / |S|,
S^w = sym∇(w),    w̄ = G_Δ w,    w_test = G_{2Δ} w,
```

(the derivative of the Frobenius-convention norm `|S| = √(2 S:S)`; the √2
cancels between numerator and derivative, as in No. 2 §3.2). Hence

```
M⁽¹⁾_ij = 2·(2Δ)² · [ wide_{2Δ}(ds̄·S̄_ij + |S̄|·S^w̄_ij)
                      − 4·(ds_test·S_test,ij + |S_test|·S^wtest_ij) ].
```

### 2.3 The ratio theorem

With `A(s) = A + s·A₁ + O(s²)`, `D(s) = D + s·D₁ + O(s²)`,
`A₁ = ⟨L⁽¹⁾M⟩ + ⟨L·M⁽¹⁾⟩`, `D₁ = 2⟨M·M⁽¹⁾⟩`:

```
C_dyn²(s) = (A + s·A₁)/(D + s·D₁) = C_dyn²(0) + s·(A₁·D − A·D₁)/D² + O(s²).
```

The predicted linear coefficient `dC = (A₁D − AD₁)/D²` is a **closed
functional of the unrotated snapshot** — no fitting, no sweeping, no
tuning. The b-shift of the dynamic constant is thereby promoted from a
measured curve (No. 4's static numerator) to a *theorem with a formula*.

## 3. Numerical verification (pinned protocol)

Base dynamic procedure on all 24 stationary snapshots; response
verification on snapshots {0, 8, 16, 23}; sweep s ∈ {0, ±b, ±2b, ±3b} ∪
probes {±0.002, ±0.01, ±0.03} (raw rotation). Linear coefficients are
extracted twice: probe-window cubic fits (machine-precision window, the
No. 2/No. 4 methodology — **the gated one**) and odd-decomposition
[s, s³] fits over the ±b family (the physical window — reported).

### 3.1 Theorem checks

| check | result | gate |
|---|---|---|
| T-6A numerator linearity at 2Δ (probe) | max dev **6.9·10⁻⁹** | 5·10⁻³ |
| T-6B dynamic-response theorem (probe) | max dev **1.1·10⁻⁷** | 5·10⁻³ |
| T-6A b-family fit | 3.1·10⁻⁵ (s⁵-truncation floor) | diagnostic |
| T-6B b-family fit | 3.6·10⁻⁴ (same floor) | diagnostic |
| T-6C even/odd ratio at ±b | **0.002–0.003** | ≤ 1.0 |

Per-snapshot (probe-window ratios):

| snapshot | `c₁/N⁽¹⁾^{2Δ}` | `c₁_dyn/dC` | `C_dyn²(0)` | `dC·b` | `\|dC·b\|/\|C_dyn²(0)\|` |
|---|---|---|---|---|---|
| 0 | 1.00000001 | 1.00000011 | −1.134·10⁻⁵ | −9.56·10⁻⁵ | 8.4 |
| 8 | 1.00000001 | 1.00000011 | −9.53·10⁻⁶ | −1.006·10⁻⁴ | 10.6 |
| 16 | 1.00000001 | 1.00000009 | −2.07·10⁻⁶ | −1.066·10⁻⁴ | 51.4 |
| 23 | 1.00000001 | 1.00000003 | +8.12·10⁻⁷ | −1.108·10⁻⁴ | 136.4 |

The insertion coefficients themselves are O(1)-stable across snapshots:
`N⁽¹⁾^{2Δ} = +6.48…6.56·10⁻⁴`, `A₁ = −1.19…−1.22·10⁻³`,
`D₁ = +1.49…1.66·10⁻²` — the dynamic-response machinery has ensemble-level
regularity, not just snapshot-level fits.

### 3.2 The ensemble state of the dynamic procedure

| quantity | value |
|---|---|
| `C_dyn²(0)`, ensemble mean | **−5.82·10⁻⁶ ± 5.1·10⁻⁶** |
| range (24 snapshots) | −1.57·10⁻⁵ … +3.33·10⁻⁶ |
| negative fraction (backscatter detection) | **0.875** (21/24) |
| `dC·b` (swept snapshots) | −0.96 … −1.11·10⁻⁴ |
| even/odd ratio of the response at ±b | ≤ 0.003 |

**Reading.** On this 48³ run the dynamic procedure reports a raw
least-squares coefficient that is negative on 21/24 snapshots — the
unclamped convention of `p4_dns_les.py` ("negative values mean detected
backscatter; the fixed closure over-dissipates") operating as designed.
Against this small and sign-unstable base, the coherence shift at θ_b is
an order of magnitude larger and **sign-stable across all four swept
snapshots** (all negative). Two consequences:

* the b-channel of the dynamic procedure is the *dominant* s-response at
  the physical angle — any dynamic evaluation that samples handedness
  (or any ensemble built from rotated fields) is dominated by the
  coherence term at coarse test filters;
* the sign stability of `dC` (negative, −5 % spread across snapshots)
  contrasts with the sign instability of `C_dyn²(0)` itself (87.5 %
  negative but with sign changes): the coherence channel is
  ensemble-regular where the classical dynamic procedure is not — on
  this resolution-limited run.

## 4. Consequences for the b-bridge program

1. **The deliverable of No. 4 §7.1 is delivered in closed form.**
   `ΔC_dyn² = b·(A₁D − AD₁)/D²` with `A₁, D₁` explicit insertion
   functionals — the dynamic-procedure b-correction is now a formula, not
   a phenomenological coefficient, and it is verified to 1.1·10⁻⁷ on real
   turbulence.
2. **The unified functional now covers the full LES stack.** Static
   numerator (No. 2/3/4), triad carrier (No. 2), κ_S moments (No. 2),
   spectrum (No. 2 §3.4), filter-width scaling (No. 5) and the dynamic
   procedure (No. 6) — every Route-B object in the Smagorinsky stack is
   driven by the single insertion `u → u + s·(ω̂×u⊥)`. The b-mechanism
   enters turbulence modeling at exactly one point and propagates
   everywhere through one functional family.
3. **The backscatter finding sharpens the interpretation.** The dynamic
   procedure's negative base means the *fixed* closure over-dissipates at
   this grid — the missing physics is precisely the coherent/stochastic
   balance that the b-channel addresses. The O(10) dominance of the
   b-shift over the base makes the coherence channel the natural
   candidate for the missing closure term at coarse test filters —
   quantified, signed, and insertion-exact.
4. **Falsifiability.** T-6B pins three field-independent structures any
   replacement theory must reproduce: the ratio form
   `(A₁D − AD₁)/D²`, the two-level filter coupling (grid `G_Δ`, test
   `G_{2Δ}` through one generator), and the even-channel subdominance
   ≤ 0.3 % at θ_b.

## 5. Reproduction

```
cd research_b_bridge/code
python3 06_dynamic_b_procedure.py        # ~5-6 min, numpy-only, deterministic
```

reproduces the P4 trajectory, measures the base dynamic procedure on the
24-snapshot ensemble, verifies T-6A/T-6B/T-6C on the four swept snapshots
and writes `p6f_dynamic_b_procedure.json` (base rows with insertion
coefficients, sweep blocks, probe and b-family fits, gates, `all_pass`,
source hashes). Reference output of the 2026-12-11 run:

```
[P6-F] snap  0: T6A probe 1.00000001 (bfam 1.000031)  T6B probe 1.00000011 (bfam 1.000359)  C2_dyn(0)=-1.1340e-05  dC*b=-9.557e-05  even/odd(b)=0.003
[P6-F] ensemble C2_dyn = -5.8227e-06 +/- 5.1e-06 [-1.5705e-05, +3.3309e-06], backscatter fraction 0.875
[P6-F] T6A max dev 6.94e-09; T6B max dev 1.11e-07; T6C max even/odd ratio 0.003
[P6-F] ALL_PASS = True
```

Conventions: repo Germano-Lilly dynamic convention (wide-narrow Leonard,
Gaussian test filter 2Δ, unclamped raw coefficient), zero-Nyquist
derivatives, ε-regularized ω̂, raw rotation for the response sweep.
