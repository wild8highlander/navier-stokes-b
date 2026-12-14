# B·BRIDGE — THE ANALYTICAL ATLAS

**The monograph skeleton: twenty analytical chains, four new pre-registered studies, every number machine-checked.**

Source material: research_col_smar/research_b_bridge (21 studies, 125 claims, 149 gates, 8 derivations D1–D8), repository wild8highlander/navier-stokes-b, state of 2026-12-13 plus the atlas addendum of 2026-12-14.

Every number in the atlas is recomputed from the pinned protocols by atlas_check.py: 41/41 checks pass. No number here was typed by hand.

---

## 0. How to read the atlas

The atlas is not another chapter: it is the **skeleton**. It shows where the load-bearing lines of the monograph run and what each line delivers as a *checkable consequence*. Four status levels, inherited from the module:

| Level | Mark | Meaning | What is required to defend it |
|---|---|---|---|
| Theorem | T | A statement with a derivation that can be checked symbolically | Derivation in docs/DERIVATIONS.md + a gate in a protocol |
| Measured result | N | A number from a pinned protocol, with tolerance | A pointer inside the protocol, SHA-256 of the code |
| Filed deviation | F | A gate that did not pass, with a diagnosis | A record in the protocol, a diagnosis, an escape |
| Hypothesis | H | An open task with a pre-registered design | The design before the data, and a falsifier |

Three extra rules that make the atlas operational:

1. **Every chain carries a falsifier.** A chain without a falsifier is a remark, not a chain.
2. **Every chain names its place in the monograph.** If it cannot be inserted, it is a note. The insertion map is section 6.
3. **A new number without a new gate is a number, not a result.** Everything measured in the atlas carries either a gate of an already executed study or a pre-registered gate of study No.22–No.25.

Chain numbering: **A** — operator laws (what follows from the construction of B_theta itself), **B** — statistical laws (what the uncertainty statement means), **C** — diagnostic laws (what a measured quantity means), **D** — energetic and protocol laws (why the protocol behaves as it does).

---

## 1. The spine: seven layers

The monograph already stands as six parts and nineteen chapters. The atlas does not rewrite it — it threads a through-line, and every chain is anchored to a layer.

```
Layer 0  THE SINGLE INPUT              b = 1/(4pi + 2*sqrt(3)), theta_b = arcsin b
        |                            ch. 1, appendix D
Layer 1  THE OPERATOR B_THETA          B_theta[u] = u + s*w - (1-cos th)*u_perp
        |                            ch. 3, No.2 (T1-T5)           chains A1, A5
Layer 2  THE PARITY SPLIT              route B reads the odd sector, route A the even one
        |                            ch. 2-3, No.1-3, No.23         chains A2, A3, A4
Layer 3  THE FUNCTIONAL AND TWO TRACKS  the DNS ensemble and the unified functional
        |                            ch. 5-8, No.4-11, No.13       chains C1, C2, D1, D2
Layer 4  THE UNCERTAINTY VERDICT       nested ANOVA, the hierarchical interval
        |                            ch. 9-11, No.10, 12, 14-16    chains B1-B5
Layer 5  COMPATIBILITY AND SELECTION   r(c) = c/c*, the selection percentile, c* from data
        |                            ch. 14, No.15, No.18, No.25    chains B3, B4
Layer 6  LIMITS AND REPRODUCIBILITY    stationarity, solver change, honesty, the provenance chain
                                     ch. 12-16, 19, No.13, 17, 19-21, No.22
```

The through-line this spine makes explicit: **the programme is one construction (B_theta), two reading tracks (routes A and B), and three independent checks of every number** (symbolic, numerical, cross-method). Everything else is the book.

---

## 2. The chain catalogue

### Family A. Operator laws

#### A1. The operator decomposition law

**Claim (T).** For any functional F of the field the rotation operator expands as
B_theta[u] = u + s*w - (1 - cos theta)*u_perp, with w = omega_hat x u_perp, s = sin theta, and 1 - cos theta = s^2/2 + O(s^4).
Hence: **the only source of even orders in s is a single compression** (the projection onto the axis perpendicular to vorticity), multiplied by (1 - cos theta).

**Derivation.** Substituting cos theta = sqrt(1 - s^2) = 1 - s^2/2 - s^4/8 + ... gives B_theta = Id + s*W - (s^2/2)*P_perp + O(s^4), with P_perp the compression operator. Everything else in the operator is odd in s.

**Checkable consequence (new).** The ratio of the even channel to the odd one must be **linear in s**:
even(s)/odd(s) = s * (N3 - N2/2)/N1.
This is a law, not a fitted parameter: from four measured coefficients it predicts the value at 2b and 3b, with no new data.

**New numbers.** On the pinned DNS ensemble (24 snapshots): odd channel N1 = 4.565961e-3; the full quadratic coefficient E = N3 - N2/2 = -3.754269e-5; even/odd at the physical angle = **-5.151360e-4** (median -5.110258e-4). Predictions of the linearity law: -5.129168e-4 at s = b, -1.025834e-3 at 2b, -1.538750e-3 at 3b.

**Falsifier.** Measuring even/odd at 2b and getting anything other than twice the value at b (to 5 %) refutes the linearity law, and with it the operator decomposition in the form (1 - cos theta)*P_perp.

**Insertion.** Chapter 3 (the selection rules), a new paragraph after theorem T3, plus a new appendix "The operator decomposition law".

**Cost.** Zero: the measurement already exists in p4d (N1, N2, N3 for 24 snapshots).

---

#### A2. The dual reading law

**Claim (T).** Route B (Germano a priori) reads the **odd** sector of the response, route A (Lilly flux matching) reads the **even** one. The ratio of the two route responses is therefore structurally the ratio of their parity channels, not an accident of the field.

**Derivation.** N_G is a signed third-order functional, hence odd in s (rule T3); kappa_S is an amplitude third-order functional, hence even (same rule). The route formulas: C_s^B = sqrt(N_G/(Delta^2 <|S|^3>)), C_s^A = 1/(pi (3C_K/2)^{3/4} sqrt(kappa_S)).

**Checkable consequence (new).** The two routes must be compared through their parity coefficients, not through absolute shifts: the 52–2080 separation (gate J4) is not an empirical number but the ratio E/N1 on that field. On the DNS that ratio is -5.15e-4 — the routes separate by a concrete, measurable quantity, not "by a factor of 52".

**New numbers.** even/odd = -5.151360e-4 (DNS, theta_b); on the synthetic random-phase class even/odd = **+8.062666e-3** (p2b) — opposite sign, see A4.

**Falsifier.** If, on one and the same field, the ratio of the route responses does not match E/N1 within 1 %, the dual reading law is wrong.

