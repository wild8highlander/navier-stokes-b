<div align="center">

# 🧪 `Pulsed_BKM_study/lab_3d/`

### **the offline 3-D lab with a slider panel (RU + EN)**

<kbd>3 files</kbd> <kbd>104 KB</kbd> <kbd>HTML</kbd> <kbd>offline</kbd> <kbd>no CDN</kbd>

[⬆ Pulsed_BKM_study](../README.md)

</div>

---

> The interactive 3-D lab of the Taylor–Green run: sliders for `Re` (500/1000/1600), the brake gain `g`, the tilt off the `e₂` axis, the alarm threshold `C_BKM`, the time scrubber `t*`, the visualization layers (vortex tubes, particles, the `e₂` axis, the `ctrl` comparison) and the camera presets.

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 1.4 KB |  |
| [`index.html`](index.html) | 51.4 KB | the offline 3-D lab (RU UI) |
| [`index_EN.html`](index_EN.html) | 50.9 KB | the offline 3-D lab (EN UI) |

```bash
python3 -m http.server 8000 --directory lab_3d   # or just open index.html
```

## Place in the atlas

```mermaid
flowchart TD
    A["lab_3d/"] --> B["Pulsed_BKM_study"]
    B --> C["Atlas"]
```

---

<div align="center">

[⬆ Pulsed_BKM_study](../README.md) · [⬆⬆ Atlas](../../README.md)

</div>
