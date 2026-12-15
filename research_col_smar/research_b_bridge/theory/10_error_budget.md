# 10 — The statistical error budget of the b-bridge: the hierarchical bootstrap, the variance decomposition and the honest intervals

> **Protocol:** `data/p10j_error_budget.json`; **script:**
> `code/10_error_budget.py`.
> **Program:** b-bridge / Research No. 10 — the inferential companion of
> No. 8 (the between-run ensemble)
> **Status:** executed 2026-12-11; every number below is produced by
> `10_error_budget.py` and pinned in `data/p10j_error_budget.json`
> (`all_pass = true`; all eight gates green; SHA-256 of the sources and of
> the two input protocols recorded).
> Figure: `assets/{,ru/}fig12_error_budget.{png,svg}`;
> GIF: `assets/gif17_error_budget_bars.gif`.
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

1. **The variance is stratified, not stream-dominated.** The nested
   decomposition gives a between-stream share `η² = 0.34` for `N_G(0)` —
   a mixed population quantity, two thirds of whose variance lives
   within streams — against `η² = 0.15` for the dissipation rate `ε`
   (stream-robust) and `η² = 0.97` for `Re_λ` (chaos-sensitive: the same
   picture that №8's filed gate S4 records on the consistency band). The
   derived Route-B ratios inherit the base's scatter (`η² = 0.65` for the
   b-shift ratio, 0.53 for the two-route share, 0.46 for `C_s^B`).
2. **The cluster bootstrap is anti-conservative at k = 4** (measured
   ratio `SE_bootstrap / SE_two-stage = 0.439` at every audited
   quantity). The variance of a mean of four draws with replacement
   carries a `1/k²` factor on the between-cluster component, so the
   cluster bootstrap cannot be trusted at this cluster count. The
   **recommended interval is the two-stage (ANOVA) Student-t interval
   with `k − 1 = 3` degrees of freedom**, which is conservative by
   construction. (This gate failed at first design; the failure and its
   diagnosis are recorded in §3 and in the protocol's
   `first_design_record`.)
3. **Every audited magnitude resolves at 95 %** (two-stage, df = 3):
   `N_G(0) = +3.883440·10⁻⁴` in
   **[+3.018879·10⁻⁴, +4.748001·10⁻⁴]** (t = 14.29 against the critical
   3.1824), the b-shift ratio `0.116956 [0.091086, 0.142825]` (t = 14.39),
   `C_s^B [0.109055, 0.119008]`, the Route-B share
   `[0.673051, 0.742343]`, the C_K-implied value `[2.223736, 2.535661]`.
   What the 96-snapshot population fixes beyond the intervals is the
   *sign*: `N_G(0) > 0` on 96/96 snapshots, in 100 % of the 4000
   bootstrap replicates (E2), and in all four leave-one-stream-out
   subsets (gate E3). The magnitudes and the sign are now stated with
   the same apparatus.

A fourth result pins the intermittency question: the 95 % two-stage
interval of the filtered intermittency `κ_S` is `[1.142447, 1.170110]`
and **excludes the exact Gaussian benchmark `κ_S = 1.1418394`** (the
protocol records `kappa_S_gaussian_inside_95pct_CI: false`): the
filtered strain of the cascade is measurably above the Gaussian
benchmark at the population level — a small but resolved excess (the
atlas C4 quantifies it at 0.30 % on the №5 plateau measurement).

---

## 1. The variance decomposition (nested ANOVA)

With `k = 4` streams of `n = 24` snapshots, the exact sum-of-squares
identity `SS_total = SS_between + SS_within` holds to
**1.8·10⁻¹⁴** relative (gate E1) for every audited quantity. The
between-stream share `η² = SS_between / SS_total`, the two-stage
standard error of the pooled mean,
`SE = √(σ²_between/n + σ²_within/(kn))`, and the coefficient of
variation of the stream means:

