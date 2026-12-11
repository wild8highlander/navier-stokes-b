# 00 — The b-bridge program: overview and reader's guide

> **What this folder is.** A self-contained, self-verifying theory module
> of the [navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b)
> research program: eight machine-verified studies that connect one
> geometric constant to the Smagorinsky–Kolmogorov constants through the
> chain
>
> **`b → phase coherence → transport statistics → (C_K, C_s)`**
>
> with the κ_S-corrected master relation **`C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`**
> as the hub. Every claim in `theory/` is pinned by an executable protocol
> in `data/`; every protocol records the SHA-256 of the code that produced
> it; every study self-gates (`all_pass`) at every run.

---

## 1. The cast of characters

| symbol | meaning | where introduced |
|---|---|---|
| `b = 1/(4π + 2√3) ≈ 0.0623811941` | the geometric correction of the parent program (`θ_b = arcsin b ≈ 0.0624217236 rad`) | root README; used everywhere |
| `B_θ[u]` | the polarization rotation: a pointwise rotation of u by angle θ about the local vorticity axis `ω̂` — `u∥ + cos θ·u⊥ + sin θ·(ω̂×u⊥)` | No. 2 §1 |
| `κ_S = ⟨\|S̄\|³⟩/⟨\|S̄\|²⟩^{3/2} ≥ 1` | strain-amplitude intermittency (Lyapunov); the hidden closure of the classical Lilly derivation | No. 1 §4 |
| `N_G = −⟨L_ij S̄_ij⟩` | the Germano numerator, Leonard form — a signed third-order correlation; vanishes identically on random-phase fields | No. 1 §7 |
| Route A | the Lilly flux-matching estimator `C_s² = 1/(π²(3C_K/2)^{3/2}κ_S)` — amplitude statistics, `κ_S` | No. 1 §7 |
| Route B | the a-priori estimator `C_s² = N_G/(Δ²⟨\|S̄\|³⟩)` — phase statistics, `N_G` | No. 1 §7 |
| `w = ω̂×u⊥` | the coherence generator: every O(b) response is the same "insertion" of one factor `w` into the statistic's kernel (the unified functional) | No. 2 §3.5 |
| `N⁽¹⁾, M3⁽¹⁾, Λ₁, Λ₂, A₂, A₃, B₂, B₃` | the O(s) response coefficients, all closed-form functionals of the unrotated field | No. 2 §3 |
| `C_s(s) = √B(s)`, `C_K(s)` | the two-route universality curve at polarization amplitude `s = sin θ` | No. 3 §1 |
| `P4 DNS` | the pinned 48³ forced Leray trajectory (seed 424242): the "real cascade" measurement field | No. 4 §1 |

---

## 2. The eight studies, one arc

**Act I — the hub is repaired (No. 1).** The classical chain that derives
`C_s = 1/(π(3C_K/2)^{3/4})` hides one silent step — `⟨|S̄|³⟩ →
⟨|S̄|²⟩^{3/2}`, i.e. κ_S = 1. The corrected master relation promotes κ_S to
a measurable input; the exact Gaussian benchmark is κ_S^G = 1.1418394
(a χ²₅ theorem), giving C_s = 0.16215; the DNS demonstration field gives
1.6058 → 0.1367. The "universal constant" C_s is a function of two
statistical channels, and the two channels split into **Route A**
(amplitude, κ_S) and **Route B** (phase, N_G) — only one of them can
carry phase information, so only one of them can hear the geometry.

**Act II — the geometry speaks to Route B (No. 2).** The rotation B_θ
decomposes into an odd part V_odd and an even part W_even = ω̂×u⊥. The
selection rules follow: every third-order statistic (Route B) responds at
**O(b) on any field, including a Gaussian** — machine-verified to
3·10⁻⁸ — while Route A (κ_S, E(k)) responds only at O(b²): measured
Δκ_S/κ_S ≤ 0.32 % at θ_b. The helicity no-go stands (O(3)-equivariance,
verified to 1.6·10⁻¹⁵); the "b is statistically invisible" no-go falls.
All first-order coefficient tensors are derived in closed form and are
one insertion functional. Three silent FFT pitfalls of the parent code
base are documented as corrections (No. 2 §4.5).

