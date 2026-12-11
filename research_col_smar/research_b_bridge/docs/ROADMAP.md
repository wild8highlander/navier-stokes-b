# ROADMAP.md — open axes and the next experiments

Everything below is ordered by (value ÷ cost), with the machinery that
already exists and the gate that would make the result falsifiable. The
v2 module measured every axis it could reach on the committed 48³
trajectory; the remaining axes need either a bigger grid or independent
runs — both are compute questions, not design questions.

---

## R1 — the resolved cascade: 96³ (or lower-ν) P5b rerun **[still highest value]**

*(The 48³-accessible subset of this axis — the viscosity ladder — is now
EXECUTED as Research No. 9: `09_viscosity_ladder.py`,
`data/p9i_viscosity_ladder.json`, figure fig11. The 96³ rerun itself
remains open.)*

*(No. 9 sharpened the axis and **removed one of its two candidate
levers**: raising the viscosity until the dissipation range enters the
box makes the fit band *steeper*, not Kolmogorov-like (slope −3.34 →
−9.73, the C_K fit collapsing 3.19 → 0.11), and it costs 63 % of the
Reynolds number. Lowering ν below the canonical 0.0035 is not available
at 48³. So at this grid the only lever left is **more resolution**.)*

*(No. 10 changed the framing of this axis: the resolution is no longer
only about the *spectrum* — it is the only lever that can shrink the
between-stream variance, which No. 10 identified as the limiting error
source of every coherence-side number. A resolved run **and** a wider
forcing ensemble are needed; either alone is insufficient.)*

**What it unlocks.** The Route-A side of the universality-curve position.
At 48³ the fit band 4–9 sits at k·η ≈ 0.21–0.47 with slope −3.35 — no
inertial range, so the 5/3-based Route A is ill-posed (No. 4 §5). No. 5
turned that verdict into a directed curve (C_K-implied: 4562 → 6.4 as
Δ widens), but the physical plateau needs a resolved spectrum.

**Machinery.** `p5b_resolution_96.py` (master track) for the DNS; the
whole No. 4–6 measurement stack runs on the snapshots unchanged.

**Design.** Same forcing protocol at 96³; 24-snapshot stationary
ensemble; rerun №4 + №5 + №6 unchanged. (The 48³ variant "raise ν until
the dissipation range is resolved" is **ruled out by №9**: it steepens
the band instead of flattening it.)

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

## R3 — the b-sweep of Route B across filter widths — **EXECUTED as Research No. 11**

**What it unlocks.** No. 5 measured the static N_G(Δ) curve; the
*b-response* of Route B as a function of Δ (is `b·N⁽¹⁾/N_G(0)` ≈ 1.1 only
at Δ = 4 dx, or across the family?) was the last unmeasured axis of the
coherence channel's filter dependence.

**Executed.** `11_b_response_filter_axis.py` (eight test-filter
configurations on the real cascade: sharp Δ/dx = 1…6, Gaussian 2/4/6),
gates **K1–K6** (reproduction of the pinned №4 rows to machine
precision, 100 % forward base at every width, the small-s odd-channel
linearity at s = 0.002, the physical-angle residual at s = b, the κ_S
shield, and the size of the channel on the resolved widths); protocol
`data/p11k_b_response_filter_axis.json`, figure fig13.

**Result.** The channel is O(1) at every resolved width (sharp 2/3/4 dx:
r = 1.93 / 1.87 / 1.10; Gaussian 2/4/6 dx: 0.88 / 0.94 / 0.91) and
**decays** with the filter width (r = 0.334 at 6 dx sharp) — the blanket
hypothesis of the first design was refuted and is recorded as such.

**Note.** The even channel (the measured s²-coefficient against N⁽²⁾) is
**reported, not gated** — the ROADMAP R4 convention, because its
realization-level scatter is known (No. 7: median 0.66, spread
[0.10, 2.59]) and no theorem relies on it.

## R4 — the even channel on the resolved run (still open, now sharper)

**What it unlocks.** The even s²-channel of the Germano numerator — the
one object the response calculus reproduces only qualitatively on
synthetic fields (median 0.66, spread [0.10, 2.59] over 16 realizations,
No. 7 §3.3) — has never been tested against a *resolved* cascade where
the s⁴ truncation band is controlled. R1's run provides it.

**Gates.** the measured/predicted ratio reported with the run-to-run
spread; no pass/fail until the scatter is understood (the No. 7 honesty
convention).

## R5 — the number of forcing streams **[new, highest value after R1]**

**What it unlocks.** No. 10 measured the limiting error source of every
coherence-side number: the **between-stream variance** carries
η² = 0.98–1.00 of the total variance of `N_G(0)`, the b-shift ratio,
`C_s^B`, the Route-B share and the `C_K`-implied value. With four
streams the two-stage interval of `N_G(0)` includes zero, so the
*sign* is established and the *magnitude* is not. The remedy is not a
bigger grid alone — it is more independent forcing realizations.

**Machinery.** §8's protocol is already parameterized by seed; the
extension is a larger stream count (e.g. 16 streams × 24 snapshots) and
the № 10 estimator applied to it.

**Gates.** (i) the forward fraction stays 100 % on the pooled population
(the sign must survive); (ii) the between-stream share η² is reported
per quantity (the mechanism, not a target); (iii) the two-stage 95 %
interval of `N_G(0)` — the headline, to be reported with or without
significance.

**Cost.** Linear in the number of streams (the expensive part is the
1600-step spin-up per stream).

## R6 — documentation of the branch-chain landing for No. 5–7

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
* **No hidden first-design failures (v3).** Four gates failed at their
  first design in the v3 pass — №10's **E1b** (the cluster bootstrap is
  anti-conservative at k = 4), №11's **K1** (the bitwise criterion does
  not survive the change of numerical environment) and **K6** (the
  blanket `r ≥ 0.5` hypothesis is refuted by the measurement), and №9's
  **V1** (the 5 % ensemble-mean proxy is tighter than the 12-snapshot
  sampling scatter of a drifting quantity). In every case the failed
  criterion, the measurement and the diagnosis are kept in the
  protocol's `first_design_record` and in the theory document, and the
  re-registered gate is *stronger or differently scoped*, never simply
  loosened. See `docs/AUDIT_2026-12-11.md` §6.5.
* **No new physics inputs.** The module still has exactly one numeric
  input: `b = 1/(4π + 2√3)`.
* **No engine changes.** `p4_dns_les.py` stays the pinned byte-identical
  copy; every DNS-based result of the module is bitwise traceable to it.
