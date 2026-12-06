<div align="center">

# ⚒ forge/ — P7 METHODFORGE: the lab's method engine

### **GENA: 5 generative operations → 14 registered methods F01–F14 → 16 gates V43–V58**

`v2.0.0-forge` · tasks T30–T33 · layers **ROST-FORGE · MERA-FORGE · ANTIGRAD-FORGE** · full protocol in `methodforge_protocol.json`

[![gates](https://img.shields.io/badge/full_mode_16%2F16_PASS-3FB950?style=flat-square)](#gates)
[![fast](https://img.shields.io/badge/fast_13_PASS_·_3_SKIP_(DNS)-8957E5?style=flat-square)](#-cli)
[![methods](https://img.shields.io/badge/methods_F01–F14-14-0969DA?style=flat-square)](#methods)

[⬅ Lab README](../README.md) · [📜 forge theory (RU/EN)](../docs/README.md)

</div>

---

## 🧭 What's here

P7 — **the machine that generates new registered methods** from the P6 theory
(b-cascade predictability: ROST / MERA / ANTIGRAD). The discipline is ported from
the TRX-13 v2.0.0 Extended Edition study (the TRIVORTEX program):

| TRX-13 principle | how it works here |
|---|---|
| "A single number is a measurement; a scan is a theory" | every method is certified on a dense grid with a band committed **before** the recorded run |
| "The mechanism is verified by switching it off" | every causal register has an **off-test**: the neutral switch position must kill the effect |
| "A dense grid for the point law" | the DENSIFY operation: a point law becomes a 1e-12-class dense-grid identity |
| "Two-register honesty" | the practical register (what couples the operations) is separated from the fundamental one (what allows chaos) |
| "The registration audit" | refuted drafts are cited (see F11 — the recheck history), not deleted |

Since 2026-12-05 (v1.0.0-unified) P7 lives **inside** the `triad_lab/` laboratory;
the folder is wired into the lab's gates automatically (gates L13 and L26 locate it
via `triad_lab.bridges.find_p7()`).

---

## ⚙️ CLI

| command | what it does |
|---|---|
| `python3 p7_methodforge.py --self-test` | **full run: 16/16 gates PASS** (including the twin-DNS layer) |
| `python3 p7_methodforge.py --self-test --fast` | without the DNS layer: **13 PASS / 3 SKIP** (≈ 1 s) — exactly what lab gate L13 runs |
| `python3 p7_methodforge.py --task all` | T30–T33 reports (console) |
| `python3 p7_methodforge.py --task 30` | ROST-FORGE: barrier spectroscopy + Π(k) |
| `python3 p7_methodforge.py --task 31` | MERA-FORGE: controller + quality axis + CAPE drift |
| `python3 p7_methodforge.py --task 32` | ANTIGRAD-FORGE: seeding tax + likelihood-family sweep |
| `python3 p7_methodforge.py --self-test --protocol methodforge_protocol.json` | verify/write the JSON protocol |

Dependencies: python stdlib; numpy accelerates the DNS layer and is detected honestly at runtime
(without numpy the DNS gates report an honest SKIP). The module imports the P6 engines from
`p6_predictability.py` (in this repository: `research_predictability/code/`) and deliberately
does **not** import anything from master_col_smar.py.

---

## 🔬 GENA — five generative operations

| operation | formal action | example methods |
|---|---|---|
| **O1 LIMIT** | push a law to a degenerate limit; *how* it dies is the registered check | F03 (Π→0 at the barrier and at k→0), F09 (exact proportionality), F10 |
| **O2 OFF-TEST** | find the causal knob of the effect; the neutral position must kill the effect | F05 (seed above the barrier), F08 (frozen feedback), F13 (LR = 1) |
| **O3 DENSIFY** | point law → dense-grid identity with a tight band (1e-12) | F01 (the 1/4, −3/4 exponents on a 12×12 grid), F02 (Π at 64 points), F04, F09 |
| **O4 COUPLE** | glue two engines into one value chain; monotonicity of the chain shape is a new law | F06 (two registers), F07 (diagnostics+control), F11 (MERA×ANTIGRAD), F14 (three axes) |
| **O5 CONVEXIFY** | take a first-order law under heterogeneity; the Jensen gap is a new monotone law with a closed form | F10 (the CAPE Hessian), F12 (the seeding tax) |

The GENA census (meta-gate **V44**): every operation carries ≥ 2 methods. The census:
O1 = {F01, F03, F09, F10} · O2 = {F05, F08, F13} · O3 = {F01, F02, F04, F09} ·
O4 = {F06, F07, F11, F14} · O5 = {F10, F12}.

---

<a id="methods"></a>

## 📋 Methods F01–F14 (the registry is declared, gates V45–V58 verify)

### The ROST-FORGE layer (T30) — error dynamics

| method | formula | band | gate |
|---|---|---|---|
| **F01** barrier spectroscopy | k\* = ξ\*·ε^(1/4)·ν^(−3/4); ξ\* is universal (the solution of √C_K·ξ^(2/3)·e^(−βξ²) = ξ²) | slopes 0.25/−0.75 ± 1e-9; ξ\* constant to 1e-10; k\*(ε→0) ≤ 1e-12 | V45 |
| **F02** predictability spectrum Π(k) | Π(k) = t_h(k)·γ(k) = 3k^(2/3)(k\*^(1/3)−k^(1/3)), k ≤ k\* | numeric == closed form ≤ 1e-12 on a dense grid | V46 |
| **F03** the degeneration law of Π | argmax = (8/27)k\*, max = (4/9)k\*, Π(k\*) = 0, Π(k→0) → 0 | argmax/max to 1e-12; Π(k\*) ≤ 1e-15; Π(0) ≤ 1e-5·Π_max | V47 |
| **F04** DNS pollution front | E₁(T)/E_err(0) ≥ 1000 for seeds in the band [2,3]; t_cross when E₁ > 1e-3·E_err(0) | one-sided, measured **4.3e3** | V48 (DNS) |
| **F05** the barrier is a gate, not a wall | [(E1/E0)_below / (E1/E0)_above] ≥ 10 (normalized by each run's own E_err(0)) | one-sided, measured **14.5**; burn-through depths 3.8% vs 1.9% — context | V49 (DNS) |
| **F06** two-register DNS honesty | T_chaos = ln(G/σ₀)/λ₁ ≥ 1.5·T_window | one-sided | V50 (DNS) |

### The MERA-FORGE layer (T31) — ensemble statistics

| method | formula | band | gate |
|---|---|---|---|
| **F07** spread-skill controller | α_{n+1} = clip(α_n / r_n), r — pooled spread/rmse | \|α_f − 1\| ≤ 0.30 and \|r_f − 1\| ≤ 0.30 within ≤ 3 steps from α₀ ∈ {0.5, 1.4} | V51 |
| **F08** controller off-test | α frozen = 0.5 ⇒ r_f < 0.8 — freezing leaves the ensemble under-dispersed forever | one-sided | V52 |
| **F09** probe quality axis | σ_CAPE(σ_T0) = σ_T0·\|J_T0\| (exact, one-dimensional linearization) | identity ≤ 1e-12 at 16 points; pure MC ≤ 35% over classes 0.25..2.0 K (worst 5.6%) | V53 |
| **F10** second-order drift (CAPE) | E[CAPE] − CAPE(x₀) = ½·Tr(H·Σ) + O(σ³) | matching signs; magnitude within a factor [0.3, 3]; drift(3x)/drift(2x) ∈ [1.5, 3.5] ≈ (3/2)² | V54 |
| **F11** CRPS → value coupling | CRPS(α) — a strict minimum at α = 1; V\*(α) — a strict maximum at α = 1 | 3/3 strict comparisons each, a 4-point grid | V55 |

*F11 registration history (cited, not deleted): the draft "monotonicity in
\|α−1\|" was refuted by a scan (the response is asymmetric) and re-registered as
a "strict extremum" before the recorded run.*

### The ANTIGRAD-FORGE layer (T32) — decisions

| method | formula | band | gate |
|---|---|---|---|
| **F12** the heterogeneous-loss law (the "seeding Jensen tax") | e_het = 1 − ⟨(1−κ)⁴⟩ < 1−(1−κ̄)⁴; η(s) = [(B⁵−A⁵)/(10s)] − (1−κ̄)⁴, A,B = 1−κ̄ ∓ s | closed form vs quadrature ≤ 1e-12; η(0) ≤ 1e-15; monotonicity with no violations; p\*_het > p\*_homo | V56 |
| **F13** likelihood-family sweep | posterior odds = prior·LR^hits·(1−LR)^(m−hits) | the weakest family (0.7/0.3) separates at m = 12: median posterior_hail ≥ 0.85, posterior_clean ≤ 0.15; dH ≥ 0.4 nat; LR = 1: posterior == prior to 1e-15 | V57 |
| **F14** the observing-budget allocation theorem | V\* = max_t V(t) from the ROC frame, over the axes (α, instrument class, ensemble size) | V\*(α=1) ≥ max(V\*(0.5), V\*(1.3)); V\*(s=0.5) ≥ V\*(s=4) + 0.05; V\*(64) ≥ V\*(8) − 0.02 | V58 |

Generator meta-gates: **V43** — the registry is full: 14 methods, each executable; **V44** —
the operation census: all five operations carry ≥ 2 methods.

---

<a id="gates"></a>

## 🧪 Gates V43–V58: status

```text
full mode (--self-test):            V43 V44 V45 V46 V47 V48 V49 V50 V51 V52 V53 V54 V55 V56 V57 V58
                                    PASS PASS PASS PASS PASS PASS PASS PASS PASS PASS PASS PASS PASS PASS PASS PASS  → 16/16

fast mode (--self-test --fast):     V48 V49 V50 → honest SKIP (DNS layer)
                                    the other 13 → PASS   (this is what lab gate L13 checks)
```

The bands of all gates are committed in the module's `FORGE` dictionary **before** the recorded
run; the protocol of the last full run is [methodforge_protocol.json](methodforge_protocol.json)
(≈ 106 KB: grids, measurements, bands, DNS steps).

---

## 🖼 The forge-layer gallery (assets/, PNG + SVG)

| | |
|---|---|
| ![f1](assets/fig_f1_barrier_spectroscopy.png) | ![f2](assets/fig_f2_pi_spectrum.png) |
| *F01 (V45): barrier spectroscopy — k\* as a phase boundary, the 1/4 and −3/4 exponents, the universal ξ\** | *F02/F03 (V46/V47): Π(k) — the closed-form identity against the numeric value, degeneration at the ends, the exact maximum* |
| ![f3](assets/fig_f3_dns_front.png) | ![f4](assets/fig_f4_controller.png) |
| *F04–F06 (V48–V50): twin-DNS — the pollution front from a below-barrier seed (E₁/E_err ≥ 1000, measured 4.3e3)* | *F07/F08 (V51/V52): the α controller → a calibrated ensemble in 3 steps; the off-test: freezing does not calibrate* |
| ![f5](assets/fig_f5_seeding_tax.png) | ![f6](assets/fig_f6_budget_value.png) |
| *F12 (V56): the Jensen tax on seeding — η(s) is monotone and lifts p\** | *F13/F14 (V57/V58): the likelihood sweep and the budget theorem — calibration beats the extreme strategies* |

Regenerate all six figures: `python3 make_figures_forge.py` (writes PNG + SVG into `assets/`).

---

## 🔗 Connection to the lab

```mermaid
flowchart LR
    L13["gate L13 (triad_lab/gates.py)"] -->|"p7_hook(): --fast"| P7["forge/p7_methodforge.py"]
    L26["gate L26 (unified theory)"] -->|"FORGE['f14'] · MeraForge._archive · Antigrad.value_roc_curve"| P7
    P7 -->|"import p6_predictability"| P6["research_predictability/code/p6_predictability.py"]
    P7 --> PROTO["methodforge_protocol.json<br/>committed protocol"]
```

Lab gate **L26** reproduces the registered law **F11-D** on the declared P7 configuration
(seed 20260929, archive 192×32): V\* = 0.2728 / 0.3248 / 0.4271 / 0.3646 —
agreement 5e-5 against a 1e-4 band. This is a direct "weld" of the two layers: forge supplies
the value axis, and the lab's unified theory supplies the inflation-correcting α_need = √(1+CV²).

---

## 📚 An honest novelty frame

Individual ingredients have precursors in the literature (full references in
[docs/methodforge_theory_EN.md](../docs/methodforge_theory_EN.md) §9): spread-skill feedback is
close to the practice of ensemble-spread inflation; Jensen inequalities are a classic of convex
analysis; the likelihood-family sweep is a TRX-13 device. What is new here is the **discipline**:
every method is born from a named operation, carries a band committed before the run, is
accompanied by a mechanism off-test, and fails honestly when it cannot be computed. It is the
*machine* of generation and audit (generator + meta-gates + JSON protocol + registration
history) that does not exist in this form.

<div align="center">

**GENA: 5 operations · 14 methods · 16 gates · 1 protocol · 0 manual hacks**

[⬅ Lab README](../README.md) · [📜 docs](../docs/README.md) · [📦 package](../triad_lab/README.md)

</div>