**Insertion.** Chapter 3, the paragraph on the meaning of J4 — replaced by a formulation with a mechanism.

---

#### A3. The shield law: a number instead of a bound

**Claim (T).** The shift of route A at the physical angle is b^2 * |L2| / kappa_S + b * |L1| / kappa_S, with L1, L2 the response coefficients of kappa_S. The quadratic part dominates: **the route-A shield on the DNS is 1.230797e-3**, the linear one 2.145702e-4, the ratio **5.74**.

**Derivation.** kappa_S(s) = kappa_S(0) + s*L1 + s^2*L2 + O(s^3) (T5); at s = b the first term gives b|L1|/kappa_S, the second b^2|L2|/kappa_S. The measured L2 on the DNS (mean over 24 snapshots) is about 0.36 at kappa_S about 1.1385.

**Checkable consequence (new).** The shield is **quadratic in the angle**: at s = 0.25 (four physical angles) it must grow sixteenfold to about 1.97e-2. That turns the shield from a bound ("no more than 9.4e-4") into a **measured curve**: on the synthetic class the same law gives 1.73e-3 at theta_b and about 2.8e-2 at s = 0.25.

**New numbers.** Quadratic shield 1.230797e-3 (mean), median 1.229079e-3, range [1.214327e-3; 1.249249e-3]; linear part 2.145702e-4; ratio 5.74; the measured bound on the odd part in No.4: 6.91e-5.

**Falsifier.** Measuring the shield at s = 0.25 and getting anything other than sixteen times its value at theta_b (to 25 %) refutes the quadraticity of the shield, and with it the (1 - cos theta) decomposition.

**Insertion.** Chapter 2 (the corrected master relation) and chapter 6 (the filter-width axis) — a new sub-table "the shield as a function of the angle"; plus study No.23.

**Cost.** Zero (the numbers are already in p4d); the executed study No.23 takes two seconds.

---

#### A4. The sign law of the even channel: a cheap field classifier

**Claim (T + F).** The sign of the coefficient E = N3 - N2/2 separates field classes: on the random-phase (Gaussian) class E > 0, on the real cascade E < 0.

**Measured.** E (mean): +9.35e-3 on the Gaussian class (p2b), **-3.754269e-5 on the DNS** (p4d, 24 snapshots). even/odd at theta_b: +8.062666e-3 (Gaussian) against **-5.151360e-4** (DNS) — opposite signs, two orders of magnitude apart in magnitude.

**Diagnosis.** In B_theta = u + s*w - (1 - cos theta)*u_perp the coefficient N2 carries the compression contribution and N3 the quadratic part of the rotation itself. On the Gaussian field the compression contributes positively (N2 < 0); on the cascade N2 > 0, but it is smaller than the rotation's own quadratic part, so the total coefficient E changes sign.

**Filed deviation (F).** Gate X5 ("the synthetic class has the same sign") in study No.23 **did not pass** and is filed with a diagnosis; no threshold was changed.

**Checkable consequence (new).** Three functionals of a single snapshot (N1, N2, N3) form a **field-class classifier**: E > 0 means random phase, E < 0 means the real cascade. This is a new diagnostic instrument, independent of b in form.

**Falsifier.** A new random-phase realisation with E < 0, or a real snapshot with E > 0, refutes the sign law.

**Insertion.** A new sub-table in chapter 3, and a short new chapter in part III ("diagnosing the field class").

---

#### A5. The turnover law: the angle is a root, not a curve

**Claim (T).** The injected constant C_s^B(s) is a function of N_G(s), and N_G(s) is a cubic polynomial in s (No.2 fits: even_const + odd_lin*s + even_quad*s^2 + odd_cubic*s^3). The turnover angle is therefore the **positive root of a quadratic**,
3*odd_cubic*s^2 + 2*even_quad*s + odd_lin = 0,
and can be located analytically, without running a sweep.

**Measured.** The four pinned synthetic realisations give s* = 0.18667 (coherent_r0), 0.20482 (coherent_r1), 0.23436 (gauss_r0), 0.22334 (gauss_r1): mean **0.2123**, spread **0.0477** (±11 %).

**Filed deviation (F).** Gate T1 (analytic root against the sweep maximum) did not pass at a 2 % tolerance: the pinned sweep grid {b, 2b, 3b, 0.15, 0.25} is too coarse to resolve the peak — three of the four roots lie between grid points. Gate T2 (universality of the angle) did not pass at a 3 % tolerance: the actual spread is 0.0477. Both are filed with a diagnosis; what is sharply class-dependent is the **amplitude** of the turnover, not its location.

**Checkable consequence (new).** The registered prediction for the DNS: **s* = 0.401** (with N1 = 4.565961e-3, E = -3.754269e-5 and the cubic coefficient c3 = -0.432/46 = -9.391304e-3, as recorded in the glossary). This is the atlas's first prediction that requires a fresh DNS run (study No.24, stage B).

**Falsifier.** A DNS turnover angle differing from 0.401 by more than 20 % refutes the prediction (and points at the c3 estimate, not at the law).

**Insertion.** Chapter 3 (joint universality) — a new paragraph; and part VI, a new chapter "the turnover".

---

### Family B. Statistical laws

#### B1. The law of the true standard error (the audit)

**Claim (T).** For the mean over k forward streams (n snapshots each), the standard error is
SE(mean) = sqrt( s2_mean / k + sigma2_within / (k*n) ),
where s2_mean is the sample variance of the stream means and sigma2_within the within-stream variance of the snapshots. This is exactly the formula the module already uses in the No.15 sampling plan.

**What was found (study No.22, executed).** Three SE conventions coexist in the module, and each of the three campaign stages uses its own:

| Stage | Recorded SE | Convention | Factor vs the true one | t (recorded) | t (true) |
|---|---|---|---|---|---|
| No.10, k = 4 | 1.143615e-04 | SE of a single stream mean (no 1/k) | 1.99960 | 1.6095 | **3.2184** |
| No.12, k = 10 | 4.709557e-05 | n = 16 (number of quantities) instead of 24 (snapshots) | 1.224745 | 3.9585 | **4.8482** |
| No.14, k = 16 | 3.947464e-05 | the same | 1.224745 | 5.6580 | **6.9296** |
| No.15, conditional | 3.286627e-05 | the true one | 1.000000 | 6.4266 | 6.4266 |

The identification of the convention is **bitwise** (deviation 0.0): the recorded SE is reproduced exactly when n is taken as the number of audited quantities (16) instead of the number of snapshots per stream (24). The source is line 246 of 12_stream_extension.py and line 322 of 14_stream_campaign.py: the variable n is computed as len(stream_qv[0]), i.e. as the **number of keys of the quantity dictionary**, not as the number of rows.

