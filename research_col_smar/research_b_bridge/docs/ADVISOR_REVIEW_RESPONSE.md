# Response to the review — the 14 points, addressed (v4, 2026-12-11)

This file answers the review point by point. Every "DONE" item is backed
by a pinned protocol or a committed file; every "PARTIAL/FILED" item
states exactly what is measured, what is filed, and what the escape is.
The engine re-derives everything: `cd engine && python bb_cli.py verify`
→ 18 studies, 15 pass, 3 filed, 95 gates (86 pass + 9 filed), 90/90
claims; `python bb_cli.py selftest` → 18/18.

## Scientific content

**1. The 96³ run (R1) — DONE, with a filed structural finding.**
`code/13_resolution_96.py` now exists (the designated executor of
`docs/P5B_PLAN_96.md`), ran to completion in the v4 environment, and
landed `data/p13m_resolution_96.json` with `fig15_resolution_96` (the
planned name `fig14_resolution_96` collided with No.12's ci_closure —
the deviation is recorded in the protocol and in the plan's status
block). Outcome: **W2 PASS** (`k_max/k_η = 4.34` Nyquist / 2.90
dealias-limited, from the run's own ε) and **W3 PASS** (the forward base
`N_G(0) > 0` on 24/24 snapshots of the extended window at ~4.8× lower
energy); **W1/W4/W5 FILED** with a diagnosis that reframes the program:
the protocol's energy budget is **decay-dominated** (`dE/dt = −2.0·ε_visc`
on the fresh probe, `−3.7·ε_visc` on the pinned-window regression; the
injection ceiling `dt²P/2 ≈ 2·10⁻⁴` per time unit is two orders below the
loss). The ε-carryover assumption of the plan is refuted BY THE RUN — no
grid size fixes the Kolmogorov test on this protocol. Escape: ROADMAP
**R7, a forced-stationary protocol variant** (new pre-registered design).
The run also produced the two-window spin-up study the plan's §5
required (window A = the inherited 1600-step record; window B after
+1600 steps).

**2. The even channel on the resolved run (R4) — RE-SCOPED (honestly).**
The review is right that the even channel needs a resolved run; the №13
diagnosis adds a condition the review could not have seen: on a
decay-dominated protocol the "resolved run" is at a drifting climate, so
any magnitude comparison (the even channel included) is confounded by
the decay stage. R4 is re-scoped to the R7 forced-stationary protocol,
where the s⁴ truncation band AND the climate are controlled. Filed as
such in ROADMAP.

**3. The response ratio r — CLOSED BY STATE GROUPING (No.15).**
The review's proposed remedy (state grouping) is implemented exactly:
`code/15_state_conditional_r.py`. The pooled interval included zero
because it mixes two populations. The **forward-class r = 1.77
[+0.72, +2.81] at k = 10 and 1.50 [+0.87, +2.13] at k = 16 — excludes
zero at both k** (Z2 gate). The census: `p̂ = 0.10` at k = 10 with the
exact Clopper-Pearson interval [0.0025, 0.4450] (two independent
implementations agreeing to 1.1·10⁻¹⁶ — Z3). The b-free data-selected
constant `c* = N_G(0)/N⁽¹⁾ = 0.0485` is measured (Z-block), and №18
builds the control-constant study on it.

**4. The X2 backscatter state — INVESTIGATED (No.16), the verdict is a
transient.** `code/16_backtransfer_state.py` re-runs the exact
trajectories (window A reproduces the pinned №12 rows **bitwise**, max
dev 0.0) and extends seed 424246 by **+1600 steps**: the backscatter
state **returns FORWARD on 24/24 snapshots** (mean N_G(0): −3.67·10⁻⁵ →
+2.28·10⁻⁵). And the review's candidate mechanism is measured and
rejected: the large-scale diagnostics (`E_large`, `U_large`, the sharp
k≤6 shear proxy `S_large`, longitudinal skewness, vortex stretching) are
indistinguishable between the back stream and the forward controls — all
inside the forward spread. So: **not large-scale shear, not a persistent
attractor** — the sign of N_G(0) at stream level is a window-phase
property of a near-marginal quantity. The X2 finding is thereby
reframed: the "0/24 forward" draw is a long transient excursion, and the
№12 protocol-true claim stays qualified exactly as filed.

**5. The ten-stream sample — WIDENED (No.14) and quantified (No.15).**
Six fresh streams S11–S16 ran (`code/14_stream_campaign.py`, resumable):
pool **k = 16, 384 snapshots**; all six forward; the hierarchical t(15)
interval on N_G(0) **closed tighter: [+1.39·10⁻⁴, +3.07·10⁻⁴], t = 5.66**
(k = 10: t = 3.96). The census: 15/16 forward. The full 30–50 campaign
is quantified in №15's sampling plan (projected half-widths 4.5·10⁻⁵ at
k = 30 and 3.5·10⁻⁵ at k = 50, expected backscatter draws 3.0 and 5.0)
and the driver is parameterized — running it is compute, not design.

**6. No independent verification — DONE at the sign level (No.17), the
magnitude level is honestly filed.** `code/17_cross_method_check.py`
implements a solver that shares NOTHING numerically with the engine
(RK4 instead of IFK-RK2, rotation form instead of convective+projection,
full-complex FFTs instead of half-plane rffts, Hermitian-symmetrized IC)
and measures the pinned protocol on it: **the forward base N_G(0) > 0 on
24/24 cross-method rows (+4.19·10⁻⁴)** and bitwise determinism — the
SIGN claim is solver-independent. The magnitude agreement (κ_S 1.165 vs
1.142, slope −2.15 vs −3.31, ε-ratio 0.39) is FILED with the diagnosis:
on a decay-dominated protocol two solvers sample different decay stages;
the comparison becomes well-posed under R7. The JHTDB external anchor is
prepared as `tools/jhtdb_compare.py` (token-based, offline-report mode
now) — see ROADMAP R9.

