<div align="center">

# 🧬 `Cyclone_3D_lab/src/`

### **движки лаборатории: солвер, графики, видео, генератор лаборатории**

<kbd>4 файлов</kbd> <kbd>59 KB</kbd> <kbd>Python 3</kbd>

[⬆ Cyclone_3D_lab](../README.md)

</div>

---

> Четыре движка: `simulate_dns.py` — 3D псевдоспектральный решатель Навье–Стокса с силой Кориолиса и фазовым гироскопом `B_θ` (сетка `32³`, деалиасинг 2/3, RK2 Heun); `make_figures.py` — построение 4 графиков; `render_video.py` — видеорендер `cyclone_anticyclone_dns_3d.mp4` (1280×720, 20 fps) прямо из 3D-полей завихренности; `build_lab_3d.py` — генератор автономной офлайн-лаборатории `lab_3d/index.html` без CDN и сборки.

## Инвентарь

| файл | размер | роль |
|---|---:|---|
| [`build_lab_3d.py`](build_lab_3d.py) | 22.8 KB | генератор автономной 3D-лаборатории (RU/EN) |
| [`make_figures.py`](make_figures.py) | 8.7 KB | построение 4 графиков diagnostics/asymmetry/QR-спектр |
| [`render_video.py`](render_video.py) | 8.8 KB | рендер 1280×720·20fps из 3D-полей |ω| |
| [`simulate_dns.py`](simulate_dns.py) | 18.4 KB | 3D псевдоспектральный солвер НС + Кориолис + фазовый гироскоп |

## Место в атласе

```mermaid
flowchart TD
    A["src/"] --> B["Cyclone_3D_lab"]
    B --> C["Атлас"]
```

---

<div align="center">

[⬆ Cyclone_3D_lab](../README.md) · [⬆⬆ Атлас](../../README.md)

</div>
