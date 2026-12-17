# 19 — the forced-stationary protocol variant (R7, stage 1: 48³)

> Protocol: `data/p19s_forced_stationary.json`; script:
> `code/19_forced_stationary.py`. Companion: ROADMAP R7 (the escape from
> the №13/№17 filed deviations), the №13 `energy_budget_diagnosis`.

## 1. What is different (only the injection — and it is pre-calibrated)

The PHYSICS protocol is the pinned one: ν = 0.0035, dt = 0.004, 48³,
|k| ≤ 2.5 white-in-time solenoidal forcing, 2/3 truncation after the
non-linear term, the (1+k)^(−5/6) unit-energy IC family (seed 424242),
the №13 lean diagnostics (sharp Δ = 4·dx, `band_fit` on k ∈ [4, 9]). What
changes is P_INJECT — and it is not tuned, it is calibrated by a
pre-registered instrument and frozen before the main run:

* **The instrument.** The RK2 discretization deposits the u-independent
  floor 0.25·dt²·⟨|f₁+f₂|²⟩ per step (two independent draws per step),
  i.e. `rate(P) = 0.25·dt·⟨|f₁+f₂|²⟩` per unit time after the Leray
  projection. Measured over 300 draw pairs at the pinned P_INJECT = 0.1:
  **rate = 6.6427·10⁻⁵** per unit time (2.6571·10⁻⁷ per step). Linearity
  is verified directly at the ends of the pre-registered series
  P ∈ {10, 20, 30, 45, 60} (200-draw checks at P = 10 and P = 60, max
  rel dev 2.2·10⁻³ — sampling noise).
* **The targets.** Total: |dE/dt| of the pinned 48³ window =
  **9.2889·10⁻³** per unit time. Viscous-only: ε = 2.6372·10⁻³ — the
  pinned window's own dissipation (would need P ≈ 3.97).
* **The freeze.** `P_STAR = round(0.1·target/rate, 2) = 13.98`, written
  into the protocol before the run (`frozen_before_main_run: true`). The
  calibration is deterministic (pinned RNG streams) and used no window
  data. One pre-results amendment is recorded in the protocol: the
  linearity self-check threshold 1e-8 of the first draft was
  operationally unsound (the 50-draw mean of a heavy-tailed pair power
  fluctuates at the percent level) and was amended to 0.05 with the
  check draws raised to 200 — no window data existed at amendment time,
  and the frozen value is unchanged.
* **The spin-up rule** (pre-registered): continue while |dE/dt over the
  last 400 steps| > 0.05·ε_visc, cap 6400 steps; the balance was declared
  at step 1080 and the state that enters the window is recorded as is.

## 2. What survived

* **D1** determinism: the 60-step rerun reproduces the trajectory
  **bitwise** (max abs diff = 0.0).
* **B0** the calibration-frozen gate (structural, from the protocol
  record): the freeze precedes the run, no window data, linearity inside
  its registered threshold.
* **The forward base**: N_G(0) > 0 on **24/24 snapshots** (window range
  +1.65·10⁻³ … +1.93·10⁻³), mean **+1.7598·10⁻³** (b-shift mean 0.1284)
  — at Re_λ ≈ 219.7, an energy/Re scale well above the pinned window
  (No.4: ε = 2.6372·10⁻³, N_G = 4.15·10⁻⁴); the sign claim extends to
  the maintained forced regime, forward fraction 1.0.
* **κ_S** stays near the Gaussian benchmark: 1.1509–1.1552 across the
  window, against 1.1418394.

## 3. What filed — and the diagnosis

| gate | band | measured | verdict |
|---|---|---|---|
| B1 budget balance | \|dE/dt\| ≤ 0.05·ε_visc | +8.24·10⁻³ vs 3.94·10⁻⁴ threshold (≈21×) | filed |
| B2 Re_λ band | [150, 180] | 204.5 → 234.7 across the window (mean 219.7) | filed |
| B4 accounting | truncation-sink share in [0, 1] | −0.735 (negative implied sink) | filed |
| W4 slope band | [−1.9, −1.4] | −2.34 | filed |
| W4b C_K fit | [1.2, 1.9] | 2.30 | filed |
| W5 Route-B share | [0.10, 0.30] | 0.629 | filed |

**The diagnosis is structural, and it is the stage-2 design brief.** The
first-order calibration balances the loss of the *decaying* pinned
window — but the loss of a decaying window includes a transient
truncation sink (№13: dE/dt = −3.7·ε_visc while ε_visc = 5.7·10⁻³). At a
maintained forced state the spectrum relaxes — k_η = 20.70,
k_max/k_η = 1.16 Nyquist (dissipation-straddled again; the band
k ∈ [4, 9] sits at k·η = 0.19–0.43) — and the equilibrium Reynolds number
of the same protocol sits above the window the target was taken from:
the window opens at Re_λ ≈ 205, already outside the band, and climbs to
234.7 by its end. Moreover the floor-based accounting does not close:
the u-independent floor (9.29·10⁻³ measured from the draw pairs) cannot
cover both the measured growth (+8.24·10⁻³) and the viscous loss
(7.87·10⁻³) — together 1.61·10⁻², 1.74× the floor. At strong forcing the
u-dependent part of the RK2 deposit dominates the floor, so the draw-pair
instrument is not the injection the state actually feels (implied
truncation sink −6.83·10⁻³, share −0.735).

**Stage 2 (registered, pending): a Re-targeted two-point calibration.**
Calibrate on the achieved state, not on the draw-pair floor: measure the
actual net injection `P_in = dE/dt + ε_visc + sink` from equilibrium
trajectories at the two recorded series points that bracket the band
(P = 10 and P = 31.64), interpolate the P that holds Re_λ ∈ [150, 180],
re-freeze, and only then re-run the W-block. The №19 protocol, its
window rows and the calibration series are the inputs of that
interpolation — no thresholds of any pinned protocol are touched. The
B3 (96³) and B5 (cross-method) stages stay registered alongside,
pending.

## 4. Honesty

No guarantee of passage was claimed and none was obtained: six gates
filed with the diagnosis above, two pass (B0, D1). The protocol, the
window rows and the calibration series are written verbatim
(`all_pass = false`), the claims ledger pins every printed number, and
the next calibration uses this run as its first datapoint.
