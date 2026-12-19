<div align="center">

# 🧪 `Cyclone_3D_lab/lab_3d/`

### **the self-contained interactive 3-D lab (RU + EN)**

<kbd>5 files</kbd> <kbd>662 KB</kbd> <kbd>HTML</kbd> <kbd>offline</kbd> <kbd>no CDN</kbd>

[⬆ Cyclone_3D_lab](../README.md)

</div>

---

> The interactive 3-D render of the cyclone–anticyclone dipole plus the **predictive lab**: a verified JavaScript port of `simulate_dns.py` (live 32³ DNS with the B_θ brake), the v3 calibrated forecast and the pinned 9-run ledger as the grading set. Works offline, no CDN, no build — just open the file in a browser.

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 1.0 KB |  |
| [`cyclone-anticyclone-predictive-lab.html`](cyclone-anticyclone-predictive-lab.html) | 275.3 KB | the predictive lab: live DNS engine + v3 forecast (EN, canonical) |
| [`cyclone-anticyclone-predictive-lab_RU.html`](cyclone-anticyclone-predictive-lab_RU.html) | 278.1 KB | the predictive lab (RU twin) |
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
