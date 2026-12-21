<div align="center">

<img src="../../brand/modules/pulsed-avatar.svg" alt="pulsed" width="112"/>
# 🧬 `Pulsed_BKM_study/src/`

### **the engines: Taylor–Green solver, 12-run sweep, (Q,R)/E(k), forecast dataset, backtest, video**

<kbd>11 files</kbd> <kbd>131 KB</kbd> <kbd>Python 3 · JavaScript</kbd>


![11 files](https://img.shields.io/badge/11_files-131_KB-7B2FF7?style=flat-square&labelColor=0B0F1A)
[⬆ Pulsed_BKM_study](../README.md)

</div>

---

> Eleven engines: `protocolith_plate07_creative_atlas.py` — the spectral solver
> and the `B_θ` operator (the P34EN archive engine); `run_bkm_sweep.py` — the
> 12-run multiparameter sweep (Re = 500/1000/1600 × g = 0/0.5/1.0);
> `run_v2_pulsed_qr_spectrum.py` — the (Q, R) invariants and the E(k) spectrum;
> `render_v2_video_and_fig.py` — the video render from the |ω| fields;
> `generate_figures.py` — the figures; `build_forecast_dataset.py` — the
> compact forecast artefact (the schema of the prediction layer);
> `backtest_forecast.py` / `backtest_forecast.js` — the backtest with MAE/RMSE;
> `verify_tg_lab.js` — the browser Taylor–Green solver against the archive.

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 4.6 KB | this file |
| [`backtest_forecast.js`](backtest_forecast.js) | 4.0 KB | the leave-one-out backtest **through the client code** (`forecast.js`) |
| [`backtest_forecast.py`](backtest_forecast.py) | 18.0 KB | the backtest: surrogate / scaling / online window / Q–R sanity |
| [`build_forecast_dataset.py`](build_forecast_dataset.py) | 20.1 KB | builds `data/forecast_dataset.json` (the prediction schema) |
| [`generate_figures.py`](generate_figures.py) | 6.1 KB | generates the figures/ |
| [`protocolith_plate07_creative_atlas.py`](protocolith_plate07_creative_atlas.py) | 24.3 KB | spectral solver + the B_θ operator (the P34EN engine) |
| [`render_v2_video_and_fig.py`](render_v2_video_and_fig.py) | 7.7 KB | renders video/vortex_gyre_dns_3d.mp4 from the 3-D \|ω\| fields |
| [`run_bkm_empirical_study.py`](run_bkm_empirical_study.py) | 13.8 KB | the base BKM unification and the Re = 1600 run |
| [`run_bkm_sweep.py`](run_bkm_sweep.py) | 7.3 KB | the multiparameter sweep: 12 runs, 32³, t ∈ [0, 10] |
| [`run_v2_pulsed_qr_spectrum.py`](run_v2_pulsed_qr_spectrum.py) | 10.3 KB | (Q, R) invariants + the energy spectrum E(k) |
| [`verify_tg_lab.js`](verify_tg_lab.js) | 4.1 KB | the browser Taylor–Green solver vs the 12 archived runs |

## The forecast layer, end to end

```bash
python3 src/build_forecast_dataset.py      # -> data/forecast_dataset.json
python3 src/backtest_forecast.py           # -> data/forecast_backtest.json
node    src/backtest_forecast.js           # the same table, through the client code
node    src/verify_tg_lab.js               # the browser solver vs the archive
```

**The schema** (`data/forecast_dataset.json`) carries, for every archived run:
the inputs (`Re`, `Ro`, the protocol, the brake gain, the number of kicks),
the targets (`Omega_peak`, `w_inf_peak`, `I_BKM_final`, `E_retention_pct`,
`R_eps_mean`, the relative changes) and the full trajectory (`t`, `Omega`,
`w_inf`, `I_BKM`, `C_BKM`, `E`). On top of it: the fitted power laws per
protocol family, the Q–R envelopes **with their protocol** (a 3000-cell
subsample for the dipole, the full field with normalised invariants for
Taylor–Green), the applicability bounds, the train/test split and the
normalisation constants.

**The browser solver against the archive** (`verify_tg_lab.js`) compares the
twelve archived Taylor–Green runs with the very file the page runs:

```
    re500_ctrl             kicks   0/  0 ok   Om_pk 3.07665 / 3.07665  maxrel 0.368%
    re500_bkm_g0.5         kicks  22/ 22 ok   Om_pk 2.80806 / 2.80008  maxrel 0.843%
    re500_bkm_g1           kicks  23/ 23 ok   Om_pk 2.47282 / 2.47352  maxrel 5.127%
    re500_enstrophy_g0.5   kicks  28/ 28 ok   Om_pk 2.83300 / 2.83320  maxrel 1.997%
    re1000_ctrl            kicks   0/  0 ok   Om_pk 4.52090 / 4.51750  maxrel 0.403%
    re1000_bkm_g0.5        kicks  24/ 24 ok   Om_pk 4.20753 / 4.21032  maxrel 4.835%
    re1000_bkm_g1          kicks  25/ 25 ok   Om_pk 3.88102 / 3.91916  maxrel 6.201%
    re1000_enstrophy_g0.5  kicks  32/ 32 ok   Om_pk 4.21920 / 4.22818  maxrel 3.209%
    re1600_ctrl            kicks   0/  0 ok   Om_pk 6.23733 / 6.23733  maxrel 0.415%
    re1600_bkm_g0.5        kicks  26/ 25 +-1  Om_pk 5.81261 / 5.81506  maxrel 6.313%
    re1600_bkm_g1          kicks  24/ 25 +-1  Om_pk 5.29085 / 5.25352  maxrel 5.812%
    re1600_enstrophy_g0.5  kicks  37/ 37 ok   Om_pk 5.59952 / 5.60129  maxrel 4.706%

    runs: 12   worst relative deviation: 6.313% (re1600_bkm_g0.5)
    kick counters: 10/12 exact, all within one kick
```

The two sensitive runs are the `Re = 1600` BKM ones: the trigger compares
`‖ω‖∞` with the previous archived sample, and where that metric is locally
near-stationary a single extra (or missing) kick appears — the browser and the
archive use different FFT implementations, so the two trajectories separate
slowly. The deviation stays bounded and it matters which quantity moves: the
enstrophy (the quantity the forecast layer is calibrated on) stays within
1 %, the integral `I_BKM` within 1.1 %, and the vorticity supremum — a maximum
over 32 768 cells, the most sensitive statistic of all — by up to 6.3 %. The
control runs, which carry no brake and no trigger, agree to 0.4 %.

**The backtest** answers four questions with numbers, not adjectives:

| experiment | question | metric |
|---|---|---|
| A | how well does the surrogate predict an archived run it has never seen? | MAE / RMSE of `Ω(t)`, peak error |
| B | does the scaling law interpolate inside a protocol, and does it transfer across protocols? | MAE / RMSE of `Omega_peak` |
| C | how far ahead can the archive's own time series be predicted? | MAE / RMSE at the horizons 0.2 / 0.5 / 1.0 / 2.0 |
| D | does the Q–R guard stay quiet on the archived reference states? | false alarms |

## Place in the atlas

```mermaid
flowchart LR
    A["<b>src/</b><br/>◄ you are here"]
    B["Pulsed_BKM_study"]
    C["Atlas"]
    A --> B
    B --> C
    classDef this fill:#7B2FF7,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    classDef mid fill:#1E293B,stroke:#94A3B8,stroke-width:1.5px,color:#F1F5F9;
    classDef root fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    class A this
    class B mid
    class C root
```

---

<div align="center">

[⬆ Pulsed_BKM_study](../README.md) · [⬆⬆ Atlas](../../README.md)

</div>
