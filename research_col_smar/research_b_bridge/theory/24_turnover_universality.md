# 24 — the turnover universality: the balance angle is the root of a quadratic equation

> Protocol: `data/p24x_turnover_universality.json`; script:
> `code/24_turnover_universality.py`. Companion: atlas chain A5, the
> pinned protocol `p2b` (the four synthetic realizations and their fixed
> №2 fits), the glossary constant c3 = −0.432/46, monograph chapters 3
> and the new part-VI chapter on the turnover. **Stage B (the DNS sweep)
> is registered, not executed — it needs a fresh DNS run.**

## 1. The question

№2 fitted N_G(s) on the synthetic realizations with a cubic polynomial
(even_const + odd_lin·s + even_quad·s² + odd_cubic·s³). If the fit is the
response, then the **turnover angle** s* — where the injected constant
C_s^B(s) stops growing and turns over — is the positive root of

    3·odd_cubic·s² + 2·even_quad·s + odd_lin = 0,

an **analytic quantity**, not the maximum of a coarse sweep. The study
asks: does the analytic root reproduce the sweep maximum (gate T1), and
is the angle universal across realizations (gate T2)?

## 2. Stage A — executed (pure function of p2b)

| realization | analytic s* | sweep maximum | rel dev |
|---|---|---|---|
| coherent_r0 | 0.18667 | 0.18714 | 0.25 % |
| coherent_r1 | 0.20482 | 0.18714 | 9.45 % |
| gauss_r0 | 0.23436 | 0.25 | 6.26 % |
| gauss_r1 | 0.22334 | 0.25 | 10.67 % |

Mean **0.2123**, spread **0.0477** (±11 %). The sweep maxima sit on grid
nodes (3b = 0.18714 and the node 0.25): the sweep maximum is the grid
maximum, not the true peak.

**Both gates filed:**

* **T1 failed (tolerance 2 %):** the pinned sweep grid {b, 2b, 3b, 0.15,
  0.25} is too coarse to resolve the peak — three of the four roots lie
  between grid nodes, so the sweep maximum cannot reproduce the analytic
  root. The law is not contradicted; the measurement is under-resolved.
* **T2 failed (tolerance 3 %):** the actual spread is 4.77e-02 — the
  angle is a property of the rotation family only to ±11 %. What is
  sharply class-dependent is the **amplitude** of the turnover, not its
  position.

**The registered prediction (the falsifiable output).** For the DNS
ensemble (N1 = 8.346610e-04, E = +5.655567e-04, c3 = −0.432/46 =
−9.391304e-03 from the glossary w³-turnover) the positive root gives

    s*(DNS) = 0.193  (registered 2026-12-14).

Stage B (pre-registered design, not executed): a fresh sweep of the
pinned DNS trajectory, 24 snapshots × 21 angles, s ∈ [−0.6; 0.6], the odd
channel measured symmetrically as [N_G(+s) − N_G(−s)]/2, the even as the
symmetric average; protocol written by the script, never by hand. Gates:
the measured DNS angle must match the prediction 0.193 within 20 %;
even/odd must be linear in s (the operator law of №23); the DNS turnover
amplitude must be ~46× weaker than the synthetic one within 20 %.

## 3. Gates

| gate | band | verdict |
|---|---|---|
| T1 analytic root reproduces the sweep maximum | ≤ 2 % | ❌ **filed** (grid too coarse) |
| T2 the angle is universal across realizations | ≤ 3 % | ❌ **filed** (spread 4.77e-02; amplitude is the class-dependent part) |
| T3 cubic coefficient reproduced from the pinned fits | ≤ 1e-12 | ✅ |
| T4 DNS prediction registered | structural | ✅ (s* = 0.193) |
| T5 determinism | rerun bitwise | ✅ |

`all_pass = false` (two registered deviations). Protocol:
`p24x_turnover_universality.json`.