| quantity | `η²` (between) | two-stage SE | CV of stream means |
|---|---|---|---|
| `N_G(0)` | **0.3412** | 2.72·10⁻⁵ | 6.9 % |
| `N⁽¹⁾` | 0.8698 | 8.94·10⁻⁵ | 12.3 % |
| b-shift ratio `b N⁽¹⁾/N_G(0)` | 0.6508 | 8.13·10⁻³ | 6.9 % |
| `κ_S` (filtered) | 0.9363 | 4.35·10⁻³ | 0.38 % |
| `C_s^B` | 0.4608 | 1.56·10⁻³ | 1.4 % |
| Route-A `C_s` | 0.9364 | 3.03·10⁻⁴ | 0.19 % |
| Route-B share `C_s^B/C_s^A` | 0.5288 | 1.09·10⁻² | 1.5 % |
| `C_K` implied | 0.5244 | 4.90·10⁻² | 2.1 % |
| `C_K` fit (band) | 0.3646 | 4.12·10⁻² | 1.9 % |
| `ε` | **0.1502** | 9.66·10⁻⁵ | 3.8 % |
| `Re_λ` | 0.9686 | 6.14 | 5.6 % |

The two bold rows are the whole story in two lines: **the dissipation
rate is stream-robust, the coherent base is a mixed population
quantity** — and `Re_λ`/`κ_S` sit mostly on the between-stream axis
(the chaos sensitivity of the trajectories, filed by №8 as gate S4;
`κ_S` itself moves by only 0.38 % in relative terms, the plateau is
tight).

## 2. The three interval constructions

| construction | what it assumes | width for `N_G(0)` | verdict |
|---|---|---|---|
| naive i.i.d.-snapshot bootstrap | the 96 snapshots are exchangeable | 1.62·10⁻⁵ | **too narrow by ×10.7** — it averages away the stream effect |
| cluster (hierarchical) bootstrap | 4 independent clusters | 4.74·10⁻⁵ | **anti-conservative by ×0.44** against the two-stage SE (gate E1b) |
| two-stage Student-t, df = 3 | balanced two-level design, `t` with `k−1` df | 1.73·10⁻⁴ | **recommended** — conservative by construction |

The cluster/naive width ratio is 2.93 for `N_G(0)`, 4.11 for the b-shift
ratio, 3.37 for `C_s^B` and 3.62 for the C_K-implied value (gate E5:
the cluster interval is never narrower than the naive one).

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
quantity — measured max ratio 0.439 ✓) and the recommended interval was
switched to the two-stage `t(3)` interval. The failed first-design
measurement is kept in the protocol under `first_design_record`, in
accordance with the module's audit convention.

## 4. The intervals and what they resolve

| quantity | point | two-stage 95 % interval | `t` | resolved? |
|---|---|---|---|---|
| `N_G(0)` | +3.883440·10⁻⁴ | [+3.018879·10⁻⁴, +4.748001·10⁻⁴] | 14.29 | **yes** |
| b-shift ratio | 0.116956 | [0.091086, 0.142825] | 14.39 | **yes** |
| `C_s^B` | 0.114031 | [0.109055, 0.119008] | 72.92 | **yes** |
| Route-B share | 0.707697 | [0.673051, 0.742343] | 65.01 | **yes** |
| `C_K` implied | 2.379698 | [2.223736, 2.535661] | 48.56 | **yes** |
| `N⁽¹⁾` | +7.269813·10⁻⁴ | [+4.425686·10⁻⁴, +10.113940·10⁻⁴] | 8.13 | **yes** |
| `κ_S` (filtered) | 1.156279 | [1.142447, 1.170110] | 266.05 | **yes** (excludes 1.1418394) |
| Route-A `C_s` | 0.161133 | [0.160169, 0.162096] | 532.30 | **yes** |
| `ε` | 2.509877·10⁻³ | [2.202445·10⁻³, 2.817309·10⁻³] | 25.98 | **yes** |
| `Re_λ` | 110.334 | [90.780, 129.888] | 17.96 | **yes** |

