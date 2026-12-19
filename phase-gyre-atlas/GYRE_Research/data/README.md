<div align="center">

# 💾 `GYRE_Research/data/`

### **100 % измеренные данные: 175 лет треков, буи NDBC, 78 лет SLP**

<kbd>16 файлов</kbd> <kbd>255 KB</kbd> <kbd>CSV</kbd> <kbd>JSON</kbd> <kbd>NOAA/NDBC</kbd>

[⬆ GYRE_Research · Plate Ⅷ](../README.md)

</div>

---

> Каждый байт здесь измерен, а не смоделирован: леджер 175 лет треков бури, встречи с инструментированными буями NDBC, 78-летний леджер поля давления, четыре пиковых события (BERYL, HELENE, MILTON, IDA) + тихий контроль + зимний антициклон. Архивные якоря `archive_anchor/` — протоколы пластин Ⅰ–Ⅶ для моста DNS ↔ атмосфера.

## Инвентарь

| файл | размер | роль |
|---|---:|---|
| [`archive_anchor/`](archive_anchor/) | 📁 |  |
| [`buoy_encounters.csv`](buoy_encounters.csv) | 4.4 KB | 19 встреч с буями NDBC (Track B) |
| [`buoy_series/`](buoy_series/) | 📁 |  |
| [`field_events.csv`](field_events.csv) | 1.2 KB | реестр полевых событий |
| [`field_peak_BERYL_2024.csv`](field_peak_BERYL_2024.csv) | 1.0 KB | пиковое событие: ураган BERYL 2024 |
| [`field_peak_HELENE_2024.csv`](field_peak_HELENE_2024.csv) | 1.0 KB | пиковое событие: ураган HELENE 2024 |
| [`field_peak_IDA_2021.csv`](field_peak_IDA_2021.csv) | 1.0 KB | пиковое событие: ураган IDA 2021 |
| [`field_peak_MILTON_2024.csv`](field_peak_MILTON_2024.csv) | 1.0 KB | пиковое событие: ураган MILTON 2024 |
| [`field_peak_QUIET_CONTROL_2025.csv`](field_peak_QUIET_CONTROL_2025.csv) | 1.0 KB | тихий контроль (фоновые условия) |
| [`field_peak_WINTER_ANTICYCLONE_2026.csv`](field_peak_WINTER_ANTICYCLONE_2026.csv) | 1.0 KB | зимний антициклон |
| [`ledger_175y.csv`](ledger_175y.csv) | 87.5 KB | леджер 1689 бури/323 ζ-решения, 1851–2025 (Track A2) |
| [`ledger_78y.csv`](ledger_78y.csv) | 76.7 KB | 78-летний SLP-леджер гиры (Track C) |
| [`ledger_seasons.csv`](ledger_seasons.csv) | 6.4 KB | сезонная разбивка леджера |
| [`raw_subset/`](raw_subset/) | 📁 |  |
| [`real_gyre_summary.json`](real_gyre_summary.json) | 17.1 KB | сводка всего полевого исследования |
| [`storms_bkm_table.csv`](storms_bkm_table.csv) | 55.6 KB | BKM-таблица бури (Track A) |

## Место в атласе

```mermaid
flowchart TD
    A["data/"] --> B["GYRE_Research · Plate Ⅷ"]
    B --> C["Атлас"]
```

---

<div align="center">

[⬆ GYRE_Research · Plate Ⅷ](../README.md) · [⬆⬆ Атлас](../../README.md)

</div>
