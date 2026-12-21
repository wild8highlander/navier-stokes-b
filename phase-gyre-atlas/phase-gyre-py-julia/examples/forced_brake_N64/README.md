<div align="center">

<img src="../../../brand/modules/examples-avatar.svg" alt="examples" width="112"/>

</div>

# forced_brake_N64 — continuously forced Boussinesq flow under the pulsed brake

A forced Boussinesq showcase at 64³ (RK4, rfft, sharp 2/3 cube dealiasing):
Ro = 0.6, Re = 1000, f* = 1.6667, deterministic large-scale forcing
(`force_amp` 0.5, seed 20260101, 157 modes) with stable stratification
N² = 0.25 and a weak hyperdiffusion κ = 0.08. The pulsed BKM brake window
t_on = 1.2 → t_off = 2.8 (g_eff capped at 2.0) bleeds the accumulated
gyre energy off between forcing bursts — this run demonstrates the brake in
a statistically steady, continuously driven regime rather than a decaying IC.

## Pinned read-outs

| Quantity | Value |
|---|---|
| E_final | 0.17376 |
| I_BKM | 33.05075 |
| Cumulative gyre dissipation eps_gyre_cum | 0.292774 |
| Energy-budget closure | KE / B / total RMS residuals in `summary.json` (`budget_ke_rms`, `budget_b_rms`, `budget_tot_rms`) |

## Artifacts

| File | Content |
|---|---|
| [summary.json](summary.json) | Full scalar ledger: forcing, stratification, brake window, budget residuals, spectrum slope, wall seconds. |
| [metrics.npz](metrics.npz) | Metric time series (no png for this bundle — the ledger carries the series). |
| [lab3d.html](lab3d.html) | Self-contained Plotly 3-D viewer, opens offline. |
| [vorticity_peak.vti](vorticity_peak.vti) | 3-D vorticity volume for ParaView. |
