# 22 — the inferential re-audit: which standard error each pooled interval actually uses

> Protocol: `data/p22x_inferential_reaudit.json`; script:
> `code/22_inferential_reaudit.py`. Companion: the analytical atlas chains
> B1–B2, ROADMAP R8, chapters 9–10 of the monograph (which this study
> re-writes), the pinned protocols `p8h`, `p10j`, `p12l`, `p14n`, `p15o`
> (read-only inputs).

## 1. The question

The module reports two-stage t-intervals on the pooled mean of the
forcing-stream ensemble at three campaign stages — №10 at k = 4 streams,
№12 at k = 10, №14 at k = 16 — and one conditional interval (№15). The
atlas chain B1 asked a simple auditing question: **which standard-error
convention produced each recorded interval, what is the true SE of a
grand mean over k streams, and what do the closure verdicts look like
under it?** Three SE conventions coexist in the module, and each of the
three campaign stages uses its own.

No DNS. The study is a pure function of the committed protocols: it reads
them, reproduces each recorded SE bit-for-bit from a candidate convention,
and writes its own protocol. Nothing in the pinned protocols is modified.

## 2. The conventions and the identification

Four candidate estimators were put under test (per stage, with k streams ×
n = 24 snapshots, nested-ANOVA components s²_between, s²_within, s²_mean =
s²_between/n):

| tag | formula | meaning |
|---|---|---|
| A_cluster_mean_NO10 | sqrt(s2_between/n + s2_within/(k n)) | the SE of **one** stream mean (the №10 recorded value) |
| B_grand_mean_n_snapshots | sqrt((s2_between + s2_within)/(k n)) | grand mean with n = snapshots |
| C_grand_mean_n_quantities | same, with n = number of audited quantities | grand mean with n = len(stream_qv[0]) — the code's `len()` of the quantities dict |
| D_grand_mean_NO15_plan | sqrt((s2_between/24 + s2_within/24)/k) | the grand-mean SE of the №15 sampling plan |

Identification is **bitwise** (gate I1, tolerance 1e-12 on the relative
deviation — measured 0.0 on all three stages). The verdicts:

| stage | recorded SE | identified convention | factor to true | true SE | t (recorded) | t (true) |
|---|---|---|---|---|---|---|
| №10, k = 4 | 2.716655e-05 | **A** (one stream mean, no 1/k) | 1.95507 | 1.389546e-05 | 14.29 | **27.9475** |
| №12, k = 10 | 9.164200e-06 | **C** (n = 16 audited quantities, not 24 snapshots) | 1.224745 (= √(24/16)) | 7.482538e-06 | 43.86 | **53.7122** |
| №14, k = 16 | 9.395194e-06 | **C** (same) | 1.224745 | 7.671144e-06 | 42.34 | **51.8539** |
| №15, conditional | 3.286627e-05 | the true one (the №15 plan formula) | 1.000000 | — | 6.4266 | 6.4266 |

The mechanism of the C convention is in the code history: in
`12_stream_extension.py` / `14_stream_campaign.py` the variable `n` was
computed as `len(stream_qv[0])` — the number of **keys of the quantities
dict** (13 base + 3 derived = 16), not the number of snapshot rows. The
№10 convention A is a genuine one-stream SE: the k-fold pooling division
is missing.

## 3. The cluster bootstrap is correct

The re-audit re-ran the cluster bootstrap (20,000 replicates) and compared
it with the exact finite-cluster theory:

    Var(boot) = (k-1)/k² · s2_mean + s2_within/(k n)

| k | bootstrap SE (measured) | theory | ratio to **true** SE | ratio to **recorded** SE |
|---|---|---|---|---|
| 4 | 1.220233e-05 | 1.215205e-05 | 0.87815 | 0.44917 |
| 10 | 7.147741e-06 | 7.134799e-06 | 0.95526 | 0.77996 |
| 16 | 7.416698e-06 | 7.440491e-06 | 0.96683 | 0.78941 |

The measured/theory deviations are ≤ 1.4 % (gates I3, I4): the measured
ratio of the bootstrap to the **true** SE equals √((k−1)/k) — 0.86603 /
0.94868 / 0.96825 in theory — the standard finite-cluster factor. The
cluster bootstrap **does** estimate the variance of the mean over
clusters correctly and carries only that standard bias. The small ratios
to the *recorded* SE (0.449 at k = 4) are the artifact of the wider
recorded convention, not a property of the bootstrap: any statement of
the form "the bootstrap is anti-conservative" reads the ratio against
the recorded convention, not against the true one.

## 4. What the true intervals say

The recorded intervals are **conservative** — they are wider than the
true ones (the recorded SE exceeds the true one by 1.22–1.96× on all
three stages) — so every closure the module claimed **survives and
tightens**:

* №10 (k = 4): the recorded interval already excluded zero (t = 14.29);
  the true interval [+3.441228e-4; +4.325661e-4] excludes it by a wide
  margin (t = 27.9475 against the critical 3.1824);
* №12 (k = 10): t = 53.7122 (recorded 43.86); the true interval is
  [+3.849771e-4; +4.188304e-4];
* №14 (k = 16): t = 51.8539 (recorded 42.34); the true interval is
  [+3.814279e-4; +4.141292e-4].

The №15 sampling plan needs no revision — it was built on the correct
grand-mean formula (gate I2), and the campaign **over-delivered** it:
the achieved half-widths are 2.073086e-05 against the planned
1.260852e-05 at k = 10 (×1.644) and 2.002538e-05 at k = 16 (×1.588) —
wider precisely because the pooled stages carried their conventions
(chains B1, B5).

**Honesty ledger.** The recorded intervals in the pinned protocols stay
exactly as pinned; this study records the true ones beside them. The
exact formulation of the two scales — the variance of a single stream
mean and the variance of the mean over k streams, a factor √(k) apart —
is recorded as the revision note D6R in `docs/DERIVATIONS.md`, beside the
original derivation, not instead of it.

## 5. Gates

| gate | band | verdict |
|---|---|---|
| I1 convention identified bitwise | rel dev ≤ 1e-12 | ✅ all three stages (0.0) |
| I2 true SE matches the №15 plan formula | ≤ 1e-12 | ✅ |
| I3 bootstrap matches theory | ≤ 2 % | ✅ (≤ 1.4 %) |
| I4 finite-cluster factor √((k−1)/k) confirmed | ≤ 2 % | ✅ |
| I5 corrected closures recorded | structural | ✅ |
| I6 determinism | rerun bitwise | ✅ |

`all_pass = true`. Protocol: `p22x_inferential_reaudit.json`.
