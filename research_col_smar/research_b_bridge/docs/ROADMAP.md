# ROADMAP.md — open axes and the next experiments

Everything below is ordered by (value ÷ cost), with the machinery that
already exists and the gate that would make the result falsifiable. The
v2 module measured every axis it could reach on the committed 48³
trajectory; the remaining axes need either a bigger grid or independent
runs — both are compute questions, not design questions.

---

## R1 — the resolved cascade: 96³ (or lower-ν) P5b rerun **[highest value]**

*(The 48³-accessible subset of this axis — the viscosity ladder — is now
EXECUTED as Research No. 9: `09_viscosity_ladder.py`,
`data/p9i_viscosity_ladder.json`, figure fig11. The 96³ rerun itself
remains open.)*

**What it unlocks.** The Route-A side of the universality-curve position.
At 48³ the fit band 4–9 sits at k·η ≈ 0.21–0.47 with slope −3.35 — no
inertial range, so the 5/3-based Route A is ill-posed (No. 4 §5). No. 5
turned that verdict into a directed curve (C_K-implied: 4562 → 6.4 as
Δ widens), but the physical plateau needs a resolved spectrum.

**Machinery.** `p5b_resolution_96.py` (master track) for the DNS; the
whole No. 4–6 measurement stack runs on the snapshots unchanged.

**Design.** Same forcing protocol at 96³ (or 48³ with ν lowered until
k_max/k_η ≥ 2 and the band slope ≥ −1.9); 24-snapshot stationary
ensemble; rerun №4 + №5 + №6 unchanged.

**Gates to pre-register.** (i) free-slope in band 4–9 within −1.9…−1.6;
(ii) C_K^fit ∈ [1.2, 1.9] (the classical range); (iii) the two-route
consistency gap at Δ = 4 dx within a factor 2 of 1 (vs the ×4.8 mismatch
at 48³); (iv) the b-shift ratio `b·N⁽¹⁾/N_G(0)` reported on the resolved
run — the O(1) claim of No. 4 gets its resolved-cascade test.

## R2 — between-run ensemble: the forcing-stream axis — **EXECUTED as Research No. 8 (2026-12-11)**

**What it unlocks.** Every v2 number inherits ONE forcing realization of
the committed P4 protocol. An ensemble of independent runs (same engine,
different seeds — e.g. 8 streams × 24 snapshots) turns the DNS-side
quantities into distributions with errors, mirroring what No. 7 did for
the synthetic class.

**Executed.** `08_multistream_ensemble.py` (four streams: 424242-424245, one
stream bitwise-reproduces the canonical run as the S1 gate; population
statistics in `data/p8h_multistream.json`, figure fig10).

**Gates.** (i) `N_G(0) > 0` on ≥ 99 % of the pooled snapshots (the
forward-base claim as a population statement); (ii) the b-shift ratio
1.08–1.13 holds within the pooled spread; (iii) `C_dyn²(0)` sign
fraction reported with an error bar (is 87.5 % backscatter a run property
or a universal?).

## R3 — the b-sweep of Route B across filter widths

**What it unlocks.** No. 5 measured the static N_G(Δ) curve; the
*b-response* of Route B as a function of Δ (is `b·N⁽¹⁾/N_G(0)` ≈ 1.1 only
at Δ = 4 dx, or across the family?) is the last unmeasured axis of the
coherence channel's filter dependence.

**Machinery.** №4's sweep loop with `gh` from №5's configuration cache —
one script parameter.

**Gates.** the odd-channel insertion check per Δ (≤ 5·10⁻³, the No. 4/6
convention); the ratio `b·N⁽¹⁾/N_G(0)` reported per Δ (sharp + Gaussian).

## R4 — the even channel on the resolved run

**What it unlocks.** The even s²-channel of the Germano numerator — the
one object the response calculus reproduces only qualitatively on
synthetic fields (median 0.66, spread [0.10, 2.59] over 16 realizations,
No. 7 §3.3) — has never been tested against a *resolved* cascade where
the s⁴ truncation band is controlled. R1's run provides it.

**Gates.** the measured/predicted ratio reported with the run-to-run
spread; no pass/fail until the scatter is understood (the No. 7 honesty
convention).

## R5 — documentation of the branch-chain landing for No. 5–7

**What.** `push_packages/no5..no7` generated from the v2 payload with the
same per-study structure (README_PUSH + PR template + apply_and_push.sh +
MANIFEST + files/), if the per-study PR history is wanted. The preserved
no2–no4 packages stay untouched (historical artifacts).

## Non-goals (deliberate)

* **No tuning.** No threshold, seed, filter or fit window was adjusted to
  make a gate pass; the three gate sets that failed on first design
  (№6's 1e-6 precision floor, №7's fraction band and even-channel
  convention) were corrected to the documented conventions of No. 2/3/4,
  with the failed first runs and the reasons recorded in the audit.
* **No new physics inputs.** The module still has exactly one numeric
  input: `b = 1/(4π + 2√3)`.
* **No engine changes.** `p4_dns_les.py` stays the pinned byte-identical
  copy; every DNS-based result of the module is bitwise traceable to it.
