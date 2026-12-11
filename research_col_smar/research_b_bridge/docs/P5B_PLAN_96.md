# P5B-PLAN_96.md — the 96³ resolution plan for the b-bridge program

> **Status: EXECUTED (2026-12-11) as Research No. 13 —
> `p13m_resolution_96.json`, figure `fig15_resolution_96` (a naming
> deviation from the planned `fig14_resolution_96`, recorded in the
> protocol: fig14 is taken by No.12's ci_closure). Outcome: **W2+W3
> PASS** (k_max/k_eta = 4.34 from the run's own eps; the forward base
> N_G(0) > 0 on 24/24 snapshots at ~4.8x lower energy) and **W1/W4/W5
> FILED** with a structural diagnosis the plan did not anticipate: the
> protocol's energy budget is **decay-dominated** (dE/dt = -2.0x
> eps_viscous on the fresh probe, -3.7x on the pinned-window
> regression; the injection ceiling dt^2*P/2 ~ 2e-4 per time unit is
> two orders below the loss), so the eps-carryover assumption of §1 is
> refuted by the run and the band k in [4, 9] sits at k*eta = 0.36-0.81
> (dissipation-straddled) at ANY grid size. The escape of section 5
> moved to ROADMAP **R7: a forced-stationary protocol variant** (new
> pre-registered design; P_INJECT raised to balance the measured loss).
> The original plan text below is preserved unchanged for the record.**
>
> --- (original plan, pre-registered 2026-12-11) ---
>
> **Status:** plan (pre-registered design, not yet executed). Designated
> escape of `docs/ROADMAP.md` R1, built on the measured ladder of
> Research No. 9 and the interval machinery of No. 10/No. 12.
> Designated executor: `code/13_resolution_96.py` → protocol
> `data/p13m_resolution_96.json` (+ figure `fig14_resolution_96`).
> Companion reading: `theory/09_viscosity_ladder.md` (why 48³ cannot
> host Route A), `docs/NUMBERS_GUIDE.md` §interval.
> *(Русская версия: `docs/P5B_PLAN_96_RU.md`)*

---

## 0. Executive summary

1. **What it buys:** at n = 96 the canonical protocol (ν = 0.0035, forced,
   Re_λ ≈ 160) reaches **k_max/k_η = 2.52** (Nyquist; 1.68 dealias-limited)
   against 1.24 / 0.84 at 48³ — the resolution/Reynolds corner that
   Research No. 9 proved unreachable at 48³. The fit band k ∈ [4, 9] then
   spans k·η ≈ 0.21–0.47 — an *inertial* band by the k·η < 0.5 convention —
   so the Route-A side of the universality curve becomes **well-posed for
   the first time in this program**: the C_K fit measures turbulence, not
   the dissipation range.
2. **What it costs:** one stream = 1840 steps (spin-up 1600 + 24 × 10) at
   ~9.4× the 48³ per-step cost ≈ **42 min** on this machine class, working
   set **< 150 MB** (the 96³ state is 21 MB per field). No new machinery:
   the pinned engine `p4_dns_les.py` takes the grid as a parameter, and the
   master track has already run 96³ in this code family
   (`reference/p5b_resolution_96.json`: n = 96, dt = 0.002, T_end = 6,
   checkpointed chunks).
3. **Gates, pre-registered (W1–W5):** trajectory sanity, resolution
   achieved, forward fraction, **the Kolmogorov test** (slope in
   [−1.9, −1.4] and C_K fit in [1.2, 1.9] on the same band), and Route-B
   stability. W4 is the study's payoff *and* its falsifiability: if it
   fails, the negative result extends the ladder's resolution curve to a
   second point and is filed, not tuned away.
4. **What it inherits from No. 12:** the 48³ target it must reproduce is
   now a number with a **closed interval** — the pooled N_G(0) at k = 10
   streams resolves the coherence channel's magnitude, so the 96³ run
   tests universality *across resolution*, not against a point estimate.

