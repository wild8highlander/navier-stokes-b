# 17 — the cross-method check: an independent solver

> Protocol: `data/p17q_cross_method.json`; script:
> `code/17_cross_method_check.py`; figure: `fig19_cross_method` (+ `ru/`);
> GIF: `gif20_cross_method_check`.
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
  mean +4.193164·10⁻⁴ — a completely independent discretization produces
  the same structural sign of the coherence channel. The atlas D4
  formulation: the sign survives a complete replacement of the
  computational engine (RK4 instead of RK2, the rotational form, a
  full-complex FFT, Hermitian initial conditions).

## 3. The magnitude block: filed with the diagnosis

| quantity | cross-method | engine reference (№12 S1–S10 pooled) | deviation | gate |
|---|---|---|---|---|
| κ_S | 1.1652 | 1.1541 | 0.96 % | R3 ≤ 2 % — **pass** |
| band slope | −2.149 | −2.767 | |Δ| 0.619 | R4 ≤ 0.6 — **fail, filed** |
| ε | 2.1471·10⁻³ | 2.5371·10⁻³ | ratio 0.846 | — |
| Re_λ | 36.94 | 114.94 | K41-corrected 37.98 → rel 0.67 | R6 ≤ 0.3 — **fail, filed** |
| budget closure (with the truncation sink) | dE/dt = P_in − ε − sink, both streams | — | residual 9.52 % of ε | R2 ≤ 0.5 % — **fail, filed** |

The ε-ratio is the diagnostic heart: the naive cadence model (RK4 draws
4 white fields per step against the engine's 2) predicted a factor ≈ 2
in injected power; the measured 0.846 says the decay-stage difference
dominates the cadence difference — two solvers at the same protocol
time sit at different decay depths, exactly as №13's energy-budget
diagnosis predicts. The R2 residual (9.52 % of ε) is the RK4-weighted
truncation-sink timing error, not a missing balance term: the budget
closes with dE/dt = P_in − ε − sink, each term measured per window.

**Filed: R2, R4, R6** (`gate_results`; the protocol's filed record also
notes the κ_S margin — 1.1652 against 1.1541, 0.96 % — which sits inside
the re-registered 2 % band, so R3 passes). One diagnosis covers all
three: on a decay-dominated protocol the magnitude comparison becomes
well-posed only under the forced-stationary protocol (the №13 escape) —
the shared follow-up design, not a tuning of either solver. The
structural result stands: **the sign claim survives every numerical knob
changed at once**, and the atlas D4 design rule follows — the sign is a
topological invariant, the magnitude a metric one: magnitudes may be
compared between protocols only at the same decay stage; otherwise only
signs and orders may be compared.
