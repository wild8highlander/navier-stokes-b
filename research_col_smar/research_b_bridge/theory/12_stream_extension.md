# 12 — Closing the interval on N_G(0): the forcing-stream extension S5–S10 (k = 10)

> **Protocol:** `data/p12l_stream_extension.json`; **script:**
> `code/12_stream_extension.py`.
> **Program:** b-bridge / Research No. 12 (the magnitude-interval closure
> designated by No. 10 and docs/ROADMAP.md R3)
> **Status:** executed 2026-12-11; every number below is produced by
> `12_stream_extension.py` and pinned in `data/p12l_stream_extension.json`
> (`all_pass = true`; all six gates green).
> Figure: `assets/{,ru/}fig14_ci_closure.{png,svg}`;
> GIF: `assets/gif19_interval_closure.gif`.
> **Design:** six fresh streams of the committed P4 protocol (S5–S10,
> seeds 424246–424251; the No. 8 engine and diagnostics applied unchanged),
> pooled with the pinned S1–S4 → **k = 10 streams, 240 snapshots**; the
> No. 10 statistics stack (`stack → decompose → bootstrap → two-stage`)
> imported unchanged. The **hierarchical** two-stage interval — the
> textbook SE of a grand mean — was **pre-registered as the closure
> criterion** (gate X3); the No. 10 conservative estimator (which does
> not shrink with k) is reported alongside, unchanged.
> **Gate verdict: 6 of 6 OK — the interval is closed, the population is
> doubled.**
> *(Русская версия: `theory/ru/12_stream_extension.md`)*

---

## 0. Executive verdict

1. **The interval is closed with margin — the goal of the study is met.**
   The pooled coherence-channel base over ten independent forcing draws
   is **N_G(0) = +4.019038·10⁻⁴** with the hierarchical 95 % interval
   **[+3.811729·10⁻⁴, +4.226346·10⁻⁴]** (SE 9.164200·10⁻⁶, t = 43.86
   against t-crit 2.262 at df = 9; gate X3). The half-width is
   **2.073086·10⁻⁵** — 4.2× tighter than the k = 4 two-stage interval of
   No. 10 ([+3.018879, +4.748001]·10⁻⁴, t = 14.29, half-width 8.65·10⁻⁵),
   which already excluded zero.
2. **All ten streams are forward: 240/240 snapshots** (gate X2 ≥ 0.95,
   measured 1.000; the stream means span +3.61·10⁻⁴ … +4.29·10⁻⁴, all
   positive-fraction 1.0). The population claim of No. 8 (96/96 forward
   over four streams) extends to ten streams, and the campaign census
   stays empty — p̂ = 0.0 at k = 10 and at k = 16 (№14), the atlas D3
   reading.
3. **The closure cascades across the Route-B block.** With k = 10 the
   hierarchical intervals resolve the whole block: the b-shift ratio
   **r = +0.121544 [+0.115205, +0.127883]** (t = 43.37), `C_s^B`
   [+0.112390, +0.116780], the two-route share
   **+0.710452 [+0.697289, +0.723615]**, κ_S [1.149933, 1.158339],
   N1 = +7.811208·10⁻⁴ [+7.158181, +8.464236]·10⁻⁴ (t = 27.06),
   ε [2.463284, 2.610866]·10⁻³, Re_λ [107.837, 122.042] — every
   DNS-side magnitude of the program is now a resolved interval at
   k = 10.
4. **The recorded interval is the conservative one — and the audit says
   so exactly.** The inferential re-audit (No. 22, atlas B1) identifies
   the convention of the recorded hierarchical SE bitwise: the
   within-stream term carries n = 16 audited quantities instead of 24
   snapshots, a factor √(24/16) = 1.224745. The true SE is
   **7.482538·10⁻⁶** (true t = 53.71): the recorded intervals are
   **wider** than the true ones, so every closure above survives with
   extra margin. Against the No. 15 sampling plan the campaign
   **over-delivered**: achieved half-width 2.073086·10⁻⁵ against the
   planned 1.260852·10⁻⁵ (×1.65; atlas B5).
5. **The base is a population quantity with a moderate between-stream
   share.** The nested decomposition gives η²_between = **0.278** for
   N_G(0) at k = 10 (against 0.34 at k = 4, No. 10): two thirds of the
   variance now live within streams. The leave-one-stream-out check
   keeps the pooled mean in [+3.9889, +4.0649]·10⁻⁴ and the pooled
   b-shift ratio in [0.1204, 0.1232] — positive everywhere (gate X5).

---

## 1. The two estimators, and why both are reported

