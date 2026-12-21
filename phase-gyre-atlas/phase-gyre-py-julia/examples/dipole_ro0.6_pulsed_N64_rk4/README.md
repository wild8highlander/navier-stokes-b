<div align="center">

<img src="../../../brand/modules/examples-avatar.svg" alt="examples" width="112"/>

</div>

# dipole_ro0.6_pulsed_N64_rk4 — the 64³ RK4 half-spectrum dipole

The same pulsed-BKM dipole physics as the 32³ anchor (Ro = 0.6, Re = 1000,
f* = 1.6667, brake window t_on = 0.75 → t_off = 2.15, gain 1.0) rerun on the
upgraded engine path: grid 64³, classical RK4 time stepping, real-to-complex
`rfft` layout and sharp 2/3 cube dealiasing. Doubling the resolution shifts
the peak enstrophy upward (wmax 18.58 → 23.32) while the brake keeps the
energy budget honest — that gap is the point of the showcase.

## Pinned read-outs

| Quantity | Value |
|---|---|
| E0 → E_final | 0.5 → 0.24764 |
| Omega peak | 2.78648 (t_peak = 4.0) |
| I_BKM | 62.36356 |
| Grid / scheme | 64³, RK4, rfft, cube dealiasing |

## Artifacts

| File | Content |
|---|---|
| [summary.json](summary.json) | Scalar ledger (scheme / fft / dealias tags, Ro/Re/f*, brake window, E_final, Omega_peak). |
| [metrics.npz](metrics.npz) / [metrics.png](metrics.png) | Metric time series (npz + plot). |
| [slices_peak.png](slices_peak.png) | Vorticity slices at the enstrophy peak. |
| [spectrum.png](spectrum.png) | Final energy spectrum with the fitted slope. |
| [lab3d.html](lab3d.html) | Self-contained Plotly 3-D viewer, opens offline. |
| [vorticity_peak.vti](vorticity_peak.vti) | 3-D vorticity volume at the peak for ParaView. |
