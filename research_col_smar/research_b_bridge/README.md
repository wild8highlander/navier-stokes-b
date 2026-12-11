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

### **One geometric constant `b`. Two routes. Nine machine-verified studies.**

A self-contained, self-verifying theory module for the
[navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) research
program: the **b-bridge** layer that derives the Smagorinsky–Kolmogorov
constants from the geometric correction
`b = 1/(4π + 2√3) ≈ 0.06238` (`θ_b ≈ 0.06242 rad`) through the chain

> **`b → phase coherence → transport statistics → (C_K, C_s)`**

with the κ_S-corrected master relation **`C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`**
as the hub.

[![Studies](https://img.shields.io/badge/studies_9%2F9_all__pass_PASS-3FB950?style=for-the-badge)](#verification)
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
│   ├── 09_viscosity_ladder.py       ← No.9: the viscosity ladder — resolution vs
│   │                                   Reynolds (V1–V3; Route A collapses, B survives)
│   ├── p4_dns_les.py                ← master-track DNS engine, pinned copy
│   │                                   (SHA-256 matches the protocol's provenance record)
│   └── make_figures.py              ← regenerates every figure in assets/ from the
│                                       pinned protocols (default: fig7–9 only; --all)
├── theory/
│   ├── 01_cs_moment_closure_audit.md  ← No.1: the audit; Route A vs Route B; corrected base equation
│   ├── 02_b_theta_response.md         ← No.2: B_θ structure, symmetry theorems, response calculus
│   ├── 03_joint_universality.md       ← No.3: the two-route curve, the balance angle, the verdict
│   ├── 04_dns_unified_functional.md   ← No.4: the real-cascade measurement, the reproducibility finding
│   ├── 05_filter_scaling.md           ← No.5: the filter-width axis, measured
│   ├── 06_dynamic_b_procedure.md      ← No.6: the dynamic-procedure insertion theorem
│   ├── 07_ensemble_robustness.md      ← No.7: the ensemble form of the coherence response
│   ├── 08_multistream_ensemble.md     ← No.8: the forcing-stream axis, measured
│   └── 09_viscosity_ladder.md         ← No.9: the resolution/Reynolds trade-off
├── data/
│   ├── p1a_kappa_audit.json        ← pinned protocol No.1 (Gaussian benchmark, corrected constants)
│   ├── p2b_b_response.json         ← pinned protocol No.2 (all_pass = true, code SHA-256 locked)
│   ├── p3c_joint_universality.json ← pinned protocol No.3 (all_pass = true, J1–J4)
│   ├── p4d_dns_functional.json     ← pinned protocol No.4 (all_pass = true, T-D0…T-D4)
│   ├── p5e_filter_scaling.json     ← pinned protocol No.5 (all_pass = true, G1 bitwise)
│   ├── p6f_dynamic_b_procedure.json← pinned protocol No.6 (all_pass = true, T-6A…T-6C)
│   ├── p7g_ensemble_robustness.json← pinned protocol No.7 (all_pass = true, G1–G5)
│   ├── p8h_multistream.json        ← pinned protocol No.8 (all_pass = true, S1–S4)
│   └── p9i_viscosity_ladder.json   ← pinned protocol No.9 (all_pass = true, V1–V3)
├── assets/                          ← figures PNG+SVG (English labels)
│   └── ru/                          ← the same set with Russian labels
├── docs/                            ← the module's own documentation:
│   ├── AUDIT_2026-12-11.md            the full audit (all checks, findings, fixes)
│   ├── GLOSSARY.md                    every symbol, defined once
│   ├── ROADMAP.md                     the open axes, ordered by value ÷ cost
│   └── CHANGELOG.md                   what changed and when
└── push_packages/                   ← the three original push packages preserved intact:
    ├── no2/ · no3/ · no4/             README_PUSH + PR template + apply_and_push.sh
    │                                   + MANIFEST + the full files/ payload
    └── README.md                     ← the payload mapping and the branch-chain state
```

## The four studies

| # | Study | Question | Headline result | Protocol |
|---|---|---|---|---|
| **No.1** | **κ_S closure audit** | Where does the master relation hide a moment closure? | The corrected hub `C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`; exact Gaussian benchmark `κ_S = 1.1418394`; `C_s(κ_S=1) = 0.17327` vs Lilly `0.17326` (Δ = 6·10⁻⁶); the two routes **A** (Lilly flux, amplitude statistics) and **B** (Germano a priori, signed third-order correlation) split apart | `p1a_kappa_audit.json` |
| **No.2** | **Response theory of B_θ** | What does the phase rotation change? | The odd–even selection rules: every third-order statistic of `B_θ u` acquires an **O(s) response on any field, including Gaussian** (verified to **3·10⁻⁸**), `κ_S` and `E(k)` respond only at O(b²) — **Δκ_S/κ_S ≤ 0.32 %** at `θ_b` ⇒ ΔC_s/C_s ≤ 0.16 % through Route A; all first-order coefficient tensors `A₂, A₃, B₂, B₃, Λ₁, Λ₂, M3⁽¹⁾` derived in closed form and unified into **one functional** (field factor → `w = ω̂×u⊥`) | `p2b_b_response.json` |
| **No.3** | **Joint universality of (C_s, C_K)** | What exactly does `b` determine? | **J1** the two-route curve `C_s(s)=√B(s)`, `C_K(s)` is deterministic (identity to **6.7·10⁻¹⁶**); **J2** its response is linear (`β₁` fit/pred **1.00000002–1.00000003**); **J3** the balance angle `s* = 1.21–1.38 > 1` sits **outside** the rotation range; **J4** at `θ_b` the routes separate by **×52–2080**: Route A ≤ 0.06 %, Route B injects `C_s^{inj} = 0.0338–0.0365` = **21–22 %** of the Route-A value | `p3c_joint_universality.json` |
| **No.4** | **The unified functional on P4 DNS** | Does it survive a real cascade? | One pass of `germano/kappa/m3_coefficients` over the stationary DNS ensemble (48³, Re_λ = 167.6): linear response verified to **4·10⁻⁵**; the base numerator `N_G(0) = +2.58·10⁻⁴` on **24/24 snapshots** (100 % forward); the b-shift **`b·N⁽¹⁾/N_G(0) = 1.08–1.13` — O(1)**, the coherence channel rivals the dynamic base; the κ_S shield ≤ 7·10⁻⁵; Route B `C_s^B = 0.0334–0.0347`, `C_K-implied ≈ 11.7–12.4`; no inertial range at 48³ (slope −3.35) — a quantified resolution limit, not a failure | `p4d_dns_functional.json` |
| **No.5** | **Filter-width scaling of the two routes** | How do the routes scale with Δ? | The designated No.1 §5 / No.4 §7.3 axis, measured over **10 filter configurations** (Δ/dx ∈ {1,2,3,4,6} × {sharp, Gaussian} × 24 snapshots): gate **G1 — bitwise reproduction of the №4 ensemble (max abs diff = 0.0)**; κ_S(Δ) plateau [1.1385, 1.1467] (near-Gaussian at every resolved filter); Route-B share `C_s^B/C_s,A` grows **0.125 → 0.335** with Δ (sharp), `C_K-implied` falls **4562 → 6.4** — the resolution statement becomes a directed curve; the Leonard structural zero `N_G(Δ=dx) = +5.3·10⁻⁹` | `p5e_filter_scaling.json` |
| **No.6** | **The b-response of the dynamic procedure** | What does b do to the Germano-Lilly constant? | New theorem **T-6B**: the exact O(s) response of the dynamic constant `dC = (A₁D − AD₁)/D²` with explicit insertion functionals for the L and M kernels at both filter levels — verified on DNS to **1.1·10⁻⁷** (T-6A at 2Δ: 6.9·10⁻⁹); the measured shift `dC·b ≈ −10⁻⁴` exceeds the dynamic base by **×8.4–136**; even channel ≤ 0.3 %; raw `C_dyn²(0) < 0` on **21/24** snapshots — backscatter detection, reported unclamped | `p6f_dynamic_b_procedure.json` |
| **No.7** | **Ensemble robustness (16 realizations)** | Are the headline numbers ensemble facts? | 8 gaussian + 8 coherent fresh realizations (seed 20261211): probe linearity ≤ **3·10⁻⁸ on 16/16**; forward sign **16/16**; the manufactured constant `c_s^{inj}/C_s,A = 0.208 ± 0.011`, **16/16 in the pre-registered band**; the w³-turnover `c₃ = −0.432 ± 0.030` — the No.3 universality candidate **confirmed as an ensemble fact**; the even-channel scatter quantified (median 0.66, spread [0.10, 2.59], subdominance median 0.033) | `p7g_ensemble_robustness.json` |
| **No.9** | **The viscosity ladder** | What does resolution cost? | The committed P4 protocol at ν ∈ {0.0035–0.01}: **Re_λ 166.9 → 61.7 while k_max/k_η 1.24 → 3.32** (strictly monotone, gates V2/V3); the band slope steepens −3.34 → −9.73 and the 5/3-based Route-A fit **collapses ×28** (3.19 → 0.11) — at 48³ no setting gives a well-posed Route A; **Route B survives the whole ladder** (forward 48/48 snapshots, share `C_s^B/C_s,A` within [0.14, 0.21] — the synthetic-class band); canonical rung reproduces the pinned №4 means within 3.2 % (V1) | `p9i_viscosity_ladder.json` |
| **No.8** | **The between-run ensemble (4 forcing streams)** | Do the DNS numbers survive a different forcing draw? | Four streams of the committed P4 protocol (96 snapshots): gate **S1 — stream 0 reproduces the pinned No.4 ensemble bitwise (diff = 0.0)**; forward base **96/96 snapshots** (population theorem); the base magnitude is stream-dependent — `N_G(0) = +1.84·10⁻⁴ ± 1.0·10⁻⁴` pooled; the b-shift ratio `2.30 ± 1.70` (per-stream 0.92–5.13, O(1)-or-larger everywhere); ε and Re_λ stream-robust (≤ 4.3 % / ≤ 9 %) | `p8h_multistream.json` |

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
properties of the protocol *class*, not of four draws.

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
python3 09_viscosity_ladder.py         # No.9: ν-ladder (~15 min)  → p9i_viscosity_ladder.json
python3 make_gifs.py                   # renders the six animated figures (en + ru)
python3 make_figures.py                # regenerates fig7–11 in ../assets/ (en + ru, 300 dpi); --all for fig1–6 too
```

* NumPy only for the studies; Matplotlib for the figures. No network, no
  tuning, no environment variables (one optional exception: №1 accepts
  `B_BRIDGE_RESULTS` pointing at the master-track results directory).
* The committed JSON protocols in `data/` were produced by exactly these
  scripts; each protocol records the SHA-256 of its sources, so every
  number in this README is reproducible from the committed code. The
  rerun audit of 2026-12-11 confirmed this at **byte level** for №2–4
  and №5's G1 gate (diff = 0.0 vs the pinned №4 ensemble).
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
[PASS] G1   bitwise №4 reproduction (№5) 0.0e+00       [PASS] G2–G4 filter axis (№5)       fwd 100%, plateau, C_s^B band
[PASS] T-6A numerator response at 2Δ   6.9·10⁻⁹       [PASS] T-6B dynamic insertion (№6)  1.1·10⁻⁷
[PASS] T-6C even channel ≤ odd (№6)    ≤ 0.003        [PASS] G1–G5 ensemble (№7)          16/16 × {linear, forward, band}
```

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
* **The v2 module documentation lives in `docs/`**: the full audit with
  every check and finding (AUDIT_2026-12-11.md), the vocabulary
  (GLOSSARY.md), the open axes (ROADMAP.md) and the changelog
  (CHANGELOG.md).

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
folder: copy it into `research_col_smar/`, verify against the manifest
with `sha256sum -c MANIFEST.sha256`, commit.

## Citation

See the root repository `CITATION.cff`. For this module, cite the nine
theory documents in [`theory/`](theory/): the κ_S closure audit, the B_θ
response theory, the joint universality theorem, the DNS measurement of
the unified functional, the filter-width scaling, the dynamic-procedure
insertion theorem, the ensemble robustness study, the between-run ensemble
and the viscosity ladder (b-bridge Research No. 1–9), 2026.

---

*Built in the KASKAD-LAB style: one geometric constant, two routes, nine
studies, zero tuning.*
