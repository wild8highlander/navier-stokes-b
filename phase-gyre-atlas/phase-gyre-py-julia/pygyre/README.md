<div align="center">

<img src="../../brand/modules/pygyre-avatar.svg" alt="pygyre" width="112"/>

</div>

# pygyre — the Python engine of the Phase Gyre Atlas 3D lab

A high-performance NumPy/SciPy port of the archived browser solver
`Cyclone_3D_lab/src/dns_solver.js`: the same physics, the same phase-gyre
BKM constants, but every former hard-limit becomes a parameter — grid N (any
power of two, 32³ → 256³+), dtype, checkpoint cadence, parallel sweeps, the
self-updating forecast archive and offline 3-D/VTI rendering. Verified
against the pinned JS ledgers digit-for-digit (13 cases, rel = 0.0) — see
the [package README](../README.md) and [BENCHMARKS.md](../BENCHMARKS.md).

## Module map

| Module | Role |
|---|---|
| `spectral.py` | Spectral grid, FFT backends and shared operators (projection, curl, dealiasing). Exports `GyreGrid`, `THETA_B`, `C_BKM`. |
| `initfields.py` | Initial conditions: `init_dipole`, `init_taylor_green` (deterministic, no transcendentals). |
| `physics.py` | The realistic-physics core: forcing, stratification, beta-plane, deterministic random ICs (`random_velocity_hat`), shared splitmix64 stream. |
| `rhs.py` | Right-hand sides shared by the steppers (imports `C_BKM`, `THETA_B` from `spectral`). |
| `runs.py` | Incremental steppers — exact ports of the JS `createRun` (dipole) and `createRunTG` (Taylor–Green) plus `ForcedBoussinesqRun`; `DipoleRun`, `TaylorGreenRun`, `make_run`. |
| `diagnostics.py` | Enstrophy / Ω / I_BKM / w_inf metric extraction used by every ledger. |
| `verify.py` | The 48-case parity battery: the JS + archive ledgers, the 3-case forced-physics atlas and the 32-regime regime atlas (`freeze_atlas` regenerates the atlas reference). |
| `verify_physics.py` | Verification of the realistic-physics family (budgets, cross-engine checks). |
| `convergence.py` | Resolution / time-step convergence studies. |
| `forecast.py` | `GyreForecaster` — the self-updating forecast archive (family interpolation, QR envelope, backtests). |
| `sweep.py` | Parameter sweeps in parallel processes + archive refresh. |
| `figures.py` | Matplotlib diagnostic figures (metrics panel, spectrum, Q–R scatter). |
| `render3d.py` | Self-contained interactive 3-D lab HTML (Plotly isosurface + slices) and the matplotlib fallback views. |
| `render_font.py` | CJK/Cyrillic-safe matplotlib defaults for the figures. |
| `vti.py` | Float32 ImageData `.vti` writer for ParaView. |
| `video.py` | Frame sequence + optional MP4 assembly (ffmpeg if present). |
| `cli.py` | The `pygyre` command-line interface (`run`, `verify`, `verify-physics`, `convergence`, `sweep`, `forecast`, `--beta`, `--freeze-atlas`, …). |

Public surface: `from pygyre import GyreGrid, DipoleRun, TaylorGreenRun,
make_run, GyreForecaster, init_dipole, init_taylor_green, THETA_B, C_BKM`.
