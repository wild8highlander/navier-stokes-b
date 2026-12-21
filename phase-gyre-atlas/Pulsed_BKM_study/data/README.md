<div align="center">

<img src="../../brand/modules/pulsed-avatar.svg" alt="pulsed" width="112"/>
# 💾 `Pulsed_BKM_study/data/`

### **full trajectories of 12 runs + BKM time series + (Q,R)/E(k) + the forecast dataset**

<kbd>10 files</kbd> <kbd>637 KB</kbd> <kbd>CSV</kbd> <kbd>JSON</kbd>


![10 files](https://img.shields.io/badge/10_files-637_KB-7B2FF7?style=flat-square&labelColor=0B0F1A)
[⬆ Pulsed_BKM_study](../README.md)

</div>

---

> The raw material of every figure and of the sensor deck: `bkm_multiparam_sweep.json`
> — the full trajectories of the 12 runs; `bkm_taylor_green_timeseries.csv` — the
> time series of Ω, ‖ω‖∞, C_BKM, I_BKM; `v2_pulsed_qr_spectrum.json` — the
> invariants and the spectra; `bkm_unified_results.json` — the unified
> P33EN/P34EN ledger with the external references; `forecast_dataset.json` — the
> compact artefact the predicting laboratory reads.

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 3.0 KB | this file |
| [`bkm_multiparam_sweep.csv`](bkm_multiparam_sweep.csv) | 1.7 KB | the sweep summary table |
| [`bkm_multiparam_sweep.json`](bkm_multiparam_sweep.json) | 75.0 KB | full trajectories of the 12 DNS runs (32³) |
| [`bkm_re_scaling_unified.csv`](bkm_re_scaling_unified.csv) | 530 B | the Re_λ scaling (16³ → 48³) |
| [`bkm_taylor_green_timeseries.csv`](bkm_taylor_green_timeseries.csv) | 40.0 KB | time series of Ω, ‖ω‖∞, C_BKM, I_BKM |
| [`bkm_unified_results.json`](bkm_unified_results.json) | 75.7 KB | the unified P33EN/P34EN ledger + anchors |
| [`forecast_backtest.json`](forecast_backtest.json) | 53.7 KB | the backtest report (MAE / RMSE, four experiments) |
| [`forecast_dataset.json`](forecast_dataset.json) | 117.2 KB | the forecast schema: 21 regimes, the scaling laws, the Q–R envelopes, the bounds, the split |
| [`tg_lab_verification.json`](tg_lab_verification.json) | 6.4 KB | the browser Taylor–Green solver against the twelve archived runs (kick counters, peaks, deviations) |
| [`v2_pulsed_qr_spectrum.json`](v2_pulsed_qr_spectrum.json) | 255.1 KB | (Q, R) invariants + E(k) spectrum, v2 |
| [`v2_pulsed_summary.csv`](v2_pulsed_summary.csv) | 1.0 KB | the v2 summary — the deck_bkm raw material |

## The forecast schema

`forecast_dataset.json` is the contract between the archive and the browser.
Its top level is:

| key | content |
|---|---|
| `schema` | the format tag (`nsb.forecast-dataset/1`) |
| `meta` | creation date, the generator, the grid, `dt`, `θ_b`, the **units**, and the SHA-256 of every source file |
| `bounds` | the applicability corridor: `Re ∈ [500, 1600]`, `Ro ∈ [0.25, 1.5]`, `t ∈ [0, 10]` |
| `regimes` | 21 archived runs: 12 Taylor–Green (4 protocols × 3 Re) + 9 dipole (3 protocols × 3 Ro) |
| `scaling` | the fitted power laws per protocol family, the universal `Ω₁/Ω₀` response and the brake-response anchors |
| `qr_envelope` | the Q–R envelopes, **each with the protocol it was measured with** |
| `normalization` | the min/max/mean/std of the target fields |
| `backtest_series` | the Taylor–Green time series used by the online backtest |
| `split` | the train/test split of the Taylor–Green pulse family |
| `tg_lab_verification.json` | the verification report of the browser solver against the twelve archived Taylor–Green runs |

Each regime carries `family`, `Re`, `Ro`, `mode`, `gain`, `kicks`,
`targets` (14 numbers) and the full `trajectory`.

## Place in the atlas

```mermaid
flowchart LR
    A["<b>data/</b><br/>◄ you are here"]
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
