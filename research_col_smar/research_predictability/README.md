<div align="center">

```
   ██████╗ ██████╗ ███████╗████████╗    ██████╗ ██████╗ ███████╗
  ██╔═══██╗██╔══██╗██╔════╝╚══██╔══╝    ██╔══██╗██╔══██╗██╔════╝
  ██║   ██║██████╔╝█████╗     ██║       ██████╔╝██████╔╝███████╗
  ██║   ██║██╔═══╝ ██╔══╝     ██║       ██╔══██╗██╔═══╝ ╚════██║
  ╚██████╔╝██║     ███████╗   ██║       ██║  ██╗██║     ███████║
   ╚═════╝ ╚═╝     ╚══════╝   ╚═╝       ╚═╝  ╚═╝╚═╝     ╚══════╝
     P r e d i c t a b i l i t y   ·   R O S T · M E R A · A N T I G R A D
```

# 🔮 ROST·PRED — Predictability Theory Project

### **Where uncertainty comes from. How fast it grows. What it is worth.**

A self-contained, self-verifying theory module for the
[navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) research
program: the *predictability* layer that turns the laboratory's ensemble
practice (PROGNOZ) into an explicit theory — with a twin-DNS experiment,
derived sigmas, proper scores, and the operational decision theory for
**anti-hail installations** (антиградовые установки).