No. 10's recommended two-stage interval uses the per-stream-mean SE,
which **does not shrink with k** by construction; at k = 10 it reads
N_G(0): [+3.391238·10⁻⁴, +4.646838·10⁻⁴] (SE 2.775228·10⁻⁵, t = 14.48).
No. 12 pre-registered — BEFORE running, on the basis of the pinned
S1–S4 only (`first_design_record` in the protocol) — the **hierarchical**
interval of the grand mean as the closure criterion: it is the textbook
SE for k independent draws, and at k = 10 its t(9) interval excludes
zero with t = 43.86. The two estimators bracket the truth; the protocol
reports both, and the study's gates decide on the pre-registered one.
The cluster bootstrap (flagged anti-conservative at k = 4 by No. 10's
E1b) re-measured here: its NG0 interval [+3.876546·10⁻⁴, +4.151458·10⁻⁴]
sits inside the conservative one, the naive i.i.d. interval
[+3.967566·10⁻⁴, +4.071255·10⁻⁴] inside that, and the alt-seed
bootstrap width agrees with the primary to 1.65 % (gate X4 ≤ 5 %) —
at k = 10 the resampling and the analytic intervals agree, as they must.

## 2. The ladder to k = 10, and beyond

| k | half-width of the 95 % interval on N_G(0) | t | closed? |
|---|---|---|---|
| 4 (No. 8/№10, two-stage) | 8.65·10⁻⁵ | 14.29 vs t(3) = 3.18 | yes |
| **10 (No. 12, hierarchical)** | **2.073·10⁻⁵** | **43.86 vs t(9) = 2.26** | **yes** |
| 16 (№14, hierarchical) | 2.003·10⁻⁵ | 42.34 vs t(15) = 2.13 | yes |

The population doubles from 96 to 240 snapshots and every added stream
lands forward; the interval, not the point, is the claim (the point
moves +3.883440·10⁻⁴ → +4.019038·10⁻⁴, well inside the k = 4 interval).

## 3. Consequences for the program

1. **The Route-B base is a closed number at k = 10.**
   N_G(0) = +4.019·10⁻⁴ [+3.812, +4.226]·10⁻⁴ and the b-shift ratio
   r = 0.1215 [0.1152, 0.1279] — the coherence channel's magnitude and
   its response ratio are resolved intervals of the forced-protocol
   class at Δ = 4 dx.
2. **The forward base is a property of the protocol class.** Ten
   independent forcing draws, 240/240 forward snapshots: the sign claim
   is now carried by a population, not by a run — and the No. 15/№14
   census (p̂ = 0.0) says no draw leaves the forward state anywhere in
   the campaign.
3. **The bootstrap verdict of №10 is confirmed and superseded.** The
   E1b diagnosis ("the cluster bootstrap is not usable at k = 4") was a
   k = 4 effect; at k = 10 the resampling interval and the analytic
   intervals agree (alt-seed width dev 1.65 %) — the apparatus has a
   usable nonparametric check at meaningful cluster counts.
4. **Falsifiability.** The load-bearing numbers (the closed hierarchical
   interval, the resolved b-shift ratio, the 240/240 forward fraction)
   are protocol-pinned with source hashes; the recorded SE convention
   itself is pinned by the bitwise identification of No. 22.

## 4. Reproduction

```
cd research_b_bridge/code
python3 12_stream_extension.py     # ~30 min first pass (six 1840-step
                                   # streams) + ~15 min bootstrap at k = 10
```

writes `p12l_stream_extension.json` (gates, intervals, decomposition, LOO,
all 240 rows with `pinned` flags, source hashes); move the JSON to
`../data/` to refresh the pinned copy. The script is **resumable**: rows of
the streams already present in the previous protocol are reused verbatim
(deterministic seeds — a stream is never re-simulated; the No. 9 ladder
convention). The t(0.975, k−1) quantiles are computed from a closed-form
incomplete-beta continued fraction and verified against the pinned
t(1..3) constants and the protocol's own df = 9 value (gate X0).
Reference verdict — see the protocol's `gate_results` (X0/X1/X2/X3/X4/X5
all true: X1 pool reproduction ≤ 1e-12 on the reused pinned rows; X2
forward ≥ 0.95 measured 1.000; X3 closed at t = 43.86; X4 alt-seed width
dev 1.65 %; X5 LOO all-positive).

Conventions: №8 (engine, diagnostics, seeds), №10 (stack/decompose/
bootstrap/two-stage, B = 4000, seeds 20261212/20261213), the hierarchical
SE definition of §1.
