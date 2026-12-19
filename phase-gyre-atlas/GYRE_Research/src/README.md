<div align="center">

# 🧬 `GYRE_Research/src/`

### **движки полевой экспедиции: закачка данных, протокол, фигуры, лаборатория**

<kbd>7 файлов</kbd> <kbd>101 KB</kbd> <kbd>Python 3</kbd>

[⬆ GYRE_Research · Plate Ⅷ](../README.md)

</div>

---

> Пайплайн пластины Ⅷ: `fetch_realdata.py` — закачка измеренных данных NOAA/IBTrACS/NDBC; `real_gyre.py` — расчёт BKM-индикаторов на реальных полях; `build_protocol.py` — сборка закреплённого протокола; `make_figures.py` — фигуры A/A2/B/C/D × RU/EN; `build_lab_3d.py` — 3D-лаборатория; `run_all.py` — весь конвейер одной командой.

## Инвентарь

| файл | размер | роль |
|---|---:|---|
| [`build_lab_3d.py`](build_lab_3d.py) | 25.2 KB | сборка 3D-лаборатории lab_3d/ |
| [`build_protocol.py`](build_protocol.py) | 12.8 KB | сборка закреплённого протокола real-gyre.protocol.json |
| [`fetch_realdata.py`](fetch_realdata.py) | 8.4 KB | закачка измеренных данных: треки бури, буи NDBC, SLP |
| [`make_figures.py`](make_figures.py) | 15.1 KB | фигуры A/A2/B/C/D × RU/EN |
| [`pack_zip.py`](pack_zip.py) | 1.0 KB | упаковка артефактов |
| [`real_gyre.py`](real_gyre.py) | 22.8 KB | расчёт BKM-индикаторов на измеренных полях |
| [`run_all.py`](run_all.py) | 15.1 KB | весь конвейер одной командой |

## Место в атласе

```mermaid
flowchart TD
    A["src/"] --> B["GYRE_Research · Plate Ⅷ"]
    B --> C["Атлас"]
```

---

<div align="center">

[⬆ GYRE_Research · Plate Ⅷ](../README.md) · [⬆⬆ Атлас](../../README.md)

</div>
