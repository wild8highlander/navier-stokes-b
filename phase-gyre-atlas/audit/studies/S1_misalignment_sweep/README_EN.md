<div align="center">

<img src="../../../brand/modules/studies-avatar.svg" alt="studies" width="112"/>

</div>

# S1 · The Misalignment Sweep — F₁(µ) ≈ k·µ√(1−µ²)

**Creative study · Phase·Gyre Atlas**

## Question

Does the B_θ response grow linearly with the misaligned energy share µ, and
is it exactly zero at µ = 0 (the family-level Beltrami no-go)?

## Device

- grid 32³, periodic box;
- family u(µ) = √(1−µ²)·u_B + µ·u_⊥, where
  - u_B — the exact ABC Beltrami flow (curl u = u),
  - u_⊥ — a smooth Gaussian field (exp(−k²/300)), L2-orthogonal to u_B;
- 11 points µ ∈ [0, 0.95], fixed seeds 404/505;
- observables: cubic channel F₁, response Ω₁, energy drift.

## Results

| law | status | value |
|---|---|---|
| S1 · response(µ=0) = 0 exactly | **holds** | exactly 0.0 |
| S2 · energy shield at every µ | **holds** | drift = 0.0 |
| S3 · F₁(µ) ≈ k·µ√(1−µ²) | **holds** | k = −0.2518, R² = 0.909 |
| S4 · linear-in-µ hypothesis | **falsified** | R² = 0.164, τ = −0.309 |

F₁(µ) is non-monotone: minimum near µ ≈ 0.75, then a recovery.
Ω₁(µ) changes sign (root µ ≈ 0.177) — the early "linear in µ" sketch is dead,
and this is published as such.

Reading: the response needs **both** ingredients — misalignment µ *and* the
scaffold √(1−µ²) (the misalignment share itself, normalized by its own
perpendicular). At the endpoints (µ = 0 and µ = 1) the response vanishes for
different reasons: the Beltrami fixed point, and the collapse of the cubic
channel.

## Files

- `misalignment-sweep.protocol.json` — atlas-style protocol (gates, laws);
- `fig_misalignment_sweep.png` — the figure: the F₁(µ) arc with fit and Ω₁(µ);
- code: `../code/independent_btheta.py` (`misalignment_sweep` section).

## Honesty

Gates were pre-registered in the code before the run. The G7b prediction
"linear in µ" was stated in advance and **failed** — it stays in the record
as a falsification.
