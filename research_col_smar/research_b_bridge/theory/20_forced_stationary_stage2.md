# 20 — the forced-stationary protocol, stage 2: the Re-targeted calibration (R7)

> Protocol: `data/p20t_forced_stationary_stage2.json`; script:
> `code/20_forced_stationary_stage2.py`. Companion: ROADMAP R7 (stage 2),
> the №19 filed finding and its registered escape.

## 1. What was registered (before any stage-2 trajectory)

№19 froze `P_INJECT = 31.64` from the first-order loss-targeted
calibration and filed the overshoot: the achieved state sat at
Re_λ ≈ 350 against the pre-registered band [150, 180], with the draw-pair
floor missing the u-dependent deposit by ~3.2×. The registered escape was
verbatim: *measure the actual net injection from equilibrium trajectories
at P = 10 and P = 31.64 (the recorded series brackets the band),
interpolate the P holding Re_λ in [150, 180], re-freeze, re-run the
W-block*. Stage 2 implements exactly that, with two pre-registered
additions the №19 lesson forces:

* **a residence floor** in the spin-up (2400 steps): №19's E-rule fired
  while Re_λ was still drifting — the balance rule alone is blind to the
  spectral relaxation (ε falls while E is flat, so Re_λ = 2E·√(15/(ν·ε))
  climbs);
* **a pre-registered descent**: the measured Re_λ(P = 10) was expected to
  possibly overshoot the band, so the ladder extends downward
  geometrically (P/3), capped at 5 points.

The two in-flight implementation bugs of the descent rule (extend from
the last-measured instead of the lowest-measured P; deduplicate against
measured points only) are recorded in the protocol's `calibration.amendment` —
both were caught before any data of the erroneous candidates existed, and
the calibration is deterministic (pinned IC, pinned RNG streams), so the
re-measured points reproduce their values bitwise.

## 2. The measured map

| P | Re_λ (window mean) | ε_mean | dE/dt | P_in = dE/dt + ε | equilibrated |
|---|---|---|---|---|---|
| 10 | 402.3 | 4.56·10⁻³ | +1.20·10⁻² | +1.66·10⁻² | no |
| 31.64 | 787.6 | 9.46·10⁻³ | +7.33·10⁻² | +8.27·10⁻² | no |
| 3.33 | 289.4 | 2.54·10⁻³ | −1.26·10⁻² | −1.01·10⁻² | no |
| 1.11 | 253.9 | 1.02·10⁻³ | −1.19·10⁻³ | −1.68·10⁻⁴ | no |
| 0.37 | 209.3 | 6.71·10⁻⁴ | −7.88·10⁻⁴ | −1.17·10⁻⁴ | no |

Read the map honestly and three structural facts appear:

1. **Re_λ(P) is monotone but strongly curved** in log–log (local slope
   0.58 between the two registered points, 0.12 at the ladder's bottom) —
   the log-linear map has a max residual **0.188 > 0.10**, so the
   pre-registered freeze rule rejected the fit.
2. **No point equilibrated within the 6400-step cap.** The upper rungs
   are still heating (P_in > 0); the lower rungs are still slowly losing
   (P_in < 0) — the truncation sink and the viscous loss are not yet
   matched by the injection at the cap's horizon. The closest to balance
   is P = 1.11 (|P_in|/ε ≈ 0.16).
3. **The band [150, 180] is not reached.** The lowest ladder point holds
   Re_λ ≈ 209 — and P below ~0.4 loses energy faster than the floor
   injection covers, so a held stationary state at this box, ν and
   forcing cutoff sits **above** the band within the registered compute
   cap. The band was defined on the *decaying* pinned window (№13-era);
   a *held* state simply lives at a higher Reynolds number.

The freeze therefore took the pre-registered nearest-point rule:
**P_STAR = 0.37**, frozen before the W-block run (the protocol records
`frozen_before: true`; no window data of the W-block existed at freeze
time).

## 3. The W-block at the frozen P_STAR = 0.37

| gate | band | measured | verdict |
|---|---|---|---|
| C0 calibration frozen | structural | freeze precedes the run | ✅ |
| C1 budget balance | \|dE/dt\| ≤ 0.05·ε | −7.9·10⁻⁴ vs 3.4·10⁻⁵ (ratio 1.17) | 📋 |
| C2 Re_λ band | [150, 180] | **209.3** | 📋 |
| C3 accounting at state | \|P_in/ε − 1\| ≤ 0.15 | 1.17 | 📋 |
| W4 slope band | [−1.9, −1.4] | **−9.62** | 📋 |
| W4b C_K band | [1.2, 1.9] | **0.11** | 📋 |
| W5 Route-B share | [0.10, 0.30] | **0.121** — holds | ✅ |
| D1 determinism | 60-step rerun bitwise | 0.0 | ✅ |

The forward base survives: **N_G(0) > 0 on 24/24** (mean +6.49·10⁻⁶,
b-shift mean 2.07). The κ_S plateau holds (1.1377–1.1414 against the
Gaussian benchmark 1.1418394). What files is exactly the structural story of §2:
at Re_λ ≈ 209 the band k ∈ [4, 9] sits at k·η = 0.36–0.80 —
dissipation-straddled (k_max/k_η = 2.14 Nyquist, 1.43 dealias-limited) —
so the slope (−9.62) and the C_K fit (0.11) leave their №13-era bands for
the same reason №9's steep rungs did: the resolution ceiling, now met
from above by a held state instead of from below by a decaying one.

## 4. What this stage settles

* **P-scaling alone cannot land the held state in the [150, 180] band at
  48³.** The measured map plus the hold floor say so on the record: the
  stage-1 first-order calibration (P = 31.64, Re ≈ 350→788 at longer
  horizons) overshoots; the descent's bottom (P = 0.37, Re ≈ 209) does
  not reach; nothing between balances within the cap.
* **The coherence claims extend downward.** W5 and the forward base hold
  at Re_λ 209 with a 100× weaker injection than №19's rung — the Route-B
  share is not an artifact of the forcing strength (now measured at two
  stationary-side states: 0.17 at Re ≈ 350, 0.12 at Re ≈ 209).
* **The escape is registered, not improvised:** stage 3 is the
  ν-matched variant — hold the stationary state and move Re_λ by ν (the
  №9 ladder direction at held stationarity), which decouples the target
  band from the 48³ resolution ceiling. The B3 (96³) and B5
  (cross-method) stages of №19 stay registered, pending the stage-3
  protocol.

Honesty note: the cap-limited relaxation is a limitation of this stage,
not a physical verdict — a longer-horizon calibration may equilibrate the
lower rungs and move the floor. The protocol records the cap and the
unequilibrated flags verbatim, so the next stage can pick the map up
without re-reading this text.
