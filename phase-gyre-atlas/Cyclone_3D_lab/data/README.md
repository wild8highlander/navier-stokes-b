<div align="center">

<img src="../../brand/modules/cyclone-avatar.svg" alt="cyclone" width="112"/>
# 💾 `Cyclone_3D_lab/data/`

### **the metrics of 9 DNS runs: trajectories, summary, 3-D snapshots**

<kbd>4 files</kbd> <kbd>39154 KB</kbd> <kbd>CSV</kbd> <kbd>JSON</kbd> <kbd>NPZ</kbd>


![4 files](https://img.shields.io/badge/4_files-39154_KB-E4572E?style=flat-square&labelColor=0B0F1A)
[⬆ Cyclone_3D_lab](../README.md)

</div>

---

> The full metrics of all nine runs (3 Ro regimes × 3 controls): `dns_metrics.csv` — the time series of Ω, ‖ω‖∞, I_BKM, R_ε and the asymmetry; `dns_summary.json` — the final ledgers and the shifts against the control; `snapshots_ro06.npz` — 3-D field snapshots for the video render. The results table lives in the [main README](../README.md).

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 1.3 KB |  |
| [`dns_metrics.csv`](dns_metrics.csv) | 1.7 KB | time-resolved metrics of the 9 runs — the brake-race raw material |
| [`dns_summary.json`](dns_summary.json) | 1.2 MB | final summary: Ω_peak, ‖ω‖∞, I_BKM, asymmetry, R_ε |
| [`snapshots_ro06.npz`](snapshots_ro06.npz) | 37.0 MB | 3-D snapshots of the Ro = 0.60 regime for the video render |

## Place in the atlas

```mermaid
flowchart LR
    A["<b>data/</b><br/>◄ you are here"]
    B["Cyclone_3D_lab"]
    C["Atlas"]
    A --> B
    B --> C
    classDef this fill:#E4572E,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    classDef mid fill:#1E293B,stroke:#94A3B8,stroke-width:1.5px,color:#F1F5F9;
    classDef root fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    class A this
    class B mid
    class C root
```

---

<div align="center">

[⬆ Cyclone_3D_lab](../README.md) · [⬆⬆ Atlas](../../README.md)

</div>