---

## 1. Why: the measured trade-off, and the corner it cannot reach

Research No. 9 measured the ladder ν ∈ {0.0035 → 0.01} at 48³: Re_λ falls
166.9 → 61.7 while k_max/k_η rises 1.24 → 3.32, the band slope steepens
−3.34 → −9.73, and the Route-A C_K fit collapses 3.19 → 0.11. The verdict:
**at 48³ no (ν, forcing) setting makes the classical Route-A evaluation
well-posed** — raising resolution always costs the Reynolds number that the
band needs.

The ladder also fixes the target quantitatively. With the pinned
ε = 5.6146e-3 (No. 10 pooled estimate) and ν = 0.0035, the Kolmogorov
wavenumber is k_η = (ε/ν³)^{1/4} = **19.0 grid units**. The corner the
program needs is k_max/k_η ≥ 2 at Re_λ ≥ 150:

| grid | k_max/k_η (Nyquist) | dealias-limited | Re_λ (canonical protocol) |
|---|---|---|---|
| 48³ (pinned) | 1.26 | 0.84 | 166.9 |
| **96³ (this plan)** | **2.52** | **1.68** | **≈ 160 (gate W1)** |
| 112³ (fallback) | 2.94 | 1.95 | ≈ 160 |

At 96³ the SAME band k ∈ [4, 9] that sat at k·η ≈ 0.21–0.47·(48/96)⁻¹…
(k·η = 0.42–0.94 at 48³, straddling the dissipation range) moves to
**k·η ≈ 0.21–0.47** — squarely inertial. This is the single knob the
ladder could not turn.

## 2. Feasibility: evidence inside this repository family

* The **engine is grid-parameterized**: `p4_dns_les.py` constructs its
  wavenumbers, dealiasing mask and rhs from `N` (the 48³ runs are one
  instantiation). No physics change is required for n = 96 — only the
  constants block and the cache/protocol plumbing (the No. 11/№12
  trajectory-cache convention applies verbatim).
* The **master track already ran 96³** in this code family:
  `reference/p5b_resolution_96.json` (n = 96, ν = 0.01, dt = 0.002,
  T_end = 6, IFK-RK2, 2/3-dealiased, checkpointed chunks) — the Taylor–Green
  protocol, not the forced b-bridge protocol, but the same spectral
  machinery at the same grid.
