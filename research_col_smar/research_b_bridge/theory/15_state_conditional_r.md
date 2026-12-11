# 15 — the state-conditional response ratio and the census

> Protocol: `data/p15o_state_conditional_r.json`; script:
> `code/15_state_conditional_r.py`; figure: `fig17_state_conditional_r`
> (+ `ru/`). Companion: №12 (the mixture problem), №14 (the campaign).

## 1. The problem the review named

The pooled b-shift ratio r = b·N⁽¹⁾/N_G(0) at k = 10 was
+0.825 [−2.02, +3.67] — includes zero. The cause is not noise: the pool
mixes two populations — nine forward streams (per-stream r 0.76–5.13)
and one backscatter draw (S5, mean r = −7.64). A two-component mixture
with a heavy outlier cannot produce a tight interval, whatever the
estimator.

## 2. The remedy, implemented exactly

The state classifier: a stream is BACK iff its stream-mean N_G(0) < 0
(the №12 census convention — №16 later explains what that state is).
The №10 machinery applied to the FORWARD class only (k_f = 9, then 15):

* **r_forward = 1.77 [+0.72, +2.81] at k = 10; 1.50 [+0.87, +2.13] at
  k = 16 — EXCLUDES ZERO at both k** (gate Z2). The grouping closes what
  the mixture kept open.
* forward-class N_G(0) = +2.11·10⁻⁴ [+1.35, +2.87]·10⁻⁴ (k = 10);
* forward-class N⁽¹⁾ = +4.35·10⁻³ [+4.13, +4.57]·10⁻³;
* Z4: LOO over the forward streams keeps the conditional point positive
  in every subset.

## 3. The census, exactly

`p̂ = k_back/k` with the EXACT Clopper-Pearson interval — implemented
TWICE independently (beta-quantile closed form vs exact binomial-tail
bisection) and gated to agree (Z3: 1.1·10⁻¹⁶). At k = 10: p̂ = 0.10,
CP [0.0025, 0.4450]. (The first design's pinned check values were wrong
— written from memory — and the dual-implementation gate caught it: the
recorded value is the verified one. The first-design record keeps the
correction.)

## 4. The data-selected constant and the sampling plan

The forward class implies `c* = N_G(0)/N⁽¹⁾ = 0.0485` against the pinned
b = 0.0624 — №18 builds the control study on this object. The quantified
answer to "how many streams": the projected hierarchical half-width of
N_G(0) is 6.5·10⁻⁵ (k = 16), 4.5·10⁻⁵ (k = 30), 3.5·10⁻⁵ (k = 50), with
expected backscatter draws 1.6 / 3.0 / 5.0 — the 30–50 campaign is a
compute run of the parameterized №14 driver, not a design problem.
