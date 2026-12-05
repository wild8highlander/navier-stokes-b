#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fetch_empirical.py -- наполнить кэш ЭМПИРИЧЕСКИХ данных triad_lab v1.0.0-unified.

Запуск:  python3 fetch_empirical.py [raw_dir] [out_dir]
По умолчанию raw_dir = /home/z/my-project/work_ns/empirical_raw (или ./raw),
out_dir = triad_lab/data_empirical.

Источники (каждая выгрузка фиксируется в PROVENANCE.md):
  1. NCEP/NCAR Reanalysis 1, дневные средние 2025, уровни 850/500/250 гПа,
     бокс 30..80N, -20..70E  (uwnd/vwnd, ~155/159 MB, HDF5 -> компактный npz);
  2. IBTrACS v04r00 last-3-years CSV -> компактный CSV по Северной Атлантике;
  3. ICON-EPS ансамбль (ensemble-api.open-meteo.com, 39 членов) + истина ERA5
     (archive-api.open-meteo.com) -- JSON-снимки 2026-12-05.

Кэш ДОЛЖЕН коммититься: гейты E01..E06 читают его, а не сеть (детерминизм).
"""
import csv
import json
import os
import shutil
import sys

import numpy as np

RAW = sys.argv[1] if len(sys.argv) > 1 else "/home/z/my-project/work_ns/empirical_raw"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data_empirical")
os.makedirs(OUT, exist_ok=True)

LAT0, LAT1 = 30.0, 80.0
LON0, LON1 = -20.0, 70.0
LEVEL_IDX = {"850": 2, "500": 5, "250": 8}      # уровни NCEP: [1000,925,850,700,600,500,400,300,250,...]

provenance = []


def extract_ncep():
    import h5py
    import datetime as dt
    src_u = os.path.join(RAW, "uwnd.2025.nc")
    src_v = os.path.join(RAW, "vwnd.2025.nc")
    if not (os.path.isfile(src_u) and os.path.isfile(src_v)):
        print("SKIP ncep: нет сырых файлов (скачайте uwnd/vwnd.2025.nc)")
        return False
    fu = h5py.File(src_u, "r")
    fv = h5py.File(src_v, "r")
    lat_all = fu["lat"][:]                          # 90..-90
    lon_all = fu["lon"][:]                          # 0..357.5
    lat_m = (lat_all >= LAT0 - 1e-9) & (lat_all <= LAT1 + 1e-9)
    lat_box = lat_all[lat_m][::-1]                  # возрастание
    lon_shift = ((lon_all + 180.0) % 360.0) - 180.0
    order = np.argsort(lon_shift)
    lon_sorted = lon_shift[order]
    lon_m = (lon_sorted >= LON0 - 1e-9) & (lon_sorted <= LON1 + 1e-9)
    lon_box = lon_sorted[lon_m]
    times = fu["time"][:]
    t0 = dt.datetime(1800, 1, 1)
    dates = [t0 + dt.timedelta(hours=float(h)) for h in times]
    days = np.array([d.timetuple().tm_yday for d in dates], dtype=np.int32)
    assert dates[0].year == 2025 and dates[0].month == 1, dates[0]
    out = {}
    for var, fh in (("u", fu), ("v", fv)):
        arr = fh[f"{var}wnd"]
        for lv, idx in LEVEL_IDX.items():
            sl = np.asarray(arr[:, idx, :, :], dtype=np.float32)   # (day, lat, lon)
            sl = sl[:, np.where(lat_m)[0][::-1], :]                # lat по возрастанию
            sl = sl[:, :, order]                                   # lon сдвинут и отсортирован
            sl = sl[:, :, lon_m]                                   # бокс
            out[f"{var}{lv}"] = np.ascontiguousarray(sl, dtype=np.float32)
    fu.close(); fv.close()
    path = os.path.join(OUT, "ncep2025_uv.npz")
    np.savez_compressed(path, days=days, lat=lat_box.astype(np.float64),
                        lon=lon_box.astype(np.float64), **out)
    mb = os.path.getsize(path) / 1e6
    print(f"OK ncep: {path} ({mb:.1f} MB), {len(days)} дней, "
          f"lat {lat_box[0]}..{lat_box[-1]}, lon {lon_box[0]}..{lon_box[-1]}")
    provenance.append(("ncep2025_uv.npz",
                       "https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.dailyavgs/pressure/uwnd.2025.nc (и vwnd)",
                       "NCEP/NCAR Reanalysis 1, daily averages, levels 850/500/250 hPa, box 30-80N 20W-70E, 2025"))
    return True


def compact_ibtracs():
    src = os.path.join(RAW, "ibtracs_last3years.csv")
    if not os.path.isfile(src):
        print("SKIP ibtracs: нет сырого CSV")
        return False
    keep = ["SID", "SEASON", "BASIN", "ISO_TIME", "LAT", "LON",
            "DIST2LAND", "USA_STATUS", "USA_WIND", "USA_PRES"]
    dst = os.path.join(OUT, "ibtracs_atl_2022_2024.csv")
    n = 0
    with open(src, encoding="utf-8", newline="") as fi, \
         open(dst, "w", encoding="utf-8", newline="") as fo:
        rd = csv.DictReader(fi)
        wr = csv.DictWriter(fo, fieldnames=keep)
        wr.writeheader()
        for row in rd:
            try:
                if row["BASIN"].strip() != "NA":
                    continue
                if int(row["SEASON"]) not in (2022, 2023, 2024):
                    continue
                wr.writerow({k: row[k].strip() for k in keep})
                n += 1
            except (ValueError, KeyError, TypeError):
                continue
    print(f"OK ibtracs: {dst} ({n} строк Северной Атлантики, сезоны 2022-2024)")
    provenance.append(("ibtracs_atl_2022_2024.csv",
                       "https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r00/access/csv/ibtracs.last3years.list.v04r00.csv",
                       "IBTrACS v04r00, basin NA, seasons 2022-2024, 10 columns"))
    return True


def copy_json(src_name, dst_name, url, note):
    src = os.path.join(RAW, src_name)
    if not os.path.isfile(src):
        print(f"SKIP {src_name}: нет файла")
        return False
    shutil.copyfile(src, os.path.join(OUT, dst_name))
    print(f"OK {dst_name}")
    provenance.append((dst_name, url, note))
    return True


def write_provenance():
    lines = [
        "# PROVENANCE -- эмпирические данные triad_lab v1.0.0-unified",
        "",
        "Каждый файл кэша: источник, URL, дата выгрузки. Кэш коммитится;",
        "гейты E01..E06 читают ТОЛЬКО кэш (детерминизм прогонов). Обновление:",
        "`python3 fetch_empirical.py` (перепишет кэш и этот файл).",
        "",
        "| файл | URL | описание | выгружено |",
        "|---|---|---|---|",
    ]
    for name, url, note in provenance:
        lines.append(f"| {name} | {url} | {note} | 2026-12-05 |")
    with open(os.path.join(OUT, "PROVENANCE.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("OK PROVENANCE.md")


if __name__ == "__main__":
    extract_ncep()
    compact_ibtracs()
    copy_json("icon_ensemble_20261205.json", "icon_ensemble_20261205.json",
              "https://ensemble-api.open-meteo.com/v1/ensemble (models=icon_seamless, past_days=3, forecast_days=5)",
              "ICON-EPS: 39 members x 192 h x 2 points (44.22N 43.08E, 45.03N 39.05E), temperature_2m, wind_speed_10m")
    copy_json("era5_truth_20261205.json", "era5_truth_20261205.json",
              "https://archive-api.open-meteo.com/v1/archive (ERA5)",
              "ERA5 truth: hourly temperature_2m, 2026-11-28..12-04, same 2 points")
    write_provenance()
