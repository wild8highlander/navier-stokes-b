<div align="center">

<img src="../../../brand/modules/data-avatar.svg" alt="data" width="112"/>

</div>

# data/js_reference — the archived JavaScript engine (parity target)

Verbatim copy of the browser solver that the two native engines are verified
against. The JS engine is pinned to a 32³ grid and runs one step per frame in
a Web Worker, so it defines the *exact* archived arithmetic (Math.round
bookkeeping included) that `pygyre` and `GyreLab.jl` must reproduce
digit-for-digit (rel = 0.0 on all 13 pinned cases).

| File | Role |
|---|---|
| [dns_solver.js](dns_solver.js) | The 32³ pseudo-spectral solver shared by the interactive 3-D laboratory (`Cyclone_3D_lab/lab_3d`): f-plane rotation, 2/3 cube dealiasing, RK2-Heun with the exact viscous integrating factor, the BKM brake modes and the B_θ deflection kick. Byte-for-byte port of `simulate_dns.py`. |
| [run_reference.js](run_reference.js) | Node driver for the archived solver: replays the pinned cases headlessly and writes the reference ledgers below. |

## results/

14 frozen JS ledger files (`dipole_ro*_*.json`, the Taylor–Green cases and
the forced-regime runs). Each ledger stores the scalar read-outs and the
per-step metric series of one archived case; the verification suites in
`pygyre` and `GyreLab.jl` diff their own trajectories against these series
and require equality to machine precision.
