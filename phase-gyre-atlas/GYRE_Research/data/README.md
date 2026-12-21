<div align="center">

<img src="../../brand/modules/gyre-avatar.svg" alt="gyre" width="112"/>
# 💾 `GYRE_Research/data/`

### **100 % measured data: 175 years of tracks, NDBC buoys, 78 years of SLP**

<kbd>18 files</kbd> <kbd>268 KB</kbd> <kbd>CSV</kbd> <kbd>JSON</kbd> <kbd>NOAA/NDBC</kbd>


![18 files](https://img.shields.io/badge/18_files-268_KB-0EA5E9?style=flat-square&labelColor=0B0F1A)
[⬆ GYRE_Research · Plate Ⅷ](../README.md)

</div>

---

> Every byte here is measured, not simulated: the 175-year storm-track ledger, the instrumented NDBC buoy encounters, the 78-year pressure-field ledger, four peak events (BERYL, HELENE, MILTON, IDA) + the quiet control + the winter anticyclone. The `archive_anchor/` carries the Plate Ⅰ–Ⅶ protocols for the DNS ↔ atmosphere bridge; `predictability_audit.json` pins the v3 predictive calibration.

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 2.6 KB |  |
| [`archive_anchor/`](archive_anchor/) | 📁 |  |
| [`buoy_encounters.csv`](buoy_encounters.csv) | 4.4 KB | 19 NDBC buoy encounters (Track B) |
| [`buoy_series/`](buoy_series/) | 📁 |  |
| [`field_events.csv`](field_events.csv) | 1.2 KB | the field-events ledger |
| [`field_peak_BERYL_2024.csv`](field_peak_BERYL_2024.csv) | 1.0 KB | peak event: hurricane BERYL 2024 |
| [`field_peak_HELENE_2024.csv`](field_peak_HELENE_2024.csv) | 1.0 KB | peak event: hurricane HELENE 2024 |
| [`field_peak_IDA_2021.csv`](field_peak_IDA_2021.csv) | 1.0 KB | peak event: hurricane IDA 2021 |
| [`field_peak_MILTON_2024.csv`](field_peak_MILTON_2024.csv) | 1.0 KB | peak event: hurricane MILTON 2024 |
| [`field_peak_QUIET_CONTROL_2025.csv`](field_peak_QUIET_CONTROL_2025.csv) | 1.0 KB | quiet control (background conditions) |
| [`field_peak_WINTER_ANTICYCLONE_2026.csv`](field_peak_WINTER_ANTICYCLONE_2026.csv) | 1.0 KB | winter anticyclone |
| [`ledger_175y.csv`](ledger_175y.csv) | 87.5 KB | the ledger of 1689 storms / 323 ζ-solutions, 1851–2025 (Track A2) |
| [`ledger_78y.csv`](ledger_78y.csv) | 76.7 KB | the 78-year SLP gyre ledger (Track C) |
| [`ledger_seasons.csv`](ledger_seasons.csv) | 6.4 KB | the seasonal breakdown of the ledger |
| [`predictability_audit.json`](predictability_audit.json) | 10.7 KB | the pinned v3 η-calibration + the LOO validation ledger |
| [`raw_subset/`](raw_subset/) | 📁 |  |
| [`real_gyre_summary.json`](real_gyre_summary.json) | 17.1 KB | the summary of the whole field study |
| [`storms_bkm_table.csv`](storms_bkm_table.csv) | 55.6 KB | the storm BKM table (Track A) — also the η-calibration set |

## Place in the atlas

```mermaid
flowchart TD
    A["data/"] --> B["GYRE_Research · Plate Ⅷ"]
    B --> C["Atlas"]
```

---

<div align="center">

[⬆ GYRE_Research · Plate Ⅷ](../README.md) · [⬆⬆ Atlas](../../README.md)

</div>
