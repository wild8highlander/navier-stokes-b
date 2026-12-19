# DATA_SOURCES — every real dataset behind P35 · THE REAL GYRE

Everything in this package is computed from **measured / archived physical data**.
This page lists every source, the exact file, the fetch URL, and the licence.
Data-integrity SHA-256 for every consumed file: `results/real-gyre.protocol.json`.

---

## EN

| # | dataset | file in `data/raw/` | source URL | licence / citation |
|---|---|---|---|---|
| 1 | **IBTrACS v04r01** best tracks, seasons 2024–2026 (global) | `ibtracs_last3years.csv` | `https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.last3years.list.v04r01.csv` | NOAA/NCEI, public domain. Knapp, Kruk, Levinson, Diamond & Neumann (2010), *BAMS* 91, 363 |
| 2 | **IBTrACS v04r01**, NA basin, all years (for IDA 2021) | `ibtracs_na_all.csv` | `.../access/csv/ibtracs.NA.list.v04r01.csv` | same |
| 3 | **HURDAT2** Atlantic 1851–2025 | `hurdat2_atlantic.txt` | `https://www.nhc.noaa.gov/data/hurdat/hurdat2-1851-2025-092326.txt` | NOAA/NHC, public domain. Landsea & Franklin (2013), *JPO* 43, 873 |
| 4 | **NDBC station metadata** | `ndbc_station_table.txt` | `https://www.ndbc.noaa.gov/data/stations/station_table.txt` | NOAA/NDBC, public domain |
| 5 | **NDBC stdmet buoy records** (10 encounters + live control) | `<id>h<year>.txt.gz`, `<id>_realtime2.txt` | `https://www.ndbc.noaa.gov/data/historical/stdmet/…`, `https://www.ndbc.noaa.gov/data/realtime2/<id>.txt` | NOAA/NDBC, public domain |
| 6 | **NCEP/NCAR Reanalysis-1 SLP**, 4×daily 2021/2024/2025/2026 | `slp.2021.nc` … `slp.2026.nc` | `https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface/slp.<year>.nc` | NOAA/PSL, public domain. Kalnay et al. (1996), *BAMS* 77, 437 |
| 7 | **NCEP/NCAR Reanalysis-1 SLP**, monthly means 1948–2026 | `slp.mon.mean.nc` | `https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.derived/surface/slp.mon.mean.nc` | same |

### The 19 real storm × buoy encounters (auto-detected geometry)

IDA 2021×42084 (waves-only), ARLENE 2023×42003, HAROLD 2023×42020, IDALIA 2023×42036,
OPHELIA 2023×41006, ALBERTO 2024×42055, BERYL 2024×42056, DEBBY 2024×42036,
FRANCINE 2024×42055, UNNAMED 2024×41006, HELENE 2024×42056, MILTON 2024×41009,
RAFAEL 2024×42001, CHANTAL 2025×41010, IMELDA 2025×41006, ARTHUR 2026×42035,
BERTHA 2026×42097, EDOUARD 2026×42040, ISAIAS 2026×42055.

Encounter = minimum storm-track-to-buoy distance ≤ 120 nautical miles (Haversine,
real coordinates from the NDBC station table and IBTrACS positions). Detection
logic: `src/fetch_realdata.py` §4.

### Archive anchors (carried, not recomputed)

| file | origin |
|---|---|
| `data/archive_anchor/proj-lamb-delta.protocol.json` | P33EN pinned protocol |
| `data/archive_anchor/creative-atlas-p34en.protocol.json` | P34EN pinned protocol |
| `data/archive_anchor/bkm_unified_results.json` | the v2-pulsed BKM unification registry |
| `data/archive_anchor/cyclone_dns_summary.json` | the cyclone/anticyclone DNS lab (incl. published empirical anchors) |

### What is NOT in the package

The full raw directory (~150 MB: IBTrACS all-years, buoy archives, netCDF SLP
fields) is **not** shipped in the repository; `src/fetch_realdata.py` re-downloads
all of it from the URLs above (all stable, key-less, public). The package ships
`data/raw_subset/hurdat2_atlantic.txt` (7 MB) so Track A2 reproduces offline, plus
all processed tables and the buoy hourly series of the 10 usable encounters.

---

## RU

Всё в этом пакете вычислено из **измеренных / архивных физических данных**.
Здесь перечислены все источники, точные файлы, URL загрузки и лицензии.
SHA-256 каждого потреблённого файла — в `results/real-gyre.protocol.json`.

| # | набор данных | файл в `data/raw/` | источник | лицензия / цитирование |
|---|---|---|---|---|
| 1 | **IBTrACS v04r01** лучшие треки, сезоны 2024–2026 (весь мир) | `ibtracs_last3years.csv` | см. EN-таблицу, строка 1 | NOAA/NCEI, public domain |
| 2 | **IBTrACS v04r01**, бассейн NA, все годы (для IDA 2021) | `ibtracs_na_all.csv` | строка 2 | то же |
| 3 | **HURDAT2** Атлантика 1851–2025 | `hurdat2_atlantic.txt` | строка 3 | NOAA/NHC, public domain |
| 4 | **метаданные станций NDBC** | `ndbc_station_table.txt` | строка 4 | NOAA/NDBC, public domain |
| 5 | **записи буёв NDBC** (10 встреч + живой контроль) | `<id>h<год>.txt.gz`, `<id>_realtime2.txt` | строка 5 | NOAA/NDBC, public domain |
| 6 | **NCEP/NCAR Reanalysis-1 SLP**, 4×сутки 2021/2024/2025/2026 | `slp.2021.nc` … `slp.2026.nc` | строка 6 | NOAA/PSL, public domain |
| 7 | **NCEP/NCAR Reanalysis-1 SLP**, месячные 1948–2026 | `slp.mon.mean.nc` | строка 7 | то же |

19 реальных встреч «шторм × буй» найдены автоматически: минимальное расстояние
трек↔буй ≤ 120 морских миль (гаверсинус, реальные координаты из таблицы станций
NDBC и позиций IBTrACS). Логика: `src/fetch_realdata.py` §4.

Архивные якоря (перенесены, не пересчитаны): P33EN, P34EN, реестр BKM v2-pulsed,
сводка циклонной DNS-лаборатории — в `data/archive_anchor/`.

Полный сырой каталог (~150 МБ) в репозиторий не входит; `src/fetch_realdata.py`
скачивает его заново со стабильных публичных URL. В пакете едут HURDAT2 целиком
(трек A2 офлайн), все обработанные таблицы и часовые ряды буёв для 10 пригодных встреч.

---

<div align="center">
<sub><b>P35 · THE REAL GYRE</b> — no synthetic field was harmed in the making of this atlas.</sub>
</div>
