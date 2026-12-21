<div align="center">

<img src="../brand/modules/pyjulia-header.svg" alt="pyjulia" width="100%"/>
# ⚙️ phase-gyre-py-julia — Python &amp; Julia DNS engines of the Phase Gyre Atlas lab

### **The archived browser solver `dns_solver.js` ported exactly to NumPy/SciPy and FFTW.jl: grid N³ (any power of two), checkpoints, parallel sweeps, a self-updating forecast archive, a self-contained 3D HTML (Plotly) and VTI for ParaView**

**Verification: 48 pinned cases in Python, 44 cases / 272 checks in Julia, 0 failures — scalars and metric series match the references digit-for-digit (rel = 0.0)**

[![parity](https://img.shields.io/badge/verification-48_cases_·_0_failures-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-verification)
[![speed](https://img.shields.io/badge/speed-×6.7_vs_Node_32³-38BDF8?style=for-the-badge&labelColor=0B0F1A)](BENCHMARKS.md)
[![grid](https://img.shields.io/badge/grid-32³_→_256³+-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#-performance--scaling)
[![RU](https://img.shields.io/badge/Русская-версия-3776AB?style=for-the-badge&labelColor=0B0F1A)](README.ru.md)

</div>

---
## One solver, two native engines, one pinned truth

```mermaid
flowchart LR
    J["the archived engine<br/>dns_solver.js (Node 32³)"] --> R["the pinned ledgers<br/>data/js_reference/results"]
    J --> P["pygyre<br/>NumPy · SciPy · rFFT"]
    J --> L["GyreLab.jl<br/>FFTW · threads"]
    P --> V["verify: 48 pinned cases<br/>rel = 0.0"]
    L --> W["verify: 44 cases / 272 checks<br/>rel = 0.0"]
    V --> S["sweeps · checkpoints · VTI<br/>forecast archive"]
    W --> S
    classDef src fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    classDef py fill:#1E293B,stroke:#3776AB,stroke-width:1.5px,color:#F1F5F9;
    classDef jl fill:#1E293B,stroke:#9558B2,stroke-width:1.5px,color:#F1F5F9;
    classDef this fill:#3776AB,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    class J src
    class R mid
    class P py
    class L jl
    class V this
    class W jl
    class S mid
```


## What this is

One solver, three engines. The interactive laboratory
(`Cyclone_3D_lab/lab_3d`) runs `dns_solver.js` in a browser: an archived
`32³` pseudo-spectral DNS of rotating stratified flow with the phase-gyre
BKM brake. This package is that same solver — same physics, same constants,
same `Math.round` bookkeeping of the metric series — on
**Python (`pygyre`, NumPy/SciPy)** and **Julia (`GyreLab.jl`, FFTW)**, where
everything the browser pinned down became a parameter:

| Archived browser engine | These engines |
|---|---|
| `N = 32` hard-coded | `--N` any power of two: 64³, 128³, 256³… |
| naive per-line FFT | `scipy.fft` (workers = all cores) / `FFTW` MEASURE plans + threads |
| JS `float64` only | `--dtype float32` (≈2× speed, half memory), GPU via `backend='cupy'` |
| interactive realtime, step = frame | `run_all()` render-free + `--checkpoint-every` / `--resume` |
| one browser process | parallel protocol sweeps (`sweep`, `ProcessPoolExecutor`) |
| fixed forecast archive | `--update-dataset`: a fresh run appends to `forecast_dataset.json`, power laws are refit |
| WebGL raymarcher in-browser | self-contained `lab3d.html` (Plotly isosurface + slices + forecast band) and `.vti` for ParaView |

Both engines are cross-verified against the same frozen references: the
archived ledgers, a Node re-run of the JS solver, and the regime atlas —
see [Verification](#-verification).

## 🌊 Physics

Three run families share one spectral core:

| Family | What it solves |
|---|---|
| `dipole` | a rotating dipole under the phase-gyre brake — the lab's main test flow (RK2-Heun with the exact viscous integrating factor) |
| `taylor_green` | Taylor–Green decay with optional `B_θ` kicks (classical RK4) |
| `forced_boussinesq` | continuously forced rotating stratified turbulence (standard geophysical DNS): |

    ∂u/∂t + (u·∇)u + f ẑ×u = −∇p + b ẑ + F + ν∇²u − μ(k) u
    ∂b/∂t + u·∇b + N² w = κ∇²b

* **F** — white-in-time divergence-free shell forcing in the integer band
  4 ≤ k² ≤ 18; the randomness is splitmix64 over pure integer arithmetic
  (no transcendentals), so **Python and Julia draw the very same numbers
  bit-for-bit** — `verify-physics` shows the cross-engine E_mean match with
  rel = 0.0.
* **μ(k)** — Ekman bottom drag (|k| ≤ ke), inside the exact integrating
  factor. **N² = 0** is the strictly passive tracer; linear terms
  (νk²+μ, κk²) are integrated exactly; rk3/rk4 run in integrating-factor
  form.
* **β-plane** — `--beta 0.15` turns the f-plane into f(y) = f₀ + β·y with
  y = j·(2π/N): Rossby-wave dynamics in the same periodic box. The
  construction is one correctly-rounded product of exact values, so the
  trajectory is bit-identical across engines. The Coriolis force does no
  work (⟨u·(f(y) ẑ×u)⟩ = 0 pointwise), so every budget closes unchanged
  with β active. The brake alphas keep reading f₀, the planetary constant.

**The phase-gyre brake** (dipole, Taylor–Green, and `--mode const_bkm|pulsed_bkm`
on the forced family) is the signature device of the lab:

* the `B_θ` deflection kick with `θ_b = arcsin(1/(4π+2√3))`;
* the gate `clip((‖ω‖−0.52·c_bkm)/(0.48·c_bkm+1e-8), 0, 1)`;
* `α_defl = 0.18·(1+0.15·min(f*,4))`, `α_brake = 0.14·max(1, ‖ω‖∞/c_bkm)`;
* `ctrl / const_bkm / pulsed_bkm` modes; the pulsed window `[t_on, t_off]`
  with 0.15 ramps;
* the forced-family budgets close including the brake work:
  dE/dt = B − ε_ν + ε_f − ε_gyre. At 64³ the pulsed brake (gain 2, window
  1.2–2.8) strips ~60% of the energy from the forced stratified turbulence
  (E_mean 0.47 → 0.18).

**Exact budgets in every forced run** (exact closure = a measurable accuracy
read-out, not a slogan): dE/dt = B − ε_ν + ε_f; d⟨b²⟩/dt = −2N²B − 2χ;
d(E+⟨b²⟩/2N²)/dt = −ε_ν+ε_f−χ/N², with B = ⟨w·b⟩. At 32³ the residuals are
1e-3–2e-2 (`run_lab.py verify-physics`). At 64³, amp = 0.5–1.0, T = 3 the
E(k) slope over k ∈ [4, 16] reaches α ≈ 2.4–2.9 (developing inverse cascade;
clean 5/3 needs larger Re and time).

## 🧪 Verification

Everything below runs from the package root with **no network, no
credentials, no GPUs** — the references are frozen JSON files under `data/`.

| Battery | Cases | Reference |
|---|---|---|
| dipole ledger | 9 runs: Ro 0.25/0.60/1.50 × ctrl/const_bkm/pulsed_bkm, Re 800/1000/1400 | archive ledgers **and** the Node re-run of `dns_solver.js` (`data/js_reference/results/`) |
| Taylor–Green ledger | 4 runs: Re=500 × ctrl / bkm ×0.5 / bkm ×1.0 / enstrophy ×0.5 | archive + Node (see the chaos note below) |
| forced-physics atlas | 3 cases: ctrl / const_bkm / pulsed_bkm at 32³, rk2_if, T=2, N²=0.25, κ=0.08, amp=0.3 | `forecast_dataset.json → physics_regimes` |
| regime atlas | 32 regimes: 3 brake modes × 10 Rossby numbers (Ro 0.15 … 1.50) + 2 β-plane cases on the same 32³ protocol | `data/physics_regimes_atlas.json` |

`python3 run_lab.py verify` — **48 pinned cases, 0 failures**: Ω_peak,
‖ω‖∞_peak, I_BKM, kick counts, E_mean, ε_gyre, ε_for, var_b — deterministic
runs match **rel = 0.0** against the archive **and** Node;
`julia --project=jl jl/run_lab.jl verify` — 44 cases / 272 individual checks,
0 failures, every metric rel = 0.0.

Tolerances are honest, not decorative:

* deterministic runs (all dipoles + TG ctrl): rel ≤ 2e-5 against the archive,
  ≤ 5e-5–1e-4 against Node — in practice exact;
* kicked runs are chaotic: a 1e-14 float perturbation moves Ω_peak by ~0.2%
  and the kick count by ±2, and the archive's own JS-vs-archive comparison
  (`data/tg_lab_verification.json`) documents deviations up to 6.3e-2 with a
  ±1 kick tolerance. These runs therefore carry a ±2-kick / ~2% tolerance;
* `verify --fft rfft` is the fast path (deterministic cases still match the
  ledger after the archived rounding); `verify --N 64` re-runs the same
  physics at higher resolution as a convergence cross-check (tolerances
  widen, since the archive was computed at 32³);
* the regime atlas is a **cross-engine** reference: both engines read the
  same frozen file, so a Python-vs-Julia drift fails one of the batteries.

Regenerate the atlas reference after an intentional physics change:
`python3 run_lab.py verify --freeze-atlas data/physics_regimes_atlas.json`.

## 🧊 3-D renders & animations

The archived fields of the pinned bundles as `|ω|` isosurfaces — the shipped
data, not an illustration:

| the archived peak | the render | the animation |
|---|---|---|
| `dipole_ro0.6_pulsed_N64_rk4` — `64³`, Ro 0.6, pulsed BKM | ![the archived dipole peak](assets/render-dipole-3d.png) | ![the dipole peak rotating](assets/dipole-3d-rotation.gif) |
| `tg_re1000_bkm_g05_N32` — `32³`, Re 1000, BKM `g = 0.5` | ![the Taylor–Green peak](assets/render-tg-3d.png) | ![the Taylor–Green peak rotating](assets/tg-3d-rotation.gif) |
| `forced_brake_N64` — `64³`, forced stratified + pulsed brake | ![the forced peak](assets/render-forced-3d.png) | — |

Each surface is the `vorticity_magnitude` array of the bundle's
`vorticity_peak.vti`; each animation is the same isosurface through a full
turn. The full inventory: [assets/README.md](assets/README.md).

## 🚀 Quick start

```bash
pip install -r requirements.txt

# 128³ dipole, pulsed brake, self-contained 3D HTML + slices + figures
python3 run_lab.py run --family dipole --N 128 --Ro 0.6 --Re 1000 \
    --mode pulsed_bkm --out out/dip128 --html --slices --figures \
    --checkpoint-every 20 --progress

# 64³ Taylor–Green with kicks, forecast band from the archive inside the HTML
python3 run_lab.py run --family taylor_green --N 64 --Re 1600 \
    --mode bkm --gain 0.5 --out out/tg64 --html

# forced stratified run with the β-plane
python3 run_lab.py run --family forced_boussinesq --N 64 --Ro 0.6 --Re 1000 \
    --T 3 --scheme rk4 --fft rfft --nbsq 0.25 --kappa 0.08 --force-amp 0.5 \
    --beta 0.15 --out out/forced_beta64 --html

# 3×3 archived protocol sweep in parallel + archive refresh
python3 run_lab.py sweep --family dipole --N 64 --out out/sweep --update-dataset

# forecast without a run: surrogate + power laws
python3 run_lab.py forecast --family dipole --Ro 0.9 --mode const_bkm

# pinned verification (48 cases, strict full-FFT)
python3 run_lab.py verify
python3 run_lab.py verify --fft rfft   # fast path, chaotic tolerances

# convergence study: N→2N plus the rk2_if/rk3/rk4 dt-ladder with budget residual
python3 run_lab.py convergence --N 32 --N-hi 64 --T 2 --dt 0.05

# budget-closure verification of the forced family + cross-engine reference
python3 run_lab.py verify-physics --out data/physics_reference_py.json
```

Julia (`cd jl`):

```bash
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. run_lab.jl run --family dipole --N 128 --Ro 0.6 --Re 1000 \
      --mode pulsed_bkm --out out/dip128 --csv --summary --vti
julia --project=. run_lab.jl run --family forced_boussinesq --N 64 --Ro 0.6 \
      --Re 1000 --T 3 --scheme rk4 --nbsq 0.25 --kappa 0.08 --beta 0.15 \
      --out out/forced_beta64
julia --project=. run_lab.jl verify            # 44 cases / 272 checks
julia --project=. run_lab.jl verify-physics    # cross-engine check vs Python
julia --project=. run_lab.jl convergence --N 32 --T 1 --dt 0.05 --study dt
```

## CLI reference

| Command | Purpose |
|---|---|
| `run` | one DNS run of the chosen family; writes metrics, figures, `lab3d.html`, `.vti`, checkpoints |
| `verify` | the 48-case pinned battery (dipole + TG ledgers, atlas physics, regime atlas) |
| `verify --freeze-atlas PATH` | re-run the 32-regime atlas and freeze its targets as a new reference JSON |
| `verify-physics` | budget-closure battery of the forced family; `--out` writes the Python reference for the Julia cross-check |
| `convergence` | N → 2N resolution drift plus the rk2_if/rk3/rk4 dt-ladder, budget residual as the read-out |
| `sweep` | the archived 3×3 protocol grid across parallel processes |
| `forecast` | surrogate + power laws + Q–R guard from the archive, no run needed |

Key `run` flags — numerics: `--N --T --dt --scheme rk2_if\|rk3\|rk4 --fft
rfft\|full --dealias cube\|hou_li --dtype float64\|float32 --fast-rhs`;
physics: `--family --Ro --Re --mode --gain --beta --nbsq --kappa --mu0 --ke
--force-amp --force-seed --t-on --t-off --ic tg\|random`; output and
bookkeeping: `--out --html --slices --figures --video --save-field
--checkpoint-every --resume --progress --update-dataset --dataset`.

## ⚡ Performance & scaling

Same-machine measurements (2 cores, 4 GiB) — full tables and the accuracy
ladder in [BENCHMARKS.md](BENCHMARKS.md):

| engine | dipole 32³ T=4 | TG re500 T=10 |
|---|---:|---:|
| `dns_solver.js` (Node) | 12.7 s | 67–90 s |
| pygyre (`--fft rfft`) | **1.9 s** (×6.7 vs Node, digit-identical ledgers) | 10.5 s |
| GyreLab (Julia, FFTW) | ≈9 s rk2_if / 6 s rk4 | — |

* scaling on this machine: 64³ 16 s, 128³ ≈111 s (rfft, dipole ctrl, T=4);
  on an 8–16-core desktop `scipy.fft workers=-1` scales the transforms
  near-linearly;
* memory: the CLI prints the working-set estimate before every run —
  128³ float64 rfft ≈ 12 GiB, 256³ → use `--dtype float32` or the GPU
  backend (`backend='cupy'`, the code is `xp`-agnostic);
* accuracy: `rk3`/`rk4` cut the budget residual by 4–10× versus the
  archived `rk2_if` (1.5e-3 → 3.7e-4 at dt=0.025); **stability recipe** —
  at N ≥ 64³ use `--scheme rk4` or `--dt 0.0125` (the archived rk2_if at
  dt=0.025 violates the CFL bound and blows up);
* `--fast-rhs` adds a numba-parallel brake kernel (CPU, same math).

## 📈 Forecast layer

`pygyre/forecast.py` (and its Julia port in `GyreLab.jl`) turns the archive
into three honest predictions:

1. **Surrogate** — interpolation between the two bracketing archived runs of
   the same protocol family (Ro axis for the dipole, Re for Taylor–Green,
   read from the data); the band is the true archive spread; confidence 1.0
   at an archived point, ~0.5 mid-bracket, 0 outside the corridor;
2. **Power laws** `y = a·x^p` with applicability bounds;
3. **Q–R guard** — live Q, R invariants against the archived envelope
   (p99/extrema, the vortex-stretching share D = 27R²/4 + Q³ > 0).

Updating: `add_run()` appends the regime, refits the laws (log-log least
squares with r²) and saves the JSON. Archive conventions the fresh run cannot
reproduce byte-for-byte (trajectory cadence, `R_eps_mean`) are kept from the
archived entry with explicit markers — the forecast never silently mixes
conventions.

## Data

Everything under `data/` is frozen reference material — the ground truth the
verification batteries diff against (details in [data/README.md](data/README.md)):

| Path | Content |
|---|---|
| `forecast_dataset.json` | the lab atlas: pinned dipole/TG ledgers, the 3 forced-physics cases, bounds/scaling/backtests for the forecaster; `--update-dataset` appends |
| `physics_regimes_atlas.json` | the frozen 32-regime atlas (3 brake modes × 10 Ro + 2 β-plane cases) — the cross-engine verify target |
| `physics_reference_py.json` | the forced/stratified regime ladder produced by `verify-physics` (read by the Julia cross-check) |
| `tg_lab_verification.json` | the archived JS-vs-archive TG comparison — the source of the chaotic-tolerance numbers |
| `js_reference/` | the archived `dns_solver.js`, its Node driver and 14 result ledgers |

## 📦 Layout

```
├── run_lab.py            CLI entry: run / verify / verify-physics / convergence / sweep / forecast
├── requirements.txt      NumPy / SciPy / matplotlib / plotly + optional GPU extras (cupy, pyfftw)
├── BENCHMARKS.md         one-machine measurements: Node vs Python vs Julia, accuracy ladder
├── pygyre/               the Python engine — module map in pygyre/README.md
│   ├── spectral.py       N³ grid, backends (numpy/scipy/cupy), shared operators
│   ├── initfields.py     init_dipole (asymmetry 1.22), init_taylor_green
│   ├── physics.py        forcing, stratification, beta-plane, deterministic random ICs
│   ├── rhs.py            right-hand sides, BKM brake, B_θ kick
│   ├── runs.py           DipoleRun / TaylorGreenRun / ForcedBoussinesqRun, checkpoints
│   ├── diagnostics.py    Q–R, E(k) spectrum, ω̂–e₂ alignment
│   ├── verify.py         the 48-case battery + the regime-atlas freezer
│   ├── verify_physics.py budget-closure battery of the forced family
│   ├── convergence.py    resolution / dt studies
│   ├── forecast.py       surrogate / power laws / Q–R guard / self-update
│   ├── sweep.py          parallel sweeps + archive refresh
│   ├── figures.py        metric panels / spectrum / Q–R scatter
│   ├── render3d.py       self-contained lab3d.html (Plotly) + slice PNGs
│   ├── render_font.py    CJK/Cyrillic-safe matplotlib defaults
│   ├── vti.py            ParaView .vti writer (|ω|, ω_z)
│   ├── video.py          frame sequence + MP4 (ffmpeg when present)
│   └── cli.py            the command-line interface
├── assets/               the 3-D renders + the benchmark charts (see assets/README.md)
├── data/                 frozen references + the forecast archive (see data/README.md)
├── jl/                   the Julia engine GyreLab.jl — Project/Manifest, run_lab.jl CLI, src/
├── examples/             five pinned output bundles (see examples/README.md)
└── BENCHMARKS.md
```

## Known limitations

* **Kicks = chaos.** Digit-for-digit agreement is guaranteed only for the
  deterministic runs (all dipoles + TG ctrl). Kicked `B_θ` runs are sensitive
  to the last float bits — tolerance ±2 kicks and ~2% on the metrics, the
  same spread the JS engine itself shows against the archive.
* **`align_e2`.** The JS port passes *physical* fields into the alignment
  routine while computing gradients with the `computeQR` spectral trick. Here
  the alignment is computed correctly from the spectrum; it is not part of
  the strict ledger.
* **`R_eps_mean`** follows the archive's `build_forecast_dataset.py`
  convention; self-update keeps the archived value when replacing a regime
  (`kept_archived_r_eps`).
* The `b_gyre` protocol (phase deflection as drag) is ported but absent from
  the archived ledgers — it is compared only against itself.
