# ROADMAP.md — open axes and the next experiments

Everything below is ordered by (value ÷ cost), with the machinery that
already exists and the gate that would make the result falsifiable. The
v4 module measured every axis it could reach on the committed 48³ and
96³ trajectories; the remaining axes need either a **forced-stationary
protocol** (the shared escape discovered by No.13 — see R7) or more
independent draws (the campaign driver of No.14 is parameterized by the
target stream count).

---

## R1 — the resolved cascade: 96³ (or lower-ν) P5b rerun — **EXECUTED as Research No. 13 (2026-12-11), with a filed structural finding**

*(The 48³-accessible subset was No. 9; the plan was pre-registered and later
removed from the tree by the author's decision; the designated executor
`code/13_resolution_96.py` ran to completion with the two-window spin-up study.)*

**Executed.** `p13m_resolution_96.json`: **W2 PASS** — `k_max/k_η = 4.34`
Nyquist (2.90 dealias-limited) from the run's own ε: the resolution
corner the ladder could not reach is real. **W3 PASS** — the forward
base `N_G(0) > 0` on 24/24 snapshots of the extended window, at ~4.8×
lower energy than the 48³ window: the sign claim is energy-scale
invariant. **W1/W4/W5 FILED**, not hidden: the plan's core assumption —
that the pinned ε = 5.6·10⁻³ carries over to 96³ — is refuted by the
run. The diagnosis is structural: the protocol's energy budget is
**decay-dominated** (`dE/dt = −2.0·ε_visc` on the fresh probe, `−3.7·ε_visc`
on the pinned-window regression; the scheme's injection ceiling
`dt²·P/2 ≈ 2·10⁻⁴` per time unit is two orders below the loss), so the
96³ state at the same protocol time sits deeper into the decay, the
band `k ∈ [4, 9]` sits at `k·η = 0.36–0.81` (dissipation-straddled,
slope −6.44), and the Kolmogorov test fails **for a reason that no
grid size fixes**.

**Consequence (the program-level correction).** The "stationary
ensemble" language of the whole module is corrected to "the sampled
window of a slowly decaying forced-decay state": every committed number
stays a valid property of the protocol's sampled state, but the
interpretation is re-anchored (No.13's `energy_budget_diagnosis` block,
computed from the committed rows, is the evidence).

**The escape moved to R7** (below): a forced-stationary protocol variant,
pre-registered afresh.

## R2 — between-run ensemble: the forcing-stream axis — **EXECUTED as Research No. 8 (2026-12-11)**

*(unchanged: `08_multistream_ensemble.py`, 96/96 forward at k = 4; the
protocol-true claim is now qualified by the №12/№15 state census.)*

## R3 — the b-sweep of Route B across filter widths — **EXECUTED as Research No. 11**

*(unchanged: the channel is O(1) at every resolved width and decays with
Δ; the blanket hypothesis refuted and recorded.)*

## R4 — the even channel on the resolved run — **OPEN, re-scoped to the forced-stationary protocol (R7)**

The even s²-channel scatter (median 0.66, spread [0.10, 2.59]) cannot be
resolved on a decaying state: the №13/№17 diagnosis showed the decay
stage is a confounder for every magnitude comparison. The even-channel
test moves to the R7 protocol, where two solvers at TRUE stationarity
become comparable.

## R5 — the number of forcing streams — **EXECUTED as Research No. 14 (k = 16) + the No.15 sampling plan**

**Executed.** `p14n_stream_campaign.json`: six fresh forward streams
S11–S16, pool k = 16, 384 snapshots. **The hierarchical t(15) interval on
N_G(0) closed tighter: [+3.78, +4.18]·10⁻⁴, t = 42.3** (k = 10:
[+3.81, +4.23]·10⁻⁴, t = 43.9). Census: **16/16 forward** — no
backscatter draw. Gates Y1–Y5 all pass.