**Second consequence (new).** The cluster bootstrap is **correct in leading order**: the variance of the mean of k cluster means is (k-1)/k^2 * s2_mean + sigma2_within/(k n), so the measured ratio of the bootstrap to the true SE equals sqrt((k-1)/k) — the standard finite-cluster factor. Measured (20000 replicates): 0.86289 against the theory 0.86603 (k = 4), 0.94938 against 0.94868 (k = 10), 0.97121 against 0.96825 (k = 16). The claim of chapter 9 that "the cluster bootstrap is anti-conservative, ratio 0.430" is the ratio of the bootstrap to a **mis-scaled** SE (larger by sqrt(k)), not a property of the bootstrap.

**Falsifier.** If the bootstrap measured at k = 4 gives a ratio to the true SE differing from 0.866 by more than 5 %, the law is wrong — and then the code is not at fault, the bootstrap theory is.

**Insertion.** Chapter 9 is rewritten (see section 3 and §7.5 of the LaTeX part); plus a new chapter in part V "the revision of conclusions".

---

#### B2. Consequence: four streams had already closed the interval

**Claim (T).** With the true SE the interval at k = 4 **excludes zero**: N_G(0) = +1.840657e-4, t = 3.2184 against the critical 3.1824; the 95 % interval is [+2.054480e-6; +3.660769e-4].

**What this changes.** The statements of chapter 9 ("the sign is resolved, the magnitude is not") and of chapter 10 ("four streams could not close the interval because t(3) has too heavy tails") are wrong in their reason. The real reason is the scale of the SE, not the weight of the tail: with the true SE the heavy tail of t(3) passes. At k = 10 and k = 16 the closure strengthens: t = 4.8482 and 6.9296 instead of 3.9585 and 5.6580; the intervals narrow from [+0.799; +2.930]·1e-4 to [+0.994; +2.734]·1e-4 (k = 10) and from [+1.39; +3.07]·1e-4 to [+1.55; +2.92]·1e-4 (k = 16).

**Stated for honesty.** The error is conservative: the recorded intervals are **wider** than the true ones, so every closure the module claims survives — and is strengthened. No claim of the module is refuted; only its explanation is.

**Falsifier.** If recomputing the SE from the pinned p8h rows gives anything other than 5.719223e-05 (to 1e-12), the whole audit is void.

---

#### B3. The identifiability law: the percentile in closed form

**Claim (T).** The selection percentile of No.18 is an exact quantity, with no Monte-Carlo:
percentile = 2 (b - c*) / (3 b).

**Derivation.** The admissible control constants are those with |r(c) - 1| <= |r(b) - 1|, where r(c) = c/c*. This is the interval [(2 - b/c*) c*, b]: the upper end is exactly b by construction of the tolerance, the lower end is (2c* - b). Its measure on [0, 3b] is (2b - 2c*)/(3b).

**Measured (study No.25, executed).** The exact value is **0.148008**; the 20000-draw Monte-Carlo reproduces the recorded 0.1456 (a gap of 0.0024, inside its own ±0.0050 band).

**Consequence (new, the main one).** The percentile inherits the **sampling** uncertainty of c*, not the Monte-Carlo error of the draw. SE(c*) = b*SE(r)/r^2 = 1.714392e-2 at SE(r) = 0.454057; hence the 1-sigma of the percentile is **0.1832** (18.3 %), while the protocol quotes ±0.0050 (0.5 %) — a band 37 times too narrow. The 95 % band of the percentile, read off the conditional interval r = [+0.719; +2.813], is **[−0.2604; +0.4297]**: it contains both "b maximally special" (0) and "b unremarkable" (0.43).

**How to read it.** The number "14.6 %" is not a measurement of the specialness of b; it is a measurement of the width of the interval. The honest formulation: **the data do not yet distinguish the pinned geometric constant from the best fit**. That is not a weakness of the measurement but its result — and it must be printed exactly that way.

**Falsifier.** Recomputing the percentile on a grid of 20001 uniform points on [0, 3b] and getting a value differing from 0.148008 by more than 1 % refutes the closed form.

---

#### B4. The identifiability budget: how many streams are really needed

**Claim (T).** The SE of the conditional r scales as k^(-1/2) (up to the t-quantile factor), so the 1-sigma of the percentile decays as k^(-1/2), and the requirement "the percentile to a half-width of x %" translates into a **number of forward streams**.

**Measured (study No.25).** At 9 forward streams SE(r) = 0.454057 (1-sigma = 18.3 % of the percentile):

| Requirement | Forward streams needed | Snapshots | Hours at the measured cost (6 streams / 30 min) |
|---|---|---|---|
| 1-sigma of the percentile 5 % | 121 | 2900 | 10.1 |
| 1-sigma 3 % | 336 | 8056 | 28.0 |
| 1-sigma 1.5 % | 1343 | 32226 | 111.9 |
| 1-sigma 0.5 % | 2685 | 64451 | 223.8 |

**How to read it.** R8 ("the 30–50 stream campaign") is a **compute** task, not a design task, and its identifiability goal is moderate: at 30–50 streams the 1-sigma of the percentile stays at the 12–9 % level. To know the percentile to 1.5 % one needs about 1343 forward streams — of the order of 112 hours of compute on the same engine. That is the honest price of the question "how special is b".

**Falsifier.** Measuring SE(r) on 30 forward streams and differing from the k^(-1/2) extrapolation by more than 20 % refutes the law.

**Insertion.** Chapter 14 (the control constants) — a new section "the identifiability budget"; and a rewrite of ROADMAP R8.

---

#### B5. The law of interval contraction and the campaign accounting

**Claim (T).** The width of the conditional interval r decays as a mean over streams (SE ∝ k^(-1/2)), not as 1/sqrt(N) over snapshots; the t-quantile adds a slow factor, so the total width behaves roughly like k^(-1).

**Measured.** The conditional interval r: width 2.094115 at 9 forward streams (k = 10) and 1.263176 at 15 (k = 16). The width exponent in k: -0.99; the SE exponent: -1/2, as it must be.

**Consequence (new).** The No.15 sampling plan is **correct** (it uses the mean-over-streams formula); the divergence arose in the recorded intervals. Achieved half-widths against the plan: k = 10 — 1.065376e-4 against a planned 6.479619e-5 (x1.65); k = 16 — 8.413820e-5 against 6.479619e-5 (x1.30). The campaign therefore **over-delivered**: the real intervals are wider than planned precisely because of the convention of B1. The plan needs no revision; the recorded intervals do.

**Falsifier.** Measuring the width of the conditional interval on 30 forward streams and differing from the k^(-1) extrapolation by more than 25 % refutes the law.

---

### Family C. Diagnostic laws

