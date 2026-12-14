<div align="center">

<img src="assets/branding/banner.png" alt="B·BRIDGE — the phase-coherence program" width="100%"/>

# 🌉 B·BRIDGE — the Phase-Coherence Program

### **One geometric constant `b`. Two routes. Twenty-six measured studies — 18 verified, 8 findings filed. Every printed number machine-checked against the pinned protocols.**

**English** · [Russian](README.ru.md) · [Web front-end](web/index.html) · [Docs]

[![Studies](https://img.shields.io/badge/studies-26_measured_·_18_pass_·_8_filed-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#-the-twenty-six-studies)
[![Gates](https://img.shields.io/badge/gates-159%2F186_pass_·_27_filed-F7B733?style=for-the-badge&labelColor=0B0F1A)](#-verification)
[![Claims](https://img.shields.io/badge/claims-151%2F151_verified-3FB950?style=for-the-badge&labelColor=0B0F1A)](docs/CLAIMS.json)
[![Tests](https://img.shields.io/badge/pytest-16%2F16_pass-3FB950?style=flat-square&labelColor=0B0F1A)](tests/)
[![Engine](https://img.shields.io/badge/engine_selftest-18%2F18-3FB950?style=flat-square&labelColor=0B0F1A)](engine/)
[![Python](https://img.shields.io/badge/Python-3.9%2B_numpy--only-3776AB?style=flat-square&logo=python&logoColor=white)](#-quick-start)
[![Protocols](https://img.shields.io/badge/protocols-SHA--256_pinned-013243?style=flat-square)](#-provenance--honesty)
[![Web](https://img.shields.io/badge/web-zero--dependency_static-B24BF3?style=flat-square)](web/)
[![Animations](https://img.shields.io/badge/GIF_gallery-42_deterministic-E4572E?style=flat-square)](#-animation-gallery)
[![License](https://img.shields.io/badge/license-IPL--RP--1.0-8A87A6?style=flat-square)](LICENSE)

**Russian version:** [README.ru.md](README.ru.md)

A self-contained, self-verifying theory module of the
[navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) research
program: the **b-bridge** layer that derives the Smagorinsky–Kolmogorov
constants from the geometric correction
`b = 1/(4π + 2√3) ≈ 0.06238` (`θ_b ≈ 0.06242 rad`) through the chain

> ### **`b → phase coherence → transport statistics → (C_K, C_s)`**
>
> with the κ_S-corrected master relation **`C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`** as the hub.

</div>

---

## 🧭 Table of contents

| | Section | | Section |
|---|---|---|---|
| 🧩 | [What is inside](#-what-is-inside) | 🎞️ | [Animation gallery](#-animation-gallery) |
| ⚛️ | [The theory in one diagram](#-the-theory-in-one-diagram) | 🖼️ | [Figure gallery](#-figure-gallery) |
| 🏭 | [The module pipeline](#-the-module-pipeline) | 🔬 | [Verification](#-verification) |
| 🗺️ | [The twenty-six studies](#-the-twenty-six-studies) | 📊 | [Module statistics](#-module-statistics) |
| 🔀 | [The two routes](#-the-two-routes-where-the-geometry-enters) | 🧪 | [Provenance & honesty](#-provenance--honesty) |
| 🚀 | [Quick start](#-quick-start) | 🧭 | [Repository placement](#-repository-placement) |
| ⚙️ | [The engine CLI](#-the-engine-cli) | 🗺️ | [Roadmap snapshot](#-roadmap-snapshot) |
| 🌐 | [The web front-end](#-the-web-front-end) | ❓ | [FAQ](#-faq) |
| 🧵 | [The folder map](#-the-folder-map) | 📖 | [Citation](#-citation) |

---

## ✨ TL;DR

| Question | Answer | Where it is proven |
|---|---|---|
| What is `b`? | The geometric correction `b = 1/(4π + 2√3) ≈ 0.06238` (`θ_b ≈ 0.06242 rad`) | pinned in every protocol |
| What does it do? | Rotates the resolved field's phase: `B_θ` — an O(s) coherence channel that **only** Route B feels | №2, №3 |
| Does it survive real turbulence? | Yes — the b-shift rivals the dynamic base on a 48³ DNS (`r = 1.08–1.13`), and the forward base survives the cross-method solver | №4, №11, №17 |
| Is `N_G(0)` resolved? | The **sign** is (96/96 → 384/384 snapshots); the **magnitude** closes at k = 10 and tightens at k = 16 (`t = 5.66`) | №10, №12, №14 |
| Is `b` special? | `r(b) = 1.29` sits inside the conditional interval `[+0.72, +2.81]` — **data-compatible** (percentile 14.6 %) | №18 |
| Is it reproducible? | Re-runs of №10/№15 are **bitwise identical** to the pinned protocols; every headline number is re-derived by `bb claims` (151/151) | engine + tests |
| Can I click through it? | Yes — a zero-dependency web laboratory ships with the module | [web/] |

<details>
<summary><b>📜 The legacy ASCII banner (click to unfold)</b></summary>

```text
██████╗      ██████╗  ██████╗  ██╗ ██████╗   ██████╗  ███████╗
██╔══██╗  ╥  ██╔══██╗ ██╔══██╗ ██║ ██╔══██╗ ██╔════╝ ██╔════╝
██████╔╝     ██████╔╝ ██████╔╝ ██║ ██║  ██║ ██║      █████╗
██╔══██╗     ██╔══██╗ ██╔══██╗ ██║ ██║  ██║ ██║      ██╔══╝
██████╔╝     ██████╔╝ ██║  ██║ ██║ ██████╔╝ ╚██████╗ ███████╗
╚═╝  ╚═╝     ╚═╝  ╚═╝ ╚═╝  ╚═╝ ╚═╝ ╚═════╝   ╚═════╝ ╚══════╝
        b - b r i d g e   ·   p h a s e - c o h e r e n c e
```
</details>

---

## 🧩 What is inside

```text
research_b_bridge/
├── README.md                        ← you are here (EN)
├── README.ru.md                     ← the same, in Russian
├── MANIFEST.sha256                  ← SHA-256 of every file in this folder
├── Makefile                         ← verify · export · manifest · figures · studies · package
├── CITATION.cff ← how to cite the module 
├── LICENSE                          ← IPL-RP-1.0 (points at the root licenses)
│
├── code/                            ← 26 executable studies + the figure/GIF layers
│   ├── 01_audit_kappa.py            ← No.1: the executable κ_S moment-closure audit
│   ├── 02_b_response_experiment.py  ← No.2: THE module — response calculus of B_θ
│   ├── 03_joint_universality.py     ← No.3: theorems J1–J4 (imports №2, same fields)
│   ├── 04_dns_unified_functional.py ← No.4: the unified functional on P4 DNS (bitwise det.)
│   ├── 05_filter_scaling.py         ← No.5: κ_S(Δ), N_G(Δ), the route gap per filter width
│   ├── 06_dynamic_b_procedure.py    ← No.6: the exact O(s) response of the dynamic C_s
│   ├── 07_ensemble_robustness.py    ← No.7: 16 fresh realizations — universals as ensembles
│   ├── 08_multistream_ensemble.py   ← No.8: the between-run ensemble (4 forcing streams)
│   ├── 09_viscosity_ladder.py       ← No.9: resolution vs Reynolds (4 rungs)
│   ├── 10_error_budget.py           ← No.10: nested ANOVA + two-stage intervals
│   ├── 11_b_response_filter_axis.py ← No.11: the b-response along the filter axis
│   ├── 12_stream_extension.py       ← No.12: k = 10 interval closure + first filed finding
│   ├── 13_resolution_96.py          ← No.13: the resolved 96³ cascade (resumable runner)
│   ├── 14_stream_campaign.py        ← No.14: the k = 16 campaign (t = 5.66)
│   ├── 15_state_conditional_r.py    ← No.15: the state-conditional response ratio
│   ├── 16_backtransfer_state.py     ← No.16: the X2 anatomy — a transient, not an attractor
│   ├── 17_cross_method_check.py     ← No.17: an independent RK4/rotation-form solver
│   ├── 18_control_b_nulls.py        ← No.18: is the pinned b selected by the data?
│   ├── 19_forced_stationary.py      ← No.19: the forced-stationary protocol (R7 stage 1)
│   ├── 20_forced_stationary_stage2.py ← No.20: stage 2 — the Re-targeted calibration (resumable)
│   ├── 21_natural_forcing.py        ← No.21: the natural-forcing response (sun/moon/wind/water)
│   ├── 22_inferential_reaudit.py    ← No.22: the SE re-audit (three conventions, bitwise ID)
│   ├── 23_even_channel_decomposition.py ← No.23: the even channel and the Route-A shield
│   ├── 24_turnover_universality.py  ← No.24: the turnover angle as a quadratic root
│   ├── 25_identifiability_budget.py ← No.25: the percentile closed form + the stream budget
│   ├── 26_lemniscate_track.py       ← No.26: the wave device — does b walk the lemniscates?
│   ├── atlas_check.py · _common.py  ← the atlas machine check (41/41) + shared helpers
│   ├── sk_core.py · sk_core_kappa.py· p4_dns_les.py   ← pinned copies of the master track
│   ├── make_figures.py              ← regenerates fig1–fig20 (PNG+SVG, EN+RU) from the protocols
│   ├── make_fig26.py                ← regenerates fig26 (the lemniscate audit figures, EN+RU)
│   ├── make_gifs.py                 ← gif1–gif12 (incl. the DNS-trajectory layer)
│   ├── make_gifs_v2.py              ← gif13–gif20 (data-only, no DNS re-run)
│   ├── no2/ · no3/ · no4/           ← the frozen per-study research packages
│   └── README.md                    ← the code folder guide (EN) · [RU](code/README.ru.md)
│
├── theory/                          ← the theory documents, one per study (26 EN + 19 RU)
│   └── ru/                          ← the Russian set
├── atlas/                           ← the analytical atlas (RU+EN md + LaTeX, v2 with the wave device)
├── data/                            ← 26 pinned JSON protocols (26 studies + 1 rerun audit)
├── assets/                          ← 84 figures (22 studies × PNG+SVG × EN/RU) + 40 GIFs
│   ├── branding/                    ← logo, banner, avatar, social card, hero animations
│   └── ru/                          ← the Russian-labelled set
├── engine/                          ← the management and calculation layer (7 modules)
├── web/                             ← the zero-dependency web laboratory (prebuilt React/Vite)
│   ├── index.html · assets/ · data/ · figures/
│   └── source/                      ← the TypeScript/Vite source of the laboratory
├── docs/                            ← the module's own documentation (11 files)
├── tests/                           ← 9 pytest files against the pinned protocols
├── tools/                           ← external-data comparators (JHTDB)
└── push_packages/                   ← the preserved per-study push machinery (no2–no12)
```

---

## ⚛️ The theory in one diagram

```mermaid
flowchart LR
    subgraph GEO["the geometric input"]
        B["b = 1/(4π + 2√3)<br/>≈ 0.06238<br/>θ_b ≈ 0.06242 rad"]
    end

    subgraph ROT["the phase rotation"]
        BTH["B_θ: phase rotation of u<br/>odd in sin θ<br/>div B_θ[u] = −sin θ · ω"]
    end

    subgraph ROUTES["the two routes to C_s"]
        RA["Route A<br/>Lilly flux<br/>⟨|S̄|³⟩ amplitude statistics<br/>responds only at O(b²)"]
        RB["Route B<br/>Germano a priori<br/>−⟨L_ij S̄_ij⟩ signed correlation<br/>responds at O(b)"]
    end

    subgraph HUB["the corrected hub"]
        MR["C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)<br/>κ_S = ⟨|S̄|³⟩/⟨|S̄|²⟩^{3/2} ≥ 1"]
    end

    subgraph OUT["the outputs"]
        CK["C_K<br/>Kolmogorov constant"]
        CS["C_s<br/>Smagorinsky constant"]
        NG["N_G(0)<br/>the coherent base<br/>sign + interval"]
    end

    B -->|"O(s)"| BTH
    BTH --> RA
    BTH --> RB
    RA -->|"κ_S shield"| MR
    RB -->|"coherence channel"| MR
    MR --> CS
    MR --> CK
    RB --> NG
```

The whole program in one sentence: **Route A is shielded from the geometry by
the κ_S moment closure (its response is O(b²) ≈ 0.06 %), Route B is *the*
coherence channel (its response is O(b) and injects on any field, including
Gaussian) — so the single constant `b` is measured where it actually acts,
on Route B, and the DNS program No.4–№21 turns that measurement into a
population with honest intervals.**

---

## 🏭 The module pipeline

Everything is generated; nothing is hand-typed. The pipeline is a closed
loop: code → pinned protocols → engine checks → web bundle → figures/GIFs →
this README (whose numbers are themselves registered in the claims ledger).

```mermaid
flowchart TD
    CODE["code/01–21_*.py<br/>the 21 executable studies<br/>(fixed seeds, no tuning)"] -->|"writes"| JSON["data/p*.json<br/>22 pinned protocols<br/>(SHA-256 of the code inside)"]
    P4["p4_dns_les.py<br/>+ sk_core*.py<br/>pinned master-track copies"] --> CODE
    JSON -->|"bb_cli.py verify"| ENG["engine/<br/>registry · gates · manifest<br/>claims ledger · selftest"]
    ENG -->|"bb_cli.py export"| BUNDLE["web/data/bundle.json + .js<br/>the exported web bundle"]
    JSON -->|"make_figures.py"| FIG["assets/fig1–fig20<br/>PNG + SVG, EN + RU"]
    JSON -->|"make_gifs.py · make_gifs_v2.py"| GIF["assets/gif1–gif20<br/>deterministic animations, EN + RU"]
    JSON -->|"claims ledger"| CLAIMS["docs/CLAIMS.json<br/>every printed number,<br/>its pointer and tolerance"]
    CLAIMS -->|"bb claims"| README["README.md / README.ru.md<br/>cannot drift from the data"]
    BUNDLE --> WEB["web/index.html<br/>the React/Vite laboratory<br/>(no build step needed)"]
    TESTS["tests/ (pytest)"] -.->|"recompute"| ENG
    SELF["engine/selftest.py<br/>18/18"] -.->|"recompute"| JSON
```

**The integrity chain:** every protocol records the SHA-256 of the exact
`code/` file that produced it; `bb manifest` pins the SHA-256 of every file
in the folder; `bb claims` re-derives every headline number printed here;
`pytest` recomputes the engine's formulas independently; the browser
laboratory re-computes SHA-256 of the files it serves and re-resolves 151
claims against the protocols. Four independent witnesses, one data set.
---

## 🗺️ The twenty-six studies

Four eras, one arc. Every study is a **pre-registered protocol**: fixed
seeds, fixed grids, gates with an independent formula and a threshold, and a
pinned JSON in `data/` that locks the code by SHA-256. A gate that cannot be
computed fails honestly; a failed gate is *filed*, never hidden.

**Legend:** ✅ `PASS` — all gates green · 📋 `FILED` — a documented finding, on
the record · 🔒 `PINNED` — the protocol locks the producing code by SHA-256.

### Era I — the synthetic track (№1–№3)

| # | Study | Question | Verdict | Protocol |
|---|---|---|---|---|
| **№1** | **κ_S closure audit** | Where does the master relation hide a moment closure? | ✅ the corrected hub `C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`; exact Gaussian benchmark `κ_S = 1.1418394`; `C_s(κ_S=1) = 0.17327` vs Lilly `0.17326` (Δ = 6·10⁻⁶) | 🔒 `p1a` |
| **№2** | **Response theory of B_θ** | What does the phase rotation change? | ✅ odd–even selection rules: O(s) on **any** field (to 3·10⁻⁸), κ_S and E(k) only O(b²) — Δκ_S/κ_S ≤ 0.32 %; 7 tensors in closed form, one functional | 🔒 `p2b` |
| **№3** | **Joint universality** | What exactly does `b` determine? | ✅ J1–J4: the two-route curve is deterministic (6.7·10⁻¹⁶), linear (β₁ = 1.0000000x), the balance angle s* = 1.21–1.38 lies **outside** the rotation range; at θ_b the routes separate ×52–2080 | 🔒 `p3c` |

<details>
<summary><b>📖 Era I — full headline results (click to unfold)</b></summary>

| # | Study | Headline result |
|---|---|---|
| **№1** | **κ_S closure audit** | The corrected hub `C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)`; exact Gaussian benchmark `κ_S = 1.1418394`; `C_s(κ_S=1) = 0.17327` vs Lilly `0.17326` (Δ = 6·10⁻⁶); the two routes **A** (Lilly flux, amplitude statistics) and **B** (Germano a priori, signed third-order correlation) split apart |
| **№2** | **Response theory of B_θ** | Every third-order statistic of `B_θ u` acquires an **O(s) response on any field, including Gaussian** (verified to **3·10⁻⁸**); `κ_S` and `E(k)` respond only at O(b²) — **Δκ_S/κ_S ≤ 0.32 %** at `θ_b` ⇒ ΔC_s/C_s ≤ 0.16 % through Route A; all first-order coefficient tensors `A₂, A₃, B₂, B₃, Λ₁, Λ₂, M3⁽¹⁾` derived in closed form and unified into **one functional** (field factor → `w = ω̂×u⊥`) |
| **№3** | **Joint universality of (C_s, C_K)** | **J1** the two-route curve `C_s(s)=√B(s)`, `C_K(s)` is deterministic (identity to **6.7·10⁻¹⁶**); **J2** its response is linear (`β₁` fit/pred **1.00000002–1.00000003**); **J3** the balance angle `s* = 1.21–1.38 > 1` sits **outside** the rotation range; **J4** at `θ_b` the routes separate by **×52–2080**: Route A ≤ 0.06 %, Route B injects `C_s^{inj} = 0.0338–0.0365` = **21–22 %** of the Route-A value |

</details>

### Era II — the DNS measurement (№4–№11)

| # | Study | Question | Verdict | Protocol |
|---|---|---|---|---|
| **№4** | **Unified functional on P4 DNS** | Does it survive a real cascade? | ✅ linear response to 4·10⁻⁵; base `N_G(0) = +2.58·10⁻⁴` on **24/24**; b-shift **O(1)**: 1.08–1.13; κ_S shield ≤ 7·10⁻⁵; Route B `C_s^B = 0.0334–0.0347` | 🔒 `p4d` |
| **№5** | **Filter-width scaling** | How do the routes scale with Δ? | ✅ 10 configs × 24 snapshots; G1 bitwise vs №4; κ_S plateau [1.1385, 1.1467]; Route-B share **0.125 → 0.335** (sharp) | 🔒 `p5e` |
| **№6** | **Dynamic procedure** | What does b do to Germano-Lilly? | ✅ theorem T-6B exact to **1.1·10⁻⁷**; the shift exceeds the dynamic base **×8.4–136**; raw `C_dyn²(0) < 0` on 21/24 — backscatter reported unclamped | 🔒 `p6f` |
| **№7** | **Ensemble robustness** | Are headline numbers ensemble facts? | ✅ 16/16 forward, linearity ≤ 3·10⁻⁸; the manufactured constant `0.208 ± 0.011` in-band 16/16; `c₃ = −0.432 ± 0.030` — the universality candidate **confirmed** | 🔒 `p7g` |
| **№8** | **Between-run ensemble** | Do DNS numbers survive a different draw? | ✅ S1 bitwise vs №4; **96/96** forward; pooled `N_G(0) = +1.84·10⁻⁴ ± 1.0·10⁻⁴`; b-shift 2.30 ± 1.70 | 🔒 `p8h` |
| **№9** | **Viscosity ladder** | Resolution vs Reynolds? | ✅ V1–V3; Re_λ 166.9 → 61.7, k_max/k_η 1.24 → 3.32; the **negative**: slope −3.34 → −9.73 (steeper, not Kolmogorov), C_K fit 3.19 → 0.11, sign survives 48/48 | 🔒 `p9i` |
| **№10** | **Statistical error budget** | What are the honest intervals? | ✅ E1–E6; η²_between = 0.98–1.00; cluster bootstrap **anti-conservative** (0.430) → two-stage t(3); **sign resolved, magnitude not**: `[−1.80, +5.48]·10⁻⁴` | 🔒 `p10j` |
| **№11** | **b-response along the filter axis** | Does the channel survive the whole filter family? | ✅ K1–K6; 100 % forward at every width; r = 1.93/1.87/1.10 (sharp Δ=2/3/4); the **finding**: the channel decays with Δ (r = 0.334 at 6dx sharp) — blanket hypothesis refuted on the record | 🔒 `p11k` |

<details>
<summary><b>📖 Era II — full headline results (click to unfold)</b></summary>

| # | Study | Headline result |
|---|---|---|
| **№4** | **The unified functional on P4 DNS** | One pass of `germano/kappa/m3_coefficients` over the sampled window of the slowly decaying forced-decay state (48³, Re_λ = 167.6): linear response verified to **4·10⁻⁵**; the base numerator `N_G(0) = +2.58·10⁻⁴` on **24/24 snapshots** (100 % forward); the b-shift **`b·N⁽¹⁾/N_G(0) = 1.08–1.13` — O(1)**, the coherence channel rivals the dynamic base; the κ_S shield ≤ 7·10⁻⁵; Route B `C_s^B = 0.0334–0.0347`, `C_K-implied ≈ 11.7–12.4`; no inertial range at 48³ (slope −3.35) — a quantified resolution limit, not a failure |
| **№5** | **Filter-width scaling of the two routes** | The designated №1 §5 / №4 §7.3 axis, measured over **10 filter configurations** (Δ/dx ∈ {1,2,3,4,6} × {sharp, Gaussian} × 24 snapshots): gate **G1 — bitwise reproduction of the №4 ensemble** (max abs diff = 0.0 in the producing environment; in another environment the same gate deviates at machine precision, 8.5·10⁻¹⁴ — the environment qualifier); κ_S(Δ) plateau [1.1385, 1.1467]; Route-B share `C_s^B/C_s,A` grows **0.125 → 0.335** with Δ (sharp), `C_K-implied` falls **4562 → 6.4** — the resolution statement becomes a directed curve; the Leonard structural zero `N_G(Δ=dx) = +5.3·10⁻⁹` |
| **№6** | **The b-response of the dynamic procedure** | New theorem **T-6B**: the exact O(s) response of the dynamic constant `dC = (A₁D − AD₁)/D²` with explicit insertion functionals for the L and M kernels at both filter levels — verified on DNS to **1.1·10⁻⁷** (T-6A at 2Δ: 6.9·10⁻⁹); the measured shift `dC·b ≈ −10⁻⁴` exceeds the dynamic base by **×8.4–136**; even channel ≤ 0.3 %; raw `C_dyn²(0) < 0` on **21/24** snapshots — backscatter detection, reported unclamped |
| **№7** | **Ensemble robustness (16 realizations)** | 8 gaussian + 8 coherent fresh realizations (seed 20261211): probe linearity ≤ **3·10⁻⁸ on 16/16**; forward sign **16/16**; the manufactured constant `c_s^{inj}/C_s,A = 0.208 ± 0.011`, **16/16 in the pre-registered band**; the w³-turnover `c₃ = −0.432 ± 0.030` — the №3 universality candidate **confirmed as an ensemble fact**; the even-channel scatter quantified (median 0.66, spread [0.10, 2.59], subdominance median 0.033) |
| **№8** | **The between-run ensemble (4 forcing streams)** | Four streams of the committed P4 protocol (96 snapshots): gate **S1 — stream 0 reproduces the pinned №4 ensemble bitwise (diff = 0.0)**; forward base **96/96 snapshots**; the base magnitude is stream-dependent — `N_G(0) = +1.84·10⁻⁴ ± 1.0·10⁻⁴` pooled; the b-shift ratio `2.30 ± 1.70` (per-stream 0.92–5.13, O(1)-or-larger everywhere); ε and Re_λ stream-robust (≤ 4.3 % / ≤ 9 %) |
| **№9** | **The viscosity ladder** | The P4 protocol re-run at four viscosities (ν = 0.0035 / 0.005 / 0.0075 / 0.01), gates **V1–V3**: the canonical rung reproduces the pinned №4 rows snapshot-by-snapshot to machine precision (**8.5·10⁻¹⁴**), Re_λ strictly decreases (**166.9 → 61.7**) and `k_max/k_η` strictly increases (**1.24 → 3.32**); the **negative** result: resolving the dissipation range makes the band *steeper*, not Kolmogorov-like (**slope −3.34 → −9.73**, the C_K fit collapsing **3.19 → 0.11**), the coherent base falls **18.7×** (its sign surviving 48/48 snapshots) and the Route-B share drops **0.208 → 0.138** |
| **№10** | **The statistical error budget** | The nested-ANOVA decomposition of the committed 96-snapshot population: the between-stream share is **η² = 0.98–1.00** for every coherence-side quantity (against **0.056** for ε); the **cluster bootstrap is anti-conservative at k = 4** (measured ratio **0.430**), so the recommended interval is the two-stage Student-t with 3 degrees of freedom; the **sign** of the coherent base is resolved (96/96, 100 % of 4000 replicates, all four LOO subsets positive) while its **magnitude is not** — the two-stage 95 % interval of `N_G(0)` is **[−1.80·10⁻⁴, +5.48·10⁻⁴]**; the filtered κ_S interval **contains the exact Gaussian benchmark** |
| **№11** | **The b-response along the filter axis** | The b-shift ratio `r(Δ) = b·N⁽¹⁾(Δ)/N_G(Δ)` measured on the real cascade over **eight test-filter configurations** (sharp Δ/dx = 1…6, Gaussian 2/4/6), gates **K1–K6**: machine-precision reproduction of the pinned №4 rows (**8.5·10⁻¹⁴**, relative 3.5·10⁻¹⁵), 100 % forward base at every width, the small-s odd-channel linearity (**≤ 4.5·10⁻⁵**), the physical-angle residual (**≤ 4.4·10⁻²**), the κ_S shield (**≤ 9.4·10⁻⁴**) and the channel size on the resolved widths (**r = 1.93 / 1.87 / 1.10** sharp at Δ = 2/3/4 dx, **0.88 / 0.94 / 0.91** Gaussian at 2/4/6 dx) — and the finding the first design got wrong: the channel **decays** with Δ, `r = 0.334` at Δ = 6 dx sharp, which **refutes** the blanket hypothesis (recorded in the protocol, not hidden) |

</details>

### Era III — the campaign (№12–№21)

| # | Study | Question | Verdict | Protocol |
|---|---|---|---|---|
| **№12** | **Closing the interval on N_G(0)** | Can more draws resolve the magnitude? | 📋✅ k = 10, 240 snapshots — **CLOSES**: `N_G(0) = +1.864·10⁻⁴ [+0.799, +2.930]·10⁻⁴` (t = 3.96); C_s^B and the share resolve too; **filed**: one draw in ten is a full backscatter state (S5) — the forward base is draw-dependent | 🔒 `p12l` |
| **№13** | **The resolved 96³ cascade** | Does Route A become well-posed at 96³? | ✅📋 W2/W3 PASS (`k_max/k_η = 4.34`, base forward 24/24); **filed** with a structural diagnosis: the energy budget is **decay-dominated** (`dE/dt ≈ −2…−3.7·ε_visc`) — the escape is a forced-stationary protocol variant, pre-registered | 🔒 `p13m` |
| **№14** | **The forcing-stream campaign** | Does k = 16 close tighter? | ✅ **CLOSES TIGHTER**: `+2.23·10⁻⁴ [+1.39, +3.07]·10⁻⁴`, t = 5.66; census **15/16 forward**; LOO and bootstrap-seed robustness hold | 🔒 `p14n` |
| **№15** | **State-conditional response ratio** | Does grouping by state close r? | ✅ forward class **r = 1.50 [+0.87, +2.13] at k = 16 — excludes zero**; exact Clopper–Pearson census `p̂ = 0.10 [0.0025, 0.4450]` (two implementations, 1.1·10⁻¹⁶); data-selected `c* = 0.0485` vs pinned `b = 0.0624` | 🔒 `p15o` |
| **№16** | **The X2 backscatter anatomy** | Shear, initial conditions, or attractor? | ✅ the backscatter state **returns forward on 24/24** after +1600 steps — **a transient, not an attractor**; no large-scale diagnostic separates the states — a **window-phase property**, not a flow regime | 🔒 `p16p` |
| **№17** | **The cross-method check** | Do the structural claims survive an independent solver? | ✅📋 RK4 + rotation form + full-complex FFT — numerics sharing **nothing**: determinism bitwise, forward base on **24/24** (+4.19·10⁻⁴) — the **sign claim is solver-independent**; magnitude comparison filed (decay stage) | 🔒 `p17q` |
| **№18** | **The control-constant study** | Is the pinned b selected by the data? | ✅ the response identity `r(c) = c/c*` to 4.4·10⁻¹⁶; **r(b) = 1.29 INSIDE [+0.72, +2.81]** — b is data-compatible; selection percentile **14.6 %** — the honest "how special is b" number | 🔒 `p18r` |
| **№19** | **The forced-stationary protocol (R7, stage 1)** | Can a balanced injection hold the pinned diagnostics? | 📋 D1 bitwise; **W5 PASS** — the Route-B share **0.168–0.182 in [0.10, 0.30] on 24/24**; the forward base **N_G(0) > 0 on 24/24** (mean +5.82·10⁻⁴); **filed**: the first-order loss-targeted calibration (P_INJECT = 31.64) overshoots — Re_λ drifts **313→379** against [150, 180], the band slope leaves [−1.9, −1.4], C_K 3.78 exceeds [1.2, 1.9]; the escape is a Re-targeted two-point calibration (stage 2) | 🔒 `p19s` |
| **№20** | **The forced-stationary protocol, stage 2 (R7): the Re-targeted calibration** | Can the held state be brought into the [150, 180] band? | 📋 the measured map over the ladder {10, 31.64, 3.33, 1.11, 0.37} is monotone but curved (log-log residual 0.188); the nearest-point freeze P_STAR = **0.37**; the W-block: **W5 PASS** (share 0.121) and the forward base **24/24** at Re_λ 209.3; **filed**: C1/C2/C3/W4/W4b — the band is not reachable by P-scaling alone at 48³; the escape is the registered stage-3 ν-matched variant | 🔒 `p20t` |
| **№21** | **The natural-forcing response** | Do the headline claims survive literature-anchored modulation by the sun, the moon, the wind and the water cycle? | 📋 the structural block holds on every profile: the base state is №20's trajectory **bitwise** (N0), determinism bitwise (N1), the mean-fair modulation (N2), the forward base **solar 24/24 · tidal 24/24 · wind 24/24 · water 24/24**, the channel O(1) (r ≤ 3, N5), the state within ±25 % of №20 (N6), the modulation applied (N7a); **filed**: N4 — the Route-B share mean sits below 0.10 on solar, tidal, wind, water (the band was registered on the stronger-forcing №19/№13-era states; at №20's P-floor state the share is smaller) | 🔒 `p21u` |

<details>
<summary><b>📖 Era III — full headline results (click to unfold)</b></summary>

| # | Study | Headline result |
|---|---|---|
| **№12** | **Closing the interval on N_G(0)** | Streams S5–S10 pooled with the pinned S1–S4 → **k = 10, 240 snapshots**; the hierarchical t(9) interval on the coherence base **CLOSES: N_G(0) = +1.864·10⁻⁴ [+0.799, +2.930]·10⁻⁴** (t = 3.96 vs 2.262; at k = 4 it was open [−1.80, +5.48]·10⁻⁴) — and the closure cascades: **C_s^B = +2.73·10⁻² [+1.67, +3.79]·10⁻² and C_s^B/C_s,A = 0.168 [0.103, 0.234] are now resolved**. The program's first **filed finding**: one draw in ten is a full backscatter state (S5: N_G(0) < 0 on 24/24 snapshots at healthy κ_S = 1.1403 / Re_λ = 166.8) — the forward base is **draw-dependent**; the response ratio r stays open (+0.825 [−2.02, +3.67], LOO ratios 0.35–1.77 all positive) |
| **№13** | **The resolved 96³ cascade (P5b executed)** | The pre-registered 96³ run of the pinned protocol (resumable budget runner; W0 gates pin the grid-generic diagnostics port **bitwise** to the original machinery and the pinned №8 row 0). **W2+W3 PASS**: `k_max/k_η = 4.34` (2.90 dealias-limited) — the resolution corner is reached — and the forward base survives at the lower energy: **N_G(0) > 0 on 24/24 snapshots**. **W1/W4/W5 FILED** with a structural diagnosis: the protocol's energy budget is **decay-dominated** (`dE/dt = −2.0·ε_visc` on the fresh probe, `−3.7·ε_visc` on the pinned-window regression; the injection ceiling `dt²P/2` is two orders below the loss) — the plan's ε-carryover assumption is refuted by the run, the band `k∈[4,9]` sits at `k·η = 0.36–0.81` (dissipation-straddled, slope −6.44), and the escape moves to a **forced-stationary protocol variant** (a new pre-registered design, not a tuning) |
| **№14** | **The forcing-stream campaign (k = 16)** | Six fresh streams S11–S16 (seeds 424252–424257), pooled with the pinned S1–S10 → **k = 16, 384 snapshots**: all six new streams **forward 24/24** (no new backscatter draws); the hierarchical t(15) interval on the coherence base **CLOSES TIGHTER: N_G(0) = +2.23·10⁻⁴ [+1.39, +3.07]·10⁻⁴, t = 5.66** (at k = 10 it was [+0.80, +2.93]·10⁻⁴, t = 3.96); the census: **15/16 forward** (1/16 backscatter across the whole pool); LOO and bootstrap-seed robustness hold |
| **№15** | **The state-conditional response ratio** | The pooled statistic mixes two populations — grouping by the state classifier fixes it: the **forward class r = 1.77 [+0.72, +2.81] at k = 10 and 1.50 [+0.87, +2.13] at k = 16 — EXCLUDES ZERO at both k**; the backscatter census `p̂ = 0.10` (k = 10) with the **exact Clopper-Pearson interval [0.0025, 0.4450]** (two independent implementations agreeing to 1.1·10⁻¹⁶); the data-selected constant **c\* = N_G(0)/N⁽¹⁾ = 0.0485** vs the pinned b = 0.0624; the quantified sampling plan: the projected half-width falls 6.5·10⁻⁵ (k=16) → 4.5·10⁻⁵ (k=30) → 3.5·10⁻⁵ (k=50) |
| **№16** | **The X2 backscatter-state anatomy** | The same trajectories re-run bitwise (window A reproduces the pinned №12 rows, max dev **0.0**) and extended by **+1600 steps**: the backscatter state of seed 424246 **returns FORWARD on 24/24 snapshots** (mean N_G(0): −3.67·10⁻⁵ → +2.28·10⁻⁵) — **a transient, not an attractor**; and no large-scale diagnostic separates the states (`E_large`, `U_large`, `S_large`, longitudinal skewness, vortex stretching all inside the forward spread) — the sign of N_G(0) at stream level is a **window-phase property**, not a flow regime |
| **№17** | **The cross-method check** | RK4 + rotation form + full-complex FFT + Hermitian IC — numerics sharing NOTHING with the pinned engine: **R1 determinism bitwise** and **the forward base N_G(0) > 0 on 24/24 cross-method rows (+4.19·10⁻⁴)** — the sign claim is solver-independent; the magnitude agreement is entangled with the decay stage (κ_S 1.165 vs 1.142, slope −2.15 vs −3.31, ε-ratio 0.39 — filed with the №13 decay diagnosis); the shared escape: the forced-stationary protocol |
| **№18** | **The control-constant study** | The b-free measurement: the forward class implies **c\* = N_G(0)/N⁽¹⁾ = 0.0485** against the pinned b = 0.0624; the response identity `r(c) = c/c\*` verified to 4.4·10⁻¹⁶ on a 2001-point grid; the verdict: **r(b) = 1.29 lies INSIDE the conditional interval [+0.72, +2.81]** — b is data-compatible; the selection percentile: **14.6 %** of uniform controls on [0, 3b] fit the data at least as well (the honest "how special is b" number, to be narrowed by the campaign) |
| **№19** | **The forced-stationary protocol (R7, stage 1)** | The pre-registered calibration freezes P_INJECT = **31.64** (rate 6.64·10⁻⁵ per unit time at the pinned 0.1 over 300 draw pairs; target = the pinned-window loss |dE/dt| = 2.102·10⁻²); the run is deterministic (**D1 bitwise**), **W5 holds** (share 0.1735 in band) and the forward base survives on **24/24**; the filed block: the balance overshoots — the forced equilibrium sits at Re_λ ≈ 350–380 with k_η = 24.6 (k_max/k_η = 0.98, dissipation-straddled again), the band slope and C_K leave their bands, and the draw-pair floor does not close the accounting (the u-dependent part of the RK2 deposit dominates at strong forcing) — stage 2 calibrates on the achieved state (a Re-targeted two-point bisection) |
| **№20** | **The forced-stationary protocol, stage 2 (R7)** | The Re-targeted two-point calibration on the achieved state, exactly as №19 registered it: the map Re_λ(P) measured over the registered ladder {10, 31.64, 3.33, 1.11, 0.37} (402.3 / 787.6 / 289.4 / 253.9 / 209.3 — every point mid-relaxation at the 6400-step cap, none equilibrated); the map is not log-linear within the registered 0.10 tolerance (max residual 0.188), so the freeze took the nearest-point rule: **P_STAR = 0.37**; the W-block at the frozen P holds **W5 (0.121)** and the forward base **24/24** (+6.49·10⁻⁶, b-shift 2.07) at Re_λ 209.3, and **files** C1 (dE/dt = −1.17·ε at the cap), C2 (209.3 against [150, 180]), C3 (P_in/ε = −0.17), W4 (−9.62) and W4b (0.11) — the band is not reachable by P-scaling alone at 48³, the held-state Re floor sits above it; the escape is the registered stage 3 (the ν-matched variant) |
| **№21** | **The natural-forcing response study** | The literature-anchored modulation of the №20 stationary protocol: the sun (the one-sided diurnal cycle, T_day/T_LO = 45; Kopp & Lean 2011 for the solar constant), the moon (the M2 tide, T_M2/T_LO = 23.29, NOAA; Munk & Wunsch 1998 for the tidal mixing power), the wind (OU gusts, τ/T_LO = 0.03125, the Garratt drag scale, the Wieringa gust factor) and the water cycle (the evaporation ramp + the precipitation-burst train; the Yu evaporation scale) — the timescale bridge measured from №20's own state (T_LO = 21.83 protocol time units); the base state is №20's trajectory bitwise; the four profiles measure the robustness of the headline claims: forward solar 24/24 · tidal 24/24 · wind 24/24 · water 24/24, share solar 0.028 · tidal 0.029 · wind 0.035 · water 0.029, Re_λ solar 224.5 · tidal 224.3 · wind 202.3 · water 224.1; the slow profiles are sub-period sampled by design (declared), the fast ones (gusts, bursts) resolved; the full-period response is the registered continuation |

</details>

### Era IV — the analytical atlas and the wave device (№22–№26)

The atlas integration (2026-12-14): four pre-registered audit studies over
the pinned protocols (pure functions of the committed data, no DNS, no
tuning) plus the geometric audit of the operator itself — the wave device
on eight lemniscates. Everything below is machine-checked
(`atlas_check.py` — 41/41) and registered in the claims ledger.

| # | Study | Question | Verdict | Protocol |
|---|---|---|---|---|
| **№22** | **The inferential re-audit** | Which standard error does each pooled interval actually use? | ✅ the conventions are identified **bitwise** (№10 = one-stream SE, √k too large; №12/№14 divided by 16 quantities instead of 24 snapshots); with the corrected SE **k = 4 closes: t = 3.2184 > 3.1824**, k = 10/16 tighten to t = 4.85/6.93; the cluster bootstrap is **correct** in leading order (0.86289 = √((k−1)/k) within 0.4 %) — every pinned closure survives and strengthens | 🔒 `p22x` |
| **№23** | **The even-channel decomposition** | What is the Route-A shield as a number? | ✅ even/odd at θ_b = **−5.15·10⁻⁴** (Route B is pure odd to 5 digits); the shield is **quadratic-dominated** (1.23·10⁻³ vs 2.15·10⁻⁴, ratio 5.74); the linearity law predicts 2b/3b; 📋 **filed**: X5 — the sign of E = N3−N2/2 **classifies the field** (gaussian +8.1·10⁻³ vs DNS −5.2·10⁻⁴) | 🔒 `p23x` |
| **№24** | **The turnover universality** | Is the turnover angle the root of a quadratic? | ✅ stage A: analytic roots 0.18667/0.20482/0.23436/0.22334 (mean 0.2123); the **registered DNS prediction s* = 0.4012** awaits the stage-B sweep; 📋 **filed**: T1 (the pinned sweep grid is too coarse) and T2 (the amplitude, not the position, is class-dependent) | 🔒 `p24x` |
| **№25** | **The identifiability budget** | What does the selection percentile measure? | ✅ the exact closed form **2(b−c*)/(3b) = 0.148008**; the honest 1σ **inherits the sampling error of c\*: 0.1832 — 37× the Monte-Carlo band**; the 95 % band [−0.26; +0.43] contains both "b maximally specific" and "b unremarkable"; the budget: 5 % → 121 streams, 1.5 % → 1,343 (≈ 112 h) | 🔒 `p25x` |
| **№26** | **The lemniscate track audit (the wave device)** | Does the b-correction walk the lemniscates exactly under angle jitter and offset? | ✅ **YES — exactly**: the carrier is untouched (3.3·10⁻¹⁶), the helix phase advances by exactly θ (8.9·10⁻¹⁶ rad) on 8 lemniscates + a circle control; the packet holonomy drift = H·sin(Δθ), at θ_b ≤ **0.16 quiver = 0.13 tube half-widths**; jitter bounded (≤ 0.24 quiver, no secular walk-off); the only track-leaving channel is the **axis tilt, bilinear sin θ·sin ε** — the leak = s·a·sin ε within 5.2 %, the radius shrink exponents (1.05, 0.99); the degree-2 Fourier response exact to 2.0·10⁻¹³ — **14/14 gates, bitwise reproducible** | 🔒 `p26x` |

### The arc of the program

**№1** finds that the constants live on two independent routes and only one
of them carries phase information. **№2** proves the rotation `B_θ` talks to
*exactly that* route, at O(b). **№3** quantifies what `b` determines on the
two-route universality curve — the sign, the linearity
`ΔC_s² = b·N⁽¹⁾/(Δ²⟨|S̄|³⟩)` and ~21 % of the synthetic-field deficit — and
falsifies the naive claim "*`b` alone derives `C_s = 0.173`*". **№4** measures
the missing piece on a real cascade: the coherent base `N_G(0)` of turbulence
at a coarse test filter, which the b-shift rivals at O(1). **№5** extends the
measurement along the filter-width axis and turns the resolution limit into a
directed curve. **№6** closes the loop with LES practice: the *dynamic*
Germano-Lilly constant responds to the same single coherence insertion, exact
to 10⁻⁷ on real turbulence. **№7** converts the synthetic headline numbers
into ensemble distributions. **№8** turns the DNS side into a population and
shows the coherent base is *stream-dependent*. **№9** walks the viscosity
ladder, turning the resolution caveat into a directed curve with a price.
**№10** supplies the inferential apparatus — and the program's most important
negative result: the **sign** is resolved, the **magnitude** is not. **№11**
closes the last open axis of the coherence channel and finds it decays with
Δ. **№12–№14** close the magnitude with 10 and 16 draws. **№15** conditions
the response on the flow state, **№16** shows the backscatter draw is a
transient, **№17** survives a numerics swap, and **№18** measures how special
the pinned `b` actually is: data-compatible, 14.6th percentile. **№19–№20**
build the physically representative forced-stationary regime: stage 1
calibrates the injection to the measured loss and files the overshoot;
stage 2 measures the map Re_λ(P) across the registered ladder and settles
that the [150, 180] band is not reachable by P-scaling alone — while the
Route-B share and the forward base hold on both stationary-side states.
**№21** then asks the question the geophysical motivation raises: do the
headline claims survive when the injection is modulated the way the sun,
the moon, the wind and the water cycle modulate it — answered on the
№20 base state, bitwise, with literature-anchored timescales.

### The verification state at a glance

```mermaid
flowchart LR
    subgraph E1["Era I · synthetic"]
        N1["№1 ✅"] --- N2["№2 ✅"] --- N3["№3 ✅"]
    end
    subgraph E2["Era II · DNS measurement"]
        N4["№4 ✅"] --- N5["№5 ✅"] --- N6["№6 ✅"] --- N7["№7 ✅"] --- N8["№8 ✅"] --- N9["№9 ✅"] --- N10["№10 ✅"] --- N11["№11 ✅"]
    end
    subgraph E3["Era III · campaign"]
        N12["№12 📋"] --- N13["№13 📋"] --- N14["№14 ✅"] --- N15["№15 ✅"] --- N16["№16 ✅"] --- N17["№17 📋"] --- N18["№18 ✅"] --- N19["№19 📋"] --- N20["№20 📋"] --- N21["№21 📋"]
    end
    subgraph E4["Era IV · atlas + wave device"]
        N22["№22 ✅"] --- N23["№23 📋"] --- N24["№24 📋"] --- N25["№25 ✅"] --- N26["№26 ✅"]
    end
    E1 --> E2 --> E3 --> E4
```

✅ = all gates pass · 📋 = at least one gate **filed** (documented finding,
never hidden — the protocol stays as it ran)

---

## 🔀 The two routes (where the geometry enters)

| | **Route A** — Lilly flux | **Route B** — Germano a priori |
|---|---|---|
| estimator | `C_s²` from ⟨\|S̄\|³⟩ (amplitude statistics, `κ_S`) | `C_s²` from `−⟨L_ij S̄_ij⟩` (signed third-order correlation) |
| vanishes on random-phase fields | ❌ no | ✅ **yes, identically** |
| response to `B_θ` | only **O(b²)** (even) | **O(b)** (odd) — injected on any field |
| at `θ_b` (synthetic protocol) | ≤ 0.06 % | **21–22 %** (separation ×51–2080; ensemble 0.208 ± 0.011 — №7) |
| at `θ_b` (real cascade, Δ = 4dx) | ≤ 7·10⁻⁵ | **O(1)**: `b·N⁽¹⁾/N_G(0) = 1.08–1.13` |
| filter-width dependence (№5) | flat: κ_S plateau [1.1385, 1.1467] | share grows **0.125 → 0.335** (sharp, Δ/dx 2→6) |
| dynamic procedure (№6) | — | insertion theorem to 1.1·10⁻⁷; shift **O(10)** the base |
| b-sensitivity | 🛡️ *shielded* | ⚡ *the coherence channel* |
| statistical status (№10) | **resolved**: κ_S 95 % CI [1.1198, 1.1618] contains the exact Gaussian 1.1418394 | **sign resolved, magnitude not**: two-stage 95 % CI of N_G(0) = [−1.80·10⁻⁴, +5.48·10⁻⁴] (η²_between = 0.98) |
---

## 🚀 Quick start

> **Requirements:** Python 3.9+ with NumPy (studies) and Matplotlib (figures).
> No network, no environment variables, no tuning. `requirements.txt` is the
> exact pin; `environment.lock.txt` records the producing environment.

<details open>
<summary><b>▶ Run the studies (seconds → hours)</b></summary>

```bash
cd research_b_bridge/code

python3 01_audit_kappa.py              # №1: κ_S audit (seconds)   → p1a_kappa_audit.json
python3 02_b_response_experiment.py    # №2: response calculus     → p2b_b_response.json
python3 03_joint_universality.py       # №3: J1–J4 (~2–3 min)      → p3c_joint_universality.json
python3 04_dns_unified_functional.py   # №4: DNS (~5–7 min)        → p4d_dns_functional.json
python3 05_filter_scaling.py           # №5: filter axis (~4 min)  → p5e_filter_scaling.json
python3 06_dynamic_b_procedure.py      # №6: dynamic theorem (~5 min)
python3 07_ensemble_robustness.py      # №7: ensemble (~6 min)
python3 08_multistream_ensemble.py     # №8: 4 DNS streams (~18 min)
python3 09_viscosity_ladder.py         # №9: viscosity ladder (~30 min)
python3 10_error_budget.py             # №10: error budget (seconds)
python3 11_b_response_filter_axis.py   # №11: b-response axis (~35 min)
python3 12_stream_extension.py         # №12: stream extension (~30 min)
python3 13_resolution_96.py            # №13: 96³ P5b (~45 min; resumable --budget SECONDS)
python3 14_stream_campaign.py          # №14: S11–S16 campaign (~30 min; resumable)
python3 15_state_conditional_r.py      # №15: state-conditional machinery (seconds)
python3 16_backtransfer_state.py       # №16: X2 anatomy (~27 min; resumable)
python3 17_cross_method_check.py       # №17: cross-method solver (~25 min; resumable)
python3 18_control_b_nulls.py          # №18: control constants (seconds)
python3 19_forced_stationary.py        # №19: forced-stationary stage 1 (~10 min)
python3 20_forced_stationary_stage2.py # №20: stage 2 calibration (~85 min; resumable)
python3 21_natural_forcing.py          # №21: natural-forcing response (~2 h; resumable)

# Era IV — the atlas audits (pure functions of the pinned protocols; seconds)
python3 22_inferential_reaudit.py      # №22: the SE re-audit → p22x_inferential_reaudit.json
python3 23_even_channel_decomposition.py  # №23: the even channel → p23x_even_channel.json
python3 24_turnover_universality.py    # №24: the turnover roots → p24x_turnover_universality.json
python3 25_identifiability_budget.py   # №25: the percentile budget → p25x_identifiability_budget.json
python3 26_lemniscate_track.py         # №26: the wave device on the lemniscates (~3 min)
python3 atlas_check.py                 # the atlas machine check: 41/41

python3 make_figures.py                # fig7–20 → ../assets/ (EN+RU); --all for fig1–6
python3 make_fig26.py                  # fig26 → ../assets/ (EN+RU)
python3 make_gifs.py                   # gif1–12 (re-runs the pinned DNS trajectory)
python3 make_gifs_v2.py                # gif13–20 (data-only, seconds)
```

The runners write into `code/` and the Makefile copies the pinned JSONs into
`data/` (`make studies-fast` re-runs №10/№15/№18 and diffs them — they are
bitwise-stable).
</details>

<details>
<summary><b>▶ The fast path: one command</b></summary>

```bash
cd research_b_bridge
make            # = export + manifest + verify  (the fast path)
make test       # the pytest suite (fast, no DNS)
make selftest   # the engine's own 18 checks
make serve      # the web laboratory on http://127.0.0.1:8765
make package    # build the release zip
```
</details>

---

## ⚙️ The engine CLI

The engine is the management and calculation layer above the studies — the
single source of truth for the registry, the gates, the manifest and the
claims ledger:

```bash
cd research_b_bridge/engine

python3 bb_cli.py list        # the study table with the verification state
python3 bb_cli.py verify      # registry + gates + manifest + claims
python3 bb_cli.py claims      # the documentation drift check (docs/CLAIMS.json)
python3 bb_cli.py selftest    # the engine's own verification (18 checks)
python3 bb_cli.py export      # rebuild web/data/bundle.json from the protocols
python3 bb_cli.py manifest --build   # re-pin MANIFEST.sha256 after edits
python3 bb_cli.py calc cs --ck 1.5 --kappa 1.1418394
```

Current state (as verified on the committed tree):

```text
studies: 18/26 pass (8 filed)     gates: 159/186 pass (27 filed)
claims : 151/151 verified           selftest: 18/18 passed
manifest: every file pinned       pytest: 16/16 passed
```

---

## 🌐 The web front-end

A dependency-free **prebuilt React/Vite laboratory** that reads the exported
bundle — open `web/index.html` directly (the bundle ships as `bundle.js` too,
so `file://` works) or serve it:

```bash
cd research_b_bridge/web && python3 -m http.server 8765
# → http://127.0.0.1:8765/index.html
```

| View | What you get |
|---|---|
| **Overview** | the master relation, KPI cards, the 18-step dramaturgy, the two-route table, the claims registry with live re-derivation |
| **3D laboratory** | a real DNS in a web worker (12/16/24/32³ grids), volumetric raycast field, particle advection, three orthogonal slices, live spectrum, a-priori `C_s / N_G / κ_S` table |
| **Studies** | interactive panels for the master relation, spectra, κ_S Monte-Carlo, the Δ-axis, B_θ response, universality, the dynamic procedure, the viscosity ladder, the error budget, streams & interval closure |
| **Protocols** | all 26 studies with their gates and numbers straight from the pinned JSONs |
| **Theory** | all theory documents (EN/RU) with KaTeX |
| **Gallery** | the figures and animations in both label languages |
| **Provenance** | the browser re-computes SHA-256 of every served file and re-resolves 151 claims |

EN/RU switch, dark/light theme, no network, no build step. The TypeScript
source lives in [`web/source/`] (`npm install && npm run dev`);
the shipped build in [`web/assets/`] is what the module serves.

---

## 🎞️ Animation gallery

Forty-two deterministic GIFs ship with the module (20 EN + 20 RU + 2 hero
animations) — every frame is computed from the pinned protocols, never
hand-drawn.

### The hero loop

<div align="center">
  <img src="assets/branding/hero.gif" alt="B·BRIDGE hero — b → phase coherence → transport statistics → (C_K, C_s)" width="100%"/>
</div>

### Era I–III highlights (the v2 layer, gif13–gif20)

| | |
|---|---|
| <img src="assets/gif13_master_dial.gif" width="420"/> | <img src="assets/gif14_selection_rules.gif" width="420"/> |
| *№1 — the master-relation dial: every pinned constant lands on the corrected hub* | *№2 — the odd–even selection rules: O(s) odd channels vs the O(s²) shield* |
| <img src="assets/gif15_route_share_axis.gif" width="420"/> | <img src="assets/gif16_viscosity_ladder.gif" width="420"/> |
| *№5 — Route-B share grows with Δ, C_K-implied collapses 4562 → 6.4* | *№9 — the viscosity ladder: steeper, not Kolmogorov-like* |
| <img src="assets/gif17_error_budget_bars.gif" width="420"/> | <img src="assets/gif18_b_response_axis.gif" width="420"/> |
| *№10 — the honest interval is the wide one; η²_between = 0.98* | *№11 — the b-response along the filter axis: O(1), decaying with Δ* |
| <img src="assets/gif19_interval_closure.gif" width="420"/> | <img src="assets/gif20_cross_method_check.gif" width="420"/> |
| *№12 — ten streams close the interval on N_G(0) (t = 3.96); S5 = the filed finding* | *№17 — the cross-method check: the sign claim survives the numerics swap* |

<details>
<summary><b>🎞️ The v1 layer: gif1–gif12 (click to unfold)</b></summary>

| | |
|---|---|
| <img src="assets/gif1_dns_vorticity.gif" width="420"/> | <img src="assets/gif2_b_rotation.gif" width="420"/> |
| *№4 — the 24 snapshots of the sampled slowly decaying window, |ω| mid-plane* | *№2 — B_θ morphing a DNS snapshot with the live Germano numerator* |
| <img src="assets/gif3_filter_blur.gif" width="420"/> | <img src="assets/gif4_universality_curve.gif" width="420"/> |
| *№5 — a Gaussian test filter widening, with the measured κ_S(Δ) trace* | *№3 — the two-route curve building point by point over the pinned sweep* |
| <img src="assets/gif5_ensemble_buildup.gif" width="420"/> | <img src="assets/gif6_dynamic_procedure.gif" width="420"/> |
| *№7 — the 16 realizations appearing with the running pooled mean* | *№6 — C_dyn²(s) vs the insertion theorem; the backscatter base* |
| <img src="assets/gif7_resolution96.gif" width="420"/> | <img src="assets/gif8_campaign_buildup.gif" width="420"/> |
| *№13 — the 96³ resolution corner reached (W2/W3)* | *№14 — the S11–S16 campaign tightening the interval* |
| <img src="assets/gif9_conditional_forest.gif" width="420"/> | <img src="assets/gif10_backtransfer_duel.gif" width="420"/> |
| *№15 — the state-conditional forest plot* | *№16 — the X2 backscatter duel: transient, not attractor* |
| <img src="assets/gif11_backtransfer_spectra.gif" width="420"/> | <img src="assets/gif12_control_b_sweep.gif" width="420"/> |
| *№16 — spectra across the backtransfer window* | *№18 — the control-constant sweep around b* |

</details>

> Russian-labelled twins of every animation live in [`assets/ru/`].

---

## 🖼️ Figure gallery

<details open>
<summary><b>📊 The core figures (fig1–fig20, PNG + SVG, EN + RU)</b></summary>

| | |
|---|---|
| ![selection rules](assets/fig1_selection_rules.svg) | ![universality curve](assets/fig2_universality_curve.svg) |
| *The odd–even selection rules: Route B injected linearly, Route A shielded (№2)* | *The two-route universality curve with the balance angle outside the window (№3)* |
| ![separation theorem](assets/fig3_separation_theorem.svg) | ![DNS ensemble](assets/fig4_dns_ensemble.svg) |
| *The separation theorem on synthetic fields and on the real cascade (№3 + №4)* | *The DNS ensemble: forward base numerator, O(1) b-shift (№4)* |
| ![linear collapse](assets/fig5_dns_linear_collapse.svg) | ![curve position](assets/fig6_curve_position_dns.svg) |
| *The linear-response collapse on four DNS snapshots to 4·10⁻⁵ (№4)* | *The curve position at Δ = 4dx: Route B measured vs Route A prior (№4)* |
| ![filter scaling](assets/fig7_filter_scaling.svg) | ![dynamic b-procedure](assets/fig8_dynamic_b_procedure.svg) |
| *The filter-width axis: Route B grows with Δ, the gap closes monotonically (№5)* | *The dynamic constant: backscatter on 21/24, the insertion theorem to 1.1·10⁻⁷ (№6)* |
| ![ensemble robustness](assets/fig9_ensemble_robustness.svg) | ![multistream](assets/fig10_multistream.svg) |
| *The ensemble form: 16/16 in band, one universal c₃ across 16 realizations (№7)* | *The between-run ensemble: 96/96 forward across four streams (№8)* |
| ![viscosity ladder](assets/fig11_viscosity_ladder.svg) | ![error budget](assets/fig12_error_budget.svg) |
| *The viscosity ladder: steeper, not Kolmogorov-like; the directed curve (№9)* | *The statistical error budget: the honest interval is ~5× wider (№10)* |
| ![b-response axis](assets/fig13_b_response_axis.svg) | ![CI closure](assets/fig14_ci_closure.svg) |
| *The b-response along the filter-width axis: O(1) at every resolved width (№11)* | *The interval closure at k = 10 — the magnitude finally excludes zero (№12)* |
| ![resolution 96](assets/fig15_resolution_96.svg) | ![stream campaign](assets/fig16_stream_campaign.svg) |
| *The 96³ cascade: the resolution corner, the decay diagnosis (№13)* | *The k = 16 campaign: t = 5.66, 15/16 forward (№14)* |
| ![state conditional](assets/fig17_state_conditional_r.svg) | ![backtransfer](assets/fig18_backtransfer_state.svg) |
| *The state-conditional response ratio: the forward class excludes zero (№15)* | *The X2 anatomy: the backscatter state returns forward (№16)* |
| ![cross method](assets/fig19_cross_method.svg) | ![control b](assets/fig20_control_b.svg) |
| *The cross-method check: the sign claim survives the numerics swap (№17)* | *The control-constant study: b is data-compatible, percentile 14.6 (№18)* |

</details>

---

## 🔬 Verification

Every study carries its gates in the master-laboratory style: an independent
formula, a threshold, a source. A gate that cannot be computed fails honestly.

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
[PASS] X1/X3 interval closure at k = 10 (№12)  t = 3.96  [FILED] X2 draw-dependent sign (№12)  S5: forward 0/24 — the finding, on record
[PASS] B0/D1/W5 forced-stationary stage 1 (№19)  share 0.1735  [FILED] B1/B2/B4/W4/W4b (№19)  the balance overshoots; the escape registered
[PASS] C0/D1/W5 stage 2 (№20)  share 0.121 at Re 209.3  [FILED] C1/C2/C3/W4/W4b (№20)  the band unreachable by P-scaling; the map on record
[PASS] N0–N3/N5–N8 natural forcing (№21)  4 profiles  [FILED] N4 (№21)  the share band's lower edge meets the P-floor state
[PASS] X4/X5 seed & LOO stability (№12)  1.0 %; 0.35–1.77  [PASS] claims: every README number   125 re-derived  [PASS] engine self-tests   18/18
```

\* **G1 is environment-bound.** The pinned protocol reproduces the №4
ensemble bit-for-bit in the environment that produced it; re-run in another
environment the same gate deviates by 8.5·10⁻¹⁴ (machine precision) and is
recorded as a **first-design failure** in №11's `first_design_record`, not as
a broken protocol. The evidence is kept as
`data/p5e_filter_scaling_rerun_2026-12-11.json`.

<details>
<summary><b>📉 The gate ledger in numbers (125/149 pass, 24 filed)</b></summary>

| Study | Gates | Status |
|---|---|---|
| №1 κ_S audit | benchmark + reference point | ✅ PASS |
| №2 response calculus | T1–T5, four field/radii blocks | ✅ PASS |
| №3 joint universality | J1–J4 | ✅ PASS |
| №4 DNS functional | T-D0…T-D4 | ✅ PASS |
| №5 filter scaling | G1–G4 | ✅ PASS (G1 environment-qualified) |
| №6 dynamic procedure | T-6A…T-6C | ✅ PASS |
| №7 ensemble robustness | G1–G5 | ✅ PASS |
| №8 between-run ensemble | S1–S4 | ✅ PASS |
| №9 viscosity ladder | V1–V3 | ✅ PASS |
| №10 error budget | E1–E6 | ✅ PASS |
| №11 filter-axis b-response | K1–K6 | ✅ PASS (K1 machine-precision) |
| №12 stream extension | X0, X1, X3, X4, X5 | ✅ PASS · 📋 X2 filed |
| №13 resolution 96 | W0, W2, W3 | ✅ PASS · 📋 W1, W4, W4b, W5 filed |
| №14 stream campaign | 7/7 gates | ✅ PASS |
| №15 state-conditional r | 5/5 gates | ✅ PASS |
| №16 backtransfer anatomy | 5/5 gates | ✅ PASS |
| №17 cross-method | R1, R5 | ✅ PASS · 📋 R2, R3, R4, R6 filed |
| №18 control constants | 4/4 gates | ✅ PASS |
| №19 forced-stationary (R7 stage 1) | B0, W5, D1 | ✅ PASS · 📋 B1, B2, B4, W4, W4b filed |
| №20 forced-stationary stage 2 | C0, W5, D1 | ✅ PASS · 📋 C1, C2, C3, W4, W4b filed |
| №21 natural-forcing response | N0–N3, N5–N8 per profile | ✅ PASS · 📋 N4 filed (the share band meets the P-floor state) |

</details>

**The negative result that matters most.** №10 shows that at 48³ with four
forcing streams the *magnitude* of the coherent base is not inferentially
determined: the two-stage 95 % interval of `N_G(0)` is **[−1.80·10⁻⁴,
+5.48·10⁻⁴]** (it includes zero), while the *sign* is resolved (96/96
snapshots, 100 % of 4000 bootstrap replicates, all four leave-one-stream-out
subsets positive). Every coherence-side number of this module must therefore
be quoted as a sign statement plus an interval, never as a bare value.
№12–№14 then close the magnitude with more draws — the closure is a
*population* result, not a bigger computer.

---

## 📊 Module statistics

Real numbers, counted on the committed tree (not aspirational):

| Layer | Count | Detail |
|---|---|---|
| 🐍 Study code (`code/*.py`) | **27 files · 13,995 LOC** | 21 studies + pinned engine copies + 3 figure/GIF layers |
| ⚙️ Engine (`engine/*.py`) | **7 modules · 1,963 LOC** | core, registry, claims, export, manifest, CLI, selftest |
| 🧮 Lean 4 core (`verification/lean4`) | **352 theorems · 15 modules · 6,855 lines** | kernel-checked against Mathlib; 0 `sorry`, 0 `admit`, 0 project axioms |
| 🧪 Tests (`tests/`) | **8 test files (+conftest) · 17 tests** | registry schema, engine core, claims ledger, manifest integrity, figure determinism, №15 machinery, t-quantile |
| 📜 Theory (`theory/`) | **38 documents** | 21 EN + 15 RU study docs, 3,843 lines (EN incl. README) |
| 📋 Pinned protocols (`data/`) | **22 JSON** | 21 studies + 1 environment-rerun audit |
| 🖼️ Figures (`assets/`) | **80 files** | 20 studies × PNG+SVG × EN+RU |
| 🎞️ Animations | **42 GIFs** | 20 EN + 20 RU study GIFs + 2 hero loops |
| 🌐 Web laboratory (`web/`) | **438 files · 67.7 MB** | prebuilt React/Vite + KaTeX + figures + TS source |
| 📚 Docs (`docs/`) | **15 files** | guides, audits, claims ledger, glossary, roadmap, FAQ, the state snapshot |
| 🔒 Manifest (`MANIFEST.sha256`) | **every file pinned** | `sha256sum -c MANIFEST.sha256` verifies the whole folder |

---

## 🧵 The folder map

```mermaid
flowchart TD
    ROOT["research_b_bridge/"] --> CODE["📁 code/<br/>21 studies + figures/GIF layers<br/>27 py · 14.0k LOC"]
    ROOT --> THEORY["📁 theory/<br/>22 EN + 16 RU documents"]
    ROOT --> DATA["📁 data/<br/>22 pinned protocols"]
    ROOT --> ASSETS["📁 assets/<br/>80 figures · 42 GIFs<br/>📁 branding/"]
    ROOT --> ENGINE["📁 engine/<br/>7 modules · the checks"]
    ROOT --> WEB["📁 web/<br/>the React/Vite laboratory<br/>+ 📁 source/ (TypeScript)"]
    ROOT --> DOCS["📁 docs/<br/>15 files: audits, claims,<br/>guides, roadmap, FAQ, snapshot"]
    ROOT --> TESTS["📁 tests/<br/>8 pytest files"]
    ROOT --> TOOLS["📁 tools/<br/>JHTDB comparator"]
    ROOT --> PUSH["📁 push_packages/<br/>the preserved push machinery"]
    CODE -->|"produces"| DATA
    DATA -->|"feeds"| ENGINE
    DATA -->|"feeds"| ASSETS
    DATA -->|"feeds"| WEB
    ENGINE -->|"checks"| DOCS
```
---

## 🥧 The gate ledger as a picture

```mermaid
pie title 149 verification gates across the 21 studies
    "PASS (125)" : 125
    "FILED — documented findings (24)" : 24
```

| Outcome | Count | Studies involved |
|---|---|---|
| ✅ **PASS** | 125 | №1–№11 fully; №12 (X0/X1/X3/X4/X5), №13 (W0/W2/W3), №14 (7/7), №15 (5/5), №16 (5/5), №17 (R1/R5), №18 (4/4), №19 (B0/W5/D1), №20 (C0/W5/D1), №21 (N0–N3, N5–N8 per profile) |
| 📋 **FILED** | 24 | №12 X2 · №13 W1/W4/W4b/W5 · №17 R2/R3/R4/R6 · №19 B1/B2/B4/W4/W4b · №20 C1/C2/C3/W4/W4b · №21 N4 |

A filed gate is not a sweep-under-the-rug: it is a **measured deviation with
a structural diagnosis**, recorded in the protocol's `filed_finding` block,
kept in `all_pass = false` for the whole world to see, and given an escape
route on the roadmap.

---

## ⏱️ The program timeline

```mermaid
gantt
    title The b-bridge program (2026)
    dateFormat  YYYY-MM-DD
    axisFormat  %b %d
    section synthetic track
    No.1 kappa_S audit            :done, n1, 2026-12-10, 1d
    No.2 B_theta response         :done, n2, 2026-12-10, 1d
    No.3 joint universality       :done, n3, 2026-12-10, 1d
    section DNS measurement
    No.4 unified functional       :done, n4, 2026-12-10, 1d
    No.5 filter scaling           :done, n5, 2026-12-10, 1d
    No.6 dynamic procedure        :done, n6, 2026-12-10, 1d
    No.7 ensemble robustness      :done, n7, 2026-12-11, 1d
    No.8 multistream ensemble     :done, n8, 2026-12-11, 1d
    No.9 viscosity ladder         :done, n9, 2026-12-11, 1d
    No.10 error budget            :done, n10, 2026-12-11, 1d
    No.11 b-response filter axis  :done, n11, 2026-12-11, 1d
    section the campaign
    No.12 stream extension        :done, n12, 2026-12-11, 1d
    No.13 resolution 96           :done, n13, 2026-12-11, 1d
    No.14 stream campaign         :done, n14, 2026-12-11, 1d
    No.15 state-conditional r     :done, n15, 2026-12-11, 1d
    No.16 backtransfer anatomy    :done, n16, 2026-12-11, 1d
    No.17 cross-method check      :done, n17, 2026-12-11, 1d
    No.18 control constants       :done, n18, 2026-12-11, 1d
    No.19 forced-stationary s1    :done, n19, 2026-12-12, 1d
    No.20 forced-stationary s2    :done, n20, 2026-12-12, 1d
    No.21 natural forcing         :done, n21, 2026-12-12, 1d
    section audits
    the 2026-12-11 audit          :crit, a1, 2026-12-11, 1d
    the 2026-12-12 addendum       :crit, a2, 2026-12-12, 1d
```

---

## 🗂️ Where each study lives on the web

Every study has a dedicated view in the laboratory, a theory document, a
pinned protocol and its figure/animation set:

| Study | Theory | Protocol | Figure | Animation | Web view |
|---|---|---|---|---|---|
| №1 κ_S audit | [`theory/01…`](theory/01_cs_moment_closure_audit.md) | `p1a` | fig1 | gif13 | Overview · Studies |
| №2 B_θ response | [`theory/02…`](theory/02_b_theta_response.md) | `p2b` | fig1 | gif2, gif14 | Studies → response |
| №3 joint universality | [`theory/03…`](theory/03_joint_universality.md) | `p3c` | fig2, fig3 | gif4 | Studies → universality |
| №4 DNS functional | [`theory/04…`](theory/04_dns_unified_functional.md) | `p4d` | fig4, fig5, fig6 | gif1 | Studies → DNS |
| №5 filter scaling | [`theory/05…`](theory/05_filter_scaling.md) | `p5e` | fig7 | gif3, gif15 | Studies → Δ-axis |
| №6 dynamic procedure | [`theory/06…`](theory/06_dynamic_b_procedure.md) | `p6f` | fig8 | gif6 | Studies → dynamic |
| №7 ensemble robustness | [`theory/07…`](theory/07_ensemble_robustness.md) | `p7g` | fig9 | gif5 | Studies → ensemble |
| №8 multistream | [`theory/08…`](theory/08_multistream_ensemble.md) | `p8h` | fig10 | — | Studies → streams |
| №9 viscosity ladder | [`theory/09…`](theory/09_viscosity_ladder.md) | `p9i` | fig11 | gif16 | Studies → ladder |
| №10 error budget | [`theory/10…`](theory/10_error_budget.md) | `p10j` | fig12 | gif17 | Studies → budget |
| №11 filter-axis b-response | [`theory/11…`](theory/11_b_response_filter_axis.md) | `p11k` | fig13 | gif18 | Studies → Δ-axis |
| №12 stream extension | [`theory/12…`](theory/12_stream_extension.md) | `p12l` | fig14 | gif19 | Streams & closure |
| №13 resolution 96 | [`theory/13…`](theory/13_resolution_96.md) | `p13m` | fig15 | gif7 | Studies → resolution |
| №14 stream campaign | [`theory/14…`](theory/14_stream_campaign.md) | `p14n` | fig16 | gif8 | Streams & closure |
| №15 state-conditional r | [`theory/15…`](theory/15_state_conditional_r.md) | `p15o` | fig17 | gif9 | Studies → conditional |
| №16 backtransfer | [`theory/16…`](theory/16_backtransfer_state.md) | `p16p` | fig18 | gif10, gif11 | Studies → X2 |
| №17 cross-method | [`theory/17…`](theory/17_cross_method_check.md) | `p17q` | fig19 | gif20 | Studies → cross-method |
| №18 control constants | [`theory/18…`](theory/18_control_b_nulls.md) | `p18r` | fig20 | gif12 | Overview |
| №19 forced-stationary (R7 s1) | [`theory/19…`](theory/19_forced_stationary.md) | `p19s` | — | — | Studies → forced-stationary |
| №20 forced-stationary (R7 s2) | [`theory/20…`](theory/20_forced_stationary_stage2.md) | `p20t` | — | — | Studies → forced-stationary |
| №21 natural-forcing response | [`theory/21…`](theory/21_natural_forcing.md) | `p21u` | — | — | Studies → natural forcing |

---

## 🔁 How this README is verified

You are reading a document that cannot quietly rot:

1. **The claims ledger** — every headline number above is registered in
   `docs/CLAIMS.json` with its protocol, JSON pointer, printed value and
   tolerance. `python3 engine/bb_cli.py claims` recomputes all 125 from the
   pinned JSONs: **125/125 verified, 0 drifted**.
2. **The manifest** — `MANIFEST.sha256` pins every file in the folder,
   including this README. `sha256sum -c MANIFEST.sha256` fails the moment
   anything changes unnoticed.
3. **The registry** — `bb verify` re-checks every protocol against its
   schema and re-evaluates every gate against the thresholds inside it.
4. **pytest** — the 17 tests recompute the engine's formulas independently
   (registry schema, claims ledger, manifest integrity, figure
   determinism, the №15 machinery, the t-quantile implementation).
5. **The figure/GIF determinism test** — the figure layer is asserted to be
   a pure function of the pinned protocols.

```bash
# verify everything yourself, right now:
cd research_b_bridge
sha256sum -c MANIFEST.sha256 && (cd engine && python3 bb_cli.py verify claims selftest) && python3 -m pytest tests -q
```

---

## 🧪 Provenance & honesty

* **Pinned, not tuned.** Every study runs on fixed seeds (20261210 for the
  synthetic track, 424242 for the DNS) and fixed grids; the protocols lock
  the code by SHA-256. `make_figures.py` and `make_gifs*.py` read only the
  pinned JSONs and re-assert `b = 1/(4π+2√3)` against all of them at startup.
* **The reproducibility finding (T-D0).** The shipped `p4_run.log` of the
  master track is *not* reproducible from the committed `p4_dns_les.py`
  (its output path names a build-tree copy whose code differs). The mismatch
  is documented in the protocol (`T-D0_log_mismatch`), not hidden; the
  committed №4 protocol itself is bitwise deterministic
  (replay-vs-replay = 0.0e+00) and is the canonical trajectory for this
  research.
* **Bitwise re-runs, verified.** The fast studies were re-executed from the
  committed tree: №10 and №15 reproduce the pinned protocols **bitwise
  (byte-identical JSON)**; №18 was re-run against the current p15o
  (2026-12-12, audit A3 closed) — all 50 measured values reproduce bitwise
  and the recorded input hash now matches the committed file, with the
  provenance chain test-locked (`tests/test_provenance_chain.py`) — see the
  audit addendum
  [`docs/AUDIT_2026-12-12.md`](docs/AUDIT_2026-12-12.md).
* **The environment qualifier (a v3 finding).** Bitwise reproduction is a
  statement about *one* numerical environment. Re-running №5's G1 gate in a
  different FFT implementation deviates at machine precision
  (**8.5·10⁻¹⁴** — fails the bitwise criterion, passes machine precision).
  The rerun protocol is kept as `data/p5e_filter_scaling_rerun_2026-12-11.json`;
  the pinned protocol is unchanged. The same deviation appears in №11's K1
  gate, which is why that gate is registered as *machine-precision
  reproduction* and why the bitwise claim is always stated with its
  environment qualifier. (The v3 audit document was removed from the tree by
  the author's decision; the underlying records live in the pinned
  protocols' `first_design_record` entries and in `docs/AUDIT_2026-12-12.md`.)
* **The resolution limit is a statement, not a failure.** At 48³ the fitted
  band 4–9 sits at k·η = 0.21–0.47 with slope −3.35 — there is no inertial
  range, so the 5/3-based Route A is ill-posed on this run. Route B's side
  of the curve position is measured and stands; the fix is the P5b 96³
  resolution (executed as №13) with this experiment unchanged.
* **Known caveats are documented where they belong**: the even s²-channel of
  the Germano numerator is reproduced only at the 25–65 % level on the fixed
  synthetic protocol fields (realization-level quantity; no theorem relies on
  it) — quantified as an ensemble distribution by №7 (median 0.66, spread
  [0.10, 2.59], subdominance median 0.033); the DNS κ_S(Δ = 4dx) near-Gaussian
  value is consistent with №1 §4 — and №5 measured the whole plateau.
* **The dynamic constant is reported unclamped** (№6): the raw
  Germano-Lilly coefficient is negative on 21/24 snapshots at this
  resolution — backscatter detection, the repo's convention — and the
  b-shift is measured against that honest base, not a clamped one.
* **Gate corrections are on the record** (the v3 audit, removed from the
  tree by the author's decision; see also `docs/AUDIT_2026-12-12.md`): two v2
  gate sets were corrected after first-design failures to the documented
  conventions of №2/№3/№4; the failed first runs and the reasons are part of
  the audit trail — nothing was tuned to pass.
* **The documentation cannot drift from the data.** Every headline number
  printed in this README is registered in `docs/CLAIMS.json` with the
  protocol it comes from, the JSON pointer inside that protocol, the value
  *as printed* and the tolerance; `bb claims` recomputes all of them and
  reports the deviation (**125/125 verified**). The gate was designed for
  exactly the failure mode this module is exposed to.
* **The engine is tested against the protocols, not against itself.** The
  self-tests recompute the master relation, the Gaussian benchmark, the
  two-stage interval and the ANOVA decomposition from the pinned JSON and
  compare them with the values the studies recorded; the registry check
  fails if any protocol drifts from its schema or any gate turns false.

---

## 🧭 Repository placement

This folder is the **b-bridge sibling of
[`research_predictability`](https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_predictability)**:
dropped into `research_col_smar/` it lands as a self-contained theory module
on `main`.

The *canonical research track* of these studies lives at
`research_col_smar/code/python/` on the branch chain
`research/no2-b-response` → `research/no3-joint-universality` →
`research/no4-dns-functional`; the code files in `code/` are byte-identical
copies of the branch files, and `push_packages/` preserves the original
per-study push machinery (script, PR template, manifest).

### Landing checklist

```bash
# 1. copy the folder into research_col_smar/
cp -r research_b_bridge  path/to/repo/research_col_smar/

# 2. verify the integrity of every file
cd path/to/repo/research_col_smar/research_b_bridge
sha256sum -c MANIFEST.sha256

# 3. run the fast verification
make            # export + manifest + verify
make test       # pytest
make selftest   # the engine's own 18 checks

# 4. commit
git add research_col_smar/research_b_bridge && git commit -m "b-bridge: land the v4 module"
```

The root-integration landing patches (the CI workflow, the `pyproject.toml`
patch) were removed from the tree by the author's decision; the module
lives at `research_col_smar/research_b_bridge/` and runs self-contained
(the commands above).

---

## 🗺️ Roadmap snapshot

The full open-axis ledger lives in [`docs/ROADMAP.md`](docs/ROADMAP.md),
ordered by value ÷ cost. R1–R3, R5 and R6 are executed (№8, №11, №13–№15);
R7 stage 1 (№19) and stage 2 (№20) are executed — the stage-2 verdict: the
[150, 180] band is not reachable by P-scaling alone at 48³. The top of the
queue:

```mermaid
flowchart TD
    R7S3["① the ν-matched forced-stationary variant<br/>(R7 stage 3: move Re by ν at held stationarity)"] --> R8["② the k = 30/50 sampling plan<br/>(№15: half-width → 3.5·10⁻⁵; the driver is parameterized)"]
    R8 --> R9["③ the full-period solar/tidal response<br/>(№21's registered continuation)"]
    R9 --> R10["④ the JHTDB cross-validation<br/>(tools/jhtdb_compare.py)"]
```

| Axis | Study that opened it | The escape |
|---|---|---|
| the Re band at held stationarity | №19/№20 (the forced equilibrium floor) | stage 3: the ν-matched variant |
| the conditional sampling plan | №15 | k = 30/50 → half-width 3.5·10⁻⁵ |
| the selection percentile | №18 | the campaign narrows 14.6 % |
| the backscatter census | №12/№15 (p̂ = 0.10) | more draws → Clopper–Pearson narrows |
| the even-channel scatter | №7 (median 0.66) | the forced-stationary protocol (R4, re-scoped to R7) |
| the share band at the P-floor state | №21 (N4 filed) | the share band re-scoped per state class |

---

## ❓ FAQ

<details>
<summary><b>Is `b` a free parameter that was fitted?</b></summary>
No. `b = 1/(4π + 2√3)` is a geometric constant fixed before the program
started; every protocol re-asserts it at startup and locks its value into the
JSON. №18 is the study that asks the opposite question — *is the pinned `b`
selected by the data?* — and answers: data-compatible (r(b) = 1.29 inside the
conditional interval), 14.6th percentile among uniform controls.
</details>

<details>
<summary><b>Why does the README keep saying "sign resolved, magnitude not"?</b></summary>
Because that is the honest state of the inference at k = 4 (№10). The
magnitude closed at k = 10 (№12) and tightened at k = 16 (№14); the README
quotes both so the reader sees the actual inferential history, not a
post-hoc summary.
</details>

<details>
<summary><b>Can I re-run everything?</b></summary>
Yes. `make studies` re-runs the whole ladder (hours); the fast studies are
bitwise-stable, the DNS studies are bitwise-deterministic in the producing
environment and machine-precision-stable elsewhere (the environment
qualifier). №13–№14, №16–№17 are resumable via `--budget SECONDS`.
</details>

<details>
<summary><b>Where do I read the numbers without trusting this README?</b></summary>
`data/*.json` (the pinned protocols), `docs/CLAIMS.json` (every printed
number with its pointer and tolerance), `python3 engine/bb_cli.py claims`
(the live re-derivation), and the browser laboratory's Provenance view
(which re-computes SHA-256 and re-resolves all 125 claims client-side).
</details>

<details>
<summary><b>Why are the study files byte-frozen?</b></summary>
Each protocol records the SHA-256 of the exact file that produced it.
Editing a study file would silently break that chain, so fixes to the pinned
code require a re-run and a new protocol — the audit trail documents the two
historical cases where that happened (`first_design_record` in №11 and №12).
</details>

---

## 📚 Documentation map

| Document | What it is | RU twin |
|---|---|---|
| [`docs/NUMBERS_GUIDE.md`](docs/NUMBERS_GUIDE.md) | how to read, interpret and verify every number in the module | [`NUMBERS_GUIDE_RU.md`](docs/NUMBERS_GUIDE_RU.md) |
| [`docs/AUDIT_2026-12-12.md`](docs/AUDIT_2026-12-12.md) | the maintenance audit addendum: manifest rebuild, re-run verification, input-hash finding | — |
| [`docs/CLAIMS.json`](docs/CLAIMS.json) | the claims ledger — 125 printed numbers, machine-checked | — |
| [`docs/GLOSSARY.md`](docs/GLOSSARY.md) | every symbol, defined once | — |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | the open axes, ordered by value ÷ cost | — |
| [`docs/FAQ.md`](docs/FAQ.md) | the module's FAQ | — |
| [`docs/DERIVATIONS.md`](docs/DERIVATIONS.md) | the derivations behind the theorems | — |
| [`docs/ENVIRONMENT_PINNING.md`](docs/ENVIRONMENT_PINNING.md) | how the producing environment is pinned and qualified | — |

---

## 📖 Citation

See the root repository `CITATION.cff`, or the module's own
[`CITATION.cff`](CITATION.cff) :

```bibtex
@misc{bbridge2026,
  title       = {research\_b\_bridge — the phase-coherence b-bridge research track (v5)},
  author      = {wild8highlander},
  year        = {2026},
  version     = {5.0.0},
  url         = {https://github.com/wild8highlander/navier-stokes-b},
  note        = {Twenty-one pinned studies (No.1--21) from the moment-closure audit
                 to the forced-stationary calibration and the natural-forcing
                 response, with a claims ledger re-deriving every printed number
                 from the pinned protocols}
}
```

For the theory, cite the twenty-one documents in [`theory/`]: the κ_S
closure audit, the B_θ response theory, the joint universality theorem, the
DNS measurement of the unified functional, the filter-width scaling, the
dynamic-procedure insertion theorem, the ensemble robustness study, the
campaign papers №8–№18, the forced-stationary ladder №19–№20 and the
natural-forcing response №21 (b-bridge Research №1–21), 2026.

---

## 🌌 Elsewhere in the program

`research_b_bridge` does not float alone — it is one layer of the
[navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b)
program:

| Folder | What it holds | Relation to b-bridge |
|---|---|---|
| [`research_col_smar/code/python/`] | the canonical research track of the b-bridge studies | the byte-identical origin of `code/` (the branch chain) |
| [`research_col_smar/research_predictability/`] | the sibling theory module | the placement pattern this folder follows |
| [`monograph/`] | the program monograph | cites the b-bridge results |
| [`papers/`] | the paper drafts | the κ_S-corrected master relation |
| [`verification/`] | the root verification layer | the master-laboratory gate style this module inherits |
| [`site/`] | the program site | links the b-bridge laboratory |
| [`assets/`] | the program-level branding | the parent visual language |
| [`CITATION.cff`](../../CITATION.cff) | the root citation file | the module has its own twin |

---

## 🛡️ License

`research_b_bridge` is part of the
[navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b)
repository and is distributed under the repository license
**IPL-RP-1.0** (Individual Proprietary License — Research Papers).
See [`LICENSE.md`](../../LICENSE.md) / [`LICENSE.ru.md`](../../LICENSE.ru.md)
/ [`LICENSE.zh.md`](../../LICENSE.zh.md) at the repository root; nothing in
this module changes the license of the parent repository.

---

<div align="center">

**🧭 Module navigation**

[`code/`] · [`theory/`] · [`data/`] · [`assets/`] · [`engine/`] · [`web/`] · [`docs/`] · [`tests/`] · [`tools/`] · [`push_packages/`]

*Built in the KASKAD-LAB style: one geometric constant, two routes,
twenty-one studies, zero tuning.*

</div>
