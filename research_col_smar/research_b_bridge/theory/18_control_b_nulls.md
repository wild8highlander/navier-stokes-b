# 18 — the control-constant study: is b selected by the data?

> Protocol: `data/p18r_control_b.json`; script:
> `code/18_control_b_nulls.py`; figure: `fig20_control_b` (+ `ru/`).
> Companion: the review's point 7, №15 (the conditional machinery).

## 1. The instrument

The data measure a b-free object: **c\* = N_G(0)/N⁽¹⁾** (the
Germano-insertion constant implied by the fields). Every candidate
constant c maps to the response ratio r(c) = c/c\* — an exact identity,
verified to 4.4·10⁻¹⁶ on a 2001-point grid (gate C1). The pinned b is
"data-selected" at exactly the level the intervals allow, no further.

## 2. The measurements

* forward class: c\* = 0.0485 against the pinned b = 0.0624 (ratio
  b/c\* = 1.29);
* the **selection percentile**: 14.6 % of uniform control draws on
  [0, 3b] produce |r − 1| no larger than b's (20 000 seeded draws,
  binomial half-width 0.005) — i.e. b fits the data better than 85 % of
  the controls in its neighborhood, and honestly worse than 14.6 %;
* the neighbor table r at c ∈ {b/2, b, 3b/2, 2b, 3b} (0.64 / 1.29 /
  1.93 / 2.57 / 3.86) — monotone by construction, finite and reported.

## 3. The verdict

**r(b) = 1.29 lies INSIDE the forward-class conditional interval
[+0.72, +2.81]** — the pinned b is data-compatible at the current
width. The honest statement of the review's question is therefore: the
data are CONSISTENT with b, they do not yet SINGLE IT OUT at a narrower
width than the conditional interval — narrowing is the campaign's job
(R8: more streams shrink the r interval), not a matter of wording.
C4 pins the reproduction of the №15 interval (rel dev 0.0).
