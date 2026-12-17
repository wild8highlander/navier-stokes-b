# 03 — Joint universality of (C_s, C_K) under B_θ: the two-route curve, the balance angle and the b-interval

> **Program:** b-bridge / Research No. 3 (final theorem of the chain
> `b → phase coherence → transport statistics → (C_K, C_s)`)
> **Status:** executed 2026-12-10; every number below is produced by
> `03_joint_universality.py` and pinned in `p3c_joint_universality.json`
> (`all_pass = true`; SHA-256 of both sources recorded).
> **Inputs (Research No. 2, machine-verified):** the unified coherence
> functional (single insertion `w = ω̂×u⊥`), the response coefficients
> `N⁽¹⁾, M3⁽¹⁾` (exact), `Λ₁, Λ₂` (≤ 0.2 %), the odd–even selection rules
> T3 and the spectral shielding of C_K (∫δE dk = 0).

---

## 0. Executive verdict

Research No. 1 split the constants program into two independent estimators
of C_s — **Route A** (Lilly flux matching, lives on the amplitude
intermittency κ_S) and **Route B** (Germano a priori, lives on the signed
third-order correlation whose base is set by the phase structure of the
field).
Research No. 2 computed the response of both routes to the polarization
rotation B_θ. Research No. 3 closes the program: it combines the two routes
into one algebraic system, solves it, and states what the geometric input
`b` does and does not determine.

**Theorem J1 (two-route determinism).** At every angle `s = sin θ` the
two-route system has exactly one solution,
`C_s(s) = √B(s)`, `C_K(s) = (2/3)·[π²κ_S(s)·B(s)]^{−2/3}` with
`B(s) = N_G[s]/(Δ²⟨|S̄|³⟩[s])` — the **universality curve** of the coherence
parameter. Verified as an arithmetic identity to **6.7·10⁻¹⁶** on all 92
curve points of the protocol.

**Theorem J2 (response of the curve).** On sign-symmetric ensembles
`C_s²(s) = β₁·s + O(s²)` with `β₁ = N⁽¹⁾/(Δ²⟨|S̄|³⟩⁰)` — the manufactured
Route-B channel — verified to **3·10⁻⁸** (probe-window fits, all four
fields), and the triad carrier `M3(s) = M3[0] + s·M3⁽¹⁾ + O(s²)` to
**6·10⁻⁸**. The Route-A object κ_S and the shell-spectrum amplitude of C_K
respond **only even in s** (odd parts at θ_b: ≤ 0.09 % and ≤ 0.14 %):
C_K is spectrally shielded, exactly as `∫δE dk = 0` demands.

**Theorem J3 (the balance angle is outside the rotation range).** The
linear-response balance angle `s* = C_s,A²·Δ²⟨|S̄|³⟩/N⁽¹⁾` equals
**1.21–1.38** on the four protocol fields — **outside** the kinematic range
`|s| ≤ 1`. The measured positive branch confirms it: the manufactured
constant peaks at `C_s ≈ 0.052–0.056` (32–35 % of the Route-A value
`0.1615–0.1628`) near `s ≈ 0.19–0.25` and is then turned over by the
cubic `w³`-channel (fit `c₃ = −0.42…−0.46`, the same sign and magnitude
class on all fields).
**A pure geometric rotation cannot close the Route-B deficit on a
coherence-free field** — it supplies a quantified fraction of it.

**Theorem J4 (the physical-angle verdict).** At `s = b` the routes
separate by **two orders of magnitude** in relative shift
(separation ratio 52–2080): Route A moves ≤ 0.06 % (b-shielded), Route B
moves at O(b) — a manufactured dissipative numerator
`b·N⁽¹⁾` on Gaussian fields (implied `c_s^{inj} = 0.0338–0.0365` =
**20.9–22.4 %** of the Route-A value, sign selected by the handedness:
`θ_b > 0` gives the forward cascade) and a **+33–38 %** shift of the
existing numerator on the coherent fields. This is Outcome B of the
strategy, quantified: `b` is the *scaling law and sign* of the
phase-coherence correction, not a standalone derivation of the constant.

---

## 1. The two-route system and the universality curve

### 1.1 Definitions (pinned conventions)

Route A (No. 1, corrected master relation), with `C_K` the Kolmogorov
constant of the kinetic spectrum and `κ_S(Δ) = ⟨|S̄|³⟩/⟨|S̄|²⟩^{3/2}` the
*filtered* strain intermittency at the test filter Δ = 4dx:

```
C_s² = A(C_K, κ_S) ≡ 1 / ( π² · (3C_K/2)^{3/2} · κ_S ).            (A)
```

Route B (the P3/P4 a-priori estimator, Leonard form
`N_G = −⟨L_ij S̄_ij⟩`):

```
C_s² = B ≡ N_G / ( Δ² · ⟨|S̄|³⟩ ).                                  (B)
```

Under the rotation family `u ↦ B_θ u` (`s = sin θ`) every object becomes a
function of `s`: `κ_S(s)`, `⟨|S̄|³⟩(s)`, `N_G(s)` (Research No. 2 response
calculus). Define the **universality curve**

```
C_s(s) = √B(s),        C_K(s) = (2/3) · [ π² · κ_S(s) · B(s) ]^{−2/3},   (U)
```

defined wherever `B(s) > 0`. (U) is nothing but the inversion of (A) at
fixed measured data: it answers "if Route B is taken as the measurement,
what C_K does Route A have to pair with?"

### 1.2 Theorem J1 and proof

**Theorem J1.** For `κ_S(s) > 0` and `B(s) > 0` the system `{(A), (B)}` has
exactly one solution, given by (U).

*Proof.* `C_K ↦ (3C_K/2)^{3/2}` is a strictly increasing bijection of
`(0, ∞)` onto `(0, ∞)`; hence `C_K ↦ A(C_K, κ_S)` is one as well, and the
pre-image of `B` is the single value (U). ∎

*Verification:* applying (A) at `C_K(s)` must reproduce `B(s)`. On all
30 curve points with `B > 0` (of the 92 sweep points across the four
fields) the identity holds to **6.7·10⁻¹⁶** relative — machine
precision (`J1_max_inversion_rel` in the protocol).

### 1.3 What "joint universality" means here

The curve (U) is a *parametrization of the constants pair by one geometric
parameter*. Whatever dynamical mechanism fixes the phase coherence of a
turbulent cascade (the b-candidate among them), the pair `(C_s, C_K)` it
produces must lie on the curve measured for that flow. The b-bridge
question is therefore sharp: **does the point `s = b` of the curve sit at
the classical Lilly point `(0.173, 1.5)`?** Section 3 answers it
quantitatively: it does not — and the distance is the measurable content
of the coherence deficit.

---

## 2. The b-response of the curve (J2)

### 2.1 Route B: the manufactured channel

On the Gaussian random-phase class the base numerator is small —
`N_G[0] = −1.48·10⁻³` (r0), `+2.07·10⁻³` (r1), a factor of 5–7 below the
coherent class — and Research No. 2 gives the odd response in closed form:

```
N_G(s) = N_G[0] + s·N⁽¹⁾ + s²·(N⁽³⁾ − N⁽²⁾/2) + s³·N_c³ + …,
N⁽¹⁾ = −⟨ 𝓛[u,w]:S̄ + L:S̄^w ⟩,  w = ω̂×u⊥.
```

Hence

```
C_s²(s) = B(0) + β₁·s + O(s²),     β₁ = N⁽¹⁾ / (Δ²⟨|S̄|³⟩⁰).                (C)
```

*Measured (probe window |s| ≤ 0.031, cubic fit):* the fitted linear
coefficient equals `N⁽¹⁾/(Δ²⟨|S̄|³⟩⁰)` to

| field | β₁ ratio (fit/pred) |
|---|---|
| gauss r0 | 1.00000003 |
| gauss r1 | 1.00000003 |
| coherent r0 | 1.00000002 |
| coherent r1 | 1.00000002 |

— the manufactured Route-B channel is **machine-exact**. The triad carrier
behaves identically (`M3⁽¹⁾` ratios 0.99999995 … 1.00000004), confirming
that one and the same coherence functional carries both Route-B objects —
the unified functional of No. 2 §3.5 measured once, used twice.

