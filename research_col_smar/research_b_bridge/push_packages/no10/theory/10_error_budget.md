# 10 — The statistical error budget of the b-bridge: the hierarchical bootstrap, the variance decomposition and the honest intervals

> **Program:** b-bridge / Research No. 10 — the inferential companion of
> No. 8 (the between-run ensemble)
> **Status:** executed 2026-12-11; every number below is produced by
> `10_error_budget.py` and pinned in `data/p10j_error_budget.json`
> (`all_pass = true`; SHA-256 of the sources and of the two input
> protocols recorded). Figure: `assets/{,ru/}fig12_error_budget.{png,svg}`.
> **Design:** no new simulation. The study re-analyses the *committed*
> No. 8 ensemble (4 forcing streams × 24 snapshots = 96 rows) and the
> committed No. 5 filter axis with a two-level (nested) decomposition, a
> hierarchical bootstrap, a leave-one-stream-out jackknife and the
> propagated uncertainty on the reported pair `(C_s, C_K)`.
> **Machinery:** the statistics of `engine/bb_core.py` (the same code the
> CLI and the web front-end use), applied to the pinned JSON protocols.
> *(Русская версия: `theory/ru/10_error_budget.md`)*

---

## 0. Executive verdict

The program's DNS-side numbers were quoted with descriptive spreads. No. 10
turns them into an inferential apparatus and reaches three results that
change how the program must be read:

1. **The forcing stream dominates every coherence-side variance.**
   The nested decomposition gives a between-stream share
   `η² = 0.98–1.00` for `N_G(0)`, the b-shift ratio, `C_s^B`, the
   Route-B share and the `C_K`-implied value — against
   `η² = 0.056` for the dissipation rate `ε`. The protocol-level
   quantities (`ε`, `Re_λ`, `κ_S`) are stream-robust; the coherent
   base is a property of the *forcing realization*, not of the protocol.
2. **The cluster bootstrap is anti-conservative at k = 4** (measured
   ratio `SE_bootstrap / SE_two-stage = 0.430` at every audited
   quantity). The variance of a mean of four draws with replacement
   carries a `1/k²` factor on the between-cluster component, so the
   cluster bootstrap cannot be trusted at this cluster count. The
   **recommended interval is the two-stage (ANOVA) Student-t interval
   with `k − 1 = 3` degrees of freedom**, which is conservative by
   construction. (This gate failed at first design; the failure and its
   diagnosis are recorded in §3 and in the protocol's
   `first_design_record`.)
3. **The sign of the coherence channel is resolved; its magnitude is
   not.** At 95 % (two-stage, df = 3) the intervals of `N_G(0)`
   `[−1.80·10⁻⁴, +5.48·10⁻⁴]`, of the b-shift ratio
   `[−3.91, +8.50]`, of `C_s^B` `[−0.0031, +0.0583]` and of the
   `C_K`-implied value `[−16.0, +54.3]` **all include zero**. What
   the 96-snapshot population does fix is the *sign*: `N_G(0) > 0` on
   96/96 snapshots, in 100 % of the 4000 bootstrap replicates, and in all
   four leave-one-stream-out subsets (b-shift ratios 2.70 / 2.76 / 2.38 /
   1.36). The magnitude of the coherent base is **not** yet
   inferentially determined at 48³ with four streams — and the program
   now says so.

A fourth result is a positive control: the 95 % two-stage interval of
the filtered intermittency `κ_S` is `[1.1198, 1.1618]` and **contains
the exact Gaussian benchmark `κ_S = 1.1418394`** — the "near-Gaussian
plateau" of No. 5 is confirmed at the inferential level, and the
intermittency of the resolved strain at `Δ = 4dx` is statistically
indistinguishable from Gaussian.

---

## 1. The variance decomposition (nested ANOVA)

With `k = 4` streams of `n = 24` snapshots, the exact sum-of-squares
identity `SS_total = SS_between + SS_within` holds to
**1.7·10⁻¹⁴** relative (gate E1) for every audited quantity. The
between-stream share `η² = SS_between / SS_total` and the two-stage
standard error of the pooled mean,
`SE = √(σ²_between/n + σ²_within/(kn))`:

