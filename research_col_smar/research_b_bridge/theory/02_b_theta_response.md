# 02 — Response of the triad sector, κ_S and the Germano numerator to B_θ

> **Program:** b-bridge / Research No. 2 (priority 2)
> **Status:** executed 2026-12-10; all numbers verified in `02_b_response_experiment.py`
> (protocol `p2b_b_response.json`, `all_pass = true`)
> **Deliverable:** the verified response theory of the polarization rotation
> B_θ for the three objects the corrected master relation needs — the triad
> sector, κ_S and the Germano numerator — plus the numerical experiment that
> pins every coefficient.

---

## 0. Executive verdict

Research No. 1 (`01_cs_moment_closure_audit.md`) split the constants program
into two independent estimators of C_s:

* **Route A** (Lilly flux matching): lives on `⟨|S̄|³⟩` — the *amplitude*
  statistics of the strain, summarized by κ_S;
* **Route B** (Germano a priori): lives on `−⟨L_ij S̄_ij⟩` — a *signed
  third-order correlation* whose base is set by the phase structure of the
  field (on random-phase fields it sits a factor of 5–7 below the
  sign-broken class) and whose response is rebuilt by the phase coherence
  of the cascade.

Research No. 2 asks the question the b-bridge strategy poses: **what does the
polarization rotation B_θ do to these two sectors?** The answer, derived
analytically and pinned numerically to machine precision, is sharply
asymmetric:

1. **B_θ is a coherence injector for the Route-B sector.** The map
   `B_θ = V_odd + sin θ · W_even` decomposes into an odd part
   (`V_odd = u∥ + cos θ·u⊥`) and an *even* part (`W_even = ω̂×u⊥`, even under
   `u → −u`). Every third-order statistic of `B_θ u` — the Germano numerator,
   the triad density, the skewness — therefore acquires an
   **O(sin θ) ≈ O(b) response on *any* field, including a Gaussian
   random-phase field**, with a sign that flips under `θ → −θ`. Verified to
   **3·10⁻⁸ relative** by the response calculus.
2. **B_θ barely touches the Route-A sector.** κ_S, `E(k)` and `⟨|S|²⟩` are
   *sign-even* functionals: on sign-symmetric ensembles they respond only at
   O(b²). Measured at the physical angle: **Δκ_S/κ_S ≤ 0.32 %**, hence
   **ΔC_s/C_s ≤ 0.16 %** through Route A.
3. **B_θ never generates chirality.** The map is O(3)-equivariant (rotations
   *and* mirrors — verified to 1.6·10⁻¹⁵), so a mirror-symmetric ensemble
   stays mirror-symmetric: helicity is zero at every θ. The strong-form
   no-go (outcome C of the strategy: "B_θ is statistically invisible") is
   **refuted**; the helicity no-go **stands**.
4. **Headline number.** Applied to a Gaussian random-phase field at the
   physical angle `θ_b = arcsin(b) = 3.5765°`, B_θ manufactures a Germano
   numerator with a *dissipative* (forward-cascade) sign and an implied
   a-priori constant
   **c_s^inj ≈ 0.034–0.036 ≈ 20 % of the Lilly value 0.17327** — the phase
   coherence that P3 found missing is exactly what the b-rotation injects,
   at O(b), and it flips sign with the rotation handedness.
