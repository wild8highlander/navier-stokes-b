<div align="center">

```
██████╗      ██████╗  ██████╗  ██╗ ██████╗   ██████╗  ███████╗
██╔══██╗  ╥  ██╔══██╗ ██╔══██╗ ██║ ██╔══██╗ ██╔════╝ ██╔════╝
██████╔╝     ██████╔╝ ██████╔╝ ██║ ██║  ██║ ██║      █████╗
██╔══██╗     ██╔══██╗ ██╔══██╗ ██║ ██║  ██║ ██║      ██╔══╝
██████╔╝     ██████╔╝ ██║  ██║ ██║ ██████╔╝ ╚██████╗ ███████╗
╚═╝  ╚═╝     ╚═╝  ╚═╝ ╚═╝  ╚═╝ ╚═╝ ╚═════╝   ╚═════╝ ╚══════╝
        b - b r i d g e   ·   p h a s e - c o h e r e n c e
```

# 🌉 B·BRIDGE — the Phase-Coherence Program

### **One geometric constant `b`. Two routes. Eighteen measured studies — fifteen verified, three findings filed.**

A self-contained, self-verifying theory module for the
[navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) research
program: the **b-bridge** layer that derives the Smagorinsky–Kolmogorov
constants from the geometric correction
`b = 1/(4π + 2√3) ≈ 0.06238` (`θ_b ≈ 0.06242 rad`) through the chain

> **`b → phase coherence → transport statistics → (C_K, C_s)`**

with the κ_S-corrected master relation **`C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`**
as the hub.

