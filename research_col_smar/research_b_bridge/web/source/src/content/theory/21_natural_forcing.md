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
№20 froze that maintained state (P_STAR = 0.98, Re_λ ≈ 172.9). This study
asks the robustness question: **do the program's headline claims survive
when the injection is modulated the way nature modulates it?** The base
state is bitwise №20 (`N0` on all four profiles), the engine is untouched
(the protocol knob P_INJECT only), and every modulation parameter is a
**literature ratio × a scale measured from the №20 state itself** —
nothing is fitted:

* **the anchor** — the ocean mixed layer: eddy turnover T_LO = 32 min =
  1920 s at a 30 m mixed-layer depth (Wang 2002, JPO 32, 1041); the DNS
  T_LO is measured from the №20 state: T_LO = (2π/k_peak)/u_rms =
  **22.12 protocol time units** (k_peak = 1, the dominant shell of the
  pinned forcing; u_rms = 0.2841 from №20's window);
* **the sun** — the one-sided diurnal cycle: T_day/T_LO = 86400/1920 =
  **45.0**; amplitude a = 1.0 — the diurnal swing of the net surface heat
  flux is of the order of its daily mean in the tropics (Kopp & Lean 2011
  pin the solar constant at 1360.8 ± 0.5 W/m²);
* **the moon** — the principal lunar semidiurnal tide M2:
  T_M2/T_LO = 44712/1920 = **23.29** (period 12.42 h, NOAA); amplitude
  a = 0.4 — tidal currents modulate the shear-driven mixing power by tens
  of percent (Munk & Wunsch 1998: tidal dissipation 3.7 TW from astronomy);
* **the wind** — OU gusts with τ/T_LO = 60/1920 = **0.03125**; amplitude
  a = 0.4 — the peak gust factor ~1.4 over water (Wieringa 1977; Garratt
  1977, MWR 105, 915: the neutral drag coefficient ~1.5·10⁻³ sets the
  stress scale);
* **the water cycle** — an evaporation background ramp (±0.1 over the
  record; Yu 2007, J. Climate 20, 5438: the ocean evaporates 103–114
  cm/yr) plus a deterministic precipitation-burst train (raised-cosine
  pulses, duration 0.3125·T_LO, recurrence 2·T_LO — isolated convective
  cells last tens of minutes and return over hours); amplitude a = 0.3.
  The profile is anchored to the OCEAN'S SALT-WATER SURFACE, not a fresh-
  water pan: the mean salinity of the open ocean is S ≈ 35 psu (NOAA),
  and salt water evaporates ~2–3 % slower than fresh water at the same
  conditions (Harbeck 1955, USGS Prof. Paper 272-A: ~1 % reduction per
  0.01 specific-gravity unit; seawater at 35,000 ppm sits ~2–3 units
  above fresh water). The Yu 2007 flux anchors are measured over the
  ocean and already carry that reduction; the amplitude is not re-tuned.

The modulation record is **pre-generated** for each profile (residence +
window), normalized so the record mean is exactly 1 (mean-fair against
№20 by construction), and switched on at №20's achieved spin-up step.
The residence is uniform for all profiles: max(2400, 2·T_LO/dt) =
**11,058 steps** — ≥ 2 turnovers of response before the window.

**Honest scope (declared, pre-registered).** T_day and T_M2 are 45× and
23.3× T_LO, so the two slow profiles are sampled SUB-PERIOD by design:
the record spans 45.19 protocol time units — 4.5 % of one diurnal period
(995.3) and 8.8 % of one M2 period (515.1) — i.e. the slow forcings act
as measured quasi-static ramps across the record. The fast profiles
(gusts τ = 0.69 time units, bursts of 6.91 recurring every 44.2) are
fully resolved. The full-period response is the registered continuation
(compute, not design).

## 2. What holds on every profile

| gate | band | verdict |
|---|---|---|
| N0 base state | the №20 spin rows bitwise | ✅ **max dev 0.0 on all four** — the base IS №20's state |
| N1 determinism | 60-step modulated rerun bitwise | ✅ 0.0 on all four |
| N2 mean-fair | record mean of m = 1 by construction | ✅ (0.995–1.005) |
| N3 forward base | N_G(0) > 0 on ≥ 20/24 | ✅ **24/24 on all four** |
| N5 channel O(1) | 0 < r_mean ≤ 3 | ✅ r = 0.29–0.30 |
| N6 state robust | \|Re_λ − 172.9\| ≤ 0.25·172.9 | ✅ Re 189.7–202.5 (within 17 %) |
| N7a applied | fast: std(m) ≥ 0.05; slow periodic: record range ≥ 0.01 | ✅ solar range 0.244 · tidal 0.042 · wind std 0.374 · water std 0.090 |
| N7b (wind) | \|corr(ε, m)\| ≥ 0.3 | ✅ **+0.737** — the dissipation tracks the gusts |
| N7c (water) | ≥ 1 burst in the record | ✅ exactly 1 (deterministic train) |
| N8 pinned machinery | structural | ✅ the engine untouched; the protocol knob P_INJECT only |

The coherence channel's response ratio r stays at 0.29–0.30 — O(1), the
same order as №20's own 0.242 — under all four literature-anchored
modulations, and the forward base never loses a snapshot: N_G(0) means
+5.54·10⁻⁵ / +5.15·10⁻⁵ / +5.56·10⁻⁵ / +5.45·10⁻⁵ (solar / tidal / wind /
water) on 24/24 each. The headline SIGN claim and the channel-size claim
survive the natural non-stationarity tested here, and the dissipation
follows the gusts it is driven by.

## 3. What files — and the diagnosis

| gate | band | measured | verdict |
|---|---|---|---|
| N4 Route-B share | [0.10, 0.30] mean | **0.4166 / 0.4166 / 0.4338 / 0.4159** (solar/tidal/wind/water) | 📋 all four profiles |

**The N4 diagnosis.** The share band [0.10, 0.30] was registered on the
№13-era (decaying) and №19 states. №21 inherits №20's state bitwise —
the state whose own share is 0.520. Across the four records the share
stays at 0.416–0.434 (spread 0.018) while the four modulations differ in
kind, period and amplitude — **the share is a function of the state's
spectral stage, not of the modulation** (the diagnosis the atlas chain
C3 extends to the coherent base itself). The filed finding is therefore
a state-dependence measurement, not a modulation failure: per the
registered escape, the full per-profile record is filed and the
modulation amplitudes are literature-anchored — not re-tuned. The band
itself has to be re-scoped per state class (chain C3); the stage-3
ν-matched protocol is what will hold a stationary reference for it.

## 4. What this study settles

The program's structural claims — the bitwise-anchored base state, the
forward base on every snapshot, the O(1) coherence channel, the
mean-fair modulation, determinism, and the dissipation–gust coupling
(N7b: corr = +0.737) — survive four literature-anchored natural forcings
applied at the correct timescale ratios, including the fully resolved
fast forcings. What does not survive is the №13-era *share band* on the
№20 state — filed as a state-dependence measurement with its diagnosis,
exactly per the module's honesty convention (no threshold was touched).
The registered continuations: the full-period solar/tidal response (the
compute axis) and the stage-3 ν-matched protocol (which both holds the
state and gives the share band its stationary reference).