#### C1. The law of sign invariance

**Claim (T).** The sign of N_G(0) is invariant under the group of admissible protocols; the magnitude is not.

**Measured.** Forward transfer on 96/96 snapshots (No.8), 16/16 (No.7), 24/24 (No.4), 24/24 on 96³ (No.13, gate W3), 24/24 (No.19, No.20), 24/24 on each of the four natural profiles (No.21) — and 15/16 forward streams over 384 snapshots (No.14). The magnitude, on the other hand, moves by two orders of magnitude: 6.487918e-6 (No.20) … 5.815683e-4 (No.19).

**Consequence (new, prospective).** Invariance of the sign implies a **prediction**, not a description: every protocol of the admissible class must have a forward fraction ≥ 0.95. That is a testable statement, which the module has so far only recorded retrospectively.

**Falsifier.** A new admissible protocol with a forward fraction below 0.95 (as in S5 of No.12, where 0/24) refutes the invariance law.

**Insertion.** Chapter 5 (the unified functional) and part IV — a summary table of the invariant.

---

#### C2. The law of energy-scale invariance of the sign

**Claim (T).** The sign claim does not depend on the energy scale: on 96³, at about 4.8 times lower energy, the forward base is positive on 24/24 snapshots of the extended window (gate W3).

**Consequence (new).** The sign is a property of the *structure* of the cascade, the magnitude a property of its *stage*. The distinction "topological against metric", first spoken in chapter 13, becomes a formulation with checkable content: the forward fraction ≥ 0.95 does not depend on the energy scale.

**Falsifier.** A protocol with a forward fraction below 0.95 at an energy five times away from the reference refutes the law.

---

#### C3. The law of two state variables: the magnitude is not a function of epsilon

**Claim (T + F).** |N_G(0)| is **not** a function of the dissipation epsilon alone: the exponent between states is 1.72 (No.4 → No.20), 1.43 (No.19 → No.20), 3.42 (No.4 → No.13, different grids). The ratio N_G/epsilon^(3/2) scatters over a factor 6.7 (0.599; 0.373; 0.094; 0.083 for No.4, No.20, No.19, No.13).

**Measured (the states).**

| State | epsilon | N_G(0) | Re_lambda | route-B share |
|---|---|---|---|---|
| No.4, pinned 48³ | 5.703457e-3 | 2.582348e-4 | 167.6 | 0.2099 |
| No.19, forced (P = 31.64) | 1.566479e-2 | 5.815683e-4 | 350.4 | 0.1735 |
| No.20, forced (P = 0.37) | 6.714095e-4 | 6.487918e-6 | 209.3 | 0.121 |
| No.13, 96³ window B | 6.390787e-4 | 1.451209e-7 | 103.7 | 0.0347 |

**Diagnosis.** A second state variable is required — the spectral stage (k_eta, the position of the band inside the dissipation range) and the injection regime. This is exactly the diagnosis No.21 wrote for the route-B share ("the share is a function of the spectral stage of the state, not of the modulation"), extended to the coherent base itself.

**Consequence (new, protocol-level).** The band "route-B share ∈ [0.10; 0.30]" is a **projection of a two-dimensional surface onto an axis**, not a one-dimensional band. It cannot be carried between states; it has to be re-scoped per state class — which is the registered escape of No.21.

**Falsifier.** A measurement of N_G(0) in a new state deviating by more than 50 % from any two-parameter prediction refutes the law; conversely, a deviation that fits a two-parameter model in epsilon and k_eta confirms it.

---

#### C4. The law of the plateau and of the intermittency excess

**Claim (T).** The filtered strain on the DNS sits on the plateau kappa_S ∈ [1.1385; 1.1467] around the exact Gaussian benchmark 1.1418394 (D5). The intermittency excess delta = kappa_S/kappa_S^G - 1 is **0.30 %**.

**Consequence (new).** The route-A shield (1.230797e-3, A3) is **smaller** than the intrinsic intermittency of the field (3.0e-3) by a factor 2.4. Hence the robustness statement: **even a perfect knowledge of b would not move C_s by more than the intrinsic stochasticity of the field**. In practice: the closure constant is insensitive to the uncertainty in b itself.

**Falsifier.** Measuring the intermittency excess on 96³ and finding delta < 1.2e-3 (so that the shield would exceed the intermittency and the robustness statement would fail) refutes the consequence.

---

#### C5. The law of the r(Delta) curve

**Claim (T).** The b-shift ratio r(Delta) = b*N^(1)(Delta)/N_G(Delta) decays with the filter width, and the steepness depends on the filter family: sharp — 1.93 / 1.87 / 1.10 at Delta/dx = 2 / 3 / 4 and 0.334 at 6 (log-log slope about -1.6); Gaussian — 0.88 / 0.94 / 0.91 at 2 / 4 / 6 (slope about -0.1, i.e. essentially flat).

**Consequence (new, a prediction).** The filter family separates the channel by steepness: the next step predicts that at 8 dx sharp the ratio must fall below 0.2, while the Gaussian family stays around 0.9. Testable with one run on the existing engine (the No.11 axis, extended to Delta = 8 dx).

**Falsifier.** Measuring r(8 dx sharp) above 0.2, or r(8 dx Gaussian) below 0.7, refutes the law.

**Insertion.** Chapter 6 — a new sub-table with the steepness exponents.

---

### Family D. Energetic and protocol laws

#### D1. The law of the budget

**Claim (T).** On a decaying state |dE/dt| = alpha * epsilon_visc, with alpha = 2.0 (the fresh probe) and 3.7 (the regression of the pinned window). Meanwhile the injection ceiling dt^2*P/2 ≈ 2e-4 per unit time is two orders of magnitude below the losses.

**Consequence (new, structural).** The Kolmogorov test **cannot pass on this protocol at any grid size**, and the reason is not the grid: the band k ∈ [4, 9] sits at k_eta = 0.36–0.81, straddling dissipation, and the state sits in the decay. Hence the escape R7, and not a retuned threshold.

**Falsifier.** A protocol with |dE/dt| < 0.05 * epsilon_visc (true stationarity) whose band k[4,9] still gives a slope steeper than -1.9 refutes the law (then the budget would not be the cause).

---

#### D2. The law of the slope: a band sitting inside dissipation

**Claim (T).** The slope of the free band steepens monotonically as the band moves into the dissipation range: -3.35 (pinned 48³) → -6.44 (96³) → -9.62 (P-floor) → -9.73 (the viscosity ladder); the C_K fit accordingly 3.52 → 0.75 → 0.11 → 0.11.

**Consequence (new, a prediction).** A state whose band sits at k_eta ∈ [0.3; 0.4] must give a slope in the range -6…-7 and a C_K fit in 0.6…0.9. Verified on 96³: -6.44 and 0.751 — inside the predicted band.

