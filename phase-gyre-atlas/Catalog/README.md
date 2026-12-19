<div align="center">

# 🗂 `Catalog/` — каталог супер-архива Phase-Gyre Atlas

### **Двуязычный визуальный каталог всего архива: 493 файла · ~111 MB · шесть разделов · SHA-256 на каждый файл**

[![Files](https://img.shields.io/badge/файлов-493-0B0F1A?style=for-the-badge&labelColor=0B0F1A)](#-инвентарь-архива)
[![Integrity](https://img.shields.io/badge/SHA--256-100%25_файлов-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-english)
[![Interactive](https://img.shields.io/badge/index.html-визуальный_каталог-38BDF8?style=for-the-badge&labelColor=0B0F1A)](index.html)
[![Bilingual](https://img.shields.io/badge/языки-RU_·_EN-3776AB?style=for-the-badge&labelColor=0B0F1A)](#-english)

</div>

---

## 🧭 Что это

Эта папка — учётный центр атласа: интерактивный каталог, полный манифест и
контрольные суммы всех 493 файлов. Открыть [`index.html`](index.html) —
двуязычный визуальный каталог с переключателем RU/EN: обложка, видео,
разделы, статистика.

## 📑 Инвентарь архива

| Раздел | Папка | Что внутри |
|---|---|---|
| Корень | `..` | README.md + README_RU.md (два front-door) · MANIFEST.md · LICENSE |
| 01 · Документация пластин | [`../Phases/`](../Phases/README.md) | 7 EN-пластин (P28EN–P34EN) + 7 RU-тезок (P28–P34) — протоколы, код, графики, GIF, DOCX/PDF |
| 02 · 3D-лаборатория циклона | [`../Cyclone_3D_lab/`](../Cyclone_3D_lab/README.md) | DNS 32³ f-plane, 4 фигуры, видео 1280×720, офлайн-лаборатория (RU/EN) |
| 03 · Расширенное BKM-исследование | [`../Pulsed_BKM_study/`](../Pulsed_BKM_study/README.md) | Свип Re = 500/1000/1600, QR-спектр, отчёты RU/EN, 3D-лаборатория |
| 04 · Полевая экспедиция | [`../GYRE_Research/`](../GYRE_Research/README.md) | Пластина Ⅷ: 175 лет треков, буи NDBC, 78 лет SLP — 100 % измеренные данные |
| 05 · Медиа и бренд | [`../media/`](../media/README.md) · [`../brand/`](../brand/README.md) | Обложка, 2 DNS-видео, RU/EN HTML-лаборатории; логотипы, спиннер, 8 сенсорных панелей |

```mermaid
flowchart TD
    C["Catalog/<br/>index.html · MANIFEST.md · SHA256SUMS.txt"] --> R["корень: README + MANIFEST"]
    C --> P["Phases/ · 14 папок пластин (EN+RU)"]
    C --> L["Cyclone_3D_lab · Pulsed_BKM_study · GYRE_Research"]
    C --> M["media/ · brand/"]
    R & P & L & M --> S["SHA256SUMS.txt<br/>493 файла"]
```

## ✅ Проверка целостности

```bash
cd phase-gyre-atlas/Catalog
sha256sum -c SHA256SUMS.txt        # все 493 файла (пути от корня атласа)
```

Особые закреплённые протоколы (проверяются дважды — EN и RU-копии):
`p33c_proj_lamb_delta.json` и `p34d_creative_atlas.json` — байт-идентичны
своим EN-оригиналам (`b6a269ea…`, `b5a36ef3…`), суммы в
[`MANIFEST.md`](MANIFEST.md) и в `results/SHA256SUMS.txt` папок-тезок.

---

<!-- #################### ENGLISH #################### -->

<div align="center">

## 🇬🇧 English

# 🗂 `Catalog/` — the super-archive catalog of the Phase-Gyre Atlas

### **The bilingual visual catalog of the whole archive: 493 files · ~111 MB · six sections · SHA-256 for every file**

</div>

**What this is.** The bookkeeping center of the atlas: the interactive
catalog ([`index.html`](index.html) — RU/EN toggle, cover art, videos,
sections, stats), the full bilingual manifest ([`MANIFEST.md`](MANIFEST.md))
and the per-file checksums.

**Integrity check.**

```bash
cd phase-gyre-atlas/Catalog
sha256sum -c SHA256SUMS.txt        # all 493 files (paths relative to the atlas root)
```

The two new pinned protocols appear byte-identically in their EN folders and
in the RU twins (`p33c_proj_lamb_delta.json` = `proj-lamb-delta.protocol.json`,
`p34d_creative_atlas.json` = `creative-atlas-p34en.protocol.json`) — the
SHA-256 values are pinned in [`MANIFEST.md`](MANIFEST.md) and in each twin's
`results/SHA256SUMS.txt`.

<div align="center">

**[↑ Атлас](../README.md)** · [README_RU](../README_RU.md) · [📜 MANIFEST](../MANIFEST.md)

</div>