**Act III — what b determines, exactly (No. 3).** The two routes form a
system with a unique solution per angle — the universality curve
(C_s(s), C_K(s)), an arithmetic identity verified to 6.7·10⁻¹⁶. The
curve's response is linear (β₁ machine-exact); the balance angle sits at
s* = 1.21–1.38, **outside** the kinematic range |s| ≤ 1; at θ_b the routes
separate by ×52–2080, with the manufactured constant
C_s^{inj} = 0.0338–0.0365 = 21–22 % of Route A — forward-signed,
handedness-selected. Verdict: b is the *sign and the scaling law* of the
phase-coherence correction, not a standalone derivation of C_s. The
naive claim "b alone gives C_s = 0.173" is falsified on the protocol
fields.

**Act IV — the real cascade (No. 4).** The unified functional is applied,
unchanged, to the stationary DNS ensemble. The linear response transfers
(4·10⁻⁵); the base numerator N_G(0) = +2.58·10⁻⁴ is forward on 24/24
snapshots; the b-shift ratio ρ = b·N⁽¹⁾/N_G(0) = 1.08–1.13 — **the
geometric channel rivals the dynamical base**. The κ_S shield holds
(≤ 7·10⁻⁵). The Route-A side of the curve position is resolution-limited
(no inertial range at 48³: slope −3.35) — a quantified resolution
statement, not a failure. The reproducibility finding T-D0 (the shipped
p4_run.log is not reproducible from the committed engine) is documented,
not hidden.

**Act V — the axes, measured (No. 5–8, this expansion).**

* **No. 5 — κ_S(Δ):** the corrected master relation's scaling function is
  *flat* on the resolvable filter axis (Δ = 1…12 dx, sharp and Gaussian:
  κ_S = 1.132–1.152, power-law exponent ≈ 0; Route A = 0.1614–0.1629).
  The Lilly-lowering intermittency is sub-grid at this Re_λ — Route A is
  doubly rigid: in θ (No. 2) and in Δ.
* **No. 6 — N_G(0, Δ):** the coherence base lives on the whole filter
  axis (5.2·10⁻⁵ → 3.0·10⁻⁴ → 7.2·10⁻⁵ over Δ = 2 → 6 → 8 dx;
  C_s^B(Δ) = 0.020 → 0.054 → 0.033), and the O(1) b-shift is
  **fine-filter localized**: ρ(Δ) = 1.93 → 1.10 → 0.33 → 0.57. The
  standard test-filter ratio sits exactly at the crossover.
* **No. 7 — c₃ universality:** the w³-turnover coefficient of the
  universality curve is sign-universal across a 3× spectrum family and
  both field classes (c₃ < 0 on 12/12 fields; −0.34 … −0.47; mild
  |c₃| decrease with k_η), with the linear channel machine-exact
  (≤ 4.4·10⁻⁸) on every field.
* **No. 8 — the deliverable:** the dynamic-procedure correction
  ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩) on the full ensemble: ρ = 1.1025
  [1.076–1.134] on 24/24, C_s^B: 0.0341 → 0.0494 (linear vs direct:
  0.2 %), and a new ensemble structure — ρ anti-correlates with Re_λ
  (Spearman −0.96).

---

## 3. What the program claims — and what it does not

**Claims (all machine-pinned):**

1. The constants pair (C_s, C_K) lives on a two-route curve; the routes
   are statistically independent objects (κ_S vs N_G).
2. The geometric rotation B_θ acts on Route B at O(b) with the forward
   sign at θ_b > 0, and is shielded from Route A at O(b²)/per-mille.
3. The dynamic procedure has an O(1) b-correction at coarse test filters;
   on the pinned DNS protocol it is +1.10 × the base.
4. The response calculus is exact machinery: closed-form coefficients,
   machine-verified on synthetic and real fields, across filter widths
   and spectra.

