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

### **One geometric constant `b`. Two routes. Four machine-verified studies.**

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
├── MANIFEST.sha256                  ← SHA-256 of every file in this folder
├── code/
│   ├── 01_audit_kappa.py            ← No.1: the executable κ_S moment-closure audit
│   ├── sk_core_kappa.py             ← No.1: additive κ_S-explicit master-relation patch
│   ├── 02_b_response_experiment.py  ← No.2: THE module — response calculus of B_θ
│   │                                   (grid 48³, seed 20261210, four protocol fields)
│   ├── 03_joint_universality.py     ← No.3: theorems J1–J4 (imports 02, same fields)
│   ├── 04_dns_unified_functional.py ← No.4: the unified functional on P4 DNS
│   │                                   (seed 424242, ~5–7 min, bitwise deterministic)
│   ├── p4_dns_les.py                ← master-track DNS engine, pinned copy
│   │                                   (SHA-256 matches the protocol's provenance record)
│   └── make_figures.py              ← regenerates every figure in assets/ from the pinned protocols
├── theory/
│   ├── 01_cs_moment_closure_audit.md  ← No.1: the audit; Route A vs Route B; corrected base equation
│   ├── 02_b_theta_response.md         ← No.2: B_θ structure, symmetry theorems, response calculus
│   ├── 03_joint_universality.md       ← No.3: the two-route curve, the balance angle, the verdict
│   └── 04_dns_unified_functional.md   ← No.4: the real-cascade measurement, the reproducibility finding
├── data/
│   ├── p1a_kappa_audit.json        ← pinned protocol No.1 (Gaussian benchmark, corrected constants)
│   ├── p2b_b_response.json         ← pinned protocol No.2 (all_pass = true, code SHA-256 locked)
│   ├── p3c_joint_universality.json ← pinned protocol No.3 (all_pass = true, J1–J4)
│   └── p4d_dns_functional.json     ← pinned protocol No.4 (all_pass = true, T-D0…T-D4)
├── assets/                          ← figures PNG+SVG (English labels)
│   └── ru/                          ← the same set with Russian labels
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

**The arc of the program.** No.1 finds that the constants live on two
independent routes and only one of them carries phase information.
No.2 proves the rotation `B_θ` talks to *exactly that* route, at O(b).
No.3 quantifies precisely what `b` determines on the two-route universality
curve — the sign, the linearity `ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` (the
dynamic-procedure correction) and ~21 % of the synthetic-field deficit —
and falsifies the naive claim "*`b` alone derives `C_s = 0.173`*".
No.4 measures the missing piece on a real cascade: the coherent base
`N_G(0)` of turbulence at a coarse test filter, which the b-shift rivals at
O(1).

## The two routes (where the geometry enters)

| | **Route A** — Lilly flux | **Route B** — Germano a priori |
|---|---|---|
| estimator | `C_s²` from ⟨\|S̄\|³⟩ (amplitude statistics, `κ_S`) | `C_s²` from `−⟨L_ij S̄_ij⟩` (signed third-order correlation) |
| vanishes on random-phase fields | no | **yes, identically** |
| response to `B_θ` | only **O(b²)** (even) | **O(b)** (odd) — injected on any field |
| at `θ_b` (synthetic protocol) | ≤ 0.06 % | **21–22 %** (separation ×52–2080) |
| at `θ_b` (real cascade, Δ = 4dx) | ≤ 7·10⁻⁵ | **O(1)**: `b·N⁽¹⁾/N_G(0) = 1.08–1.13` |
| b-sensitivity | *shielded* | *the coherence channel* |

## Quick start

```bash
cd research_b_bridge/code

python3 01_audit_kappa.py              # No.1: κ_S audit          → p1a_kappa_audit.json
python3 02_b_response_experiment.py    # No.2: response calculus  → p2b_b_response.json
python3 03_joint_universality.py       # No.3: J1–J4 (~2–3 min)   → p3c_joint_universality.json
python3 04_dns_unified_functional.py   # No.4: DNS (~5–7 min)     → p4d_dns_functional.json
python3 make_figures.py                # regenerates every figure in ../assets/ (en + ru)
```

* NumPy only for the studies; Matplotlib for the figures. No network, no
  tuning, no environment variables.
* The committed JSON protocols in `data/` were produced by exactly these
  scripts; each protocol records the SHA-256 of its sources, so every
  number in this README is reproducible from the committed code.
* No.4 loads `p4_dns_les.py` (pinned copy included). No.1's *rerun* needs
  the master-track tensor dumps `p5c_tensors_{dns,gauss}.f64` (its pinned
  protocol `data/p1a_kappa_audit.json` is already committed here).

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
  (the intermittency lives below this filter's cutoff on this grid).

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
per-study push machinery (script, PR template, manifest). Both landing
strategies, with checksums, are described in
**[PUSH_INSTRUCTIONS.md](PUSH_INSTRUCTIONS.md)**.

## Citation

See the root repository `CITATION.cff`. For this module, cite the four
theory documents in [`theory/`](theory/): the κ_S closure audit, the B_θ
response theory, the joint universality theorem and the DNS measurement of
the unified functional (b-bridge Research No. 1–4), 2026.

---

*Built in the KASKAD-LAB style: one geometric constant, two routes, four
studies, zero tuning.*
