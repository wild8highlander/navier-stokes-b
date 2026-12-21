<div align="center">

<img src="../../brand/modules/gyre-avatar.svg" alt="gyre" width="112"/>
# 🧬 `GYRE_Research/src/`

### **the expedition engines: data fetch, protocol, figures, lab, predictor**

<kbd>9 files</kbd> <kbd>120 KB</kbd> <kbd>Python 3</kbd>


![9 files](https://img.shields.io/badge/9_files-120_KB-0EA5E9?style=flat-square&labelColor=0B0F1A)
[⬆ GYRE_Research · Plate Ⅷ](../README.md)

</div>

---

> The Plate Ⅷ pipeline: `fetch_realdata.py` — the download of the measured NOAA/IBTrACS/NDBC data; `real_gyre.py` — the BKM indicators on the real fields; `build_protocol.py` — the pinned protocol build; `make_figures.py` — the A/A2/B/C/D figures × RU/EN; `build_lab_3d.py` — the 3-D lab; `predict_gyre.py` — the v3 predictive engine (continuous η calibration, leave-one-out audit); `run_all.py` — the whole pipeline in one command.

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 1.7 KB |  |
| [`build_lab_3d.py`](build_lab_3d.py) | 25.2 KB | builds the lab_3d/ HTML labs |
| [`build_protocol.py`](build_protocol.py) | 12.8 KB | builds the pinned real-gyre.protocol.json |
| [`fetch_realdata.py`](fetch_realdata.py) | 8.4 KB | downloads the measured data: storm tracks, NDBC buoys, SLP |
| [`make_figures.py`](make_figures.py) | 15.1 KB | the A/A2/B/C/D figures × RU/EN |
| [`pack_zip.py`](pack_zip.py) | 1.0 KB | artifact packaging |
| [`predict_gyre.py`](predict_gyre.py) | 17.9 KB | the v3 predictive engine → data/predictability_audit.json |
| [`real_gyre.py`](real_gyre.py) | 22.8 KB | the BKM indicators on the measured fields |
| [`run_all.py`](run_all.py) | 15.1 KB | the whole pipeline in one command |

## Place in the atlas

```mermaid
flowchart TD
    A["src/"] --> B["GYRE_Research · Plate Ⅷ"]
    B --> C["Atlas"]
```

---

<div align="center">

[⬆ GYRE_Research · Plate Ⅷ](../README.md) · [⬆⬆ Atlas](../../README.md)

</div>
