<div align="center">

<img src="../brand/modules/media-header.svg" alt="media" width="100%"/>
# 🌀 `media/` — the atlas media library

### **DNS videos · 3-D laboratories · reports · the cover art — all the visual hardware of the program in one place**

[![Files](https://img.shields.io/badge/files-10_(RU_·_EN)-0B0F1A?style=for-the-badge&labelColor=0B0F1A)](#-inventory)
[![Videos](https://img.shields.io/badge/videos-2_DNS_renders_1280×720-E4572E?style=for-the-badge&labelColor=0B0F1A)](#-videos)
[![Language](https://img.shields.io/badge/language-EN_·_RU_twin-3776AB?style=for-the-badge&labelColor=0B0F1A)](README.ru.md)

</div>

---

## 🧭 Inventory

| File | Size | What it is | Language |
|---|---:|---|---|
| [`1797653831827.gif`](1797653831827.gif) | ~2.6 MB | **the cover art**: two counter-rotating helical vortices in a glass tank — cyclone (blue) vs anticyclone (amber) | — |
| [`cyclone_anticyclone_dns_3d.mp4`](cyclone_anticyclone_dns_3d.mp4) | ~1.0 MB | 3-D DNS video: the cyclone–anticyclone dipole on the f-plane, `ctrl` vs `const_bkm` (1280×720, 20 fps) | — |
| [`vortex_gyre_dns_3d.mp4`](vortex_gyre_dns_3d.mp4) | ~1.6 MB | 3-D DNS video of the phase gyre: the expanded BKM study | — |
| [`lab3d_cyclone_anticyclone_BKM_RU.html`](lab3d_cyclone_anticyclone_BKM_RU.html) | ~251 KB | the self-contained interactive 3-D lab: the archived 32³ DNS runs **live in the browser**, its 3-D vorticity field is raymarched by a WebGL2 volume renderer, and the **forecast panel** compares the live run with the archive (surrogate, scaling law, Q–R guard) (no CDN, no build) | RU |
| [`lab3d_cyclone_anticyclone_BKM_EN.html`](lab3d_cyclone_anticyclone_BKM_EN.html) | ~251 KB | the EN twin of the same lab (byte-identical to `Cyclone_3D_lab/lab_3d/index_EN.html`) | EN |
| [`lab3d_taylor_green_BKM_RU.html`](lab3d_taylor_green_BKM_RU.html) | ~205 KB | the **Taylor–Green** laboratory: the pulsed `B_θ` brake live in the browser, the same WebGL2 engine, the same forecast panel (byte-identical to `Pulsed_BKM_study/lab_3d/index.html`) | RU |
| [`lab3d_taylor_green_BKM_EN.html`](lab3d_taylor_green_BKM_EN.html) | ~204 KB | the EN twin of the Taylor–Green laboratory (byte-identical to `Pulsed_BKM_study/lab_3d/index_EN.html`) | EN |
| [`report_cyclone_dns_BKM_RU.html`](report_cyclone_dns_BKM_RU.html) | ~16 KB | the static 3-D DNS report (mobile-first, no JS) | RU |
| [`report_cyclone_dns_BKM_EN.html`](report_cyclone_dns_BKM_EN.html) | ~16 KB | the EN translation of the report | EN |

## 📺 Videos

Both renders are assembled **directly from the 3-D vorticity fields** of the
DNS (not from illustrations): the 32³ grid, 2/3 dealiasing, RK2-Heun. The data
and generators live in [`Cyclone_3D_lab/`](../Cyclone_3D_lab/README.md) and
[`Pulsed_BKM_study/`](../Pulsed_BKM_study/README.md); the Plates Ⅵ–Ⅶ trailer
is at [`Phases/phase-gyre-atlas-P33-P34-3D-trailer.mp4`](../Phases/phase-gyre-atlas-P33-P34-3D-trailer.mp4).

## 🔗 Ties

```mermaid
flowchart LR
    M1["media/*.mp4"] --> L1["Cyclone_3D_lab<br/>src/render_video.py"]
    M2["lab3d_*.html"] --> L2["src/build_lab_3d.py<br/>(both laboratories)"]
    M3["report_*.html"] --> L3["Cyclone_3D_lab/reports"]
    L1 & L2 & L3 --> D["data/dns_summary.json<br/>(pinned)"]
```

Note: the four standalone lab files are byte-identical to their sources —
`lab3d_cyclone_anticyclone_BKM_RU.html` = `Cyclone_3D_lab/lab_3d/index.html`,
`lab3d_cyclone_anticyclone_BKM_EN.html` = `Cyclone_3D_lab/lab_3d/index_EN.html`,
`lab3d_taylor_green_BKM_RU.html` = `Pulsed_BKM_study/lab_3d/index.html` and
`lab3d_taylor_green_BKM_EN.html` = `Pulsed_BKM_study/lab_3d/index_EN.html`.
The standalone report file stays content-identical to
`Cyclone_3D_lab/reports/cyclone_report.html` (a trailing newline apart); all
copies are kept verbatim.

---

<div align="center">

**[↑ Atlas](../README.md)** · [🇷🇺 README_RU](README.ru.md) · [📜 MANIFEST](../MANIFEST.md)

</div>
