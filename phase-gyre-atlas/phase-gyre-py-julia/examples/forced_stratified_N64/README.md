<div align="center">

<img src="../../../brand/modules/examples-avatar.svg" alt="examples" width="112"/>

</div>

# forced_stratified_N64 — forced Boussinesq with stable stratification

The brake-free twin of [forced_brake_N64](../forced_brake_N64/README.md):
identical forcing and stratification (64³, RK4, rfft, cube dealiasing,
Ro = 0.6, Re = 1000, f* = 1.6667, `force_amp` 0.5, seed 20260101, 157
forcing modes, N² = 0.25, κ = 0.08) but no BKM brake window. With nothing
bleeding the gyre energy, the flow settles into a warmer, wave-dominated
state — E_final 0.46254 vs 0.17376 under the brake — which makes the pair a
clean A/B demo of what the brake removes in a continuously driven regime.

## Pinned read-outs

| Quantity | Value |
|---|---|
| E_final | 0.46254 |
| Stratification | N² = 0.25, κ = 0.08, μ₀ = 0 |
| Forcing | amp 0.5, seed 20260101, 157 modes |
| Energy-budget closure | `budget_*_rms` fields in [summary.json](summary.json) |

## Artifacts

| File | Content |
|---|---|
| [summary.json](summary.json) | Full scalar ledger: forcing, stratification, budget residuals, spectrum slope, wall seconds. |
| [metrics.npz](metrics.npz) / [metrics.png](metrics.png) | Metric time series (npz + plot). |
| [spectrum.png](spectrum.png) | Final energy spectrum with the fitted slope. |
| [lab3d.html](lab3d.html) | Self-contained Plotly 3-D viewer, opens offline. |
| [vorticity_peak.vti](vorticity_peak.vti) | 3-D vorticity volume for ParaView. |