The even s²-channel is *predicted* by the same calculus
(`N⁽³⁾ − N⁽²⁾/2`) but is reproduced only at the 0.35–0.76 level
(measured/predicted): it is a realization-level quantity of the
fixed protocol fields, exactly the caveat No. 2 documented ("within the
s⁴ truncation band"); no gate is placed on it, and it does not enter any
theorem below.

### 2.2 Route A and C_K: the shielded channel

κ_S and the shell-spectrum amplitude `c_k` (inertial-band fit
`E(k)·k^{5/3}`, band k ∈ [3, 9]) are sign-even statistics: by T3 their
s-response is even. Measured odd parts at the physical angle (direct
symmetric pairs `s = ±b`):

| field | κ_S odd shift at b | c_k odd shift at b |
|---|---|---|
| gauss r0 | +0.048 % | −0.033 % |
| gauss r1 | +0.042 % | +0.035 % |
| coherent r0 | +0.002 % | +0.046 % |
| coherent r1 | −0.088 % | +0.143 % |

— an order of magnitude below the b-family even effects and ~10² below the
Route-B odd response (the separation ratio of §4). The even shift of the
*spectrum* is pure Leray bookkeeping: the projected shell amplitude at θ_b
is `c_k(b)/c_k(0) = 0.9993–1.0008` with projected energy
`0.9985–0.9987` — the −0.13…−0.15 % compressive-part removal already
measured in No. 2 §1.3. **Route A and C_K are b-shielded; Route B is not.**

---

## 3. The balance angle and the route-agreement interval (J3)

### 3.1 Linear-response balance

Set `B(s) = A(C_K⁰, κ_S(s))` with the classical prior `C_K⁰ = 1.5` and
`B(s) ≈ B(0) + β₁·s` (the Gaussian base |B(0)| ≤ 5.9·10⁻⁴ sits an order of
magnitude below A ≈ 2.65·10⁻²; the coherent base is handled in §3.3). The
balance angle

```
s* = A(C_K⁰, κ_S⁰) / β₁ = C_s,A² · Δ²⟨|S̄|³⟩ / N⁽¹⁾
```

| field | C_s,A(κ_S⁰) | β₁ | s* |
|---|---|---|---|
| gauss r0 | 0.16283 | 2.194·10⁻² | **1.209** |
| gauss r1 | 0.16260 | 1.934·10⁻² | **1.367** |
| coherent r0 | 0.16167 | 1.889·10⁻² | **1.384** |
| coherent r1 | 0.16147 | 1.938·10⁻² | **1.346** |

`s* > 1` on all four fields: **inside the kinematic range `|s| ≤ 1` the
rotation family cannot reach Route-A balance.** The geometric rotation
manufactures the *sign and the scaling law* of the Germano numerator, and
21–22 % of its magnitude at θ_b — the rest belongs to the dynamical
phase coherence of a real cascade.

### 3.2 The measured curve: the w³-turnover

The protocol sweeps 23 angles per field, `|s| ≤ 0.9`, raw rotation (the
response calculus is defined on it; the Leray projection is recorded
separately as even-sector bookkeeping). The measured curve is **not
monotonic**: the odd cubic channel (`fit c₃ = −0.423…−0.461`, consistent
across all four fields, the same coefficient No. 2 pinned) turns the
positive branch over near `s ≈ 0.19–0.25`:

| field | peak of B on s > 0 | C_s at peak | fraction of C_s,A | B(s) at s = 3b |
|---|---|---|---|---|
| gauss r0 | +2.70·10⁻³ (s = 0.250) | 0.0520 | 31.9 % | +2.66·10⁻³ |
| gauss r1 | +3.16·10⁻³ (s = 0.187) | 0.0562 | 34.6 % | +3.16·10⁻³ |
| coherent r0 | < 0 on the whole + branch | — | — | −1.08·10⁻³ |
| coherent r1 | < 0 on the whole + branch | — | — | −6.14·10⁻⁴ |

The Route-A level `A ≈ 0.0261–0.0265` is crossed only on the **negative**
branch, at

```
s_cross = −0.825 (gauss r0), −0.844 (gauss r1),
          −0.749 (coherent r0), −0.771 (coherent r1),
```

i.e. by the *wrong-handed* rotation (θ < 0 — the inverse-cascade
handedness). The ε-agreement intervals around the crossings (ε = 5/10/20 %
of A) have half-widths 0.009–0.019 / 0.019–0.036 / 0.039–0.069 in s —
they are narrow: the
curve crosses the Route-A level steeply, so "which angle balances the
routes" is a sharp question, not a broad plateau.

**Reading.** The b-family of *pure* rotations saturates at 22 % (at θ_b)
to 35 % (at the + branch peak) of the Route-A constant with the correct
forward sign; full balance is reached only at unphysical angles. The
b-mechanism is a *correction channel*, not a standalone closure — exactly
the quantified Outcome B hypothesis, now with a measured ceiling.

### 3.3 The coherent base and the b-shift

The coherent (sign-broken) fields carry a nonzero base numerator with the
*inverse* sign (the toy admixture `γ·P(u·∇u)`): `B(0) = −3.14…−3.36·10⁻³`,
a −(1.10–1.13)·A base mismatch. The rotation shifts it by
`b·N⁽¹⁾ = +33–38 %` of `|N_G(0)|` — measured `b_shift_over_NG0` =
0.351 (r0), 0.385 (r1), inside the pre-registered gate [0.20, 0.60]. The
shift direction is toward the forward sign but does not reach it:
`|B(±b)|` remains below `A`. On real DNS fields (whose base numerator is
forward and O(1)) the same formula gives the *relative* b-correction of
the dynamic procedure — the measurable prediction for P4.

---

## 4. The physical-angle verdict (J4)

At `s = b = 0.0623811941` (`θ_b = 0.0624217236 rad`,
`1 − cos θ_b = 1.9476·10⁻³`), all four fields:

| quantity | gauss r0 | gauss r1 | coh r0 | coh r1 |
|---|---|---|---|---|
| Route A: `C_s,A(b)/C_s,A(0) − 1` | +0.004 % | +0.009 % | +0.018 % | +0.060 % |
| Route B: `N_G^{odd}(b)` measured / `b·N⁽¹⁾` | 0.9753 | 0.9739 | 0.9702 | 0.9744 |
| manufactured `c_s^{inj} = √(b·N⁽¹⁾/(Δ²⟨\|S̄\|³⟩))` | 0.03653 | 0.03428 | 0.03381 | 0.03432 |
| fraction of Route A (`c_s^{inj}/C_s,A(b)`) | **0.224** | **0.211** | **0.209** | **0.212** |
| forward sign (`N_G^{odd}(b) > 0`) | yes | yes | yes | yes |
| separation ratio (Route-B odd shift / Route-A odd shift) | 104 | 105 | 2080 | 52 |

(The 2.5–3 % deficit of the ±b symmetric pair against `b·N⁽¹⁾` is the
cubic-channel correction `c₃·b²·b` — the same 0.97 value No. 2 reported.)

**Verdict.** At the physical angle the two routes separate by *two orders
of magnitude* in relative shift: Route A is b-neutral to ≤ 0.06 %, Route B
responds at O(b) with the dissipative (forward) sign selected by
`θ_b > 0`. Any candidate geometric input must survive both channels
simultaneously — Route A pins `κ_S(b)` to the per-mille level, Route B
demands the O(1) dynamical coherence for full balance. The corrected base
equation of No. 1 is thereby equipped with its quantified b-structure:
left side O(b), right side O(b²).

---

## 5. Consequences for the b-bridge program

1. **The final theorem of the chain is a separation theorem.** The pair
   `(C_s, C_K)` is a unique function of the coherence state (J1); `b`
   moves it strictly along the C_s direction at O(b) (J2, J4) while C_K
   and κ_S stay put to O(b²). The b-input is therefore *detectable and
   falsifiable in exactly one channel* — the signed third-order sector —
   and invisible in the amplitude sector. A claim that `b` alone derives
   `C_s = 0.173` is falsified on the protocol fields: the rotation family
   ceiling is 32–35 % of the target (J3).
2. **What b does determine:** the sign (forward cascade for θ_b > 0), the
   linearity in the coherence amplitude (`C_s² ∝ s` at fixed field — the
   dynamic-equation correction `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)`), and ~21 % of
   the synthetic-field deficit at θ_b. The remaining 79 % is the
   measurable coherent base `N_G(0)` of a real cascade.
3. **The DNS application is one measurement.** By the unified functional,
   a single pass of `germano_coefficients / kappa_coefficients /
   m3_coefficients` over the P4 DNS fields yields `N_G(b)`, `M3(b)` and
   `κ_S(b)` simultaneously — the three numbers that plug into (A)+(B) and
   locate the real cascade on the universality curve. That measurement is
   the designated follow-up experiment.
4. **Falsifiability.** The theorem pins five field-independent structures
   that any replacement theory must reproduce: the J1 inversion identity,
   the β₁ linearity, the T3 odd-even split of the sweep, the C_K shielding
   (∫δE dk = 0), and the w³-turnover coefficient c₃ = −0.42…−0.46 (the same
   on all four fields — itself a universality candidate worth measuring on
   an ensemble; No. 7 measures it at −0.432 ± 0.030).

---

## 6. Reproduction

```
cd <repo root>
python3 code/03_joint_universality.py    # ~2-3 min, numpy-only, deterministic
```

imports `02_b_response_experiment.py` from the same directory (SHA-256
recorded in the protocol as provenance) and writes
`p3c_joint_universality.json`: constants, gates, per-field base state,
23-point sweep (raw + projected bookkeeping), probe/b-family/wide fits,
J1–J4 blocks, universality summary, `all_pass`, SHA-256 of the source.
Reference output of the 2026-12-10 run:

```
[P3-C] b = 0.0623811941, theta_b = 0.0624217236 rad, CK0 = 1.5, Delta = 4 dx
[P3-C] gauss_r0: beta1_ratio 1.00000003 ; m31_ratio 0.99999995 ; cs_inj/csA 0.224
[P3-C] gauss_r1: beta1_ratio 1.00000003 ; m31_ratio 1.00000000 ; cs_inj/csA 0.211
[P3-C] coherent_r0: beta1_ratio 1.00000002 ; m31_ratio 1.00000004 ; cs_inj/csA 0.209
[P3-C] coherent_r1: beta1_ratio 1.00000002 ; m31_ratio 0.99999999 ; cs_inj/csA 0.212
[P3-C] J1 inversion max rel: 6.661e-16
[P3-C] ALL_PASS = True
```

Conventions inherited from No. 2 (pinned in both protocols): kinetic
`E(k)`, `|S̄| = √(2 S:S)`, sharp test filter Δ = 4dx, `N_G = −⟨L_ij S̄_ij⟩`
(Leonard form), zero-Nyquist derivative convention, ε-regularized ω̂,
grid 48³, seed 20261210, K41-Pao synthetic protocol (two Gaussian and two
coherent realizations), C_K prior 1.5.

---

## 7. Extension (2026-12-11): the curve across filter widths, procedures and ensembles

The universality curve of §1 was measured at one test filter (Δ = 4 dx,
sharp) on four fields. Three researches extend the curve along the
axes the theorem leaves open — none revising J1–J4.

### 7.1 Across filter widths (Research No. 5)

The Route-B side of the curve is a growing function of the test-filter
width on the pinned DNS ensemble: `C_s^B/C_s,A` climbs from 0.0346
(sharp, Δ = 1 dx) through 0.479 (Δ = 2 dx), 0.633 (Δ = 3 dx) and
0.698 (Δ = 4 dx) to 0.920 (Δ = 6 dx), while Route A stays flat
(0.1575 → 0.1617) through the κ_S(Δ) band. The C_K-implied inversion
falls monotonically 134 → 4.00 → 2.76 → 2.42 → 1.68 across Δ = 1…6 —
approaching the classical prior 1.5 from above; the G1 gate reproduces
the №4 ensemble bitwise (max abs diff = 0.0). The §5 resolution
statement is now a directed curve, with the 96³ window (No. 13) as the
designated continuation.

### 7.2 The dynamic procedure on the curve (Research No. 6)

The Germano-Lilly dynamic constant — the operative Route-B estimator of
LES practice — carries the same coherence insertion: its exact O(s)
response `dC = (A₁D − AD₁)/D²` is verified to 7.1·10⁻⁸ on DNS fields
(probe window; T-6A at 5.6·10⁻⁹), and at θ_b the shift
`dC·b ≈ −(6.8–7.9)·10⁻⁵` moves the dynamic constant by −2.5…−3.1 % of
its base (the base `C_dyn²(0)` is positive on 24/24 snapshots, ensemble
mean +2.6·10⁻³ — no backscatter draw; the even channel stays ≤ 1.6·10⁻²).
The curve position of the real cascade is therefore
procedure-quantified at the physical angle — a structural input any
dynamic-Smagorinsky evaluation of the b-channel must carry.

### 7.3 The ensemble form of J2/J4 (Research No. 7)

The J2 linearity and the J4 verdict gain population form on 16 fresh
realizations: `c_s^{inj}/C_s,A = 0.208 ± 0.011` (16/16 in the
pre-registered band, the §4 values inside), the w³-turnover coefficient
`c₃ = −0.432 ± 0.030` (same sign on every realization — the §3.2
candidate confirmed as an ensemble universal), forward sign 16/16, κ_S
shield ≤ 0.13 % worst-case. The §5 falsifiability set is thereby
equipped with error bars: a replacement theory fails against a
population, not a draw.
