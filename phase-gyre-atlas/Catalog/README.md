<div align="center">

<img src="../brand/modules/catalog-header.svg" alt="catalog" width="100%"/>
# 🗂 `Catalog/` — the super-archive catalog of the Phase-Gyre Atlas

### **The bilingual visual catalog of the whole archive: 820 files · ~262 MB · eight sections · SHA-256 for every file**

[![Files](https://img.shields.io/badge/files-514-0B0F1A?style=for-the-badge&labelColor=0B0F1A)](#-the-archive-inventory)
[![Integrity](https://img.shields.io/badge/SHA--256-100%25_of_files-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-integrity-check)
[![Interactive](https://img.shields.io/badge/index.html-visual_catalog-38BDF8?style=for-the-badge&labelColor=0B0F1A)](index.html)
[![Language](https://img.shields.io/badge/language-EN_·_RU_twin-3776AB?style=for-the-badge&labelColor=0B0F1A)](README.ru.md)

</div>

---

## 🧭 What this is

The bookkeeping center of the atlas: the interactive catalog
([`index.html`](index.html) — RU/EN toggle, cover art, videos, sections,
stats), the full bilingual manifest ([`MANIFEST.md`](MANIFEST.md)) and the
per-file checksums of all 820 files. **Read in Russian:
[README.ru.md](README.ru.md)**

## 📑 The archive inventory

| Section | Folder | Contents |
|---|---|---|
| Root | `..` | README.md + README.ru.md (two front-doors) · MANIFEST.md · LICENSE |
| 01 · Plate documentation | [`../Phases/`](../Phases/README.md) | 7 EN plates (P28EN–P34EN) + 7 RU twins (P28–P34) — protocols, code, figures, GIF, DOCX/PDF |
| 02 · The cyclone 3-D lab | [`../Cyclone_3D_lab/`](../Cyclone_3D_lab/README.md) | DNS 32³ f-plane, 4 figures, 1280×720 video, offline lab (RU/EN) |
| 03 · The expanded BKM study | [`../Pulsed_BKM_study/`](../Pulsed_BKM_study/README.md) | Re = 500/1000/1600 sweep, QR spectrum, RU/EN reports, 3-D lab |
| 04 · The field expedition | [`../GYRE_Research/`](../GYRE_Research/README.md) | Plate Ⅷ: 175 years of tracks, NDBC buoys, 78 years of SLP — 100 % measured data |
| 05 · Media & brand | [`../media/`](../media/README.md) · [`../brand/`](../brand/README.md) | Cover art, 2 DNS videos, RU/EN HTML labs; logos, spinner, 8 sensor decks |

```mermaid
flowchart TD
    C["Catalog/<br/>index.html · MANIFEST.md · SHA256SUMS.txt"] --> R["root: README + MANIFEST"]
    C --> P["Phases/ · 14 plate folders (EN+RU)"]
    C --> L["Cyclone_3D_lab · Pulsed_BKM_study · GYRE_Research"]
    C --> M["media/ · brand/"]
    R & P & L & M --> S["SHA256SUMS.txt<br/>820 files"]
```

## ✅ Integrity check

```bash
cd phase-gyre-atlas/Catalog
sha256sum -c SHA256SUMS.txt        # all 820 files (paths relative to the atlas root)
```

The two new pinned protocols appear byte-identically in their EN folders and
in the RU twins (`p33c_proj_lamb_delta.json` = `proj-lamb-delta.protocol.json`,
`p34d_creative_atlas.json` = `creative-atlas-p34en.protocol.json`) — the
SHA-256 values are pinned in [`MANIFEST.md`](MANIFEST.md) and in each twin's
`results/SHA256SUMS.txt`.

---

<div align="center">

**[↑ Atlas](../README.md)** · [🇷🇺 README_RU](README.ru.md) · [📜 MANIFEST](MANIFEST.md) · [🌐 index.html](index.html)

</div>
