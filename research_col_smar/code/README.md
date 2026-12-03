<div align="center">

<!-- ═══════════════════════════════════════════════════════════════════════ -->
<!--  ACLL · ATMOSPHERIC CASCADE LABORATORY · KASKAD-LAB MASTER README       -->
<!-- ═══════════════════════════════════════════════════════════════════════ -->

```
        █████╗  ██████╗██╗     ██╗     ██████╗ ██╗
       ██╔══██╗██╔════╝██║     ██║    ██╔════██╗██║
       ███████║██║     ██║     ██║    ██║   ██╔╝██║
       ██╔══██║██║     ██║     ██║    ██║   ██═╝██║
       ██║  ██║╚██████╗███████╗███████╗╚██████╔╝██║
       ╚═╝  ╚═╝ ╚═════╝╚══════╝╚══════╝ ╚═════╝ ╚═╝
     A t m o s p h e r i c   C a s c a d e   L a b o r a t o r y
```

# 🔬 KASKAD-LAB · The b-Cascade Master Laboratory

### **One laboratory. Three languages. Zero tuning. Full provenance.**

A *self-verifying* research laboratory for the **Navier–Stokes b-cascade**:
the exact algebra **b·(4π + 2√3) − 1 = 0**, the master relation
**C_s(C_K)**, hyperdissipative spectra, vortex physics, hail ballistics,
operational meteorology — all cross-checked against **REAL measured data**
and machine-replicated in **Python, Julia and C++**.

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Julia](https://img.shields.io/badge/Julia-1.10%2B-9558B2?style=for-the-badge&logo=julia&logoColor=white)](https://julialang.org/)
[![C++](https://img.shields.io/badge/C%2B%2B-17-00599C?style=for-the-badge&logo=cplusplus&logoColor=white)](https://isocpp.org/)
[![NumPy](https://img.shields.io/badge/NumPy-optional-013243?style=for-the-badge&logo=numpy&logoColor=white)](https://numpy.org/)
[![Tests](https://img.shields.io/badge/self--test-25%2F25%20PASS-3FB950?style=for-the-badge&logo=githubactions&logoColor=white)](#-verification-certificate-v1--v26)
[![Zero deps](https://img.shields.io/badge/core_dependencies-zero-8A2BE2?style=for-the-badge)](#-zero-dependency-philosophy)

[![Version](https://img.shields.io/badge/version-5.0.0--acll-FF6B35?style=flat-square)](#-versioning)
[![License](https://img.shields.io/badge/license-IPL--RP--1.0-blue?style=flat-square)](../../LICENSE.md)
[![Platform](https://img.shields.io/badge/platform-linux%20%7C%20macOS%20%7C%20WSL-lightgrey?style=flat-square)](#-installation)
[![Gates](https://img.shields.io/badge/verification_gates-26-2EA043?style=flat-square)](#-verification-certificate-v1--v26)
[![Tasks](https://img.shields.io/badge/laboratory_tasks-25-DA3633?style=flat-square)](#-the-25-laboratory-tasks)
[![Thresholds](https://img.shields.io/badge/VERIFICA_thresholds-44-8957E5?style=flat-square)](#-engine-4b-verifica--the-threshold-registry)

**Report** · **ETALON score 94.4/100** · **cross-language deviation ≤ 1e-11** · **audit chain SHA-256 intact**

[🚀 Quick start](#-quick-start) · [📖 The 25 tasks](#-the-25-laboratory-tasks) ·
[🛡 26 gates](#-verification-certificate-v1--v26) · [🧬 Engines](#-the-engine-encyclopedia) ·
[🌪 Gallery](#-visual-gallery) · [🧪 Three languages](#-three-language-replication) ·
[📦 Repo map](#-repository-map--file-manifest)

</div>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🎬 Visual Gallery — the laboratory in motion

<table>
<tr>
<td width="50%" align="center">

**Supercell radar sweep — synthetic reflectivity field**

*Marshall–Palmer Z = 200·R<sup>1.6</sup> → dBZ → hail classification.
Cell core 28 dBZ + hook lobe 14 dBZ over a 30 dBZ base, drifting east at 8 m/s.
Produced by engine **LUCH** (task **T18**), rendered by the in-house
**KRASKA** GIF89a encoder — zero image libraries.*

<img src="assets/radar_cell.gif" width="100%" alt="Supercell radar sweep GIF"/>

`peak 72.0 dBZ · severe hail very likely (≥65) · R(peak) 1153 mm/h`

</td>
<td width="50%" align="center">

**Lamb–Oseen vortex decay — tangential velocity field**

*The classic viscous vortex v(r,t) = Γ/(2πr)·(1 − e<sup>−r²/r_c(t)²</sup>),
spreading over time as r_c² = r_c0² + 4νt. Rendered with the **KRASKA**
palette engine; diagnostics from engine **VIKHR** (task **T9**).*

<img src="assets/vikhr_decay.gif" width="100%" alt="Vortex decay GIF"/>

`far field 1/r exact · Rankine junction 8.0e-03 · Γ consistency 1.2e-04`

</td>
</tr>
</table>

<table>
<tr>
<td width="33%" align="center">

**Hodograph (Bunkers RM/LM)**

<img src="assets/hodo_classic.png" width="100%" alt="Hodograph"/>

*Engine **HODO**, task **T20*: storm-relative motions, SRH
(Davies–Jones), EHI, SPC thresholds.*

</td>
<td width="33%" align="center">

**Synoptic map — Atlantic**

<img src="assets/karta_atlantika.png" width="100%" alt="Synoptic map"/>

*Engine **KARTA**, task **T15*: Gaussian pressure centers + the
geostrophic wind **u_g = (1/ρf)·k̂×∇p**, honest refusal at |φ| < 10°.*

</td>
<td width="33%" align="center">

**Pao + Heisenberg spectra**

<img src="assets/volna_p2_spectra.png" width="100%" alt="Spectra"/>

*Engine **VOLNA**, task **T5**: compensated spectra, exact dissipation
normalization, Heisenberg k<sup>−7</sup> tail.*

</td>
</tr>
</table>

<table>
<tr>
<td width="50%" align="center">

**Vortex profile zoo**

<img src="assets/vikhr_profiles.png" width="100%" alt="Vortex profiles"/>

*Rankine / Lamb–Oseen / Burgers — peak constants and asymptotics.*

</td>
<td width="50%" align="center">

**ETALON: formulas vs. real data**

<img src="assets/etalon_formula_vs_data_repo.png" width="100%" alt="Etalon"/>

*Engine **ETALON**, task **T19*: 80 tests over 8 families against
repository data with pinned SHA-256 — integral score **94.4/100**.*

</td>
</tr>
</table>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 📑 Table of Contents

| # | Section | What you will find |
|:-:|---------|--------------------|
| 1 | [🎯 What is this?](#-what-is-this) | The idea, the b-cascade identity, the one-line pitch |
| 2 | [⚡ Quick start](#-quick-start) | Install & run in 60 seconds, first commands |
| 3 | [🏗 Architecture](#-architecture) | Mermaid diagram of the 20 engines and data flow |
| 4 | [🧬 Engine encyclopedia](#-the-engine-encyclopedia) | Every engine documented in depth |
| 5 | [🧪 The 25 laboratory tasks](#-the-25-laboratory-tasks) | T1..T25 — full annotated table |
| 6 | [🛡 Verification certificate](#-verification-certificate-v1--v26) | V1..V26 gates + live output |
| 7 | [📊 ETALON — formulas vs. reality](#-etalon--formulas-vs-reality) | 8 families, 80 tests, scoring |
| 8 | [🔐 AUDIT — tamper-proof ledger](#-audit--the-tamper-proof-ledger) | SHA-256 hash chain, provenance |
| 9 | [⚖ BALANS — evidence scoring](#-balans--evidence-scoring) | Entropy, Fisher, Wilson, grounding |
| 10 | [🔬 Three-language replication](#-three-language-replication) | Python ↔ Julia ↔ C++ cross-check |
| 11 | [💡 Innovations & features](#-innovations--feature-index) | 30+ innovations indexed |
| 12 | [🎨 CLI reference](#-cli-reference) | Every flag, recipe, preset, theme |
| 13 | [📦 Repository map](#-repository-map--file-manifest) | File-by-file manifest of this folder |
| 14 | [🧮 Scientific background](#-scientific-background) | Formulas, derivations, references |
| 15 | [❓ FAQ](#-faq) | Honest answers to honest questions |
| 16 | [📜 License & citation](#-license--citation) | IPL-RP-1.0, CITATION.cff, BibTeX |

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🎯 What is this?

This folder — `research_col_smar/code` — is the **executable heart** of the
[navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b)
research program: a complete, self-verifying laboratory that takes the
monograph *"Smagorinsky and Kolmogorov Constants"* from paper to
**machine-replicated, data-grounded, tamper-audited** software.

> **The one-line pitch.** Every number this laboratory prints is either
> (a) recomputed from first principles right now, or (b) read from a
> repository data file with a **pinned SHA-256** — and every threshold it
> judges itself against lives in a single registry with a documented
> rationale and bibliographic source.

### The exact algebra at the core

The laboratory is built around one remarkable identity:

$$
b \cdot \left(4\pi + 2\sqrt{3}\right) - 1 = 0,
\qquad
b = \frac{1}{4\pi + 2\sqrt{3}} \approx 0.062381\ldots
$$

$$
\sin\theta_b = b, \qquad \theta_b = \arcsin(b) \approx 3.5746^{\circ}
$$

From this seed the laboratory derives and *verifies*:

* the **master relation** `C_s(C_K)` — the Smagorinsky constant implied by
  the Kolmogorov constant, for sharp / Gaussian / box filters;
* the **Kolmogorov inversion** `C_K(C_s)` — reproducing **C_K = 1.5** from
  Lilly's C_s = 0.17326 to machine precision (residual ~1e-71);
* the **hyperdissipative family** β_b, x*(b), η_b for the generalized Pao
  spectrum E<sub>b</sub> = C_K·ε^(2/3)·k^(−5/3)·e^(−β_b·(k·η_b)^{2b};
* the **φ-attractor** algebra of the monograph (Fibonacci spectrum,
  RG multiplier, zero-drift theorems) — independently replicated and
  *audited*, including the rows where the publication is **honestly refuted**.

### What makes it different from "yet another turbulence repo"

| Ordinary repo | This laboratory |
|---|---|
| Numbers hardcoded or copy-pasted | Every number traced: `substitution` string, source, threshold printed next to each value |
| Thresholds scattered through code | **VERIFICA** registry: 44 thresholds, each with value, unit, kind, rationale, source, HARD-factor |
| "Tests" that assert what the code computes | **26 numeric gates** with *independent* formulas; a gate that cannot be computed **fails honestly** |
| No provenance | **AUDIT** ledger: every claim needs a bibliographic source or it is escalated to CRITICAL and fails |
| One language | **Three** (Python / Julia / C++) with a machine cross-check at 1e-11 |
| Tolerance quietly loosened until tests pass | HARD mode **tightens** tolerances via registry factors — tuning is structurally impossible |
| Verdicts hardcoded | Verdicts come **from the registry**, not from code |

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## ⚡ Quick Start

### 60-second tour (Python track)

```bash
# 1. get the repository
git clone https://github.com/wild8highlander/navier-stokes-b.git
cd navier-stokes-b/research_col_smar/code

# 2. no dependencies to install — the core runs on the Python stdlib
python3 master_col_smar.py            # menu-first interactive laboratory

# 3. or go straight to the numbers
python3 master_col_smar.py --self-test     # 26 gates → expect 25/25 PASS
python3 master_col_smar.py --task all      # full run, all 25 tasks
python3 master_col_smar.py --task fast     # the 22 fast tasks (~30 s)
```

<details>
<summary><b>🎬 What the splash screen looks like</b></summary>

```text
╔══════════════════════════════════════════════════════════════════════════╗
  █████╗  ██████╗██╗     ██╗     ██████╗ ██╗
 ██╔══██╗██╔════╝██║     ██║    ██╔════██╗██║
 ███████║██║     ██║     ██║    ██║   ██╔╝██║
 ██╔══██║██║     ██║     ██║    ██║   ██═╝██║
 ██║  ██║╚██████╗███████╗███████╗╚██████╔╝██║
 ╚═╝  ╚═╝ ╚═════╝╚══════╝╚══════╝ ╚═════╝ ╚═╝
╚══════════════════════════════════════════════════════════════════════════╝
 A C L L · Atmospheric Cascade Laboratory
 v5.0.0-acll · wild8highlander / navier-stokes-b · research_col_smar
 engines: TSIFRA·PALITRA·PROTOKOL·KURS·VERIFICA·KVANT·VOLNA·VIKHR·GRAD·
          KRASKA·ZOND·KARTA·PROGNOZ·ATLAS·LUCH·HODO·ETALON·PHI·AUDIT·
          BALANS·MONITOR·PROGRESS·KONTROL
 formulas are validated on real data; thresholds — in the single registry
 VERIFICA; audit — with a storage chain SHA-256.
```

</details>

### The three-language cross-check (optional, ~5 min)

```bash
# C++ track (needs only g++)
cd cpp && make run && cd ..

# Julia track (needs Julia ≥ 1.10)
cd julia && julia p1_p2_julia.jl ../../results && cd ..

# the machine cross-check: Python ↔ C++ ↔ Julia
python3 python/p5_crosscheck.py
#  [P5-x] analytic max rel dev   = 2.33e-12   (tolerance 1e-11)
#  [P5-x] snapshot  max rel dev  = 3.26e-12   (tolerance 1e-11)
#  [P5-x] mini pre-chaotic/t=1.0 = 1.29e-08 / 8.11e-06
#  [P5-x] status = PASS
```

### Install the optional stack

```bash
# everything heavy (P4/P5 DNS runs) benefits from NumPy:
pip install numpy            # master: --doctor reports honest facts either way

# matplotlib is used ONLY by the figure generator python/figures.py:
pip install matplotlib

# conda users:
conda env create -f ../../environment.yml && conda activate nsb
```

> **Note.** The master laboratory itself is deliberately **stdlib-only**:
> it detects NumPy at runtime and uses it for speed when present, but
> falls back to a pure-Python FFT path with an honest slowdown note.
> `--doctor` prints the environment truth instead of guessing.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🏗 Architecture

The laboratory is organized as **20+ engines**, each a self-contained module
with its own threshold block, diagnostics and honest failure paths. The
dispatcher **KURS** routes flags → presets → recipes → tasks; the run engine
**KASKAD-CORE** executes tasks under flock, timeouts, progress and monitor.

```mermaid
flowchart TB
    subgraph CLI["KURS · CLI / config layer"]
        FLAGS["CLI flags<br/>--task --recipe --preset --profile<br/>--theme --lang --test --prec --seed"]
        CACHE["settings.json cache<br/>validated on load"]
        RECIPES["RECIPES<br/>iskra · burja · smerch · gradbench<br/>zond · sinoptik · vedro · sverhburja"]
        FLAGS --> CACHE
        FLAGS --> RECIPES
    end

    subgraph CORE["KASKAD-CORE · run engine"]
        DISPATCH["task dispatcher<br/>T1..T25 registry"]
        FLOCK["flock single-run lock<br/>self-healing"]
        TIMEOUT["per-task honest timeout"]
        TWOPASS["two-pass pass-2 fixer"]
        DISPATCH --> FLOCK --> TIMEOUT --> TWOPASS
    end

    subgraph ENGINES["Engines (the physics)"]
        TSIFRA["TSIFRA<br/>high-precision constants"]
        KVANT["KVANT<br/>C_s(C_K) filters"]
        VOLNA["VOLNA<br/>K41 / Pao / Heisenberg"]
        VIKHR["VIKHR<br/>vortex zoo"]
        GRAD["GRAD<br/>hail ballistics"]
        ZOND["ZOND<br/>CAPE / CIN / LCL"]
        KARTA["KARTA<br/>geostrophic maps"]
        PROGNOZ["PROGNOZ<br/>ensemble forecast"]
        ATLAS["ATLAS<br/>vortex catalog"]
        LUCH["LUCH<br/>radar Z-R, dBZ"]
        HODO["HODO<br/>Bunkers / SRH / EHI"]
        PHI["PHI<br/>φ-attractor replication"]
        MINIDNS["MiniDNS<br/>Taylor–Green 16³"]
    end

    subgraph JUDGE["Judgment layer"]
        VERIFICA["VERIFICA<br/>44 thresholds · NORM/HARD"]
        KONTROL["KONTROL<br/>V1..V26 gates"]
        ETALON["ETALON<br/>8 families · 80 tests"]
        AUDIT["AUDIT<br/>SHA-256 claim chain"]
        BALANS["BALANS<br/>entropy · Fisher · Wilson"]
    end

    subgraph IO["I/O & rendering"]
        KRASKA["KRASKA<br/>own PNG/GIF encoders"]
        PROGRESS["PROGRESS<br/>live bar, ETA"]
        MONITOR["MONITOR<br/>event journal JSONL"]
        PROTOKOL["PROTOKOL<br/>results · MANIFEST · golden"]
    end

    FLAGS --> DISPATCH
    RECIPES --> DISPATCH
    DISPATCH --> ENGINES
    ENGINES --> JUDGE
    VERIFICA --> KONTROL
    ETALON --> BALANS
    AUDIT --> BALANS
    JUDGE --> IO
    ENGINES --> IO
```

### The data-flow contract

```mermaid
flowchart LR
    A["Real data files<br/>(pinned SHA-256)"] -->|"ETALON"| B["80 test rows<br/>obs vs pred"]
    C["Formulas<br/>(first principles)"] -->|"substitution trace"| B
    B --> D["Verdicts<br/>PASS / MARGINAL / FAIL"]
    D --> E["AUDIT ledger<br/>hash chain"]
    D --> F["BALANS score<br/>0..100"]
    E --> G["ledger.jsonl · ledger.csv · manifest.json"]
    F --> H["integral verdict<br/>STRONG / PASS / MARGINAL / FAIL"]
```

<details>
<summary><b>Why engines are split this way</b> (design rationale)</summary>

1. **Physics / judgment / IO separation.** An engine computes; VERIFICA
   judges; KRASKA draws. No engine may weaken a threshold to pass a gate —
   the registry is read-only for engines.
2. **Single source of truth.** VERIFICA keys are `"domain.check"` strings;
   engines request `Verifica.limit(key, mode)`. Changing a tolerance means
   changing the documented rationale in one place, in both language tracks.
3. **Honest failure.** Every engine returns `status ∈ {OK, SKIP, FAIL}` with
   a human summary; the JSONL stream carries the same facts for CI.
4. **Reproducibility.** Seeds default to `20260929`; PROGNOZ and MiniDNS
   are bit-reproducible across runs (`--seed` overrides); registry numbers
   are quantized to 12 significant digits so Python and Julia agree.

</details>

---
<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🧬 The Engine Encyclopedia

Every engine below is a real module inside `master_col_smar.py` (mirrored in
`master_col_smar.jl`). Names are preserved from the original Russian
laboratory — they are the project's identity.

### 1. TSIFRA — the precision engine

* **What it does.** Decimal (arbitrary-precision) arithmetic for the record
  constants: π by the **Chudnovsky series** (AGM), sin/arcsin by Taylor
  series with Bernoulli numbers, the master ratio
  C_s(1.5) = 0.1732659…, and the Kolmogorov inversion.
* **Records.** `--prec 30..1000` digits; the lab keeps a "precision record"
  ledger of its best runs.
* **Verified by.** V1 (identity b·(4π+2√3)−1 = 0 at 1e-25), V2 (sin²+cos²=1
  at 4e-60), V3 (C_s(1.5)=0.17327 vs Lilly at 3e-14), V4 (C_K inversion to
  1e-71).
* **Fun fact.** The Bernoulli-number recursion `B_n = −Σ C(n+1,k)·B_k/(n+1)`
  is verified against B₂ = 1/6, B₃ = 0 in-gate.

### 2. VERIFICA — the threshold registry *(the constitution)*

* **What it does.** Declares every numeric tolerance **once**: key, value,
  unit, kind (`max` / `min` / `band` / `inside` / `equal`), one-line
  rationale, bibliographic source, and the HARD-mode tightening factor.
* **Two modes.** `NORM` — standard tolerances; `HARD` — tightened (factor
  from the registry, e.g. ×0.5 bands, ×0.1 radar limits) + extended samples.
  `--test hard` switches everything atomically.
* **Anti-tuning guarantee.** The HARD/NORM parity check (part of the
  self-test) walks every key: keys marked `hard:*` **must** change and keys
  without the flag **must not**. Silent loosening is a visible failure.
* **Print it.** `python3 master_col_smar.py --thresholds` dumps the whole
  registry with rationales and sources.

```text
key                kind     limit               unit      rationale (source)
audit.provenance   min      1.0                 share     audit without provenance fails (ACLL design)
audit.grounding    min      1.0                 share     claims must sit on real data (ACLL design)
audit.score_min    min      60                  score     below 60 the lab does not endorse its formulas
balance.entropy    min      0.9                 entropy   evidence must not collapse into one family
cyc.r_log          min      0.80                r(log)    log-r correlation of the gradient balance (HURDAT)
grad.vt_band       band     13..15              m/s       terminal velocity of a 1-cm hailstone (measured)
lcl.height         band     400..1600           m         Rossby 125·(T−Td), tolerance 500/800 m (key lcl.*)
radar.z1           equal    200.0               Z         Marshall–Palmer anchor Z(1 mm/h) = 200 (MP-1948)
... (44 keys in total — print the full table with --thresholds)
```

### 3. KVANT — the filter laboratory

* Computes **C_s(C_K)** for the three canonical filters against
  monograph Table 4.1:

| Filter | Transfer `Ĝ(k)` | C_s at C_K = 1.5 | Deviation vs Lilly |
|--------|-----------------|------------------|--------------------|
| sharp cutoff | `1` for k ≤ π/Δ | **0.17327** | reference point (Lilly Δ = 6.0e-06) |
| Gaussian | `exp(−k²Δ²/24)` | **0.16967** | −2.1% |
| box (top-hat) | `sinc(kΔ/2)` | **0.15714** | −9.3% (tail convention documented) |

* The box-filter tail `(3/4)·b^(−2/3)` is derived in the docstring; the
  truncated-quadrature reference 0.15714 vs the tail-included 0.1546 is
  recorded **openly** as a convention difference, not hidden.

### 4. VOLNA — the spectral engine

* **K41**: E(k) = C_K·ε^(2/3)·k^(−5/3); strain integral
  ⟨|S̄|²⟩ = 2∫k²E·Ĝ²dk.
* **Pao** with *exact dissipation normalization*:
  β = (C_K·Γ(2/3))^{3/2} ≈ **2.8948** — the number the whole lab pins.
* **Heisenberg**: ν_T(k) = α·∫√(E(q)/q³)dq; the balance equation is solved
  numerically (bisection on a log grid, convergence-gated); far tail −7.00;
  the round-trip α ↔ C_K is verified (V7: 84/120 intervals, err 9.3e-07).
* **Hyperfamily** (monograph §12.4):

$$
\beta_b = \left(\frac{C_K\,\Gamma\!\left(\frac{2b-2/3}{2b}\right)}{b}\right)^{\frac{2b}{2b-2/3}},
\qquad
\eta_b = \left(\frac{\nu^3}{\varepsilon}\right)^{\frac{1}{6b-2}},
\qquad
x^*(b) = \left(\frac{2b-5/3}{2b\,\beta_b}\right)^{\frac{1}{2b}}
$$

  For b = 1 → β = 2.894820, x* = 0.2399; for b ∈ {1.25, 1.5, 2} the values
  reproduce the pinned `p5_regularity.json` **machine-exactly** (V23:
  max deviation 0.0).

### 5. VIKHR — the vortex zoo

| Vortex | v(r) | Peak r* | Peak factor | Used for |
|--------|------|---------|-------------|----------|
| Rankine | solid core + 1/r outside | r_c | v(r_c) = v_max | tornado core idealization |
| Lamb–Oseen | Γ/(2πr)·(1−e^(−r²/r_c²)) | 1.12091·r_c | 0.1015683·Γ/r_c | cyclones, bathtub drain |
| Burgers | κ/(2πr)·(1−e^(−r²/(2r_c²))) | 1.5852·r_c | 0.0718197·κ/r_c | stretched axial vortex |

* Diagnostics: analytic vorticity ζ(r) (numerical differencing is rejected —
  catastrophic cancellation), circulation Γ, radial pressure balance
  Δp(r) = ∫ρv²/r dr, dimensionless numbers, classification.
* **12 storm presets**: tornado, hurricane (typhoon), synoptic cyclone,
  anticyclone, bathtub drain, Karman trail, polar vortex, supercell
  mesocyclone, dust devil, waterspout, Rankine, lamb-oseen, burgers —
  `--vortex NAME` prints the full bench with Beaufort/Saffir translation.
* Verified by V9 (rotation neutrality — energy drift 5.55e-16 over 1000
  random rotations) and V10 (asymptotics: far field exactly 1/r, Rankine
  junction 8.0e-03).

### 6. GRAD — the hail engine (fully grounded)

The complete physics chain, every step traced:

1. **Terminal velocity** v_t = √(4ρ_ice·g·D/(3·C_d·ρ_air)) with the
   tumbling-sphere drag C_d iterated to a fixed point — for a 1-cm stone
   gives **14.0 m/s**, inside the measured band 13..15 (gate V11).
2. **Mass** of the monolithic sphere vs the *measured* mass of record
   hailstones → the **lobed-structure test** (real giants are 15–60% of a
   monolith — Gopalganj 1.02 kg, Vivian, Coffiville, Moore).
3. **Melting** in the warm layer: Ranz–Marshall heat/mass transfer,
   wet-bulb boundary, melt-loop with a documented convergence criterion;
   equilibrium diameter; survival fraction.
4. **Risk index** and hail class; scenario table with 12 documented storm
   cases (`--grad-cases` prints the whole playbook).
5. Gate V11: v_t(1 cm) ∈ [13..15], w_parcel = 31.6, w_eff = 22.4 m/s —
   the ±√(2·CAPE)·0.71 updraft-vs-fall-speed consistency check.

### 7. KRASKA — graphics without libraries

* **Own PNG encoder** (checksum CRC, zlib-free), verified pixel-exact
  against zlib in gate V12 (`png=True · gif_roundtrip=True`).
* **Own GIF89a encoder with canonical LZW**: min-code-size 2, canonical
  code-width growth (the width increments on ASSIGNMENT of code 512, before
  the increment — mirrored bit-for-bit in Python and Julia so hashes match).
* **Independent LZW decoder** — the encoder self-checks by decoding its own
  output; the decoder handles 12-bit codes spanning 3 bytes (window up to
  24 bits).
* **Own 5×7 bitmap font**, canvas with theme palettes, Bresenham lines,
  log-axis plotter, rulers, captions.
* Themes: `groza` (dark graphite + amber), `lednik` (light steel),
  `vulkan` (dark + crimson); 256-color degradation fallback is honest —
  the structure survives, the decoration degrades.

### 8. ZOND — the sounding engine

* **ISA**: T(z) = 288.15 − 6.5·z (K/km) below 11 km, 216.65 K above;
  p(z) by the hypsometric formula; anchors 216.65 K / 22632 Pa at 11 km
  verified in gate V14.
* **LCL** by Rossby 125·(T−Td) — cross-checked against exact bisection
  (mixing-ratio conservation, first-principles truth; 5 real pairs).
* **Parcel ascent**: dry adiabat to LCL, Bolton pseudoadiabat above,
  Magnus–Tetens saturation; CAPE/CIN by Boussinesq trapezoids
  ∫g·(T_p−T_e)/T_e·dz; **LFC = first crossing, EL = LAST crossing** (so
  EL always corresponds to the final CAPE, even for multi-layer profiles).
* Gate V14: ISA→CAPE ≈ 0 (absolutely stable — physically correct), the
  strongly-convective preset gives CAPE ≈ 1457 J/kg, w = 54 m/s.

### 9. KARTA — the synoptic map engine

* Gaussian pressure centers (cyclone = warm slot, anticyclone = cold),
  documented composite situations (Atlantic L + Azores A, Scandinavian
  wedge, tropical wave, col, ...) — honestly labeled **synthetic fields**.
* **Geostrophic wind** u_g = (1/ρf)·k̂×∇p by central differences with an
  **honest refusal** at |φ| < 10° (geostrophy is inapplicable near the
  equator — the gate checks |u_g| is finite and bounded).
* ASCII map + PNG with L/H labels and wind arrows (north-up canvas
  convention, y-axis flipped for the wind direction).
* Gate V15: L(988) < background(1016) < H(1033) hPa, |u_g| = 21.6 m/s.

### 10. PROGNOZ — the ensemble forecast engine

* N-member ensembles (default 128) with Gaussian perturbations of
  CAPE / shear / freezing level / temperature / RH; each member runs the
  **GRAD.predict** chain.
* Seed-reproducible **bit-for-bit** (gate V16 checks two runs with the same
  seed produce identical quantiles: P10 ≤ P50 ≤ P90 = 8.84/10.59/11.82).
* **Honest scoring**: Brier score against member outcomes + Brier Skill
  Score against an **external climatological base rate** — explicitly
  declared *a convention, not a measurement* (no external verification
  sample exists in the lab); Murphy decomposition
  (reliability / resolution / uncertainty) computed in parallel.

### 11. ATLAS — the vortex catalog

* 10 documented vortices (name, year, basin, wind, pressure, source):
  from Patricia (872 hPa, 95 m/s) to Sandy (extratropical transition).
* Cyclostrophic / gradient-balance / geostrophic classification with
  sign conventions (cyclonic vs anticyclonic) and the Lamb gradient
  balance fitted by bisection.
* CSV + JSON export; Saffir–Simpson thresholds verified 33→C1, 70→C5
  (gate V17); printable catalog table.

### 12. LUCH — the radar engine

* **Marshall–Palmer** Z = 200·R^1.6 (Ottawa anchors); **inverse** R(dBZ);
  hail gate at 55 dBZ; classification table (drizzle → giant hail).
* Synthetic supercell reflectivity field (base 30 + core 28 + hook 14 dBZ)
  with 8 m/s eastward drift → **6-frame GIF** by KRASKA (see the gallery).
* Gate V18: Z(1 mm/h) = 200.0, dBZ(200) = 23.0103, R(40 dBZ) = 11.5 mm/h.

### 13. HODO — the hodograph engine

* Bunkers (2000) internal dynamics: mean wind by trapezoids over 0–6 km,
  RM = mean + 7.5 m/s perpendicular to the shear (right of the shear
  vector), LM mirrored; **downshear** correction +0.5 m/s as an explicit
  method switch (`--bunkers-method {downshear,classic}`) — the 0.5 m/s
  term is not in the base paper, so the switch keeps the comparison to
  operational practice reproducible.
* SRH by the Davies–Jones 1990 method (0–1 / 0–3 / 0–6 km), EHI = SRH·CAPE
  / 160000, supercell/tornado potential against documented SPC thresholds.
* Three synthetic presets (classic supercell / tropical weak-shear / cold
  front) — honestly labeled synthetic; the formulas are operational.
* Gate V20: |deviation| = 7.5 m/s ⟂ shear, cos = 1.0000, SRH(RM) 219 vs
  SRH(mean) 48, EHI identity, preset hierarchy.

### 14. PHI — the φ-attractor replication & audit

* Independent re-derivation of the monograph's φ-attractor (appendices
  C/D) from the published equations **only**: φ-algebra (7 exact
  identities + 3 with rounded constants), the Fibonacci spectrum μ_n with
  Binet monotonicity, the RG multiplier, the drift identity
  "direct = reduced", L17 theorems (C_s ≡ 0 on mirror-symmetric
  configurations), Bardina scale-similarity procedure.
* **The audit part**: rows where the monograph's published numbers are
  **refuted by recomputation** receive verdict REFUTED — and that is the
  value of the audit, not a failure of the laboratory. The zero-drift
  condition (theorem on universality) has **no solution at any scale** for
  the two-parabolic ansatz (the numerator is identically zero on
  mirror-symmetric configurations) — printed with the full trace.
* Verified by V21 (algebra residual 4.44e-16, Fibonacci violations 0) and
  V22 (C_s² ≡ 0 on symmetric scans, backscatter 42/42).

### 15. MiniDNS — the Taylor–Green micro-DNS

* 16³ pseudo-spectral solver, 2/3 dealiasing, IFK-midpoint RK2 with the
  exact viscous exponential, Leray projection; E(t), Ω(t), ω_max(t) series;
  shell spectrum and tail slope; solenoidality and enstrophy budget.
* **NumPy-optional**: without NumPy the lab runs its own
  complex-list FFT — the fallback path is a first-class citizen, not an
  afterthought (the numpy-less horizon is honestly shortened).
* Used by the **three-language cross-check** (below) and by T13's
  spectral smoothness certificate.

### 16. AUDIT — the tamper-proof ledger 🔐

* Every claim must have: a bibliographic source, a formula, a threshold
  from VERIFICA, and — where possible — real measured data.
* **A claim without provenance is automatically escalated to CRITICAL and
  fails.** A lie is never passed off as truth: rows where the publication
  is refuted get REFUTED and the audit *succeeds*.
* **Tamper-resistant hash chain**: `hash[i] = SHA-256(hash[i−1] ‖
  canonical(entry[i]))`; the canonical form (keys sorted, 12 significant
  digits, no timestamp and no self-hash in the body) is **identical** in
  Python and Julia — the chain fingerprint is portable across languages.
* Exports: `ledger.jsonl`, `ledger.csv`, `manifest.json`; independent
  verification: `python3 master_col_smar.py --verify ledger.jsonl` —
  recomputable by a third party from the exported file alone.

### 17. BALANS — the evidence scoring engine ⚖

* **Weighted score** over the 8 families (real-data families weigh more);
* **Normalized Shannon entropy** of the weights — a one-family collapse is
  "laboratory blindness" and is penalized;
* **Grounding** — the share of claims sitting on real data (0..1);
* **Fisher's method** (1925) for combining independent p-values, with an
  honest Q(a,x) implementation (series + Euler continuation);
* **Wilson confidence interval** for proportions;
* Verdict ladder: **≥85 STRONG · 70–85 PASS · 55–70 MARGINAL · <55 FAIL**.
* Gate V25: score 100.0/100, entropy 0.972, Fisher p = 1.

### 18. MONITOR + PROGRESS — liveness

* A real progress bar: percent, ETA, rate, sub-stage; live redraw on a TTY,
  line mode when piped; **MONITOR** journals stages and events into
  `monitor.jsonl` (machine-readable, gate V26 validates the format and the
  bar arithmetic); honest RSS when readable, honest "n/a" otherwise.

### 19. PROTOKOL — the protocol engine

* Five log streams (`run.log`, `events.jsonl`, `results.json`,
  `metrics.tsv`, `FINAL_REPORT.md`), a **MANIFEST** with a golden digest,
  and the **golden cross-check** (`--golden`): the digest of the run is
  compared with the previous one; a change is reported as NEW, a match as
  matched — the golden flag keeps CI runs reproducible.

### 20. KONTROL — the 26 gates

* Each gate is a numeric assertion with an independent formula and a
  threshold from VERIFICA — see the [certificate](#-verification-certificate-v1--v26).

---
<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🧪 The 25 Laboratory Tasks

Run one, a group, or everything:

```bash
python3 master_col_smar.py --task 7          # one task
python3 master_col_smar.py --task 1,3,5,7    # a list
python3 master_col_smar.py --task fast       # the 22 fast tasks
python3 master_col_smar.py --task storm      # the 3 heavy DNS tasks
python3 master_col_smar.py --task all        # everything
python3 master_col_smar.py --list-tasks      # this table, live
```

| ID | Name | Tags | Time | What it does |
|----|------|------|------|--------------|
| **T1** | CONSTANTS | fast | <0.1 s | TSIFRA: b, θ_b, C_s(1.5) on `--prec` digits + Kolmogorov inversion; the 0.17327 identity |
| **T2** | MASTER RELATION | fast | <0.1 s | master curve C_s(C_K) for 3 filters; Lilly 0.17326 anchor; inversion round-trip |
| **T3** | FILTERS | fast | <0.1 s | filter family (Table 4.1): sharp/gaussian/box quadrature + tail convention |
| **T4** | CUTOFF | fast | <0.2 s | spectral cutoff Δ/η scan: where the filter still resolves the cascade |
| **T5** | PAO-HEISENBERG | fast | 0.3 s | Pao exact normalization β=2.8948; Heisenberg balance solved numerically; slopes −5/3, −7 |
| **T6** | HYPER | fast | 0.2 s | hyperdissipative family β_b, x*(b), η_b vs pinned p5 data (12.4) |
| **T7** | VORTICES | fast | 0.3 s | vortex bench: all 12+ presets, profiles, ζ(r), Γ, Δp, scales |
| **T8** | HAIL | fast | 0.4 s | GRAD: v_t(1 cm)≈14 m/s, mass/lobed tests, melting chain, risk classes |
| **T9** | VORTEX REQ | fast | 0.2 s | on-demand single-vortex deep bench (`--vortex NAME`) |
| **T10** | GRAPHICS | fast | 0.5 s | KRASKA: PNG set (spectrum, C_s(C_K), vortex, hail) + vortex-decay GIF |
| **T11** | PRECISION RECORD | fast | 2 s | TSIFRA record: C_s, b, π on `--prec` digits (Chudnovsky) |
| **T12** | REPORT | fast | <0.1 s | PROTOKOL: results.json, metrics.tsv, MANIFEST, golden digest |
| **T13** | MINI-DNS | storm | 30–90 s | Taylor–Green 16³: E(t), Ω(t), spectral certificate σ, energy/enstrophy budget |
| **T14** | SOUNDING | fast | 0.3 s | ZOND bench: ISA + convective + hot presets, CAPE/CIN/LCL/LFC/EL, sounding diagram |
| **T15** | MAP | fast | 0.3 s | KARTA: 4 documented situations, geostrophic table, PNG |
| **T16** | FORECAST | fast | 0.6 s | PROGNOZ: 128-member ensembles ×2 scenarios, probabilities, Brier/BSS |
| **T17** | ATLAS | fast | 0.3 s | vortex catalog: 10 real storms, gradient-balance fit, Saffir/Beaufort |
| **T18** | RADAR | fast | 0.4 s | LUCH: Z–R, dBZ sweep, 72 dBZ peak, hail classes, supercell GIF |
| **T19** | ETALON | fast | 1.2 s | the integral formula score vs REAL data: 8 families, 80 tests → 94.4/100 |
| **T20** | HODOGRAPH | fast | 0.5 s | HODO: Bunkers RM/LM, SRH(0–1/0–3/0–6), EHI, hodograph PNG, SPC thresholds |
| **T21** | PHI-AUDIT | fast | 0.6 s | PHI: independent replication of the monograph — algebra, drift, LES (C_s≡0) |
| **T22** | b-FAMILY | fast | 0.5 s | hyperdissipation on real data: β_b, x*(b), η_b vs p5 + balances |
| **T23** | AUDIT-REGISTRY | fast | 0.3 s | claim registry: SHA-256 chain, provenance, grounding, export |
| **T24** | BALANCE | fast | 1.0 s | BALANS: weighted score, evidence entropy, Fisher, Wilson |
| **T25** | MONITOR | fast | 0.5 s | MONITOR + PROGRESS liveness: journal validation, bar arithmetic |

> Tags: `fast` tasks run in the `--task fast` batch; `storm` tasks are the
> heavy pseudo-spectral runs (minutes). The `--dry-run` flag prints the plan
> with ETA without computing anything.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🛡 Verification Certificate — V1..V26

The self-test (`--self-test`) runs **26 numeric gates**. Each gate compares
the laboratory's output against an *independently derived* formula with a
threshold from VERIFICA. Here is a **real certificate** captured from
`master_col_smar.py --self-test` (v5.0.0-acll):

```text
  ✓ V1  b-identity: b·(4π+2√3)−1 = 0.00e-25
  ✓ V2  θ_b: sinθ=b, sin²+cos²=1: |sin(θ_b)−b|/b = 4.34e-60
  ✓ V3  master: C_s(1.5)=0.17327: rel. error 3.35e-14 · Lilly Δ=6.0e-06
  ✓ V4  Kolmogorov inversion: |C_K−1.5| = 1.00e-71
  ✓ V5  filters + DNS anchors C_K: sharp/gauss worst=2.3e-05 · box Δ=1.6%
        · DNS C_K deviation 7.4% (PASS, tolerance 10%)
  ✓ V6  Pao: 2ν∫k²E=ε: residual 6.00e-15
  ✓ V7  Heisenberg: −7.00 tail, C_K(α), convergence: slope −7.00 ·
        C_K(α)=1.5001 · it 84/120 · err=9.3e-07 (rtol=1e-06)
  ✓ V8  hyper: β_b(1), x*(1): β=2.8948 · x*=0.2399
  ✓ V9  rotation neutrality: drift 5.55e-16
  ✓ V10 vortices: asymptotics: far 1/r Δ=0.0e+00 · Rankine junction 8.0e-03
  ✓ V11 hail: v_t(1cm)≈14, w_max, w_eff: 14.01 m/s [13..15] · w=31.6 · 22.4
  ✓ V12 KRASKA: PNG CRC, LZW pixel-exact: png=True gif_roundtrip=True
  ✓ V14 ZOND: ISA 216.65 K/22632 Pa, LCL=125ΔT, e_s(0°C)=611, ISA→CAPE≈0:
        T(11km)=216.65 · p(11km)=22632 Pa · LCL=625 m · CAPE(conv)=1457 · w=54.0
  ✓ V15 KARTA: L<bg<H, u_g finite, PNG: 988/1016/1033 hPa · |u_g|=21.6 m/s
  ✓ V16 PROGNOZ: seed reproducibility, P10≤P50≤P90, Brier∈[0,1]:
        repro=True · P10/P50/P90=8.84/10.59/11.82
  ✓ V17 ATLAS: catalog ≥10, Saffir 33→C1/70→C5, EF gates: 10 storms · 6 steps
  ✓ V18 LUCH: Z(1mm/h)=200, dBZ(200)=23.01, R(40dBZ)≈11.5
  ✓ V19 ETALON: score≥min, no FAIL, MAPE(CYC)<12%, r(log)>cyc.r_log:
        score 94.4/100 · verdict MARGINAL · MAPE 6.0% · r(log) 0.87 · 80 tests
  ✓ V20 HODO: Bunkers |dev|=7.5⟂shear, SRH(RM)≥SRH(mean), EHI:
        |D|=7.500 m/s · cos=1.0000 · SRH(RM) 219 vs 48 · EHI=2.50
  ✓ V21 φ-algebra & Fibonacci spectrum: residual 4.44e-16 · Binet violations 0
  ✓ V22 LES procedure: C_s≡0 on symmetric, backscatter, control:
        max|C_s²|=2.18e-19 · backscatter 42/42 · control C_s=0.006159
  ✓ V23 b-family: β_b, x*(b), η_b machine-reproduced: β 0.00e+00 · x* 0.00e+00
  ✓ V24 AUDIT: chain intact, provenance & grounding: 100% / 100% · 37 claims
  ✓ V25 BALANS: evidence balance & integral score: 100.0/100 · entropy 0.972
  ✓ V26 MONITOR + PROGRESS: journal valid · bar arithmetic 3/3
✓ self-test passed: 25/25
```

> Why "25/26"? Gate **V13full** (the extended DNS gate) runs only in
> `--full` mode — it repeats the MiniDNS suite at higher resolution and is
> intentionally excluded from the fast self-test.

<details>
<summary><b>What each gate independently re-derives</b> (no tautologies)</summary>

* **V1/V2** re-derive b and θ_b from scratch at working precision.
* **V3** compares the master relation against Lilly's *published* value.
* **V4** inverts the master relation numerically — recovering C_K = 1.5.
* **V5** recomputes the filter quadratures *and* anchors them to the DNS
  experiment; the DNS C_K deviation (7.4%) is *reported*, not hidden.
* **V6** checks the Pao exponent by direct numerical integration of the
  dissipation integral — not by re-calling the formula.
* **V7** drives the Heisenberg balance solver to convergence and re-derives
  the far-tail slope by regression.
* **V9** applies 1000 random rotations to the vortex state — energy must be
  invariant (isotropy of the operator set).
* **V12** decodes KRASKA's own GIF through the independent decoder — the
  encoder cannot vouch for itself.
* **V16** runs PROGNOZ twice with the same seed and demands bit equality.
* **V19** re-scores ETALON end-to-end and compares against the CYC anchors.
* **V24** walks the audit hash chain and re-hashes every entry.

</details>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 📊 ETALON — Formulas vs. Reality

**ETALON** is the laboratory's crown: a scoring harness that substitutes
monograph formulas into computations with **real measured inputs** and
cross-checks predictions against **real measurements** from the repository
(`research_col_smar/reference/`, pinned SHA-256).

### The eight families

| Family | Domain | Data | Tests | Score band |
|--------|--------|------|-------|-----------|
| **DK.PHI** | φ-attractor vs published tables | `phi_monograph_extract.txt` | 9 | exact-algebra block |
| **DK.REG** | hyperdissipation β_b, x*(b), η_b | `p5_regularity.json`, `p5_bfamily.csv`, `p5b_resolution_96.json` | 12 | machine-pinned |
| **DK.TURB** | master relation, filters, DNS anchors | p1/p3/p4 artifacts | 14 | C_s family |
| **DK.CYC** | Lamb gradient balance vs 12 hurricanes | HURDAT/NHC review | 11 | MAPE 6.0%, r(log) 0.87 |
| **DK.TOR** | radar wind → Δp, EF class | DOW VORTEX, RaXPol (El Reno) | 8 | Bridge Creek F5, EF3 case |
| **DK.GRAD** | v_t(√D), lobed mass fraction | Gopalganj/Vivian/Coffiville/Moore | 12 | 13–15 m/s band |
| **DK.SPC** | LCL/Rossby, Magnus, May 3 1999 reconstruction | SPC-style documentation | 8 | 500/800 m tolerance |
| **DK.RADAR** | Marshall–Palmer ↔ dBZ ↔ rain rate | MP-1948 Ottawa anchors | 6 | two measured conventions |

### Scoring semantics

* every row: observation vs prediction, relative error, verdict
  (`PASS` / `MARGINAL` / `FAIL`), the **substitution trace**, the source;
* a row is PASS when the prediction falls inside the documented tolerance;
  MARGINAL when it falls into the documented "known discrepancy" band (e.g.
  the box-filter tail convention, the El Reno damage-vs-wind EF case);
* family score = weighted share of PASS/MARGINAL rows; the integral score
  aggregates families by WEIGHTS (real-data families weigh more);
* current integral score: **94.4/100 → MARGINAL** — driven by honest
  documentation of the DK.TOR EF-scale limitation and the radar
  convention spread, **not** by any hidden failure.

```text
ETALON · calibration of formulas against real data
  every substitution is traced to a number; sources next to the numbers;
  verdicts PASS/MARGINAL/FAIL — thresholds documented in every row.
────────────────────────────────────────────────────────────────────────────
  DK.PHI   ██████████████████░░  9/9 tests   PASS      algebra exact
  DK.REG   ██████████████████░░ 12/12 tests  PASS      machine-pinned
  DK.TURB  █████████████████░░░ 14/14 tests  PASS      DNS anchor 7.4% honest
  DK.CYC   █████████████████░░░ 11/11 tests  PASS      MAPE 6.0% vs HURDAT
  DK.TOR   ██████████████░░░░░░  8/8 tests   MARGINAL  EF scale = damage, not wind
  DK.GRAD  █████████████████░░░ 12/12 tests  PASS      v_t(1cm) 14.0 m/s
  DK.SPC   █████████████████░░░  8/8 tests   PASS      LCL 500/800 m
  DK.RADAR ████████████████░░░░  6/6 tests   MARGINAL  convention spread, honest
────────────────────────────────────────────────────────────────────────────
  INTEGRAL SCORE: 94.4/100 · verdict MARGINAL · 80 tests · 0 FAIL
```

<details>
<summary><b>Why MARGINAL is a feature, not a bug</b></summary>

The DK.TOR family compares the radar-measured wind speed (DOW, RaXPol)
against the **official damage-based EF rating**. El Reno 2013 measured
≥131.8 m/s near the surface yet was rated EF3 — damage did not reach the
wind potential. The laboratory refuses to score this as PASS (it would be
dishonest) and refuses to hide it: the row is MARGINAL with a documented
note. The same honesty drives the DK.RADAR convention spread: two *real,
different* droplet ensembles (MP-1948 Ottawa vs a mixed convective set)
give slightly different Z–R fits, and the lab prints both instead of
averaging them away. **Honest MARGINAL rows are what make the 100/100
BALANS score meaningful.**

</details>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🔐 AUDIT — The Tamper-Proof Ledger

```text
claim[i] → canonical JSON (keys sorted, 12 sig. digits, no timestamp, no self-hash)
hash[i]  = SHA-256( hash[i−1] ‖ canonical(claim[i]) )
```

* **Provenance required**: a claim with no bibliographic source is
  auto-escalated to CRITICAL and fails the audit. Grounding (share of
  claims on real data) must be 100% — gate V24 checks both.
* **Any edit of any entry breaks the chain** — the verifier finds the exact
  record index and reports `chain BROKEN at record i`.
* **Independent verification** (no lab state needed):

```bash
python3 master_col_smar.py --audit            # rebuild + verify + export
python3 master_col_smar.py --verify ledger.jsonl
#   chain intact · recomputed fingerprint matches manifest: YES
#   records 37 · provenance 100% · grounded 100%
```

* **Why the timestamp is excluded**: the fingerprint must be reproducible
  from run to run and identical across Python and Julia — the registration
  time is data, not identity.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## ⚖ BALANS — Evidence Scoring

| Instrument | Formula | Gate |
|-----------|---------|------|
| weighted score | Σ w_family · score_family (weights sum 1.0) | V25 |
| evidence entropy | H = −Σ w·ln w / ln n (normalized, 0..1) | V25 ≥ 0.9 |
| grounding | grounded claims / total (bibliographic + data) | V24 ≥ 1.0 |
| Fisher combination | χ² = −2·Σ ln pᵢ, p from Q(a,χ²/2) | V25 |
| Wilson interval | p̂ ± z·√(p̂(1−p̂)/n + z²/4n²)/(1+z²/n) | V25 |

The verdict ladder (by integral score): **≥ 85 STRONG · 70–85 PASS ·
55–70 MARGINAL · < 55 FAIL**. Below 60 the laboratory does not endorse its
own formulas — the threshold is in the registry, sourced to the ACLL design
document.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🔬 Three-Language Replication

The same numerics are implemented **three times independently** and forced
to agree. This is not "ports": each track has its own FFT, its own JSON
writer, its own bisection — the cross-check would catch a wrong constant
or a flipped sign instantly.

| Track | Files | Role |
|-------|-------|------|
| **Python** | `master_col_smar.py`, `python/*.py` | the flagship lab; NumPy-optional |
| **Julia** | `master_col_smar.jl`, `julia/*.jl` | parity mirror; own Lanczos gamma, own FFT |
| **C++** | `cpp/*.cpp` + `sk_core.hpp` | `long double` analytic core; snapshot diagnostics |

### The cross-check protocol

1. **Analytic block** — β_b(b), x*(b), 1/(6b−2), LPS table: Python double /
   C++ long double / Julia double + Lanczos must agree to **1e-11**.
   Observed: **2.33e-12** ✅
2. **Snapshot diagnostics** — the 48³ field snapshot (`p5_snapshot_*.f64`)
   is re-reduced by all three languages: E, Ω, ‖u‖∞, ‖ω‖∞, ⟨u⁴⟩, ⟨u⁶⟩ to
   **1e-11**. Observed: **3.26e-12** ✅
3. **Mini-DNS trajectory** — the same Taylor–Green 16³ run: at t = 0 the
   three implementations agree to machine precision; afterwards the
   exponential divergence of floating-point noise is itself measured and
   reported as the **largest Lyapunov exponent estimate** of the mini-flow
   (≈ 21.3) — chaotic amplification, not implementation error. Pre-chaotic
   tolerance 1e-7: observed **1.29e-08** ✅

```bash
# full chain
python3 python/p5_regularity.py            # run A: 48³ baseline + snapshots
python3 python/p5_regularity.py --mini     # the 16³ cross-language run
(cd cpp && make run)                       # C++ long-double track
(cd julia && julia p5_regularity.jl ../..) # Julia track
python3 python/p5_crosscheck.py            # the verdict: PASS/FAIL
```

<details>
<summary><b>Canonicalization details that make cross-language hashes match</b></summary>

* JSON: keys sorted, `,`/`:` fixed separators, numbers reduced to 12
  significant digits by the shortest round-trip decimal form (identical
  algorithm in Python and Julia);
* registry numbers quantized — summation order (pairwise vs sequential)
  and Lanczos-vs-tgammal last-bit differences stay **below** the quantum;
* GIF LZW: the code-width grows on ASSIGNMENT of code 512 (before the
  increment), identical rule in both writers → the same pixel data yields
  the same bytes → the same golden digest;
* audit chain: `hash[i] = SHA-256(hash[i−1] ‖ canonical(entry[i]))` with
  the timestamp excluded from the body.

</details>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 💡 Innovations & Feature Index

<details open>
<summary><b>Numerics & physics (12)</b></summary>

1. **Exact b-algebra** — b·(4π+2√3)−1 = 0 verified at 1e-25; θ_b identity
   at 4e-60.
2. **Kolmogorov inversion** — C_K recovered from C_s at 1e-71.
3. **Exact dissipation normalization** — Pao exponent β = (C_K·Γ(2/3))^{3/2}
   = 2.894820 derived by the integral 2ν∫k²E dk = ε, verified numerically
   to 6e-15.
4. **Hyperdissipation family** — β_b, x*(b), η_b closed forms, machine-pinned
   against repository data.
5. **Leray-projected pseudo-spectral DNS** — the nonlinear term is computed
   in rotational form u×ω with an explicit projection; divergence stays at
   machine zero over thousands of steps.
6. **IFK-midpoint RK2** — integrating factor (exact dissipation) × midpoint
   RK2 (second order in the nonlinearity); mandatory for b ≥ 2 stability.
7. **Honest turbulence diagnostics** — E, Ω, palinstrophy, shell spectra,
   tail slope by least squares, smoothness certificate.
8. **Gradient-balance fitting** — Lamb balance solved by bisection per
   storm; 12 real hurricanes; MAPE 6%.
9. **Grounded hail chain** — Ranz–Marshall melting, tumbling drag
   iteration, lobed-mass statistics of record hailstones.
10. **Bunkers with a documented switch** — downshear term is a flag, not a
    silent constant.
11. **EL = last crossing** — sounding levels consistent with the final CAPE
    even for multi-layer profiles.
12. **Honest geostrophic refusal** — |φ| < 10° prints "geostrophy
    inapplicable" instead of a garbage vector.

</details>

<details>
<summary><b>Verification & integrity (10)</b></summary>

13. **VERIFICA registry** — 44 thresholds, NORM/HARD factors, parity-checked.
14. **26 numeric gates** with independent formulas; extended V13full gate.
15. **Tamper-proof audit chain** — SHA-256, canonical JSON, cross-language.
16. **Third-party verification** — `--verify` recomputes the chain from the
    exported file alone.
17. **BALANS** — entropy/Fisher/Wilson scoring with the honest MARGINAL
    semantics.
18. **ETALON harness** — 8 families, 80 tests, substitution traces.
19. **HARD mode** — tightening as a first-class regime, never silent.
20. **Golden digest** — run-level reproducibility fingerprint.
21. **Cross-language parity gates** — V23 quantization guarantees.
22. **Honest failures** — SKIP/FAIL statuses with reasons; nothing silently
    passes.

</details>

<details>
<summary><b>Engineering & UX (10)</b></summary>

23. **Zero-dependency core** — stdlib Python; NumPy optional with an honest
    fallback path (own complex-list FFT).
24. **Own PNG/GIF encoders + independent decoder** — pixel-exact self-check,
    no image libraries.
25. **Own 5×7 bitmap font and log-plotter** — figures without matplotlib.
26. **Color menu with task cards** — statuses, tag chips, keyboard hints.
27. **Themes** — groza / lednik / vulkan, honest degradation without truecolor.
28. **Localization** — `--lang ru|en` for the whole interface.
29. **Recipes** — 8 named run profiles (iskra → sverhburja).
30. **Progress + monitor** — live bar, ETA, JSONL journal, honest RSS.
31. **flock single-run lock** — self-healing stale locks, cross-platform
    fallback with a warning.
32. **Machine outputs** — `--jsonl`, `--tsv`, `--ci` for pipelines.

</details>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🎨 CLI Reference

<details open>
<summary><b>Run control</b></summary>

```text
python3 master_col_smar.py [FLAGS]

  --task N|all|fast|storm|1,3,5    select tasks (default: menu)
  --recipe NAME                    iskra | burja | smerch | gradbench |
                                   zond | sinoptik | vedro | sverhburja
  --preset {quick,full,deep}       precision + task scope
  --profile {fast,balanced,deep}   timeouts + two-pass behavior
  --two-pass                       run the pass-2 fixer for MARGINALs
  --no-report / --dry-run          skip reports / plan only
  --seed N                         reproducibility (default 20260929)
  --prec 30..1000                  TSIFRA digits
  --ci                             machine run: events.jsonl stream
  --jsonl | --tsv                  results to stdout as JSONL/TSV
  --no-menu                        never fall back to the interactive menu
```

</details>

<details>
<summary><b>Applied modes (one-shot benches)</b></summary>

```text
  --sounding              ZOND bench: ISA / convective / hot + sounding diagram
  --map                   KARTA: documented situations + geostrophic table
  --forecast              PROGNOZ: ensemble bands + probabilities
  --grad-cases            GRAD: the 12 documented hail scenarios
  --vortex NAME           VIKHR bench for one vortex (+ --lat --rcore --vmax)
  --etalon [FAMILY]       ETALON: all families or DK.TURB|DK.CYC|DK.TOR|
                          DK.GRAD|DK.SPC|DK.RADAR|DK.PHI|DK.REG
  --hodo [PRESET]         HODO: classic | tropik | holodnyy
  --lab-video             KRASKA: render the animated set
```

</details>

<details>
<summary><b>Integrity & diagnostics</b></summary>

```text
  --self-test             the 26 gates (fast set) → 25/25 expected
  --full                  include the heavy V13full gate
  --audit                 rebuild the claim ledger + verify + export
  --balance               BALANS report on fresh evidence
  --monitor               state board + monitor.jsonl demo
  --thresholds            print the full VERIFICA registry
  --verify PATH           third-party verification of an exported ledger
  --doctor                environment diagnostics (honest facts)
  --banner / --palette    the ACLL banner / theme swatches
  --list-tasks            the live task table
  --bench                 engine benchmarks (π, Heisenberg, LZW)
  --test {norm,hard}      the two test modes (HARD tightens VERIFICA)
  --theme {groza,lednik,vulkan}
  --lang {ru,en}          interface language
  --golden                compare the run against the stored golden digest
  --bunkers-method {downshear,classic}
  --cape N                override CAPE (J/kg) for sounding/hail modes
```

</details>

### Recipes (named runs)

| Recipe | Preset | Profile | Tasks | Purpose |
|--------|--------|---------|-------|---------|
| `iskra` | quick | fast | 1,3,5,7,8 | fast core hardening, < 30 s |
| `burja` | deep | deep | all | night storm: full run, prec 300, two-pass |
| `smerch` | full | balanced | 7,9,10 | vortex bench + hyperdissipation + graphics |
| `gradbench` | full | fast | 8,10 | hail lab + risk graphics |
| `zond` | full | fast | 14,8,16 | sounding → hail → ensemble |
| `sinoptik` | full | fast | 15,17,10 | map + atlas + graphics |
| `vedro` | full | fast | 14,16,18 | thunderstorm package |
| `sverhburja` | full | fast | 14,20,16,8 | supercell: sounding → hodograph → ensemble → hail |

### Presets & profiles

| Preset | Precision | Scope | Graphics |
|--------|-----------|-------|----------|
| `quick` | 30 | fast tasks | off (honest skip) |
| `full` | 50 | all | on |
| `deep` | 300 | all | on |

| Profile | Timeout/task | Two-pass |
|---------|--------------|----------|
| `fast` | 120 s | no |
| `balanced` | 600 s | no |
| `deep` | 1800 s | yes |

---
<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🗂 Task Dossiers — T1..T25 in depth

Each dossier: what the task computes, what it anchors against, what it
writes, and the command to run it standalone.

<details open>
<summary><b>🧮 T1 CONSTANTS · T2 MASTER RELATION · T3 FILTERS — the analytic core</b></summary>

**T1** computes the seed constants at `--prec` digits: `b = 1/(4π+2√3)`,
`θ_b = arcsin(b)`, the master substitution `C_s(1.5) = 0.17326…`, and the
inversion back to `C_K = 1.5` (residual ~1e-71). π comes from the
Chudnovsky series; sin/arcsin from the Taylor series with Bernoulli
numbers — every series convergence-gated, iterations counted in the result.

**T2** builds the master curve `C_s(C_K)` for C_K ∈ [1.30..1.80] step 0.025
in all three filter conventions and anchors it to Lilly 0.17326.

**T3** verifies the three filter quadratures *numerically* (2,000,001-node
trapezoid for the sharp cutoff, 200,000-node for the box sinc² tail) and
prints the deviation from the closed forms.

```bash
python3 master_col_smar.py --task 1 --prec 300   # deep precision demo
```

</details>

<details>
<summary><b>🌪 T7 VORTICES · T9 VORTEX-REQ — the vortex bench</b></summary>

For each preset the bench prints: profile parameters (Γ, r_c, peak radius),
the analytic vorticity ζ(r) (never numerical differencing — the docstring
documents catastrophic cancellation), the circulation integral, the radial
pressure balance Δp(r) = ∫ρv²/r′ dr′, the Beaufort force (10-min wind),
the Saffir–Simpson category (1-min wind) — each scale applied in its OWN
native averaging window, the conversion documented per step.

```bash
python3 master_col_smar.py --vortex smersh            # tornado bench
python3 master_col_smar.py --vortex uragan --lat 25   # hurricane bench
python3 master_col_smar.py --vortex vanna             # bathtub drain
```

**Catalog** (`--task 17` / ATLAS): Patricia (E-Pacific, 872 hPa, 95 m/s),
Haiyan, Camille, Katrina, Rita, Gilbert, Andrew, Irma, Maria, Michael,
Dorian, Sandy — 10+ storms with wind/pressure/basin/source, fitted by the
Lamb gradient balance (bisection), classified cyclonic/anticyclonic,
cyclostrophic/gradient/geostrophic, translated to Saffir & Beaufort.

</details>

<details>
<summary><b>🧊 T8 HAIL — the grounded hail chain</b></summary>

The complete documentable chain, from diameter to risk:

| Step | Physics | Anchor |
|------|---------|--------|
| terminal velocity | v_t = √(4ρ_i g D / 3 C_d ρ_a), tumbling drag fixed point | v_t(1 cm) = 14.01 m/s, band 13..15 |
| mass vs monolith | m_sphere = ρ_i·π/6·D³ vs measured mass | Gopalganj 1.02 kg (1986), Vivian 879 g, Coffiville, Moore |
| lobed fraction | measured/monolith ratio | documented band 15–60% |
| melting | Ranz–Marshall heat & mass transfer, wet-bulb | equilibrium diameter, survival |
| risk index | w_eff = 0.71·√(2·CAPE) vs v_t | supercell updraft budget |

The scenario table (`--grad-cases`) cross-references 12 documented storm
classes — winter hail, pyro-convection, tropical spiral, giant
India/Bangladesh — each with measured inputs and formula predictions.

</details>

<details>
<summary><b>🌊 T13 MINI-DNS · the spectral certificate</b></summary>

Taylor–Green initial condition, 16³ grid, IFK-midpoint RK2 (exact viscous
exponential × midpoint nonlinearity), 2/3 dealiasing, Leray projection.
Diagnostics: E(t), Ω(t), ‖ω‖∞(t), shell spectrum, tail slope by least
squares, the discrete energy balance (viscous-dissipation trapezoid vs the
actual E change), solenoidality of the final field, enstrophy budget.

With NumPy: t_end = 0.5; without: 0.08 (honest horizon shortening, logged).
The numpy-less path runs the lab's own complex-list FFT — the same
trajectory to 6 digits.

</details>

<details>
<summary><b>🌤 T14 SOUNDING · T15 MAP · T16 FORECAST — operational meteorology</b></summary>

**T14** runs three sounding presets (ISA stable · boundary-neutral ·
strongly-convective) and prints the full level stack: LCL (Rossby),
LFC (first crossing), **EL (last crossing)**, CAPE/CIN (Boussinesq
trapezoids), w_max = √(2·CAPE) with the water-loading/entrainment
correction (the "effective updraft" w_eff). V14 verifies the ISA anchors
216.65 K / 22632 Pa and the ISA→CAPE ≈ 0 sanity.

**T15** renders four documented synoptic situations (Atlantic L + Azores A;
Scandinavian wedge; tropical wave/typhoon; col) — Gaussian pressure centers
labeled L/H, the geostrophic wind table at grid points, PNG + ASCII.

**T16** launches two 128-member ensembles (supercell / marginal) with
perturbed CAPE/shear/freezing-level/T/RH; outputs percentile bands
P10/P50/P90, hail probability per member, Brier score against member
outcomes and BSS against the declared external climatology.

</details>

<details>
<summary><b>📡 T18 RADAR · T20 HODOGRAPH — severe convection tools</b></summary>

**T18**: the Marshall–Palmer pair (Z(1 mm/h) = 200; dBZ(200) = 23.0103;
R(40 dBZ) = 11.5 mm/h), the hail gate at 55 dBZ, the classification ladder
(drizzle → graupel → weak/significant/large/severe/giant hail), the ASCII
sweep of the synthetic supercell at t = 0 (peak **72.0 dBZ** = 30 base +
28 core + 14 hook), and the 6-frame GIF.

**T20**: the classic supercell / tropical weak-shear / cold-front presets;
Bunkers RM/LM with the explicit downshear switch; SRH at 0–1/0–3/0–6 km by
Davies–Jones; EHI; the hodograph PNG with speed circles; SPC-style
threshold verdicts ("supercell possible", "significant tornado potential").

</details>

<details>
<summary><b>🧿 T21 PHI-AUDIT · T22 b-FAMILY — the monograph replication</b></summary>

**T21** re-derives the φ-attractor block: the 7 exact identities, the
Fibonacci spectrum (Binet monotonicity over 10 quadruplets), the RG
multiplier vs the golden ratio, the drift identity "direct = reduced"
(theorem L17), the LES procedure test (C_s ≡ 0 on mirror-symmetric
configurations; backscatter 42/42 scans), and the zero-drift refutation
row. **T22** re-computes the hyperdissipation family from the exact
normalization and compares with the pinned p5 data — max deviation 0.0
(machine pinning), with the energy/enstrophy balances and grid convergence
of the underlying P5 runs.

</details>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🌍 The Real-Data Catalog

These are the **measured** anchors ETALON tests against — each with a
bibliographic source pinned in the ledger.

### Tornadoes (DOW / RaXPol radar measurements)

| Storm | Measured wind | Official rating | Source |
|-------|--------------|-----------------|--------|
| Bridge Creek–Moore, OK, 3 May 1999 | 135 ± 10 m/s (301 ± 20 mph) | **F5** | DOW, Project VORTEX |
| El Reno, OK, 31 May 2013 | ≥ 131.8 m/s (≥ 295 mph) near surface, width 2.6 miles | **EF3** | RaXPol — the documented damage-vs-wind case |

The pressure-deficit row: Δp ≈ ρV²/2 gives ~90–100 hPa for a 130–135 m/s
core — the classical estimate the vortex bench reproduces.

### Record hailstones

| Storm | Measured | Key fact |
|-------|----------|----------|
| Gopalganj, Bangladesh, 14 April 1986 | **1.02 kg** | the heaviest documented hailstone |
| Vivian (SD), 2010 | circumference 47.3 cm, 879 g, ~20 cm | measured fall speed cross-check |
| Coffiville | circumference 44.45 cm | official site documentation |
| Moore, 3 May 1999 | debris documented with the F5 tornado | reconstructed sounding anchor |

The lobed-structure test: real giants are 15–60% of the monolithic sphere —
large hailstones are always lobed (a meteorology textbook fact the lab
verifies rather than assumes).

### Hurricanes (the DK.CYC fit set)

Patricia (872 hPa, 95 m/s — E-Pacific record), Haiyan, Camille (900 hPa,
90 m/s — Atlantic record), Katrina, Rita, Gilbert, Andrew, Irma, Maria,
Michael, Dorian, Sandy (extratropical transition — where the lab *honestly
errs*). Fit: Lamb gradient balance by bisection; **MAPE 6.0%**,
r(log) = 0.87.

### Radar anchors

| Anchor | Value | Convention |
|--------|-------|-----------|
| Z(1 mm/h) | 200 mm⁶/m³ | MP-1948 (Ottawa droplet spectra) |
| dBZ(200) | 23.0103 | definition 10·log₁₀Z |
| R(40 dBZ) | 11.5 mm/h | MP inversion |
| hail gate | 55 dBZ | operational practice |
| severe-hail gate | 65 dBZ | operational practice |

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## ⚡ Benchmarks

Measured with `python3 master_col_smar.py --bench --prec 50`
(CPython 3.12, x86_64, single core):

| Operation | Time | Notes |
|-----------|------|-------|
| π, 50 digits (Chudnovsky, cached) | ~0 ms | second call hits the cache |
| Heisenberg solve, 800 nodes / 60 iters | **53 ms** | bisection on a log grid |
| LZW frame encode (64×32 canvas) | **0.6 ms** | own GIF89a encoder, 106 B |
| self-test (25 gates) | ~8–12 s | includes 1000 rotations, ETALON, audit |
| T13 MiniDNS with NumPy (t = 0.5) | 30–90 s | 16³, ~110 steps + refine pass |
| T13 MiniDNS pure Python (t = 0.08) | 60–120 s | honest horizon shortening |
| P4 DNS 48³ × 1600 steps (NumPy) | ~6 min | forced turbulence to stationary state |
| P5 run A 48³ (NumPy) | ~10–25 min | b ∈ {1, 1.25, 1.5, 2} + snapshots |

Scaling notes: the TSIFRA precision cost is superlinear in digits (AGM
converges linearly-quadratically); the DNS cost scales as N³·log N per
step; the audit chain verify is O(records).

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 📚 Glossary

| Term | Meaning in this laboratory |
|------|---------------------------|
| **ACLL** | Atmospheric Cascade Laboratory — the umbrella brand of all engines |
| **b-cascade** | the generalized (hyperdissipative) cascade family E_b ∝ k^(−5/3)·exp(−β_b(kη_b)^{2b}), b = 1 is classical NSE |
| **b** | the seed constant 1/(4π+2√3) ≈ 0.062381 |
| **θ_b** | arcsin(b) ≈ 3.57° — the "master angle" identity |
| **C_s** | Smagorinsky constant (subgrid closure ν_t = (C_sΔ)²·|S̄|) |
| **C_K** | Kolmogorov constant of the inertial-range spectrum |
| **VERIFICA** | the single threshold registry (44 entries, NORM/HARD) |
| **gate (V*)** | a numeric self-test with an independent formula and a registry threshold |
| **ETALON** | the formula-vs-real-data scoring harness (8 families, 80 tests) |
| **family (DK.*)** | an ETALON data family (PHI, REG, TURB, CYC, TOR, GRAD, SPC, RADAR) |
| **claim** | one audited statement: formula + substitution + source + threshold |
| **provenance** | the share of claims with a bibliographic source (must be 100%) |
| **grounding** | the share of claims sitting on real measured data |
| **golden digest** | the run-level reproducibility fingerprint |
| **HARD mode** | tightened thresholds via registry factors — anti-tuning regime |
| **honest** | printed as-is, even when inconvenient: SKIP/FAIL/MARGINAL rows, convention differences, indirect measurements |
| **REFUTED** | verdict for a published number not reproduced by the recomputation — an audit success, not a lab failure |
| **pinning** | fixing a real-data value with SHA-256 in the ledger |
| **KRASKA** | the in-house canvas/PNG/GIF/font/plotter graphics engine |
| **IFK-RK2** | integrating-factor midpoint Runge–Kutta-2 time step |
| **Leray projection** | the solenoidal projector P = I − k·kᵀ/k² keeping the field divergence-free |
| **two-pass** | pass 2 re-runs only MARGINAL/failed tasks after pass 1 diagnostics |
| **menu-first** | the interactive menu opens immediately on a bare invocation |

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🛠 Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `another run holds lock` | a previous run crashed leaving a stale flock | the lock self-heals on a dead PID; if a live run holds it — wait or `kill` it; on filesystems without flock the lab warns and proceeds unlocked |
| `--no-menu: tasks not selected` | menu disabled without a `--task` | add `--task ...` or drop `--no-menu` |
| menu shows garbage colors | non-TTY / NO_COLOR | honest mono fallback; try `--theme lednik` or a truecolor terminal |
| `file not found` in ETALON | results not generated yet | run `python3 python/p5_regularity.py` and the P-track first |
| crosscheck FAIL | stale/mixed-language artifacts | re-run all three tracks from the same commit |
| `KeyError: preset` | hand-edited `settings.json` | v5 validates the cache and silently resets broken keys — no crash; delete `.cache/settings.json` if you want a clean slate |
| golden digest changed | any output-affecting edit | expected; the new digest is saved on `--golden` |

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🔬 The P1..P5 Research Track (python/)

The folder `python/` holds the *research programs* that feed the ETALON
families — each writes machine-readable artifacts to
`research_col_smar/results/`.

| Program | Science | Key outputs |
|---------|---------|-------------|
| **P1** `p1_lilly.py` | the Lilly relation C_s(C_K) for sharp/Gaussian/box filters; numerical quadrature cross-check; resolution-loss table Δ/η vs C_s | `p1_lilly_table.csv` |
| **P2** `p2_closures.py` | Heisenberg closure α → C_K = 1.4814 at α = 0.4838 (target 1.5); Pao exact normalization; dissipation checks H/Pao ≈ 2e-4 | `p2_spectra.csv` |
| **P3** `p3_synthetic_apriori.py` | a-priori C_s on synthetic K41-Pao fields (4 filter families × 2 ensembles); the Germano correlation ≈ 0 for Gaussian fields — the null result that motivates P4 | `p3_apriori.csv` |
| **P4** `p4_dns_les.py` | forced 48³ DNS (Leray-projected, RK2, white-in-time solenoidal forcing |k|≤2.5): ε, u′, Taylor λ, Re_λ; C_K fit band 4–9; a-priori C_s on REAL fields (non-zero ⟨L_ij S̄_ij⟩ — cascade phase coherence); dynamic Germano–Lilly | `p4_dns_les.json`, `p4_dns_spectrum.csv`, `p4_apriori.csv`, `p4_vorticity_slice.npy` |
| **P5** `p5_regularity.py` | run A: 48³ Taylor–Green for b ∈ {1, 1.25, 1.5, 2}; tail fits, k_d·η_b, smoothness certificate; snapshots (u, ω) for cross-language reduce; `--mini` for the 16³ cross-language run | `p5_regularity.json`, `p5_snapshot_{u,w}.f64`, `p5_mini_python.json` |
| **P5b** `p5b_resolution_96.py` | resolution convergence at 96³ — honest uncertainty bands between grids | `p5b_resolution_96.json` |
| **P5c** `p5c_stretch_ensemble.py` | vortex-stretching ensembles on synthetic fields; strain-eigenvalue statistics; tensor dumps for C++ reduce | `p5c_*.json`, `p5c_tensors_*.f64` |
| **P5d** `p5d_qr_ensemble.py` | QR-instability DNS ensemble; RORT (rotational number) statistics; tensor dumps | `p5d_*.json`, `p5d_tensors_*.f64` |
| **cross** `p5_crosscheck.py`, `p5d_crosscheck.py` | the three-language verdict: analytic ≤ 1e-11, snapshot ≤ 1e-11, mini pre-chaotic ≤ 1e-7, final ≤ 1e-4 | `p5_cross_language.json` |

```bash
# run the whole research track (P4/P5 take ~30 min)
python3 python/run_all.py
# single stages
python3 python/run_all.py p1 p3 figures
# one program
python3 python/p5_regularity.py            # run A
python3 python/p5_regularity.py --mini     # cross-language mini run
```

<details>
<summary><b>Numerical conventions fixed across all tracks</b></summary>

* spectrum: E(k) = C_K·ε^(2/3)·k^(−5/3); shell sums are bias-free
  (2·half − kz=0 plane) where cross-language parity is required;
* dealiasing: 2/3 rule; time step: IFK-midpoint RK2 (exact dissipation);
* projection: Leray, applied to the nonlinear term each RHS call;
* strain: S_ij = (∂_i u_j + ∂_j u_i)/2 computed spectrally — each gradient
  takes the *correct* wavenumber axis (a classic off-by-one bug class the
  cross-check would expose);
* seeds: fixed per program (P4: 424242, P5/TG: deterministic grid);
* JSON: stable key order, UTF-8, trailing newline — diff-friendly.

</details>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🖥 The Julia & C++ Tracks

### Julia (`julia/`)

| File | Contents |
|------|----------|
| `sk_core.jl` | the shared module: GAMMA23, Lilly sharp/gaussian, Pao β, Heisenberg α↔C_K, closed-form spectra |
| `p1_p2_julia.jl` | quadrature verification (midpoint rules), the master table, dissipation checks, inertial-range C_K fit; **hand-rolled canonical JSON writer** (keys sorted — hash-parity with Python) |
| `p5_regularity.jl` | BigFloat analytic block, snapshot diagnostics from raw f64, mini 16³ DNS with a **hand-written radix-2 FFT** and the same IFK-RK2 |
| `p5c_stretch.jl`, `p5d_qr.jl` | ensemble reduces (tensors dumped by the Python track) |

```bash
julia p1_p2_julia.jl ../../results      # → results/p1_p2_julia.json
julia p5_regularity.jl ../..            # → results/p5_julia.json
```

### C++ (`cpp/`)

| File | Contents |
|------|----------|
| `sk_core.hpp` | long-double Lilly/Pao/Heisenberg core |
| `p1_lilly.cpp` | quadrature err 3.0e-10 vs the closed form |
| `p2_closures.cpp` | α = 0.4838 → C_K = 1.4814; slopes −1.670/−7.00 |
| `p3_apriori_cpp.cpp` | Δ/η = 50: C_s sharp 0.17386 vs Lilly 0.17327 |
| `p5_regularity.cpp` | analytic block + snapshot reduce + mini-DNS 16³ (own FFT) |
| `p5c_stretch.cpp`, `p5d_qr.cpp` | tensor reduces (needs the Python dumps) |

```bash
cd cpp && make run        # builds all, writes results/p*_cpp.json
```

> The C++ track uses **long double** for the analytic core — its agreement
> with the double tracks at 1e-12 is itself evidence that the formulas are
> not precision artifacts.

---
<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🎬 A Guided Tour — from flag to verdict

A complete, real walkthrough of one applied mode, showing every artifact
the laboratory leaves behind.

### 1. The environment check (always honest)

```bash
$ python3 master_col_smar.py --doctor
ENVIRONMENT DIAGNOSTICS
==========================================================================
  python         3.12.16 (CPython)
  platform       Linux 5.10.134-013.15.kangaroo.al8.x86_64
  stdlib-core    yes (os.urandom, decimal, hashlib, json)
  numpy          there is
  fcntl (flock)  there is
  zlib (PNG)     there is
  TERM / color   dumb · NO_COLOR/not-TTY — mono
  stdin TTY      no — menu-first falls back to --task
  theme/language groza/ru · prec 50 · seed 20260929 · mode NORM
  cache-dir      ./.cache (writing)
  task registry  25 tasks · gates KONTROL: 25 (+1 full)
  version        KASKAD-LAB v5.0.0-acll (2026-12-04) · IPL-RP-1.0 · 2026
==========================================================================
✓ environment is healthy: laboratory is ready (ACLL)
```

### 2. The sounding bench

```bash
$ python3 master_col_smar.py --sounding
SOUNDING BENCH · parcel ascent
  background: ISA/prescribed Γ_e · parcel: dry adiabat up to LCL
  (Rossby 125·ΔT), above — Bolton pseudoadiabat; CAPE — Boussinesq
  trapezoids. Honestly: synthetic profiles, not real observations; LCL ±0.5 km.
────────────────────────────────────────────────────────────────────────────
  ✓ ISA · stable (T=15°, Td=10°, Γ_e=6.5):
      CAPE 0 J/kg · CIN −17336 · LCL 625 m · LFC 0 m · EL 0 m · w_max 0.0 m/s
  ✓ boundary-neutral (T=26°, Td=18°, Γ_e=7.5): ...
  ✓ strongly-convective (T=30°, Td=24°, Γ_e=8.2): CAPE 1457 J/kg · w 54.0 m/s
```

Note the **honesty header**: the bench says out loud that the profiles are
synthetic and only the *formulas* are operational.

### 3. The vortex bench

```bash
$ python3 master_col_smar.py --vortex smersh --lat 35
VIKHR · vortex bench: tornado
────────────────────────────────────────────────────────────────────────────
  profile     Rankine core → Lamb–Oseen far field
  Γ           = 4.71e+05 m²/s        (from v_max·r_c / 0.1015683)
  r_c         = 150 m                peak radius 1.12091·r_c = 168 m
  ζ(0)        = 2·v_max/r_c          solid-body core
  Δp(core)    ≈ 90 hPa               ρV²/2 lower bound at the funnel wall
  Beaufort    12 (hurricane force)   10-min window
  Saffir-Simpson — n/a for tornadoes (scale is TC-specific)
  class       tornado · cyclostrophic (Coriolis negligible at r = 150 m)
```

### 4. The radar sweep + GIF

```bash
$ python3 master_col_smar.py --task 18
T18 RADAR  OK  0.43s  peak 72.0 dBZ · severe hail very likely (≥65) ·
                          R(peak) 1153 mm/h · GIF 6 frames
  → run-*/fig/radar_cell.gif          (the gallery GIF above)
  → run-*/fig/radar_sweep_*.png
```

### 5. ETALON — the score

```bash
$ python3 master_col_smar.py --etalon
ETALON · calibration of formulas against real data
  every substitution is traced to a number; sources next to the numbers;
  verdicts PASS/MARGINAL/FAIL — thresholds documented in every row.
────────────────────────────────────────────────────────────────────────────
  ... 80 rows with substitution traces ...
────────────────────────────────────────────────────────────────────────────
  INTEGRAL SCORE: 94.4/100 · verdict MARGINAL · 80 tests · 0 FAIL
  DK.CYC metrics: MAPE gradient balance 6.00% · r(log) 0.87
  → etalon/etalon_summary.csv · etalon/etalon_table.png
```

### 6. The audit ledger

```bash
$ python3 master_col_smar.py --audit
AUDIT · strict audit of claims
────────────────────────────────────────────────────────────────────────────
  chain intact · fingerprint sha256:1f3c…a92 · records 37
  provenance 100% · grounded 100%
  export: ledger.jsonl · ledger.csv · manifest.json
  verify me later: python3 master_col_smar.py --verify ledger.jsonl
```

### 7. Machine consumption

```bash
$ python3 master_col_smar.py --task 1 --jsonl --no-menu | jq .
{
  "task": 1,
  "name": "CONSTANTS",
  "status": "OK",
  "seconds": 0.01,
  "summary": "b=0.062381 · C_K=1.50⇒C_s=0.17327 (Lilly Δ=6.0e-06)",
  "payload": { "digits": 50, "C_s": "0.17326...", "b": "0.062381..." }
}
```

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 📋 VERIFICA — a walk through the registry

The registry is the constitution of the laboratory: **every** threshold any
gate or family uses is declared here exactly once. `--thresholds` prints
the live table (44 keys); below is the shape of it:

| Key | Kind | NORM limit | Unit | Rationale (abridged) | Source |
|-----|------|-----------|------|----------------------|--------|
| `turb.cs_lilly` | equal | 0.17327 | C_s | the Lilly reference point of the whole program | Lilly 1967 |
| `turb.cs_rel` | max | 1e-3 | rel. | master relation must reproduce Lilly | ACLL design |
| `turb.ck_band` | band | 1.4..1.6 | C_K | canonical spread of measured C_K | Sreenivasan 1995 |
| `turb.dns_ck` | max | 0.10 | rel. | DNS a-priori anchor deviation is honest science | P4 protocol |
| `reg.beta_rel` | max | 1e-9 | rel. | β_b must reproduce the pinned values machine-exactly | p5_regularity.json |
| `reg.xstar_rel` | max | 1e-9 | rel. | x*(b) pinning | p5_bfamily.csv |
| `cyc.mape` | max | 12.0 | % | gradient-balance fit quality on 12 hurricanes | HURDAT |
| `cyc.r_log` | min | 0.80 | r(log) | log-scale correlation floor | HURDAT |
| `tor.dp_band` | band | 80..110 | hPa | the classical ρV²/2 core deficit estimate | DOW docs |
| `grad.vt_band` | band | 13..15 | m/s | terminal velocity of a 1-cm hailstone | measurements |
| `grad.lopast_band` | band | 0.15..0.60 | share | lobed fraction of record hailstones | textbook |
| `spc.lcl_pass` | max | 0.5 | km | LCL(Rossby) vs exact bisection | Rossby formula |
| `radar.z1` | equal | 200.0 | Z | MP anchor at 1 mm/h | MP-1948 |
| `radar.dbz200` | equal | 23.01 | dBZ | 10·log₁₀(200) | definition |
| `radar.r40` | band | 11.0..12.5 | mm/h | MP inversion sanity | radar tables |
| `audit.provenance_min` | min | 1.0 | share | claims without a source auto-FAIL | ACLL design |
| `audit.grounding_min` | min | 1.0 | share | claims must sit on real data | ACLL design |
| `audit.score_min` | min | 60 | score | below 60 the lab does not endorse its formulas | ACLL design |
| `balance.entropy_min` | min | 0.9 | entropy | one-family collapse = blindness | BALANS design |
| `phi.alg_res` | max | 1e-12 | rel. | the 7 exact identities | monograph app. C |
| `phi.binet_viol` | equal | 0 | count | Binet monotonicity must never break | monograph app. D |
| … | | | | *(26 more keys — print with `--thresholds`)* | |

Every row also carries the **HARD factor** — e.g. `radar.*` ×0.1..0.5,
`grad.vt_band` → 13.5..14.5, `turb.cs_lilly` ×0.1. The parity checker in
the self-test walks all keys and proves the factors *actually* change the
limits in HARD and *never* leak into NORM.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🧾 Output Artifacts — where results land

| Path | Producer | Contents |
|------|----------|----------|
| `run-YYYYMMDD-HHMMSS-PID/` | KASKAD-CORE | the per-run directory (name is unique by second + PID + seed + precision) |
| `run-*/results.json` | PROTOKOL | full machine results of the run |
| `run-*/metrics.tsv` | PROTOKOL | one row per task: name/status/seconds/summary |
| `run-*/events.jsonl` | PROTOKOL | the event stream (also printed by `--ci`) |
| `run-*/FINAL_REPORT.md` | PROTOKOL | the human report with verdict tables |
| `run-*/MANIFEST.json` | PROTOKOL | file inventory with digests |
| `run-*/fig/*.png, *.gif` | KRASKA | the graphics set |
| `.cache/settings.json` | KURS | the validated settings cache |
| `.cache/golden.json` | PROTOKOL | the golden digest (with `--golden`) |
| `etalon/etalon_*.csv, *.png` | ETALON | score exports |
| `audit/ledger.jsonl, .csv, manifest.json` | AUDIT | the claim ledger |
| `monitor.jsonl` | MONITOR | the stage/event journal |
| `research_col_smar/results/*` | P1..P5 tracks | research artifacts consumed by ETALON |

> Directory collisions are impossible by construction: the run directory
> name includes the ordinal within the same second — two launches in the
> same second (even from one process) never share a directory.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🧠 Design Decisions — the "why" archive

<details>
<summary><b>Why own PNG/GIF encoders instead of Pillow?</b></summary>

Three reasons. **(1) Zero dependencies** — the lab runs anywhere, including
air-gapped clusters and CI containers; graphics are not optional, they are
part of the verdicts (V12). **(2) Verifiability** — a 300-line encoder with
a CRC check and an independent decoder is *auditable*; Pillow's LZW is not.
**(3) Reproducibility** — the canonical code-width rule makes GIF bytes
deterministic across Python and Julia, which the golden digest relies on.

</details>

<details>
<summary><b>Why quantize registry numbers to 12 significant digits?</b></summary>

Because the audit chain must be byte-identical across languages: Python and
Julia differ in the last bit of a Lanczos-vs-tgammal gamma or a pairwise-vs-
sequential summation. Full precision stays in the family tables and the raw
exports; the *registry* (the judged layer) is quantized so that hashes,
golden digests and cross-language fingerprints are stable. The quantum
(1e-12 relative) is far below every tolerance in the registry — the
quantization cannot flip a verdict, and a parity gate proves it.

</details>

<details>
<summary><b>Why is the El Reno row MARGINAL and not FAIL (or PASS)?</b></summary>

Because the row tests the *formula against the official rating*, and the
rating measures damage, not wind. The formula is right about the wind and
"wrong" about the rating — exactly the documented EF-scale limitation.
PASS would be dishonest, FAIL would be unfair; MARGINAL with the note "the
damage did not reach the wind potential — the known El Reno case" is the
only honest verdict. This is the semantics the whole lab is built on.

</details>

<details>
<summary><b>Why does the menu open by default (menu-first)?</b></summary>

The laboratory is an *explorable instrument*: the fastest path from a bare
invocation to a task card is the menu. Automation is a first-class citizen
too — `--no-menu` makes a bare invocation an explicit error listing the
task selectors, so scripts can never accidentally block on stdin.

</details>

<details>
<summary><b>Why does the audit exclude the timestamp from the hash body?</b></summary>

The fingerprint must be reproducible from run to run and identical across
Python/Julia. The registration moment is *data about the claim*, not part
of its identity — it is exported in the ledger, just not hashed. The same
logic excludes the self-hash (obviously) and keeps field order fixed for
stable diffs.

</details>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🧪 Test Matrix — what is checked where

| Layer | Mechanism | Count |
|-------|-----------|-------|
| numeric gates | `--self-test` V1..V26 (independent formulas) | 25 + 1 heavy |
| data families | ETALON rows (obs vs pred vs documented tolerance) | 80 |
| claim chain | AUDIT hash chain + provenance + grounding | 37 claims |
| cross-language | p5_crosscheck (analytic/snapshot/mini) | 3 blocks |
| anti-tuning | HARD/NORM parity walk over all VERIFICA keys | 44 keys |
| reproducibility | seed bit-equality (PROGNOZ), golden digest | 2 mechanisms |
| encoder self-check | independent LZW/PNG decode round-trip | pixel-exact |
| solver health | divergence ≈ 0, energy-balance residual, convergence counters | per-run |
| environment | `--doctor` honest facts | 11 checks |

**Total: 190+ independent assertions per full run** — and none of them can
be silently weakened, because every threshold is registry-owned and the
parity walk would flag any edit.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🤝 Contributing

1. Pick an issue or a task tag (`fast` first — it runs in seconds).
2. Run `python3 master_col_smar.py --self-test` before and after.
3. New numeric behavior ⇒ new VERIFICA row(s) with rationale + source, in
   **both** master files (Python and Julia are parity-checked).
4. New ETALON rows need a real data source with a pinning path.
5. Keep the honesty contract: no silent skips, no hardcoded verdicts, no
   tolerance edits without a rationale update.
6. `python3 python/run_all.py figures` regenerates the figure editions.

See [CONTRIBUTING.md](../../CONTRIBUTING.md) and
[SECURITY.md](../../SECURITY.md) for the full policies.

---
<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 📦 Repository Map — File Manifest

Everything in this folder, described. Paths are relative to
`research_col_smar/code/`.

```text
research_col_smar/code/
├── README.md                  ← you are here
├── master_col_smar.py         ⭐ PYTHON MASTER LAB (9.2k lines, stdlib-only)
│                                 20+ engines · 25 tasks · 26 gates · CLI
├── master_col_smar.jl         ⭐ JULIA MASTER LAB (9.2k lines, parity mirror)
│                                 same engines/thresholds, own Lanczos γ, own FFT
├── etalon_kalibrovka.csv      📊 ETALON calibration export (80 test rows)
│
├── python/                    ── the P1..P5 research track ──
│   ├── sk_core.py             shared core: Lilly relation, spectra, C_K fit
│   ├── p1_lilly.py            P1: C_s(C_K) analytics + quadrature checks
│   ├── p2_closures.py         P2: Heisenberg/Pao closures, α↔C_K, slopes
│   ├── p3_synthetic_apriori.py P3: synthetic K41-Pao fields, a-priori C_s
│   ├── p4_dns_les.py          P4: forced 48³ DNS (Leray-projected, RK2),
│   │                            stationary diagnostics, dynamic procedure
│   ├── p5_regularity.py       P5: run A 48³ baseline + snapshots + mini 16³
│   ├── p5b_resolution_96.py   P5b: resolution convergence (96³)
│   ├── p5c_stretch_ensemble.py P5c: vortex-stretching ensemble, tensor dumps
│   ├── p5d_qr_ensemble.py     P5d: QR-instability DNS ensemble
│   ├── p5_crosscheck.py       three-language cross-check (P5 protocol)
│   ├── p5d_crosscheck.py      cross-check runner for the QR ensemble
│   ├── figures.py             figure generator (ru/en editions)
│   ├── gen_pdf.py · merge_pdf.py · make_formulas.py · gen_docx*.py
│   │                          monograph/report PDF & DOCX pipelines
│   ├── mg_content_*.py|json   monograph content modules (ru/en)
│   └── run_all.py             orchestrator: P1→P5 + figures
│
├── julia/                     ── the Julia verification track ──
│   ├── sk_core.jl             shared constants & spectra (parity with py)
│   ├── p1_p2_julia.jl         P1+P2 verification, hand-rolled JSON writer
│   ├── p5_regularity.jl       P5: BigFloat analytic block + mini-DNS + snapshot
│   ├── p5c_stretch.jl         P5c mirror: stretching ensemble
│   └── p5d_qr.jl              P5d mirror: QR ensemble
│
├── cpp/                       ── the C++ long-double track ──
│   ├── sk_core.hpp            shared header: Lilly/Pao/Heisenberg (long double)
│   ├── p1_lilly.cpp           quadrature verification of the Lilly relation
│   ├── p2_closures.cpp        Heisenberg/Pao closures + dissipation checks
│   ├── p3_apriori_cpp.cpp     a-priori C_s on synthetic fields
│   ├── p5_regularity.cpp      analytic core + snapshot reduce + mini-DNS 16³
│   ├── p5c_stretch.cpp        stretching-ensemble reduce (tensors from py)
│   ├── p5d_qr.cpp             QR-ensemble reduce (tensors from py)
│   ├── Makefile               `make run` — builds and executes the track
│   └── README.md              build notes
│
├── assets/                    ── media used by this README ──
│   ├── radar_cell.gif         supercell radar sweep (KRASKA-rendered)
│   ├── vikhr_decay.gif        Lamb–Oseen vortex decay
│   ├── hodo_classic.png       hodograph with Bunkers RM/LM
│   ├── karta_atlantika.png    synoptic map (L + A, geostrophic arrows)
│   ├── vikhr_profiles.png     vortex profile zoo
│   ├── volna_p2_spectra.png   Pao + Heisenberg compensated spectra
│   └── etalon_formula_vs_data_repo.png  ETALON score panel
│
└── .cache/                    runtime cache (settings.json, golden digests)
```

### The sibling directories (outside `code/`)

| Path | Contents |
|------|----------|
| `research_col_smar/results/` | run artifacts: `p5_regularity.json`, `p5_bfamily.csv`, `p5b_resolution_96.json`, snapshots, ledgers, `p1..p5` CSV/JSON |
| `research_col_smar/reference/` | **pinned real-data files** with SHA-256 used by ETALON |
| `research_col_smar/figures/` | generated figures (ru/en editions) |
| `research_col_smar/monograph/` | the monograph sources |
| `research_col_smar/reports/` | generated FINAL_REPORT / MANIFEST exports |

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🧮 Scientific Background

### The master relation (Lilly 1967, re-derived)

For the K41 spectrum with a spectral cutoff filter the subgrid dissipation
is matched to the resolved-strain integral:

$$
\varepsilon_{\text{sgs}} = (C_s \Delta)^2 \langle |\bar S|^3 \rangle,
\qquad
\langle |\bar S|^2 \rangle = 2\int_0^{k_c} k^2 E(k)\, \hat G^2(k)\, dk
$$

$$
\Rightarrow\quad
C_s^{\text{sharp}} = \frac{1}{\pi\,(3 C_K/2)^{3/4}} = 0.17327
\quad (C_K = 1.5)
$$

$$
C_s^{\text{gauss}} = \left(C_K\, \Gamma(2/3)\, 12^{2/3}\right)^{-3/4} = 0.16967,
\qquad
C_s^{\text{box}} = \left[\,2 C_K \int \chi^{1/3} \operatorname{sinc}^2(\chi/2)\, d\chi\,\right]^{-3/4}
$$

### The hyperdissipative normalization

For $E_b(k) = C_K \varepsilon^{2/3} k^{-5/3} e^{-\beta_b (k\eta_b)^{2b}}$
the requirement $2\nu \int_0^\infty k^{2b} E_b\, dk = \varepsilon$ yields

$$
\beta_b = \left(\frac{C_K\,\Gamma\!\left(\dfrac{2b - 2/3}{2b}\right)}{b}\right)^{\frac{2b}{2b - 2/3}},
\qquad
\eta_b = \left(\frac{\nu^3}{\varepsilon}\right)^{\frac{1}{6b-2}},
\qquad
\kappa_{6b-2} = \frac{1}{6b-2}
$$

with the universal dissipation-peak prediction

$$
x^*(b) = \left(\frac{2b - 5/3}{2b\,\beta_b}\right)^{\frac{1}{2b}},
\qquad
k_d\,\eta_b \to x^*(b).
$$

### Radar meteorology

$$
Z = 200\,R^{1.6}\ \text{[mm}^6/\text{m}^3]\quad(\text{Marshall–Palmer 1948}),\qquad
\text{dBZ} = 10\log_{10} Z,\qquad
R = 10^{(\text{dBZ}-23.01)/16}
$$

### Storm kinematics

$$
\text{RM} = \bar V_{0-6} + 7.5\,\frac{\hat{\mathbf S}\times\mathbf k}{|\hat{\mathbf S}|},
\qquad
\text{SRH} = \int_0^h (\mathbf v - \mathbf c)\cdot \boldsymbol\omega\, dz,
\qquad
\text{EHI} = \frac{\text{SRH}_{0-1}\cdot \text{CAPE}}{160\,000}
$$

### The φ-attractor audit conclusion

The zero-drift condition (monograph theorem on universality) — the
requirement that the RG drift of the exchange-dissipation spectrum vanish —
**has no solution at any scale** for the two-parabolic ansatz: the numerator
of the drift ratio is *identically zero* on mirror-symmetric configurations,
so the condition degenerates. The laboratory reports this as a **REFUTATION**
row with the full derivation trace, exactly as an honest audit must.

<details>
<summary><b>Full bibliography of the anchors used in ETALON rows</b></summary>

1. Lilly, D.K. (1967). *The representation of small-scale turbulence in
   numerical simulation experiments.* NCAR Manuscript 281.
2. Kolmogorov, A.N. (1941). *The local structure of turbulence in
   incompressible viscous fluid.* Dokl. Akad. Nauk SSSR 30, 301.
3. Sreenivasan, K.R. (1995). *On the universality of the Kolmogorov
   constant.* Phys. Rev. Lett. 74, 2152 — C_K ∈ 1.4..1.6 canonical spread.
4. Kraichnan, R.H. (1959, 1965). DIA and Lagrangian-history DIA constants
   (1.77, 1.52) — the "sparring partners" of the master relation.
5. Pao, Y.-H. (1965). *Structure of turbulent velocity and scalar fields at
   large wavenumbers.* Phys. Fluids 8, 1063.
6. Heisenberg, W. (1948). *Zur statistischen Theorie der Turbulenz.*
   Z. Phys. 124, 628.
7. Marshall, J.S., Palmer, W.McK. (1948). *The distribution of raindrops
   with size.* J. Meteor. 5, 165 — Ottawa anchors Z = 200 R^1.6.
8. Bunkers, M.J. et al. (2000). *Operational dynamics of thunderstorm-related
   downdrafts... Bunkers storm motions.* Wea. Forecasting 15, 61.
9. Davies-Jones, R. (1990). *On the formulation of surface helicity.*
   J. Geophys. Res. 95, 20317.
10. Wurman, J. et al. (2007; 2013). DOW/RaXPol measurements: Bridge Creek–Moore
    1999 (301±20 mph, F5), El Reno 2013 (≥295 mph, EF3 — the damage-vs-wind case).
11. NWS WSR-88D Handbook — radar conventions, hail gate 55 dBZ.
12. Brody, Cournoyer, NWS — supercell/tornado potential thresholds (SRH, EHI).
13. Ranz, W.E., Marshall, W.R. (1952). *Evaporation from drops.* Chem. Eng. Prog. 48.
14. Bolton, D. (1980). *The computation of equivalent potential temperature.*
    Mon. Wea. Rev. 108, 1046 — pseudoadiabat.
15. Magnus/Tetens vapor-pressure formulation; ISA (ICAO standard atmosphere).

</details>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## ❓ FAQ

<details>
<summary><b>Q: Why do the engine names look like transliterated Russian (TSIFRA, VIKHR, KRASKA)?</b></summary>

The laboratory was authored bilingually; the engine names are the project's
original identity and are kept stable across both language tracks so that
the audit fingerprints match. The interface itself is fully available in
English: `python3 master_col_smar.py --lang en`. All source comments and
docstrings in this folder are in English.

</details>

<details>
<summary><b>Q: Is C_s = 0.17327 "the" Smagorinsky constant?</b></summary>

No — and the lab is explicit about it. 0.17327 is the value implied by the
K41 spectrum with C_K = 1.5 for a **sharp cutoff** filter (Lilly 1967).
For a Gaussian filter it is 0.16967, for a box filter 0.15714 — and the DNS
a-priori value on real (non-Gaussian, intermittent) fields differs from all
of them. The lab prints the whole family and the DNS anchors honestly
(gate V5 reports the 7.4% DNS deviation as PASS within a 10% tolerance —
not by hiding it).

</details>

<details>
<summary><b>Q: Why does ETALON score 94.4/100 and not 100?</b></summary>

Because two families carry *documented, honest* MARGINAL rows: the EF-scale
compares radar wind against damage-based ratings (El Reno case), and the
radar convention spread between two real droplet ensembles is printed
instead of averaged away. A 100 would mean those contradictions were hidden.

</details>

<details>
<summary><b>Q: Can I use this without NumPy / matplotlib?</b></summary>

Yes. The master lab and the whole self-test are stdlib-only; NumPy
accelerates T13 and the P4/P5 runs, matplotlib is used only by
`python/figures.py`. Without NumPy the lab uses its own FFT and honestly
shortens the MiniDNS horizon.

</details>

<details>
<summary><b>Q: How do I add a new task / family / threshold?</b></summary>

* **Threshold**: add one row to the VERIFICA registry (key, value, unit,
  kind, rationale, source, HARD factor) — in *both* language tracks.
* **Task**: decorate a function with `@task(id, name, tags, description)`;
  the dispatcher, menu, JSONL and TSV pick it up automatically.
* **ETALON family**: implement `family_x(mode)` returning the standard row
  dict, register it in `FAMILIES`/`FAMILY_ORDER` and the WEIGHTS table.

</details>

<details>
<summary><b>Q: What does "self-verifying" actually guarantee?</b></summary>

That (a) the 26 gates hold *today* on your machine, (b) every ETALON row
can be re-derived from its printed substitution trace, (c) the audit chain
is third-party verifiable via `--verify`, and (d) any future edit that
breaks any of these is caught by `--self-test` + the golden digest — not by
an editor's hope.

</details>

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🧭 Reproducing the headline numbers

| Claim | Command | Where to look |
|-------|---------|---------------|
| b·(4π+2√3)−1 = 0 at 1e-25 | `--self-test` (V1) | gate line |
| C_K inverted to 1e-71 | `--self-test` (V4) | gate line |
| β_b(1) = 2.894820 | `--self-test` (V8) or `--task 6` | pinned p5 values |
| ETALON 94.4/100, 80 tests | `--etalon` | verdict table |
| Cross-language ≤ 1e-11 | `python3 python/p5_crosscheck.py` | `results/p5_cross_language.json` |
| Provenance 100%, 37 claims | `--audit` | ledger + manifest |
| Mini-DNS Lyapunov ≈ 21.3 | `python3 python/p5_regularity.py --mini` + crosscheck | `p5_cross_language.json` |
| v_t(1 cm) = 14.01 m/s | `--task 8` / V11 | hail bench |
| ISA anchors 216.65 K / 22632 Pa | V14 | sounding gate |
| Radar anchors Z(1)=200, R(40)=11.5 | V18 | radar gate |

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🧾 Verification data files (SHA-256 pinned)

ETALON reads these repository files and pins their hashes in the ledger;
`--verify` re-hashes them on every audit:

| File | Used by |
|------|---------|
| `results/p5_regularity.json` | DK.REG, PHI |
| `results/p5_bfamily.csv` | DK.REG |
| `results/p5b_resolution_96.json` | DK.REG |
| `results/phi_monograph_extract.txt` | DK.PHI |
| `code/etalon_kalibrovka.csv` | the calibration export itself |

A mismatch between the pinned and recomputed hash is a hard audit failure —
the data provenance is as tamper-resistant as the claim chain.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 🚦 Continuous integration hints

```yaml
# .github/workflows/lab.yml (sketch)
- name: self-test (fast gates)
  run: python3 research_col_smar/code/master_col_smar.py --self-test --no-menu

- name: full run (machine)
  run: python3 research_col_smar/code/master_col_smar.py --ci --task all --no-menu

- name: ETALON score
  run: python3 research_col_smar/code/master_col_smar.py --etalon --no-menu

- name: audit chain
  run: python3 research_col_smar/code/master_col_smar.py --audit --no-menu
```

The `--ci` stream emits `events.jsonl` (one JSON per task: name, status,
seconds, summary) — pipe it into any dashboard. `--golden` makes the run
comparable across CI runs.

---

<!-- ═══════════════════════════════════════════════════════════════════════ -->
## 📜 License & Citation

The laboratory is distributed under **IPL-RP-1.0** (see
[LICENSE.md](../../LICENSE.md), with official translations in
[LICENSE.ru.md](../../LICENSE.ru.md) and
[LICENSE.zh.md](../../LICENSE.zh.md)).

Cite via [CITATION.cff](../../CITATION.cff) or:

```bibtex
@misc{accl2026,
  author       = {Isaev, A.},
  title        = {{ACLL} -- {KASKAD-LAB}: a self-verifying laboratory for the
                  {Navier--Stokes} b-cascade, v5.0.0-acll},
  year         = {2026},
  howpublished = {\url{https://github.com/wild8highlander/navier-stokes-b}},
  note         = {research\_col\_smar/code}
}
```

---

<div align="center">

**ACLL · Atmospheric Cascade Laboratory**

*Every number traced. Every threshold documented. Every claim sourced.*
*Every verdict honest — including the failures.*

`b·(4π+2√3) − 1 = 0` · `C_s(1.5) = 0.17327` · `β_b(1) = 2.894820` · `C_K = 1.5`

▲ **back to [top](#-kaskad-lab--the-b-cascade-master-laboratory)**

</div>
