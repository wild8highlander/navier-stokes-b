# 22 — the inferential re-audit: which standard error each pooled interval actually uses

> Protocol: `data/p22x_inferential_reaudit.json`; script:
> `code/22_inferential_reaudit.py`. Companion: the analytical atlas chains
> B1–B2, ROADMAP R8, chapters 9–10 of the monograph (which this study
> re-writes), the pinned protocols `p8h`, `p10j`, `p12l`, `p14n`, `p15o`
> (read-only inputs).

## 1. The question

The module reports two-stage t-intervals on the pooled mean of the
forcing-stream ensemble at three campaign stages — №10 at k = 4 streams,
№12 at k = 10, №14 at k = 16 — and one conditional interval (№15). Each
stage implemented its own standard-error convention. The atlas asked a
simple auditing question: **which convention produced each recorded
interval, what is the correct SE of a grand mean, and what changes in the
closure verdicts once the correct one is used?**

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
| C_grand_mean_n_quantities | same, with n = number of audited quantities | grand mean with n = len(stream_qv[0]) — the code's `len()` of a dict |
| D_grand_mean_NO15_plan | sqrt((s2_between/24 + s2_within/24)/k) | the grand-mean SE of the №15 sampling plan |

Identification is **bitwise** (gate I1, tolerance 1e-12 on the relative
deviation). The verdicts:

| stage | recorded SE | identified convention | factor to correct | corrected SE | recorded t | corrected t |
|---|---|---|---|---|---|---|
| №10, k = 4 | 1.14361476e-04 | **A** (one stream mean, no 1/k) | 1.99960 (= √k) | 5.71922e-05 | 1.6095 | **3.2184** |
| №12, k = 10 | 4.70956e-05 | **C** (n = 16 audited quantities, not 24 snapshots) | 1.224745 (= √(24/16)) | 3.84534e-05 | 3.9585 | **4.8482** |
| №14, k = 16 | 3.94746e-05 | **C** (same) | 1.224745 | 3.22309e-05 | 5.6580 | **6.9296** |
| №15, conditional | 3.28663e-05 | **D** (correct) | 1.000000 | — | 6.4266 | 6.4266 |

The mechanism of the C convention is in the code history: in
`12_stream_extension.py` / `14_stream_campaign.py` the variable `n` was
computed as `len(stream_qv[0])` — the number of **keys of the
quantities dict** — not the number of snapshot rows. The №10 convention A
is a genuine one-stream SE: the k-fold pooling division is missing.

## 3. The cluster bootstrap is not the culprit

The re-audit re-ran the cluster bootstrap (20,000 replicates, fixed seed
20261222) and compared it with the exact finite-cluster theory:

    Var(boot) = (k-1)/k² · s2_mean + s2_within/(k n)

| k | bootstrap SE (measured) | theory | ratio to **corrected** SE | ratio to **recorded** SE |
|---|---|---|---|---|
| 4 | 4.93504e-05 | 4.95343e-05 | 0.86289 | 0.43153 |
| 10 | 3.65069e-05 | 3.64811e-05 | 0.94938 | 0.77517 |
| 16 | 3.13028e-05 | 3.12083e-05 | 0.97121 | 0.79305 |

The measured/bootstrap-to-theory deviations are ≤ 2 % (gates I3, I4): the
cluster bootstrap **correctly** estimates the variance of a mean of
cluster means and carries only the standard finite-cluster factor
√((k−1)/k). The monograph's chapter-9 statement "the cluster bootstrap is
anti-conservative by a factor 0.430" was the ratio of the bootstrap to the
**wrongly scaled** recorded SE — an artifact of convention A, not a
property of the bootstrap.

## 4. What changes in the verdicts

Both errors widen the recorded intervals, so every closure the module
claimed **survives and strengthens**:

* №10 (k = 4): the corrected interval [+2.054e-06; +3.661e-04] **excludes
  zero** (t = 3.2184 > t_crit(3) = 3.1824) — the closure that chapter 9
  declared impossible at k = 4 happens with the correct estimator;
* №12 (k = 10): t = 4.8482 instead of 3.9585; the interval tightens from
  [+0.799; +2.930]·1e-4 to [+0.994; +2.734]·1e-4;
* №14 (k = 16): t = 6.9296 instead of 5.6580; [+1.55; +2.92]·1e-4.

The №15 sampling plan needs no correction — it was built on the correct
formula; the campaign **over-fulfilled** the plan (achieved half-widths
1.30–1.65× the planned ones, because the achieved intervals inherited the
conventions).

**Honesty ledger.** The recorded intervals in the pinned protocols stay
exactly as pinned; this study records the corrected ones beside them. The
third conclusion of the atlas (an internal inconsistency in derivation D6
of `docs/DERIVATIONS.md`) is recorded as a revision note D6R there — not
silently repaired.

## 5. Gates

| gate | band | verdict |
|---|---|---|
| I1 convention identified bitwise | rel dev ≤ 1e-12 | ✅ all three stages (0.0) |
| I2 corrected SE matches the №15 plan formula | ≤ 1e-15 | ✅ |
| I3 bootstrap matches theory | ≤ 2 % | ✅ (≤ 1.1 %) |
| I4 finite-cluster factor √((k−1)/k) confirmed | ≤ 2 % | ✅ |
| I5 corrected closures recorded | structural | ✅ |
| I6 determinism | rerun bitwise | ✅ |

`all_pass = true`. Protocol: `p22x_inferential_reaudit.json`.
