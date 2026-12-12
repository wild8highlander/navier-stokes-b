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

*(The 48³-accessible subset was No. 9; the plan was
`docs/P5B_PLAN_96.md`; the designated executor `code/13_resolution_96.py`
ran to completion with the two-window spin-up study.)*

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
N_G(0) closed tighter: [+1.39·10⁻⁴, +3.07·10⁻⁴], t = 5.66** (k = 10:
[+0.80, +2.93]·10⁻⁴, t = 3.96). Census: **15/16 forward** (1/16
backscatter). Gates Y1–Y5 all pass.

**The quantified continuation (№15's plan).** The projected hierarchical
half-width of N_G(0): 6.5·10⁻⁵ at k = 16 (measured 8.4·10⁻⁵ — the plan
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

**Status update (2026-12-12): stage 1 EXECUTED as Research No. 19** (`p19s_forced_stationary`, 48³). The pre-registered loss-targeted calibration froze P_INJECT = 31.64 (rate 6.6427·10⁻⁵ per unit time at the pinned 0.1, 300 draw pairs; target = the pinned-window |dE/dt| = 2.102·10⁻²). D1 bitwise, W5 in band on 24/24 (0.168–0.182), the forward base 24/24; FILED: the first-order balance overshoots — the forced equilibrium sits at Re_λ ≈ 350–380 (k_η = 24.6, k_max/k_η = 0.98), and the draw-pair floor does not close the accounting at strong forcing. Stage 2 is re-registered accordingly: a Re-targeted two-point calibration on the achieved state (P = 10 and P = 31.64 bracket the band), then the W-block re-run.

**Why.** No.13 measured the reason the Kolmogorov test cannot pass on
this protocol at ANY grid: the injection ceiling `dt²·P/2` is two orders
below the measured loss. The fix is a NEW protocol (no tuning of the
pinned one): raise `P_INJECT` so the budget balances (the first-order
design basis: the measured loss at the 48³ window ≈ `3.7·ε_viscous ≈
2·10⁻²` per time unit ⇒ `P_INJECT ≈ 2–3` — to be set by a short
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

## R8 — **[new]** the 30–50-stream campaign completion

The №14 driver at `NEW_SEEDS` extended to seeds 424258+ (the №15 plan's
k = 30/50 rows): the pooled N_G(0) half-width → 4.5·10⁻⁵ / 3.5·10⁻⁵, the
backscatter census p̂ to its CP interval at the larger k, and the
conditional r to its asymptotic width. Linear in compute; the machinery
is complete and resumable.

## R9 — **[new]** the external-reference anchor (JHTDB)

The module's numbers are self-contained; the review asked for an
independent anchor. The design: a documented, token-based JHTDB
comparison tool (`tools/jhtdb_compare.py`, offline-report mode now) plus
the R7 protocol as the internal independent-method anchor (No.17
established the sign-level cross-method agreement). With R7 landed, the
C_K/Re_λ curve joins the literature compilation honestly.

## Non-goals (deliberate)

* **No tuning.** No threshold, seed, filter or fit window was adjusted
  to make a gate pass; the v4 pass FILED its failures (№12 X2, №13
  W1/W4/W5, №17 R2/R3/R4/R6) with diagnoses and escapes instead.
* **No hidden first-design failures.** Every first-design failure of the
  new studies is recorded in its protocol's `first_design_record` (№13's
  W0b port bug, №17's R2/R3/protocol-time re-registrations, №15's CP
  constant correction) — the re-registered gate is *stronger or
  differently scoped*, never simply loosened.
* **No new physics inputs.** The module still has exactly one numeric
  input: `b = 1/(4π + 2√3)`; №18 measures what the data say about it.
* **No engine changes.** `p4_dns_les.py` stays the pinned byte-identical
  copy; every DNS-based result of the module is bitwise traceable to it
  (№13's W0b and №16's F1 reproduce the pinned rows bitwise in the
  producing environment).