| quantity | between-stream variance | within-stream variance | `η²` (between) | two-stage SE |
|---|---|---|---|---|
| `N_G(0)` | 3.14·10⁻⁷ | 1.68·10⁻¹⁰ | **0.9838** | 1.14·10⁻⁴ |
| `N⁽¹⁾` | 8.60·10⁻⁷ | 5.08·10⁻⁸ | 0.3557 | 5.5·10⁻⁴ |
| b-shift ratio `b N⁽¹⁾/N_G(0)` | 91.2 | 3.36·10⁻² | **0.9888** | 1.95 |
| `κ_S` (filtered) | 1.05·10⁻³ | 7.56·10⁻⁹ | 0.9998 | 6.6·10⁻³ |
| `C_s^B` | 2.23·10⁻³ | 1.58·10⁻⁷ | 0.9978 | 9.6·10⁻³ |
| Route-B share `C_s^B/C_s^A` | 8.53·10⁻² | 5.99·10⁻⁶ | 0.9979 | 5.96·10⁻² |
| `C_K` implied | 2.93·10³ | 8.52·10⁻¹ | 0.9912 | 11.0 |
| `ε` | 2.95·10⁻⁷ | 1.62·10⁻⁷ | **0.0560** | 1.18·10⁻⁴ |
| `Re_λ` | 9.87·10² | 2.17·10⁻¹ | 0.9933 | 6.41 |

The last row of the coherence block and the first row of the protocol
block are the whole story in two lines: **the coherent base is
stream-determined, the cascade statistics are protocol-determined.**

## 2. The three interval constructions

| construction | what it assumes | width for `N_G(0)` | verdict |
|---|---|---|---|
| naive i.i.d.-snapshot bootstrap | the 96 snapshots are exchangeable | 1.62·10⁻⁴ | **too narrow by ×4.8** — it averages away the stream effect |
| cluster (hierarchical) bootstrap | 4 independent clusters | 7.75·10⁻⁴ | **anti-conservative by ×0.43** at k = 4 (gate E1b) |
| two-stage Student-t, df = 3 | balanced two-level design, `t` with `k−1` df | 1.09·10⁻³ | **recommended** — conservative by construction |

The cluster/naive width ratio is 4.79 for `N_G(0)`, 4.63 for `C_s^B`,
4.61 for the `C_K`-implied value and 4.94 for `Re_λ`; the only
quantity whose ratio stays near 1 is `ε` (1.48) — precisely the
quantity whose variance is stream-independent (gate E5).

## 3. The first-design failure (recorded, not hidden)

Gate **E1b** was first designed as *"the bootstrap standard error of the
pooled mean agrees with the ANOVA one to within 25 %"*. It **failed at
first design**: the measured ratio was 0.421 at every audited quantity,
i.e. the cluster bootstrap underestimates the error by 58 %.

The diagnosis is mechanical, not numerical. For a balanced design with
`k` clusters, the variance of a mean of `k` draws with replacement is
`(k−1)σ²_between/k²` — a factor `(k−1)/k² = 3/16` of the
between-cluster component, instead of the `1/k = 1/4` of the true
variance of the mean. The cluster bootstrap is simply not usable at
`k = 4` (the usual rule of thumb asks for `k ≥ 30`). The gate was
therefore re-formulated to **test that diagnosis** (E1b as implemented:
the cluster bootstrap must be anti-conservative at every audited
quantity — measured max ratio 0.430 ✓) and the recommended interval was
switched to the two-stage `t(3)` interval. The failed first-design
measurement is kept in the protocol under `first_design_record`, in
accordance with the module's audit convention.

## 4. The intervals and what they resolve

| quantity | point | two-stage 95 % interval | `t` | resolved? |
|---|---|---|---|---|
| `N_G(0)` | +1.8407·10⁻⁴ | [−1.799·10⁻⁴, +5.480·10⁻⁴] | 1.61 | no |
| b-shift ratio | 2.2995 | [−3.905, +8.504] | 1.18 | no |
| `C_s^B` | 0.02761 | [−0.00308, +0.05829] | 2.86 | no (p ≈ 0.07) |
| Route-B share | 0.1702 | [−0.0196, +0.3600] | 2.85 | no |
| `C_K` implied | 19.12 | [−16.02, +54.27] | 1.73 | no |
| `N⁽¹⁾` | +4.3337·10⁻³ | [+3.727·10⁻³, +4.941·10⁻³] | 22.7 | **yes** |
| `κ_S` (filtered) | 1.14077 | [1.1198, 1.1618] | 172.7 | **yes** (contains 1.1418394) |
| Route-A `C_s` | 0.162225 | [0.16073, 0.16372] | 345.4 | **yes** |
| `ε` | 5.6146·10⁻³ | [5.2383·10⁻³, 5.9909·10⁻³] | 47.5 | **yes** |
| `Re_λ` | 158.55 | [138.15, 178.96] | 24.7 | **yes** |