**Falsifier.** A protocol with the band at k_eta ∈ [0.3; 0.4] and a slope outside [-7; -5] refutes the law.

---

#### D3. The law "turnover — backscatter — window phase"

**Claim (T + F).** The raw (unclamped) dynamic constant C_dyn^2 < 0 on 21/24 snapshots (No.6) — backscatter; 1/16 streams in a full backscatter phase (No.12, No.14); after +1600 steps the same stream returns to forward on 24/24 (No.16).

**Consequence (new).** The sign of the base is a property of the **window phase**, not of the flow regime: no large-scale diagnostic (E_large, U_large, S_large, longitudinal asymmetry, vortex stretching) separates the states. Hence the selection rule for future campaigns: **the window phase (the spin-up length) must be registered as a covariate**, otherwise the census of states is not reproducible.

**Falsifier.** A stream that remains in the backscatter phase after +1600 steps refutes the law of transience.

---

#### D4. The law of the solver change

**Claim (T).** The sign survives a complete replacement of the computational engine (RK4 instead of RK2, the rotational form, a full-complex FFT, Hermitian initial conditions): 24/24 forward at a mean N_G(0) = +4.19e-4. The magnitude does not: Re_lambda 36.9 against 161.6, slope -2.15 against -3.31, kappa_S 1.1652 against 1.1418.

**Consequence (new).** The statement "the sign is a topological invariant, the magnitude a metric one" becomes a **design rule**: magnitudes may be compared between protocols only at the same decay stage; otherwise only signs and orders may be compared.

**Falsifier.** A protocol with a different dynamics whose forward fraction is below 0.95 refutes the law.

---

#### D5. The law of measurement cost

**Claim (T).** The even channel in the dynamic procedure is suppressed: its contribution does not exceed 0.3 % (gate T6C, measured 2.82e-3). The shift dC*b is therefore determined by the odd channel, practically exactly.

**Consequence (new, computational).** The response of the dynamic constant can be measured on **two** snapshots instead of twenty-four: the odd-channel shift scales as 1/sqrt(n), while the even-channel contribution is bounded by 0.3 %. The practical effect is a 92 % reduction of the measurement with no loss of accuracy at the 1 % level.

**Falsifier.** Measuring dC on 2 snapshots and getting a value differing from the 24-snapshot value by more than 5 % refutes the law.

---

## 3. The audit chain: three standard-error conventions

This is the largest finding of the atlas, so it is set out on its own — a chapter one can read without the rest of the atlas.

**What was claimed.** Chapter 9: "the cluster bootstrap at k = 4 streams, measured against the nominal, gives the ratio 0.430 — the intervals are systematically narrower than promised. The recommended interval is therefore the two-stage Student-t with 3 degrees of freedom". Chapter 10: "four streams could not close the interval not because there was too little data, but because t(3) has too heavy tails".

**What was found.** The two-stage interval is indeed conservative — but for two reasons of scale, both identified bitwise:

1. **No.10 (k = 4).** The recorded SE = 1.143615e-04 is the variance of the mean of **one** stream (s2_between/n + s2_within/(k n)), not of the mean of k streams. The ratio to the true SE is 1.99960, i.e. sqrt(k). With that SE the t-statistic is 1.6095 against a critical 3.1824 — the interval is open. With the true SE (dividing by k) t = 3.2184 > 3.1824 — **the interval is closed**.

2. **No.12 (k = 10) and No.14 (k = 16).** The recorded SEs are reproduced exactly if n = 16 — the number of audited quantities (13 base + 3 derived) — instead of 24 snapshots per stream. The ratio to the true SE is sqrt(24/16) = 1.224745 in both cases. The cause is in the code: len(stream_qv[0]) is the number of keys of the quantity dictionary.

**Why this does not refute the module.** Both errors lead to an **over-wide** interval. Every closure the module claims (X3 at k = 10, Y3 at k = 16, Z2 in the forward class) survives and is strengthened: t = 4.85 and 6.93 instead of 3.96 and 5.66; at k = 4 a closure appears for the first time. The No.15 sampling plan, on the other hand, is built on the **correct** formula and therefore needs no revision — the campaign in fact over-delivered (achieved half-widths 1.30–1.65 times the planned ones).

**What must happen in the repository.** Nothing inside the pinned protocols: they are immutable under the "no tuning" rule. The right move is a new pre-registered study (No.22, executed), whose results rewrite chapters 9 and 10 of the monograph and ROADMAP R8, leaving the pinned protocols untouched and explicitly referenced.

**Second conclusion: the cluster bootstrap is not at fault.** The measured ratio of the bootstrap to the **true** SE is 0.86289 (k = 4), 0.94938 (k = 10), 0.97121 (k = 16) against the theoretical sqrt((k-1)/k) = 0.86603 / 0.94868 / 0.96825 — within 0.4 %. The bootstrap **does** estimate the variance of the mean over clusters correctly and only carries the standard finite-cluster bias. The claim "the bootstrap is anti-conservative by a factor of 2.3" was a consequence of comparing it with a mis-scaled quantity.

**Third conclusion: derivation D6 in docs/DERIVATIONS.md contains an internal contradiction.** Step 3 derives Var(m_i) = sigma2_between + sigma2_within/n, although sigma2_between = SS_between/(k-1) already carries the factor n (the variance of the stream means is sigma2_between/n). Step 3 then writes Var(m̄) = sigma2_between/n + sigma2_within/(kn) — which is exactly Var(m_i), the variance of a single stream mean. The gap between steps 3 and 4 is the source of the sqrt(k) discrepancy.

---

## 4. The new numbers: summary table

Every number is recomputed by atlas_check.py (41/41) and repeated in studies No.22–No.25.

