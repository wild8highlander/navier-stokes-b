<div align="center">

# 🧪 `Cyclone_3D_lab/lab_3d/`

### **the self-contained interactive 3-D lab (RU + EN)**

<kbd>3 files</kbd> <kbd>109 KB</kbd> <kbd>HTML</kbd> <kbd>offline</kbd> <kbd>no CDN</kbd>

[⬆ Cyclone_3D_lab](../README.md)

</div>

---

> The interactive 3-D render of the cyclone–anticyclone dipole: rotate the scene, switch the controls `ctrl` / `const_bkm` / `pulsed_bkm`, watch the dipole evolve. Works offline, no CDN, no build — just open the file in a browser.

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 1.3 KB |  |
| [`index.html`](index.html) | 54.0 KB | interactive 3-D lab (RU UI) |
| [`index_EN.html`](index_EN.html) | 53.6 KB | interactive 3-D lab (EN UI) |

```bash
python3 -m http.server 8000 --directory lab_3d   # or just open index.html
```

## Place in the atlas

```mermaid
flowchart TD
    A["lab_3d/"] --> B["Cyclone_3D_lab"]
    B --> C["Atlas"]
```

---

<div align="center">

[⬆ Cyclone_3D_lab](../README.md) · [⬆⬆ Atlas](../../README.md)

</div>