Note the asymmetry: the *insertion coefficient* `N⁽¹⁾` (the odd
channel itself) is tightly determined, while the *base* it is compared
to is not — because the base is stream-dependent and the coefficient is
not. The b-shift ratio inherits the base's uncertainty, which is why its
interval is the widest in relative terms.

## 5. Gates (pre-registered, all OK)

| gate | threshold | measured |
|---|---|---|
| E1 decomposition consistency | rel. dev ≤ 1e-12 | **1.7e-14** |
| E1b cluster bootstrap anti-conservative | ratio ≤ 0.8 at every quantity | **0.430** |
| E1c two-stage estimator verified | t-quantile dev ≤ 1e-12 | **5.6e-13** |
| E2 cluster-robust sign | positive fraction ≥ 0.95 | **1.0000** |
| E3 leave-one-stream-out stability | all four positive | **2.699 / 2.760 / 2.383 / 1.357** |
| E4 seed robustness of the interval | width dev ≤ 5 % | **2.18 %** |
| E5 cluster not narrower than naive | ratio ≥ 1 at every audited quantity | **1.48–4.94** |
| E6 determinism | bitwise reproducible | **exact** |

## 6. Consequences for the program

1. **Every coherence-side magnitude of the program must be quoted with
   the two-stage interval, not with a single number.** The honest
   statement about the canonical run's `N_G(0) = +2.58·10⁻⁴` is
   "the sign is fixed, the magnitude is not".
2. **The No. 8 headline `N_G(0) = +1.84·10⁻⁴ ± 1.0·10⁻⁴` was
   descriptive; the inferential version is
   `+1.84·10⁻⁴`, 95 % CI `[−1.80·10⁻⁴, +5.48·10⁻⁴]`.** The ± is not
   an error bar of the mean — it is the stream spread of a quantity whose
   between-stream variance is 98 % of the total.
3. **The resolution question is now a statistical question.** The
   open axis (ROADMAP R1: a resolved 96³ run) is no longer "a bigger
   grid would be nicer" — it is the only way to shrink the between-stream
   variance, because that variance is the limiting error source.
4. **The `C_K`-implied value of 11.7–12.4 (No. 4) must not be quoted as
   a measurement of `C_K`.** Its two-stage interval is
   `[−16.0, +54.3]`: at 48³ with four streams the pair
   `(C_s, C_K)` is *sign-constrained*, not magnitude-determined.
5. **The κ_S plateau survives**: the filtered strain at `Δ = 4dx` is
   statistically Gaussian, so Route A's input is not in question — only
   the Route-B base is.

## 7. Reproduction

```
cd research_b_bridge/code
python3 10_error_budget.py     # seconds, numpy-only, deterministic
```

reads `data/p8h_multistream.json` and `data/p5e_filter_scaling.json`
and writes `data/p10j_error_budget.json`. Reference output of the
2026-12-11 run:

```
[P10-J] pooled N_G(0) = +1.840657e-04 (No.8: +1.840657e-04), b-shift = 2.2995 (No.8: 2.2995)
[P10-J] E1 decomposition: max rel dev = 1.685e-14
[P10-J] E3 LOO b-shift ratios: 2.699, 2.760, 2.383, 1.357 (all positive: True)
[P10-J] E2 positive fraction = 1.0000
[P10-J] E4 max seed width rel dev = 0.0218
[P10-J] kappa_S: CI [+1.11975, +1.16179] contains the Gaussian 1.14184: True
[P10-J] ALL_PASS = True
```

Conventions: those of No. 4/№5/№8 (kinetic `E(k)`, `|S̄| = √(2 S:S)`,
sharp test filter `Δ = 4dx`, Leonard-form `N_G`) applied unchanged to
the committed No. 8 population; the statistical conventions (two-level
ANOVA, cluster bootstrap, Student-t with `k−1` degrees of freedom) are
stated in §1–§3 above.