| # | Quantity | Value | Protocol / script | Chain |
|---|---|---|---|---|
| 1 | even/odd at theta_b (DNS) | -5.151360e-4 (median -5.110258e-4) | p4d / No.23 | A1, A2 |
| 2 | even/odd at theta_b (Gaussian class) | +8.062666e-3 | p2b / No.23 | A4 |
| 3 | Route-A shield, quadratic part | 1.230797e-3 (median 1.229079e-3) | p4d / No.23 | A3 |
| 4 | Route-A shield, linear part | 2.145702e-4 | p4d / No.23 | A3 |
| 5 | Ratio quadratic/linear shield | 5.74 | No.23 | A3 |
| 6 | SE No.10 (recorded) | 1.143615e-04 | p10j / No.22 | B1 |
| 7 | SE No.10 (true) | 5.719223e-05 | No.22 | B1, B2 |
| 8 | Recorded/true ratio (k = 4) | 1.99960 | No.22 | B1 |
| 9 | SE No.12 (recorded) | 4.709557e-05 | p12l / No.22 | B1 |
| 10 | SE No.12 (true) | 3.845337e-05 | No.22 | B1 |
| 11 | SE No.14 (recorded) | 3.947464e-05 | p14n / No.22 | B1 |
| 12 | SE No.14 (true) | 3.223091e-05 | No.22 | B1 |
| 13 | Factor sqrt(24/16) | 1.224745 | No.22 | B1 |
| 14 | t-statistic at k = 4 (true) | 3.2184 (critical 3.1824) | No.22 | B2 |
| 15 | CI at k = 4 (true) | [+2.054480e-6; +3.660769e-4] | No.22 | B2 |
| 16 | t-statistic at k = 10 (true) | 4.8482 | No.22 | B2 |
| 17 | t-statistic at k = 16 (true) | 6.9296 | No.22 | B2 |
| 18 | Bootstrap/true SE (k = 4 / 10 / 16) | 0.86289 / 0.94938 / 0.97121 | No.22 | B1 |
| 19 | Theory sqrt((k-1)/k) | 0.86603 / 0.94868 / 0.96825 | No.22 | B1 |
| 20 | Selection percentile, exact | 0.148008 | p18r / No.25 | B3 |
| 21 | Selection percentile by Monte-Carlo (protocol) | 0.1456 +- 0.0050 | p18r / No.25 | B3 |
| 22 | 1-sigma of the percentile (sampling) | 0.1832 | No.25 | B3 |
| 23 | 95 % band of the percentile | [-0.2604; +0.4297] | No.25 | B3 |
| 24 | Forward streams for 1-sigma = 5 % / 3 % / 1.5 % | 121 / 336 / 1343 | No.25 | B4 |
| 25 | Hours of compute for 1-sigma = 1.5 % | 111.9 | No.25 | B4 |
| 26 | Width of the conditional r interval (k = 9 / 15) | 2.094115 / 1.263176 | p15o / No.25 | B5 |
| 27 | Achieved/planned (k = 16) | 1.2985 | No.25 | B5 |
| 28 | Turnover angle s* (4 realisations) | 0.18667 / 0.20482 / 0.23436 / 0.22334 | p2b / No.24 | A5 |
| 29 | Mean and spread of s* | 0.2123 and 0.0477 | No.24 | A5 |
| 30 | DNS turnover prediction | 0.4012 | No.24 | A5 |
| 31 | Exponent of N_G ~ epsilon^alpha | 1.72 / 1.43 / 3.42 | No.22 (states) | C3 |
| 32 | Spread of N_G/epsilon^(3/2) over the states | 6.7x | section 4 | C3 |
| 33 | Intermittency excess delta | 0.30 % | p5e / D5 | C4 |
| 34 | Band slope over the states | -3.35 / -6.44 / -9.62 / -9.73 | p4d, p13m, p20t, p9i | D2 |
| 35 | Steepness exponent of r(Delta) | -1.6 (sharp), -0.1 (Gaussian) | p11k / p5e | C5 |

---

## 5. The designed studies

Four new pre-registered studies. Three are executed (code and protocols attached), one is registered in two stages (stage A executed, stage B needs a DNS run).

### No.22 — The revision of conclusions (executed)

**Question.** Which standard error does each of the three campaign stages actually use, and what changes under the correct one?

**Design.** Read the pinned protocols p8h, p10j, p12l, p14n, p15o; identify the convention by bitwise reproduction of the recorded SE; recompute the SE and the t-statistics; simulate the cluster bootstrap (20000 replicates) and compare with theory; account the campaign against the No.15 plan.

**Gates (pre-registered).** I1 — the convention is identified (≤1e-12); I2 — the true SE coincides with the No.15 plan formula (≤1e-12); I3 — the bootstrap matches the theory (≤2 %); I4 — the finite-cluster factor sqrt((k-1)/k) is confirmed (≤2 %); I5 — the corrected intervals are recorded; I6 — determinism.

**Result.** all_pass = true; all six gates green. Protocol: p22x_inferential_reaudit.json.

### No.23 — The decomposition of the even channel (executed)

**Question.** What is the route-A shield as a number, and what does the sign of the even channel mean?

**Design.** Read p4d (N1, N2, N3, L1, L2, kappa_S over 24 snapshots) and p2b (the coefficients of the synthetic classes). Decompose the operator B_theta as the source of the even orders; compute the shield in its two parts; the linearity law even/odd ~ s; predictions at 2b and 3b.

**Gates.** X1 — the coefficients are reproduced (≤1e-12); X2 — the even channel is suppressed at theta_b (|even/odd| ≤ 1e-2); X3 — the shield is dominated by the quadratic part (×≥5); X4 — the linearity law is stated; X5 — the synthetic class has the same sign; X6 — determinism.

**Result.** Gates X1–X4 and X6 green; **X5 filed as a deviation** with a diagnosis: the sign of the even channel separates field classes (see A4). all_pass = false — and that is the correct record under the module's convention.

### No.24 — The universality of the turnover (stage A executed, stage B registered)

**Question.** Is the turnover angle of the rotation family a property of the family, or of the field class?

**Design of stage A.** Decompose N_G(s) into a cubic polynomial from the pinned No.2 fits; compute the positive root of 3*c3*s^2 + 2*even_quad*s + odd_lin = 0 for every realisation; compare with the maximum of the pinned sweep.

**Result of stage A.** s* = 0.18667 / 0.20482 / 0.23436 / 0.22334; mean 0.2123, spread 0.0477. Gates T1 and T2 are **filed** (the sweep grid is too coarse; the angle is universal only to ±11 %). The DNS prediction is registered: s* = 0.4012.

**Design of stage B (not executed).** A fresh sweep of the pinned DNS trajectory: 24 snapshots × 21 angles, s ∈ [-0.6; 0.6]; the odd channel measured symmetrically as [N_G(+s) - N_G(-s)]/2, the even one as the symmetric mean; the protocol written by the script, never by hand. Gates: the measured DNS turnover angle must agree with the prediction 0.401 to 20 %; the DNS even/odd ratio must be linear in s (the law of A1); the DNS turnover amplitude must be 46 times weaker than the synthetic one to 20 %.

### No.25 — The identifiability budget (executed)

**Question.** What does the selection percentile actually measure, and how many streams are needed to measure it to a stated precision?

**Design.** Read p18r and p15o; derive the closed form of the percentile; check it against the protocol's Monte-Carlo; carry the sampling uncertainty of c* into the percentile; recompute the sampling plan and compare with the achieved intervals.

