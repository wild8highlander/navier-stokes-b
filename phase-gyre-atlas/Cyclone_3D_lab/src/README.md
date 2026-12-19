<div align="center">

# 🧬 `Cyclone_3D_lab/src/`

### **the lab engines: solver, figures, video, lab generator**

<kbd>5 files</kbd> <kbd>60 KB</kbd> <kbd>Python 3</kbd>

[⬆ Cyclone_3D_lab](../README.md)

</div>

---

> Four engines: `simulate_dns.py` — the 3-D pseudospectral Navier–Stokes solver with Coriolis force and the phase gyroscope `B_θ` (grid `32³`, 2/3 dealiasing, RK2 Heun); `make_figures.py` — the four study figures; `render_video.py` — the video render of `cyclone_anticyclone_dns_3d.mp4` (1280×720, 20 fps) straight from the 3-D vorticity fields; `build_lab_3d.py` — the generator of the self-contained offline lab `lab_3d/index.html`, no CDN, no build step.

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 1.4 KB |  |
| [`build_lab_3d.py`](build_lab_3d.py) | 22.8 KB | generator of the offline 3-D lab (RU/EN) |
| [`make_figures.py`](make_figures.py) | 8.7 KB | the diagnostics / asymmetry / QR-spectrum figures |
| [`render_video.py`](render_video.py) | 8.8 KB | 1280×720 · 20 fps render from the 3-D |ω| fields |
| [`simulate_dns.py`](simulate_dns.py) | 18.4 KB | 3-D pseudospectral NS solver + Coriolis + phase gyroscope |

## Place in the atlas

```mermaid
flowchart TD
    A["src/"] --> B["Cyclone_3D_lab"]
    B --> C["Atlas"]
```

---

<div align="center">

[⬆ Cyclone_3D_lab](../README.md) · [⬆⬆ Atlas](../../README.md)

</div>
