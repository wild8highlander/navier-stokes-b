<div align="center">

<img src="../../brand/modules/examples-avatar.svg" alt="examples" width="112"/>

</div>

# examples — pinned output bundles of the phase-gyre-py-julia lab

One directory per archived showcase run: the exact artifacts the engine
writes at the end of a run (`summary.json`, metric plots, a self-contained
3-D viewer, a ParaView volume and — where applicable — the peak spectral
state). Regenerating any bundle with the same CLI flags reproduces these
files bit-for-bit (deterministic seeds, no transcendentals in the ICs).

| Run | Engine / family | What it shows |
|---|---|---|
| [dipole_ro0.6_pulsed_N32](dipole_ro0.6_pulsed_N32/README.md) | pygyre, dipole, pulsed BKM | The reference dipole case at the archived 32³ grid. |
| [dipole_ro0.6_pulsed_N64_rk4](dipole_ro0.6_pulsed_N64_rk4/README.md) | pygyre, dipole, RK4 + rfft | The same physics at 64³ with the RK4 scheme ladder and half-spectrum FFT. |
| [forced_brake_N64](forced_brake_N64/README.md) | pygyre, forced Boussinesq + brake | Continuously forced run with the pulsed BKM brake window. |
| [forced_stratified_N64](forced_stratified_N64/README.md) | pygyre, forced stratified | Forcing + stable stratification (N² > 0): waves and anisotropic spectra. |
| [tg_re1000_bkm_g05_N32](tg_re1000_bkm_g05_N32/README.md) | pygyre, Taylor–Green + BKM | The classic Re = 1000 Taylor–Green decay under the g = 0.5 BKM brake. |

## Shared artifact vocabulary

Every bundle speaks the same dialect:

* `summary.json` — the scalar read-outs (final energy, Ω peak, I_BKM, …);
* `metrics.npz` / `metrics.png` — the metric time series (npz + plot);
* `spectrum.png` — the final energy spectrum with the fitted slope;
* `slices_peak.png` — vorticity slices at the enstrophy peak (dipole runs);
* `lab3d.html` — the self-contained Plotly 3-D viewer (opens offline);
* `vorticity_peak.vti` — the 3-D vorticity volume at the peak, for ParaView;
* `u_hat_peak.npy` — the spectral velocity state at the peak (checkpoint).