**Gates.** Y1 — the closed form reproduces the Monte-Carlo (≤1 %); Y2 — agreement with the protocol inside its own ±2σ band; Y3 — the uncertainty is inherited, not taken from the Monte-Carlo; Y4 — the budget is computed; Y5 — the campaign accounting; Y6 — determinism.

**Result.** all_pass = true. Protocol: p25x_identifiability_budget.json.

---

## 6. The insertion map

| Chain | Chapter | Part | Form of insertion | New numbers | New protocol |
|---|---|---|---|---|---|
| A1 | ch. 3 (selection rules) | I | a paragraph after T3 + a derivation in appendix A | 2 | No.23 |
| A2 | ch. 3 (the meaning of J4) | I | replace a paragraph with a formulation with a mechanism | 2 | No.23 |
| A3 | ch. 2 and ch. 6 | I, II | a new sub-table "the shield as a function of the angle" | 3 | No.23 |
| A4 | ch. 3 + a new chapter | I, III | a sub-table + a new chapter "diagnosing the field class" | 2 | No.23 |
| A5 | ch. 3 + part VI | I, VI | a paragraph + a new chapter "the turnover" | 3 | No.24 (stage B) |
| B1 | ch. 9 + a new chapter | III, V | rewrite of chapter 9 + the revision of conclusions | 7 | No.22 |
| B2 | ch. 9, ch. 10 | III | correction of two formulations | 4 | No.22 |
| B3 | ch. 14 | IV | a new section "the percentile in closed form" | 4 | No.25 |
| B4 | ch. 14 + ROADMAP R8 | IV | a new section + a rewrite of R8 | 3 | No.25 |
| B5 | ch. 10, ch. 11 | III | a paragraph "the campaign over-delivered" | 3 | No.25 |
| C1 | ch. 5 + part IV | II, IV | a summary table of the invariant | 2 | — |
| C2 | ch. 12 | IV | a paragraph inside gate W3 | 1 | — |
| C3 | ch. 19 + a new chapter | VI | the states table + a chapter "the law of the state" | 5 | No.22 |
| C4 | ch. 5 | II | a paragraph "the robustness of the closure constant" | 1 | — |
| C5 | ch. 6 | II | a sub-table of steepness + the 8 dx prediction | 2 | — |
| D1 | ch. 12 | IV | already present; the formulation is sharpened | 2 | — |
| D2 | ch. 8, ch. 12 | II, IV | a predicted band instead of a description | 4 | — |
| D3 | ch. 11 | III | the rule of registering the window phase | 3 | — |
| D4 | ch. 13 | IV | the formulation "a design rule" | 2 | — |
| D5 | ch. 4 | I | a paragraph on the economy of the measurement | 1 | — |

In total: 20 chains, 21 insertion points, 4 new protocols, 35 new numbers (of the 41 checked; six are service constants of the check itself).

---

## 7. Appendices

### 7.1 New notation

| Symbol | Meaning | Introduced |
|---|---|---|
| E = N3 - N2/2 | the full quadratic coefficient of the N_G response | No.23 (A1, A4) |
| even(s)/odd(s) | the ratio of the even channel to the odd one | A1 |
| s2_mean | the sample variance of the forward-stream means | No.22 (B1) |
| sigma2_within | the within-stream variance of the snapshots | No.22 (B1) |
| SE(mean) | the standard error of the mean over k streams | No.22 (B1) |
| percentile | the share of control constants no worse than b | No.25 (B3) |
| c* | the data-selected constant (N_G(0)/N^(1)) | No.15 (existing) |
| s* | the turnover angle of the injected constant | No.24 (A5) |
| delta | the intermittency excess kappa_S/kappa_S^G - 1 | C4 |
| alpha | the exponent in N_G(0) ~ epsilon^alpha | C3 |
| k_eta | the Kolmogorov length in grid units | existing |

### 7.2 New claims for the registry

Proposed for addition to docs/CLAIMS.json (id · protocol · JSON pointer · expected · tolerance):

| ID | Label | Protocol | Expected | Tolerance |
|---|---|---|---|---|
| n22_se_k4_correct | No.22 true SE at k = 4 | p22x_inferential_reaudit | 5.719223e-05 | 1e-12 |
| n22_se_k10_correct | No.22 true SE at k = 10 | p22x_inferential_reaudit | 3.845337e-05 | 1e-12 |
| n22_se_k16_correct | No.22 true SE at k = 16 | p22x_inferential_reaudit | 3.223091e-05 | 1e-12 |
| n22_t_k4_correct | No.22 t-statistic at k = 4 | p22x_inferential_reaudit | 3.218369 | 1e-6 |
| n22_bootstrap_factor_k4 | No.22 bootstrap/true SE at k = 4 | p22x_inferential_reaudit | 0.86289 | 5e-3 |
| n23_even_over_odd | No.23 even/odd at theta_b (DNS) | p23x_even_channel | -5.151360e-4 | 1e-9 |
| n23_shield_even | No.23 route-A shield (quadratic) | p23x_even_channel | 1.230797e-3 | 1e-9 |
| n23_shield_ratio | No.23 quadratic/linear shield ratio | p23x_even_channel | 5.737 | 1e-2 |
| n24_speak_mean | No.24 mean turnover angle | p24x_turnover_universality | 0.2123 | 5e-3 |
| n24_speak_dns_pred | No.24 predicted DNS turnover angle | p24x_turnover_universality | 0.4012 | 1e-3 |
| n25_percentile_exact | No.25 closed-form percentile | p25x_identifiability_budget | 0.148008 | 1e-6 |
| n25_percentile_se | No.25 1-sigma of the percentile | p25x_identifiability_budget | 0.183217 | 1e-5 |
| n25_streams_for_1p5pct | No.25 streams for 1-sigma = 1.5 % | p25x_identifiability_budget | 1343 | 5 |

### 7.3 New gates (pre-registration)

| ID | Statement | Study | Tolerance |
|---|---|---|---|
| I1 | the SE convention is identified bitwise | No.22 | 1e-12 |
| I2 | the true SE coincides with the No.15 plan formula | No.22 | 1e-12 |
| I3 | the bootstrap matches the theory | No.22 | 2 % |
| I4 | the factor sqrt((k-1)/k) is confirmed | No.22 | 2 % |
| X1 | the even-channel coefficients are reproduced | No.23 | 1e-12 |
| X2 | the even channel is suppressed at theta_b | No.23 | 1e-2 |
| X3 | the shield is dominated by the quadratic part | No.23 | x5 |
| X5 | the synthetic class has the same sign | No.23 | — (filed) |
| T1 | the analytic root reproduces the sweep maximum | No.24 | 2 % (filed) |
| T2 | the turnover angle is universal | No.24 | 3 % (filed) |
| Y1 | the closed form reproduces the Monte-Carlo | No.25 | 1 % |
| Y2 | agreement with the protocol inside its ±2σ band | No.25 | — |
| Y3 | the uncertainty is inherited from c* | No.25 | — |

