<div align="center">

<img src="../../brand/modules/gyrelab-avatar.svg" alt="gyrelab" width="112"/>

</div>

# GyreLab.jl — the Julia engine

Faithful Julia port of `Cyclone_3D_lab/src/dns_solver.js` (dipole +
Taylor–Green families, the phase-gyre BKM brake, the B_θ kick), verified
against the same pinned references as pygyre: **44 pinned cases / 272 checks,
0 failures** — 9 dipole runs digit-for-digit (27 checks at rel = 0.0) against
`data/forecast_dataset.json`, plus the forced-physics atlas (3 cases) and the
regime atlas (32 regimes: 3 brake modes × 10 Rossby numbers + 2 β-plane
cases, all rel = 0.0).

## Install & run

```bash
julia --project=. -e 'using Pkg; Pkg.instantiate()'   # FFTW + JSON
julia --project=. run_lab.jl run --family dipole --N 128 --Ro 0.6 --Re 1000 \
      --mode pulsed_bkm --out out/dip128 --csv --summary --vti
julia --project=. run_lab.jl run --family dipole --N 64 --Ro 0.6 --Re 1000 \
      --mode ctrl --scheme rk4 --fft rfft --out out/dip64_rk4   # large-N recipe
julia --project=. run_lab.jl run --family taylor_green --N 64 --Re 1600 \
      --mode bkm --gain 0.5 --out out/tg64 --csv --summary
julia --project=. run_lab.jl verify          # 44 pinned cases / 272 checks
julia --project=. run_lab.jl sweep --family dipole --out out/sweep
julia --project=. run_lab.jl convergence --N 32 --T 1 --dt 0.05 --study dt
julia --project=. run_lab.jl forecast --family dipole --Ro 0.9 --mode const_bkm \
      --dataset ../data/forecast_dataset.json
```

```bash
julia --project=. run_lab.jl run --family forced_boussinesq --N 64 --Ro 0.6 --Re 1000 \
      --T 3 --scheme rk4 --fft rfft --nbsq 0.25 --kappa 0.08 --beta 0.15 --out out/forced64
julia --project=. run_lab.jl verify-physics   # budgets + cross-engine check vs Python
```

Flags: `--fft rfft|full` (real half-spectrum transforms vs the archived
complex path), `--scheme rk2_if|rk3|rk4`, `--dealias cube|hou_li`, and
`--beta` for the β-plane on the forced family.
On N ≥ 64³ use `--scheme rk4` or `--dt 0.0125` (the archived rk2_if @
dt=0.025 violates CFL there and blows up).

Output per run: `metrics.csv` (the archived cadence), `summary.json`
(the archived summary fields + timeseries + E(k) spectrum) and
`vorticity_peak.vti` (ParaView, |ω| + ω_z at the Ω-peak state).

## Library use

```julia
using GyreLab

g = GyreGrid(128)                                  # any power of two
run = DipoleRun(g; Ro=0.6, Re=1000, mode="pulsed_bkm")
run_all!(run)
s = finish_summary(run)                            # archived summary dict
GyreLab.metrics_csv(s, "metrics.csv")
GyreLab.write_vti("vorticity.vti", Dict("omega" => sqrt.(sum(GyreLab.vorticity_physical(g, run.peak_u_hat).^2, dims=1)[1])))

fc = GyreForecaster("../data/forecast_dataset.json")
GyreLab.surrogate(fc; family="dipole", mode="ctrl", Ro=0.9)
GyreLab.qr_guard(fc; family="dipole", Q=1.2e3, R=-3.4e4, mode="ctrl")
GyreLab.add_run!(fc, s)                            # the archive learns
```

## Notes

- FFT plans are `MEASURE`, batched over the 3 components
  (`plan_fft!(A, 2:4)`); `FFTW.set_num_threads` is enabled by default — set
  `JULIA_NUM_THREADS` on strong hardware.
- The archived `Math.round` bookkeeping is reproduced (`jsround`), so ledger
  values match the archive exactly.
- Kicked Taylor–Green runs are chaotic (see the root README): expect ±2 kicks
  and ~2% metric deviations between BLAS/FFTW builds — same as between the
  JS engine and the archive.
- Reference states are checkpointable via `checkpoint!` (raw field + JSON
  manifest).
