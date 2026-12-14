# 25 — the identifiability budget: the selection percentile in closed form, its honest uncertainty, and the true cost of measuring it

> Protocol: `data/p25x_identifiability_budget.json`; script:
> `code/25_identifiability_budget.py`. Companion: atlas chains B3–B5, the
> pinned protocols `p18r` (control constants) and `p15o` (conditional r),
> monograph chapter 14 and ROADMAP R8.

## 1. The question

№18 measured a **selection percentile** — the share of control constants
on [0, 3b] that are no worse than the pinned b under the tolerance
|r(c) − 1| ≤ |r(b) − 1| — by Monte-Carlo (0.1456 ± 0.0050). Two questions
had never been asked: is the Monte-Carlo estimator hiding an exact closed
form, and **what is the honest uncertainty** of the percentile once the
sampling error of the data-derived c* is propagated into it?

## 2. The closed form (chain B3)

The admissible set is {c ∈ [0, 3b] : |c/c* − 1| ≤ |b/c* − 1|} =
[(2 − b/c*)·c*, b] — the upper end is exactly b by construction — so

    percentile = 2·(b − c*)/(3·b) = 0.148008  (exact),

with c* = 0.0485318 from p18r. The closed form reproduces the protocol's
Monte-Carlo 0.1456 inside its own ±2σ band (0.00499) — gate Y1, Y2 green.
No Monte-Carlo is needed; 20,001 uniform grid points reproduce the exact
value (the falsifier of the chain).

## 3. The honest uncertainty (the main result)

The percentile inherits the **sampling** uncertainty of c*, not the
Monte-Carlo error of the estimator. With SE(r) = 0.454057 from the p15o
conditional interval: SE(c*) = b·SE(r)/r(b)² = 1.714392e-02, hence

    1σ(percentile) = 2·SE(c*)/(3b) = 0.18322   (18.3 %),

against the protocol band ±0.0050 (0.5 %) — the Monte-Carlo band was
**37× too narrow**, because it measured the estimator, not the datum.
The 95 % band computed from the conditional interval r ∈ [+0.719; +2.813]
is

    percentile ∈ [−0.2604; +0.4297],

which contains both "b maximally specific" (0) and "b unremarkable"
(0.43). The honest printed statement is: **the data do not yet distinguish
the pinned geometric constant from the best-fit control** — that is the
result, not a weakness (chain B3).

## 4. The budget (chain B4)

SE(r) ∝ k^(−1/2), so 1σ(percentile) ∝ k^(−1/2) and a target precision
converts into a **number of forward streams**:

| target 1σ(percentile) | streams needed | snapshots | hours (6 streams / 30 min) |
|---|---|---|---|
| 5 % | 121 | 2,900 | 10.1 |
| 3 % | 336 | 8,056 | 28.0 |
| 1.5 % | 1,343 | 32,226 | 111.9 |
| 0.5 % | **12,085** | **290,031** | 1,007.1 |

**Erratum against the atlas printing.** The atlas table (§B4) printed
"0.5 % → 2,685 streams / 64,451 snapshots / 223.8 h"; the correct
protocol values are the ones above — the halving of the target needs a
**9×**, not 2×, multiplication of the stream count (SE ∝ k^(−1/2)). The
three top rows match the protocol exactly; the erratum is recorded here
and in the atlas addendum, not silently repaired.

**Reading.** R8 ("a campaign of 30–50 streams") is a compute-scale task
that leaves 1σ(percentile) at 12–9 %; precision of 1.5 % costs ~1,343
forward streams ≈ 112 hours on the same engine. That is the honest price
of the question "how special is b".

## 5. The interval-compression law and the campaign accounting (chain B5)

The conditional interval width shrinks with the number of streams (SE ∝
k^(−1/2), t-quantile on top): measured widths 2.094115 (k = 10) and
1.263176 (k = 16), width exponent −0.99. The №15 sampling plan used the
correct grand-mean formula, and the campaign **over-fulfilled** it: the
achieved half-widths are 1.644× (k = 10) and 1.299× (k = 16) the planned
6.4796e-05 — wider precisely because the recorded pooled stages carried
the wrong convention. The plan needs no revision; the recorded intervals
needed the №22 correction.

## 6. Gates

| gate | band | verdict |
|---|---|---|
| Y1 closed form reproduces Monte-Carlo | ≤ 1 % | ✅ |
| Y2 agreement with the protocol within its own ±2σ | band | ✅ |
| Y3 uncertainty inherited from c*, not Monte-Carlo | structural | ✅ |
| Y4 budget computed | structural | ✅ |
| Y5 campaign accounting | structural | ✅ (1.644× / 1.299×) |
| Y6 determinism | rerun bitwise | ✅ |

`all_pass = true`. Protocol: `p25x_identifiability_budget.json`.
