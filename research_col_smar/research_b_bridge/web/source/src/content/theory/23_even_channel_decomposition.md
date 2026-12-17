# 23 — the even-channel decomposition: the Route-A shield as a number, and the sign of the even channel as a field classifier

> Protocol: `data/p23x_even_channel.json`; script:
> `code/23_even_channel_decomposition.py`. Companion: atlas chains A1–A4,
> the pinned protocols `p4d` (24-snapshot DNS ensemble) and `p2b`
> (synthetic response coefficients), monograph chapters 2, 3 and 6.

## 1. The question

The atlas chain A1 proves that the only source of **even** orders in s
inside the rotation operator B_θ is the single compression term
(1 − cos θ)·u_⊥ = (s²/2)·u_⊥ + O(s⁴). Everything else is odd in s. Three
consequences had never been measured as numbers:

1. the ratio even/odd of the response channels at the physical angle
   (the exact size of the Route-B coherence channel against its own even
   admixture — gate X2 of №4 was a bound, not a value);
2. the Route-A **shield** (the suppression of the Lilly-flux response)
   split into its linear and quadratic parts — chapter 2 carried the
   No.4 odd-part bound (5.61·10⁻⁴), not a decomposition;
3. the sign of the even coefficient E = N3 − N2/2 as a function of the
   field class (gate X5 of the pre-registration).

## 2. The decomposition

From the pinned p4d rows (N1, N2, N3, L1, L2, κ_S over 24 snapshots):

    even(s)/odd(s) = s · (N3 − N2/2)/N1          (the linearity law, A1)
    shield_A(s)    = s·|L1|/κ_S + s²·|L2|/κ_S    (linear + quadratic parts)

**Measured (DNS, 24 snapshots):** N1 = 8.346610e-04; the full quadratic
coefficient E = N3 − N2/2 = **+5.655567e-04**; even/odd at θ_b =
**+4.236646e-02** (median +4.252721e-02, snapshot range
[3.80·10⁻²; 4.74·10⁻²]) — the even admixture is 4.2 % of the odd channel
and 5.36·10⁻³ of N_G(0) itself. The shield: quadratic part
**2.686925e-03** (median 2.692256e-03, range [2.635905e-03; 2.719098e-03]),
linear part **2.004761e-03**, ratio **1.34** — the two parts of the shield
are **comparable**: neither dominates (atlas chain A3), against the
registered ×≥5 dominance band (gate X3).

**Linearity predictions (no new data needed):** even/odd = +8.453760e-02
at s = 2b and +1.268063e-01 at s = 3b — exactly twice and three times the
value at b. Measuring at 2b and checking the doubling (to 5 %) is a
zero-cost falsifier of the whole decomposition (the falsifier of chain
A1).

## 3. The sign of the even channel classifies the field

The even/odd ratio at θ_b **stratifies the field classes** (atlas chain
A4): **+4.236646e-02 on the DNS cascade** (N2 = +1.088313e-03 there),
**+8.062666e-03 on the Gaussian random-phase class** (gauss_r0 of p2b;
class mean +5.163887e-03; N2 < 0 on that realization), **−5.057207e-02
on the coherent synthetic class** (class mean) — the coherent class is
in anti-phase (even/odd < 0), the cascade and the random phase are in
phase but differ in magnitude by a factor of five. In the operator
decomposition N2 carries the compression contribution and N3 the
quadratic part of the rotation itself; how the two combine is a
**structural signature of the field class**. Three functionals of one
snapshot (N1, N2, N3) therefore form a **field-class separator**,
independent of b in form — the registered deviation is itself the
discovery. Its falsifier: a new random-phase realisation with even/odd
< 0 at θ_b, or a real snapshot with |even/odd| ≥ 1, refutes the
magnitude law of the even channel.

Gates X2, X3 and X5 are **filed with a diagnosis** (the even channel at
θ_b is 4.2·10⁻² — above the registered 1e-2 suppression band; the shield
parts are comparable, ratio 1.34 against the registered ×≥5; the
synthetic classes do not share one sign) — no threshold was changed.

`all_pass = false` — and that is the correct ledger entry under the
module's convention: the filed gates carry their diagnosis, the pinned
bands stay as registered.

## 4. Gates

| gate | band | verdict |
|---|---|---|
| X1 coefficients reproduced from p4d | ≤ 1e-12 | ✅ |
| X2 even channel suppressed at θ_b | \|even/odd\| ≤ 1e-02 | ❌ **filed** (+4.236646e-02) |
| X3 shield dominated by the quadratic part | ratio ≥ 5 | ❌ **filed** (1.34 — the parts are comparable) |
| X4 linearity law formulated | structural | ✅ |
| X5 synthetic class of the same sign | sign match | ❌ **filed** — the sign signature (A4) |
| X6 determinism | rerun bitwise | ✅ |

Protocol: `p23x_even_channel.json`.
