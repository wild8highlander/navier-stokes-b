# BENCHMARKS — one machine, three engines

All numbers measured on the **same sandbox machine** (2 cores, 4 GiB RAM,
Linux x64). The reference case is the pinned dipole
`Ro = 0.60, Re = 1000, ctrl, T = 4.0, dt = 0.025` (160 steps), and the pinned
Taylor–Green `Re = 500, ctrl, T = 10` (400 RK4 steps) at 32³.
"v1.0" = the first packaged release (full complex FFTN); "v1.1" = this
release (rFFT path, preallocated operators, optional numba RHS).

## 32³ — parity baseline

| engine | dipole 32³ T=4 | TG re500 T=10 | notes |
|---|---:|---:|---|
| `dns_solver.js` (Node, the archived engine) | **12.7 s** | **67–90 s** | the lab runs this in a browser Web Worker (slower still) |
| pygyre v1.0 (full FFTN) | 3.4 s | 10.5 s | strict bit-parity path |
| **pygyre v1.1 (`--fft rfft`)** | **1.9 s** | — | **×1.8 vs full, ×6.7 vs Node**, digit-identical ledgers |
| **GyreLab** (Julia, FFTW) | **≈9 s** (rk2_if) / **6 s** (rk4) | — | full path; rfft available via `fft=:rfft` |

## Scaling with N (pygyre v1.1 rfft, dipole ctrl, this sandbox)

| N | wall (T=4) | ms/step | v1.0 wall | speed-up | working set |
|---:|---:|---:|---:|---:|---:|
| 32³ | 1.9 s | 12 | 2.2–3.4 s | ×1.2–1.8 | ~6 MiB |
| 64³ | **16.0 s** | 100 | 31.6–33.6 s | **×2.0** | ~1.5 GiB |
| 128³ | **≈111 s** (extrapolated from 8 steps) | 690 | ≈530 s | **×4.8** | ~12 GiB |

The ×4.8 at 128³ is rFFT (half the transform work) **plus** the halved
spectral footprint improving cache/DRAM behaviour. On an 8–16-core desktop
`scipy.fft workers=-1` scales the transforms near-linearly; expected total
≈3–5× over this sandbox. `--dtype float32` halves memory and roughly doubles
pointwise throughput; `backend='cupy'` moves everything to an NVIDIA GPU
(the code is `xp`-agnostic, no separate GPU fork). `--fast-rhs` adds a
numba-parallel brake kernel for the pointwise RHS.

## Accuracy (the budget residual dE/dt = −⟨u·F⟩ − 2νΩ, 32³, dt=0.025)

| scheme | Ω_peak | budget residual (max) | order |
|---|---:|---:|---|
| `rk2_if` (archived) | 7.92617 | 1.51e-3 | O(dt²) |
| `rk3` (SSP) | 7.61243 | 5.7e-4 | O(dt³) |
| `rk4` | 7.65370 | 3.7e-4 | O(dt⁴) |
| `rk2_if`, dt=0.0125 | ≈ converging to the rk4 value | 6.7e-4 (64³) | halving dt helps |

The archived rk2_if at dt=0.025 **over-estimates Ω_peak by ≈3.4%** relative to
the time-converged (rk4) solution — visible for the first time because the
budget residual makes the discretisation error measurable. Both rk3 and rk4
agree with each other to ≈0.5%.

**Stability recipe:** the archived rk2_if @ dt=0.025 violates the CFL bound
(dt·‖u‖∞·k_max ≫ 1) as soon as N ≥ 64³ and the field blows up (Ω → ∞).
Use `--scheme rk4` (verified at 64³, T=4: Ω_peak = 10.137, budget 4.4e-4)
or `--dt 0.0125` (verified: stable, budget 6.7e-4).

## Memory planning

A run keeps ~8 field-sized spectra: at 128³ float64 **full** ≈ 25 GiB,
**rfft** ≈ 12 GiB, float32 rfft ≈ 6 GiB; 256³ float64 rfft ≈ 100 GiB →
use float32 or the GPU backend. `GyreGrid`/CLI print the estimate before
every run (`estimate_memory`).

## What actually changed for "strong hardware"

1. **Resolution is a parameter** — 64³/128³/256³ are the same code path with
   checkpoint/resume, and the stable scheme for large N (`rk4`) is one flag.
2. **Throughput** — ×1.8–4.8 from rFFT (v1.1) on top of the ×5.8 vs the JS
   engine (v1.0) at the parity point; GPU backend for another order.
3. **Sweeps in parallel** — the archived 3×3 protocol grid across processes.
4. **The archive learns** — every high-resolution run appends to
   `forecast_dataset.json` with refit power laws.
5. **Measurable accuracy** — budget residual + `convergence` subcommand turn
   "looks right" into numbers (scheme order, N→2N drift).

## Realistic physics (v1.2) — forced/stratified family

The new `forced_boussinesq` family (rotating + shell-forced + Boussinesq
scalar, Ekman drag) closes its exact budgets on the sampled cadence at 32³:

| case | budget | residual (rms) |
|---|---|---:|
| forced, rk2_if | dE/dt = B − ε_ν + ε_f | **1.0e-3** |
| forced + Ekman, rk4 | dE/dt | **5.0e-3** |
| forced + passive scalar, rk4 | d(E+⟨b²⟩/2N²)/dt | **8.0e-3** |
| forced + stratified (N²=0.25), rk4 | d(E+⟨b²⟩/2N²)/dt | **1.6e-2** |

ε_ν and χ are measured as the *scheme dissipation* of the exact linear
operator, (Σ|û|² − Σ|Eû|²)/(2dt) — the number the integrator actually
applies, which is what makes the budgets close at any λ·dt.

The family is also wired to the phase-gyre brake and pinned in the atlas
(`physics_regimes`, 32³ rk2_if, T=2, N²=0.25, κ=0.08, amp=0.3):

| case | E_mean | I_BKM | ε_gyre | atlas rel (py & jl) |
|---|---:|---:|---:|---:|
| ph_forced_ctrl | 0.43295 | 13.41912 | 0 | 0.0 |
| ph_forced_const_bkm | 0.35490 | 11.45826 | 0.107453 | 0.0 |
| ph_forced_pulsed_bkm | 0.35731 | 11.60414 | 0.104887 | 0.0 |

Cross-engine: the splitmix64 forcing (pure integer arithmetic, IEEE-exact
sqrt) makes Python and Julia draw identical random fields — the pinned
forced case reproduces E_mean = 0.12550 in both engines, rel = 0.0, and
all three atlas physics cases (brake included) match digit-for-digit in
both engines.
64³ stratified run (amp = 1.0, T = 3): E(k) slope over k ∈ [4, 16] is
α ≈ 2.85 (developing inverse cascade; clean 5/3 needs larger Re/time).

## Reproducing

```bash
# JS reference (Node):
node data/js_reference/run_reference.js /tmp/ref.json \
     '{"family":"dipole","Ro":0.6,"Re":1000,"mode":"ctrl","T":4,"dt":0.025}'
# Python:
python3 run_lab.py run --family dipole --N 32 --Ro 0.6 --Re 1000 --mode ctrl --out /tmp/py32
python3 run_lab.py convergence --N 32 --N-hi 64 --T 2 --dt 0.05
# Julia:
cd jl && julia --project=. run_lab.jl run --family dipole --N 32 --Ro 0.6 --Re 1000 --mode ctrl --out /tmp/jl32
julia --project=. run_lab.jl convergence --N 32 --T 1 --dt 0.05 --study dt
```
