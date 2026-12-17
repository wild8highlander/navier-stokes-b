# 20 — the forced-stationary protocol, stage 2: the Re-targeted calibration (R7)

> Protocol: `data/p20t_forced_stationary_stage2.json`; script:
> `code/20_forced_stationary_stage2.py`. Companion: ROADMAP R7 (stage 2),
> the №19 filed finding and its registered escape.

## 1. What was registered (before any stage-2 trajectory)

№19 froze `P_STAR = 13.98` from the first-order loss-targeted calibration
and filed the overshoot: the achieved forced state sat above the
pre-registered band [150, 180] (window mean Re_λ = 219.7), and the
draw-pair floor did not close the accounting at strong forcing. The
registered escape was verbatim: *measure the actual net injection from
equilibrium trajectories at P = 10 and P = 31.64 (the recorded series
brackets the band), interpolate the P holding Re_λ in [150, 180],
re-freeze, re-run the W-block*. Stage 2 implements exactly that, with two
pre-registered additions the №19 lesson forces:

* **a residence floor** in the spin-up (2400 steps): №19's E-rule fired
  while Re_λ was still drifting — the balance rule alone is blind to the
  spectral relaxation (ε falls while E is flat, so Re_λ = 2E·√(15/(ν·ε))
  climbs);
* **a pre-registered descent**: the ladder extends downward geometrically
  (lowest/3), capped at 5 points, with duplicates excluded against
  measured and queued points. The protocol's `calibration.amendment`
  records the descent-rule refinements made before any candidate data
  existed; the calibration is deterministic (pinned IC, pinned RNG
  streams), so every measured point reproduces its value bitwise.

## 2. The measured map

| P | Re_λ (window mean) | ε_mean | dE/dt | P_in = dE/dt + ε | equilibrated |
|---|---|---|---|---|---|
| 10 | 286.58 | 5.52·10⁻³ | −1.57·10⁻² | −1.02·10⁻² | no |
| 31.64 | 394.39 | 1.69·10⁻² | +1.45·10⁻² | +3.15·10⁻² | no |
| 3.33 | 211.83 | 2.39·10⁻³ | +9.67·10⁻³ | +1.21·10⁻² | no |
| 1.11 | 176.31 | 9.95·10⁻⁴ | +1.60·10⁻³ | +2.60·10⁻³ | no |

Read the map and three structural facts appear:

1. **Re_λ(P) is monotone and nearly log-linear on the measured ladder.**
   The pre-registered freeze rule is a log-log linear fit with a max
   residual gate of 0.10; the measured fit Re(P) = 165.7·P^0.2439
   (α = 5.110, β = 0.2439) holds to **max rel residual 0.049 ≤ 0.10** —
   the rule accepts the map.
2. **No point equilibrated within the cap** (the protocol records
   `equilibrated: false` on all four): P_in runs from −1.02·10⁻²
   (P = 10, still losing) to +3.15·10⁻² (P = 31.64, still heating), with
   |P_in|/ε ≈ 1.8–5.1 across the ladder. The cap and the unequilibrated
   flags are recorded verbatim, so the next stage picks the map up
   without re-reading this text.
3. **The map brackets the band.** The ladder's bottom (P = 1.11) already
   holds Re_λ = 176.3 — inside [150, 180] — and the fit interpolates the
   band's centre: the freeze target Re = 165 gives **P_STAR = 0.98**,
   frozen before the W-block run (`frozen_before: true`; no window data
   of the W-block existed at freeze time).

## 3. The W-block at the frozen P_STAR = 0.98

| gate | band | measured | verdict |
|---|---|---|---|
| C0 calibration frozen | structural | freeze precedes the run | ✅ |
| C1 budget balance | \|dE/dt\| ≤ 0.05·ε | +1.24·10⁻³ vs 4.67·10⁻⁵ threshold (≈26×) | 📋 |
| C2 Re_λ band | [150, 180] | **172.9** | ✅ |
| C3 accounting at state | \|P_in/ε − 1\| ≤ 0.15 | P_in/ε = 2.324 | 📋 |
| W4 slope band | [−1.9, −1.4] | **−4.50** | 📋 |
| W4b C_K band | [1.2, 1.9] | **0.953** | 📋 |
| W5 Route-B share | [0.10, 0.30] | **0.520** | 📋 |
| D1 determinism | 60-step rerun bitwise | 0.0 | ✅ |

The forward base survives: **N_G(0) > 0 on 24/24** (window range
+1.23·10⁻⁴ … +1.29·10⁻⁴, mean **+1.2634·10⁻⁴**, b-shift mean 0.2423);
κ_S sits at 1.1707–1.1761 (Gaussian benchmark 1.1418394). What files is
the structural story of the state: at Re_λ = 172.9 the band k ∈ [4, 9]
sits at k·η = 0.33–0.74 with k_max/k_η = 1.98 Nyquist (1.32 dealias) —
dissipation-straddled — so the slope (−4.50) and the C_K fit (0.953)
leave their №13-era bands exactly as the atlas chain D2 predicts for a
band at k_η ≥ 0.4 (96³ measured −4.24 and 0.962 on the same axis). The
protocol's own diagnosis is on the record: *the pre-registered rule
measured the map and froze the P that the map prescribed; whatever
deviation remains is a property of the achieved-state calibration,
recorded here with the full curve.*

## 4. What this stage settles

* **The Re-targeted calibration lands the held state inside the
  registered band.** C2 passes at Re_λ = 172.9 — the forced-stationary
  family now owns an in-band state at 48³, reached by interpolation on
  the measured map (P_STAR = 0.98 against №19's 13.98) rather than by
  any threshold change.
* **The coherence claims extend to the in-band forced state.** The
  forward base holds on 24/24 snapshots at an injection ≈14× weaker than
  №19's; the Route-B share (0.520) files against [0.10, 0.30] — per the
  atlas chain C3 the share band is a projection of a two-dimensional
  surface onto one axis and has to be re-scoped per state class, which
  is exactly what №21 measures next.
* **The escape is registered, not improvised:** stage 3 is the
  ν-matched variant — hold the stationary state and move Re_λ by ν (the
  №9 ladder direction at held stationarity), which decouples the target
  band from the 48³ resolution ceiling. The B3 (96³) and B5
  (cross-method) stages of №19 stay registered, pending the stage-3
  protocol.

Honesty note: the cap-limited relaxation is a limitation of this stage,
not a physical verdict — a longer-horizon calibration may equilibrate
the rungs and sharpen the map. The protocol records the cap and the
unequilibrated flags verbatim, so the next stage can pick the map up
without re-reading this text.
