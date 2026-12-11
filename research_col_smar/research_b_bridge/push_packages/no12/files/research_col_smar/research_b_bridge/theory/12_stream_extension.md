# 12 — Closing the interval on N_G(0): the forcing-stream extension S5–S10, and the first filed finding

> **Program:** b-bridge / Research No. 12 (the magnitude-interval closure
> designated by No. 10 and docs/ROADMAP.md R3)
> **Status:** executed 2026-12-11; every number below is produced by
> `12_stream_extension.py` and pinned in `data/p12l_stream_extension.json`.
> Figure: `assets/{,ru/}fig14_ci_closure.{png,svg}`.
> **Design:** six fresh streams of the committed P4 protocol (S5–S10,
> seeds 424246–424251; the No. 8 engine and diagnostics applied unchanged),
> pooled with the pinned S1–S4 → **k = 10 streams, 240 snapshots**; the
> No. 10 statistics stack (`stack → decompose → bootstrap → two-stage`)
> imported unchanged. The **hierarchical** two-stage interval — SE =
> √(s²_between/(nk) + s²_within/(nk)) = √(Var(stream mean)/k), the textbook
> SE of a grand mean — was **pre-registered as the closure criterion**
> (gate X3); the No. 10 conservative estimator (SE = the per-stream-mean
> SD, which does not shrink with k) is reported alongside, unchanged.
> **Gate verdict: 5 of 6 OK — and one pre-registered gate FAILED, filed.**
> *(Русская версия: `theory/ru/12_stream_extension.md`)*

---

## 0. Executive verdict

1. **The interval is closed — the goal of the study is met.** The pooled
   coherence-channel base over ten independent forcing draws is
   **N_G(0) = +1.8643·10⁻⁴** with the hierarchical 95 % interval
   **[+7.989·10⁻⁵, +2.930·10⁻⁴]** (t = 3.96 against t-crit 2.262 at df = 9;
   gate X3). At k = 4 the same object read [−1.80·10⁻⁴, +5.48·10⁻⁴],
   excludes-zero = False: **what No. 10 left open, twelve streams closed.**
2. **The closure cascades across the Route-B block.** With k = 10 the
   hierarchical intervals resolve, for the first time in the program:
   `C_s^B = +2.727·10⁻²` [+1.666·10⁻², +3.789·10⁻²] and the two-route share
   **C_s^B/C_s,A = +0.168 [+0.103, +0.234]** (both excludes-zero = True at
   k = 4 → False). κ_S = 1.14177 [1.1372, 1.1463], N1 = +4.345·10⁻³,
   ε = +5.560·10⁻³, Re_λ = 161.6 [156.5, 166.6] — every DNS-side magnitude
   of the program except one (below) is now a resolved interval.
3. **The filed finding (gate X2): one draw in ten is a full backscatter
   state.** Stream S5 (seed 424246) has **N_G(0) < 0 on all 24 snapshots**
   (ensemble −3.67·10⁻⁵, forward fraction 0.00) — while the SAME rows show
   κ_S = 1.1403 and Re_λ = 166.8, squarely on the protocol attractor. The
   strain intermittency and the turbulence state are draw-universal; the
   **Leonard base is draw-dependent**. The other nine draws are forward
   (ensemble means +0.50·10⁻⁴ … +2.98·10⁻⁴). Gate X2 (forward ≥ 0.95 per
   stream) failed as pre-registered; per the module convention the failure
   is **filed, not tuned** (`filed_finding` in the protocol), and
   `all_pass = false` — the program's first filed failure, carried as a
   first-class result by the engine.
4. **The No. 8/№10 sign story is qualified, not broken.** "96/96 forward
   across four streams" stays protocol-true for S1–S4; what No. 12 adds is
   that four draws were a small sample of a **state variable**: the
   η² = 0.98–1.00 between-stream dominance that No. 10 measured was the
   warning — nearly all the variance lives between draws because each
   draw's large-scale shear structure persists across its whole 240-step
   window. A draw lands in the forward state or the backscatter state;
   N_G(0)'s sign is a property of that state, not of the protocol.