**Non-claims (stated honestly):**

1. b does **not** derive C_s = 0.173 alone — the J3 ceiling (32–35 % of
   Route A at the positive-branch peak) and the 21–22 % at θ_b are
   measured; the remaining balance is the dynamical coherence N_G(0) of
   a real cascade.
2. The 48³ run has no inertial range — Route A's 5/3-based evaluation is
   ill-posed there; the two-route consistency is a P5b-96³ question.
3. The even s²-channel of the synthetic Germano numerator is a
   realization-level quantity (reproduced at 25–65 %); no theorem rests
   on it.
4. The shipped p4_run.log of the master track is not reproducible from
   the committed engine (T-D0); the committed protocol is the canonical
   trajectory.

---

## 4. Reading paths

| you are… | read this |
|---|---|
| a newcomer to the program | No. 1 (§0, §2, §4, §7) → No. 2 (§0, §2) → No. 3 (§0, §4) → No. 4 (§0) |
| an LES/dynamic-procedure user | No. 1 §4 → No. 4 §3 → No. 6 §0 → No. 8 (all of it) |
| a turbulence theorist | No. 1 §4 (the χ²₅ theorem) → No. 2 §2–3 (selection rules, response calculus) → No. 3 §1–3 → No. 7 |
| a referee checking reproducibility | `code/README.md` → any protocol JSON in `data/` → `audit/2026-12-11_external_verification.md` (independent byte-level replay of No. 1–4) |
| the next-study author | No. 4 §7 → No. 5 §2.3 → No. 6 §2 → `code/run_track.py` (the self-verification harness) |

---

## 5. Conventions (inherited, pinned in every protocol)

* kinetic spectrum `E(k)`, `∫E dk = ½⟨u²⟩`; `|S̄| = √(2 S:S)`;
* sharp test filter `k_c = π/Δ`, Δ in grid units × dx; Gaussian filter of
  the DNS engine (`p4.gauss_hat`);
* Leonard-form Germano numerator `N_G = −⟨L_ij S̄_ij⟩`;
* zero-Nyquist derivative convention (the only mirror-odd choice — No. 2
  §4.5);
* ε-regularized vorticity axis `ω̂` (odd, O(3)-equivariant);
* synthetic track: grid 48³, seed 20261210, K41-Pao fields; DNS track:
  48³, ν = 0.0035, dt = 0.004, seed 424242, 1600-step spin-up, 24
  snapshots × 10 steps;
* every protocol JSON carries `constants`, `method`/`provenance` (SHA-256
  of its sources), the raw rows, the gates, `all_pass`.

## 6. The verification lattice (as of 2026-12-11)

| study | protocol | gates | cross-links |
|---|---|---|---|
| No. 1 | `p1a_kappa_audit.json` | exact MC/analytic agreement 1.9·10⁻⁵ | pinned tensor dumps of the master track |
| No. 2 | `p2b_b_response.json` | T1–T5 all pass | byte-identical to branch `research/no2-b-response` |
| No. 3 | `p3c_joint_universality.json` | J1–J4 all pass | imports No. 2, same fields |
| No. 4 | `p4d_dns_functional.json` | T-D0…T-D4 all pass | bitwise-deterministic; E-track pinned |
| No. 5 | `p5e_kappa_filter_scaling.json` | G1–G5 all pass | E-track + κ_S(4dx) = No. 4 (exact) |
| No. 6 | `p6f_germano_filter_axis.json` | G1–G5 all pass | E-track + N_G(4dx), κ_S(4dx) = No. 4 (exact) |
| No. 7 | `p7g_c3_turnover_universality.json` | G1–G3 all pass | c₃ vs the pinned No. 2 fits |
| No. 8 | `p8h_dynamic_b_correction.json` | G1–G5 all pass | E-track exact; ρ subset = No. 4 (exact) |

The full lattice is re-verified by one command: `python3 run_track.py`
(the self-verification harness; see `code/README.md`). The independent
external replay of the pinned track (No. 1–4 byte-identical on a foreign
machine) is documented in `audit/`.
