#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fetch_data.py -- загрузка ЭМПИРИЧЕСКИХ полей реанализа NCEP/NCAR Reanalysis-2.

Источник: NOAA PSL (https://psl.noaa.gov/thredds/ncss/...), уровни давления,
сетка 2.5 град, 4 среза в сутки. Реальные поля ветра u/v -- никаких
синтетических архивов: это та же дисциплина "заявить до прогона", только
данные теперь наблюдательные.

Сервер NCSS игнорирует фильтр уровней (возвращает все 17), поэтому скрипт
скачивает вырезку по времени/региону и сразу сжимает её до трёх рабочих
уровней 850/500/250 гПа. В репозиторий попадают ТОЛЬКО сжатые файлы
(~3-4 МБ каждый): data/empirical/uwnd_subset.nc, data/empirical/vwnd_subset.nc.

По умолчанию: Европа (25-80 с.ш., 30 з.д.-75 в.д.), осень 2023
(2023-09-01 .. 2023-12-31) -- сезон активного циклогенеза.

Запуск:
    python3 fetch_data.py                       # стандартная вырезка (сезон-окно по умолчанию)
    python3 fetch_data.py --start 2023-09-01 --end 2023-12-31 \
             --north 80 --south 25 --west -30 --east 75 --outdir data/empirical

Требуется netCDF4 (pip install netCDF4); без него скрипт честно отказывает.
"""
from __future__ import annotations

import argparse
import os
import sys
import urllib.request

BASE = ("https://psl.noaa.gov/thredds/ncss/grid/Datasets/"
        "ncep.reanalysis2/pressure/{var}.{year}.nc")
WORK_LEVELS = (850.0, 500.0, 250.0)

DEFAULT = dict(start="2023-09-01", end="2023-12-31",
               north=80, south=25, west=-30, east=75,
               outdir=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "data", "empirical"))


def _ncss_url(var: str, year: int, p: dict) -> str:
    start, end = p["start"], p["end"]
    return (BASE.format(var=var, year=year)
            + f"?var={var}&north={p['north']}&south={p['south']}"
            + f"&west={p['west']}&east={p['east']}"
            + f"&time_start={start}T00:00:00Z&time_end={end}T18:00:00Z"
            + "&accept=netcdf")


def _months(p: dict) -> list:
    """Разбивает окно на месячные интервалы (надёжные для NCSS: ~5 МБ каждый)."""
    from datetime import date
    d0 = date.fromisoformat(p["start"][:10])
    d1 = date.fromisoformat(p["end"][:10])
    out = []
    cur = d0
    while cur <= d1:
        if cur.month == 12:
            nxt = date(cur.year + 1, 1, 1)
        else:
            nxt = date(cur.year, cur.month + 1, 1)
        lo, hi = max(cur, d0), min(nxt.replace(day=1) - _one_day(), d1)
        if lo <= hi:
            out.append((f"{lo.isoformat()}T00:00:00Z", f"{hi.isoformat()}T18:00:00Z",
                        lo.year))
        cur = nxt
    return out


def _one_day():
    from datetime import timedelta
    return timedelta(days=1)


def download_var(var: str, p: dict, tmpdir: str) -> list:
    """Скачивает месячные NCSS-вырезки переменной var (с повторами при обрыве)."""
    import time as _time
    os.makedirs(tmpdir, exist_ok=True)
    out = []
    for i, (t0, t1, year) in enumerate(_months(p)):
        url = BASE.format(var=var, year=year) + f"?var={var}" \
            + f"&north={p['north']}&south={p['south']}" \
            + f"&west={p['west']}&east={p['east']}" \
            + f"&time_start={t0}&time_end={t1}&accept=netcdf"
        dest = os.path.join(tmpdir, f"{var}_{year}_{i:02d}.nc")
        if os.path.isfile(dest) and os.path.getsize(dest) > 0:
            print(f"  [fetch] {var} {t0[:10]}..{t1[:10]}: уже скачано, пропускаю")
            out.append(dest)
            continue
        print(f"  [fetch] {var} {t0[:10]}..{t1[:10]} ...", end="", flush=True)
        attempt = 0
        while True:
            attempt += 1
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "triad_lab/0.3"})
                chunks = []
                with urllib.request.urlopen(req, timeout=300) as r:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        chunks.append(b)
                with open(dest, "wb") as fh:
                    for b in chunks:
                        fh.write(b)
                break
            except urllib.error.HTTPError as e:
                if e.code in (429, 502, 503) and attempt < 6:
                    wait = 30 * attempt                      # THREDDS: лимит частоты
                    print(f" HTTP {e.code}, пауза {wait} c (повтор {attempt}/6) ...",
                          end="", flush=True)
                    _time.sleep(wait)
                    continue
                raise
            except Exception as e:
                if attempt >= 5:
                    raise
                print(f" обрыв ({e.__class__.__name__}), повтор {attempt}/5 ...", end="",
                      flush=True)
                _time.sleep(5 * attempt)
        print(f" {os.path.getsize(dest) / 1e6:.1f} МБ")
        _time.sleep(6)                                        # вежливая пауза между блоками
        out.append(dest)
    return out


def compress(paths: list, var: str, outdir: str) -> str:
    """Сжимает скачанные месячные файлы до рабочих уровней; конкатенирует по времени."""
    import netCDF4
    import numpy as np
    os.makedirs(outdir, exist_ok=True)
    dest = os.path.join(outdir, f"{var}_subset.nc")
    data, times, latlon = [], [], None
    for path in paths:
        src = netCDF4.Dataset(path)
        levs = np.asarray(src.variables["level"][:], float)
        idx = [int(np.argmin(np.abs(levs - L))) for L in WORK_LEVELS]
        data.append(np.asarray(src.variables[var][:], dtype="f4")[:, idx])
        times.append(np.asarray(src.variables["time"][:], dtype="f8"))
        if latlon is None:
            latlon = (np.asarray(src.variables["lat"][:], dtype="f4"),
                      np.asarray(src.variables["lon"][:], dtype="f4"),
                      src.variables["time"].units,
                      getattr(src.variables["time"], "calendar", "standard"))
        src.close()
    u_arr = np.concatenate(data, axis=0)
    t_arr = np.concatenate(times)
    lat, lon, t_units, t_cal = latlon
    out = netCDF4.Dataset(dest, "w", format="NETCDF4_CLASSIC")
    out.createDimension("time", None)
    out.createDimension("level", len(WORK_LEVELS))
    out.createDimension("lat", len(lat))
    out.createDimension("lon", len(lon))
    ov = out.createVariable(var, "f4", ("time", "level", "lat", "lon"),
                            zlib=True, complevel=4)
    ol = out.createVariable("level", "f4", ("level",))
    ol[:] = np.array(WORK_LEVELS, dtype="f4")
    ot = out.createVariable("time", "f8", ("time",))
    ot[:] = t_arr
    ot.units = t_units
    ot.calendar = t_cal
    ola = out.createVariable("lat", "f4", ("lat",))
    ola[:] = lat
    ola.units = "degrees_north"
    olo = out.createVariable("lon", "f4", ("lon",))
    olo[:] = lon
    olo.units = "degrees_east"
    ov[:] = u_arr
    out.description = (f"NCEP/NCAR R2 {var} subset 850/500/250 hPa, "
                       "empirical input for triad_lab gates E01..E06 (see fetch_data.py)")
    out.close()
    mb = os.path.getsize(dest) / 1e6
    print(f"  [compress] {var}: уровни {WORK_LEVELS}, nt={u_arr.shape[0]} -> "
          f"{dest} ({mb:.1f} МБ)")
    return dest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", default=DEFAULT["start"])
    ap.add_argument("--end", default=DEFAULT["end"])
    ap.add_argument("--north", type=float, default=DEFAULT["north"])
    ap.add_argument("--south", type=float, default=DEFAULT["south"])
    ap.add_argument("--west", type=float, default=DEFAULT["west"])
    ap.add_argument("--east", type=float, default=DEFAULT["east"])
    ap.add_argument("--outdir", default=DEFAULT["outdir"])
    ap.add_argument("--tmpdir", default=None, help="куда класть сырые вырезки (по умолчанию: системный tmp)")
    a = ap.parse_args(argv)
    p = dict(start=a.start, end=a.end, north=a.north, south=a.south,
             west=a.west, east=a.east)
    print(f"эмпирическая вырезка: {p['start']} .. {p['end']}, "
          f"регион {p['north']}/{p['south']}/{p['west']}/{p['east']} (N/S/W/E)")
    try:
        import netCDF4  # noqa: F401
    except Exception:
        print("FAIL: нужен netCDF4 (pip install netCDF4) -- зависимости недоступны, "
              "гейты E01..E06 получат честный SKIP")
        return 1
    import tempfile
    tmp = a.tmpdir or os.path.join(tempfile.gettempdir(), "triad_lab_fetch")
    for var in ("uwnd", "vwnd"):
        paths = download_var(var, p, tmp)
        compress(paths, var, a.outdir)
    print("готово: data/empirical/{uwnd,vwnd}_subset.nc; "
          "гейты E01..E06 теперь берут ЭМПИРИКУ (triad_lab.empirical)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
