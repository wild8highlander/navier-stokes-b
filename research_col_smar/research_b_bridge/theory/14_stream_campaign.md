# 14 — the forcing-stream campaign S11–S16: the interval at k = 16

> Protocol: `data/p14n_stream_campaign.json`; script:
> `code/14_stream_campaign.py`; figure: `fig16_stream_campaign` (+ `ru/`);
> GIF: `gif8_campaign_buildup`.
> Companion: №12 (the k = 10 closure), №15 (the state view).

## 1. Design

Six fresh streams of the pinned protocol (S11–S16, seeds 424252–424257;
the №8 row block, bitwise formulas), pooled with the pinned S1–S10 →
**k = 16, 384 snapshots**. The statistics are the №10 machinery imported
unchanged; the t-quantile is the №12 closed form at df = 15. The
resumable budget runner (the №13 convention) makes the campaign
checkpoint-exact; the Y0 gate pins the round-trip bitwise, Y0t pins the
t-quantile implementation, Y1 pins the pool reproduction (≤ 1e-12 on the
reused pinned rows).

The closure criterion was pre-registered before running
(`first_design_record` in the protocol): the hierarchical two-stage
interval must exclude zero. The first-design projection from the pinned
k = 10 protocol is kept in the protocol's record; the alternative
pre-registered scenario — a non-forward draw widening the interval — is
decided by the measurement, neither outcome tuned.

## 2. Outcome: all six new streams forward; the interval closes tighter

* **Y2** — every new stream forwards on 24/24 snapshots (the six new
  means span +3.2425·10⁻⁴ … +4.3484·10⁻⁴; no non-forward draws in
  S11–S16).
* **Y3** — the hierarchical t(15) interval on N_G(0):
  **+3.977786·10⁻⁴ [+3.777532·10⁻⁴, +4.178040·10⁻⁴]**, SE 9.395194·10⁻⁶,
  **t = 42.34** against t(15) = 2.1314 — closed and tighter than the
  k = 10 closure (half-width 2.073·10⁻⁵ → **2.002538·10⁻⁵**). The point
  estimate moved +4.019038·10⁻⁴ → +3.977786·10⁻⁴: the six new draws sit
  slightly below the old pool mean — the interval, not the point, is
  the claim. The conservative estimator is reported alongside:
  [+3.196656·10⁻⁴, +4.758916·10⁻⁴] (SE 3.664785·10⁻⁵, t = 10.85).
* **Y5** — LOO over all 16 streams keeps the pooled b-shift ratio in
  [0.1197, 0.1214] — positive everywhere; the full k = 16 interval on
  the ratio is r = 0.120499 [0.115415, 0.125583] (t = 50.52).
* **Y4** — the alt-seed bootstrap widths agree within 1.8 % (≤ 5 %):
  the cluster-k16 interval [+3.824012·10⁻⁴, +4.115557·10⁻⁴], the naive
  i.i.d. one [+3.934390·10⁻⁴, +4.022865·10⁻⁴].

The k = 16 block in one line: N1 = +7.662592·10⁻⁴
[+7.140600, +8.184584]·10⁻⁴ (t = 31.29); κ_S [1.151725, 1.161254];
C_s^B [0.112495, 0.116059]; two-route share [0.698282, 0.720248];
ε [2.468407, 2.585638]·10⁻³; Re_λ [107.976, 119.556]. The nested
decomposition gives η²_between = 0.425 for N_G(0) at k = 16.

**The audit convention.** The inferential re-audit (No. 22, atlas B1)
identifies the recorded hierarchical SE bitwise (the n = 16 audited
quantities convention, factor √(24/16) = 1.224745): the true SE is
7.671144·10⁻⁶, the true t = 51.85 — the recorded intervals are wider
than the true ones, so the closure survives with extra margin. Against
the №15 sampling plan the campaign over-delivered: achieved half-width
2.002538·10⁻⁵ against the planned 1.260852·10⁻⁵ (×1.59; atlas B5).

## 3. The census

The backscatter census of the campaign finds **no draw at all**:
`n_back = 0` over the 16 streams of 24 snapshots — the forward fraction
of streams is 1.000, **384/384 forward snapshots**. This is consistent
with the k = 10 census (also empty; the atlas D3 reading: p̂ = 0.0 over
10 streams and 16 streams of 24 snapshots each). The forward base is a
property of the protocol class (the atlas C1 reading: forward transfer
on 96/96 at №8, 240/240 at №12, 384/384 at №14), and the №16 extension
shows it persists on a doubled horizon.
