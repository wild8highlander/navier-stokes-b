# 13 — the resolved cascade: the P5b plan executed, and what it taught

> Protocol: `data/p13m_resolution_96.json`; script:
> `code/13_resolution_96.py`; figure: `fig15_resolution_96` (+ `ru/`).
> Companion: the pre-registered 96³ plan (removed from the tree by the
> author's decision); the execution outcome is recorded in the protocol below.

## 1. What the plan said, and what was executed

Everything inherited from the pinned P4 protocol; only the grid changes:
96³, ν = 0.0035, dt = 0.004, P_INJECT = 0.1, |k| ≤ 2.5 solenoidal
white-in-time forcing, seed 424242, spin-up 1600, ensemble 24 × 10, the
test filter Δ = 4 dx sharp, and the №5 family as the secondary axis. The
gates W1–W5 were pre-registered (W1 the attractor sanity, W2 the
resolution corner, W3 the forward fraction, W4 the Kolmogorov test, W5
the Route-B share), with the plan's own fallback: if W1 fails, a
spin-up-length study is logged first.

Two implementation gates were added by the execution (W0a/W0b/W0c) and
proved decisive:

* **W0a** pins the grid-generic diagnostics port (the 02 machinery
  re-threaded through explicit grids) to the original 48³ machinery
  **bitwise** on the same field. Its first design FAILED — and the
  failure was the point: the port's `m3_coefficients` unpacking bound q
  into the slot of w. A single gate caught a real bug before it could
  contaminate anything.
* **W0b** re-runs the pinned 48³ stream (seed 424242, 1610 steps) and
  reproduces the pinned №8 row 0 **bitwise (0.0)** in the v4
  environment — the first design's 8.7·10⁻³ deviation was the same bug,
  not environment chaos. The environment-band re-registration (1e-2)
  is kept as the honest cross-environment qualifier.
* **W0c** proves the checkpoint round-trip (field + PCG64 rng state)
  bitwise — the resumable `--budget` runner is exact, which is how a
  45-minute stream is executed at all.

## 2. The outcome: W2+W3 pass, W1/W4/W5 filed with a structural cause

**W2.** From the run's own ε (window B, after the +1600-step extension):
`k_η = 11.0` grid units, so `k_max/k_η = 4.34` (2.90 dealias-limited) —
the resolution corner the ladder proved unreachable at 48³ exists, and
over-arrived (the plan projected 2.52).

**W3.** `N_G(0) > 0` on **24/24 snapshots** of window B, at mean
+1.45·10⁻⁷ — the forward base survives at ~4.8× lower energy
(u_rms 0.20 vs 0.44). The sign claim is energy-scale invariant on this
protocol: the strongest new universality datapoint.

**W1/W4/W5 (filed).** Re_λ = 103.7 against the registered [150, 180];
the band slope −6.44 (C_K fit 0.75) against [−1.9, −1.4] and [1.2, 1.9];
the Route-B share 0.035 against [0.10, 0.30]. The cause is not the grid:

## 3. The energy-budget diagnosis (the finding that reframes the program)

The resolved-energy budget measured three ways, all consistent:

| measurement | dE/dt | ε_visc | ratio |
|---|---|---|---|
| fresh-IC probe (48 steps, 48³: the t = 0 transient, ε ≈ 0.53) | −1.06 | 0.53 | **−1.99** |
| pinned №12 window regression (48³ rows) | −2.10·10⁻² | 5.70·10⁻³ | **−3.69** |
| №13 window A regression (96³ rows) | −7.77·10⁻³ | 2.06·10⁻³ | **−3.78** |
| №13 window B regression (96³ rows) | −2.01·10⁻³ | 6.39·10⁻⁴ | **−3.14** |

The scheme's injection ceiling is `dt²·P/2 ≈ 2·10⁻⁴` per time unit —
two orders below the loss. The pinned protocol is a **slowly decaying
forced-decay state**, and the 2/3 truncation (k_crit = 16 < k_η = 19 at
48³) acts as an additional sink: the cascade flux arriving at the
truncation shell is discarded. The 96³ at the same protocol time sits
deeper into the decay (more dissipation range), hence Re_λ off-attractor
and a steeper band. **No grid size fixes a Kolmogorov test on a
decaying climate** — the escape moves to a forced-stationary protocol
variant (ROADMAP R7), a NEW pre-registered design.

Every committed number of the module stays valid as a property of the
protocol's sampled state; the "stationary ensemble" adjective is
corrected program-wide (the №13 protocol carries the
`energy_budget_diagnosis` block; №17's magnitude comparison inherits the
same diagnosis).

## 4. What the secondary axis says

The κ_S(Δ) plateau survives at 96³ (window A, the №5 family): the
near-Gaussian shield is grid-independent. The r(Δ) = b·N⁽¹⁾/N_G(0) axis
at 96³ is reported (never gated): the channel is O(1) at the resolved
widths on the 96³ fields as well.