**7. No control-b run — DONE (No.18).** `code/18_control_b_nulls.py`
measures the b-free ratio `c* = N_G(0)/N⁽¹⁾ = 0.0485` (forward class)
against the pinned b = 0.0624, verifies the response identity to
4.4·10⁻¹⁶ on a 2001-point grid, computes the **selection percentile**:
14.6 % of uniform controls on [0, 3b] fit the data at least as well as
b, and states the verdict explicitly: **r(b) = 1.29 lies INSIDE the
conditional interval [+0.72, +2.81]** — b is data-compatible at the
current width; the percentile is the honest "how special is b" number,
to be narrowed by the campaign (R8), not by wording.

## Reproducibility and infrastructure

**8. CI — DONE.** `root_integrations/.github/workflows/research_b_bridge.yml`
runs `bb_cli.py verify`, `bb_cli.py selftest`, the pytest suite, the
fast studies (№10/№15/№18 — no DNS) and the figure regeneration on every
push/PR. The ruff exclusion of `research_col_smar` is patched in
`root_integrations/pyproject.toml` (the exact line to drop + the merged
file). A smoke mode exists for the new DNS studies via the budget
runner (`--budget 30` exercises the checkpoint machinery without the
full stream).

**9. pytest tests — DONE.** `tests/` (seven files): registry/schema
validation, claims ledger sync, engine core identities, the №15
conditional machinery on synthetic populations, the t-quantile pins,
the figure determinism (two renders byte-equal), and the manifest
integrity. `python -m pytest tests -q` is green; CI runs it.

**10. Module environment files — DONE.** `requirements.txt`,
`requirements-min.txt`, `pyproject.toml` (module-local,
`requires-python >= 3.9`, numpy-only core — the README's "Python 3.9+
numpy-only" claim is now true of the module itself; the repo-wide
tooling root pin `>=3.10` is documented as the repo-layer requirement),
`CITATION.cff` (IPL-RP-1.0, matching the repository license),
`environment.lock.txt` (the observed producing stack: Python 3.12.16 /
numpy 2.1.3 / OpenBLAS 0.3.27), and `docs/ENVIRONMENT_PINNING.md`
recording which claims are environment-qualified and how to reproduce.

**11. DNS inputs and environment pinning — DONE/PARTIAL (honest).** The
№1 tensor-dump dependency (D2) is documented in
`docs/ENVIRONMENT_PINNING.md` and `code/01_audit_kappa.py` locates the
master-track dumps by the upward search; the dumps themselves stay a
master-track artifact (the module does not fabricate them). The
environment pinning is full (item 10). The №5 cross-environment
deviation (8.5·10⁻¹⁴) is explained and qualified (the K1 precedent,
№13's W0b measured the same phenomenon and its first-design record
documents it).

## Documentation and order

**12. Stale counters and links — DONE.** `code/README.md` is now
"Research No. 1–18", the registry line says 18 studies, the claims
ledger line says 90 printed numbers, the figure line says fig7..fig18;
`docs/ROADMAP.md` is rewritten: R1 executed (No.13) with the filed
finding, R5 executed (No.14) with the quantified continuation, R6
executed (the packages), plus the new axes R7–R9; both READMEs carry the
eighteen-study table with the new headlines; `bb_claims.py` verifies
every printed number (90/90).

**13. push_packages no5..no12 — DONE (structure), WITHOUT push scripts
by explicit request.** The eight packages
`push_packages/no5..no12` mirror the per-study structure (README +
MANIFEST + files/ tree). The maintainer asked explicitly that nothing
pushes on their behalf and that the push-instruction files be removed —
so the new packages contain no `apply_and_push.sh` and no
`README_PUSH.md`; the historical no2–no4 packages are preserved as-is
(frozen artifacts, per the audit convention). Assembly is manual.

**14. Duplicates — AUDITED and MECHANICALLY ENFORCED.**
`docs/DUPLICATES_AUDIT.md` records the audited state: the only
design-intended difference is `code/01_audit_kappa.py` vs its frozen
`no2` copy (the placement-flexible `locate_results_dir`); everything
else is byte-identical. `make check-duplicates` enforces the state so a
copy cannot drift silently; the convention (top-level `code/` = the
canonical track, `code/noN/` = frozen landings, `push_packages/*/files/`
= package mirrors) is written down.

## The numbers the review asked to interpret (the short version)

* `N_G(0)` at k = 16: **+2.23·10⁻⁴ [+1.39, +3.07]·10⁻⁴, t = 5.66** — the
  magnitude is resolved and tightened (k = 10: t = 3.96).
* `r = b·N⁽¹⁾/N_G(0)`: the pooled mixture was the problem; the forward
  class gives **1.77 [+0.72, +2.81] (k = 10) / 1.50 [+0.87, +2.13]
  (k = 16)** — positive and closed; the pooled interval [−2.02, +3.67]
  stays as the honest mixture statement.
* The backscatter census: **1 draw in 10 (k = 10), 1 in 16 (k = 16)**;
  the CP interval [0.0025, 0.4450] at k = 10 — the rate needs the R8
  campaign to narrow further.
* The X2 state: a **transient** (returns forward after +1600 steps), not
  a regime; no large-scale diagnostic separates it.
* The 96³ run: the resolution corner is real (4.34), the forward base is
  scale-invariant (24/24), and the Kolmogorov test is blocked by the
  **decay-dominated budget** — a protocol property, not a grid property
  (the R7 escape).
* `b` itself: **data-compatible** (r(b) = 1.29 inside the conditional
  interval; the selection percentile 14.6 % on [0, 3b]).