[![Studies](https://img.shields.io/badge/studies_12_measured_%C2%B7_11_pass_%C2%B7_1_filed-2B579A?style=for-the-badge)](#verification)
[![Python](https://img.shields.io/badge/Python-3.9%2B%20numpy--only-3776AB?style=flat-square&logo=python&logoColor=white)](#quick-start)
[![Protocols](https://img.shields.io/badge/protocols_SHA--256_pinned-013243?style=flat-square)](#provenance--honesty)

</div>

---

## What is inside

```
research_b_bridge/
├── README.md                        ← you are here
├── README_RU.md                     ← the same in Russian
├── MANIFEST.sha256                  ← SHA-256 of every file in this folder
├── code/
│   ├── 01_audit_kappa.py            ← No.1: the executable κ_S moment-closure audit
│   ├── sk_core_kappa.py             ← No.1: additive κ_S-explicit master-relation patch
│   ├── sk_core.py                   ← No.1/№4: pinned byte-identical copy of the
│   │                                   master-track core (makes №4 self-contained)
│   ├── 02_b_response_experiment.py  ← No.2: THE module — response calculus of B_θ
│   │                                   (grid 48³, seed 20261210, four protocol fields)
│   ├── 03_joint_universality.py     ← No.3: theorems J1–J4 (imports 02, same fields)
│   ├── 04_dns_unified_functional.py ← No.4: the unified functional on P4 DNS
│   │                                   (seed 424242, ~5–7 min, bitwise deterministic)
│   ├── 05_filter_scaling.py         ← No.5: κ_S(Δ), N_G(Δ) and the route gap per filter
│   │                                   width (10 configs × 24 snapshots; G1: bitwise
│   │                                   reproduction of the №4 ensemble, diff = 0.0)
│   ├── 06_dynamic_b_procedure.py    ← No.6: the exact O(s) response of the dynamic
│   │                                   Germano-Lilly constant (theorem T-6B, 1.1·10⁻⁷)
│   ├── 07_ensemble_robustness.py    ← No.7: 16 fresh realizations (seed 20261211) —
│   │                                   the manufactured constant and c₃ as universals
│   ├── 08_multistream_ensemble.py   ← No.8: between-run ensemble — 4 forcing streams
│   │                                   (S1 bitwise vs №4; 96/96 forward; b-shift + error)
│   ├── 09_viscosity_ladder.py       ← No.9: the viscosity ladder — resolution against
│   │                                   Reynolds number (4 rungs of the P4 protocol)
│   ├── 10_error_budget.py           ← No.10: the statistical error budget — nested
│   │                                   ANOVA, hierarchical bootstrap, two-stage intervals
│   ├── 11_b_response_filter_axis.py ← No.11: the b-response of Route B along the
│   │                                   filter-width axis (8 test-filter configurations)
│   ├── 13_resolution_96.py          ← No.13: the resolved 96³ cascade (the P5b plan executed —
│   │                                   resumable `--budget` runner; W2/W3 pass, W1/W4 filed with
│   │                                   the decay-dominated energy-budget diagnosis)
│   ├── 14_stream_campaign.py        ← No.14: the forcing-stream campaign S11–S16 — the N_G(0)
│   │                                   interval closes tighter at k = 16 (t = 5.66)
│   ├── 15_state_conditional_r.py    ← No.15: the state-conditional response ratio — the forward
│   │                                   class excludes zero; the exact backscatter census
│   ├── 16_backtransfer_state.py     ← No.16: the X2 anatomy — the backscatter state is a
│   │                                   transient (returns forward after +1600 steps)
│   ├── 17_cross_method_check.py     ← No.17: the cross-method check — an independent RK4/
│   │                                   rotation-form solver; the sign claim survives it
│   ├── 18_control_b_nulls.py        ← No.18: the control-constant study — is the pinned b
│   │                                   selected by the data? (percentile 14.6 %, b compatible)
│   ├── 12_stream_extension.py       ← No.12: the forcing-stream extension — the
│   │                                   N_G(0) interval closes at k = 10 (X1–X5; first filed finding)
│   ├── p4_dns_les.py                ← master-track DNS engine, pinned copy
│   │                                   (SHA-256 matches the protocol's provenance record)
│   └── make_figures.py              ← regenerates every figure in assets/ from the
│                                       pinned protocols (default: fig7–14 only; --all)
├── theory/
│   ├── 01_cs_moment_closure_audit.md  ← No.1: the audit; Route A vs Route B; corrected base equation
│   ├── 02_b_theta_response.md         ← No.2: B_θ structure, symmetry theorems, response calculus
│   ├── 03_joint_universality.md       ← No.3: the two-route curve, the balance angle, the verdict
│   ├── 04_dns_unified_functional.md   ← No.4: the real-cascade measurement, the reproducibility finding
│   ├── 05_filter_scaling.md           ← No.5: the filter-width axis, measured
│   ├── 06_dynamic_b_procedure.md      ← No.6: the dynamic-procedure insertion theorem
│   ├── 07_ensemble_robustness.md      ← No.7: the ensemble form of the coherence response
│   ├── 08_multistream_ensemble.md     ← No.8: the forcing-stream axis, measured
│   ├── 09_viscosity_ladder.md         ← No.9: the resolution / Reynolds ladder
│   ├── 10_error_budget.md             ← No.10: the statistical error budget
│   ├── 11_b_response_filter_axis.md   ← No.11: the b-response along the filter axis
│   ├── 12_stream_extension.md         ← No.12: the interval closure + the filed finding
│   ├── 13_resolution_96.md            ← No.13: the 96³ plan execution + the decay diagnosis
│   ├── 14_stream_campaign.md          ← No.14: the k = 16 campaign
│   ├── 15_state_conditional_r.md      ← No.15: the conditional machinery + the census
│   ├── 16_backtransfer_state.md       ← No.16: the X2 transient verdict
│   ├── 17_cross_method_check.md       ← No.17: the independent solver
│   └── 18_control_b_nulls.md          ← No.18: the control-constant study
├── data/
│   ├── p1a_kappa_audit.json        ← pinned protocol No.1 (Gaussian benchmark, corrected constants)
│   ├── p2b_b_response.json         ← pinned protocol No.2 (all_pass = true, code SHA-256 locked)
│   ├── p3c_joint_universality.json ← pinned protocol No.3 (all_pass = true, J1–J4)
│   ├── p4d_dns_functional.json     ← pinned protocol No.4 (all_pass = true, T-D0…T-D4)
│   ├── p5e_filter_scaling.json     ← pinned protocol No.5 (all_pass = true, G1 bitwise)
│   ├── p5e_filter_scaling_rerun_2026-12-11.json ← the G1 rerun in another environment
│   │                                   (all_pass = false: G1 deviates at 8.5·10⁻¹⁴ — the
│   │                                   environment qualifier, see the audit addendum)
│   ├── p6f_dynamic_b_procedure.json← pinned protocol No.6 (all_pass = true, T-6A…T-6C)
│   ├── p7g_ensemble_robustness.json← pinned protocol No.7 (all_pass = true, G1–G5)
│   ├── p8h_multistream.json        ← pinned protocol No.8 (all_pass = true, S1–S4)
│   ├── p9i_viscosity_ladder.json   ← pinned protocol No.9 (all_pass = true, V1–V3)
│   ├── p10j_error_budget.json      ← pinned protocol No.10 (all_pass = true, E1–E6)
│   ├── p11k_b_response_filter_axis.json ← pinned protocol No.11 (all_pass = true, K1–K6)
│   ├── p12l_stream_extension.json   ← pinned protocol No.12 (5/6 gates pass;
│   │                                   X2 filed)
│   ├── p13m_resolution_96.json      ← pinned protocol No.13 (W2/W3 pass; W1/W4 filed)
│   ├── p14n_stream_campaign.json    ← pinned protocol No.14 (7/7 gates pass)
│   ├── p15o_state_conditional_r.json ← pinned protocol No.15 (5/5 gates pass)
│   ├── p16p_backtransfer_state.json ← pinned protocol No.16 (5/5 gates pass)
│   ├── p17q_cross_method.json       ← pinned protocol No.17 (R1/R5 pass; 4 filed)
│   └── p18r_control_b.json          ← pinned protocol No.18 (4/4 gates pass)
│                                       X2 filed — the draw-dependence finding)
├── assets/                          ← figures PNG+SVG (English labels)
│   └── ru/                          ← the same set with Russian labels
├── engine/                          ← the management and calculation layer:
│   ├── bb_core.py                   ← the calculation core (one source of truth)
│   ├── bb_registry.py               ← the protocol registry + the verification state
│   ├── bb_claims.py                 ← the claims registry (documentation drift check)
│   ├── bb_export.py                 ← the web exporter (bundle.json from the protocols)
│   ├── bb_manifest.py               ← the SHA-256 manifest (build + verify)
│   ├── bb_cli.py                    ← the command-line face (bb list|show|verify|…)
│   └── selftest.py                  ← the engine's own verification
├── web/                             ← the web front-end (no build step, no deps):
│   ├── index.html                   ← the shell (dashboard · studies · explorers · …)
│   ├── assets/app.js                ← the application (data-driven, EN/RU)
│   ├── assets/charts.js             ← the SVG chart layer
│   ├── assets/styles.css            ← the design system
│   └── data/bundle.json             ← the exported bundle (never hand-typed)
├── docs/                            ← the module's own documentation:
│   ├── NUMBERS_GUIDE.md               how to read, interpret and verify
│   │                                   every number (+ the _RU twin)
│   ├── AUDIT_2026-12-11.md            the full audit (all checks, findings, fixes)
│   ├── CLAIMS.json                   ← the claims registry (every README number,
│   │                                   with its protocol, pointer and tolerance)
│   ├── GLOSSARY.md                    every symbol, defined once
│   └── ROADMAP.md                     the open axes, ordered by value ÷ cost
├── Makefile                         ← the orchestration (verify · export · manifest ·
│                                       figures · studies · package)
└── push_packages/                   ← the three original push packages preserved intact:
    ├── no2/ · no3/ · no4/             README_PUSH + PR template + apply_and_push.sh
    │                                   + MANIFEST + the full files/ payload
    └── README.md                     ← the payload mapping and the branch-chain state
```

## The eighteen studies

| # | Study | Question | Headline result | Protocol |
|---|---|---|---|---|
| **No.1** | **κ_S closure audit** | Where does the master relation hide a moment closure? | The corrected hub `C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`; exact Gaussian benchmark `κ_S = 1.1418394`; `C_s(κ_S=1) = 0.17327` vs Lilly `0.17326` (Δ = 6·10⁻⁶); the two routes **A** (Lilly flux, amplitude statistics) and **B** (Germano a priori, signed third-order correlation) split apart | `p1a_kappa_audit.json` |
| **No.2** | **Response theory of B_θ** | What does the phase rotation change? | The odd–even selection rules: every third-order statistic of `B_θ u` acquires an **O(s) response on any field, including Gaussian** (verified to **3·10⁻⁸**), `κ_S` and `E(k)` respond only at O(b²) — **Δκ_S/κ_S ≤ 0.32 %** at `θ_b` ⇒ ΔC_s/C_s ≤ 0.16 % through Route A; all first-order coefficient tensors `A₂, A₃, B₂, B₃, Λ₁, Λ₂, M3⁽¹⁾` derived in closed form and unified into **one functional** (field factor → `w = ω̂×u⊥`) | `p2b_b_response.json` |
| **No.3** | **Joint universality of (C_s, C_K)** | What exactly does `b` determine? | **J1** the two-route curve `C_s(s)=√B(s)`, `C_K(s)` is deterministic (identity to **6.7·10⁻¹⁶**); **J2** its response is linear (`β₁` fit/pred **1.00000002–1.00000003**); **J3** the balance angle `s* = 1.21–1.38 > 1` sits **outside** the rotation range; **J4** at `θ_b` the routes separate by **×52–2080**: Route A ≤ 0.06 %, Route B injects `C_s^{inj} = 0.0338–0.0365` = **21–22 %** of the Route-A value | `p3c_joint_universality.json` |
| **No.4** | **The unified functional on P4 DNS** | Does it survive a real cascade? | One pass of `germano/kappa/m3_coefficients` over the stationary DNS ensemble (48³, Re_λ = 167.6): linear response verified to **4·10⁻⁵**; the base numerator `N_G(0) = +2.58·10⁻⁴` on **24/24 snapshots** (100 % forward); the b-shift **`b·N⁽¹⁾/N_G(0) = 1.08–1.13` — O(1)**, the coherence channel rivals the dynamic base; the κ_S shield ≤ 7·10⁻⁵; Route B `C_s^B = 0.0334–0.0347`, `C_K-implied ≈ 11.7–12.4`; no inertial range at 48³ (slope −3.35) — a quantified resolution limit, not a failure | `p4d_dns_functional.json` |
| **No.5** | **Filter-width scaling of the two routes** | How do the routes scale with Δ? | The designated No.1 §5 / No.4 §7.3 axis, measured over **10 filter configurations** (Δ/dx ∈ {1,2,3,4,6} × {sharp, Gaussian} × 24 snapshots): gate **G1 — bitwise reproduction of the №4 ensemble (max abs diff = 0.0 in the producing environment; in another environment the same gate deviates at machine precision, 8.5·10⁻¹⁴ — the environment qualifier below)**; κ_S(Δ) plateau [1.1385, 1.1467] (near-Gaussian at every resolved filter); Route-B share `C_s^B/C_s,A` grows **0.125 → 0.335** with Δ (sharp), `C_K-implied` falls **4562 → 6.4** — the resolution statement becomes a directed curve; the Leonard structural zero `N_G(Δ=dx) = +5.3·10⁻⁹` | `p5e_filter_scaling.json` |
| **No.6** | **The b-response of the dynamic procedure** | What does b do to the Germano-Lilly constant? | New theorem **T-6B**: the exact O(s) response of the dynamic constant `dC = (A₁D − AD₁)/D²` with explicit insertion functionals for the L and M kernels at both filter levels — verified on DNS to **1.1·10⁻⁷** (T-6A at 2Δ: 6.9·10⁻⁹); the measured shift `dC·b ≈ −10⁻⁴` exceeds the dynamic base by **×8.4–136**; even channel ≤ 0.3 %; raw `C_dyn²(0) < 0` on **21/24** snapshots — backscatter detection, reported unclamped | `p6f_dynamic_b_procedure.json` |
| **No.7** | **Ensemble robustness (16 realizations)** | Are the headline numbers ensemble facts? | 8 gaussian + 8 coherent fresh realizations (seed 20261211): probe linearity ≤ **3·10⁻⁸ on 16/16**; forward sign **16/16**; the manufactured constant `c_s^{inj}/C_s,A = 0.208 ± 0.011`, **16/16 in the pre-registered band**; the w³-turnover `c₃ = −0.432 ± 0.030` — the No.3 universality candidate **confirmed as an ensemble fact**; the even-channel scatter quantified (median 0.66, spread [0.10, 2.59], subdominance median 0.033) | `p7g_ensemble_robustness.json` |
| **No.8** | **The between-run ensemble (4 forcing streams)** | Do the DNS numbers survive a different forcing draw? | Four streams of the committed P4 protocol (96 snapshots): gate **S1 — stream 0 reproduces the pinned No.4 ensemble bitwise (diff = 0.0)**; forward base **96/96 snapshots** (population theorem); the base magnitude is stream-dependent — `N_G(0) = +1.84·10⁻⁴ ± 1.0·10⁻⁴` pooled; the b-shift ratio `2.30 ± 1.70` (per-stream 0.92–5.13, O(1)-or-larger everywhere); ε and Re_λ stream-robust (≤ 4.3 % / ≤ 9 %) | `p8h_multistream.json` |
| **No.9** | **The viscosity ladder** | How do resolution and Reynolds number trade off? | The P4 protocol re-run at four viscosities (ν = 0.0035 / 0.005 / 0.0075 / 0.01), gates **V1–V3**: the canonical rung reproduces the pinned №4 rows snapshot-by-snapshot to machine precision (**8.5·10⁻¹⁴**), Re_λ strictly decreases (**166.9 → 61.7**) and `k_max/k_η` strictly increases (**1.24 → 3.32**); the **negative** result: resolving the dissipation range makes the band *steeper*, not Kolmogorov-like (**slope −3.34 → −9.73**, the C_K fit collapsing **3.19 → 0.11**), the coherent base falls **18.7×** (its sign surviving 48/48 snapshots) and the Route-B share drops **0.208 → 0.138** — the resolution statement becomes a directed curve with a price | `p9i_viscosity_ladder.json` |
| **No.10** | **The statistical error budget** | What are the honest intervals of the DNS-side numbers? | The nested-ANOVA decomposition of the committed 96-snapshot population: the between-stream share is **η² = 0.98–1.00** for every coherence-side quantity (against **0.056** for ε); the **cluster bootstrap is anti-conservative at k = 4** (measured ratio **0.430**), so the recommended interval is the two-stage Student-t with 3 degrees of freedom; the **sign** of the coherent base is resolved (96/96, 100 % of 4000 replicates, all four LOO subsets positive) while its **magnitude is not** — the two-stage 95 % interval of `N_G(0)` is **[−1.80·10⁻⁴, +5.48·10⁻⁴]**; the filtered κ_S interval **contains the exact Gaussian benchmark** | `p10j_error_budget.json` |
| **No.12** | **Closing the interval on N_G(0)** | Can the coherence channel's magnitude be resolved by more independent draws? | Streams S5–S10 pooled with the pinned S1–S4 → **k = 10, 240 snapshots**; the hierarchical t(9) interval on the coherence base **CLOSES: N_G(0) = +1.864·10⁻⁴ [+0.799, +2.930]·10⁻⁴** (t = 3.96 vs 2.262; at k = 4 it was open [−1.80, +5.48]·10⁻⁴) — and the closure cascades: **C_s^B = +2.73·10⁻² [+1.67, +3.79]·10⁻² and C_s^B/C_s,A = 0.168 [0.103, 0.234] are now resolved**. The program's first **filed finding**: one draw in ten is a full backscatter state (S5: N_G(0) < 0 on 24/24 snapshots at healthy κ_S = 1.1403 / Re_λ = 166.8) — the forward base is **draw-dependent**; the response ratio r stays open (+0.825 [−2.02, +3.67], LOO ratios 0.35–1.77 all positive) | `p12l_stream_extension.json` |
| **No.11** | **The b-response along the filter axis** | Does the coherence channel survive the whole filter family? | The b-shift ratio `r(Δ) = b·N⁽¹⁾(Δ)/N_G(Δ)` measured on the real cascade over **eight test-filter configurations** (sharp Δ/dx = 1…6, Gaussian 2/4/6), gates **K1–K6**: machine-precision reproduction of the pinned №4 rows (**8.5·10⁻¹⁴**, relative 3.5·10⁻¹⁵), 100 % forward base at every width, the small-s odd-channel linearity (**≤ 4.5·10⁻⁵**), the physical-angle residual (**≤ 4.4·10⁻²**), the κ_S shield (**≤ 9.4·10⁻⁴**) and the channel size on the resolved widths (**r = 1.93 / 1.87 / 1.10** sharp at Δ = 2/3/4 dx, **0.88 / 0.94 / 0.91** Gaussian at 2/4/6 dx) — and the finding the first design got wrong: the channel **decays** with Δ, `r = 0.334` at Δ = 6 dx sharp, which **refutes** the blanket hypothesis (recorded in the protocol, not hidden) | `p11k_b_response_filter_axis.json` |
| **No.13** | **The resolved 96³ cascade (P5b executed)** | Does Route A become well-posed on the resolved cascade? | The pre-registered 96³ run of the pinned protocol (resumable budget runner; W0 gates pin the grid-generic diagnostics port **bitwise** to the original machinery and the pinned №8 row 0). **W2+W3 PASS**: `k_max/k_η = 4.34` (2.90 dealias-limited) — the resolution corner is reached — and the forward base survives at the lower energy: **N_G(0) > 0 on 24/24 snapshots**. **W1/W4/W5 FILED** with a structural diagnosis: the protocol's energy budget is **decay-dominated** (`dE/dt = −2.0·ε_visc` on the fresh probe, `−3.7·ε_visc` on the pinned-window regression; the injection ceiling `dt²P/2` is two orders below the loss) — the plan's ε-carryover assumption is refuted by the run, the band `k∈[4,9]` sits at `k·η = 0.36–0.81` (dissipation-straddled, slope −6.44), and the escape moves to a **forced-stationary protocol variant** (a new pre-registered design, not a tuning) | `p13m_resolution_96.json` |
| **No.14** | **The forcing-stream campaign (k = 16)** | Does the N_G(0) interval close tighter with more independent draws? | Six fresh streams S11–S16 (seeds 424252–424257), pooled with the pinned S1–S10 → **k = 16, 384 snapshots**: all six new streams **forward 24/24** (no new backscatter draws); the hierarchical t(15) interval on the coherence base **CLOSES TIGHTER: N_G(0) = +2.23·10⁻⁴ [+1.39, +3.07]·10⁻⁴, t = 5.66** (at k = 10 it was [+0.80, +2.93]·10⁻⁴, t = 3.96); the census: **15/16 forward** (1/16 backscatter across the whole pool); LOO and bootstrap-seed robustness hold | `p14n_stream_campaign.json` |
| **No.15** | **The state-conditional response ratio** | Does grouping r = b·N⁽¹⁾/N_G(0) by state close its interval? | The pooled statistic mixes two populations — grouping by the state classifier fixes it: the **forward class r = 1.77 [+0.72, +2.81] at k = 10 and 1.50 [+0.87, +2.13] at k = 16 — EXCLUDES ZERO at both k**; the backscatter census `p̂ = 0.10` (k = 10) with the **exact Clopper-Pearson interval [0.0025, 0.4450]** (two independent implementations agreeing to 1.1·10⁻¹⁶); the data-selected constant **c\* = N_G(0)/N⁽¹⁾ = 0.0485** vs the pinned b = 0.0624; the quantified sampling plan: the projected half-width falls 6.5·10⁻⁵ (k=16) → 4.5·10⁻⁵ (k=30) → 3.5·10⁻⁵ (k=50) | `p15o_state_conditional_r.json` |
| **No.16** | **The X2 backscatter-state anatomy** | Large-scale shear, initial conditions, or a persistent attractor? | The same trajectories re-run bitwise (window A reproduces the pinned №12 rows, max dev **0.0**) and extended by **+1600 steps**: the backscatter state of seed 424246 **returns FORWARD on 24/24 snapshots** (mean N_G(0): −3.67·10⁻⁵ → +2.28·10⁻⁵) — **a transient, not an attractor**; and no large-scale diagnostic separates the states (`E_large`, `U_large`, `S_large`, longitudinal skewness, vortex stretching all inside the forward spread) — the sign of N_G(0) at stream level is a **window-phase property**, not a flow regime | `p16p_backtransfer_state.json` |
| **No.17** | **The cross-method check** | Do the structural claims survive a completely independent solver? | RK4 + rotation form + full-complex FFT + Hermitian IC — numerics sharing NOTHING with the pinned engine: **R1 determinism bitwise** and **the forward base N_G(0) > 0 on 24/24 cross-method rows (+4.19·10⁻⁴)** — the sign claim is solver-independent; the magnitude agreement is entangled with the decay stage (κ_S 1.165 vs 1.142, slope −2.15 vs −3.31, ε-ratio 0.39 — filed with the №13 decay diagnosis); the shared escape: the forced-stationary protocol | `p17q_cross_method.json` |
| **No.18** | **The control-constant study** | Is the pinned b selected by the data? | The b-free measurement: the forward class implies **c\* = N_G(0)/N⁽¹⁾ = 0.0485** against the pinned b = 0.0624; the response identity `r(c) = c/c\*` verified to 4.4·10⁻¹⁶ on a 2001-point grid; the verdict: **r(b) = 1.29 lies INSIDE the conditional interval [+0.72, +2.81]** — b is data-compatible; the selection percentile: **14.6 %** of uniform controls on [0, 3b] fit the data at least as well (the honest "how special is b" number, to be narrowed by the campaign) | `p18r_control_b.json` |

**The arc of the program.** No.1 finds that the constants live on two
independent routes and only one of them carries phase information.
No.2 proves the rotation `B_θ` talks to *exactly that* route, at O(b).
No.3 quantifies precisely what `b` determines on the two-route universality
curve — the sign, the linearity `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` (the
dynamic-procedure correction) and ~21 % of the synthetic-field deficit —
and falsifies the naive claim "*`b` alone derives `C_s = 0.173`*".
No.4 measures the missing piece on a real cascade: the coherent base
`N_G(0)` of turbulence at a coarse test filter, which the b-shift rivals at
O(1). No.5 extends the measurement along the filter-width axis and turns
the resolution limit into a directed curve. No.6 closes the loop with LES
practice: the *dynamic* Germano-Lilly constant responds to the same single
coherence insertion, through a theorem exact to 10⁻⁷ on real turbulence.
No.7 converts the synthetic headline numbers into ensemble distributions —
the manufactured constant, the w³-turnover and the selection rules are
properties of the protocol *class*, not of four draws. No.8 turns the DNS
side into a population (four forcing streams, 96 snapshots) and shows that
the coherent base is *stream-dependent*. No.9 walks the viscosity ladder,
turning the resolution caveat into a directed curve. No.10 supplies the
inferential apparatus and, with it, the program's most important negative
result: at 48³ with four streams the **sign** of the coherent base is
resolved and its **magnitude is not**. No.11 closes the last open axis of
the coherence channel — its b-response along the whole filter family — and
finds that the channel is O(1) at every resolved filter width but **decays**
as the filter is coarsened (r = 0.33 at Δ = 6 dx).

## The two routes (where the geometry enters)

| | **Route A** — Lilly flux | **Route B** — Germano a priori |
|---|---|---|
| estimator | `C_s²` from ⟨\|S̄\|³⟩ (amplitude statistics, `κ_S`) | `C_s²` from `−⟨L_ij S̄_ij⟩` (signed third-order correlation) |
| vanishes on random-phase fields | no | **yes, identically** |
| response to `B_θ` | only **O(b²)** (even) | **O(b)** (odd) — injected on any field |
| at `θ_b` (synthetic protocol) | ≤ 0.06 % | **21–22 %** (separation ×51–2080; ensemble 0.208 ± 0.011 — №7) |
| at `θ_b` (real cascade, Δ = 4dx) | ≤ 7·10⁻⁵ | **O(1)**: `b·N⁽¹⁾/N_G(0) = 1.08–1.13` |
| filter-width dependence (№5) | flat: κ_S plateau [1.1385, 1.1467] | share grows **0.125 → 0.335** (sharp, Δ/dx 2→6) |
| dynamic procedure (№6) | — | insertion theorem to 1.1·10⁻⁷; shift **O(10)** the base |
| b-sensitivity | *shielded* | *the coherence channel* |
| statistical status (№10) | **resolved**: κ_S 95 % CI [1.1198, 1.1618] contains the exact Gaussian 1.1418394 | **sign resolved, magnitude not**: two-stage 95 % CI of N_G(0) = [−1.80·10⁻⁴, +5.48·10⁻⁴] (η²_between = 0.98) |

## Quick start

```bash
cd research_b_bridge/code

python3 01_audit_kappa.py              # No.1: κ_S audit          → p1a_kappa_audit.json
python3 02_b_response_experiment.py    # No.2: response calculus  → p2b_b_response.json
python3 03_joint_universality.py       # No.3: J1–J4 (~2–3 min)   → p3c_joint_universality.json
python3 04_dns_unified_functional.py   # No.4: DNS (~5–7 min)     → p4d_dns_functional.json
python3 05_filter_scaling.py           # No.5: filter axis (~4 min) → p5e_filter_scaling.json
python3 06_dynamic_b_procedure.py      # No.6: dynamic theorem (~5 min) → p6f_dynamic_b_procedure.json
python3 07_ensemble_robustness.py      # No.7: ensemble (~6 min)  → p7g_ensemble_robustness.json
python3 08_multistream_ensemble.py     # No.8: 4 DNS streams (~18 min) → p8h_multistream.json
python3 09_viscosity_ladder.py         # No.9: viscosity ladder (~30 min) → p9i_viscosity_ladder.json
python3 10_error_budget.py             # No.10: error budget (seconds) → p10j_error_budget.json
python3 11_b_response_filter_axis.py   # No.11: b-response filter axis (~35 min) → p11k_b_response_filter_axis.json
python3 12_stream_extension.py         # No.12: stream extension (~30 min) → p12l_stream_extension.json
python3 13_resolution_96.py            # No.13: the 96^3 P5b stream (~45 min; resumable --budget SECONDS)
python3 14_stream_campaign.py          # No.14: the S11-S16 campaign (~30 min; resumable)
python3 15_state_conditional_r.py      # No.15: the state-conditional machinery (seconds)
python3 16_backtransfer_state.py       # No.16: the X2 anatomy (~27 min; resumable)
python3 17_cross_method_check.py       # No.17: the cross-method solver (~25 min; resumable)
python3 18_control_b_nulls.py          # No.18: the control constants (seconds)
python3 make_figures.py                # regenerates fig7–14 in ../assets/ (en + ru); --all for fig1–6 too
```

The **engine** is the management and calculation layer above the studies:

```bash
cd research_b_bridge/engine

python3 bb_cli.py list        # the study table with the verification state
python3 bb_cli.py verify      # registry + gates + manifest + claims
python3 bb_cli.py claims      # the documentation drift check (docs/CLAIMS.json)
python3 bb_cli.py selftest    # the engine's own verification (16 checks)
python3 bb_cli.py export      # rebuild web/data/bundle.json from the protocols
python3 bb_cli.py calc cs --ck 1.5 --kappa 1.1418394
```

and the **web front-end** is a dependency-free static site that reads that
bundle — open `research_b_bridge/web/index.html` directly (the bundle is
also written as `bundle.js`, so `file://` works) or serve it:

```bash
cd research_b_bridge/web && python3 -m http.server 8765
# → http://127.0.0.1:8765/index.html
```

The site has six views: the dashboard, the eighteen studies (gates, headline
numbers, charts, figures, provenance), five interactive explorers (the
master relation, the two-route curve, the filter-width axis, the error
budget and the dynamic procedure), the full gate table, the glossary and
the gallery. EN/RU switch, dark/light theme, no network, no build step.

The front-end is loaded as **classic scripts**, not as ES modules: module
scripts are CORS-blocked on `file://`, and the site has to work from a
plain folder. `web/assets/charts.js` therefore publishes its API as
`window.BBCharts` and `web/assets/app.js` wraps itself in an IIFE.

* NumPy only for the studies; Matplotlib for the figures. No network, no
  tuning, no environment variables (one optional exception: №1 accepts
  `B_BRIDGE_RESULTS` pointing at the master-track results directory).
* The committed JSON protocols in `data/` were produced by exactly these
  scripts; each protocol records the SHA-256 of its sources, so every
  number in this README is reproducible from the committed code. The
  rerun audit of 2026-12-11 confirmed this at **byte level** for №2–4
  and №5's G1 gate (diff = 0.0 vs the pinned №4 ensemble) **in the
  environment that produced them**.
* **The environment qualifier (a v3 finding).** Bitwise reproduction is
  a statement about *one* numerical environment. Re-running №5's G1 gate
  here — the same pinned trajectory, the same code, a different FFT
  implementation — deviates at machine precision
  (**max abs diff = 8.5·10⁻¹⁴**, i.e. the gate **fails** on the bitwise
  criterion and passes on the machine-precision one). The rerun protocol
  is kept as `data/p5e_filter_scaling_rerun_2026-12-11.json`; the pinned
  protocol is unchanged. The same deviation appears in №11's K1 gate,
  which is why that gate is registered as *machine-precision
  reproduction* and why the bitwise claim in this module is always stated
  with its environment qualifier. See `docs/AUDIT_2026-12-11.md` §6.
* No.4/5/6 load `p4_dns_les.py` (pinned copy included, together with its
  `sk_core.py` dependency — the module is self-contained). No.1's *rerun*
  needs the master-track tensor dumps `p5c_tensors_{dns,gauss}.f64`
  (located automatically by upward search; its pinned protocol
  `data/p1a_kappa_audit.json` is committed here).

## Verification

Every study carries its gates in the master-laboratory style: an independent
formula, a threshold, a source; a gate that cannot be computed fails honestly.

```text
[PASS] T1  master expansion identity   ≤ 3.6·10⁻¹⁶    [PASS] J1  two-route determinism    6.7·10⁻¹⁶
[PASS] T2  div B_θ[u] = −sinθ·ω (L2)   ≤ 1.4·10⁻¹⁵    [PASS] J2  curve response β₁        1.00000002–1.00000003
[PASS] T3  odd–even selection rules    3·10⁻⁸         [PASS] J3  balance angle s*         1.21–1.38 > 1
[PASS] T4  mirror equivariance (O(3))  ≤ 8.2·10⁻¹⁶    [PASS] J4  verdict at θ_b           separation ×51–2080
[PASS] T5  response calculus           all 7 tensors  [PASS] T-D0 determinism             0.0e+00 (bitwise)
[PASS] T-D1 linear response on DNS     4·10⁻⁵         [PASS] T-D2 b-shift of N_G          1.08–1.13 (O(1))
[PASS] T-D3 κ_S shield on turbulence   ≤ 7·10⁻⁵       [PASS] T-D4 curve position          C_s^B = 0.0334–0.0347
[PASS] G1   bitwise №4 reproduction (№5) 0.0e+00*      [PASS] G2–G4 filter axis (№5)       fwd 100%, plateau, C_s^B band
[PASS] T-6A numerator response at 2Δ   6.9·10⁻⁹       [PASS] T-6B dynamic insertion (№6)  1.1·10⁻⁷
[PASS] T-6C even channel ≤ odd (№6)    ≤ 0.003        [PASS] G1–G5 ensemble (№7)          16/16 × {linear, forward, band}
[PASS] S1–S4 between-run ensemble (№8)  bitwise, 96/96  [PASS] V1–V3 viscosity ladder (№9)  monotone, machine-precision rung
[PASS] E1–E6 error budget (№10)         t(3) intervals [PASS] K1–K6 b-response axis (№11)  100 % forward, O(1) on the resolved widths
[PASS] X1/X3 interval closure at k = 10 (№12)  0.0e+00; t = 3.96  [FILED] X2 draw-dependent sign (№12)  S5: forward 0/24 — the finding, on record
[PASS] X4/X5 seed & LOO stability (№12)  1.0 %; 0.35–1.77  [PASS] claims: every README number      90 re-derived  [PASS] engine self-tests            18/18
```

\* **G1 is environment-bound.** The pinned protocol reproduces the №4
ensemble bit-for-bit in the environment that produced it; re-run here,
the same gate deviates by 8.5·10⁻¹⁴ (machine precision) and is therefore
recorded as a **first-design failure** in №11's `first_design_record`,
not as a broken protocol. The evidence is kept as
`data/p5e_filter_scaling_rerun_2026-12-11.json`.

**The negative result that matters most.** No. 10 shows that at 48³ with
four forcing streams the *magnitude* of the coherent base is not
inferentially determined: the two-stage 95 % interval of `N_G(0)` is
**[−1.80·10⁻⁴, +5.48·10⁻⁴]** (it includes zero), while the *sign* is
resolved (96/96 snapshots, 100 % of 4000 bootstrap replicates, all four
leave-one-stream-out subsets positive). Every coherence-side number of
this module must therefore be quoted as a sign statement plus an interval,
never as a bare value.

## Gallery

| | |
|---|---|
| ![selection rules](assets/fig1_selection_rules.svg) | ![universality curve](assets/fig2_universality_curve.svg) |
| *The odd–even selection rules: Route B injected linearly, Route A shielded (No.2)* | *The two-route universality curve with the balance angle outside the window (No.3)* |
| ![separation theorem](assets/fig3_separation_theorem.svg) | ![DNS ensemble](assets/fig4_dns_ensemble.svg) |
| *The separation theorem on synthetic fields and on the real cascade (No.3 + No.4)* | *The DNS ensemble: forward base numerator, O(1) b-shift (No.4)* |
| ![linear collapse](assets/fig5_dns_linear_collapse.svg) | ![curve position](assets/fig6_curve_position_dns.svg) |
| *The linear-response collapse on four DNS snapshots to 4·10⁻⁵ (No.4)* | *The curve position at Δ = 4dx: Route B measured vs Route A prior (No.4)* |
| ![filter scaling](assets/fig7_filter_scaling.svg) | ![dynamic b-procedure](assets/fig8_dynamic_b_procedure.svg) |
| *The filter-width axis: Route B grows with Δ, the gap closes monotonically (No.5)* | *The dynamic constant: backscatter on 21/24, the insertion theorem to 1.1·10⁻⁷ (No.6)* |
| ![ensemble robustness](assets/fig9_ensemble_robustness.svg) | ![multistream](assets/fig10_multistream.svg) |
| *The ensemble form: 16/16 in band, one universal c₃ across 16 realizations (No.7)* | *The between-run ensemble: 96/96 forward across four streams (No.8)* |
| ![error budget](assets/fig12_error_budget.svg) | ![b-response axis](assets/fig13_b_response_axis.svg) |
| *The statistical error budget: the honest interval is ~5× wider than the naive one, and the magnitude of the coherent base is **not** resolved (No.10)* | *The b-response along the filter-width axis: the channel is O(1) at every resolved width, and decays with Δ (No.11)* |

(Russian-label sets in `assets/ru/`.)

## Provenance & honesty

* **Pinned, not tuned.** Every study runs on fixed seeds (20261210 for the
  synthetic track, 424242 for the DNS) and fixed grids; the protocols lock
  the code by SHA-256. `make_figures.py` reads only the pinned JSONs and
  re-asserts `b = 1/(4π+2√3)` against all of them at startup.
* **The reproducibility finding (T-D0).** The shipped `p4_run.log` of the
  master track is *not* reproducible from the committed `p4_dns_les.py`
  (its output path names a build-tree copy whose code differs). The mismatch
  is documented in the protocol (`T-D0_log_mismatch`), not hidden; the
  committed No.4 protocol itself is bitwise deterministic
  (replay-vs-replay = 0.0e+00) and is the canonical trajectory for this
  research.
* **The resolution limit is a statement, not a failure.** At 48³ the fitted
  band 4–9 sits at k·η = 0.21–0.47 with slope −3.35 — there is no inertial
  range, so the 5/3-based Route A is ill-posed on this run. Route B's side
  of the curve position is measured and stands; the fix is the P5b 96³
  resolution with this experiment unchanged.
* **Known caveats are documented where they belong**: the even s²-channel of
  the Germano numerator is reproduced only at the 25–65 % level on the fixed
  synthetic protocol fields (realization-level quantity; no theorem relies on
  it) — and now *quantified as an ensemble distribution* by No. 7 (median
  0.66, spread [0.10, 2.59], subdominance median 0.033); the DNS κ_S(Δ = 4dx)
  near-Gaussian value is consistent with No.1 §4 (the intermittency lives
  below this filter's cutoff on this grid) — and No. 5 measured the whole
  plateau.
* **The dynamic constant is reported unclamped** (No. 6): the raw
  Germano-Lilly coefficient is negative on 21/24 snapshots at this
  resolution — backscatter detection, the repo's convention — and the
  b-shift is measured against that honest base, not a clamped one.
* **Gate corrections are on the record** (docs/AUDIT_2026-12-11.md): two v2
  gate sets were corrected after first-design failures to the documented
  conventions of No. 2/3/4 (№6's precision floor, №7's fraction band and
  even-channel convention); the failed first runs and the reasons are part
  of the audit trail — nothing was tuned to pass.
* **The documentation cannot drift from the data.** Every headline number
  printed in this README is registered in `docs/CLAIMS.json` with the
  protocol it comes from, the JSON pointer inside that protocol, the value
  *as printed* and the tolerance; `bb claims` recomputes all of them and
  reports the deviation (currently 50/50 verified). The gate was designed
  for exactly the failure mode this module is exposed to.
* **The module documentation lives in `docs/`**: the full audit with
  every check and finding (AUDIT_2026-12-11.md), the claims registry
  (CLAIMS.json), the number-reading guide (NUMBERS_GUIDE.md), the
  vocabulary (GLOSSARY.md) and the open axes (ROADMAP.md).
* **The engine is tested against the protocols, not against itself.** The
  self-tests recompute the master relation, the Gaussian benchmark, the
  two-stage interval and the ANOVA decomposition from the pinned JSON and
  compare them with the values the studies recorded; the registry check
  fails if any protocol drifts from its schema or any gate turns false.

## Repository placement

This folder is the **b-bridge sibling of
[`research_predictability`](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_predictability)**:
drop it into `research_col_smar/` and it lands as a self-contained theory
module on `main`.

The *canonical research track* of these studies lives at
`research_col_smar/code/python/` on the branch chain
`research/no2-b-response` → `research/no3-joint-universality` →
`research/no4-dns-functional`; the code files in `code/` are byte-identical
copies of the branch files, and `push_packages/` preserves the original
per-study push machinery (script, PR template, manifest). To land the
folder: copy it into `research_col_smar/`, verify the checksums with
`sha256sum -c MANIFEST.sha256` from inside it, and commit.

## Citation

See the root repository `CITATION.cff`. For this module, cite the twelve
theory documents in [`theory/`](theory/): the κ_S closure audit, the B_θ
response theory, the joint universality theorem, the DNS measurement of
the unified functional, the filter-width scaling, the dynamic-procedure
insertion theorem and the ensemble robustness study (b-bridge Research
No. 1–12), 2026.

---

*Built in the KASKAD-LAB style: one geometric constant, two routes, eight
studies, zero tuning.*
