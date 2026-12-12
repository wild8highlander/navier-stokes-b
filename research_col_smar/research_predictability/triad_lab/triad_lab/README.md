<div align="center">

# 📦 The `triad_lab/` Package — 14 Modules of the Unified Laboratory

### **Physics core · data pipeline · unified theory · gate discipline**

`__init__.py` exports all modules at once: `from triad_lab import laws, state, detect, kirchhoff, chain, stack, ml, bridges, gates, sessions` · version `1.0.0-unified`

[![modules](https://img.shields.io/badge/modules-14-8957E5?style=flat-square)](#-module-map)
[![laws](https://img.shields.io/badge/closed_forms-34-3FB950?style=flat-square)](#laws)
[![dependencies](https://img.shields.io/badge/dependencies_numpy+stdlib-3776AB?style=flat-square)](#-package-invariants)

[⬅ back to the laboratory README](../README.md)

</div>

---

<a id="map"></a>

## 🗺 Module Map

```mermaid
flowchart LR
    subgraph phys["physics core"]
        LAWS["laws.py"]
        STATE["state.py"]
        CHAIN["chain.py"]
        KIRC["kirchhoff.py"]
        UNI["unified.py"]
    end
    subgraph data["data pipeline"]
        DET["detect.py"]
        STACK["stack.py"]
        EMPIR["empirical.py"]
        ML["ml.py"]
    end
    subgraph disc["discipline and output"]
        GATES["gates.py"]
        BRIDGES["bridges.py"]
        SES["sessions.py"]
        VIZ["viz.py"]
    end
    DET -->|"Snapshot → TriadState"| STATE
    STATE --> CHAIN
    LAWS --> CHAIN & UNI
    KIRC --> CHAIN
    CHAIN --> STACK & ML & UNI
    DET --> EMPIR & STACK
    UNI & EMPIR & ML & STACK & BRIDGES & LAWS & STATE & DET & KIRC --> GATES
    GATES --> SES
    DET & STACK --> VIZ
```

| module | role | size | main export |
|---|---|---|---|
| [laws.py](#laws) | closed forms of all laws | 7.3 KB | `k_unified`, `lagrange_omega`, `pi_spectrum` |
| [state.py](#state) | state objects | 4.3 KB | `TriadState`, `Breathing`, `fit_breathing` |
| [chain.py](#chain) | master chain "snapshot → turnover" | 3.8 KB | `evaluate`, `omega_eff_range` |
| [detect.py](#detect) | field snapshot → triad | 5.2 KB | `detect_triad`, `synthetic_snapshot` |
| [kirchhoff.py](#kirchhoff) | RK4 dynamics | 2.0 KB | `integrate`, `equilateral` |
| [stack.py](#stack) | vertical stack of levels | 6.5 KB | `VerticalStack`, `k_slope_max` |
| [ml.py](#ml) | ML residual | 3.9 KB | `ResidualRidge`, `ClassifierSlot` |
| [unified.py](#unified) | unified theory U1–U10 | 22.1 KB | `cycle_moments`, `triad_to_barrier` |
| [empirical.py](#empirical) | real-data layer | 34.2 KB | `select_real_triad`, `real_ensemble_stats` |
| [bridges.py](#bridges) | bridges to external archives | 5.6 KB | `polyvortex_crosscheck`, `p7_hook` |
| [gates.py](#gates) | 35 gates + BANDS | 52.2 KB | `run_all`, `BANDS` |
| [sessions.py](#sessions) | session journal | 11.3 KB | `record`, `save`, `diff` |
| [viz.py](#viz) | demo | 4.5 KB | `demo` |
| `__init__.py` | assembly point | 0.3 KB | version `1.0.0-unified` |

---

<a id="laws"></a>

## ⚛️ laws.py — laws with closed forms

A "code of laws" module: every function is either a law verified against an external
archive or an original extension (stated explicitly in the module docstring — "what belongs to whom").

| function | formula | source | status |
|---|---|---|---|
| `lagrange_omega(γ_tot, a)` | ω₀ = Γ_tot/(2πa²) | TRX-13 E3 | registered |
| `ngon_omega(γ, R, n)` | ω_N = Γ(N−1)/(4πR²) | classical / polyvortex | registered |
| `k_pulsation(ea)` | (1−ea²)^(−3/2) | Lemma D (polyvortex) | registered |
| `k_unified(ea, eg, ψ)` | (1−ea²)^(−3/2)·(1−eg·ea·cos ψ) | **here** | provisional (kinematics; dynamics — the ea=0 slice) |
| `k_quadrature(ea, eg, ψ)` | phase average (trapezoid, 2¹⁶) | independent check | registered |
| `gauge_amplitude(C_Ch)` | ε = 1/(e^(C/π) − 1) | polyvortex H1 | registered |
| `gauge_frequency(C_Ch, T)` | (2π/T)·e^(C/π) | polyvortex H1 | registered |
| `is_admissible(C_Ch)` | C_Ch > C\* = π·ln2 | polyvortex theorem B | registered |
| `t_comp(n, C_Ch, γ)` | T_comp = 2π·e^(C/π)·4π·C·(1−ε²)^(3/2)/(γ(N−1)) | polyvortex W7 (D1) | registered |
| `gamma_breathing(Γᵢ, ε_b, lags)` | effective (eg, ψ) of the circulation sum | here (for the TRX-13 preset) | observation (L15) |
| `jensen_gap(f, x₀, Σ)` | ½·Tr(H·Σ), Hessian via finite differences | P7 M7 | registered |
| `omega_jensen_rel(σ_a_rel)` | 3σ² | P7 M7 | registered |
| `pi_spectrum(k, k\*)` | Π(k) = 3k^(2/3)(k\*^(1/3)−k^(1/3)) | P7 M2/M3 | registered |
| `pi_argmax(k\*)` / `pi_max(k\*)` | (8/27)k\* / (4/9)k\* | P7 V46/V47 | registered |
| `C_STAR` | π·ln2 | polyvortex | registered |

```python
from triad_lab import laws
laws.k_unified(0.37, 0.52, 0.80)        # 1.079905...
laws.lagrange_omega(1.4, 1.0)           # 0.222817054...  (TRX-13 anchor)
laws.is_admissible(0.5)                 # False — outside the domain, the laws will refuse
laws.k_pulsation(1.05)                  # InadmissibleError — an honest refusal
```

---

<a id="state"></a>

## 🧿 state.py — state objects

### `TriadState(xy, gamma, level_hpa=None, meta={})`

Three point vortices. Derived properties:

| property | definition |
|---|---|
| `sides` | the three side lengths (pairs 1-2, 2-0, 0-1) |
| `a` | mean side |
| `deficit` | (max−min)/mean of the sides — deviation from equilaterality |
| `gamma_tot` | ΣΓᵢ |
| `centroid` | mean of xy |
| `area` | triangle area |
| `is_degenerate` | area < 0.05·a² (nearly collinear / collapsed) |
| `sign_pattern` | '+++' / '++−' / '+−−' / '−−−' by the number of Γ>0 |
| `omega_lagrange` | ω₀ = Γ_tot/(2πa²) |

### `Breathing(ea, eg, psi, source)`

Breathing parameters **per cycle** — they cannot be read off a single snapshot:

| source | meaning | where from |
|---|---|---|
| `"none"` | breathing not specified | the chain answers `NO_BREATHING` (an honest refusal) |
| `"declared"` | declared by the user | experiment / convention |
| `"gauge"` | gauge hypothesis G: ea = eps(C), C = (R/ℓ)² | `breathing_from_gauge`; ℓ is the declared unit |
| `"measured"` | least squares over a series of snapshots | `fit_breathing(t, a, Γ_tot, period)` |

`fit_breathing` — least squares over the basis [1, cos, sin]; ψ = θ_Γ − θ_a; requires ≥ 4 points per cycle
and a known period (the period is found by `unified.period_scan` — gates L28/E03).

---

<a id="chain"></a>

## ⛓ chain.py — the master chain

```text
w0    = Γ_tot / (2πa²)                     [TRX-13, E3]
K     = (1−ea²)^(−3/2) (1 − eg·ea·cos ψ)   [Lemma D + extension]
J     = 3 (σ_a/a)²                         [P7 M7, 2nd order]
w_eff = w0 · K · (1 + J)
```

| function | contract |
|---|---|
| `evaluate(state, br, sigma_a_rel=0.0) → ChainResult` | statuses: **OK** (computes w_eff), **INADMISSIBLE** (\|ea\| ≥ 1 — refusal), **NO_BREATHING** (source=none — refusal) |
| `omega_eff_range(state, br) → (min, max, ill)` | an honest interval for an unknown cycle phase; `ill=True` — the denominator is approaching zero (eg ≥ 1) |
| `regime_label(state, br) → str` | a rule, not learning: `++−/equilateral/pulsation-admissible` — the feature scaffold for ML |

`ChainResult(status, omega0, K, J, omega_eff, reason, breathing_source)`.

---

<a id="detect"></a>

## 🔍 detect.py — snapshot → triad

A transparent algorithm **with no learning**: smoothing → local extrema of \|ζ\| →
non-maximum suppression → the three strongest → sub-cell refinement → circulation
as an integral of raw ζ over a disk (r_int = 0.45·min sep).

| function | purpose |
|---|---|
| `vorticity_from_uv(u, v, dx, dy)` | ζ = ∂v/∂x − ∂u/∂y (axes [iy, ix]) |
| `gaussian_smooth(f, σ_cells)` | reflect padding, separable kernel |
| `detect_triad(snap, σ=2, rel=0.2, min_sep=6, r_frac=0.45)` | → `DetectionResult(ok, state, reason, n_candidates)`; rejects degenerate (nearly collinear) triads |
| `synthetic_snapshot(xy, γ, shape, dx, blob)` | **synthetic**: ζ = G/(πs²)·e^(−r²/s²) (blob integral = G) — a wiring check, not physics |

⚠️ The snapshot must be a **vorticity field** (from u/v reanalysis via
`vorticity_from_uv` or `empirical.real_vorticity`); a photograph of clouds will not do —
no centers or circulations can be extracted from it.

---

<a id="kirchhoff"></a>

## 🌀 kirchhoff.py — dynamics (RK4)

```text
dz_k/dt = (i/2π) Σ_{j≠k} Γ_j (z_k − z_j)/|z_k − z_j|²     — the E1 equations (TRX-13)
```

| function | purpose |
|---|---|
| `integrate(z₀, γ_fun(t), t_end, dt)` | RK4 with Γᵢ(t); → (t, Z[n+1, 3] complex) |
| `equilateral(a, phase)` | equilateral start: R = a/√3, angles 0/120/240° |
| `orientation_angle(Z)` | the unwrapped angle of the side z₂−z₁ (does not need the vorticity center — it is singular at Γ_tot(t)=0) |
| `side_deviation(Z)` | (max−min)/mean of the sides over the whole trajectory — a shape-preservation metric (gate L06: 5.5e-11) |

---

<a id="stack"></a>

## 🏛 stack.py — a vertical stack of triads by height

**Assumption (not confirmed by the author):** "triangles rising upward" = triads on
pressure levels; parameters between levels are interpolated linearly in ln p. The vertical
coupling is only what the chain derives: the twist τ = dω_eff/dln p and the tilt of the centroids.

| `VerticalStack` method | purpose |
|---|---|
| `__init__(levels)` | sorts bottom→top, **matches vortices** across levels (minimum total displacement given matching signs) |
| `at(p_hpa)` | the interpolated level (xy, γ, Breathing) |
| `fine(n=64)` | n levels, log-uniform |
| `chain(σ)` | a ChainResult for each level |
| `twist_and_tilt(σ)` | τ = (ω₂−ω₁)/Δln p and the centroid tilt between adjacent levels |
| `smoothness(n)` | max\|Δln K\| and max\|Δln w_eff\| (gate L10) |
| `k_slope_max(n)` | κ = max\|d ln K/d ln p\| — a resolution-invariant "smoothness" (gate L19); at a jump it is large at any resolution |

---

<a id="ml"></a>

## 🤖 ml.py — ML residual (physics = the baseline)

The module's honesty rules: a dataset must carry the `provenance` field
("synthetic" \| "real"); for synthetic data all metrics are printed tagged
`SYNTHETIC (wiring check, not skill)`.

| element | purpose |
|---|---|
| `FEATURE_NAMES` | `["ln_a", "gamma_tot", "deficit", "ea", "eg", "cos_psi", "sin_psi", "ln_K", "ln_abs_omega_eff", "valid"]` |
| `features(state, br, σ)` | the feature vector from the chain (0.0 in the ln K slot when the status is not OK) |
| `Dataset(X, y_true, y_phys, provenance)` | validates provenance |
| `physics_rotation(state, br, horizon, σ)` | the baseline: angle = ω_eff·horizon |
| `ResidualRidge(alpha)` | y_true ~ y_phys + w·standardized(X); numpy only; `fit`/`predict` |
| `ClassifierSlot(estimator)` | a wrapper for any sklearn-compatible model; the real-data example is `empirical.EmpiricalCentroid` (E06) |
| `rmse(a, b)` | root mean square |

---

<a id="unified"></a>

## 🔗 unified.py — the unified theory U1–U10

```mermaid
flowchart LR
    JFAM["j_family(ea)<br/>J₀ J₁ J₂ J₃"] --> MOM["cycle_moments(ea,eg,ψ)<br/>mean=K · mean² · σ · CV²"]
    MOM --> QUAD["cycle_moments_quadrature<br/>independent check (L21)"]
    ROOTS["_stationary_points<br/>bisection 1e-14"] --> RANGE["cycle_range(ea,eg,ψ)<br/>min/max/n_stations (L22)<br/>eg≥1 → ILL_POSED"]
    HE["jensen_bias_exact<br/>Gauss–Hermite 128"] & SER["jensen_bias_series<br/>3σ²+15σ⁴(+105σ⁶)"] & MC["jensen_bias_mc 4·10⁶<br/>seed 20261205"] --> L23["gate L23"]
    MOM -->|"CV²"| BRIDGE["triad_to_barrier(w_eff,a,ν_eff)<br/>ε · k* · k*direct (L24)"]
    BRIDGE --> PCH["pi_horizon_chain(k,k*,ε)<br/>γ · Π · t_h (L25)"] & NUM["horizon_numeric<br/>integral, 8000 nodes"]
    PCH --> VC["value_curve(α_grid)<br/>V* · CRPS (L26)"]
    MOM -->|"CV²"| AN["α_need = √(1+CV²)"]
    PSE["phase_ensemble_talagrand<br/>2000×32 seed 20261205"] --> L27["gate L27"]
    R2["_harmonic_r2"] --> PS["period_scan(t,a,Γ,grid)<br/>best P by R² (L28)"]
```

| law | functions | gate |
|---|---|---|
| U1 cycle moments | `j_family`, `cycle_moments`, `cycle_moments_quadrature` | L21 |
| U2 exact range | `_stationary_points`, `cycle_range` | L22 |
| U3 Jensen-2 | `jensen_bias_series`, `jensen_bias_exact`, `jensen_bias_mc` | L23 |
| U4 bridge | `triad_to_barrier` (ν_eff > 0 required — otherwise `ValueError`) | L24 |
| U5 closure | `pi_horizon_chain`, `horizon_numeric` | L25 |
| U6 value | `value_curve` (the MERA construction is declared: climate μ~U[0;3], σ~U[0.2;0.8], event = the 70th percentile, r = 0.025) | L26 |
| U7 phase ensemble | `phase_ensemble_talagrand` | L27 |
| U8 period | `_harmonic_r2`, `period_scan` | L28 |

`C_K_DEFAULT = 1.5` — a P6 convention, never changed; it drops out of the closed form for k\*.

---

<a id="empirical"></a>

## 🌍 empirical.py — the real-data layer (E01–E06)

Layer honesty: the gates read **only the cache** in `data_empirical/` (never the network); without the cache —
SKIP with a reason. Units: NCEP u/v in m/s, a 2.5° grid; ζ on the sphere with the approved uniform
metric (dx = R·cos(lat_mid)·dlon, dy = R·dlat).

### Declared constants (before the run)

| constant | value | where used |
|---|---|---|
| `LAT_BOX, LON_BOX` | 30–80N, −20–70E | all NCEP gates |
| `E01_DATE` | 2025-01-15 | target date |
| `E01_SCAN_DAYS` | 14 | date-selection window for the longest track |
| `E03_WINDOW_DAYS` | 45 | ± tracking window |
| `E03_TOL_KM` | 2500 | daily vortex drift tolerance |
| `E03_MIN_DAYS` | 8 | minimum track length |
| `E03_PERIOD_GRID` | 3.0…60.0 days, step 0.5 | R² scan |
| `E03_R2_FLOOR` | 0.15 | fit tolerance band |
| `IBTRACS_BOX` | 30–20N, 98–85W | Gulf of Mexico |
| `IBTRACS_SEASONS` | 2022, 2023, 2024 | climatology |
| `ANTIGRAD` | C=1.0, L=40.0, κ=0.4 | P6 conventions (never changed) |

### Pipelines

| function | gate | what it does |
|---|---|---|
| `cache_status()`, `load_ncep()` | all E | cache availability |
| `real_vorticity(u, v, lat, lon)` | E01/E02 | ζ on the sphere → (ζ, dx, dy) |
| `detect_real_triad(ζ, dx, dy, level)` | E01/E02 | the laboratory detector with real-data thresholds (σ=2, min_sep=3 cells ≈ 800 km, rel=0.15) |
| `select_real_triad()` | E01–E03 | a single rule: the longest track wins among the 14 dates |
| `track_lifespan(d, ref, i)` / `_track_one_dir` | E03 | sequential day-to-day tracking, same sign, 2500 km/day tolerance |
| `real_breathing()` | E03 | period scan → fit_breathing → K → w_eff (source=measured) |
| `real_vertical_stack()` | E02 | detection at 850/500/250 + matching + twist/tilts |
| `real_ensemble_stats()` | E04 | ICON-EPS vs ERA5: spread/RMSE/ratio, Talagrand, CRPS by two exact methods, the α controller |
| `_crps_piecewise_exact` / `_crps_absorption` | E04 | the breakpoint integral == the closed-form absorption (agreement 1e-16) |
| `real_climatology()` | E05 | IBTrACS → p_clim against p\* = C/(eL) |
| `real_labels_pipeline()` | E06 | track features → status {TD,TS,HU} → ClassifierSlot, split by SID |
| `EmpiricalCentroid` | E06 | nearest centroid (stdlib + numpy), compatible with `ml.ClassifierSlot` |

---

<a id="bridges"></a>

## 🌉 bridges.py — bridges to external archives

Discipline: **nothing is copied** from external modules; if an archive is not found, the gate
honestly reports SKIP with a reason.

| function | looks for | yields |
|---|---|---|
| `find_polyvortex()` | `POLYVORTEX_DIR` or a `polyvortex` folder (requires `python/polyvortex/__init__.py`) | a path or None |
| `polyvortex_crosscheck()` | — | cross-check: C\*, ω_N, ε(C), ω(C,T), the T_comp table (W7) → band 1e-12 (L12) |
| `find_p7()` | `forge/` (the default location), `methodforge/`, `work/…`, `P7_DIR` | the path to `p7_methodforge.py` |
| `find_p6(p7_root)` | next to P7, `code/`, `P6_DIR` | the path to `p6_predictability.py` |
| `p7_hook()` | — | the V43–V58 fast run: `{"total": 16, "passed": 13, "failed": 0, "skipped": 3}` (L13) |

---

<a id="gates"></a>

## 🧪 gates.py — the gate registry L01–L29 + E01–E06

Tolerance bands are declared in `BANDS` **before the run** and are never edited afterwards. If a gate fails,
its record is moved to the sessions journal with a quotation (not deleted).

```python
BANDS = dict(
    L01=1e-12, L02=1e-12, L03_exact=1e-15, L03_series=3e-12,
    L04_threshold=1e-14, L05_trx=5e-7, L05_rel=1e-14, ...
    L20_dev=1e-12, ..., L27_chi2=2.0, L27_det=0.48,
    E04_crps=1e-10, E04_min_cases=3, E05_recount=0, E05_e=1e-15, E06_floor=0.5,
)
```

| API | purpose |
|---|---|
| `run_all(verbose=True) → list[Gate]` | runs all 35; prints each gate's status/value/band and a summary |
| `Gate(id, title, tier, status, value, band)` | `status ∈ PASS/FAIL/SKIP/INFO` |
| `ALL` | the list of gate functions in execution order |
| exit code of `run_lab.py --self-test` | 0 if there are no FAILs, otherwise 1 |

A full breakdown of every gate is in the [root README](../README.md#gates-core)
(catalog I–IV with bands, real-run values, and the meaning of each FAIL).

---

<a id="sessions"></a>

## 🗂 sessions.py — the append-only journal

| API | purpose |
|---|---|
| `record(results, note, argv)` | assembles the record: id = s+UTC, environment (python/numpy/platform/cwd/argv), summary, gates, digest |
| `digest(rec)` | sha256 of the canonical JSON of the gate records (stable across runs) |
| `save(rec)` | appends to `sessions/sessions.jsonl` + rewrites `LATEST.json` |
| `load(limit)` | reads the journal chronologically |
| `diff(prev, cur)` | status changes, "BAND CHANGED" (a red flag), value drifts |
| `print_show / print_diff / print_resume` | console representations |
| `RESUME_HINTS` | the hint for clearing each SKIP (L12 → POLYVORTEX_DIR, E01–E06 → fetch_empirical.py) |

Details in [sessions/README.md](../sessions/README.md).

---

<a id="viz"></a>

## 🖼 viz.py — the `--demo` showcase

`demo(png_path="tower.png")`: takes the demo stack → makes a synthetic snapshot at each level
(shift +3.2, +2.6) → detection → stack → chain with σ_a = 0.03 → prints the level table
(a, Γ_tot, deficit, signs, w₀, K, w_eff, status, the ω_eff interval), twist/tilt,
smoothness → draws `tower.png` (3D Poly3DCollection, color = viridis by K, red + / blue −,
plus the w₀ and w_eff profiles over height).

---

<a id="invariants"></a>

## 🧷 Package Invariants

1. **Refusals are honest:** `InadmissibleError` (laws), `NO_BREATHING` (no breathing),
   `INADMISSIBLE` (chain), `SKIP` (gates) — no "cannot compute" situation ever pretends to be a number.
2. **Determinism:** every MC uses seed 20261205 (or 20260929 for the P7 configuration);
   phase grids 2¹⁴–2¹⁸; the periodic trapezoid rule is the standard quadrature anchor.
3. **No network calls during the gates:** the empirical layer reads only the frozen cache.
4. **Isolation from the master:** the modules import nothing from master_col_smar.py
   (the same discipline as P6/P7).
5. **Provenance is mandatory** for all ML data: `Dataset.provenance ∈ {synthetic, real}`.

<div align="center">

**14 modules · 34 closed forms · 35 gates · zero "hand-waving"**

[⬅ Laboratory README](../README.md) · [🌍 data_empirical](../data_empirical/README.md) · [⚒ forge](../forge/README.md) · [📐 theory](../theory/README.md)

</div>
