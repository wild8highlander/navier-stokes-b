# 17 — the cross-method check: an independent solver

> Protocol: `data/p17q_cross_method.json`; script:
> `code/17_cross_method_check.py`; figure: `fig19_cross_method` (+ `ru/`).
> Companion: the review's point 6, the №13 decay diagnosis.

## 1. What is different (everything)

| knob | pinned engine | cross-method |
|---|---|---|
| time stepper | IFK-RK2 (integrating factor + Heun) | classical RK4 |
| non-linear term | convective form + Leray projection after truncation | rotation form u×ω, Leray on the FULL complex spectrum |
| state representation | rfft half-plane | full-complex fftn, Hermitian-symmetrized IC |
| forcing draws | 2 per step (RK2 cadence) | 4 per step (RK4 cadence) |

The PHYSICS protocol is identical (ν, dt, P_INJECT, |k| ≤ 2.5, 2/3
truncation after the non-linear term, 48³, the (1+k)^(−5/6) IC family,
the unit-energy normalization), and the DIAGNOSTICS are the pinned 02
machinery applied to the cross-method fields — like-for-like
measurements. New seed family: 777001/777002, spin-up 1600, 24 snapshots
(the first design ran 800/12 and was re-registered — the shortened
schedule sampled a different decay stage; the first-design numbers are
kept in the protocol's record).

## 2. The outcome: the sign claim is solver-independent

* **R1** determinism + checkpoint round-trip bitwise;
* **R5** the forward base **N_G(0) > 0 on 24/24 cross-method rows**,
  mean +4.19·10⁻⁴ — a completely independent discretization produces
  the same structural sign of the coherence channel.

## 3. The magnitude block: filed with the diagnosis

κ_S 1.165 vs the engine's 1.142 (2.05 % — the 2 % band missed by
0.05 pp), band slope −2.15 vs −3.31, ε-ratio 0.39 (the cadence model
predicted ≈ 2; the measured 0.39 says the decay-stage difference
dominates the cadence difference), Re_λ 36.9 vs 161.6. **R2's budget
closure** (with the truncation sink) reaches a 9.5 % residual of ε —
the remaining error is the RK4-weighted sink timing. All filed with one
diagnosis, inherited from №13: on a decay-dominated protocol, two
solvers at the same protocol time sit at different decay depths; the
magnitude comparison becomes well-posed only under the forced-stationary
protocol (R7). The structural result stands: **the sign claim survives
every numerical knob changed at once**.
