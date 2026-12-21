<div align="center">

<img src="../../../brand/modules/gyrelab-avatar.svg" alt="gyrelab" width="112"/>

</div>

# jl/src — GyreLab.jl module source

`GyreLab.jl` is the entire Julia engine: a single self-contained module
(stdlib + FFTW.jl only) ported line-for-line from the archived browser
solver `Cyclone_3D_lab/src/dns_solver.js` — the same physics as `pygyre`,
the same pinned ledgers as parity targets.

What the module implements:

* 3-D pseudo-spectral incompressible rotating Navier–Stokes on an f-plane;
  sharp 2/3 per-axis cube dealiasing; RK2-Heun with the exact viscous
  integrating factor (dipole) and classical RK4 (Taylor–Green, forced
  Boussinesq);
* the adaptive phase-gyre BKM brake (`ctrl` / `const_bkm` / `pulsed_bkm`)
  and the B_θ deflection kick with θ_b = arcsin(1/(4π+2√3));
* the archived `Math.round` bookkeeping (`jsround`) so ledgers match the JS
  engine digit-for-digit (9/9 dipole runs, 27/27 checks at rel = 0.0);
* grid N as a parameter (any power of two), FFTW MEASURE plans + threads,
  checkpoints, sweeps and the pinned regime-atlas gate of `verify()`.

Driver entry points live one level up: [run_lab.jl](../run_lab.jl) with the
`run` / `verify` / `sweep` / `convergence` / `forecast` / `verify-physics`
subcommands (see [the Julia engine README](../README.md)); the environment
is pinned by `../Project.toml` + `../Manifest.toml`.