[![Gates](https://img.shields.io/badge/gates_16%2F16_PASS-3FB950?style=for-the-badge)](#verification)
[![Python](https://img.shields.io/badge/Python-3.9%2B%20stdlib--only-3776AB?style=flat-square&logo=python&logoColor=white)](#quick-start)
[![NumPy](https://img.shields.io/badge/NumPy-optional_DNS-013243?style=flat-square)](#quick-start)

</div>

---

## What is inside

```
research_predictability/
├── README.md                        ← you are here
├── code/
│   ├── p6_predictability.py         ← THE module: engines ROST / MERA / ANTIGRAD,
│   │                                   tasks T26–T29, gates V27–V42, self-test
│   ├── P6_INTEGRATION.md            ← ready-to-paste hooks for master_col_smar.py
│   ├── dns_twin_experiment.py       ← protocol T26 sandbox experiment (error growth)
│   └── make_figures.py              ← regenerates every figure in assets/ (PNG+SVG+GIF)
├── theory/
│   ├── predictability_theory_EN.md  ← the full theory, equations (2.1)–(5.4), results
│   └── predictability_theory_RU.md  ← the same in Russian
├── assets/                          ← figures PNG+SVG + animations GIF (English labels)
│   └── ru/                          ← the same set with Russian labels
├── docs/
│   ├── monograph_predictability_EN.docx / .pdf
│   └── monograph_predictability_RU.docx / .pdf
├── unified_lab/                     ← v0.3: ЕДИНАЯ лаборатория (triad_lab × methodforge)
│   │                                   мастер-цепочка w_eff = w0·K·(1+J), мост «снимок → k*»,
│   │                                   эмпирика NCEP/NCAR R2 (гейты E01–E06), forge V43–V58,
│   │                                   сессии; см. unified_lab/README.md и docs/UNIFIED_THEORY_*.md
└── data/
    ├── dns_twin_results.json        ← protocol T26 raw measurements
    ├── figure_data.json             ← the numbers behind every figure
    ├── results_dns.json             ← module DNS rerun (task T26 protocol)
    └── results_tasks_fast.txt       ← T26..T29 console reports
```

## 🔬 unified_lab — the unified laboratory (v0.3)

`triad_lab` (triad kinematics, sessions) and `methodforge` (P7 · GENA, methods
F01–F14, gates V43–V58) are merged into ONE folder and ONE theory — and the
measurement pipeline is translated **from synthetic data to empirical data**
(real NCEP/NCAR Reanalysis-2 fields, NOAA PSL, Europe 25–80°N / 30°W–75°E,
autumn 2023, 850/500/250 hPa, 4×daily). The unified master chain:

```
w_eff(p) = w0·K·(1+J)      k* = ξ* ε^(1/4) ν^(−3/4)      Φ = Π(k_a)/Π_max ∈ [0;1]
```

First recorded empirical session (2026-12-05): **L-gates 16 PASS · E-gates 6/6
PASS on real data · forge 13/13 (+3 SKIP) — summary PASS 22 · FAIL 0 · SKIP 1 ·
INFO 2** (see `unified_lab/HISTORY.md`, `unified_lab/sessions/`).

```bash
cd research_predictability/unified_lab
python3 run_lab.py --self-test        # L01..L19 + E01..E06 (эмпирика) + запись сессии
python3 run_lab.py --session resume   # продолжение исследования без потери прогресса
```

Full description: `unified_lab/README.md`, theory: `unified_lab/docs/UNIFIED_THEORY_{RU,EN}.md`.

## Quick start

```bash
cd research_predictability/code

python3 p6_predictability.py --self-test        # 16 gates → expect 16/16 PASS
python3 p6_predictability.py --self-test --fast # skips the DNS gate (~10 s saved)
python3 p6_predictability.py --task all         # T26..T29 full reports
python3 p6_predictability.py --task 26          # ROST error dynamics (with DNS)
python3 p6_predictability.py --task 28          # ANTIGRAD decision report
```

Zero dependencies for the core (Python stdlib only); NumPy accelerates the
twin-DNS gate and is detected honestly at runtime.

## The three engines

| Engine | Layer | What it does | Headline numbers |
|---|---|---|---|
| **ROST** | error dynamics | turnover rates $\gamma(k)=(k^3E(k))^{1/2}$, viscous barrier $\gamma(k^\ast)=\nu k^{\ast2}$, Leith–Kraichnan horizons, twin-DNS (Taylor–Green, pseudo-spectral, 2/3 dealiased, RK2-Heun) | $\lambda_1=4.08$, $t_2=0.17$, $k^\ast=4$, $t_h(2)=5.25$ (DNS, protocol T26); atmosphere: $\tau_{\text{cascade}}\approx1$ s, deterministic window $\approx6.6$ days |
| **MERA** | ensemble statistics | sigmas **derived** from sounding instrument errors via the CAPE Jacobian; Wilson intervals; exact Murphy decomposition; ROC/AUC; CRPS verified against its definition; Talagrand ranks with randomized ties; spread–skill on the continuous growth diameter | $\sigma_{\text{CAPE}}=214$ J/kg (linear) vs 184 (MC); Talagrand $\chi^2/k$: 1.08 calibrated vs 3.95 under-dispersive; AUC 0.935 |
| **ANTIGRAD** | decisions | cost–loss rule fire iff $p\ge p^\ast=C/(eL)$; loss law $e=1-(1-\kappa)^4$ from the GRAD chain (KE ∝ D⁴); radar trigger at the −6 °C level; seeding dose via beneficial competition; seed-reproducible seasonal Monte-Carlo | $p^\ast=0.0287$ (C=1, L=40, κ=0.4→e=0.8704); season: 8 firings, savings 166, $V_{\text{season}}=0.83$ |

## Verification

16 gates **V27–V42** in the master-laboratory style: every gate has an
independent formula, a threshold and a source; a gate that cannot be computed
fails honestly.

```text
[PASS] V27 b-cascade seed identity          [PASS] V35 Talagrand discrimination
[PASS] V28 Pao beta = (C_K Gamma(2/3))^3/2  [PASS] V36 spread-skill ratio
[PASS] V29 b-family dissipation + horizon   [PASS] V42 ROC AUC
[PASS] V30 twin DNS anchors                 [PASS] V37 linear sigma vs MC
[PASS] V31 atmosphere time scales           [PASS] V38 p* identity + value peak
[PASS] V32 Wilson CI + 1/sqrt(N) scaling    [PASS] V39 loss law e = 1-(1-kappa)^4
[PASS] V33 Murphy identity to 1e-12         [PASS] V40 radar criterion + refusal
[PASS] V34 CRPS == definition to 1e-15      [PASS] V41 season reproducible, V>0
```

## Gallery

| | |
|---|---|
| ![error growth](assets/fig1_error_growth.svg) | ![barrier](assets/fig2_gamma_barrier.svg) |
| *Twin-DNS: viscous decay → sheet instability (λ₁ = 4.08)* | *Turnover rates vs viscous damping: the barrier k\* = 4* |
| ![reliability](assets/fig4_reliability_talagrand.svg) | ![cost-loss](assets/fig6_cost_loss.svg) |
| *Reliability + Talagrand: calibrated vs under-dispersive* | *Cost-loss plane: fire right of p\* = 0.0287* |
| ![season](assets/fig7_season.svg) | ![value](assets/fig5_roc_value.svg) |
| *Operational season: savings 166, V = 0.83* | *Murphy–Richardson value peaks near p\** |

Animations: [error growth](assets/anim_error_growth.gif) · [season](assets/anim_season.gif)
(Russian-label sets in `assets/ru/`).

## Provenance & honesty

* The DNS gate anchors are the sandbox protocol T26 measurements
  (N=32, ν=0.01, dt=0.005, T=2.0, seeds 1e-7/1e-4) — recorded in
  `Rost.DNS_ANCHORS`, window declared, not tuned.
* Every economic/operational constant is a **declared convention** with the
  source printed next to it (see theory doc §4 for the complete list).
* The verification archive is synthetic **by construction** and says so in
  every printout.
* The seeding-dose model and the Russian-school operational window are
  documented side by side, never conflated.

## Integration with the master laboratory

`code/P6_INTEGRATION.md` contains ready-to-paste hook blocks for
`master_col_smar.py` (comment-only, keeps the 25/25 self-test digest intact)
plus a full engine-registration checklist for a future major version.

## Citation

See the root repository `CITATION.cff`. For this module, cite the theory
document: *Predictability Theory of the b-Cascade Laboratory* (EN/RU), 2026.

---

*Built in the KASKAD-LAB style: one theory, three engines, sixteen gates,
zero tuning.*
