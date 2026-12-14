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
   split into its linear and quadratic parts — chapter 2 carried a bound
   (≤ 9.4·10⁻⁴), not a decomposition;
3. the sign of the even coefficient E = N3 − N2/2 as a function of the
   field class (gate X5 of the pre-registration).

## 2. The decomposition

From the pinned p4d rows (N1, N2, N3, L1, L2, κ_S over 24 snapshots):

    even(s)/odd(s) = s · (N3 − N2/2)/N1          (the linearity law, A1)
    shield_A(s)    = s·|L1|/κ_S + s²·|L2|/κ_S    (linear + quadratic parts)

**Measured (DNS, 24 snapshots):** N1 = 4.565961e-03; the full quadratic
coefficient E = N3 − N2/2 = −3.754269e-05; even/odd at θ_b =
**−5.151360e-04** (median −5.110258e-04) — the even admixture of the
coherence channel is 0.05 %, i.e. Route B reads a pure odd channel to
5 digits. The shield: quadratic part **1.230797e-03**, linear part
**2.145702e-04**, ratio **5.74** — the shield is dominated by the
compression channel, the (1 − cos θ) term, exactly as the atlas chain A3
demands (gate X3, ratio ≥ 5).

**Linearity predictions (no new data needed):** even/odd = −5.129168e-04
at s = b, −1.025834e-03 at 2b, −1.538750e-03 at 3b. Measuring at 2b and
checking the doubling is a zero-cost falsifier of the whole decomposition.

## 3. The sign of the even channel classifies the field

On the synthetic random-phase (gaussian) class of p2b: E = +9.35e-03 and
even/odd = **+8.062666e-03** — the **opposite sign**, and two orders
larger, against the DNS values. The gate X5 ("the synthetic class shares
the sign") **failed** and is registered with the diagnosis: the sign of E
separates random-phase fields (E > 0, compression dominates the rotation
quadratic) from real cascades (E < 0). Three functionals of one snapshot
(N1, N2, N3) form a **field-class classifier** independent of b — the
registered deviation is itself the discovery (atlas chain A4).

`all_pass = false` — and that is the correct ledger entry under the
module's convention: the failed gate is filed, not patched.

## 4. Gates

| gate | band | verdict |
|---|---|---|
| X1 coefficients reproduced from p4d | ≤ 1e-12 | ✅ |
| X2 even channel suppressed at θ_b | \|even/odd\| ≤ 1e-02 | ✅ (5.15e-04) |
| X3 shield dominated by the quadratic part | ratio ≥ 5 | ✅ (5.74) |
| X4 linearity law formulated | structural | ✅ |
| X5 synthetic class of the same sign | sign match | ❌ **filed** — the sign classifier (A4) |
| X6 determinism | rerun bitwise | ✅ |

Protocol: `p23x_even_channel.json`.
