<div align="center">

# ⚙️ phase-gyre-py-julia — Python & Julia engines of the Phase Gyre Atlas lab

### **Exact ports of `dns_solver.js` to NumPy/SciPy and FFTW.jl: grid N³ — any power of two (not 32³), checkpoints, parallel sweeps, a self-updating forecast archive, a self-contained 3D HTML (Plotly) and VTI for ParaView**

**Verification: 13 pinned cases, 0 failures — scalars and metric series match the reference digit-for-digit (rel = 0.0)**

[![parity](https://img.shields.io/badge/verification-13_cases_·_0_failures-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-verification)
[![speed](https://img.shields.io/badge/speed-5.8×_JS_at_32³-38BDF8?style=for-the-badge&labelColor=0B0F1A)](BENCHMARKS.md)
[![grid](https://img.shields.io/badge/grid-32³_→_256³+-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#what-was-fixed)
[![RU](https://img.shields.io/badge/Русская-версия-3776AB?style=for-the-badge&labelColor=0B0F1A)](README_RU.md)

</div>

---

## Why this package

The browser engine (`Cyclone_3D_lab/src/dns_solver.js`) is pinned to a `32³`
grid: a naive line-by-line FFT, a Web Worker and a one-step-per-frame loop
cannot give more resolution or throughput on strong hardware. This package is
the same solver (same physics, same phase-gyre BKM constants) on
**Python (NumPy/SciPy)** and **Julia (FFTW.jl)**, where everything that blocked
scaling became a parameter:

| Before (JS engine) | After (pygyre / GyreLab) |
|---|---|
| `N = 32` hard-coded | `--N` any power of two: 64³, 128³, 256³… |
| naive per-line FFT | `scipy.fft` (workers = all cores) / `FFTW` MEASURE plans + threads |
| JS `float64` only | `--dtype float32` (≈2× speed, half memory) |
| interactive realtime, step = frame | `run_all()` render-free + `--checkpoint-every` / `checkpoint!` |
| one browser process | parallel 3×3 protocol sweeps (`ProcessPoolExecutor`) |
| fixed forecast archive | `--update-dataset`: a fresh run appends to `forecast_dataset.json`, power laws are refit |
| WebGL raymarcher in-browser | self-contained `lab3d.html` (Plotly isosurface + slices + forecast band) and `.vti` for ParaView |

The physics is untouched: f-plane, sharp 2/3 cube dealiasing, RK2-Heun with
the exact viscous integrating factor (dipole) and classical RK4
(Taylor–Green), the BKM brake `ctrl / const_bkm / pulsed_bkm`, the `B_θ`
deflection kick with `θ_b = arcsin(1/(4π+2√3))`, the gate
`clip((‖ω‖−0.52·c_bkm)/(0.48·c_bkm+1e-8), 0, 1)`, `α_defl`, `α_brake` — all
carried over from `dns_solver.js` verbatim, including the archived
`Math.round` bookkeeping of the metric series.

## 🧪 Verification

The reference `dns_solver.js` was executed under Node on this very machine
(`data/js_reference/`); the archive ledger comes from `forecast_dataset.json`.
`python3 run_lab.py verify` (or `julia --project=jl jl/run_lab.jl verify`):

- **9 dipole runs** (Ro 0.25/0.60/1.50 × ctrl/const_bkm/pulsed_bkm, Re 800/1000/1400): Ω_peak, ‖ω‖∞_peak, I_BKM — **rel = 0.0** against the archive **and** Node;
- **Taylor–Green Re=500, ctrl**: digit-for-digit;
- **Taylor–Green with kicks** (bkm ×0.5/×1.0, enstrophy ×0.5): agreement within chaotic sensitivity — a 1e-14 perturbation moves Ω_peak by ~0.2% and the kick count by ±2 (the archive's own JS-vs-archive comparison in `tg_lab_verification.json` documents deviations up to 6.3e-2 and a ±1 kick tolerance). Kick counts: 22/22, 23±2/23, 28/28;
- total: **0 failures over 13 cases** in both ports (verified separately; Julia — 27/27 checks at rel = 0.0).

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

# 3×3 archived protocol sweep in parallel + archive refresh
python3 run_lab.py sweep --family dipole --N 64 --out out/sweep --update-dataset

# forecast without a run: surrogate + power laws
python3 run_lab.py forecast --family dipole --Ro 0.9 --mode const_bkm

# pinned-ledger verification (strict, full-FFT)
python3 run_lab.py verify
python3 run_lab.py verify --fft rfft   # fast path, chaotic tolerances
# convergence study: N→2N plus the rk2_if/rk3/rk4 dt-ladder with budget residual
python3 run_lab.py convergence --N 32 --N-hi 64 --T 2 --dt 0.05
```

Julia:

```bash
cd jl
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. run_lab.jl run --family dipole --N 128 --Ro 0.6 --Re 1000 \
      --mode pulsed_bkm --out out/dip128 --csv --summary --vti
julia --project=. run_lab.jl verify
julia --project=. run_lab.jl convergence --N 32 --T 1 --dt 0.05 --study dt
```

## ⚡ Speed & accuracy (v1.1)

- **`--fft rfft` (the `run` default)** — real-to-complex transforms: ~×2
  speed, half the spectral memory; deterministic runs still match the archive
  digit-for-digit (the kz=0 and Nyquist planes of E(k) are weighted exactly).
  `--fft full` keeps the archived strict path.
- **`--scheme rk2_if|rk3|rk4`** — time-integration order. The archived
  `rk2_if` stays the default (bit-exact ledgers); `rk3`/`rk4` cut the energy
  budget residual dE/dt = −⟨u·F⟩ − 2νΩ by 4–10× (1.5e-3 → 3.7e-4 at dt=0.025;
  see `run_lab.py convergence`).
- **Recipe for N ≥ 64³**: the archived rk2_if @ dt=0.025 violates the CFL
  bound (dt·‖u‖∞·k_max ≫ 1) and blows up at 64³ and above — use
  `--scheme rk4` (verified: 64³, T=4, budget 4.4e-4) or `--dt 0.0125`.
- **`--dealias hou_li`** — the exponential Hou–Li filter
  σ(k)=exp(−36(|k|/k_N)³⁶) instead of the cube mask: isotropic cutoff
  (default stays the archived `cube`).
- **`--fast-rhs`** — a numba-parallel brake kernel (CPU, same math).
- **Memory**: the CLI prints the working-set estimate before every run;
  128³ float64 rfft ≈ 12 GiB, 256³ → use `--dtype float32` or the GPU backend.

## 🌊 Realistic physics (v1.2): the forced_boussinesq family

A new family — rotating, forced, stratified turbulence (the standard
geophysical DNS, no phase-gyre brake):

    ∂u/∂t + (u·∇)u + f ẑ×u = −∇p + b ẑ + F + ν∇²u − μ(k) u
    ∂b/∂t + u·∇b + N² w = κ∇²b

* **F** — white-in-time divergence-free shell forcing in the integer band
  4 ≤ k² ≤ 18; the randomness is splitmix64 over pure integer arithmetic
  (no transcendentals), so **Python and Julia draw the very same numbers
  bit-for-bit**: `verify-physics` shows the cross-engine E_mean match with
  rel = 0.0.
* **μ(k)** — Ekman bottom drag (|k| ≤ ke), inside the exact integrating
  factor.
* **Boussinesq**: +b ẑ in the momentum, −N² w in the scalar; N² = 0 is the
  strictly passive tracer. Linear terms (νk²+μ, κk²) are integrated exactly;
  rk3/rk4 run in integrating-factor form.
* **Budgets in every run** (exact closure = accuracy read-out):
  dE/dt = B − ε_ν + ε_f;  d⟨b²⟩/dt = −2N²B − 2χ;  d(E+⟨b²⟩/2N²)/dt = −ε_ν+ε_f−χ/N²,
  with B = ⟨w·b⟩. At 32³ the residuals are 1e-3–2e-2 (`run_lab.py verify-physics`).
* 64³, amp = 0.5–1.0, T = 3: the E(k) slope over k ∈ [4, 16] reaches
  α ≈ 2.4–2.9 (developing inverse cascade; clean 5/3 needs larger Re and time).

```bash
python3 run_lab.py run --family forced_boussinesq --N 64 --Ro 0.6 --Re 1000 \
    --T 3 --scheme rk4 --fft rfft --nbsq 0.25 --kappa 0.08 --force-amp 0.5 \
    --out out/forced64 --html
python3 run_lab.py verify-physics --out data/physics_reference_py.json
julia --project=. run_lab.jl verify-physics   # cross-engine check vs Python
```

### Phase-gyre brake on the forced family + the lab atlas

The family is wired to the signature device: `--mode const_bkm|pulsed_bkm`
(the same |ω| gate against C_BKM, α_brake/α_defl, the [t_on, t_off] pulse
window with 0.15 ramps — formulas bit-identical to the dipole). The budgets
close including the brake work: dE/dt = B − ε_ν + ε_f − ε_gyre. At 64³ the
pulsed brake (gain 2, window 1.2–2.8) strips ~60% of the energy from the
forced stratified turbulence (E_mean 0.47 → 0.18).

A new `physics_regimes` section in the **lab atlas**
(`data/forecast_dataset.json`): three 32³ cases (ctrl / const_bkm /
pulsed_bkm, rk2_if, T=2) with frozen targets. Both engines pass them via
`run_lab.py verify` / `run_lab.jl verify` at rel = 0.0 — Julia reproduces
the frozen targets digit-for-digit, including the brake work ε_gyre.

## 📈 Forecast layer (as in the lab, but it learns)

`pygyre/forecast.py` — a port of `forecast.js` with three honest predictions:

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

## 📦 Layout

```
├── run_lab.py            CLI: run / verify / sweep / forecast
├── pygyre/
│   ├── spectral.py       N³ grid, backends (numpy/scipy/cupy), operators
│   ├── initfields.py     init_dipole (asymmetry 1.22), init_taylor_green
│   ├── rhs.py            RHS, BKM brake, B_θ kick, RK4
│   ├── runs.py           DipoleRun / TaylorGreenRun, checkpoints
│   ├── diagnostics.py    Q–R, E(k) spectrum, ω̂–e₂ alignment
│   ├── forecast.py       surrogate / laws / Q–R guard / self-update
│   ├── render3d.py       self-contained lab3d.html (Plotly) + slice PNGs
│   ├── vti.py            ParaView .vti (|ω|, ω_z)
│   ├── figures.py        metric panels / spectrum / Q–R scatter
│   ├── video.py          frames + MP4 (ffmpeg when present)
│   ├── sweep.py          parallel sweeps + archive refresh
│   └── verify.py         ledger verification (13 cases)
├── data/                 forecast_dataset.json, Node references
├── jl/                   GyreLab Julia package (FFTW), run_lab.jl CLI
├── examples/             demo outputs: lab3d.html, PNGs, VTI, summary.json
└── BENCHMARKS.md         same-machine measurements: Node vs Python vs Julia
```

## Honest notes

- **Kicks = chaos.** Digit-for-digit agreement is guaranteed only for the
  deterministic runs (all dipoles + TG ctrl). Kicked B_θ runs are sensitive to
  the last float bits — tolerance ±2 kicks and ~2% on the metrics (justified
  by the 1e-14 perturbation experiment, see `pygyre/verify.py`).
- **`align_e2`.** The JS port passes *physical* fields into the alignment
  routine while computing gradients with the `computeQR` spectral trick (a
  porting quirk). Here the alignment is computed correctly from the spectrum;
  it is not part of the strict ledger.
- **The archive's `R_eps_mean`** follows the original `build_forecast_dataset.py`
  convention; self-update keeps the archived value when replacing a regime
  (`kept_archived_r_eps`).
- The `b_gyre` protocol (phase deflection as drag) is ported but absent from
  the archived ledgers — it is compared only against itself.
