# 14 — the forcing-stream campaign S11–S16: the interval at k = 16

> Protocol: `data/p14n_stream_campaign.json`; script:
> `code/14_stream_campaign.py`; figure: `fig16_stream_campaign` (+ `ru/`).
> Companion: №12 (the k = 10 closure), №15 (the state view).

## 1. Design

Six fresh streams of the pinned protocol (S11–S16, seeds 424252–424257;
the №8 row block, bitwise formulas), pooled with the pinned S1–S10 →
**k = 16, 384 snapshots**. The statistics are the №10 machinery imported
unchanged; the t-quantile is the №12 closed form at df = 15. The
resumable budget runner (the №13 convention) makes the ~30-min campaign
checkpoint-exact; the Y0 gate pins the round-trip bitwise, Y0t pins the
t-quantile implementation.

The first-design projection (from the pinned k = 10 protocol only): if
the between-stream variance holds, the hierarchical half-width at
k = 16 is ~7.9·10⁻⁵; the alternative pre-registered scenario — one more
S5-like draw — widens the interval. Both outcomes decided by the
measurement, neither tuned.

## 2. Outcome: all six new streams forward; the interval closes tighter

* **Y2** — every new stream forwards on 24/24 snapshots (no new
  backscatter draws in S11–S16).
* **Y3** — the hierarchical t(15) interval on N_G(0):
  **+2.23·10⁻⁴ [+1.39·10⁻⁴, +3.07·10⁻⁴], t = 5.66** — closed and TIGHTER
  than the k = 10 closure ([+0.80, +2.93]·10⁻⁴, t = 3.96). The point
  estimate moved +1.86 → +2.23·10⁻⁴: the six new draws happen to sit
  slightly above the old pool mean — the interval, not the point, is the
  claim.
* **Y5** — LOO over all 16 streams keeps the pooled b-shift ratio
  positive (the S5 draw no longer dominates any subset).
* **Y4** — the alt-seed bootstrap widths agree within 5 %.

## 3. The census

One backscatter draw in sixteen (S5). The forward fraction of streams
0.9375; at the №15 exact Clopper-Pearson band this is consistent with
the k = 10 estimate (p̂ = 0.10, CP [0.0025, 0.4450]). The state-level
structure (№16's transient verdict) says the census is of long window
excursions of a near-marginal quantity, not of two flow regimes.