* The **cost model is measured, not assumed**: the 48³ stream (1840 steps)
  runs ~4.5 min on this machine class (No. 8/№11/№12 logs); the FFT cost
  factor to 96³ is (96/48)³·(log 96/log 48) ≈ 9.4 → **≈ 42 min/stream**;
  at 112³ ≈ 15.5× ≈ 70 min/stream (the fallback's price).
* **Memory:** the 96³ spectral state is 3×96×96×49 complex128 ≈ 21 MB;
  the full solver working set stays under 150 MB — no infrastructure
  constraints.

## 3. Design: protocol P5B-bridge (`13_resolution_96.py`)

Everything is inherited from the committed P4 protocol; ONLY the grid
changes.

| constant | value | inherited from |
|---|---|---|
| grid | **96³**, dealias 2/3 (k_crit = 32) | №4 (N → 96) |
| ν, dt | 0.0035, 0.004 | №4 |
| forcing | P_INJECT = 0.1, solenoidal white-in-time, \|k\| ≤ 2.5 | №4 |
| IC + seed | the pinned construction, seed 424242 | №4 |
| spin-up | 1600 steps | №4 |
| ensemble | 24 snapshots × 10 steps | №4/№8 |
| test filter | Δ = 4 dx sharp (+ the №5 family {1,2,3,4,6} × {sharp, gauss} as the secondary axis) | №4/№5 |
| diagnostics | ε, Re_λ, κ_S(Δ), N_G(Δ), N⁽¹⁾, ⟨\|S̄\|³⟩, E(k) band fit — the №4/№10 machinery unchanged | №4/№10 |
| cache | `cache/p5b_stream_424242_n96.npz` (resumable) | №11 convention |

Derived (from the pinned ε): k_η = 19.0 grid units; k_max/k_η = 2.52
(Nyquist) / 1.68 (dealias); the band k ∈ [4, 9] sits at k·η = 0.21–0.47.

### 3.1 Gates (pre-registered; measured before any narrative is written)

| gate | threshold | meaning |
|---|---|---|
| **W1** trajectory sanity | Re_λ ∈ [150, 180] | the forced 96³ protocol lands on the same statistical attractor (a forced run is not a decay run; the TG precedent does not transfer numbers, only feasibility) |
| **W2** resolution achieved | k_max/k_η ≥ 2.3 from the run's own ε | the corner is actually reached, not assumed |
| **W3** forward fraction | ≥ 0.95 (24/24 expected) | the coherence channel stays forward at higher Re |
| **W4** the Kolmogorov test | band slope ∈ [−1.9, −1.4] AND C_K fit ∈ [1.2, 1.9] on k ∈ [4, 9] | **the payoff**: Route A well-posed; a miss is FILED (the gate-correction convention) and triggers §5 |
| **W5** Route-B stability | C_s^B/C_s,A ∈ [0.10, 0.30] | the manufactured-channel share stays in the class band measured on synthetic protocols (№7) and on the ladder (№9: 0.14–0.21) |

Secondary (reported, not gated): the κ_S(Δ) plateau at the second
resolution (№5's claim extended), the b-shift ratio r(Δ) along the filter
axis at 96³ (№11's axis at higher Re), and — if a second stream is run —
the k = 11 pooled interval update (the №12 machinery applies unchanged).

## 4. Run plan (the five commands)

```
cd research_b_bridge/code
# 1. the stream (≈ 45 min; resumable from cache on interruption)
python3 13_resolution_96.py                # → p13m_resolution_96.json (in code/)
# 2. land the protocol
mv p13m_resolution_96.json ../data/
# 3. the engine check (registry, schema, gates, claims)
cd ../engine && python3 bb_cli.py verify && python3 bb_cli.py selftest
# 4. the figures (fig14_resolution_96, en+ru, 300 dpi)
cd ../code && python3 make_figures.py
# 5. the web bundle + manifest
cd ../engine && python3 bb_cli.py export && python3 bb_cli.py manifest
```

Execution discipline: the protocol is written by the script only; the
gates are the ones in §3.1, decided by the numbers, in this order, with
no re-registration after seeing the data (the module's convention: a
first-design failure is recorded in `first_design_record`, and any gate
correction is filed in the audit, not silently swapped).

## 5. Outcomes and fallbacks

* **W4 passes** → Route A is anchored on a real inertial range; the
  two-route universality curve gains a second, higher-resolution anchor;
  the 48³ vs 96³ pair becomes the program's resolution-sensitivity
  statement (the honest error bar on every 48³ headline).
* **W4 fails with slope still steep** → the negative result is filed:
  the resolution curve (slope vs k_max/k_η) extends from the ladder's
  48³ family to 96³, and the escape moves to 112³ (≈ 70 min/stream,
  the master track's precedent grid) or to a spectral-filter band
  re-registration — through the audit, not through the gate.
* **W1 fails** (Re_λ off-attractor) → a spin-up-length study is logged
  first (the 96³ large scales need the same eddy-turnover count; 1600
  steps is the inherited value, its verification is W1's purpose).

## 6. What No. 12 contributes to this plan

The 96³ run must reproduce the 48³ coherence channel to call it
universal. Before No. 12 the target was a point estimate; after No. 12 it
is the pooled N_G(0) over k = 10 forcing streams with a **closed
hierarchical interval** — so the cross-resolution comparison has a
declared tolerance, and the 96³ counterpart inherits the same machinery
(stack → decompose → hierarchical t-interval) unchanged.