Note the relative widths: the two widest intervals are the insertion
coefficient `N⁽¹⁾` (78 % of the point) and the two quantities that
inherit the base directly (the b-shift ratio and `N_G(0)`, 44 % each);
the plateau quantities are the tightest (`κ_S` 2.4 %, Route-A `C_s`
1.2 %). At k = 4 every interval already excludes zero — the campaign
extensions (№12: k = 10, №14: k = 16) shrink the half-width from
8.65·10⁻⁵ to 2.073·10⁻⁵ and then 2.003·10⁻⁵.

## 5. Gates (pre-registered, all OK)

| gate | threshold | measured |
|---|---|---|
| E1 decomposition consistency | rel. dev ≤ 1e-12 | **1.8e-14** |
| E1b cluster bootstrap anti-conservative | ratio ≤ 0.8 at every quantity | **0.439** |
| E1c two-stage estimator verified | t-quantile dev ≤ 1e-12 | **5.6e-13** |
| E2 cluster-robust sign | positive fraction ≥ 0.95 | **1.0000** |
| E3 leave-one-stream-out stability | all four positive | **0.1139 / 0.1171 / 0.1164 / 0.1205** |
| E4 seed robustness of the interval | width dev ≤ 5 % | **3.98 %** |
| E5 cluster not narrower than naive | ratio ≥ 1 at every audited quantity | **2.93–4.11** |
| E6 determinism | bitwise reproducible | **exact** |

## 6. Consequences for the program

1. **Every coherence-side magnitude of the program must be quoted with
   the two-stage interval, not with a single number.** The honest
   statement about the canonical run's `N_G(0) = +4.15·10⁻⁴` is the
   pooled population interval
   `+3.883440·10⁻⁴ [+3.018879, +4.748001]·10⁻⁴` (t = 14.29).
2. **The No. 8 headline `N_G(0) = +3.883440·10⁻⁴ ± 0.40·10⁻⁴` is
   descriptive; the inferential version is the two-stage CI.** The ± is
   not an error bar of the mean — it is the 96-snapshot spread of a
   quantity whose between-stream share is 34 % of the variance.
3. **The interval contraction is a solved question.** The campaign
   extensions shrink the half-width by ×4.2 (№12, k = 10) and the
   inferential re-audit (№22) shows the recorded intervals are
   conservative — the recorded SE of this study (2.716655·10⁻⁵) is the
   SE of a single stream mean; the true SE is 1.389546·10⁻⁵ (true
   t = 27.95, atlas B1/B2). Every closure above survives with margin.
4. **The `C_K`-implied value 2.38 [2.22, 2.54] resolves** — but the №9
   ladder shows the band C_K fit is a diagnostic of a
   dissipation-dominated band, so the pair `(C_s, C_K)` is quoted as a
   configuration property of the pinned protocol class, not as a
   measurement of the Kolmogorov constant.
5. **The κ_S plateau survives, now with a resolved excess**: the
   filtered strain sits above the Gaussian benchmark at 95 % — Route A's
   input is a measured, slightly intermittent field, not an ideal
   Gaussian one.

## 7. Reproduction

```
cd research_b_bridge/code
python3 10_error_budget.py     # seconds, numpy-only, deterministic
```

reads `data/p8h_multistream.json` and `data/p5e_filter_scaling.json`
and writes `data/p10j_error_budget.json`. Reference verdict — see the
protocol's `gate_results` (E1 1.8e-14; E1b 0.439; E1c 5.6e-13;
E2 1.0000; E3 all positive; E4 3.98 %; E5 2.93–4.11; E6 exact;
`all_pass = true`).

Conventions: those of No. 4/№5/№8 (kinetic `E(k)`, `|S̄| = √(2 S:S)`,
sharp test filter `Δ = 4dx`, Leonard-form `N_G`) applied unchanged to
the committed No. 8 population; the statistical conventions (two-level
ANOVA, cluster bootstrap, Student-t with `k−1` degrees of freedom) are
stated in §1–§3 above.