5. **The response ratio is the next open axis.** The b-shift ratio
   r = b·N⁽¹⁾/N_G(0) does NOT close (point +0.825, hierarchical CI
   [−2.02, +3.67]): its between-draw scatter (the S4 draw sits at 5.13, the
   S5 draw's sign flips both factors) is irreducible at this k. The LOO
   pooled ratios stay positive everywhere (0.35–1.77; gate X5). Resolving r
   needs state-conditioned pooling or many more draws — filed to ROADMAP.

---

## 1. The two estimators, and why both are reported

No. 10's recommended two-stage interval uses SE = √(s²_between/n +
s²_within/(kn)) — the per-stream-mean SD, which **does not shrink with k**
by construction; at k = 4 it was the honest conservative choice, and it
stays open here even at k = 10 (N_G(0): [−1.50·10⁻⁴, +5.23·10⁻⁴]) because
the S5 draw keeps the per-stream scatter at its k = 4 level. No. 12
pre-registered — BEFORE running, on the basis of the pinned S1–S4 only
(`first_design_record` in the protocol) — the **hierarchical** interval of
the grand mean, SE_k = √(Var(stream mean)/k), as the closure criterion:
it is the textbook SE for k independent draws, and at k = 10 its t(9)
interval excludes zero with t = 3.96. The two estimators bracket the
truth; the protocol reports both, and the study's gates decide on the
pre-registered one. The cluster bootstrap (flagged anti-conservative at
k = 4 by No. 10's E1b) re-measured here: its NG0 CI width agrees with the
hierarchical SE to within the bootstrap noise (alt-seed width dev 1.0 %,
gate X4) — at k = 10 the resampling and the analytic intervals agree, as
they must.

## 2. The ladder to k = 10

| k | half-width of the hierarchical 95 % interval on N_G(0) | closed? |
|---|---|---|
| 4 (No. 8/№10) | 1.82·10⁻⁴ (t(3)·SE) | no (t = 1.61 < 3.18) |
| **10 (No. 12)** | **8.19·10⁻⁵ (t(9)·SE)** | **yes (t = 3.96 > 2.26)** |
| 12 (projection) | ≈ 7.5·10⁻⁵ | yes, with margin |

The half-width curve uses the measured variance components only
(σ²_b = (s²_between − s²_within)/n, σ²_w = s²_within; figure fig14, panel
b). The closure is robust to the S5 outlier: without it the pooled mean
rises to ≈ +2.1·10⁻⁴ and t to ≈ 5.6 — the filed finding costs margin, not
the conclusion.

## 3. Consequences for the program

1. **The Route-B base is a real, closed number.** N_G(0) = +1.86·10⁻⁴
   [+0.80, +2.93]·10⁻⁴ and C_s^B/C_s,A = 0.168 [0.103, 0.234] — the
   coherence channel's magnitude, which No. 10 could only bound, is now a
   resolved interval of the forced-protocol class at Δ = 4 dx.
2. **The sign of the base is a state variable.** Any downstream consumer
   of the "+2.58·10⁻⁴ base" (the №4 headline) must read it as the
   forward-state value, not a universal constant; the S5 draw is the
   in-population counterexample. This is exactly the kind of claim the
   claims-registry machinery was built to catch — the №8/№10 quotes stay
   protocol-true and are qualified by the №12 protocol.
3. **The bootstrap verdict of №10 is confirmed and superseded.** The E1b
   diagnosis ("the cluster bootstrap is not usable at k = 4") was a
   k = 4 effect; at k = 10 the resampling interval and the hierarchical
   analytic interval agree — the apparatus now has a usable nonparametric
   check at meaningful cluster counts.
4. **Falsifiability.** The three load-bearing numbers (the closed N_G(0)
   interval, the C_s^B/C_s,A interval, the 9-of-10 forward-draw ratio) are
   protocol-pinned with source hashes; any replacement forcing model must
   reproduce the mixed-state population, not just the forward mean.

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
t(1..3) constants and the protocol's own df = 9 value (gate X0, dev
≤ 2.6·10⁻¹⁰). Reference output of the 2026-12-11 run — see the protocol's
`gate_results` (X1 0.0e+00; X2 FAIL, filed; X3 t = 3.96 OK; X4 1.0e-2 OK;
X5 all-positive OK).

Conventions: №8 (engine, diagnostics, seeds), №10 (stack/decompose/
bootstrap/two-stage, B = 4000, seeds 20261212/20261213), the hierarchical
SE definition of §1.