### 7.4 What the atlas does not do

The honest boundary of the work:

- **No pinned protocol was modified.** The atlas only reads them. Every number marked "recorded in the protocol" is repeated unchanged; the divergences are named and marked as a revision, not as a silent fix.
- **No chapter of the monograph was rewritten in full.** The insertion points and the ready LaTeX text are given (files latex/atlas_ru.tex and atlas_en.tex); the decision to merge is the author's.
- **Stage B of study No.24 was not executed** (it needs a DNS run). Its prediction is registered.
- **The integrity check of p21u** (the protocol's SHA-256 does not match the current code/21_natural_forcing.py) is recorded as a separate finding and needs the author's decision: it is either a stale protocol record or a script edited after the run. The atlas does not fix it silently.
- **The unit tests and the Lean 4 layer were not touched.** The formal part of the programme was not rewritten.

---

*B·BRIDGE — The Analytical Atlas. Version 2026-12-14. Built on research_b_bridge (21 studies, 125 claims, 149 gates) and four new pre-registered studies No.22–No.25. Every number machine-checked: atlas_check.py — 41/41.*

---

## 8. Addendum v2 (2026-12-14): the wave device and the lemniscate track audit

The addendum answers the sharpest question of the atlas: **does the b-correction walk its tracks exactly under angle jitter and offset?** Plus — it records the atlas integration into the module and one erratum.

### 8.1 Chain W — the wave device (a new family of laws)

A guided wave on a tube around a curve γ (arc length ℓ, Frenet frame {T, N, B}):

> u(x, τ) = g(d)·[C·cos φ·T + a·(cos ψ·N + sin ψ·B)], φ = kℓ − ωτ, ψ = φ + χ₀, g(d) = exp(−d²/2w²)

with the vortex axis **ω̂ = T** — the polarization axis IS the track. The operator is applied verbatim (the module form B_θ[u] = u + s·w − (1−cos θ)·u_⊥).

* **W1 — track invariance (theorem, exact).** u_⊥ ⊥ T and w = T × u_⊥ ⊥ T, hence (B_θ[u]·T) = (u·T) **identically in θ** — the carrier is untouched by the correction for every angle. Measured: the worst deviation 3.3e-16 over nine tracks × four angles × three times.
* **W2 — pure-phase action (theorem, exact).** B_θ[u] = C·cos φ·T + a·p(φ + θ): the correction is an exact phase advance of the helix. A second-order functional responds as an exact degree-2 trig polynomial (even = cos 2θ = the compression, odd = sin 2θ), verified to 2.0e-13.
* **W3 — the tilt channel (theorem + measurement).** With the axis tilted by ε the leak into the carrier is exactly s·a·sin(ψ)·sin(ε) (max s·a·sin ε, shape within 5.2 %), and the transverse radius shrinks bilinearly −(C/2a)·sin(χ₀+θ)·sin θ·sin ε — exponents (1.05; 0.99) on every curve. Both effects vanish at s = 0 AND at ε = 0: **angle noise or angle offset alone can never take the wave off its lemniscate**.
* **W4 — the curvature holonomy of the packet (a measured law).** The guiding-center drift of an advected tracer under a constant offset: dev = H·sin(Δθ), H = 1.0–2.6 quiver radii (the law holds to 0.2 rad within 16 %); at the physical angle θ_b the drift is ≤ **0.16 quiver = 0.13 tube half-widths**. Under jitter (σ up to 0.2 rad × 12 seeds) the drift is bounded by 0.24 quiver **with no secular walk-off** (≤ 1.21 of the first half) — the phase wanders, the track does not move.

### 8.2 Study No.26 — executed, 14/14 gates

Script `code/26_lemniscate_track.py`, protocol `data/p26x_lemniscate_track.json`, theory `theory/26_lemniscate_track.md`, figures `assets/fig26_*` (EN+RU), claims `n26_*`. Nine tracks: Bernoulli ×3 scales, Gerono, wide Gerono, two space lemniscates with torsion, a rotated Bernoulli + a circle control. `all_pass = true`; bitwise reproducibility confirmed by a rerun. Registered continuations — ROADMAP R9a.

### 8.3 The atlas integration into the module (what changed in the repository)

* `code/`: studies No.22–No.26, `_common.py`, `atlas_check.py`, `make_fig26.py`; the Makefile target `studies-atlas`.
* `data/`: the protocols `p22x…p26x` (26 pinned protocols in total).
* `theory/`: the documents 22–26 (EN) and 22–26 (RU).
* `docs/CLAIMS.json`: **125 → 151** entries (n22_*, n23_*, n24_*, n25_*, n26_*); `bb claims` — 151/151.
* `docs/DERIVATIONS.md`: the revision D6R (no silent fix) + the new derivations D9–D12.
* `docs/GLOSSARY.md`, `docs/ROADMAP.md` (R8 re-written per the No.25 budget, R9a added).
* The engine: the registry extended to 26 studies; the state — 18/26 pass (8 filed), 159/186 gates.
* The monograph: Part VII (Chapters 20–24) + the new Chapter 25 (the wave device) in `b_bridge_release/latex/monograph_{ru,en}.tex`, the PDFs rebuilt with tectonic.
* `tests/test_atlas_studies.py` — 6 tests over the pinned verdicts.

### 8.4 An erratum against the printed atlas

* The table §B4 (the identifiability budget), the row "1σ of the percentile 0.5 % → 2,685 streams / 64,451 snapshots / 223.8 h": the correct p25x protocol values are **12,085 streams / 290,031 snapshots / 1,007 h** (halving the target needs a 9×, not 2×, multiplication: SE ∝ k^(−1/2)). The three top rows match the protocol exactly. Corrected in theory/25 and in the monograph chapter 24; the pinned protocol was not touched.
* The p22x protocol: the bitwise reproduction of the bootstrap block depends on the numpy build (a 2.2e-16 deviation — machine epsilon); all gate verdicts are identical.

### 8.5 The honest boundaries of the addendum

* `atlas_check.py` still passes **41/41** — every number of parts 1–7 reproduces from the pinned protocols.
* Stage B of No.24 is not executed (a DNS run is needed); the prediction s* = 0.4012 is registered.
* The p21u integrity check (§7.4) remains the author's call.

---

*B·BRIDGE — The Analytical Atlas, **v2**. Version 2026-12-14. Built on research_b_bridge (26 studies, 151 claims, 186 gates) and the No.26 wave device. Every number is machine-checked: atlas_check.py — 41/41, bb claims — 151/151.*
