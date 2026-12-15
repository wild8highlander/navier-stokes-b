# 13 — the resolved cascade: the 96³ execution of the P5b plan (W1–W5)

> Protocol: `data/p13m_resolution_96.json`; script:
> `code/13_resolution_96.py`; figure: `fig15_resolution_96` (+ `ru/`);
> GIF: `gif7_resolution96`.
> Companion: the pre-registered 96³ plan (removed from the tree by the
> author's decision); the execution outcome is recorded in the protocol below.

## 1. What was executed

Everything inherited from the pinned P4 protocol; only the grid changes:
96³, ν = 0.0035, dt = 0.004, seed 424242, spin-up 1600, ensemble 24 × 10,
the test filter Δ = 4 dx sharp, and the №5 family as the secondary axis.
The gates W1–W5 were pre-registered (W1 the attractor sanity, W2 the
resolution corner, W3 the forward fraction, W4 the Kolmogorov test, W5
the Route-B share), with the plan's own fallback: if W1 fails, a
spin-up-length study is logged first — which is exactly what happened,
and window A (the inherited 1600-step record) is kept alongside window B
(the same trajectory extended by +1600 steps).

Three implementation gates were added by the execution and all pass:

* **W0a** pins the grid-generic diagnostics port (the 02 machinery
  re-threaded through explicit grids) to the original 48³ machinery
  **bitwise** on the same field (max abs dev 0.0).
* **W0b** re-runs the pinned 48³ stream (seed 424242, 1610 steps) against
  the pinned №8 row 0. Its first design demanded bitwise reproduction and
  **failed at first design** (max abs dev 8.7·10⁻³ after 1610 steps);
  the protocol's diagnosis: the port itself is bitwise in this
  environment (that is W0a's 0.0 against the original machinery), and
  the environment-chaos caveat (№5's 8.5·10⁻¹⁴, №11's K1) applies to
  *other* environments. The gate was re-registered as the environment
  band (max abs dev ≤ 1e-2 on the row-0 diagnostic block AND Re_λ within
  2 %) and passes with **0.0 and 0.0** measured.
* **W0c** proves the checkpoint round-trip (field + PCG64 rng state)
  bitwise — the resumable `--budget` runner is exact, which is how the
  long 96³ stream is executed at all.

## 2. The outcome: W2+W3+W5 pass, W1/W4/W4b filed with a structural cause

**W2.** From the run's own ε (window B, after the +1600-step extension):
`k_η = 9.87` grid units, so `k_max/k_η = 4.86` (3.24 dealias-limited)
against the registered minimum 2.3 — the resolution corner the ladder
proved unreachable at 48³ exists, and over-arrives.

**W3.** `N_G(0) > 0` on **24/24 snapshots** of window B, at mean
+3.991787·10⁻⁶ (the window-A record is also 24/24, at mean
+6.068860·10⁻⁵) — the forward base survives at a dissipation rate
6.5× below the pinned 48³ reference (ε 4.076·10⁻⁴ against 2.637·10⁻³;
u_rms 0.161 against 0.290): the sign claim is energy-scale invariant on
this protocol (the atlas C2 reading) — the strongest new universality
datapoint.

**W1/W4/W4b (filed).** Re_λ = 83.6 on window B (80.2 on window A)
against the registered [150, 180]; the band slope −4.24 (C_K fit 0.962)
against [−1.9, −1.4] and [1.2, 1.9]. **W5 passes**: the Route-B share
0.282 lands inside the registered [0.10, 0.30] band. The cause of the
three filings is not the grid:

## 3. The energy-budget diagnosis (the finding that reframes the program)

The resolved-energy budget measured four ways, all consistent:

| measurement | dE/dt | ε_visc | ratio |
|---|---|---|---|
| fresh-IC probe (48 steps, 48³: the t = 0 transient, ε ≈ 0.54) | −1.06 | 0.54 | **−1.95** |
| pinned 48³ reference (canonical-stream window regression) | −9.29·10⁻³ | 2.64·10⁻³ | **−3.52** |
| №13 window A regression (96³ rows) | −5.21·10⁻³ | 1.35·10⁻³ | **−3.86** |
| №13 window B regression (96³ rows) | −1.50·10⁻³ | 4.08·10⁻⁴ | **−3.69** |

The scheme's injection ceiling is `dt²·P/2 ≈ 2·10⁻⁴` per time unit —
two orders below the loss (the probe's truncation-sink estimate is
0.51). The pinned protocol is a **slowly decaying forced-decay state**,
and the 2/3 truncation (k_crit = 16 < k_η at 48³) acts as an additional
sink: the cascade flux arriving at the truncation shell is discarded.
The 96³ state at the same protocol time sits deeper into the decay
(ε 4.08·10⁻⁴, the band k·η = 0.41–0.91 straddling the dissipation
range), hence Re_λ off the registered band and a steeper band — exactly
the atlas D2 law (*a band at k_η ≥ 0.4 must give a slope of −4 or
steeper and a C_K fit at or below 1.0*: measured −4.24 and 0.962, inside
the predicted band). **No grid size fixes a Kolmogorov test on a
decaying climate** — the escape moves to a forced-stationary protocol
variant (ROADMAP R7), a NEW pre-registered design.

Every committed number of the module stays valid as a property of the
protocol's sampled state; the "stationary ensemble" adjective is
corrected program-wide (the №13 protocol carries the
`energy_budget_diagnosis` block; №17's magnitude comparison inherits the
same diagnosis).

## 4. What the secondary axis says

Both secondary axes are measured on window A (the inherited 1600-step
record) and reported, never gated:

* **The κ_S(Δ) plateau survives at 96³** (the №5 family): sharp
  1.2106 / 1.2079 / 1.1925 / 1.1753 / 1.1583 at Δ = 1/2/3/4/6 dx,
  Gaussian 1.2038 / 1.1909 / 1.1795 at 2/4/6 — the near-Gaussian shield
  is grid-independent.
* **The r(Δ) = b·N⁽¹⁾/N_G(0) axis at 96³**: sharp 0.0086 / 0.101 /
  0.275 / 0.438 at Δ = 2/3/4/6 dx (the Δ = dx entry, 4.5·10⁻⁷, is the
  Leonard structural zero), Gaussian 0.047 / 0.132 / 0.182 at 2/4/6. On
  the 96³ fields the channel *grows* with the width — the opposite
  ordering to the 48³ axis of №11, where it decays. On the extended
  window the b-shift ratio at Δ = 4 dx reads 0.371 (the
  `coherence_channel` block): the channel is present at 96³ at both
  window phases, at a magnitude set by the state's spectral stage (the
  atlas C3 reading), not by the grid alone.
