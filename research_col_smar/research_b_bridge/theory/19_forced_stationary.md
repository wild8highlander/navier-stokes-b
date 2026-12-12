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
  **rate = 6.6427·10⁻⁵** per unit time. Linearity is verified directly at
  the ends of the pre-registered series P ∈ {10, 20, 30, 45, 60}
  (200-draw checks, max rel dev 2.2·10⁻³ — sampling noise).
* **The targets.** Total: |dE/dt| of the pinned 48³ window from №13's own
  reference = **2.1021·10⁻²** per unit time. Viscous-only: ε = 5.70·10⁻³
  (would need P ≈ 8.6). The plan's listing quotes a rate of 4.66·10⁻⁵ and
  hence P ≈ 45 — a different normalization of the same instrument (it
  counts one draw where the scheme deposits two, before the projection
  reduction); the physical deposit at either P is the same 2.1·10⁻².
* **The freeze.** `P_STAR = round(0.1·target/rate, 2) = 31.64`, written
  into the protocol before the run (the first design record of the
  study). One pre-results amendment is recorded in the protocol: the
  linearity self-check threshold 1e-8 of the first draft was
  operationally unsound (the 50-draw mean of a heavy-tailed pair power
  fluctuates at the percent level) and was amended to 0.05 with the check
  draws raised to 200 — no window data existed at amendment time, and the
  frozen value is unchanged (the calibration is deterministic).
* **The spin-up rule** (pre-registered): continue while |dE/dt over the
  last 400 steps| > 0.05·ε_visc, cap 6400 steps; the balance was declared
  at step 960 and the state that enters the window is recorded as is.

## 2. What survived

* **D1** determinism: the 60-step rerun reproduces the trajectory
  **bitwise** (max abs diff = 0.0).
* **W5** the Route-B share: **0.168–0.182 across the window, mean
  0.1735 — inside the pre-registered band [0.10, 0.30] on 24/24**. The
  coherence channel's share of the closure constant is not an artifact of
  the pinned weak forcing: at a 300× stronger injection the share holds.
* **The forward base**: N_G(0) > 0 on **24/24 snapshots**, mean
  **+5.82·10⁻⁴** (b-shift mean 1.67) — at Re_λ ≈ 350, an energy/Re scale
  far above the pinned window; the sign claim extends.
* **κ_S** stays at the plateau: 1.1363–1.1399 across the window, against
  the Gaussian benchmark 1.1418394.
* **B0** the calibration-frozen gate (structural, from the protocol
  record) and the ledger claims all verify.

## 3. What filed — and the diagnosis

| gate | band | measured | verdict |
|---|---|---|---|
| B1 budget balance | \|dE/dt\| ≤ 0.05·ε_visc | +5.2·10⁻² vs 7.8·10⁻⁴ threshold | filed |
| B2 Re_λ band | [150, 180] | 313 → 379 (mean 350.4), still rising | filed |
| W4 slope band | [−1.9, −1.4] | −1.74 → −2.24 (mean −1.99) | filed |
| W4b C_K fit | [1.2, 1.9] | 4.00 → 3.55 (mean 3.78) | filed |
| B4 accounting | sink share in [0, 1] | −2.23 (negative implied sink) | filed |

**The diagnosis is structural, and it is the stage-2 design brief.** The
first-order calibration balances the loss of the *decaying* pinned
window — but the loss of a decaying window includes a transient
truncation sink (№13: dE/dt = −3.7·ε_visc while ε_visc = 5.7·10⁻³). At a
maintained forced state the spectrum relaxes, k_η rises to 24.6
(k_max/k_η = 0.98 Nyquist — dissipation-straddled again), and the
equilibrium Reynolds number of the same protocol sits far above the
window the target was taken from: Re_λ crosses the whole [150, 180] band
*during* the window and keeps rising. Moreover the naive accounting does
not close: the u-independent floor (2.1·10⁻²) cannot cover both the
measured growth (+5.2·10⁻²) and the viscous loss (1.57·10⁻²) — at strong
forcing the u-dependent part of the RK2 deposit dominates the floor, so
the draw-pair instrument is not the injection the state actually feels.

**Stage 2 (registered, pending): a Re-targeted two-point calibration.**
Calibrate on the achieved state, not on the draw-pair floor: measure the
actual net injection `P_in = dE/dt + ε_visc + sink` from an equilibrium
trajectory at two P values (the recorded series points P = 10 and
P = 45.3/31.64 bracket the band), interpolate the P that holds
Re_λ ∈ [150, 180], re-freeze, and only then re-run the W-block. The №19
protocol, its window rows and the calibration series are the inputs of
that bisection — no thresholds of any pinned protocol are touched.

## 4. Honesty

No guarantee of passage was claimed and none was obtained: five gates
filed with the diagnosis above, four pass. The protocol, the window rows
and the calibration series are written verbatim (`all_pass = false`), the
claims ledger pins every printed number, and the next calibration uses
this run as its first datapoint.
