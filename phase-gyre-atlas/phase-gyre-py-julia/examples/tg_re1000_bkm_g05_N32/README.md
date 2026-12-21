<div align="center">

<img src="../../../brand/modules/examples-avatar.svg" alt="examples" width="112"/>

</div>

# tg_re1000_bkm_g05_N32 — Taylor–Green Re 1000 under the g = 0.5 BKM brake

The classic Taylor–Green decay at 32³, Re = 1000, driven under the
continuous BKM brake with gain 0.5. The brake converts part of the vortex
stretching into the deflection kick, so the flow keeps an honest energy
ledger while enstrophy peaks: this is the family the `I_BKM` / `C_BKM`
diagnostics were built for. Deterministic: no transcendentals in the IC,
seeded kicks — rerunning the same CLI flags reproduces every digit.

## Pinned read-outs

| Quantity | Value |
|---|---|
| E0 → E_final | 0.125 → 0.07787 (E retention 62.296 %) |
| Omega peak | 4.21075 |
| w_inf peak | 17.74757 |
| I_BKM | 76.50402 |
| C_BKM max | 6.4344 |
| Mean dissipation ratio R_eps | 1.0249 |

## Artifacts

| File | Content |
|---|---|
| [summary.json](summary.json) | Scalar ledger: brake gain, kick bookkeeping (`kicks`), E retention, C_BKM max, R_eps, wall seconds. |
| [metrics.npz](metrics.npz) / [metrics.png](metrics.png) | Metric time series (npz + plot). |
| [lab3d.html](lab3d.html) | Self-contained Plotly 3-D viewer, opens offline. |
| [vorticity_peak.vti](vorticity_peak.vti) | 3-D vorticity volume for ParaView. |
