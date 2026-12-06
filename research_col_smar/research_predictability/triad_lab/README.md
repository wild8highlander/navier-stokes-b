<div align="center">

```
  ██████████╗   █████╗    ██████╗    ██╗     ██╗
  ╚══██╔════╝  ██╔══██╗   ██╔══██╗   ██╔══██╗██║
     ██║       ███████║   ██████╔╝   ██████╔╝██║
     ██║       ██╔══██║   ██╔══██╗   ██╔══██╗██║
     ██║       ██║  ██║   ██████╔╝   ██████╔╝██║
     ╚═╝       ╚═╝  ╚═╝   ╚═════╝    ╚═════╝ ╚═╝
   T r i a d   ·   B r e a t h i n g   ·   P r e d i c t a b i l i t y
   snapshot → triad → unified breathing correction → vertical stack → ML residual
```

<img src="assets/logo.png" width="150" alt="triad_lab logo" />

# 🧪 TRIAD-LAB — Unified Triad Predictability Laboratory

### **One vorticity snapshot → turnover → horizon → economic value. Everything is verified by 35+16 gates.**

**`v1.0.0-unified`** · vortex triad + breathing + vertical stack + Jensen layer + phase ensemble + "triad → barrier" bridge + empirics on real data + P7 METHODFORGE inside