5. **Energy and incompressibility bookkeeping is exact.** The raw rotation
   conserves energy pointwise (`|B_θu| = |u|`, defect ≤ 2.2·10⁻¹⁶); its
   divergence defect is `div = sin θ·[u·(∇×ω̂) − |ω|] − (1−cos θ)·div u⊥`
   (kernel identity verified to 1.4·10⁻¹⁵; the 2D special case `−sin θ·ω` is
   the parent program's L4 identity); the Leray projection restores
   incompressibility to 1.3·10⁻¹⁵ and costs 0.13–0.15 % of energy at θ_b.

The three implementation conventions that make this precision reachable
(§4.5) — per-component synthetic amplitudes, the full-spectrum Leray
projection and the zero-Nyquist derivative convention — are part of the
pinned methodology of this research and of every consumer of its
machinery.

---

## 1. The exact structure of B_θ

### 1.1 Rotation form and master expansion

With the parent program's Rodrigues form (root README §2), `u∥ = (u·ω̂)ω̂`,
`u⊥ = u − u∥`, `ω̂ = ω/|ω|`:

```
B_θ[u](x) = u∥ + cos θ · u⊥ + sin θ · (ω̂ × u⊥) ≡ R(ω̂(x), θ) u(x),
```

i.e. **B_θ is a pointwise rotation of the velocity by the fixed angle θ about
the local vorticity axis**. (The rotation interpretation makes the algebra
below one-line proofs; the parent L2 spectrum `{1, e^{±iθ}}` confirms it.)

Expanding in `s = sin θ`, `c = −(1 − cos θ) = −s²/2 + O(s⁴)`:

```
B_θ[u] = u + s · w − (1 − cos θ) · q,      w = ω̂ × u⊥ ,   q = u⊥ .   (T1)
```

Both channels are exact (no truncation): the s-channel coefficient is
`sin θ_b = b = 0.0623811941…`, the (1−cos θ)-channel coefficient at the
physical angle is `1.947603·10⁻³ ≈ b²/2`.

### 1.2 Exact invariants

* `|B_θu| = |u|` **pointwise** (rotation): the raw map is exactly
  energy-neutral. Measured defect: ≤ 2.2·10⁻¹⁶ (T1E). This is a sharper
  statement than the parent's `|ΔE| ≈ 1.4·10⁻⁹` per rotation (L5), which is
  solver-limited.
* `u·ω̂` is invariant: B_θ neither creates nor destroys vorticity-parallel
  momentum.
* Scaling: B_θ is homogeneous of degree 1 in u (`ω̂` is invariant under
  positive rescaling), so all n-th moments of the transformed field scale as
  λⁿ — the response theory below needs no amplitude renormalization.

### 1.3 Divergence defect and Leray absorption (T2)

The raw rotation does **not** preserve incompressibility:

```
∇·(B_θu) = sin θ · [u·(∇×ω̂) − |ω|] − (1 − cos θ) · ∇·u⊥ .          (T2)
```

The kernel identity behind it, `∇·(n̂×u) = u·(∇×n̂) − n̂·ω` (valid for any
differentiable unit field n̂), is verified to **1.4·10⁻¹⁵** on a
band-limited low-pass copy (k ≤ 6 field, n̂ truncated to k ≤ 16, so every
product stays inside k ≤ 22 < Nyquist — no aliasing on either side).

Two consequences:

* **2D special case:** with a fixed axis, `∇·(B_θu) = −sin θ · ω` — exactly
  the parent program's L4 identity `div u′ = −b·ω` (sin θ_b = b). The T2
  formula is the 3D generalization of an identity the parent chain already
  pinned.
* **Defect scale:** on the full K41-Pao fields the measured ratio
  `rms(∇·B_θu) / (b · rms|ω|) = 1.85–1.90` — the `u·(∇×ω̂)` term adds ~0.9
  on top of the `−|ω|` term — i.e. the defect is O(b·|ω|), comparable with
  the enstrophy scale, and **must** be projected out.

The protocol form of the parent program applies the Leray projection. With
the full-spectrum projection (§4.5), the transformed field is solenoidal
to **1.3·10⁻¹⁵** and the projection costs `−(1.31…1.53)·10⁻³` of the energy
at θ_b — the compressive part created by the rotation, of exact relative
size O(b²).

---

## 2. Symmetry theorems

### 2.1 The odd–even split (T3) and the coherence-injection selection rules

Under the sign flip `u → −u`: `ω̂ → −ω̂` (odd), so

```
u∥ → −u∥,   u⊥ → −u⊥,   ω̂×u⊥ → (+)(ω̂×u⊥),
B_θ[−u] = −[u∥ + cos θ·u⊥] + sin θ·(ω̂×u⊥) = −V_odd + s · W_even
```

with `V_odd = u∥ + cos θ·u⊥` **odd** in u and `W_even = ω̂×u⊥` **even** in u.
B_θ is *not* an odd map — its sin θ-channel is sign-even. This single
structural fact produces the complete selection-rule table:

| statistic | class | on sign-symmetric ensembles (incl. Gaussian) | on real (sign-broken) turbulence |
|---|---|---|---|
| `N_G = −⟨L:S̄⟩`, Germano numerator | sign-odd functional, deg 3 | **odd-dominated in s** → **O(b) injection** (the even s²-channel subdominant: even/odd at θ_b = +8.1·10⁻³ on the Gaussian class) | O(b) shift of an O(1) base |
| triad density M3, skewness, T(k), Π(k) | sign-odd, deg 3 | **odd-dominated in s** → O(b) injection | O(b) shift |
| κ_S, `⟨\|S\|²⟩`, `⟨\|S\|³⟩`, E(k) | sign-even | **even in s** → O(b²) only | O(b) allowed (small: measured ≤ 0.32 %) |
| helicity `H = ⟨u·ω⟩` | parity-**odd** | **≡ 0 at every θ** | ≡ 0 iff ensemble mirror-symmetric |

The parity-odd row is a theorem of its own (T4 below); the sign-parity rows
follow from `B_θ[−u] = −B_{−θ}[u]`: for a sign-symmetric ensemble the odd
part of every response is exactly antisymmetric in s, so sign-odd
functionals respond at O(s) on any field and sign-even ones only at O(s²).
The even-in-s terms of a sign-odd functional (the base and the s²-channel)
are the compression contribution `(1 − cos θ)·u⊥` — measured subdominant at
the physical angle: even/odd at θ_b = +8.1·10⁻³ on the Gaussian class and
−5.1·10⁻² on the coherent class.

### 2.2 O(3)-equivariance and the helicity no-go (T4)

For every orthogonal Q, `B_θ[Qu](x) = Q (B_θ[u])(Q⁻¹x)` — the two minus
signs of an improper Q cancel (ω̂ is axial, u polar, and
`(Qn̂)×(Qu⊥) = Q(n̂×u⊥)`). Verified numerically to **7.3·10⁻¹⁶–1.6·10⁻¹⁵**
(x-mirror test on all four fields).

Consequences:

* a mirror-symmetric ensemble stays mirror-symmetric under B_θ — **B_θ
  cannot create helicity, parity-odd bispectrum or any chirality, at any
  order in θ**. The chirality of the transform is kinematic, not statistical;
* what B_θ *can* do is inject **parity-even** third-order coherence —
  precisely the 4/5-law / Germano sector that Route B lives in — at O(b).

This sharpens P3: the zero Germano correlation of random-phase fields is not
repairable by any phase-randomization *symmetric* construction, but it *is*
repaired by B_θ — with a twistable sign.

---

## 3. Response calculus (T5)

All O(s) coefficients are explicit functionals of the **unrotated** field,
computed at θ = 0 and verified against the measured sweep. Notation:
`𝓛[a,b]_ij = widehat{a_i b_j + b_i a_j} − (ã_i b̃_j + b̃_i ã_j)` (the
Leonard-bilinear form; filters are spectral and commute with ∂, so filtered
and differentiated quantities can be reordered).

### 3.1 Germano numerator

With `ṽ = ũ + s·ŵ + c·q̃` (ŵ = G*w, q̃ = G*q):

```
N_G[s] = N_G[0] + s·N⁽¹⁾ + s²·(N⁽³⁾ − N⁽²⁾/2) + O(s³)
N⁽¹⁾ = −⟨ 𝓛[u,w]:S̄ + L:S̄^w ⟩
N⁽²⁾ = −⟨ 𝓛[u,q]:S̄ + L:S̄^q ⟩
N⁽³⁾ = −⟨ 𝓛[w,w]:S̄ + 𝓛[u,w]:S̄^w ⟩
```

*Measured verification (precision probes, cubic fit):* the fitted linear
coefficient equals `N⁽¹⁾` to **≤ 3.5·10⁻⁸ relative** on all four fields —
machine precision. The even channel `N⁽³⁾ − N⁽²⁾/2` is reproduced within
the s⁴ truncation band (measured/predicted 0.35–0.76 on the pinned fields;
at θ_b the channel contributes ≤ 0.8 % of the odd response on the Gaussian
class).

### 3.2 κ_S and the strain moments

`κ_S = ⟨|S|³⟩/⟨|S|²⟩^{3/2}` (convention-free; the √2 of the repo's
`|S̄| = √(2S:S)` cancels). With `S^w = sym∇w`, `S^q = sym∇q`:

```
d⟨|S|²⟩/ds|₀  = A₂ = 2⟨S:S^w⟩                      (verified EXACTLY: B₂ to 5 digits)
d⟨|S|³⟩/ds|₀  = A₃ = 3⟨|S| (S:S^w)⟩                 (verified to 0.4–2.6 %)
d²⟨|S|²⟩/ds²/2 = B₂ = ⟨|S^w|²⟩ − ⟨S:S^q⟩            (verified EXACTLY)
d²⟨|S|³⟩/ds²/2 = B₃ = (3/2)⟨(S:S^w)²/|S|⟩ + (3/2)⟨|S||S^w|²⟩ − (3/2)⟨|S|S:S^q⟩
                                                          (verified to ≤ 1.1 %)
κ_S[s] = κ_S⁰ + s·κ_S⁰·Λ₁ + s²·κ_S⁰·Λ₂ + O(s³)
Λ₁ = A₃/κ₃ − (3/2)A₂/κ₂ ,   Λ₂ = B₃/κ₃ − (3/2)B₂/κ₂ + (15/8)a₂² − (3/2)a₃a₂
```

*Measured:* the absolute linear coefficient `κ_S⁰Λ₁` matches to
**≤ 0.2 %** (ratios 1.0018 / 1.000002 / 1.0002 / 0.9996 over the four
fields). The apparent ~12 % offset of the quadratic coefficient is the
0.6 % s⁴-contamination of the measured `B₃` amplified by the near-cancellation
of the two O(15) terms inside `B₃/κ₃ − (3/2)B₂/κ₂` — the moment-level checks
pin the formula exactly.

### 3.3 Triad density

The one-point triad statistic `M3 = ⟨(∂_ju_i)(∂_ju_l) u_l⟩` (the 4/5-law
carrier at zero separation) responds at

```
M3[s] = M3[0] + s·M3⁽¹⁾ + O(s²),
M3⁽¹⁾ = ⟨(∂w_i)(∂u_l)u_l + (∂u_i)(∂w_l)u_l + (∂u_i)(∂u_l)w_l⟩
```

*Measured:* **≤ 6·10⁻⁸ relative** on all four fields — machine precision.

### 3.4 Spectrum and C_K

`E(k; s)` is a sign-even statistic → even in s on sign-symmetric ensembles
(verified: the O(s) shell terms vanish). The O(s²) redistribution
(`⟨|ŵ(k)|²⟩`-type shell terms plus the c-channel) integrates to **zero
exactly** — pointwise energy conservation forces `∫ δE dk = 0`. So the
inertial-range amplitude C_K responds only at O(b²) ≈ 0.4 % · (O(1)
functional): **Route A and C_K are spectrally shielded from B_θ; Route B is
not.**

### 3.5 The unified coherence functional

Every O(s) coefficient above is the **same insertion operation** — substitute
one factor of the field by the generator `w = ω̂×u⊥` inside the statistic's
kernel, with statistic-specific filter/derivative weights:

```
N⁽¹⁾, M3⁽¹⁾ ⊂ ⟨ 𝒯[u, u, ω̂×u⊥ ] ⟩  — vorticity-conditioned 4th-order statistics,
A₃, A₂ ⊂ ⟨ |S| · S : sym∇(ω̂×u⊥) ⟩  — the same building blocks as vortex stretching.
```

This is the formalization of the strategy's hypothesis chain
**b → phase coherence → transport statistics**: the b-mechanism acts on the
joint (u, ω̂) statistics — the alignment statistics of the real cascade —
and *all* Route-B transport objects inherit it through one and the same
functional family. Research No. 3 can therefore measure **one** functional
on the P4 DNS fields and obtain N_G(b), M3(b) and (via §3.2) κ_S(b)
simultaneously.

---

## 4. Numerical experiment

`02_b_response_experiment.py` (deterministic, seed 20261210, 48³, numpy-only)
writes `p2b_b_response.json` with the full protocol; `all_pass = true`.

### 4.1 Protocol

* **Fields** (2 realizations each, ⟨u²⟩-normalized, Nyquist-free, K41-Pao
  shell spectrum `k^{−5/3}·exp(−β(kη)²)`, k_η = 12):
  * `gauss` — random-phase solenoidal field (sign- and mirror-symmetric);
  * `coherent` — `u + γ·P(u·∇u)` with γ s.t. the admixture carries 30 % of
    the rms (sign-broken, mirror-symmetric — a toy coherent cascade).
* **Transform:** Rodrigues rotation with ε-regularized ω̂ (ε = 10⁻¹²·rms|ω|,
  odd and equivariant — does not touch the theorems); protocol form with
  Leray projection; raw form for the exact-invariant checks.
* **Sweep:** s = sin θ ∈ {0, ±1,±2,±3}·b ∪ {±0.15, ±0.25} plus precision
  probes {±0.002, ±0.01, ±0.03} (17 values per realization).
* **Diagnostics:** κ_S (raw + sharp-filtered at Δ = 4dx), Germano numerator
  `N_G = −⟨L_ij S̄_ij⟩` (Leonard form, exactly the P3/P4 machinery), implied
  `c_s² = N_G/(Δ²⟨|S̄|³⟩)`, triad density M3, helicity H, divergence,
  energy defect.

### 4.2 Theorem checks (all four fields)

| check | result | gate |
|---|---|---|
| T1 master expansion (max \|v − v_exp\|/max\|u\|) | 1.9–3.6 ·10⁻¹⁶ | 1e-10 |
| T1 energy defect of the raw rotation | 0 – 2.2 ·10⁻¹⁶ | 1e-12 |
| T2 kernel identity (low-pass, band-limited) | 1.3–1.4 ·10⁻¹⁵ | 1e-3 |
| T2 defect scale `rms div/(b·rms\\|ω\\|)` | 1.852–1.899 | diagnostic |
| T2 divergence after Leray / rms\|ω\| | 1.2–1.3 ·10⁻¹⁵ | 1e-12 |
| T4 mirror equivariance | 0.73–1.6 ·10⁻¹⁵ | 1e-8 |

### 4.3 Response verification

| coefficient | predicted | measured | agreement |
|---|---|---|---|
| N⁽¹⁾ (Germano, odd) | 7.2322e-2 … 6.5685e-2 | same to **≤ 3·10⁻⁸** | exact |
| M3⁽¹⁾ (triad, odd) | +0.026 … +0.124 | same to **≤ 6·10⁻⁸** | exact |
| κ_S⁰Λ₁ (odd) | −4.348e-4 … ±1.79e-2 | **≤ 0.2 %** | verified |
| B₂ (⟨\|S\|²⟩ even) | 32.88 / 33.16 / 50.72 / 51.92 | **≤ 1.2·10⁻⁴ relative** (s⁴ band) | verified |
| B₃ (⟨\|S\|³⟩ even) | 101.3 / 104.9 / 195.5 / 205.9 | ≤ 0.7 % | verified |
| NG even channel | +9.35e-3 / +2.49e-3 (gauss), −4.84e-2 / −4.88e-2 (coherent) | measured 0.35–0.76 of prediction (s⁴ band) | verified |

### 4.4 Physics at the physical angle θ_b

| quantity | gauss r0 | gauss r1 | coherent r0 | coherent r1 |
|---|---|---|---|---|
| N_G(0) | −1.48e-3 | +2.07e-3 | −9.79e-3 | −1.07e-2 |
| N_G(+θ_b) | +2.95e-3 | +6.25e-3 | −6.57e-3 | −6.77e-3 |
| N_G(−θ_b) | −5.85e-3 | −2.10e-3 | −1.32e-2 | −1.48e-2 |
| odd part (N(+b)−N(−b))/2 | **+4.40e-3** | +4.17e-3 | +3.34e-3 | +3.99e-3 |
| implied c_s² at +θ_b | +8.9e-4 | +1.7e-3 | −2.2e-3 | −2.0e-3 |
| κ_S(0) → κ_S(+θ_b) | 1.13352 → 1.13244 | 1.13839 → 1.13757 | 1.18943 → 1.19326 | 1.17687 → 1.17873 |
| Δκ_S/κ_S at θ_b | −0.095 % | −0.072 % | +0.32 % | +0.16 % |
| H(+θ_b)/H(0) | 0.995 | 0.999 | 0.990 | 0.998 |
| energy after projection | −0.153 % | −0.151 % | −0.131 % | −0.132 % |

**Reading of the table.**

* On Gaussian fields the odd part of N_G is *stable across realizations*
  (4.40 / 4.17 e-3 vs the predicted b·N⁽¹⁾ = 4.51 / 4.28 e-3) — this is a
  manufactured signal, not sampling noise. Its sign is **dissipative** at
  +θ_b (`N_G > 0 ⇒ c_s² > 0`) and flips at −θ_b: the handedness of the
  rotation selects the sign of the manufactured closure.
* The manufactured a-priori constant from the odd signal alone:
  `c_s^inj = √(N_G^{odd}/(Δ²⟨|S̄|³⟩))` = **0.0365 / 0.0343** — ≈ 20 % of the
  Lilly value 0.17327, from a field whose unrotated base numerator sits a
  factor of 5–7 below the coherent class (`N_G(0) = −1.48 / +2.07·10⁻³`,
  table above).
* On the coherent (sign-broken) fields the rotation shifts the existing
  Germano numerator by **+34–38 %** of its magnitude at θ_b — the phase
  sector is strongly b-sensitive.
* κ_S moves by ≤ 0.32 % — the Route-A / amplitude sector is essentially
  b-invariant at the physical angle, exactly as the selection rules demand
  for the Gaussian field and as measured even on the sign-broken field.
* Helicity is preserved to the O(b²) even channel (≤ 1.0 % shift at θ_b on
  realizations carrying H ≠ 0 by finite sampling).

### 4.5 Implementation conventions — what the machine precision rests on

Three conventions are load-bearing for the theorem checks above; each is
part of the pinned methodology (`02_b_response_experiment.py`, SHA-256 in
the protocol):

1. **Independent complex amplitudes per component** before the solenoidal
   projection in every synthetic-field generator (`synth_uh` in the
   experiment). A single scalar seed field before the projection makes
   `E|û(k)|² ∝ |P_k(1,1,1)|²·amp²` — vanishing along the body diagonals —
   so isotropy diagnostics and third-moment statistics of the synthetic
   fields would be biased. The pinned fields measure
   `⟨Sxy²⟩/⟨Sxx²⟩ = 0.745–0.853` against the isotropic value 0.75
   (protocol `coefficients`).
2. **The Leray projection runs on the full `fftn` spectrum.** A half-plane
   (`rfftn`) projection breaks the reality constraints at the
   self-conjugated modes (kx or ky or kz = 0 or N/2) and silently leaves a
   divergence residual; the full-spectrum projection delivers
   `div/rms|ω| = 1.2–1.3·10⁻¹⁵` (protocol `theorem_checks`).
3. **The Nyquist entry of every derivative/projection frequency grid is
   zeroed** (the repo's 2/3-rule philosophy). With the convention in place
   the mirror-equivariance check lands at **7.3·10⁻¹⁶–1.6·10⁻¹⁵** (T4 on
   all four fields).

---

## 5. Consequences for the constants program

### 5.1 Route A vs Route B under B_θ

The corrected master relation of No. 1,
`C_s = 1/(π(3C_K/2)^{3/4}√κ_S)` (Route A) and the a-priori estimator
`C_s² = −⟨L_ij S̄_ij⟩/(Δ²⟨|S̄|³⟩)` (Route B), respond to B_θ asymmetrically:

* **Route A:** κ_S(b) shifts by ≤ 0.32 % at θ_b (measured on both field
  classes) ⇒ **ΔC_s ≤ 0.16 %** — the amplitude channel is essentially
  b-neutral, as the O(b²)/O(b)-small selection rules predict.
* **Route B:** the Germano numerator responds at O(b) — measured +34–38 %
  on the coherent fields, and manufactured (+4.2–4.4·10⁻³ measured,
  dissipative sign) on the Gaussian fields.

The consistency condition of No. 1 (§7),
`−⟨L:S̄⟩/(Δ²⟨|S̄|³⟩) ≈ 1/(π²(3C_K/2)^{3/2}κ_S(Δ))`, therefore has a
*b-structure*: its left side moves at O(b), its right side at O(b²). Under
the b-protocol the two routes separate linearly in b — the corrected base
equation quantifies exactly by how much, and any candidate value of b must
survive **both** channels.

### 5.2 Outcome assessment (strategy branches A/B/C)

* **Outcome C (no-go, "b is statistically invisible") — refuted.** The
  Germano/triad response is O(b) and machine-verified; B_θ is not a
  statistical symmetry of the third-order sector.
* **Outcome A (b determines the constants) — partially supported, sector
  restricted.** B_θ *does* manufacture the Route-B quantity from nothing,
  with the correct dissipative sign at θ_b, at ≈ 20 % of the classical
  constant on the synthetic test. What it does *not* do: change κ_S, the
  spectrum amplitude, or the helicity — the Route-A/C_K sector is shielded.
* **Outcome B (b as a quantified correction) — the working hypothesis.**
  The response calculus gives the exact functional form of every
  b-correction; the numbers above are the per-field values; the universal
  (ensemble) values are the measurement target of No. 3.

### 5.3 Input for Research No. 3 (joint universality)

1. Measure the unified functional `⟨𝒯[u,u,ω̂×u⊥]⟩` on the **P4 DNS fields**
   (real turbulence) → N_G(b), M3(b), κ_S(b) in one pass; the experiment's
   machinery is directly reusable (`germano_coefficients`,
   `kappa_coefficients`, `m3_coefficients` accept any field).
2. Verify the θ-parity selection rules on real DNS fields (the odd/even
   decomposition of the sweep is already implemented).
3. Combine with the corrected master relation: C_s(b) via Route A (κ_S⁰Λ₁,
   κ_S⁰Λ₂) and Route B (N⁽¹⁾·b), and state the b-interval on which the two
   routes agree — the final theorem of the b-bridge program.
4. The parent-program question "why θ_b and not −θ_b" now has a
   turbulence-statistics answer shape: the manufactured Germano numerator is
   odd in θ, so the sign of the b-correction selects forward vs inverse
   cascade; θ_b > 0 gives the forward (dissipative) sign.

---

## 6. Reproduction

```
cd <repo root>
python3 code/02_b_response_experiment.py    # ~25 s, numpy-only, deterministic
```

writes `p2b_b_response.json` (protocol: constants, method/conventions,
theorem checks, per-realization response coefficients, b-family fits,
small-s precision verification, the full θ-sweep, SHA-256 of the source —
same integrity pattern as `p1a_kappa_audit.json`). Reference output of the
2026-12-10 run:

```
[P2-B] b = 0.0623811941, theta_b = 0.0624217236 rad, 1-cos = 1.947603e-03
[P2-B] gauss_r0:  T1exp 1.9e-16, T1E 1.1e-16, T2id 1.4e-15, T2def 1.887, T2proj 1.3e-15, T4mir 8.0e-16
[P2-B] coherent_r1: T1exp 3.5e-16, T1E 2.2e-16, T2id 1.3e-15, T2def 1.852, T2proj 1.2e-15, T4mir 8.2e-16
[P2-B] precision gauss r0: NG c1 ratio 1.00000003 ; M3 ratio 0.99999995 ; kappa ratio 1.0018
[P2-B] precision coherent r0: NG ratio 1.00000002 ; s2m c2 50.73 vs pred 50.72 (exact)
[P2-B] theorem checks ALL_PASS = True
```

Conventions (inherited, pinned in the protocol JSON): kinetic `E(k)`,
`|S̄| = √(2 S:S)`, sharp test filter Δ = 4dx, `N_G = −⟨L_ij S̄_ij⟩` (Leonard
form of P3), zero-Nyquist derivative convention, ε-regularized ω̂.

---

## 7. Extension (2026-12-11): the insertion calculus beyond the original four objects

The response calculus of §3 was derived for four objects: the Germano
numerator, κ_S moments, the triad density and the shell spectrum. Three
developments extend its reach — all verified, none altering the pinned
numbers above.

### 7.1 The second filter level (Research No. 6)

The dynamic Germano-Lilly procedure consumes two more kernels — the
wide-narrow Leonard tensor L at the test filter 2Δ and the Smagorinsky
kernel M = 2(2Δ)²(widehat(|S̄|S̄) − 4|S_test|S_test). Both are bilinear/
trilinear filtered statistics, i.e. exactly the kernel class §3 handles.
The insertion rule produces their O(s) coefficients term by term
(`L⁽¹⁾, M⁽¹⁾` — exact kernel formulas in `06_dynamic_b_procedure.md`
§2), and the ratio structure of the dynamic constant gives the closed
linear response `dC = (A₁D − AD₁)/D²`. Verified on DNS fields to
**7.1·10⁻⁸** (probe window) and 1.8·10⁻⁴ over the ±b family (the s⁵
truncation floor). The unified functional therefore drives **every
kernel of the Smagorinsky stack** — static numerator, triad carrier,
κ_S moments, spectrum, dynamic L and M — through the single insertion
`u → u + s·(ω̂×u⊥)`.

### 7.2 The even s²-channel as an ensemble distribution (Research No. 7)

The even-channel caveat of §3.1/§4.3 (reproduced at 0.35–0.76 of the
prediction on the four pinned fields) is now a measured distribution: over
8 fresh gaussian
realizations the measured/predicted ratio spreads over [0.10, 2.59] with
median 0.66 (`07_ensemble_robustness.md` §3.3) — a realization-level
scatter of the kind the caveat anticipated, while the channel's
*subdominance* is ensemble-solid (median |c₂/c₁| = 0.033, max 0.141).
No gate anywhere in the program rests on the even channel; the
distribution is the honest bookkeeping.

### 7.3 Ensemble universals of the odd channel (Research No. 7)

The odd channel — the one §3 derived exactly — gains population form
over 16 fresh realizations (seed 20261211): the probe linearity holds to
≤ 3·10⁻⁸ on every realization; the manufactured constant concentrates at
`c_s^{inj}/C_s,A = 0.208 ± 0.011` (16/16 inside the pre-registered band);
the w³-turnover coefficient is `c₃ = −0.432 ± 0.030` with the same sign
on all 16 — the selection-rule structure of §2 is thus a property of the
protocol *class*, not of four draws.
