<div align="center">

# 🧬 `Pulsed_BKM_study/src/`

### **the engines: Taylor–Green solver, 12-run sweep, (Q,R)/E(k), video**

<kbd>7 files</kbd> <kbd>71 KB</kbd> <kbd>Python 3</kbd>

[⬆ Pulsed_BKM_study](../README.md)

</div>

---

> Six engines: `protocolith_plate07_creative_atlas.py` — the spectral solver and the `B_θ` operator (the P34EN archive engine); `run_bkm_sweep.py` — the 12-run multiparameter sweep (Re = 500/1000/1600 × g = 0/0.5/1.0); `run_v2_pulsed_qr_spectrum.py` — the (Q, R) invariants and the E(k) spectrum; `render_v2_video_and_fig.py` — the video render from the |ω| fields; `generate_figures.py` — the figures.

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 1.9 KB |  |
| [`generate_figures.py`](generate_figures.py) | 6.1 KB | generates the figures/ |
| [`protocolith_plate07_creative_atlas.py`](protocolith_plate07_creative_atlas.py) | 24.3 KB | spectral solver + the B_θ operator (the P34EN engine) |
| [`render_v2_video_and_fig.py`](render_v2_video_and_fig.py) | 7.7 KB | renders video/vortex_gyre_dns_3d.mp4 from the 3-D |ω| fields |
| [`run_bkm_empirical_study.py`](run_bkm_empirical_study.py) | 13.8 KB | the base BKM unification and the Re = 1600 run |
| [`run_bkm_sweep.py`](run_bkm_sweep.py) | 7.3 KB | the multiparameter sweep: 12 runs, 32³, t ∈ [0, 10] |
| [`run_v2_pulsed_qr_spectrum.py`](run_v2_pulsed_qr_spectrum.py) | 10.3 KB | (Q, R) invariants + the energy spectrum E(k) |

## Place in the atlas

```mermaid
flowchart TD
    A["src/"] --> B["Pulsed_BKM_study"]
    B --> C["Atlas"]
```

---

<div align="center">

[⬆ Pulsed_BKM_study](../README.md) · [⬆⬆ Atlas](../../README.md)

</div>
