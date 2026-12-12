# 21 — the natural-forcing response: the sun, the moon, the wind and the water cycle

> Protocol: `data/p21u_natural_forcing.json`; script:
> `code/21_natural_forcing.py`. Companion: ROADMAP R10, the №19 physics
> motivation ("real geophysical turbulence is externally forced"), the №20
> frozen protocol that supplies the base state.

## 1. The question and the timescale bridge

№19's own docstring named the physics: real geophysical turbulence is
externally forced — by solar-driven convection, by tidal (lunar) forcing,
by wind stress and its gusts, by the evaporation-precipitation machinery —
so a *maintained* forced state is the physically representative regime.
№20 froze that maintained state (P_STAR = 0.37, Re_λ ≈ 209). This study
asks the robustness question: **do the program's headline claims survive
when the injection is modulated the way nature modulates it?**

Every modulation parameter is a **literature ratio × a scale measured
from the №20 state itself** — nothing is fitted:

* **the anchor** — the ocean mixed layer: eddy turnover
  T_LO = 32 min at a 30 m mixed-layer depth (Wang 2002, JPO 32, 1041);
  the DNS T_LO is measured: T_LO = (2π/k_peak)/u_rms =
  **21.83 protocol time units** (k_peak = 1, the dominant shell of the
  pinned |k| ≤ 2.5 forcing; u_rms from №20's window);
* **the sun** — the one-sided diurnal cycle: T_day/T_LO = 86400/1920 =
  **45.0**; amplitude a = 1.0 — the diurnal swing of the net surface heat
  flux is of the order of its daily mean in the tropics (peak shortwave
  ~1000 W/m² against a mean net of ~100–200 W/m²; Kopp & Lean 2011 pin
  the solar constant at 1360.8 ± 0.5 W/m²);
* **the moon** — the principal lunar semidiurnal tide M2:
  T_M2/T_LO = 44712/1920 = **23.29** (period 12.42 h, NOAA); amplitude
  a = 0.4 — tidal currents modulate the shear-driven mixing power by tens
  of percent (Munk & Wunsch 1998: tidal dissipation 3.7 TW from astronomy);
* **the wind** — OU gusts with τ/T_LO = 60/1920 = **0.03125**
  (minutes-scale gusts); amplitude a = 0.4 — the peak gust factor ~1.4
  over water (Wieringa 1977; Garratt 1977, MWR 105, 915: the neutral drag
  coefficient ~1.5·10⁻³ sets the stress scale);
* **the water cycle** — an evaporation background ramp (±0.1 over the
  record; the ocean evaporates ~1.1 m/yr, Yu 2007, J. Climate 20, 5438:
  103–114 cm/yr) plus a deterministic precipitation-burst train
  (raised-cosine pulses, duration 0.31·T_LO, recurrence 2·T_LO — isolated
  convective cells last tens of minutes and return over hours);
  amplitude a = 0.3.

The modulation record is **pre-generated** for each profile (residence +
window), normalized so the record mean is exactly 1 (mean-fair against
№20 by construction), and switched on at №20's achieved spin-up step.
The residence is uniform for all profiles: max(2400, 2·T_LO/dt) =
**10,914 steps** — ≥ 2 turnovers of response before the window.

**Honest scope (declared, pre-registered).** T_day and T_M2 are 45× and
23.3× T_LO — hundreds of thousands of steps per period — so the two slow
profiles are sampled SUB-PERIOD by design: the record covers ~1.1 % of
the diurnal cycle and ~2.1 % of the M2 cycle, i.e. the slow forcings act
as measured quasi-static ramps across the record. The fast profiles
(gusts τ = 0.68 time units, bursts 6.8 time units) are fully resolved.
The full-period response is the registered continuation (compute, not
design).

## 2. What holds on every profile

| gate | band | verdict |
|---|---|---|
| N0 base state | the №20 spin rows bitwise | ✅ **max dev 0.0 on all four** — the base IS №20's state |
| N1 determinism | 60-step modulated rerun bitwise | ✅ 0.0 on all four |
| N2 mean-fair | record mean of m = 1 by construction | ✅ (0.995–1.005) |
| N3 forward base | N_G(0) > 0 on ≥ 20/24 | ✅ **24/24 on all four** |
| N5 channel O(1) | 0 < r_mean ≤ 3 | ✅ r = 0.88 (wind) – 1.75 |
| N6 state robust | \|Re_λ − 209.3\| ≤ 0.25·209.3 | ✅ Re 202.3–224.5 (within +7 %) |
| N7a applied | fast: std(m) ≥ 0.05; slow: raw range ≥ 0.01 | ✅ solar range 0.214 · tidal 0.059 · wind std 0.397 · water 0.090 |
| N7c (water) | ≥ 1 burst in the record | ✅ exactly 1 (deterministic train) |
| N8 pinned machinery | structural | ✅ the engine untouched; both module copies of P |

The coherence channel's response ratio r stays at 0.88–1.75 — the same
O(1) band №4–№11 measured on the pinned protocol — under all four
literature-anchored modulations, and the forward base never loses a
snapshot. The headline SIGN claim and the channel-size claim survive the
natural non-stationarity tested here.

## 3. What files — and the diagnosis

| gate | band | measured | verdict |
|---|---|---|---|
| N4 Route-B share | [0.10, 0.30] mean | **0.0284 / 0.0287 / 0.0347 / 0.0287** (solar/tidal/wind/water) | 📋 all four profiles |
| N7b (wind only) | \|corr(ε, m)\| ≥ 0.3 over the window | below 0.3 | 📋 |

**The N4 diagnosis.** The share band [0.10, 0.30] was registered on the
№19 (Re ≈ 350, P = 31.64) and №13-era (decaying, strong-ε) states. №21
inherits №20's P-floor state bitwise — the state №20 itself filed as not
held (C1: dE/dt = −1.17·ε at the cap). Across the four records the state
continues its slow relaxation (E 0.041 → 0.027), ε falls by ~2.7×, and
the Route-B share mean follows it down to 0.028–0.035 — **the share is a
function of the state's spectral stage, not of the modulation**: the four
different modulations land within 0.028–0.035 of each other (spread
0.006), while the state's own drift is larger. The filed finding is
therefore a state-dependence measurement, not a modulation failure: the
escape (registered in the protocol) is to re-scope the share band per
state class once the stage-3 ν-matched protocol holds a truly stationary
state.

**The N7b diagnosis.** The OU gust correlation time is 0.68 time units;
the window snapshots are 0.04 time units apart, but the snapshot-level
ε (one per 10 steps) samples a different part of the gust process than
the m-track means — the snapshot-level correlation under-samples the
gust response. The honest filing notes the cadence mismatch; a
step-level correlation is the registered refinement.

## 4. What this study settles

The program's structural claims — the bitwise-anchored base state, the
forward base on every snapshot, the O(1) coherence channel, the mean
state — survive four literature-anchored natural forcings applied at the
correct timescale ratios, including the fully resolved fast forcings.
What does not survive is the №13-era *share band's lower edge* on the
№20 P-floor state — filed as a state-dependence measurement with its
diagnosis, exactly per the module's honesty convention. The registered
continuations: the full-period solar/tidal response (the compute axis)
and the stage-3 ν-matched protocol (which both holds the state and gives
the share band its stationary reference).
