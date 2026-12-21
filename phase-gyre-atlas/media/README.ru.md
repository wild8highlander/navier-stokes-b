<div align="center">

<img src="../brand/modules/media-header.svg" alt="media" width="100%"/>
# 🌀 `media/` — медиатека атласа Phase-Gyre

### **DNS-видео · 3D-лаборатории · отчёты · обложка — всё визуальное железо программы в одном месте**

[![Files](https://img.shields.io/badge/файлов-10_(RU_·_EN)-0B0F1A?style=for-the-badge&labelColor=0B0F1A)](#-инвентарь)
[![Videos](https://img.shields.io/badge/видео-2_DNS_рендера_1280×720-E4572E?style=for-the-badge&labelColor=0B0F1A)](#-видео)
[![Bilingual](https://img.shields.io/badge/языки-RU_·_EN-3776AB?style=for-the-badge&labelColor=0B0F1A)](#-english)

</div>

---

## 🧭 Инвентарь

| Файл | Размер | Что это | Язык |
|---|---:|---|---|
| [`1797653831827.gif`](1797653831827.gif) | ~2.6 MB | **обложка атласа**: два противовращающихся спиральных вихря в стеклянном баке — циклон (синий) против антициклона (янтарный) | — |
| [`cyclone_anticyclone_dns_3d.mp4`](cyclone_anticyclone_dns_3d.mp4) | ~1.0 MB | 3D DNS-видео: диполь циклон–антициклон на f-плоскости, сравнение `ctrl` vs `const_bkm` (1280×720, 20 fps) | — |
| [`vortex_gyre_dns_3d.mp4`](vortex_gyre_dns_3d.mp4) | ~1.6 MB | 3D DNS-видео фазовой гиры: расширенное BKM-исследование | — |
| [`lab3d_cyclone_anticyclone_BKM_RU.html`](lab3d_cyclone_anticyclone_BKM_RU.html) | ~251 KB | автономная интерактивная 3D-лаборатория: закреплённый DNS 32³ считается **прямо в браузере**, его 3D-поле вихря рисуется WebGL2-объёмным рейкастером, а **панель прогноза** сверяет живой прогон с архивом (суррогат, масштабный закон, Q–R guard) (без CDN и сборки) | RU |
| [`lab3d_cyclone_anticyclone_BKM_EN.html`](lab3d_cyclone_anticyclone_BKM_EN.html) | ~251 KB | EN-близнец той же лаборатории (побайтово равен `Cyclone_3D_lab/lab_3d/index_EN.html`) | EN |
| [`lab3d_taylor_green_BKM_RU.html`](lab3d_taylor_green_BKM_RU.html) | ~205 KB | лаборатория **Тейлор–Грина**: импульсный тормоз `B_θ` живёт в браузере, тот же WebGL2-движок, та же панель прогноза (побайтово равен `Pulsed_BKM_study/lab_3d/index.html`) | RU |
| [`lab3d_taylor_green_BKM_EN.html`](lab3d_taylor_green_BKM_EN.html) | ~204 KB | EN-близнец лаборатории Тейлор–Грина (побайтово равен `Pulsed_BKM_study/lab_3d/index_EN.html`) | EN |
| [`report_cyclone_dns_BKM_RU.html`](report_cyclone_dns_BKM_RU.html) | ~16 KB | статический отчёт по 3D DNS (mobile-first, без JS) | RU |
| [`report_cyclone_dns_BKM_EN.html`](report_cyclone_dns_BKM_EN.html) | ~16 KB | перевод отчёта | EN |

## 📺 Видео

Оба рендера собраны **прямо из 3D-полей завихренности** DNS (не из
иллюстраций): сетка 32³, деалиасинг 2/3, RK2-Heun. Полные данные и
генераторы — в [`Cyclone_3D_lab/`](../Cyclone_3D_lab/README.md) и
[`Pulsed_BKM_study/`](../Pulsed_BKM_study/README.md); трейлер пластин
Ⅵ–Ⅶ — [`Phases/phase-gyre-atlas-P33-P34-3D-trailer.mp4`](../Phases/phase-gyre-atlas-P33-P34-3D-trailer.mp4).

## 🔗 Связи

```mermaid
flowchart LR
    M1["media/*.mp4"] --> L1["Cyclone_3D_lab<br/>src/render_video.py"]
    M2["lab3d_*.html"] --> L2["src/build_lab_3d.py<br/>(обе лаборатории)"]
    M3["report_*.html"] --> L3["Cyclone_3D_lab/reports"]
    L1 & L2 & L3 --> D["data/dns_summary.json<br/>(закреплён)"]
```

Примечание: два автономных русских HTML совпадают по содержанию с
`Cyclone_3D_lab/lab_3d/index.html` и `Cyclone_3D_lab/reports/cyclone_report.html`
(различие — только завершающий перевод строки); обе копии сохранены как есть.

---

---

<div align="center">

**[↑ Атлас](../README.md)** · [🇬🇧 README.md](README.md) · [📜 MANIFEST](../MANIFEST.md)

</div>
