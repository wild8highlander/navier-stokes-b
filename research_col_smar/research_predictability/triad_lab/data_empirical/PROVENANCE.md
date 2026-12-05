# PROVENANCE -- эмпирические данные triad_lab v1.0.0-unified

Каждый файл кэша: источник, URL, дата выгрузки. Кэш коммитится;
гейты E01..E06 читают ТОЛЬКО кэш (детерминизм прогонов). Обновление:
`python3 fetch_empirical.py` (перепишет кэш и этот файл).

| файл | URL | описание | выгружено |
|---|---|---|---|
| ncep2025_uv.npz | https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.dailyavgs/pressure/uwnd.2025.nc (и vwnd) | NCEP/NCAR Reanalysis 1, daily averages, levels 850/500/250 hPa, box 30-80N 20W-70E, 2025 | 2026-12-05 |
| ibtracs_atl_2022_2024.csv | https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r00/access/csv/ibtracs.last3years.list.v04r00.csv | IBTrACS v04r00, basin NA, seasons 2022-2024, 10 columns | 2026-12-05 |
| icon_ensemble_20261205.json | https://ensemble-api.open-meteo.com/v1/ensemble (models=icon_seamless, past_days=3, forecast_days=5) | ICON-EPS: 39 members x 192 h x 2 points (44.22N 43.08E, 45.03N 39.05E), temperature_2m, wind_speed_10m | 2026-12-05 |
| era5_truth_20261205.json | https://archive-api.open-meteo.com/v1/archive (ERA5) | ERA5 truth: hourly temperature_2m, 2026-11-28..12-04, same 2 points | 2026-12-05 |
