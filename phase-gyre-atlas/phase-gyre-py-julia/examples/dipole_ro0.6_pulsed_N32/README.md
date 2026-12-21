<div align="center">

<img src="../../../brand/modules/examples-avatar.svg" alt="examples" width="112"/>

</div>

# dipole_ro0.6_pulsed_N32 — the reference pulsed-BKM dipole at 32³

The archived 32³ configuration of the dipole family: Ro = 0.6, Re = 1000,
f* = 1.6667, pulsed BKM brake with the deflection window t_on = 0.75 →
t_off = 2.15 (gain coefficient 1.0). This is the case the interactive lab
opens by default, and the parity anchor the JS, Python and Julia engines
must reproduce digit-for-digit.

## Pinned read-outs

| Quantity | Value |
|---|---|
| E0 → E_final | 0.5 → 0.26886 |
| Omega peak | 2.69572 |
| Grid / scheme | 32³, RK2-Heun + exact viscous integrating factor |

## Artifacts

| File | Content |
|---|---|
| [summary.json](summary.json) | Scalar ledger (family, Ro/Re/f*, brake mode, E_final, Omega_peak, t_peak, wmax_peak, I_BKM). |
| [metrics.npz](metrics.npz) / [metrics.png](metrics.png) | Metric time series (npz + plot). |
| [slices_peak.png](slices_peak.png) | Vorticity slices at the enstrophy peak. |
| [spectrum.png](spectrum.png) | Final energy spectrum with the fitted slope. |
| [lab3d.html](lab3d.html) | Self-contained Plotly 3-D viewer (isosurface + slices + forecast band), opens offline. |
| [vorticity_peak.vti](vorticity_peak.vti) | 3-D vorticity volume at the peak (Float32 ImageData) for ParaView. |
| [u_hat_peak.npy](u_hat_peak.npy) | Spectral velocity state at the peak — a resumable checkpoint. |