[![Self-test](https://img.shields.io/badge/self--test_PASS_32_·_FAIL_0-3FB950?style=for-the-badge)](#quickstart)
[![Gates](https://img.shields.io/badge/gates_L01–L29_·_E01–E06_·_V43–V58-8957E5?style=for-the-badge)](#gates-core)
[![Version](https://img.shields.io/badge/version_1.0.0--unified-0969DA?style=for-the-badge)](#passport)
[![Python](https://img.shields.io/badge/Python_3.9+-3776AB?style=flat-square&logo=python&logoColor=white)](#quickstart)
[![NumPy](https://img.shields.io/badge/NumPy-required-013243?style=flat-square&logo=numpy&logoColor=white)](#quickstart)
[![Data](https://img.shields.io/badge/empirical_REAL-NCEP·ICON·IBTrACS-CF222E?style=flat-square)](#empirics)
[![Journal](https://img.shields.io/badge/sessions_append--only-JSONL-7C3AED?style=flat-square)](#journal)

| 🔬 author | 👥 program community |
|---|---|
| <a href="https://github.com/wild8highlander"><img src="https://github.com/wild8highlander.png?size=140" width="70" style="border-radius:50%" alt="wild8highlander"/><br/>**wild8highlander**</a> | <a href="https://github.com/wild8highlander/navier-stokes-b/graphs/contributors"><img src="https://contrib.rocks/image?repo=wild8highlander/navier-stokes-b" alt="contributors"/></a><br/>*navier-stokes-b research program* |

| 3D triad stack (color = **K** correction) | Kirchhoff dynamics with breathing Γᵢ(t) — real RK4 |
|---|---|
| ![triad stack](assets/anim_tower.gif) | ![kirchhoff](assets/anim_kirchhoff.gif) |

*Left: the `--demo` showcase — 40 interpolated levels between 850/500/250 hPa, triangle color = magnitude of the breathing correction K, red dots are vortices with Γ>0, blue ones with Γ<0. Right: integration of the Kirchhoff equations for three point vortices with time-dependent circulations (the gate L06 configuration), next to it — the instantaneous breathing phase of the TRX-13 preset (observation L15: Γ_tot(t) briefly changes sign).*

</div>

---

<a id="toc"></a>

## 📖 Contents

| # | Section | # | Section |
|---|---|---|---|
| 1 | [Laboratory passport](#passport) | 10 | [Gate catalog III: unified theory L20–L29](#gates-unified) |
| 2 | [What this is — a detailed tour](#what) | 11 | [Gate catalog IV: empirics E01–E06](#gates-empirical) |
| 3 | [Architecture: modules and data flows](#arch) | 12 | [Empirical layer: data and provenance](#empirics) |
| 4 | [Quick start](#quickstart) | 13 | [Visual gallery](#gallery) |
| 5 | [CLI: complete command reference](#cli) | 14 | [Session journal](#journal) |
| 6 | [The master formula: factor-by-factor breakdown](#master) | 15 | [Discipline and honesty](#discipline) |
| 7 | [Master formula → tests: what each one guarantees](#formula-tests) | 16 | [Limitations](#limits) |
| 8 | [Unified theory chain U1–U10](#unified) | 17 | [Roadmap](#roadmap) |
| 9 | [Gate catalog I–II: core and bridges L01–L19](#gates-core) | 18 | [FAQ and troubleshooting](#faq) |

Plus: [Repository integration](#integration) · [References and citation](#links) · **README of every subfolder:**
[📦 triad_lab/ package](triad_lab/README.md) · [🌍 data_empirical/](data_empirical/README.md) · [📜 docs/](docs/README.md) · [⚒️ forge/](forge/README.md) · [🗂 sessions/](sessions/README.md) · [📐 theory/](theory/README.md) · [🖼 assets/](assets/README.md)

---

<a id="passport"></a>

## 🪪 Laboratory passport

| field | value |
|---|---|
| **version** | `1.0.0-unified` (merger of `triad_lab/` + `methodforge/` into one folder, session 2026-12-05) |
| **last recorded session** | `s20261205T193236Z` · 2026-12-05T19:32:36Z · python 3.12.16 · numpy 2.1.3 · Linux x86_64 |
| **digest of the last session** | `a92fd53d742d…` (sha256 of the canonical gate record) |
| **run summary** | **PASS 32 · FAIL 0 · SKIP 1 · INFO 2** (out of 35 local gates) |
| **P7 hook (gate L13)** | gates V43–V58 in `--fast` mode: **13 PASS / 0 FAIL / 3 SKIP** (DNS layer) |
| **full P7 hook** | `python3 forge/p7_methodforge.py --self-test` → 16/16 PASS (with the DNS layer) |
| **local gates** | 35 (L01–L29 + E01–E06) · **bands are declared in `gates.BANDS` BEFORE the run** |
| **laws with closed forms** | 34 in the package (10 "own" laws of the unified theory U1–U10 + the polyvortex / TRX-13 / P6 / P7 heritage) |
| **real data** | NCEP/NCAR Reanalysis 1 (2025) · ICON-EPS 39 members + ERA5 truth · IBTrACS v04r00 (cache committed, `PROVENANCE.md`) |
| **journal** | `sessions/sessions.jsonl` — append-only, 5 records, growth 16 → 35 gates |
| **dependencies** | python ≥ 3.9, numpy (MC gates), matplotlib only for `--demo` |
| **full self-test runtime** | ≈ 2 min (most of it — MC 4·10⁶ in L08/L23 and the P7 archive in L26/L13) |
| **reproducibility** | deterministic: all seeds declared (20261205, 20260929), the empirics cache is committed |

```text
                    ┌──────────────────────────────────────────────────────┐
                    │  python3 run_lab.py --self-test                      │
                    │  → PASS 32 · FAIL 0 · SKIP 1 · INFO 2                │
                    │  → session s2026… recorded: sessions/sessions.jsonl  │
                    │  → digest a92fd53d742d                               │
                    └──────────────────────────────────────────────────────┘
```

---

<a id="what"></a>

## 🧭 What this is — a detailed tour

**triad_lab** is a research laboratory that takes **a single two-dimensional snapshot of the relative-vorticity field** (from a reanalysis, a model, or synthetic data), finds **a triad of three point vortices** on it, and turns that snapshot into a **physical forecast**: the turnover rate of the triad with the breathing correction (periodic change of size and circulation), then the cascade parameters (ε, k\*), the predictability spectrum Π(k), the Leith–Kraichnan horizons t_h(k), and finally the economic value V\* of a "launch / no-launch" decision in a cost–loss model.

Every arrow of this chain is **not a story but a law with an executable check**: the laboratory has 35 local gates (L01–L29 + E01–E06) and a hook of 16 P7 METHODFORGE gates (V43–V58). The tolerance band of each gate is **declared in `gates.BANDS` before the recorded run** and is not edited afterwards; a gate that cannot be computed (no polyvortex archive, no empirics cache) honestly receives a SKIP status with a reason instead of pretending to pass.

### Three sources, one folder

The laboratory was assembled from programs that used to live separately:

| source | what it contributed | what stayed "foreign" |
|---|---|---|
| **polyvortex** (TRIVORTEX) | the D lemma `(1−ea²)^(−3/2)`, the calibration law H1, the admissibility threshold C\* = π·ln2, the T_comp table (W7) | all the zeroth-order breathing kinematics |
| **TRX-13** (antigrad predictability) | the instantaneous triad turnover ω₀ = Γ_tot/(2πa²) (E3), the breathing preset (eg_eff = 1.044, ψ = −0.29) | the anchor numbers of gate L05 |
| **P6 / P7** (predictability of the b-cascade) | the Jensen layer (M7), the spectrum Π(k) (M2/M3), the K41 barrier, the economics conventions (C=1, L=40, κ=0.4), GENA and the gates V43–V58 | the spectral layer and the forge engines |
| **triad_lab (here)** | the unified correction K(ea, eg, ψ), 10 new laws U1–U10, the vertical stack, the ML residual, **the entire empirical layer E01–E06** | — |

Honesty about novelty is recorded in [theory/README.md](theory/README.md) and in the theory documents: the individual ingredients have predecessors, and what is new here is (a) the **N-independence** of the breathing correction, (b) the **closed cycle moments** of the turnover, (c) the **exact range** of the turnover over stationary points, (d) the **"triad → barrier" bridge** with the invariance of C_K, (e) the **discipline of moving to real data** with a committed cache and provenance.

### Why a triad?

A triad of three point vortices is **the only nontrivial configuration that rotates like a rigid body while preserving its shape** (the equilateral case): the Kirchhoff equations for three vortices with Γ_tot ≠ 0 admit an exact solution with a constant side a and angular velocity ω₀ = Γ_tot/(2πa²). This makes the triad an ideal "minimal cardiograph" of a synoptic vortex: from three centers on a 500 hPa snapshot one can measure both the turnover and its drift from cycle to cycle. The laboratory carries this idea all the way: **snapshot → triad → law → forecast → value**, and at every step there is an independent check.

### What does "breathing" mean?

A real triad does not stand still: the size a(t) and the total circulation Γ(t) pulsate over the cycle. Every snapshot instant is a random phase of the cycle, and the turnover w(φ) changes by factors across the cycle (see the [cycle figure](assets/fig_cycle_w.png): for the preset (ea, eg, ψ) = (0.37, 0.52, 0.80) the turnover swings from 0.61·w₀ to 1.89·w₀). A single snapshot does **not** give ea, eg, ψ — these are properties of the cycle, not of the instant; therefore the laboratory either takes the breathing from a time series (the `fit_breathing` canvas, gates L14/L18/E03), or from a declared hypothesis (`gauge`), or **honestly answers with an interval** (`omega_eff_range`, gates L16/L22). The cycle-averaged correction is the **unified correction K** — the heart of the laboratory (see the [master formula](#master)).

### What is REAL here and what is synthetic

The honesty layer is two-register:

- **synthetic / plumbing** — a wiring check: the detector, the ML residual, the breathing pipeline, the phase ensemble, the period scan (gates L07, L11, L14, L17, L18, L27, L28). Each prints the tag `SYNTHETIC (wiring check, not skill)`.
- **real / empirical-plumbing** — wiring on REAL data from the committed cache `data_empirical/`: a real triad at 500 hPa, a real vertical stack, real breathing from a life track, a real operational ICON-EPS ensemble against ERA5 truth, real cyclone climatology and real TD/TS/HU labels (gates E01–E06).
- **registered / provisional** — the status of the theory: registered = the closed form has been verified by independent quadrature/MC; provisional = a construction with declared units (ν_eff, ℓ, the α axis); observation = an observation without a verdict.

---

<a id="arch"></a>

## 🏗 Architecture: modules and data flows

### The main chain (every arrow is a law with a gate)

```mermaid
flowchart LR
    A["2D snapshot ζ(x,y)<br/>reanalysis / model / synthetic"] -->|"detect.py<br/>smoothing → extrema →<br/>circulation over a disk"| B["TriadState<br/>xy · gamma · signs"]
    B -->|"laws.lagrange_omega<br/>ω₀ = Γ_tot/(2πa²) · TRX-13 E3"| C["w₀"]
    C -->|"laws.k_unified<br/>K = (1−ea²)^(−3/2)·(1−eg·ea·cos ψ)"| D["K — unified breathing correction"]
    D -->|"chain.evaluate<br/>+ Jensen layer J = 3σ²"| E["w_eff = w₀·K·(1+J)"]
    E -->|"unified.triad_to_barrier<br/>ε = w_eff³ / (C_K^1.5 · k_a²)"| F["ε — cascade dissipation"]
    F -->|"K41 barrier (U4)<br/>k* = w_eff^(3/4)·ν_eff^(−3/4)·k_a^(−1/2)"| G["k* — viscous barrier"]
    G -->|"unified.pi_horizon_chain<br/>Π(k) = 3k^(2/3)·(k*^(1/3)−k^(1/3))"| H["Π(k) — predictability spectrum"]
    H -->|"t_h(k₀) = Π/γ (P6 2.4)"| I["t_h(k) — horizons"]
    I -->|"unified.value_curve<br/>Murphy–Richardson<br/>α_need = √(1+CV²)"| J["V* — economic value"]
    E -.->|"stack.py: interpolation over ln p"| K["VerticalStack<br/>850 / 500 / 250 hPa"]
    K -.->|"twist τ = d ln ω_eff/d ln p<br/>tilt = centroid offset"| L["twist and tilt of the column"]
```

### The module graph of the package

```mermaid
flowchart TB
    subgraph entry["entry point"]
        RUN["run_lab.py<br/>CLI: self-test · session · demo"]
    end
    subgraph core["physics core"]
        LAWS["laws.py<br/>closed forms: ω₀, K, Jensen, Π(k)"]
        STATE["state.py<br/>TriadState · Breathing · fit_breathing"]
        CHAIN["chain.py<br/>w_eff = w₀·K·(1+J) · range over phase"]
        KIRC["kirchhoff.py<br/>RK4: dz_k/dt with Γᵢ(t)"]
    end
    subgraph pipeline["data pipeline"]
        DET["detect.py<br/>snapshot → triad"]
        STACK["stack.py<br/>stack over ln p · κ-metric"]
        EMPIR["empirical.py<br/>NCEP · ICON/ERA5 · IBTrACS"]
        ML["ml.py<br/>physics = base, ML = residual"]
    end
    subgraph theory_layer["unified theory"]
        UNI["unified.py<br/>U1–U10: J_n, range, bridge, value"]
    end
    subgraph discipline["discipline"]
        GATES["gates.py<br/>L01–L29 · E01–E06 · BANDS"]
        BRIDGES["bridges.py<br/>polyvortex · P7 hook"]
        SES["sessions.py<br/>append-only journal"]
        VIZ["viz.py<br/>--demo → tower.png"]
    end
    RUN --> GATES
    GATES --> LAWS & STATE & DET & KIRC & STACK & ML & UNI & EMPIR & BRIDGES
    LAWS --> STATE & CHAIN & UNI
    STATE --> CHAIN & DET & STACK
    KIRC --> CHAIN
    DET --> EMPIR & STACK
    CHAIN --> STACK & ML & UNI
    EMPIR --> GATES
    UNI --> GATES
    BRIDGES --> GATES
    GATES --> SES
    VIZ --> DET & STACK
```

### The folder tree (every README is clickable)

```text
triad_lab/                          ← YOU ARE HERE: the unified laboratory v1.0.0-unified
├── README.md                       ← this document: the master formula, 35 gates, empirics, gallery
├── run_lab.py                      ← CLI: --self-test | --session show|diff|resume | --demo
├── fetch_empirical.py              ← fill the real-data cache (NCEP + IBTrACS + ICON/ERA5)
├── tower.png                       ← the --demo output (3D triad stack + the w_eff profile)
├── triad_lab/                      ← 📦 PACKAGE (14 modules) → [README](triad_lab/README.md)
│   ├── laws.py state.py chain.py detect.py kirchhoff.py stack.py
│   ├── ml.py bridges.py unified.py empirical.py
│   └── gates.py sessions.py viz.py
├── data_empirical/                 ← 🌍 REAL-DATA CACHE (committed!) → [README](data_empirical/README.md)
│   ├── ncep2025_uv.npz             ← NCEP/NCAR R1 2025: u/v at 850/500/250 hPa, box 30–80N 20W–70E
│   ├── ibtracs_atl_2022_2024.csv   ← IBTrACS v04r00: North Atlantic, seasons 2022–2024
│   ├── icon_ensemble_20261205.json ← ICON-EPS: 39 members × 192 h × 2 Caucasus points
│   ├── era5_truth_20261205.json    ← ERA5 truth: the same interval, the same points
│   └── PROVENANCE.md               ← the source, URL and date of every download
├── docs/                           ← 📜 forge-layer theory RU/EN → [README](docs/README.md)
├── forge/                          ← ⚒ P7 METHODFORGE: GENA, F01–F14, V43–V58 → [README](forge/README.md)
│   ├── p7_methodforge.py           ← the method engine (16 gates, JSON protocol)
│   ├── methodforge_protocol.json   ← the committed run protocol
│   └── assets/                     ← 6 forge-layer figures (PNG+SVG)
├── sessions/                       ← 🗂 append-only journal → [README](sessions/README.md)
│   ├── sessions.jsonl              ← 5 records: v0.2 → v1.0.0-unified
│   └── LATEST.json                 ← the latest session in full
├── theory/                         ← 📐 unified theory RU/EN → [README](theory/README.md)
│   ├── unified_theory_RU.md        ← the full theory: U1–U10, all formulas and results
│   └── unified_theory_EN.md        ← the same in English
└── assets/                         ← 🖼 README gallery: real-run plots + GIFs → [README](assets/README.md)
    ├── logo.png / logo.svg         ← the laboratory logo
    ├── fig_*.png                   ← 11 plots (all computed by the laboratory code)
    ├── anim_tower.gif              ← rotation of the 3D stack
    └── anim_kirchhoff.gif          ← Kirchhoff dynamics with breathing Γᵢ(t)
```

---

<a id="quickstart"></a>

## 🚀 Quick start

### The minimal run (60 seconds of understanding)

```bash
cd research_predictability/triad_lab

python3 run_lab.py --self-test --no-session     # 35 gates, no journal write
python3 run_lab.py --demo                       # tower.png: 3D triad stack + the w_eff profile
```

The expected end of the run (real output, copied from the console):

```text
──────────────────────────────────────────────────────────────────────────────────────
  PASS 32 · FAIL 0 · SKIP 1 · INFO 2
```

The only SKIP is gate L12 (the check against the polyvortex archive): it is lifted by the
`POLYVORTEX_DIR` variable if the archive is cloned next to the lab (see the [FAQ](#faq)).
The two INFOs are the observations L15/L16, which by construction have no verdict.

### The full run with a session record (recommended)

```bash
python3 run_lab.py --self-test --note "my run"
# → session sYYYYMMDDTHHMMSSZ recorded: sessions/sessions.jsonl
# → digest a92f… · summary PASS 32 · FAIL 0 · SKIP 1 · INFO 2
python3 run_lab.py --session show               # the whole history
python3 run_lab.py --session diff               # comparison of the two latest sessions
python3 run_lab.py --session resume             # "what to continue from"
```

### What takes time

| stage | time | why |
|---|---|---|
| gates L01–L07, L09–L12, L14–L22, L24, L26–L29 (algebra and quadratures) | ≈ 1–2 s | everything vectorized with numpy, grids of 2¹⁴–2¹⁸ phases |
| **L08** | ≈ 25 s | MC 4·10⁶ × 2 configurations (the Jensen law check) |
| **L23** | ≈ 25 s | MC 4·10⁶ × 2 configurations (the 2nd-order Jensen refinement) |
| **L13 + L26** | ≈ 40 s | the P7 hook: the MERA archive 192×32 over four α (seed 20260929) |
| **E01–E06** | ≈ 10–15 s | real NCEP fields (1 day, 3 levels), the IBTrACS CSV, the ICON/ERA5 JSON |
| **total** | **≈ 2 min** | the only heavy part is the honest MC — it is not a "fast mode" |

### The environment

```bash
python3 --version        # 3.9+ (recorded runs: 3.12.16)
python3 -c "import numpy; print(numpy.__version__)"   # the mandatory numpy (record: 2.1.3)
python3 -c "import matplotlib; print(matplotlib.__version__)"  # only for --demo and the figures
```

The recorded sessions were made on Linux x86_64 (glibc 2.41); Windows/macOS work too —
the gates are deterministic (declared seeds), and the platform is fixed in the session record.

### The empirical layer: refreshing the cache (optional)

```bash
python3 fetch_empirical.py [raw_dir] [out_dir]
# 1. NCEP/NCAR R1: download uwnd.2025.nc + vwnd.2025.nc (~155/159 MB) into raw_dir
# 2. IBTrACS: ibtracs.last3years.list.v04r00.csv into raw_dir
# 3. ICON-EPS + ERA5 JSON snapshots from open-meteo into raw_dir
# the script compresses and clips the box, writes data_empirical/* and PROVENANCE.md
```

The cache is **committed** to the repository: the gates E01–E06 read only the cache, never
the network — that is exactly the guarantee of deterministic runs. Without the cache the
gates honestly SKIP.

---

<a id="cli"></a>

## ⌨️ CLI: complete command reference

### `run_lab.py` — the laboratory entry point

| command | what it does | what to check in the output |
|---|---|---|
| `python3 run_lab.py` (no arguments) | prints the help | — |
| `python3 run_lab.py --self-test` | **the full run of 35 gates + a session record** in `sessions/` | the summary `PASS · FAIL · SKIP · INFO`; the line "session … recorded" |
| `python3 run_lab.py --self-test --no-session` | a run without a journal record | the same, but without the record |
| `python3 run_lab.py --self-test --note "text"` | a run with a note (visible in `--session show`) | — |
| `python3 run_lab.py --self-test` (exit code) | **0** — no FAIL, **1** — there is a FAIL | convenient for CI |
| `python3 run_lab.py --session show` | the journal: the last 10 sessions | id, time, summary, digest, FAIL/SKIP lists |
| `python3 run_lab.py --session show --last 3` | only the 3 latest | — |
| `python3 run_lab.py --session diff` | comparison of the two latest sessions | status changes, "BAND CHANGED" (a red flag), value drifts |
| `python3 run_lab.py --session resume` | "what to continue from": FAIL/SKIP with lift hints | `RESUME_HINTS` for each gate |
| `python3 run_lab.py --demo` | the showcase: synthetic snapshots 850/500/250 → detector → stack → `tower.png` | the level table (a, Γ_tot, w₀, K, w_eff, interval), twist/tilt, smoothness |
| `python3 run_lab.py --demo --png out.png` | the same with a different file name | — |

### `fetch_empirical.py` — filling the empirics cache

| command | what it does |
|---|---|
| `python3 fetch_empirical.py` | takes the raw files from `~/work_ns/empirical_raw` (or `./raw`), writes a compact cache into `data_empirical/` + `PROVENANCE.md` |
| `python3 fetch_empirical.py RAW_DIR OUT_DIR` | the same paths given explicitly |

### `forge/p7_methodforge.py` — the P7 method engine (lives inside the laboratory)

| command | what it does |
|---|---|
| `python3 forge/p7_methodforge.py --self-test` | **16 gates V43–V58, full mode** (including the twin-DNS layer) → 16/16 PASS |
| `python3 forge/p7_methodforge.py --self-test --fast` | without the DNS layer → 13 PASS / 3 SKIP (≈ 1 s) — this is what gate L13 does |
| `python3 forge/p7_methodforge.py --task all` | the T30–T33 reports: barrier spectroscopy, Π(k), the DNS front, the controller |
| `python3 forge/p7_methodforge.py --self-test --protocol ../data/methodforge_protocol.json` | writing/checking the JSON protocol |

The details of the forge layer are in [forge/README.md](forge/README.md).

### Reading the results programmatically

```python
from triad_lab import sessions, gates
recs = sessions.load()                    # the whole journal
last = recs[-1]                           # the latest session
print(last["summary"])                    # {'pass': 32, 'fail': 0, 'skip': 1, 'info': 2}
for g in last["gates"]:
    if g["status"] in ("FAIL", "SKIP"):
        print(g["id"], g["value"])

res = gates.run_all(verbose=False)        # a fresh run without a record
ok = all(g.status != "FAIL" for g in res)
```

---

<a id="master"></a>

## 🧠 The master formula: factor-by-factor breakdown

The whole physical part of the laboratory converges to one formula — **the "snapshot → turnover" chain**:

```text
                    Γ_tot                          1
        w₀  =  ────────────        K  =  ──────────────── · (1 − eg·ea·cos ψ)
                   2πa²                       (1 − ea²)^(3/2)

        J  =  3·(σ_a/a)²  +  15·(σ_a/a)⁴  +  …

                     ┌─────────────────────────────────────────┐
                     │   w_eff  =  w₀ · K · (1 + J)            │
                     └─────────────────────────────────────────┘
```

Each factor is responsible for its own source of uncertainty, and each has its own block of checks:

### Factor 1: w₀ — the instantaneous turnover of the triad

| property | value |
|---|---|
| formula | ω₀ = Γ_tot / (2π a²) — the exact solution of the Kirchhoff equations for an equilateral triad |
| source | TRX-13, E3 (exact for any Γᵢ(t)) |
| units in the laboratory | arbitrary consistent ones (snapshot: a, Γ); in the empirics: a in km/m, Γ in m²/s, ω₀ in s⁻¹ |
| what it checks | **L05** — the anchors: TRX-13 0.222817 and polyvortex 0.159154943091895, agreement N=3 ≤ 1e-14; **L06** — dynamics: RK4 with breathing Γᵢ(t) reproduces the rotation ω₀·T·K(ea=0) with a relative error of 1.6e-11 |
| what a FAIL means | the rotation equations themselves are broken — everything else is meaningless |

### Factor 2: K — the unified breathing correction (the core of the laboratory)

| property | value |
|---|---|
| formula | K(ea, eg, ψ) = (1−ea²)^(−3/2) · (1 − eg·ea·cos ψ) |
| where from | the factor (1−ea²)^(−3/2) is the **D lemma** from polyvortex: ⟨(1+ea·cos φ)⁻²⟩ over the cycle phase; the factor (1−eg·ea·cos ψ) is **the laboratory's own extension** (the circulation breathing Γ(t) = Γ₀(1+eg·cos(φ−ψ))) |
| derivation | ⟨1/(1+e·cos φ)²⟩ = (1−e²)^(−3/2) (Gradshteyn–Ryzhik 3.613.1); ⟨cos φ/(1+e·cos φ)²⟩ = −e·(1−e²)^(−3/2) (the derivative in e of ⟨1/(1+e·cos φ)⟩ = (1−e²)^(−1/2)); ⟨sin φ/(…)²⟩ = 0 by symmetry |
| status | a kinematic law (dynamically verified only in the ea = 0 slice — gate L06); verification by quadrature 1e-12 |
| admissibility | defined only for \|ea\| < 1 (otherwise the radius passes through zero); equivalently C_Ch > π·ln2 — gate **L04** |
| what it checks | **L01** — the D lemma at 20 points ea ∈ [0; 0.95] ≤ 1e-12; **L02** — the full K against quadrature at 100 points (ea, eg, ψ) ≤ 1e-12; **L03** — off-tests: ea→0 ⇒ K→1 **exactly** (0.0e+00!), eg→0 ⇒ the pure D lemma, the Taylor series 1+1.5ea²; **L20** — N-independence: for N-gons with N = 2..12 the same K, deviation 2.2e-16 |
| what a FAIL means | the "breathing" no longer averages into a closed form — either an error in the cosine expansion or in the quadrature |

### Factor 3: J — the Jensen layer (snapshot imprecision)

| property | value |
|---|---|
| formula | E[w_meas]/w − 1 = 3σ² + 15σ⁴ + 105σ⁶ − … (the coefficients (2k−1)!!) |
| source | P7 M7: E[f(x)] − f(x₀) = ½·Tr(H·Σ); for w = Γ/(2πa²) the Hessian over a gives exactly 3σ² in the first order |
| refinement | the 2nd order (15σ⁴) and the 3rd (105σ⁶) — laboratory law **U3**; at σ_a/a = 10% the first order gives 3.00%, the exact value is 3.16% |
| what it checks | **L08** — the FD-Hessian against the closed form (1.7e-6), MC 4·10⁶ against the exact (1.015/1.015), the scaling law bias(2σ)/bias(σ) = 4.17 (theory ≥ 4); **L23** — the 2nd-order series against the exact Gauss–Hermite 3.7e-3, the 3rd-order series 3.4e-4, MC/exact = 1.0019/1.0010, the GH scaling 4.162457564794418 — exact |
| what a FAIL means | the snapshot noise is no longer "averaged out" predictably — so the error is in the Hessian or in the noise model |

### The result: w_eff and what it promises

```text
   w_eff = w₀ · K · (1 + J)
         └─┬─┘   └─┬─┘  └─┬─┘
           │       │      └─ the correction for the snapshot measurement noise (P7 M7 + U3)
           │       └─ the correction for the cycle breathing (the D lemma + the Γ breathing)
           └─ the instantaneous turnover of the triad from the snapshot (TRX-13 E3)
```

**w_eff is the operational turnover that an "honest forecaster" must use** if they have one snapshot (a and Γ at an instant), knowledge of the cycle parameters (ea, eg, ψ — from a series of snapshots or declared), and an estimate of the noise σ_a. The chain then continues: w_eff → ε → k\* → Π(k) → t_h(k) → V\* (see the [unified theory](#unified)).

⚠️ **Honest caveats, fixed in the code** ([chain.py](triad_lab/chain.py)):
1. the snapshot contains a(t_snapshot), while the law is about a₀ (the cycle average). If the cycle phase is unknown, the honest answer is an **interval** (`chain.omega_eff_range`, gates L16/L22), not a number;
2. ea, eg, ψ are **not extractable** from a single snapshot (see `state.Breathing`: source = declared \| gauge \| measured \| none). Without a breathing source the chain answers `NO_BREATHING` (verified in L18).

---

<a id="formula-tests"></a>

## 🎯 Master formula → tests: what each one guarantees

This answers the question "this master formula — what information does it give when checked by test N?".
Each table row: **a component of the formula → the gates → what exactly the check guarantees → the measured value of the latest session**.

| component | gate | check type | band (declared before the run) | value of s20261205T193236Z | what it guarantees |
|---|---|---|---|---|---|
| the D lemma (the factor (1−ea²)^(−3/2)) | **L01** | quadrature over the phase, 20 points ea ∈ [0; 0.95] | ≤ 1e-12 rel. | **8.88e-16** | averaging the size pulsation is not an approximation but an identity at double precision |
| the full K(ea, eg, ψ) | **L02** | quadrature, 100 points (ea, eg, ψ) | ≤ 1e-12 | **4.44e-16** | the unified correction = the exact cycle-average of the turnover with simultaneous breathing of size and circulation |
| the degenerate slices of K | **L03** | off-tests: ea→0, eg→0, the series 1+1.5ea², the chain K==1 | exact ≤ 1e-15; series ≤ 3e-12 | exact **0.0**; series 1.9e-12; all True | when the breathing is switched off the formula must "die" into the identity w_eff = w₀ — the mechanism is off = the effect is gone (the TRX-13 off-test discipline) |
| admissibility \|ea\| < 1 | **L04** | 200 points: eps<1 ⇔ C>π·ln2; 6 law refusals outside the domain; the chain at C=1 | 0 violations; \|eps(C\*)−1\| ≤ 1e-14; 6/6 refusals | **0/200; 0.0e+00; 6/6; INADMISSIBLE** | outside the domain the law **refuses to work** (an exception) instead of producing nonsense — the π·ln2 threshold matches polyvortex exactly |
| the ω₀ anchors | **L05** | TRX-13 0.222817; polyvortex 0.159154943091895; agreement N=3 | 5e-7; 1e-14; 1e-14 | **8.0e-08; 3.3e-16; 2.2e-16** | the triad numbers match foreign archives to the last digit — "we are in the same theory" |
| the dynamic check of K (the ea=0 slice) | **L06** | RK4 Kirchhoff, 4 cycles, breathing Γᵢ(t); the side and the rotation | side ≤ 1e-7; rotation ≤ 1e-7 | side **5.5e-11**; rotation 22.578781 vs 22.578781, rel. **1.6e-11** | an equilateral triad with breathing Γᵢ(t) really rotates at the predicted rate — not only kinematics but dynamics too |
| snapshot → triad (the detector) | **L07** | synthetic Gaussian blobs: centers, Γ, a, signs | center ≤ 0.5 cell; Γ ≤ 3%; a ≤ 1%; signs ++− | center **0.000** cell; Γ **1.4e-9**; a **0.0** | the "field → triad" pipeline returns exactly what was put in |
| the detector, hard mode | **L17** | centers between grid nodes + white noise 2% of the peak, 5 seeds, the worst | center ≤ 0.5 cell; Γ ≤ 6% (derived analytically); a ≤ 2%; 0 failures | failures **0/5**; center **0.088**; Γ **4.1%**; a **0.14%** | the detector survives noise at the level of real fields; the 6% band is justified by the summation disk (~570 cells) |
| J = 3σ² (the 1st order) | **L08** | the FD-Hessian; MC 4·10⁶ ×2; the scaling law | FD ≤ 1e-4; MC/closed ∈ [0.9, 1.2]; scaling ∈ [3.5, 5.5] | FD **1.7e-6**; MC **1.015**; scaling **4.17** | the turnover bias from the snapshot noise is 3σ², and it grows ~4× when σ doubles (the 2nd order is already visible) |
| J: the 2nd-order refinement | **L23** | the 2nd/3rd-order series against the exact Gauss–Hermite and MC | series2 ≤ 5e-3; series3 ≤ 5e-4; MC ∈ [0.99, 1.01]; scaling ∈ [4.0, 4.3] | series2 **3.7e-3**; series3 **3.4e-4**; MC **1.0019/1.0010**; MC scaling **4.159**; GH scaling **0.0** | at σ = 10% the honest correction is 3.16%, not 3.00% — the 0.15% difference is visible on the horizon t_h ~ 1/γ |
| the spectrum Π(k) | **L09** | the golden section: argmax = (8/27)k\*, max = (4/9)k\*, Π(k\*) = 0 | 1e-6; 1e-12; 1e-12 | **1.0e-08; 3.3e-16; 0.0** | the predictability spectrum is the same mirror of the P7 laws V46/V47 inside the laboratory |
| the level stack | **L10** | 850/500/250, admissibility of all levels, the smoothness of ln K, the negative control ea=1.05 | max\|Δln K\| ≤ 0.05 over 64 levels; INADMISSIBLE | max\|dlnK\| = **0.0003**; ea=1.05 → **INADMISSIBLE** | "triangles rising upward" can be interpolated over ln p without breaks in the correction |
| the ML residual | **L11** | a planted linear residual: ResidualRidge must recover it | RMSE drop ≥ 90% | **94.8%** (RMSE 0.0199 → 0.0010) | the ML layer returns exactly what was hidden — and claims no "skill" (synthetic!) |
| foreign archives | **L12** | the check against polyvortex: C\*, w_N, eps(C), w(C,T), the T_comp table | ≤ 1e-12 | **SKIP** (the archive is not connected) | an honest SKIP instead of a pretend PASS; lifted via `POLYVORTEX_DIR` |
| the P7 hook | **L13** | the run of the gates V43–V58 (fast) | 0 FAIL | **13 PASS / 0 FAIL / 3 SKIP** | the forge layer inside the laboratory passes its own gates |
| breathing from a series of snapshots | **L14** | least squares over [1, cos, sin] on 12 snapshots/cycle | ≤ 1e-10 | **4.4e-16** | (ea, eg, ψ) are recovered from a time series exactly |
| the TRX-13 preset | **L15** | observation: eg_eff = 1.044 > 1 | no verdict | **INFO**: min Γ_tot/mean = −0.044; ψ = −0.29 | in the TRX-13 preset the total circulation briefly changes sign — an observation, not a band |
| an interval instead of a number | **L16** | observation: the range of w_eff at an unknown phase | no verdict | **INFO**: [0.1459; 0.3447] (×2.36), the point under the assumption a_snapshot = a₀: 0.2420 | one snapshot at an unknown phase gives an **interval of w_eff**; the ×2.36 width is the price of not knowing the phase |
| breathing measured (the pipeline) | **L18** | snapshots with noise a 1% / Γ 0.5% → fit_breathing → w_eff; a refusal without a series | w_eff ≤ 5%; (ea,eg) ≤ 0.05; ψ ≤ 0.1 rad | ea dev **0.0038**; eg dev **0.0018**; ψ dev **0.003**; w_eff **0.44%**; NO_BREATHING=True | the "snapshots → breathing → w_eff" pipeline works on noisy synthetic data; without a series — an honest refusal |
| the "smoothness" of the stack | **L19** | κ = max\|d ln K/d ln p\| at 32/64/128 levels + a negative jump control | κ(128) ≤ 0.5; κ(2N) ≤ 1.1·κ(N); the control must fail | κ(128) = **0.0168**, stable; the control κ(128) = **14.44** → cut off | "smooth" is an operational definition via a resolution-invariant slope; a real profile jump is cut off |

---

<a id="unified"></a>

## 🔗 The unified theory chain U1–U10

The `unified.py` layer (session 2026-12-05) — 10 new laws that close the entire
"snapshot → value" chain. Every law has a closed form, an independent quadrature,
an off-test, and a band declared before the run:

```mermaid
flowchart TB
    U10["U10 · N-independence (L20)<br/>K_N = K for N = 2..12<br/>the D lemma generalized to a stack/ring"]
    U1["U1 · cycle moments (L21)<br/>⟨W⟩ = K · ⟨W²⟩ · σ · CV² —<br/>closed forms via J_n"]
    U2["U2 · exact range (L22)<br/>the roots of eg·sin(φ−ψ)(1+ea·cos φ) =<br/>2·ea·sin φ(1+eg·cos(φ−ψ))<br/>the eg=0 slice: ((1+ea)/(1−ea))²"]
    U3["U3 · Jensen-2 (L23)<br/>E[(1+eps)^−2]−1 = 3σ²+15σ⁴+105σ⁶<br/>the scaling bias(2σ)/bias(σ) = 4.162"]
    U4["U4 · the triad→barrier bridge (L24)<br/>ε = w_eff³ / (C_K^1.5 · k_a²)<br/>k* = w_eff^(3/4)·ν_eff^(−3/4)·k_a^(−1/2)<br/>C_K drops out — invariance"]
    U5["U5 · closing the chain (L25)<br/>Π(k) = 3k^(2/3)·(k*^(1/3)−k^(1/3))<br/>t_h(k) = Π/γ; argmax = (8/27)k*"]
    U6["U6 · breathing→value (L26)<br/>α_need = √(1+CV²) = 1.080<br/>V*(α_need) < V*(1): −3.9%"]
    U7["U7 · phase ensemble (L27)<br/>the cycle = a calibrated ensemble<br/>χ²/k = 0.87; the blind forecast 0.416 < 0.5"]
    U8["U8 · the period from a series (L28)<br/>an R²-scan over a declared grid<br/>P* recovered exactly; noise ≤ 0.25"]
    U9["U9 · Popoviciu (L29)<br/>σ ≤ (max−min)/2: 0 violations<br/>the minimal margin 1.320"]
    U1 --> U6
    U2 --> U6
    U4 --> U5
    U10 -.->|"the same K"| U1
    U3 --> U5
    U5 --> U6
    U1 --> U7
    U7 --> U6
    U8 -->|"breathing detection"| U1
    U9 -->|"the σ bound"| U2
```

### The law table

| law | statement | status | gate | value of the latest session |
|---|---|---|---|---|
| **U1** | the family J_n = ⟨(1+ea·cos φ)⁻ⁿ⟩: J₀ = (1−ea²)^(−1/2), J₁ = (1−ea²)^(−3/2), J₂ = (1+ea²/2)(1−ea²)^(−5/2), J₃ = (1+3ea²/2)(1−ea²)^(−7/2); ⟨W²⟩ = J₃ + 2eg·cos ψ·C₁ + eg²[cos²ψ·C₂ + sin²ψ(J₃−C₂)] | registered | L21 | max dev **2.0e-13** (the band 1e-12, 48 points) |
| **U2** | the stationary points of W(φ) — the roots of the exact condition; the eg=0 slice — the closed form ((1+ea)/(1−ea))²; eg ≥ 1 → ILL_POSED | registered | L22 | roots/grid **1.7e-10**; the slice **0.0**; the negative control **ILL_POSED** |
| **U3** | the Jensen bias up to the 3rd order; the scaling law 4.162 (not 4.0) | registered | L23 | see the [formula table](#formula-tests) |
| **U4** | the "triad → barrier" bridge: ε = w_eff³ / (C_K^1.5 · k_a²), k\* = w_eff^(3/4)·ν_eff^(−3/4)·k_a^(−1/2); **C_K drops out** | provisional (ν_eff is a declared unit) | L24 | the closure **0.0**; closed/direct **0.0**; the 2^(3/4) scaling **0.0**; the ν=0 refusal: True |
| **U5** | closing the chain: snapshot → … → k\* → Π(k) → t_h(k); t_h(k\*) = 0; t_h decreases monotonically | provisional | L25 | the horizon **6.1e-8** (the band 1e-6); argmax **6.8e-10**; max **6.7e-16** |
| **U6** | the unaccounted phase = under-dispersion with variance CV²; α_need = √(1+CV²); V\*(α_need) < V\*(1) | provisional (the coupling declared) | L26 | the F11-D dev **5.0e-05**; the CRPS min at 1: True; **V\*(1)=0.4271 → V\*(α_need)=0.4104 (−3.9%)** |
| **U7** | the truth from the cycle is calibrated by a phase ensemble (Talagrand); the phase-blind forecast is biased | plumbing | L27 | χ²/k = **0.870**; the fraction above ⟨W⟩ = **0.416** (< 0.5) |
| **U8** | an R²-scan over a declared grid 3..60 days recovers the period; pure noise ≤ 0.25 | plumbing | L28 | P = **12.00** (the truth 12.0, dev 0); the ea/eg dev 0.001/0.001; the noise R² **0.17** |
| **U9** | Popoviciu: σ ≤ (max−min)/2 over the W cycle — 90 quadrature points | registered | L29 | violations **0**; the minimal margin **1.320** |
| **U10** | the breathing correction does not depend on N: K_N = K for N = 2..12 (an N-gon has w_N ~ R^(−2) — the same structure) | registered | L20 | max dev **2.2e-16**; the off-test ea=0 → K=1 **exact** |

The practical meaning of the chain: a **numerical example** for the preset (ea, eg, ψ) = (0.37, 0.52, 0.80):
K = 1.0799, the cycle σ = 0.440, CV² = 0.166 → α_need = 1.080 → the loss of value from the unaccounted
phase is 3.9%. All of this is computed by the functions `unified.cycle_moments`, `unified.cycle_range`,
`unified.triad_to_barrier`, `unified.pi_horizon_chain`, `unified.value_curve`.

---

<a id="gates-core"></a>

## 🧪 Gate catalog I–II: the core and the bridges L01–L19

The card format: a **status badge** (tier) · what it checks · the formula · the band · the value
of the latest session · how to reproduce · what a FAIL means. All values are taken from the record
`s20261205T193236Z` (see [sessions/LATEST.json](sessions/LATEST.json)); the bands are from
`gates.BANDS`, declared in the same commit before the recorded run.

Status legend: 🟢 `registered` — the law has been verified independently (a closed form + quadrature/MC) ·
🟡 `provisional` — a laboratory construction with declared units · 🔧 `plumbing` — wiring on
synthetic data · 👁 `observation` — an observation without a verdict · 🌍 `empirical-plumbing` — wiring on
REAL data.

### L01 · The D lemma: the size pulsation 🟢

- **Checks:** ⟨1/(1+ea·cos φ)²⟩ = (1−ea²)^(−3/2) over the phase — the base factor of the correction K.
- **Method:** 20 points ea ∈ [0; 0.95], comparing `laws.k_pulsation` with `laws.k_quadrature` (a periodic trapezoid of 2¹⁶ nodes).
- **Band:** ≤ 1e-12 relative. **Value:** 8.88e-16.
- **Reproduce:** `python3 -c "from triad_lab import laws; print(laws.k_pulsation(0.5), laws.k_quadrature(0.5))"`.
- **A FAIL means:** the pulsation averaging is broken — trust nothing further down the chain.

### L02 · The unified correction K(ea, eg, ψ) 🟡

- **Checks:** the full formula K = (1−ea²)^(−3/2)(1 − eg·ea·cos ψ) against quadrature.
- **Method:** a 5×4×5 = 100-point grid: ea ∈ {0, 0.1, 0.3, 0.6, 0.9} × eg ∈ {0, 0.35, 0.7, 1.044} × ψ ∈ {0, 0.7, π/2, π, −2}.
- **Band:** ≤ 1e-12. **Value:** 4.44e-16.
- **The subtlety:** eg = 1.044 is deliberately the TRX-13 preset, where Γ_tot(t) briefly changes sign: the kinematic average is still well defined.
- **A FAIL means:** an error in the cosine expansion (C₁, C₂) or in the sign of ψ.

### L03 · Off-test: breathing → 0 ⇒ correction → 1 🟢

- **Checks:** the mechanism is off ⇒ the effect is gone (the TRX-13 discipline): the exact slices ea→0 (K→1, deviation 0.0e+00) and eg→0 (K→the D lemma); the Taylor series 1+1.5ea² (dev. 1.9e-12); the first order: \|K−1\| ≤ ea·(eg+2ea); the chain `chain.evaluate` at zero breathing returns exactly K = 1 and ω_eff = ω₀.
- **Band:** the exact slices ≤ 1e-15; the series ≤ 3e-12. **Value:** exact 0.0e+00; the series 1.9e-12; the 1st order True; the chain True.
- **A FAIL means:** the formula does not "die" correctly in the limit — there is an extra term somewhere.

### L04 · The admissibility gate: eps < 1 ⇔ C > π·ln2 🟢

- **Checks:** the domain of definition. 200 points c ∈ [0.05; 6.0]: `is_admissible(c)` ⇔ `gauge_amplitude(c) < 1`; the threshold \|eps(C\*)−1\| = 0.0e+00 (C\* = π·ln2 matches polyvortex exactly); 6/6 laws refuse (`InadmissibleError`) outside the domain; the chain at C = 1 answers `INADMISSIBLE`.
- **Band:** 0 violations; ≤ 1e-14; 6/6; INADMISSIBLE. **Value:** everything holds.
- **A FAIL means:** the laboratory "works" somewhere outside its domain of definition — this is falsified.

### L05 · The anchors: 0.222817 and 0.159154943091895 🟢

- **Checks:** agreement with foreign archives: TRX-13 (the Lagrangian turnover 1.4/1.0 = 0.222817, band 5e-7 → **8.0e-08**); polyvortex (ω_N for N=3 = 0.159154943091895 = 1/(2π), band 1e-14 → **3.3e-16**); the agreement `lagrange_omega(3.0, √3·R)/ngon_omega(1.0, R, 3)` = 1 (**2.2e-16**).
- **A FAIL means:** we have "drifted" out of the consistent TRX-13/polyvortex world.

### L06 · Kirchhoff dynamics with breathing Γᵢ(t) 🟢

- **Checks:** the only dynamic test of the correction: RK4 integration of the E1 equations (TRX-13) for a triad with Γᵢ(t) = Γᵢ·(1+0.7·cos(2πt/Tb ± phases)), 4 cycles (Tb = 76/3 t.u. ≈ 20 min in t.u. a²/G₁ = 47.368 s), the ea = 0 slice.
- **Band:** side ≤ 1e-7; rotation ≤ 1e-7. **Value:** the side **5.5e-11**; the rotation 22.578781 against the prediction ω₀·K(0, 1.044, −0.29)·4Tb = 22.578781 → rel. **1.6e-11**.
- **Code:** `kirchhoff.integrate` + `kirchhoff.orientation_angle` + `kirchhoff.side_deviation`.
- **A FAIL means:** the dynamic rotation has diverged from the kinematic average — one must distinguish where the D lemma is and where the physics is.

### L07 · The detector: snapshot → triad (synthetic) 🔧

- **Checks:** the `detect.detect_triad` pipeline: Gaussian blobs → smoothing (σ = 2 cells) → local extrema → NMS → the 3 strongest → sub-cell refinement → circulation as the integral of raw-ζ over the disk r_int = 0.45·sep.
- **Band:** center ≤ 0.5 cell; Γ ≤ 3%; a ≤ 1%; signs '++−'. **Value:** center **0.000** cell; Γ **1.4e-09**; a **0.0**; signs ++−.
- **A FAIL means:** the detector does not find the planted triad — check the thresholds `rel_thresh`/`min_sep_cells`.

### L08 · The Jensen layer (P7 M7): 3σ² 🟢

- **Checks:** the turnover bias from the snapshot noise: the FD-Hessian (`laws.jensen_gap`) against the closed form `omega_jensen_rel` (3σ²): **1.7e-06**; MC 4·10⁶ (seed 20261205) against the exact: **1.015** (σ=0.05) and the scaling bias(0.10)/bias(0.05) = **4.17** (theory: ≥ 4 because of the higher-order terms — the 2nd order is already visible!).
- **Band:** FD ≤ 1e-4; MC/closed ∈ [0.9, 1.2]; scaling ∈ [3.5, 5.5].
- **A FAIL means:** the noise has stopped being "transparent" — an error in the Hessian or in the independent-noise model.

### L09 · The mirror of P7 V46/V47: the spectrum Π(k) 🟢

- **Checks:** the local mirror of the P7 laws: argmax Π(k) = (8/27)·k\* (the golden section, 200 iterations: **1.0e-08**), max Π = (4/9)·k\* (**3.3e-16**), Π(k\*) = 0 (**0.0**); k\* is given from outside — the spectrum is tested on its own algebra, not on the barrier.
- **Band:** 1e-6; 1e-12; 1e-12.

### L10 · The vertical stack 850/500/250 🟡

- **Checks:** the admissibility of the breathing at all levels of the demo stack (ea = 0.30/0.35/0.40), the smoothness of ln K over 64 interpolated levels: max\|Δln K\| = **0.0003** (band 0.05); the negative control: a level with ea = 1.05 → **INADMISSIBLE**.
- **Semantics:** "smooth" here means the operational sense (see L19), not the author's.
- **Code:** `stack.VerticalStack` (matching vortices between levels by minimal displacement with matching signs, interpolation over ln p).

### L11 · ML wiring: ResidualRidge 🔧

- **Checks:** the ML layer recovers a planted residual: 600 synthetic snapshots, the physical baseline ω_eff·horizon + a linear residual 0.15·X₂ + 0.05·X₃ − 0.02·X₄ + noise 1e-3; ridge regression on the residual only.
- **Band:** an RMSE drop ≥ 90% on the hold-out set. **Value:** the RMSE physics 0.0199 → +ML 0.0010 (a drop of **94.8%**).
- **Important:** the tag `[SYNTHETIC (wiring check, not skill)]` — skill is NOT proven, the wiring is checked. Real labels are connected in E06.

### L12 · The check against polyvortex 🟢 (SKIP in this session)

- **Checks:** the formulas against a foreign archive: C\*, ω_N, eps(C), ω(C,T), the T_comp table (W7) — band ≤ 1e-12.
- **Value:** **SKIP**: "the polyvortex folder not found (set POLYVORTEX_DIR)".
- **How to lift the SKIP:** `export POLYVORTEX_DIR=/path/to/polyvortex` (requires `python/polyvortex/__init__.py` and `results/protocols/W7_bridge_default.json`).

### L13 · The P7 hook: the gates V43–V58 (fast) 🟢

- **Checks:** the forge layer inside the laboratory: `forge/p7_methodforge.py --self-test --fast` → **13 PASS / 0 FAIL / 3 SKIP** (the DNS gates are skipped in fast mode).
- **Module search:** P7 is looked up in `forge/` (standard), then `methodforge/`, `work/…`; P6 — in the neighboring `code/` (in this repository: `research_predictability/code/p6_predictability.py`), or via `P6_DIR`.

### L14 · Breathing from a time series of snapshots (least squares) 🔧

- **Checks:** `state.fit_breathing`: 12 snapshots/cycle without noise, the period known → the recovery of (ea, eg, ψ) = (0.37, 0.52, 0.8) with a deviation of **4.4e-16**.
- **Band:** ≤ 1e-10.

### L15 · Observation: Γ_tot(t) < 0 on part of the cycle (the TRX-13 preset) 👁

- **Value:** **INFO**: eg_eff = **1.044** > 1; min Γ_tot(t)/mean = **−0.044**; ψ = **−0.291**.
- **Meaning:** the rotation of the triad in the TRX-13 preset briefly changes sign — the observation is registered without a verdict; consistent with ILL_POSED in U2 (gate L22, eg = 1.044).

### L16 · Observation: one snapshot at an unknown phase — an interval 👁

- **Value:** **INFO**: ω_eff ∈ [0.1459; 0.3447] (a ×2.36 width); the point value under the assumption a_snapshot = a₀: 0.2420; ill = False.
- **Meaning:** the honest answer at an unknown cycle phase is an interval, not a number; the ×2.36 width is the measured price of not knowing the phase. The lawful version of the interval is U2 (L22).

### L17 · The detector, hard mode: noise 2% of the peak, 5 seeds 🔧

- **Checks:** L07 in hard mode: centers BETWEEN grid nodes + white noise at 2% of the vorticity peak; 5 declared seeds (20261205..20261209), the worst is taken.
- **Band:** center ≤ 0.5 cell; Γ ≤ 6%; a ≤ 2%; 0 failures. The Γ band is derived analytically: the noise sums over the disk r_int ~ 13.5 cells (~570 cells) ⇒ σ(Γ) ≈ 2.8% for the weakest vortex; 6% ≈ 2σ.
- **Value:** failures **0/5**; center **0.088** cell; Γ **4.1%**; a **0.14%**.

### L18 · Breathing measured: snapshots → fit_breathing → w_eff 🔧

- **Checks:** the full README pipeline: 2 cycles × 8 snapshots (16 ≥ 4 per cycle), the noise a 1%, Γ 0.5%, the period known, seed 20261205 → `fit_breathing` → the chain → w_eff; plus honesty: without a series the chain answers **NO_BREATHING**.
- **Band:** w_eff ≤ 5%; (ea, eg) ≤ 0.05; ψ ≤ 0.1 rad.
- **Value:** ea 0.3738 (dev 0.0038); eg 0.5182 (dev 0.0018); ψ 0.803 (dev 0.003); **w_eff measured/truth − 1 = 0.44%**; NO_BREATHING=True.
- **The empirical counterpart:** gate E03 (a real series from the life track).

### L19 · "Smooth" = a stable slope of ln K over ln p 🟡

- **Checks:** the operational definition of stack smoothness: κ = max\|d ln K/d ln p\| on the grids of 32/64/128 levels; the criteria: κ(2N) ≤ 1.1·κ(N) (stability under refinement) and κ(128) ≤ 0.5. The negative control — a stack with a **jump** in ea (0.30 → 0.90 → 0.30, all levels admissible) — must fail.
- **Value:** κ(32)=0.0167; κ(64)=0.0167; κ(128)=0.0168 → stable, PASS; the control: κ(128) = **14.44** → cut off.
- **Why not max\|Δln K\| (as in L10):** that metric mechanically decreases under grid refinement and cannot tell a smooth profile from a ramp; the slope over ln p is a resolution-invariant quantity.

---

<a id="gates-unified"></a>

## 🧪 Gate catalog III: unified theory L20–L29

### L20 · The N-independence of the breathing correction (U10) 🟢

- **Checks:** for a regular N-gon of equal vortices ω_N = Γ(N−1)/(4πR²) ~ R^(−2) — **the same structure** as the triad (ω₀ ~ a₀^(−2)). Hence the D lemma and the unified correction K hold **unchanged** for all N: K_N = K.
- **Method:** quadrature over the phase (2¹⁴ nodes) for N = 2..12 × three points (ea, eg, ψ) = 33 configurations; the off-test ea=0 → K=1.
- **Band:** ≤ 1e-12; the off-test exact. **Value:** max dev **2.2e-16**; the off-test **0.0e+00**.
- **Meaning:** a direct generalization of the D lemma that existed neither in polyvortex nor in v0.2: the whole kinematics of breathing transfers from the triad to a stack/ring of vortices **without a single new formula**.

### L21 · The cycle moments of W(φ) in closed form (U1) 🟢

- **Checks:** the J_n family (the recursion of differentiation in ea from J₀ = (1−ea²)^(−1/2)) against quadrature: the mean (== K — the coupling with L02), the second moment, σ.
- **Method:** 48 points (ea, eg, ψ). **Band:** ≤ 1e-12. **Value:** **2.0e-13**.
- **Practical meaning:** the cycle dispersion CV² = ⟨W²⟩/K² − 1 — the turnover spread "built into the cycle"; for (0.37, 0.52, 0.80): K = 1.0799, CV² = 0.166 — the bridge to the ensemble layer (U6/U7).

### L22 · The exact range of w_eff over the cycle (U2) 🟢

- **Checks:** the stationary points of W — the roots of the **exact** condition eg·sin(φ−ψ)(1+ea·cos φ) = 2·ea·sin φ(1+eg·cos(φ−ψ)) (bisection down to 1e-14 rad, the grid is needed only for bracketing) against an ultra-fine grid of 2¹⁸ phases: **1.7e-10**; the eg=0 slice — the closed form ((1+ea)/(1−ea))²: **0.0e+00**; the negative control eg = 1.044 (the TRX-13 preset) must give **ILL_POSED** (consistent with L15).
- **Band:** the grid ≤ 1e-9; the slice ≤ 1e-12.
- **Meaning:** L16 (the interval at an unknown phase) rises from "an observation on a grid" to a law with an exact algorithm.

### L23 · Jensen of the 2nd order (U3) 🟢

- **Checks:** E[(1+ε)^(−2)] − 1 = 3σ² + 15σ⁴ + 105σ⁶ − … (the coefficients (2k−1)!!); the 2nd-order series against the exact Gauss–Hermite (128 nodes): **3.7e-3** (σ=0.10); the 3rd-order series: **3.4e-4**; MC (4·10⁶, seed 20261205) against the exact: **1.0019 / 1.0010** (band [0.99; 1.01]); the scaling law bias(2σ)/bias(σ) = **4.159** (MC) against the exact **4.162457564794418** (dev. 0.0e+00) — the theory says 4.162, not 4.0!
- **Band:** series2 ≤ 5e-3; series3 ≤ 5e-4; MC ∈ [0.99, 1.01]; scaling ∈ [4.0, 4.3]; GH vs closed form 1e-12.
- **Practical meaning:** at σ_a/a = 10% the first-order correction of 3% loses another 0.15% — on the horizon t_h ~ 1/γ this is visible.

### L24 · The "triad → barrier" bridge (U4) 🟡

- **Checks:** the identification of the triad turnover with the K41 turnover at the scale k_a = 2π/a: γ(k_a) = w_eff ⇒ ε = w_eff³ / (C_K^1.5 · k_a²); the barrier k\* = (√C_K·ε^(1/3)/ν_eff)^(3/4) = **w_eff^(3/4)·ν_eff^(−3/4)·k_a^(−1/2)** (a closed form, C_K drops out).
- **Method:** the closure (γ(k_a) == w_eff) **0.0**; the closed form == the direct barrier **0.0**; the scaling law w_eff ×2 ⇒ k\* ×2^(3/4) **0.0**; the negative control ν_eff ≤ 0 → refusal: True.
- **Band:** all ≤ 1e-12.
- **Status:** **provisional** — the algebra is exact, the physical identification of the triad turnover with the cascade ε is a hypothesis with ν_eff as a declared unit (the role of ℓ in the gauge hypothesis G); verifying the bridge on real data is an open item (a spectrum on 0.25°-data is needed).

### L25 · Closing the chain: snapshot → … → Π → t_h (U5) 🟡

- **Checks:** the full chain: the P6 horizon (2.4) against the numerical integral (2.3): **6.1e-08** (band 1e-6, a trapezoid of 8000 nodes); argmax Π = (8/27)k\* via the golden section: **6.8e-10**; max Π = (4/9)k\*: **6.7e-16**; t_h(k\*) = 0: **0.0e+00**; the monotone decrease of t_h in k: True.
- **Meaning:** a single triad snapshot now gives not only the turnover but also **the profile of horizons across scales** — with the caveat about the bridge status (U4).

### L26 · Breathing → dispersion → value (U6) 🟡

- **Checks:** three things: (1) the reproduction of the REGISTERED law F11-D (P7) on the declared P7 configuration (seed 20260929, the archive 192×32): V\* = 0.2728 / 0.3248 / 0.4271 / 0.3646 along the axis α ∈ {0.5; 0.7; 1.0; 1.3} — the agreement **5.0e-05** (band 1e-4); V\*(1) ≥ max(V\*(0.5), V\*(1.3)) — holds. (2) CRPS — a strict minimum at α=1 on its own declared axis α ∈ {0.6; 0.8; 1.0; 1.2; 1.4} (4/4 comparisons). (3) **The coupling**: the unaccounted phase (0.37, 0.52, 0.80) gives α_need = √(1+CV²) = **1.080** → V\*(α_need) = **0.4104** against V\*(1) = 0.4271 — **3.9% of the value is lost** to the unaccounted phase.
- **The honest context (recorded, not hidden):** on the wide axis in the laboratory construction V\*(1.4) > V\*(1) — the registered band of the law F11-D ("the calibration hits the edges") does not transfer mechanically to the whole axis under this event definition and economics; on the registered P7 configuration the law holds.

### L27 · The phase ensemble: the cycle = a calibrated ensemble (U7) 🔧

- **Checks:** the truth from the cycle is calibrated by a **phase ensemble** — a Talagrand against the EXACT discrete-uniform expectation (no binning): χ²/k = **0.870** (band ≤ 2.0); the negative control: the phase-blind deterministic forecast w₀·⟨W⟩ is biased — the fraction of truth above = **0.416** < 0.5 (band ≤ 0.48).
- **Method:** 2000 cases × 32 members, seed 20261205.
- **Meaning:** the constraint "one snapshot gives no breathing" is translated into the language of ensembles: an unknown phase = an under-dispersed forecast = a non-uniform Talagrand. The distribution of W has a right tail (the mean above the median), so "a single number" systematically misses.

### L28 · Recovering the breathing period (U8) 🔧

- **Checks:** an R²-scan over a **declared grid** (3..60 days, step 0.5) recovers the true period from a noisy series (the noise a 1%, Γ 0.5%, 30 snapshots with a 0.5-day step): P = **12.00** against the truth 12.0 (dev **0.0e+00**); (ea, eg) recovered with dev 0.001/0.001 (band 0.05); the negative control — pure noise: R² = **0.17** ≤ 0.25 (the band is justified by the bias of 3 fitted parameters on 30 points).
- **Meaning:** the "detection" of breathing in noise is cut off by a declared band; the scan itself is `unified.period_scan` (the mean R² of the two series: a and Γ_tot).

### L29 · The Popoviciu inequality on the cycle (U9) 🟢

- **Checks:** σ ≤ (max−min)/2 for **any** distribution (Popoviciu, 1965) on the W cycle: 90 points (ea, eg, ψ) by quadrature.
- **Value:** violations **0.0e+00**; the minimal margin (max−min)/(2σ) = **1.320**.
- **Practical meaning:** the U2/L16 interval is a guaranteed upper bound for the cycle σ; if the measured breathing (L18/E03) gives a σ violating the bound, the series is corrupted.

---

<a id="gates-empirical"></a>

## 🌍 Gate catalog IV: empirics E01–E06

All six gates read **only the committed cache** `data_empirical/` (never the network) —
the determinism of the runs; without the cache — an honest SKIP. The provenance of every
file is in [PROVENANCE.md](data_empirical/PROVENANCE.md) and the [empirical-layer README](#empirics).

### E01 · A REAL triad at 500 hPa (NCEP/NCAR R1, 2025) 🌍

- **Checks:** the laboratory detection on a **real field**: choosing the start date with the longest track among 14 dates from 2025-01-15 (the rule declared before the run); the box 30–80N, 20W–70E; the metric is uniform with cos(lat_mid) (the distortion at the edges is recorded).
- **No band — this is a measurement.** **Value:** the date **2025-01-25** (offset 10 days); **a = 3039 km**; **Γ_tot = 5.51e+07 m²/s**; **ω₀ = 9.50e-07 s⁻¹**; signs **++−**; the track **9 days**.
- **The picture of the real field with the detection:** [assets/fig_empirical.png](assets/fig_empirical.png).

### E02 · A REAL vertical stack 850/500/250 🌍

- **Checks:** the detection at every level, matching to the 500 one (minimum displacement with matching signs), the twist τ = d ln ω₀/d ln p and the centroid tilts.
- **Value:** the date 2025-01-25; **ω₀: 850 = 1.00e-07, 500 = 9.50e-07, 250 = 1.17e-06 s⁻¹**; **the twist d ln ω₀/d ln p = −2.010**; the tilt 850–500 = **1733 km**, 500–250 = **1499 km**.
- **Meaning:** a real column of vortices strengthens its rotation toward the top (250 hPa is 11.7× faster than 850 hPa); the twist and the tilts are observations without a verdict, but these are exactly the quantities called twist/tilt in the synthetic stack (L10/L19).

### E03 · REAL measured breathing: the life track → fit_breathing → w_eff 🌍

- **Checks:** closes the "L18/L19 await data" item of version 0.2: the life track of a synoptic triplet (the sequential rule, a tolerance of 2500 km/day, stable signs — declared before the run); the series a(t), Γ(t); an R²-scan over the declared grid of periods; fit_breathing → source=**measured** → the w_eff chain.
- **Value:** the track **9 days** from 2025-01-25; **P\* = 7.0 days (R² = 0.39** — an observation); **ea = 0.155; eg = 0.418; ψ = 2.04 → K = 1.0670; w_eff = 1.01e-06 s⁻¹** (ω₀ = 9.50e-07).
- **The track and scan figures:** [assets/fig_empirical_breathing.png](assets/fig_empirical_breathing.png).
- **Honesty:** a harmonic breathing model on a REAL life series is an **OBSERVATION** (R² and the parameters are recorded, not claimed); the synthetic verification of the model is L18/L28.

### E04 · A REAL ICON-EPS ensemble against ERA5 truth 🌍

- **Checks:** the operational ensemble **ICON-EPS (39 members × 192 h, 2 Caucasus points)** against the truth **ERA5** (the same interval, the same points): spread/skill, Talagrand ranks, CRPS by two **exact** methods (the piecewise-exact integral of the definition == the closed absorption form, band 1e-10 — a check of the FORMULAS on real data), the controller steps α.
- **Value:** **6 cases × 39 members; spread 0.48 °C, RMSE 1.32 °C, ratio 0.366**; Talagrand obs [4, 1, 0, 1, 0] (χ²/k = 1.80, an observation); **CRPS def == abs: 4.9e-16**; CRPS 0.791 °C; the controller α: 1.00 → 2.50 (clip) → 2.50 → 2.50.
- **Meaning:** a real operational ensemble is **under-dispersed** (ratio 0.366 « 1) — the same as the negative control U7/L27, but on live data.

### E05 · The REAL IBTrACS climatology → the launch threshold p\* 🌍

- **Checks:** the base rate p_clim (cyclones/season in the Gulf of Mexico box 30–20N, 98–85W, seasons 2022–2024) against the launch threshold p\* = C/(eL) (the P6 conventions unchanged: C=1, L=40, κ=0.4 ⇒ e = 1−(1−κ)⁴ = 0.8704); the recomputation by two methods (0 discrepancies); the e-identity 1.1e-16.
- **Value:** cyclones: **2022: 3, 2023: 3, 2024: 0 → p_clim = 2.00/season; p\* = 0.02872; p\*/p_clim = 0.0144**.
- **Meaning:** the launch threshold requires a probability ~70× below the climatological frequency — the "price of information" of a launch decision measured on a real climatology.

### E06 · The REAL IBTrACS labels (TD/TS/HU) → ClassifierSlot 🌍

- **Checks:** closes "there are no real labels in the archives" from v0.2: features from real tracks (LAT, LON, DIST2LAND, seasonal harmonics, wind, pressure, the wind trend) → **real labels** USA_STATUS {TD, TS, HU}; the split **by storms** (SID, seed 20261205, 70/30), `EmpiricalCentroid` via `ml.ClassifierSlot`.
- **Value:** **1419 points / 36 storms** (train 955 / test 464); the classes ['HU', 'TD', 'TS'] = [435, 216, 768]; **the test accuracy = 0.627** against the majority baseline **0.541**; provenance: real.
- **Honesty:** the 0.5 threshold is a **wiring threshold**, not a skill claim; a skill claim is NOT registered (the synthetic gate L11 checks the wiring separately).

---

<a id="empirics"></a>

## 🌍 The empirical layer: data and provenance

### What is in the cache

| file | size | source | what is inside | fetched |
|---|---|---|---|---|
| `ncep2025_uv.npz` | 3.9 MB | [NOAA PSL](https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.dailyavgs/pressure/uwnd.2025.nc) (uwnd + vwnd) | NCEP/NCAR Reanalysis 1, daily means of 2025, levels **850/500/250 hPa**, box **30–80N, 20W–70E**; arrays `u850, v850, u500, v500, u250, v250` (day × lat × lon) + `days, lat, lon` | 2026-12-05 |
| `ibtracs_atl_2022_2024.csv` | 172 KB | [NOAA NCEI](https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r00/access/csv/ibtracs.last3years.list.v04r00.csv) | IBTrACS v04r00, the NA basin, seasons 2022–2024, 10 columns: SID, SEASON, BASIN, ISO_TIME, LAT, LON, DIST2LAND, USA_STATUS, USA_WIND, USA_PRES | 2026-12-05 |
| `icon_ensemble_20261205.json` | 158 KB | [Open-Meteo ensemble API](https://ensemble-api.open-meteo.com/v1/ensemble) (models=icon_seamless, past_days=3, forecast_days=5) | ICON-EPS: **39 members × 192 h × 2 points** (44.22N 43.08E, 45.03N 39.05E), temperature_2m, wind_speed_10m | 2026-12-05 |
| `era5_truth_20261205.json` | 10 KB | [Open-Meteo archive API](https://archive-api.open-meteo.com/v1/archive) (ERA5) | the truth: hourly temperature_2m, 2026-11-28..12-04, the same 2 points | 2026-12-05 |

The full table with URLs is in [data_empirical/PROVENANCE.md](data_empirical/PROVENANCE.md);
the details of the schemas and cache rules are in [data_empirical/README.md](data_empirical/README.md).

### Methodological decisions (all declared before the run)

| decision | statement | where |
|---|---|---|
| the box metric | uniform with dx = R·cos(lat_mid)·dlon, dy = R·dlat; the distortion at the box edges is recorded | `empirical.real_vorticity` |
| the date choice E01/E02/E03 | a single rule: the maximum track length among the 14 start dates from 2025-01-15 | `empirical.select_real_triad` |
| the life track | sequential, day by day; each vortex is the nearest candidate of the same sign within 2500 km/day | `empirical._track_one_dir` |
| the period grid | 3.0…60.0 days with a step of 0.5 (declared) | `empirical.E03_PERIOD_GRID` |
| the ensemble ranks | discrete; the χ² expectation — the exact 1/(M+1) for every value, no binning | `unified.phase_ensemble_talagrand` |
| CRPS | a piecewise-exact integral over breakpoints against the closed absorption form (agreement 1e-16 — a check of the formulas, not of nature) | `empirical._crps_piecewise_exact` / `_crps_absorption` |
| the negative control of the period scan | pure noise → R² ≤ 0.25 (the bias of 3 parameters / 30 points) | gate L28 |

### The real-run results in one block

```text
E01  date 2025-01-25 (offset 10 days); a = 3039 km; Gamma_tot = 5.51e+07 m2/s;
     omega0 = 9.50e-07 s^-1; signs ++-; track 9 days
E02  omega0: 850 1.00e-07 · 500 9.50e-07 · 250 1.17e-06 s^-1;
     twist dln w/dln p = -2.0097; tilt 850-500 = 1733 km · 500-250 = 1499 km
E03  track 9 days from 2025-01-25; P* = 7.0 days (R² = 0.39, an observation);
     ea = 0.155; eg = 0.418; psi = 2.04; K = 1.0670; w_eff = 1.01e-06 s^-1
E04  cases 6 × 39 members; spread 0.48 C · RMSE 1.32 C · ratio 0.366;
     Talagrand [4,1,0,1,0] (chi2/k = 1.80); CRPS def==abs: 4.9e-16; CRPS 0.791 C;
     controller alpha: 1.00 → 2.50 (clip) → 2.50 → 2.50
E05  cyclones per season: 2022: 3 · 2023: 3 · 2024: 0 → p_clim = 2.00/season;
     e = 0.8704 (check 1.1e-16); p* = 0.02872; p*/p_clim = 0.0144
E06  points 1419 / storms 36 (train 955 / test 464); classes [HU, TD, TS] = [435, 216, 768];
     test accuracy = 0.627 against the majority 0.541; provenance: real
```

---

<a id="gallery"></a>

## 🖼 Visual gallery

All the plots below are computed by **the code of the laboratory itself** (the same seed, the
same configurations as in the gates) — not artistic pictures but real runs. The asset
generator script is part of the package; the figures are regenerated by a single command.

### The master formula and its layers

| | |
|---|---|
| ![master formula](assets/fig_master_formula.png) | ![turnover cycle](assets/fig_cycle_w.png) |
| *Left: the unified correction K(ea, eg, ψ) — a family of curves over the circulation breathing; the vertical dashed line is the L18/L02 preset (ea = 0.37); on the right — the divergence at \|ea\|→1, cut off by the admissibility gate L04. Right: the Jensen layer — the 1st, 2nd and 3rd orders against the exact Gauss–Hermite and MC 4·10⁶ (gates L08/L23).* | *The turnover cycle W(φ) for the preset (0.37, 0.52, 0.80): the mean = K = 1.0799 (gate L21), ±σ = 0.440 (U1), the exact max/min = 1.891/0.609 from the stationary-point roots (gate L22). The right panel: the Popoviciu inequality — the margin (max−min)/(2σ) = 1.46 ≥ 1 (gate L29).* |

### The predictability spectrum and the value

| | |
|---|---|
| ![pi spectrum](assets/fig_pi_spectrum.png) | ![value](assets/fig_value.png) |
| *Π(k) = 3k^(2/3)·(k\*^(1/3) − k^(1/3)): argmax = (8/27)·k\* and max = (4/9)·k\* against the numerical scan (gates L09/L25). Right: the horizon t_h(k) — the closed P6 form (2.4) against the numerical integral (2.3): agreement 6.1e-8; t_h(k\*) = 0.* | *The "breathing → dispersion → value" coupling (U6, gate L26): on the registered P7 axis the maximum of V\* is at α = 1 (the law F11-D); the unaccounted phase (α_need = 1.080) costs 3.9% of the value. Right: the wide axis — CRPS has a strict minimum at α = 1 (4/4 comparisons); the honest context V\*(1.4) > V\*(1) is recorded in the gate.* |

### The ensemble, the period, the stack, the detector

| | |
|---|---|
| ![ensemble](assets/fig_ensemble_period.png) | ![stack](assets/fig_stack.png) |
| *Left: the Talagrand ranks of the phase ensemble (U7, gate L27): χ²/k = 0.87 against the exact expectation 2000/33; the negative control 0.416 < 0.5. Right: the recovery of the breathing period from a noisy series (U8, gate L28): P\* = 12.0 days recovered exactly; pure noise gives R² = 0.17 < 0.25.* | *The stack smoothness κ(2N) ≤ 1.1·κ(N) (gate L19): the demo stack 0.0168 against the control jump 14.44. Right: the w₀/w_eff profile over height — the correction K shifts the turnover at every level (gate L10).* |

| | |
|---|---|
| ![detector](assets/fig_detector.png) | ![sessions](assets/fig_sessions.png) |
| *The triad detector (gates L07/L17): Gaussian blobs → noise 2% of the peak (seed 20261205) → detection: the center 0.09 cell, a Γ-error of 4.1% ≤ 6% (the band derived analytically), an a-error of 0.14%.* | *The append-only journal: 5 records, the growth 16 → 35 gates; the bands are never edited retroactively — a new version = a new line.* |

### Real data (gates E01–E03)

| | |
|---|---|
| ![empirics](assets/fig_empirical.png) | ![real breathing](assets/fig_empirical_breathing.png) |
| *A REAL 500 hPa field of NCEP/NCAR R1 for 2025-01-25 with the laboratory detection (gate E01): a = 3039 km, Γ_tot = 5.51e7 m²/s, ω₀ = 9.50e-7 s⁻¹; the dashed circles are the circulation integration disks. Right: the real stack 850/500/250 (gate E02): ω₀ strengthens toward the top, the twist −2.010, the tilts 1733/1499 km.* | *The REAL life track of the triad (gate E03): 9 days, the series a(t) and Γ_tot(t); the R²-scan over the declared grid gives P\* = 7.0 days (R² = 0.39 — an observation) → ea = 0.155, eg = 0.418, ψ = 2.04 → K = 1.067, w_eff = 1.01e-6 s⁻¹.* |

### The forge layer (P7 METHODFORGE) — its own 6 figures

| | |
|---|---|
| ![f1](forge/assets/fig_f1_barrier_spectroscopy.png) | ![f2](forge/assets/fig_f2_pi_spectrum.png) |
| *F01: barrier spectroscopy — the exponents 1/4 and −3/4 on a 12×12 grid (gate V45)* | *F02/F03: the spectrum Π(k) — argmax (8/27)k\*, max (4/9)k\* (V46/V47)* |
| ![f3](forge/assets/fig_f3_dns_front.png) | ![f4](forge/assets/fig_f4_controller.png) |
| *F04–F06: the twin-DNS contamination front (full mode: V48–V50)* | *F07/F08: the spread-skill controller with an off-test (V51/V52)* |
| ![f5](forge/assets/fig_f5_seeding_tax.png) | ![f6](forge/assets/fig_f6_budget_value.png) |
| *F12: the Jensen tax on seeding (V56)* | *F13/F14: the observation budget and the value (V57/V58)* |

### Animations

| animation | what it shows |
|---|---|
| ![stack](assets/anim_tower.gif) | the 3D triad stack 850→500→250 hPa, 40 levels; color = the correction K; a 360° camera sweep |
| ![kirchhoff](assets/anim_kirchhoff.gif) | the RK4 dynamics of three vortices with breathing Γᵢ(t) (the gate L06 configuration): the sides are preserved, the triad rotates; on the right — the breathing phase of the TRX-13 preset with Γ_tot going negative (observation L15) |

---

<a id="journal"></a>

## 🗂 The session journal

Every `--self-test` run appends **one JSON line** to `sessions/sessions.jsonl`
and refreshes `sessions/LATEST.json`. The journal discipline is the same as that of HISTORY.md:
**the records of past sessions are never edited or deleted**; a new session = a new line;
changes are visible via `--session diff`; the bands (BANDS) are copied into the record as they are —
their editing between sessions becomes visible on comparison.

### The record schema

```jsonc
{
  "id": "s20261205T193236Z",              // s + a UTC stamp
  "iso_utc": "2026-12-05T19:32:36+00:00",
  "python": "3.12.16", "numpy": "2.1.3",
  "platform": "Linux-…-x86_64-with-glibc2.41",
  "cwd": "/path/to/triad_lab",            // where the run was executed
  "argv": ["--self-test", "--note", "…"], // the full argv
  "note": "v1.0.0-unified final record: …",
  "lab_version": "1.0.0-unified",
  "summary": {"pass": 32, "fail": 0, "skip": 1, "info": 2},
  "gates": [ {"id": "L01", "title": "…", "tier": "registered",
              "status": "PASS", "value": "8.88e-16", "band": "<= 1e-12 …"}, … ],
  "digest": "a92fd53d742d…"               // sha256 of the canonical gate record
}
```

### The session life cycle

```mermaid
stateDiagram-v2
    [*] --> Run: python3 run_lab.py --self-test
    Run --> PASS: the value is inside the band
    Run --> FAIL: the value is outside the band; a HISTORY entry with a quote
    Run --> SKIP: cannot be computed, with a reason
    Run --> INFO: observation (no verdict required)
    PASS --> Record: one line into sessions.jsonl
    FAIL --> Record
    SKIP --> Record
    INFO --> Record
    Record --> LATEST: overwriting sessions/LATEST.json
    LATEST --> Diff: --session diff (status/band changes, drifts)
    LATEST --> Resume: --session resume (what to continue from + hints)
    Diff --> [*]
    Resume --> [*]
```

### The history of the five recorded sessions

| id | time (UTC) | summary | note |
|---|---|---|---|
| `s20261205T072746Z` | 07:27:46 | PASS 16 · FAIL 0 · SKIP 1 · INFO 2 | v0.2: the L13 SKIP lifted (P6 found in code/), registered L18 (measured breathing) and L19 (the stack smoothness criterion) |
| `s20261205T073258Z` | 07:32:58 | PASS 16 · FAIL 0 · SKIP 1 · INFO 2 | a repeat v0.2 run (stability) |
| `s20261205T192329Z` | 19:23:29 | PASS 32 · FAIL 0 · SKIP 1 · INFO 2 | **v1.0.0-unified**: methodforge + triad_lab merged into one laboratory; +10 unified-theory gates (L20–L29) |
| `s20261205T192549Z` | 19:25:49 | PASS 32 · FAIL 0 · SKIP 1 · INFO 2 | v1.0.0-unified (record 2): E02 moved to the unified date-selection rule |
| `s20261205T193236Z` | 19:32:36 | PASS 32 · FAIL 0 · SKIP 1 · INFO 2 | **the v1.0.0-unified final record**: the EN/RU theory documentation, README, HISTORY 9–12 |

The digest of the latest session: `a92fd53d742dec2f0e270967b7c4e2c917e199fb5a843ed9213408f63038c99b`.
The full breakdown of the format, the CLI and the SKIP-lifting hints is in [sessions/README.md](sessions/README.md).

A sample output of `--session diff` (two different runs of the same version):

```text
SESSION DIFF · s20261205T192549Z -> s20261205T193236Z
  summary: PASS 32 · FAIL 0 · SKIP 1 · INFO 2  ->  PASS 32 · FAIL 0 · SKIP 1 · INFO 2
  the digest matches: the gate state did not change (a deterministic run)
  no status changes
  no values without a status change
```

---

<a id="discipline"></a>

## ⚖️ Discipline and honesty

### The five gate statuses

| status | what it means | how many in the laboratory |
|---|---|---|
| 🟢 `registered` | the law has been verified **independently**: a closed form + quadrature/MC/foreign archive | 14 (L01, L03–L06, L08, L09, L12, L13, L20–L23, L29) |
| 🟡 `provisional` | a laboratory construction with **declared units** (ν_eff, ℓ, the α axis, the stack semantics) | 6 (L02, L10, L19, L24, L25, L26) |
| 🔧 `plumbing` | wiring on **synthetic data**: the connection is checked, not the skill | 7 (L07, L11, L14, L17, L18, L27, L28) |
| 👁 `observation` | an observation **without a verdict** | 2 (L15, L16) |
| 🌍 `empirical-plumbing` | wiring on **REAL data** from the committed cache | 6 (E01–E06) |

### The rules that must not be violated

1. **Bands are declared BEFORE the run.** `gates.BANDS` is fixed in the same commit as the
   gate code, before the recorded session. Editing a band retroactively is visible via
   `--session diff` ("BAND CHANGED" — a red flag).
2. **Misses are quoted, not deleted.** A gate that fails is carried into HISTORY.md
   with a quote. The journal is append-only: session records are never edited.
3. **A gate that cannot be computed does not pretend.** No polyvortex archive → SKIP with
   a reason; no empirics cache → SKIP with a `fetch_empirical.py` hint.
4. **Synthetic data is tagged.** Every plumbing gate prints `SYNTHETIC (a wiring check,
   not skill)`. Skill is checked only on real labels — and even there the 0.5 threshold
   is declared as a wiring threshold (E06).
5. **Negative controls are mandatory.** A profile jump must fail L19; pure noise
   must not find breathing in L28; the phase-blind forecast must be biased in L27;
   ea = 1.05 must give INADMISSIBLE in L10; ν_eff ≤ 0 must refuse in L24.
6. **Bridges to foreign archives come with cross-checks.** L05 (the anchors), L12 (polyvortex), L13 (P7) —
   the numbers are cross-checked against the sources to the last digit.

### Two-register honesty (the TRX-13 heritage)

The practical register (what connects the operations: the economics conventions, the declared
units, the wiring thresholds) is separated from the fundamental (what chaos allows: the horizon
bounds, the inequalities, the closed forms). No practical convention is passed off as a law of
nature, and vice versa — see [forge/README.md](forge/README.md) §two registers.

---

<a id="limits"></a>

## ⚠️ Limitations (the things that must not be forgotten)

1. **The triad→barrier bridge is provisional.** ν_eff is a declared unit; the identification
   γ(k_a) = w_eff is a hypothesis. The spectral verification on real data requires
   0.25° fields (not downloaded; an open item).
2. **The harmonic breathing model on the real series is an observation.** The life track of the
   synoptic triplet = 9 days; P\* = 7.0 days at R² = 0.39 — this is a measurement, not a law
   registration. The synthetic verification of the harmonic model is L18/L28.
3. **The vertical stack is an interpretation.** "Triangles rising upward" = pressure levels
   is an assumption not confirmed by the author of the original problem; the real values of
   the twist (−2.010) and the tilts (1733/1499 km) are observations without a verdict.
4. **The empirics cache is committed.** The gates are reproducible, but tied to the downloads
   of 2026-12-05; a refresh is `fetch_empirical.py` + a new session run.
5. **E04: 6 real cases** — the sample is small; Talagrand/the controller are published as
   observations; a band exists only on the CRPS identity (a formula check).
6. **L26: the law F11-D is reproduced on the registered P7 configuration**; on the wide
   axis in the laboratory construction V\*(1.4) > V\*(1) — recorded as context, not hidden.
7. **The ML layer:** E06 is wiring on real labels with a split by storms; no skill
   claim; the synthetic gate L11 remains the only "skill" (and it is wiring).

---

<a id="roadmap"></a>

## 🗺 Roadmap

| direction | what is done | what is next |
|---|---|---|
| the "triad → barrier" bridge | U4/L24: a closed form with the C_K invariance | a spectral verification on real data: download 0.25° fields (NCEP FNL / ERA5), measure ε(k) and compare k\*(w_eff) with the observed barrier |
| measured breathing | E03: a real 9-day track, P\* = 7.0 days (R² = 0.39) | long series: the 2025 season in the box, several triads, comparing the σ distribution with the Popoviciu bound (U9) |
| the vertical stack | L10/L19 + E02: the twist −2.010, the tilts 1733/1499 km | improving the level matching (currently — minimum displacement with matching signs), ERA5 vertical sections at 0.25° |
| the ensemble | U7/L27 (the phase ensemble) + E04 (ICON-EPS, 6 cases) | expanding the case sample (past_days=30), the phase calibration of the operational ensemble: "the truth = the cycle phase" → the α_need inflation |
| the ML layer | L11 (wiring) + E06 (real labels, 0.627 vs 0.541) | gradient boosting instead of centroids, features from the chain (ln K, w_eff), a split by seasons; a skill claim — only after a separate band registration |
| the forge layer | 14 methods F01–F14, 16 gates V43–V58 | the DNS layer in CI (currently SKIP in fast mode), the protocol in JSON + a registration history |
| the detector | L07/L17 (synthetic up to 2% noise) + E01–E03 (real fields) | moving the thresholds into a declared per-dataset register; multi-vortex configurations (N > 3, U10) |
| integration | the L13 P7 hook, the polyvortex/P6 bridges | including the laboratory gates in the repository-wide CI; the master hook of master_col_smar.py |

---

<a id="faq"></a>

## ❓ FAQ and troubleshooting

**Q: Why is L12 = SKIP?**
A: Gate L12 cross-checks the formulas against the **polyvortex** archive (TRIVORTEX), which is not
in this repository. How to lift it: clone polyvortex and set `export POLYVORTEX_DIR=/path/to/polyvortex`
(it checks for `python/polyvortex/__init__.py`; optionally it picks up the table
`results/protocols/W7_bridge_default.json`). Everything else works without it.

**Q: Why does L13 find P6 automatically?**
A: Since version 1.0.0-unified the bridge looks for `p6_predictability.py` in the standard location of
this repository (`research_predictability/code/`), next to P7 (`forge/`) and in `P6_DIR`.
If you run triad_lab outside the repository structure — set `P6_DIR` and `P7_DIR`.

**Q: The run crashes on importing numpy?**
A: numpy is mandatory (the MC gates, the empirics fields): `pip install numpy`. matplotlib is needed
only for `--demo` and figure regeneration.

**Q: Can I run without a session record?**
A: Yes: `--no-session`. But we recommend recording: the journal is part of the methodology.

**Q: A run on another machine gives a different digest?**
A: The digest covers the canonical gate record (id, title, tier, status, value, band).
The values depend only on the declared seeds, so on machines with the same numpy
version the values match bitwise; the platform is fixed in the record for transparency.
If the values diverge — check the numpy version (the record was made on 2.1.3) and that
the `data_empirical/` cache was not refreshed between the runs.

**Q: How do I add my own gate?**
A: (1) add an `Lxx()` function to `triad_lab/gates.py`; (2) **declare the band in `BANDS`
of the same commit**; (3) add it to the `ALL` list; (4) the first run with the new gate — with
a `--note` explaining why the gate exists. The discipline order: the band before the run.

**Q: How do I refresh the empirical cache?**
A: `python3 fetch_empirical.py RAW_DIR OUT_DIR` (see [Quick start](#quickstart)).
The script rewrites the cache and `PROVENANCE.md`. After the refresh make a new run —
the session diff will show what changed in the E01–E06 measurements.

**Q: What are the units?**
A: In the synthetic part — arbitrary consistent ones (length = a, circulation = G₁). In the empirics:
a in meters (printed in km), Γ in m²/s, ω in s⁻¹, the level in hPa. A gate prints the units
next to the value.

**Q: What does INADMISSIBLE in the output mean?**
A: It is not an error: the parameters left the domain of the law (\|ea\| ≥ 1 ⇔ C_Ch ≤ π·ln2).
The laboratory honestly refuses to compute. See gate L04.

---

<a id="integration"></a>

## 🔌 Repository integration

| link | how it works |
|---|---|
| `research_predictability/code/p6_predictability.py` | the P6 engines (ROST/MERA/ANTIGRAD) — the L13 hook uses them via the forge layer; auto-search over `code/` |
| `research_predictability/README.md` | the parent P6 predictability theory: the b-cascade, twin-DNS, the antigrad economics |
| `forge/` inside the laboratory | P7 METHODFORGE moved inside triad_lab (the session of 2026-12-05); the former paths `methodforge/`, `work/methodforge` are fallbacks |
| polyvortex (an external archive) | the L05/L12 cross-check + the calibration law H1; connected via `POLYVORTEX_DIR` |
| master_col_smar.py | the master laboratory of the repository; the hook blocks for it are in `research_predictability/code/P6_INTEGRATION.md`; the laboratory modules import nothing from the master (the same isolation discipline as P6) |

```mermaid
flowchart LR
    subgraph repo["navier-stokes-b / research_col_smar"]
        MASTER["master_col_smar.py<br/>the master laboratory"]
        subgraph pred["research_predictability"]
            P6["code/p6_predictability.py<br/>P6: ROST·MERA·ANTIGRAD"]
            subgraph tl["triad_lab (this folder)"]
                FORGE["forge/p7_methodforge.py<br/>P7: GENA · V43–V58"]
                CORE["triad_lab/ package<br/>L01–L29 · E01–E06"]
            end
        end
    end
    PV["polyvortex<br/>(an external archive, POLYVORTEX_DIR)"]
    CORE -->|"the L13 hook"| FORGE
    FORGE -->|"importing the engines"| P6
    CORE -->|"the L05 · L12 cross-check"| PV
    MASTER -.->|"hook blocks<br/>(comment-only)"| P6
```

---

<a id="links"></a>

## 📚 References and citation

The key scientific sources of the theory (the full list — [theory/unified_theory_RU.md](theory/unified_theory_RU.md) §10):

1. **Lorenz E. N.** The predictability of a flow which possesses many scales of motion // Tellus. 1969. Vol. 21. Pp. 289–307.
2. **Leith C. E., Kraichnan R. H.** Predictability of turbulent flows // J. Atmos. Sci. 1972. Vol. 29. Pp. 1041–1058.
3. **Murphy A. H.** The value of climatological, categorical and probabilistic forecasts in a cost–loss ratio situation // Mon. Wea. Rev. 1977. Vol. 105. Pp. 803–816.
4. **Richardson D. S.** Skill and relative economic value of the ECMWF ensemble prediction system // Q. J. R. Meteorol. Soc. 2000. Vol. 126. Pp. 649–667.
5. **Talagrand O., Vautard R.** Evaluation of probabilistic prediction systems // Proc. ECMWF Workshop on Predictability. 1997.
6. **Hersbach H.** Decomposition of the continuous ranked probability score for ensemble prediction systems // Wea. Forecasting. 2000. Vol. 15. Pp. 559–570.
7. **Popoviciu T.** Sur les équations aux différences finies… // Mathematica (Cluj). 1965. Vol. 7(30). Pp. 169–172 (the inequality σ ≤ (max−min)/2).
8. **Isaev I. Kh.** TRX-13 — the antigrad predictability of a convective vortex cell, v2.0.0 Extended Edition // TRIVORTEX, wild8highlander/Trivortex, 2025–2026.
9. **Isaev I. Kh.** The predictability theory of the b-cascade laboratory (P6), 1.0.0-pred // navier-stokes-b / research_predictability, 2026.
10. **Isaev I. Kh.** METHODFORGE — the method forge (P7), 2.0.0-forge // navier-stokes-b / research_predictability, 2026.
11. **NCEP/NCAR Global Reanalysis 1** // NOAA PSL. Fetched 2026-12-05 (see PROVENANCE.md).
12. **IBTrACS v04r00, last 3 years** // NOAA NCEI. Fetched 2026-12-05.
13. **Open-Meteo Ensemble & Historical Weather APIs** (ICON-EPS; ERA5). Fetched 2026-12-05, the snapshots are in data_empirical/.

**The code bibliography:**

- [theory/unified_theory_RU.md](theory/unified_theory_RU.md) / [EN](theory/unified_theory_EN.md) — the full unified theory (221 / 214 lines, all derivations)
- [docs/methodforge_theory_RU.md](docs/methodforge_theory_RU.md) / [EN](docs/methodforge_theory_EN.md) — the forge-layer theory
- [sessions/LATEST.json](sessions/LATEST.json) — the latest session with all values
- [data_empirical/PROVENANCE.md](data_empirical/PROVENANCE.md) — the data provenance

---

<a id="docsmap"></a>

## 🗺 Documentation map

| document | scope | about |
|---|---|---|
| [the triad_lab/ package README](triad_lab/README.md) | 14 modules | the API of every module: signatures, invariants, code examples |
| [the data_empirical/ README](data_empirical/README.md) | the empirics cache | the file schemas, the cache rules, refreshing, provenance |
| [the docs/ README](docs/README.md) | the forge theory | the structure of methodforge_theory_EN/RU: sections, how to read |
| [the forge/ README](forge/README.md) | P7 METHODFORGE | GENA O1–O5, the methods F01–F14, the gates V43–V58, the protocol |
| [the sessions/ README](sessions/README.md) | the journal | the JSONL schema, the CLI, diff/resume, the history, RESUME_HINTS |
| [the theory/ README](theory/README.md) | the unified theory | U1–U10 with derivations, the EN/RU document map |
| [the assets/ README](assets/README.md) | the gallery | the figure list, how to regenerate, what computed them |

---

<div align="center">

## 🧪

**triad_lab v1.0.0-unified** · PASS 32 · FAIL 0 · SKIP 1 · INFO 2 · digest `a92fd53d742d`

*Built in the KASKAD-LAB style: one theory, one folder, 35 local gates + 16 in the hook,
10 new laws with closed forms, 6 empirical gates on real data,
the bands declared before the run, the misses quoted rather than deleted.*

<a href="https://github.com/wild8highlander"><img src="https://github.com/wild8highlander.png?size=90" width="45" style="border-radius:50%" alt="wild8highlander"/></a><br/>
**wild8highlander** · the [navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b) program · research_col_smar / research_predictability

</div>
