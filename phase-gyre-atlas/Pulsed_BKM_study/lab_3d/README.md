<div align="center">

# 🧪 `Pulsed_BKM_study/lab_3d/`

### **автономная 3D-лаборатория с панелью ползунков (RU + EN)**

<kbd>2 файлов</kbd> <kbd>102 KB</kbd> <kbd>HTML</kbd> <kbd>offline</kbd> <kbd>no CDN</kbd>

[⬆ Pulsed_BKM_study](../README.md)

</div>

---

> Интерактивная 3D-лаборатория прогона Taylor–Green: ползунки `Re` (500/1000/1600), коэффициента тормоза `g`, угла отклонения от оси `e₂`, порога тревоги `C_BKM`, временной скруббер `t*`, слои визуализации (вихревые трубки, частицы, ось `e₂`, сравнение с `ctrl`) и пресеты камеры.

## Инвентарь

| файл | размер | роль |
|---|---:|---|
| [`index.html`](index.html) | 51.4 KB | автономная 3D-лаборатория (RU-интерфейс) |
| [`index_EN.html`](index_EN.html) | 50.9 KB | автономная 3D-лаборатория (EN-интерфейс) |

```bash
python3 -m http.server 8000 --directory lab_3d   # или просто откройте index.html
```

## Место в атласе

```mermaid
flowchart TD
    A["lab_3d/"] --> B["Pulsed_BKM_study"]
    B --> C["Атлас"]
```

---

<div align="center">

[⬆ Pulsed_BKM_study](../README.md) · [⬆⬆ Атлас](../../README.md)

</div>
