<div align="center">

# 🌍 data_empirical/ — кэш РЕАЛЬНЫХ данных лаборатории

### **NCEP/NCAR Reanalysis 1 · ICON-EPS + ERA5 · IBTrACS v04r00 — зафиксировано, коммитится, детерминировано**

[![данных](https://img.shields.io/badge/файлов_кэша-4-0969DA?style=flat-square)](#-состав-кэша)
[![provenance](https://img.shields.io/badge/PROVENANCE-каждый_файл_с_URL-3FB950?style=flat-square)](#-provenance)
[![правило](https://img.shields.io/badge/гейты_читают_ТОЛЬКО_кэш-не_сеть-CF222E?style=flat-square)](#rules)

[⬅ README лаборатории](../README.md) · [📦 пакет](../triad_lab/README.md)

</div>

---

<a id="composition"></a>

## 📦 Состав кэша

| файл | размер | источник | описание | выгружено |
|---|---|---|---|---|
| [ncep2025_uv.npz](ncep2025_uv.npz) | 3.9 МБ | https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.dailyavgs/pressure/uwnd.2025.nc (и vwnd) | **NCEP/NCAR Reanalysis 1**, daily averages, уровни **850/500/250 гПа**, бокс **30–80N, 20W–70E**, 2025 год | 2026-12-05 |
| [ibtracs_atl_2022_2024.csv](ibtracs_atl_2022_2024.csv) | 172 КБ | https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r00/access/csv/ibtracs.last3years.list.v04r00.csv | **IBTrACS v04r00**, бассейн NA, сезоны 2022–2024, 10 колонок | 2026-12-05 |
| [icon_ensemble_20261205.json](icon_ensemble_20261205.json) | 158 КБ | https://ensemble-api.open-meteo.com/v1/ensemble (models=icon_seamless, past_days=3, forecast_days=5) | **ICON-EPS**: 39 членов × 192 ч × 2 точки (44.22N 43.08E, 45.03N 39.05E), temperature_2m, wind_speed_10m | 2026-12-05 |
| [era5_truth_20261205.json](era5_truth_20261205.json) | 10 КБ | https://archive-api.open-meteo.com/v1/archive (ERA5) | **истина ERA5**: hourly temperature_2m, 2026-11-28..12-04, те же 2 точки | 2026-12-05 |
| [PROVENANCE.md](PROVENANCE.md) | 1.4 КБ | — | машинно-генерируемый реестр «файл → URL → описание → дата» (переписывается `fetch_empirical.py`) | 2026-12-05 |

---

<a id="schemas"></a>

## 🧬 Схемы данных

### `ncep2025_uv.npz` (numpy-архив)

| ключ | форма | тип | смысл |
|---|---|---|---|
| `days` | (365,) | int32 | день года (1..365) — индексация дат 2025 года |
| `lat` | (21,) | float64 | широты бокса по возрастанию (30…80, шаг 2.5°) |
| `lon` | (37,) | float64 | долготы бокса по возрастанию (−20…70, шаг 2.5°, сдвинуты в ±180) |
| `u850, v850` | (365, 21, 37) | float32 | ветер м/с на 850 гПа |
| `u500, v500` | (365, 21, 37) | float32 | ветер м/с на 500 гПа |
| `u250, v250` | (365, 21, 37) | float32 | ветер м/с на 250 гПа |

Индекс уровня в исходном netCDF: `{850: 2, 500: 5, 250: 8}` (последовательность уровней
NCEP: 1000, 925, 850, 700, 600, 500, 400, 300, 250, …). Долготы сдвинуты из 0..360 в
−180..180 и отсортированы; широты переведены к возрастанию.

### `ibtracs_atl_2022_2024.csv`

Колонки (после сжатия исходного last-3-years CSV): `SID, SEASON, BASIN, ISO_TIME, LAT,
LON, DIST2LAND, USA_STATUS, USA_WIND, USA_PRES`. Фильтр при сжатии: BASIN == NA,
SEASON ∈ {2022, 2023, 2024}. Используется гейтами E05 (климатология: подсчёт уникальных
SID в боксе 30–20N, 98–85W — Мексиканский залив) и E06 (метки USA_STATUS ∈ {TD, TS, HU}).

⚠️ Первая строка исходного IBTrACS-файла содержит единицы измерения; `csv.DictReader`
съедает её как запись — оба конвейера фильтруют такие строки явно (см. `empirical.py`).

### `icon_ensemble_20261205.json` + `era5_truth_20261205.json`

Формат ответов open-meteo: `{"hourly": {"time": [...], "temperature_2m": [...],
"member_01": [...], …, "member_39": [...]}}`. Конвейер E04 (в `empirical.real_ensemble_stats`):
истина берётся по часам ERA5 за окно past_days, разрез по суткам — случай считается
только если все 24 часа присутствуют и у истины, и у всех 39 членов; среднесуточные
значения образуют один случай «ансамбль против истины».

---

<a id="rules"></a>

## 📏 Правила кэша (дисциплина детерминизма)

1. **Кэш коммитится.** Гейты E01–E06 читают только кэш, никогда сеть — прогон
   воспроизводим на любой машине без интернета.
2. **Каждая выгрузка фиксируется** в [PROVENANCE.md](PROVENANCE.md): файл, URL, описание,
   дата. Файл генерируется `fetch_empirical.py` — руками не править.
3. **Без кэша — честный SKIP.** Гейт печатает причину и подсказку
   `python3 fetch_empirical.py` (см. RESUME_HINTS в `triad_lab/sessions.py`).
4. **Обновление кэша = новый session-прогон.** После переписывания кэша запустите
   `python3 run_lab.py --self-test --note "cache refresh"` — diff сессий покажет,
   что изменилось в измерениях E01–E06.
5. **Только добавление/переписывание целиком.** Не править кэш построчно: детерминизм
   прогонов держится на байтовой неизменности файлов.

---

<a id="fetch"></a>

## 🛠 Как обновить кэш: fetch_empirical.py

```bash
# 0. подготовить сырые файлы (по умолчанию ./raw или ~/work_ns/empirical_raw):
#    uwnd.2025.nc + vwnd.2025.nc   (~155/159 МБ, HDF5)  — NCEP R1
#    ibtracs.last3years.list.v04r00.csv                — IBTrACS
#    icon_ensemble_YYYYMMDD.json / era5_truth_YYYYMMDD.json — open-meteo

python3 fetch_empirical.py [RAW_DIR] [OUT_DIR]
```

| шаг скрипта | что делает | что пишет |
|---|---|---|
| `extract_ncep()` | h5py → нарезка бокса → сжатие | `ncep2025_uv.npz` (~3.9 МБ вместо 300+ МБ) |
| `compact_ibtracs()` | фильтр NA/2022–2024 → 10 колонок | `ibtracs_atl_2022_2024.csv` |
| `copy_json(...)` × 2 | снимки open-meteo как есть | `icon_ensemble_*.json`, `era5_truth_*.json` |
| `write_provenance()` | реестр выгрузок | `PROVENANCE.md` |

Зависимости скрипта: `numpy`, `h5py` (только для NCEP). Гейты лаборатории — только `numpy`.

---

<a id="provenance"></a>

## 📜 PROVENANCE

Полный текущий реестр — [PROVENANCE.md](PROVENANCE.md). Сводка:

```text
ncep2025_uv.npz             NOAA PSL, uwnd/vwnd.2025.nc          2026-12-05
ibtracs_atl_2022_2024.csv   NOAA NCEI, IBTrACS v04r00 last-3y    2026-12-05
icon_ensemble_20261205.json open-meteo ensemble API (ICON-EPS)   2026-12-05
era5_truth_20261205.json    open-meteo archive API (ERA5)        2026-12-05
```

Какие гейты от каких файлов зависят:

```mermaid
flowchart LR
    NPZ["ncep2025_uv.npz"] --> E01["E01 реальная триада"]
    NPZ --> E02["E02 реальная стопка"]
    NPZ --> E03["E03 реальная качка"]
    ENS["icon_ensemble_*.json"] & TRU["era5_truth_*.json"] --> E04["E04 ансамбль vs ERA5"]
    CSV["ibtracs_atl_2022_2024.csv"] --> E05["E05 климатология → p*"]
    CSV --> E06["E06 метки TD/TS/HU"]
    E01 & E02 & E03 & E04 & E05 & E06 --> GATES["gates.run_all"]
```

<div align="center">

**4 файла кэша · 4 источника · 0 сетевых вызовов в прогонах**

[⬅ README лаборатории](../README.md) · [📦 пакет](../triad_lab/README.md) · [🗂 sessions](../sessions/README.md)

</div>