**The quantified continuation (№15's plan).** The projected hierarchical
half-width of N_G(0): 1.26·10⁻⁵ at k = 16 (the plan
band holds), 4.5·10⁻⁵ at k = 30, 3.5·10⁻⁵ at k = 50, with the expected
backscatter draws 1.6 / 3.0 / 5.0. The campaign driver
(`14_stream_campaign.py`, `NEW_SEEDS` list) is parameterized: the 30–50
campaign is a compute run, not a design problem.

## R6 — documentation of the branch-chain landing — **EXECUTED (v4)**

`push_packages/no5..no12` now exist with the per-study structure (files/
mirror + README + MANIFEST), assembled from the landed v4 payload. Per
the maintainer's explicit request the packages carry **no push scripts
and no push instructions** — assembly is manual, the landing is done by
the maintainer alone.

## R7 — **[new, highest value]** the forced-stationary protocol variant

**Status update (2026-12-12, protocol v5.1): stage 1 EXECUTED as Research No. 19** (`p19s_forced_stationary`, 48³). The pre-registered first-order calibration froze **P_INJECT = 13.98** (rate 6.6427·10⁻⁵ per unit time at the pinned 0.1, 300 draw pairs; `target_loss_total` = 9.29·10⁻³, frozen before the main run). D1 bitwise, B0 frozen, the forward base 24/24 (+1.76·10⁻³); FILED (B1/B2/B4/W4/W4b/W5): the first-order balance overshoots — the forced equilibrium sits at **Re_λ 219.7** (k_η = 20.7, k_max/k_η = 1.16), the Route-B share climbs to **0.63**, the slope −2.34 and the C_K fit 2.30 leave their bands, and the budget residual |dE/dt| = 8.2·10⁻³.

**Stage 2 EXECUTED as Research No. 20 (2026-12-12, v5.1)** (`p20t_forced_stationary_stage2`): the Re-targeted calibration measured the map Re_λ(P) over the registered ladder {10, 31.64, 3.33, 1.11} — monotone, strongly curved, and **no point equilibrated within the 6400-step cap** (`n_equilibrated = 0`), so the freeze came from the log-log fit of the map (max rel residual 0.049 ≤ 0.10, target Re 165): **P_STAR = 0.98**. At the frozen P: **C2 PASSES — Re_λ 172.9 INSIDE [150, 180]**, the forward base 24/24 (+1.0·10⁻⁴); FILED (C1/C3/W4/W4b/W5): the budget residual |dE/dt| = 1.2·10⁻³ (the P_in/ε accounting does not close at the cap), the slope −4.50, the C_K fit 0.95 and the Route-B share 0.52 leave their registered bands — the deviation is a property of the achieved-state calibration, recorded with the full curve. The escape is registered as **stage 3: the ν-matched variant** (move Re_λ by ν at held stationarity — the №9 ladder direction), which decouples the band-shape gates from the 48³ resolution ceiling; №19's B3 (96³) and B5 (cross-method) stages stay registered pending the stage-3 protocol. What the stage settles positively: the Route-B share and the forward base extend across both stationary-side states (share 0.63 at Re_λ 219.7 — №19; 0.52 at Re_λ 172.9 — №20) — the coherence claims are not artifacts of the forcing strength.

**Why.** No.13 measured the reason the Kolmogorov test cannot pass on
this protocol at ANY grid: the injection ceiling `dt²·P/2` is two orders
below the measured loss. The fix is a NEW protocol (no tuning of the
pinned one): raise `P_INJECT` so the budget balances (the first-order
design basis: the measured loss at the 48³ window (`target_loss_total`
= 9.29·10⁻³ per the pinned protocol) ⇒ `P_INJECT` set by a short
calibration run, then frozen), keep ν, dt, the filter and the
diagnostics identical.

**What it unlocks.** (i) the W4 Kolmogorov test at 96³ becomes well-posed
(the band stops drifting); (ii) the No.17 cross-method comparison
becomes magnitude-meaningful (two solvers at TRUE stationarity);
(iii) the even channel (R4) gets its resolved test; (iv) the b-shift
ratio and C_K acquire honest ensemble errors at a fixed climate.

**Gates to pre-register (sketch).** B1 the energy budget closes:
`|dE/dt| ≤ 0.05·ε_visc` over the window; B2 Re_λ ∈ [150, 180] at 48³;
B3 the 96³ W1–W5 block re-registered unchanged.

## R8 — **[re-written by the atlas, Research No. 25 (2026-12-14)]** the 30–50-stream campaign completion

The №14 driver at `NEW_SEEDS` extended to seeds 424258+ (the №15 plan's
k = 30/50 rows): the pooled N_G(0) half-width → 4.5·10⁻⁵ / 3.5·10⁻⁵, the
backscatter census p̂ to its CP interval at the larger k, and the
conditional r to its asymptotic width. Linear in compute; the machinery
is complete and resumable.

**The identifiability budget re-aims this item (chain B4, `p25x`).** The
selection percentile is saturated: at c* = 8.25·b ≥ 2b it equals 2/3
exactly, with 1σ = 0 and a 163σ saturation margin (No. 25). The honest
targets are the relative SE of r: 5 % → 1.3 forward streams (≈ 0.11 h),
3 % → 3.6 (≈ 0.3 h), 1.5 % → 14.2 (≈ 1.2 h), 0.5 % → 128.2 (≈ 10.7 h).
R8 is therefore a measurement-precision task at modest stream counts,
and its goal statement is the identifiability table of №25 — not the
bare stream count.

## R9a — **[new, atlas v2]** the lemniscate track audit continuations

Research No. 26 (`p26x`) registered the wave device on eight lemniscates
(track invariance W1, pure-phase action W2, bilinear tilt law W3). The
registered continuations: (a) the tilt channel on a **3-D** guided wave
with torsion (the osculating plane rotates — does the b-rotation track
the Frenet frame exactly?); (b) the even-channel functional sweep at
2b/3b on the wave field (the zero-cost falsifier of chain A1's linearity
law); (c) the wave-device image in the module's own functionals: the
helix phase shift θ_b as the measured analogue of the coherence channel.

## R9 — **[new]** the external-reference anchor (JHTDB)

The module's numbers are self-contained; the review asked for an
independent anchor. The design: a documented, token-based JHTDB
comparison tool (`tools/jhtdb_compare.py`, offline-report mode now) plus
the R7 protocol as the internal independent-method anchor (No.17
established the sign-level cross-method agreement). With R7 landed, the
C_K/Re_λ curve joins the literature compilation honestly.

## R10 — **[new, v5.1]** the natural-forcing response — **EXECUTED as Research No. 21 (2026-12-12)**

The question behind R7's own physics motivation: real geophysical
turbulence is forced by the sun, the moon, the wind and the water cycle —
do the headline claims survive that modulation? №21 anchors every
modulation parameter in the literature (Kopp & Lean 2011; NOAA M2 =
12.42 h; Munk & Wunsch 1998; Garratt 1977; Wieringa 1977; Yu 2007; the
Wang 2002 turnover anchor) and bridges the timescales through the №20
state's own measured T_LO = 22.12 protocol time units. The base state is
№20's trajectory bitwise. Verdict: the structural block holds on all
four profiles (N0 bitwise, N1, N2, N3 24/24, N5, N6, N7a, N7c); FILED on
all four: N4 — the Route-B share mean sits ABOVE the band (solar 0.4166 ·
tidal 0.4166 · wind 0.4338 · water 0.4159 against [0.10, 0.30] — the four
modulations agree to 0.006 while the state's own drift is larger),
diagnosed as state-dependence, not modulation failure. N7b passes on
wind (corr(eps, m) = 0.737); N7c passes on water (exactly one burst). Registered continuations: the
full-period solar/tidal response (T_day/T_LO = 45, T_M2/T_LO = 23.29 —
a compute axis) and the R7 stage-3 ν-matched protocol, which gives the
share band its stationary reference.

## Non-goals (deliberate)

* **No tuning.** No threshold, seed, filter or fit window was adjusted
  to make a gate pass; the v4 pass FILED its failures (№12 X2, №13
  W1/W4/W5, №17 R2/R3/R4/R6) with diagnoses and escapes instead.
* **No hidden gate failures.** Every gate verdict of the
  new studies is recorded inside its protocol (№13's
  W0b port bug, №17's R2/R3/protocol-time re-registrations, №15's CP
  constant correction) — a re-registered gate is *stronger or
  differently scoped*, never simply loosened.
* **No new physics inputs.** The module still has exactly one numeric
  input: `b = 1/(4π + 2√3)`; №18 measures what the data say about it.
* **No engine changes.** `p4_dns_les.py` stays the pinned byte-identical
  copy; every DNS-based result of the module is bitwise traceable to it
  (№13's W0b and №16's F1 reproduce the pinned rows bitwise in the
  producing environment).
