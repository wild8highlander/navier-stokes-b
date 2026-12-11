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

### **One geometric constant `b`. Two routes. Eight machine-verified studies.**

A self-contained, self-verifying theory module for the
[navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) research
program: the **b-bridge** layer that derives the Smagorinsky–Kolmogorov
constants from the geometric correction
`b = 1/(4π + 2√3) ≈ 0.06238` (`θ_b ≈ 0.06242 rad`) through the chain

> **`b → phase coherence → transport statistics → (C_K, C_s)`**

with the κ_S-corrected master relation **`C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`**
as the hub.

[![Studies](https://img.shields.io/badge/studies_4%2F4_all__pass_PASS-3FB950?style=for-the-badge)](#verification)
[![Python](https://img.shields.io/badge/Python-3.9%2B%20numpy--only-3776AB?style=flat-square&logo=python&logoColor=white)](#quick-start)
[![Protocols](https://img.shields.io/badge/protocols_SHA--256_pinned-013243?style=flat-square)](#provenance--honesty)

</div>

---

## What is inside

```
research_b_bridge/
├── README.md                        ← you are here
├── README_RU.md                     ← the same in Russian
├── PUSH_INSTRUCTIONS.md             ← how to land this folder (+ the branch-chain alternative)
├── MANIFEST.sha256                  ← SHA-256 of every protocol, code, theory and
│                                        doc file (fig7–10 renders are regenerated
│                                        deterministically by make_figures.py)
├── audit/
│   └── 2026-12-11_external_verification.md  ← the independent replay audit
│                                        (No.1–4 byte-reproduced on a foreign machine;
│                                         findings F1–F4, all fixed by this expansion)
├── code/
│   ├── 01_audit_kappa.py            ← No.1: the executable κ_S moment-closure audit
│   ├── sk_core_kappa.py             ← No.1: additive κ_S-explicit master-relation patch
│   ├── 02_b_response_experiment.py  ← No.2: THE module — response calculus of B_θ
│   │                                   (grid 48³, seed 20261210, four protocol fields)
│   ├── 03_joint_universality.py     ← No.3: theorems J1–J4 (imports 02, same fields)
│   ├── 04_dns_unified_functional.py ← No.4: the unified functional on P4 DNS
│   │                                   (seed 424242, ~5–7 min, bitwise deterministic)
│   ├── 05_kappa_filter_scaling.py   ← No.5: κ_S(Δ) on the filter axis (sharp + Gaussian,
│   │                                   Δ = 1…12 dx; cross-gated against the pinned No.4)
│   ├── 06_germano_filter_axis.py    ← No.6: N_G(0, Δ) and the b-shift across the axis
│   ├── 07_c3_turnover_universality.py ← No.7: c₃ across a 3× spectrum family (12 fields)
│   ├── 08_dynamic_b_correction.py   ← No.8: the dynamic-procedure b-correction on the
│   │                                   full 24-snapshot ensemble (the deliverable)
│   ├── p4_dns_les.py                ← master-track DNS engine, pinned copy
│   │                                   (SHA-256 matches the protocol's provenance record)
│   ├── sk_core.py                   ← the master-track core module (pinned copy;
│   │                                   needed by p4_dns_les — audit fix F2)
│   ├── run_track.py                 ← the self-verification harness (--verify / --full)
│   └── make_figures.py              ← regenerates every figure in assets/ from the pinned protocols
├── theory/
│   ├── 00_program_overview.md         ← the program overview and reader's guide (start here)
│   ├── 01_cs_moment_closure_audit.md  ← No.1: the audit; Route A vs Route B; corrected base equation
│   ├── 02_b_theta_response.md         ← No.2: B_θ structure, symmetry theorems, response calculus
│   ├── 03_joint_universality.md       ← No.3: the two-route curve, the balance angle, the verdict
│   ├── 04_dns_unified_functional.md   ← No.4: the real-cascade measurement, the reproducibility finding
│   ├── 05_kappa_filter_scaling.md     ← No.5: κ_S(Δ) is flat — the intermittency is sub-grid
│   ├── 06_germano_filter_axis.md      ← No.6: the coherence base across the axis; ρ(Δ) crossover
│   ├── 07_c3_turnover_universality.md ← No.7: the w³-turnover is sign-universal (12/12 fields)
│   └── 08_dynamic_b_correction.md     ← No.8: ΔC_s² = +1.10×base on 24/24; ρ↔Re_λ structure
├── data/
│   ├── p1a_kappa_audit.json        ← pinned protocol No.1 (Gaussian benchmark, corrected constants)
│   ├── p2b_b_response.json         ← pinned protocol No.2 (all_pass = true, code SHA-256 locked)
│   ├── p3c_joint_universality.json ← pinned protocol No.3 (all_pass = true, J1–J4)
│   ├── p4d_dns_functional.json     ← pinned protocol No.4 (all_pass = true, T-D0…T-D4)
│   ├── p5e_kappa_filter_scaling.json ← pinned protocol No.5 (all_pass = true, G1–G5)
│   ├── p6f_germano_filter_axis.json  ← pinned protocol No.6 (all_pass = true, G1–G5)
│   ├── p7g_c3_turnover_universality.json ← pinned protocol No.7 (all_pass = true, G1–G3)
│   └── p8h_dynamic_b_correction.json     ← pinned protocol No.8 (all_pass = true, G1–G5)
├── assets/                          ← figures PNG+SVG (English labels)
│   └── ru/                          ← the same set with Russian labels
└── push_packages/                   ← the three original push packages preserved intact:
    ├── no2/ · no3/ · no4/             README_PUSH + PR template + apply_and_push.sh
    │                                   + MANIFEST + the full files/ payload
    └── README.md                     ← the payload mapping and the branch-chain state
```

## The eight studies

| # | Study | Question | Headline result | Protocol |
|---|---|---|---|---|
| **No.1** | **κ_S closure audit** | Where does the master relation hide a moment closure? | The corrected hub `C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`; exact Gaussian benchmark `κ_S = 1.1418394`; `C_s(κ_S=1) = 0.17327` vs Lilly `0.17326` (Δ = 6·10⁻⁶); the two routes **A** (Lilly flux, amplitude statistics) and **B** (Germano a priori, signed third-order correlation) split apart | `p1a_kappa_audit.json` |
| **No.2** | **Response theory of B_θ** | What does the phase rotation change? | The odd–even selection rules: every third-order statistic of `B_θ u` acquires an **O(s) response on any field, including Gaussian** (verified to **3·10⁻⁸**), `κ_S` and `E(k)` respond only at O(b²) — **Δκ_S/κ_S ≤ 0.32 %** at `θ_b` ⇒ ΔC_s/C_s ≤ 0.16 % through Route A; all first-order coefficient tensors `A₂, A₃, B₂, B₃, Λ₁, Λ₂, M3⁽¹⁾` derived in closed form and unified into **one functional** (field factor → `w = ω̂×u⊥`) | `p2b_b_response.json` |
| **No.3** | **Joint universality of (C_s, C_K)** | What exactly does `b` determine? | **J1** the two-route curve `C_s(s)=√B(s)`, `C_K(s)` is deterministic (identity to **6.7·10⁻¹⁶**); **J2** its response is linear (`β₁` fit/pred **1.00000002–1.00000003**); **J3** the balance angle `s* = 1.21–1.38 > 1` sits **outside** the rotation range; **J4** at `θ_b` the routes separate by **×52–2080**: Route A ≤ 0.06 %, Route B injects `C_s^{inj} = 0.0338–0.0365` = **21–22 %** of the Route-A value | `p3c_joint_universality.json` |
| **No.4** | **The unified functional on P4 DNS** | Does it survive a real cascade? | One pass of `germano/kappa/m3_coefficients` over the stationary DNS ensemble (48³, Re_λ = 167.6): linear response verified to **4·10⁻⁵**; the base numerator `N_G(0) = +2.58·10⁻⁴` on **24/24 snapshots** (100 % forward); the b-shift **`b·N⁽¹⁾/N_G(0) = 1.08–1.13` — O(1)**, the coherence channel rivals the dynamic base; the κ_S shield ≤ 7·10⁻⁵; Route B `C_s^B = 0.0334–0.0347`, `C_K-implied ≈ 11.7–12.4`; no inertial range at 48³ (slope −3.35) — a quantified resolution limit, not a failure | `p4d_dns_functional.json` |
| **No.5** | **κ_S(Δ): the filter axis** | Is the corrected Route A filter-dependent? | The scaling function is **flat**: κ_S(Δ) = 1.132–1.152 over Δ = 1…12 dx, sharp **and** Gaussian families (power law γ ≈ 0, residuals ≤ 9.3·10⁻³); Route A = **0.1614–0.1629** across the whole axis — the Lilly-lowering intermittency is **sub-grid** at Re_λ ≈ 168; cross-gated: κ_S(4dx) = the pinned No.4 value exactly, trajectory bitwise | `p5e_kappa_filter_scaling.json` |
| **No.6** | **N_G(0, Δ): the coherence base axis** | Where does the base live — and where does the O(1) b-shift live? | The base is forward on **24/24 at every filter**; N_G(0, Δ) = 5.2·10⁻⁵ → 3.0·10⁻⁴ (peak at Δ = 6 dx) → 7.2·10⁻⁵; `C_s^B(Δ) = 0.020 → 0.054 → 0.033`; the b-shift ratio **ρ(Δ) = 1.93 → 1.10 → 0.33 → 0.57 — O(1) at fine filters, crossover at the standard test-filter ratio**; Gaussian filter halves N_G (κ_S unchanged) | `p6f_germano_filter_axis.json` |
| **No.7** | **c₃ universality** | Is the w³-turnover a protocol artifact? | **No.** Across a 3× spectrum family (k_η = 8/12/16) × both field classes × 2 realizations: **c₃ < 0 on 12/12 fields** (range −0.34…−0.47, pinned No.2 values inside the band); mild |c₃| decrease with k_η; the linear channel machine-exact on every field (≤ 4.4·10⁻⁸); T1E ≤ 6.7·10⁻¹⁶ everywhere | `p7g_c3_turnover_universality.json` |
| **No.8** | **The dynamic-procedure deliverable** | What does the b-correction give LES? | On the full ensemble: **ρ = 1.1025 [1.076–1.134] on 24/24, ρ > 1 everywhere**; `C_s^B: 0.0341 → 0.0494` (linear) vs 0.0493 (direct, 0.2 %); odd part ≤ 0.83 % of `b·N⁽¹⁾`; new structure: **corr(ρ, Re_λ) = −0.93/−0.96** (Pearson/Spearman) — the channel is relatively stronger in smoother states; the No.4 subset reproduced exactly | `p8h_dynamic_b_correction.json` |

**The arc of the program.** No.1 finds that the constants live on two
independent routes and only one of them carries phase information.
No.2 proves the rotation `B_θ` talks to *exactly that* route, at O(b).
No.3 quantifies precisely what `b` determines on the two-route universality
curve — the sign, the linearity `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` (the
dynamic-procedure correction) and ~21 % of the synthetic-field deficit —
and falsifies the naive claim "*`b` alone derives `C_s = 0.173`*".
No.4 measures the missing piece on a real cascade: the coherent base
`N_G(0)` of turbulence at a coarse test filter, which the b-shift rivals at
O(1). The 2026-12-11 expansion turns the two single-point measurements
into axes: No.5 shows Route A is filter-flat (the intermittency is
sub-grid), No.6 shows the O(1) b-shift is fine-filter localized with a
crossover at the standard test-filter ratio, No.7 proves the w³-turnover
is sign-universal across a 3× spectrum family, and No.8 delivers the
dynamic-procedure correction on the full ensemble (`ΔC_s² = +1.10 × base`
on 24/24 snapshots, with a measured ρ↔Re_λ partition structure).

## The two routes (where the geometry enters)

| | **Route A** — Lilly flux | **Route B** — Germano a priori |
|---|---|---|
| estimator | `C_s²` from ⟨\|S̄\|³⟩ (amplitude statistics, `κ_S`) | `C_s²` from `−⟨L_ij S̄_ij⟩` (signed third-order correlation) |
| vanishes on random-phase fields | no | **yes, identically** |
| response to `B_θ` | only **O(b²)** (even) | **O(b)** (odd) — injected on any field |
| at `θ_b` (synthetic protocol) | ≤ 0.06 % | **21–22 %** (separation ×52–2080) |
| at `θ_b` (real cascade, Δ = 4dx) | ≤ 7·10⁻⁵ | **O(1)**: `b·N⁽¹⁾/N_G(0) = 1.08–1.13` |
| b-sensitivity | *shielded* | *the coherence channel* |
| along the filter axis (No.5/6) | **flat**: Route A = 0.161–0.163 at every Δ | **fine-filter localized**: ρ(Δ) = 1.93 → 1.10 → 0.33 |

## Quick start

```bash
cd research_b_bridge/code

python3 01_audit_kappa.py              # No.1: κ_S audit          → p1a_kappa_audit.json
python3 02_b_response_experiment.py    # No.2: response calculus  → p2b_b_response.json
python3 03_joint_universality.py       # No.3: J1–J4 (~2–3 min)   → p3c_joint_universality.json
python3 04_dns_unified_functional.py   # No.4: DNS (~5–7 min)     → p4d_dns_functional.json
python3 05_kappa_filter_scaling.py     # No.5: κ_S(Δ) (~5–6 min)  → p5e_kappa_filter_scaling.json
python3 06_germano_filter_axis.py      # No.6: N_G(Δ) (~6 min)    → p6f_germano_filter_axis.json
python3 07_c3_turnover_universality.py # No.7: c₃ (~40 s)         → p7g_c3_turnover_universality.json
python3 08_dynamic_b_correction.py     # No.8: ΔC_s² (~5 min)     → p8h_dynamic_b_correction.json
python3 make_figures.py                # regenerates every figure in ../assets/ (en + ru)
```

or the whole track with self-verification:

```bash
python3 run_track.py --verify   # seconds: manifest + code↔protocol hash lattice (the landing gate)
python3 run_track.py --full     # ~25 min: re-runs all 8 studies, byte-compares every protocol
```

* NumPy only for the studies; Matplotlib for the figures. No network, no
  tuning, no environment variables.
* The committed JSON protocols in `data/` were produced by exactly these
  scripts; each protocol records the SHA-256 of its sources, so every
  number in this README is reproducible from the committed code.
* The protocols of No.1–4 were independently re-executed on a foreign
  machine and reproduced **byte-for-byte** — see
  [`audit/2026-12-11_external_verification.md`](audit/2026-12-11_external_verification.md).
  The protocols of No.5–8 cross-gate themselves against the pinned No.4
  trajectory and values (bitwise E-track, exact κ_S(4dx) and N_G(4dx)).

## Verification

Every study carries its gates in the master-laboratory style: an independent
formula, a threshold, a source; a gate that cannot be computed fails honestly.

```text
[PASS] T1  master expansion identity   ≤ 3.6·10⁻¹⁶    [PASS] J1  two-route determinism    6.7·10⁻¹⁶
[PASS] T2  div B_θ[u] = −sinθ·ω (L2)   ≤ 1.4·10⁻¹⁵    [PASS] J2  curve response β₁        1.00000002–1.00000003
[PASS] T3  odd–even selection rules    3·10⁻⁸         [PASS] J3  balance angle s*         1.21–1.38 > 1
[PASS] T4  mirror equivariance (O(3))  ≤ 8.2·10⁻¹⁶    [PASS] J4  verdict at θ_b           separation ×52–2080
[PASS] T5  response calculus           all 7 tensors  [PASS] T-D0 determinism             0.0e+00 (bitwise)
[PASS] T-D1 linear response on DNS     4·10⁻⁵         [PASS] T-D2 b-shift of N_G          1.08–1.13 (O(1))
[PASS] T-D3 κ_S shield on turbulence   ≤ 7·10⁻⁵       [PASS] T-D4 curve position          C_s^B = 0.0334–0.0347
[PASS] G1  Lyapunov κ_S(Δ) ≥ 1 (No.5)  all 336 points [PASS] G2  cross-protocol No.4      exact (1e-9 gate)
[PASS] G3  odd part across 20 pairs    ≤ 5.2 %        [PASS] G4  forward shift 20/20      N_G(+b) > N_G(0)
[PASS] G5  family consistency (No.5)   ≤ 0.011        [PASS] G6  c₃ sign-universal        12/12 fields (No.7)
[PASS] G7  ρ > 1 on the ensemble       24/24 (No.8)   [PASS] G8  probe linearity          ≤ 4.4·10⁻⁸ (12/12)
```

(The gate labels above follow the protocol JSONs: No.5/6 carry G1–G5
blocks, No.7 G1–G3, No.8 G1–G5 — the two rows compress them into the
cross-study picture. `all_pass = true` on all eight protocols.)

## Gallery

| | |
|---|---|
| ![selection rules](assets/fig1_selection_rules.svg) | ![universality curve](assets/fig2_universality_curve.svg) |
| *The odd–even selection rules: Route B injected linearly, Route A shielded (No.2)* | *The two-route universality curve with the balance angle outside the window (No.3)* |
| ![separation theorem](assets/fig3_separation_theorem.svg) | ![DNS ensemble](assets/fig4_dns_ensemble.svg) |
| *The separation theorem on synthetic fields and on the real cascade (No.3 + No.4)* | *The DNS ensemble: forward base numerator, O(1) b-shift (No.4)* |
| ![linear collapse](assets/fig5_dns_linear_collapse.svg) | ![curve position](assets/fig6_curve_position_dns.svg) |
| *The linear-response collapse on four DNS snapshots to 4·10⁻⁵ (No.4)* | *The curve position at Δ = 4dx: Route B measured vs Route A prior (No.4)* |
| ![kappa scaling](assets/fig7_kappa_scaling.svg) | ![germano axis](assets/fig8_germano_axis.svg) |
| *κ_S(Δ) is flat across the filter axis — the intermittency is sub-grid (No.5)* | *The coherence base and the b-shift ratio across the axis: the crossover at the standard ratio (No.6)* |
| ![c3 universality](assets/fig9_c3_universality.svg) | ![dynamic correction](assets/fig10_dynamic_correction.svg) |
| *The w³-turnover is sign-universal: c₃ < 0 on 12/12 fields across a 3× spectrum family (No.7)* | *The dynamic-procedure correction: ρ = 1.10 on 24/24, and the ρ↔Re_λ partition (No.8)* |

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
  it); the DNS κ_S(Δ = 4dx) near-Gaussian value is consistent with No.1 §4
  (the intermittency lives below this filter's cutoff on this grid — now
  measured explicitly along the whole filter axis, No.5).
* **The expansion is honest about its own scaling.** The 2026-12-11
  expansion adds four executable studies (No.5–8), the program overview,
  the independent audit and the F1–F4 fixes; it roughly doubles the
  research layer (theory + code + data) of the folder. It does not pad:
  every new number is produced by a committed deterministic script and
  pinned in a committed protocol with `all_pass = true`.
* **The external audit is part of the module.** The pinned track (No.1–4)
  was replayed on an independent machine and reproduced byte-for-byte;
  the audit also found and documented the four packaging defects (F1–F4)
  that this expansion fixes. See
  [`audit/2026-12-11_external_verification.md`](audit/2026-12-11_external_verification.md).

## Repository placement

This folder is the **b-bridge sibling of
[`research_predictability`](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_predictability)**:
drop it into `research_col_smar/` and it lands as a self-contained theory
module on `main`.

The *canonical research track* of the four original studies lives at
`research_col_smar/code/python/` on the branch chain
`research/no2-b-response` → `research/no3-joint-universality` →
`research/no4-dns-functional`; at packaging time only `research/no2-b-response`
exists on GitHub — the other two branches are created by
`push_packages/no{3,4}/apply_and_push.sh` (see
[`push_packages/README.md`](push_packages/README.md) for the live
branch-chain state). The code files in `code/` are byte-identical copies
of the branch payloads, verified again by the 2026-12-11 audit. Both
landing strategies, with checksums, are described in
**[PUSH_INSTRUCTIONS.md](PUSH_INSTRUCTIONS.md)**; the 2026-12-11
expansion (No.5–8) is folder-native and lands with Strategy A (one
folder commit on `main`).

## Citation

See the root repository `CITATION.cff`. For this module, cite the theory
documents in [`theory/`](theory/): the κ_S closure audit, the B_θ
response theory, the joint universality theorem and the DNS measurement of
the unified functional (b-bridge Research No. 1–4), 2026; and the
filter-axis / universality / dynamic-procedure expansion (b-bridge
Research No. 5–8), 2026.

---

*Built in the KASKAD-LAB style: one geometric constant, two routes, eight
studies, zero tuning.*
