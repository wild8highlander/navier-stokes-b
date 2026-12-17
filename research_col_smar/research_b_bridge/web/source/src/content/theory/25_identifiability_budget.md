# 25 — the identifiability budget: the selection percentile in closed form, its honest uncertainty, and the true cost of measuring it

> Protocol: `data/p25x_identifiability_budget.json`; script:
> `code/25_identifiability_budget.py`. Companion: atlas chains B3–B5, the
> pinned protocols `p18r` (control constants) and `p15o` (conditional r),
> monograph chapter 14 and ROADMAP R8.

## 1. The question

№18 measured a **selection percentile** — the share of control constants
on [0, 3b] that are no worse than the pinned b under the tolerance
|r(c) − 1| ≤ |r(b) − 1| — by Monte-Carlo (0.6715 ± 0.0066). Two questions
had never been asked: is the Monte-Carlo estimator hiding an exact closed
form, and **what is the honest uncertainty** of the percentile once the
sampling error of the data-derived c* is propagated into it?

## 2. The closed form (chain B3)

The admissible set is {c ∈ [0, 3b] : |c/c* − 1| ≤ |b/c* − 1|} — the band
[min(b, 2c* − b), max(b, 2c* − b)] intersected with [0, 3b] — and at
c* ≥ 2b it **saturates** at [b, 3b]:

    percentile = 2/3 = 0.666667   (exact),

with c* = 0.5145218877510497 = 8.25·b ≥ 2b (r(b) = b/c* = 0.1212) from
p18r. The closed form reproduces the protocol's Monte-Carlo 0.6715
inside its own ±2σ band (gap 0.0048 against ±0.0066) — gates Y1, Y2
green. No Monte-Carlo is needed; 20,001 uniform grid points reproduce
the exact value (the falsifier of the chain).

## 3. The honest uncertainty (the main result)

In the saturated regime the percentile inherits **no sampling error from
c***: the band [b, 3b] covers the whole conditional range of c*. The
conditional interval of r at k = 10 is [+0.1164; +0.1267] with SE(r) =
0.0022880, so SE(c*) = 0.0097 (c* = 8.25·b ± 0.16·b) — and the saturation
edge r = 0.5, where c* = 2b and the band would stop saturating, sits
**163σ** above the measured conditional band:

    1σ(percentile) = 0   (exactly),

against the Monte-Carlo half-width ±0.0066 — the residual band measures
the grid discretisation of the estimator, not the data. The honest
printed statement (chain B3): **the number 2/3 is not a measurement of
the specialness of b; it is a measurement of the width of the tolerance —
the data identify the scale c*, not a special value of the pinned
geometric constant.** That is not a weakness of the measurement but its
result, and it is printed exactly that way.

## 4. The budget (chain B4)

Since σ(percentile) = 0, more streams do not sharpen the percentile.
The precision axis is the response ratio r = b/c* — the scale:
SE(r) ∝ k^(−1/2) (measured SE(r) = 0.0022880 at k = 10, relative 1.9 %),
so a target relative precision on r converts into a **number of forward
streams**:

| target relative SE of r | streams needed | snapshots | hours (6 streams / 30 min) |
|---|---|---|---|
| 5 % | 1.3 — already met at k = 10 | 31 | 0.1 |
| 3 % | 3.6 | 85 | 0.3 |
| 1.5 % | 14.2 | 342 | 1.2 |
| 0.5 % | 128.2 | 3,077 | 10.7 |

**Reading.** Identifiability is an established fact: the percentile is
saturated at 2/3 and its value is not sharpened by more streams. The
axis that sharpens is the scale r = b/c*: 1.5 %-precision costs about 14
forward streams — of the order of 1.2 hours of compute on the same
engine; 0.5 % costs about 128 streams (≈ 10.7 h). That is the honest
price of the question "how precisely is the scale measured".

## 5. The interval-compression law and the campaign accounting (chain B5)

The conditional interval width shrinks with the number of streams
(SE ∝ k^(−1/2), the t-quantile on top): measured widths 0.0103515 at
k = 10 and 0.0083025 at k = 16 — the width exponent in k is −0.32, the
SE exponent −1/2 within the sampling noise. The №15 sampling plan used
the correct grand-mean formula, and the campaign **over-delivered** it:
the achieved half-widths are ×1.644 (k = 10) and ×1.588 (k = 16) the
planned 1.260852e-05. The plan needs no revision.

## 6. Gates

| gate | band | verdict |
|---|---|---|
| Y1 closed form reproduces Monte-Carlo | ≤ 1 % | ✅ |
| Y2 agreement with the protocol within its own ±2σ band | ±2σ of p18r | ✅ |
| Y3 percentile saturated over the conditional band | structural | ✅ |
| Y4 budget computed | structural | ✅ |
| Y5 campaign accounting | structural | ✅ (×1.644 / ×1.588) |
| Y6 determinism | rerun bitwise | ✅ |

`all_pass = true`. Protocol: `p25x_identifiability_budget.json`.
