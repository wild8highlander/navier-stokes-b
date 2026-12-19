#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P35 · THE REAL GYRE — fetcher of REAL physical data (field expedition supply run).

Downloads, into work/data/raw/:
  1. HURDAT2 Atlantic best tracks 1851-2025 (NOAA NHC, public domain)
  2. IBTrACS v04r01 NA basin list (all years)  (NOAA NCEI, public domain)
  3. NDBC station metadata table (lat/lon of every buoy)
  4. NDBC historical stdmet hourly records (.txt.gz) for candidate Gulf buoys, 2021-2026
  5. NDBC realtime2 (last ~45 days, live control window)
  6. ERA5 850 hPa wind + mslp grids via the Open-Meteo archive API (CC-BY 4.0)
     for storm windows detected from REAL storm-track x buoy encounters.

Everything is real data; nothing is synthesised.
"""
import io
import gzip
import json
import math
import time
import urllib.request
from pathlib import Path

RAW = Path("/home/z/my-project/work/data/raw")
RAW.mkdir(parents=True, exist_ok=True)

UA = {"User-Agent": "phase-gyre-atlas-real-gyre/1.0 (research fetcher; contact: upstream repo)"}

def get(url, timeout=180):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def save(name, data):
    p = RAW / name
    p.write_bytes(data)
    print(f"  saved {name}: {len(data)/1e6:.2f} MB")
    return p

# ----------------------------------------------------------------- 1. HURDAT2
print("[1/6] HURDAT2 Atlantic 1851-2025 ...")
hur = get("https://www.nhc.noaa.gov/data/hurdat/hurdat2-1851-2025-092326.txt")
save("hurdat2_atlantic.txt", hur)

# ------------------------------------------------- 2. IBTrACS NA (all years)
print("[2/6] IBTrACS NA basin list v04r01 (all years) ...")
na = get("https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.NA.list.v04r01.csv")
save("ibtracs_na_all.csv", na)
l3 = get("https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.last3years.list.v04r01.csv")
save("ibtracs_last3years.csv", l3)

# ------------------------------------------------------ 3. NDBC station table
print("[3/6] NDBC station table ...")
st = get("https://www.ndbc.noaa.gov/data/stations/station_table.txt", timeout=120)
save("ndbc_station_table.txt", st)

# Parse stations inside the Gulf of Mexico / W Atlantic box
# LOCATION field format: "25.922 N 89.638 W (25&#176;55'19" N ...)"
import re as _re
LOC_RE = _re.compile(r"(\d+\.\d+)\s*([NS])\s+(\d+\.\d+)\s*([EW])")
stations = {}
for line in st.decode("latin-1").splitlines():
    if line.startswith("#") or "|" not in line:
        continue
    parts = line.split("|")
    sid = parts[0].strip()
    loc = parts[6] if len(parts) > 6 else ""
    m = LOC_RE.search(loc)
    if not m:
        continue
    lat = float(m.group(1)) * (1 if m.group(2) == "N" else -1)
    lon = float(m.group(3)) * (1 if m.group(4) == "E" else -1)
    if 18.0 <= lat <= 31.5 and -100.0 <= lon <= -74.0:
        stations[sid] = (lat, lon)
print(f"  candidate buoys in Gulf/Atlantic box: {len(stations)}")

CAND = ["42001","42002","42003","42019","42020","42035","42036","42039","42040",
        "42055","42056","42060","41009","41010","41048","41049","41008","41006",
        "42067","42068","42072","42077","42080","42084","42085","42090","42097",
        "41044","41046","41047"]
cand = {s: stations[s] for s in CAND if s in stations}
print(f"  of curated list present: {len(cand)} -> {sorted(cand)}")
(RAW / "buoy_candidates.json").write_text(json.dumps(cand, indent=1))

# --------------------------------------- 4. storm x buoy encounter detection
print("[4/6] detecting storm x buoy encounters (real geometry) ...")
import csv as _csv

def load_ibtracs(path, years):
    storms = {}
    with open(path, newline="", encoding="utf-8", errors="ignore") as fh:
        rd = _csv.DictReader(fh)
        rows = []
        for r in rd:
            if r.get("SID") in ("SID", "", None):
                continue
            rows.append(r)
    for r in rows:
        try:
            yr = int(r["SEASON"])
        except (ValueError, TypeError):
            continue
        if yr not in years:
            continue
        sid = r["SID"]
        s = storms.setdefault(sid, {"sid": sid, "season": yr, "name": r["NAME"].strip() or "(unnamed)",
                                    "basin": r["BASIN"].strip(), "points": []})
        try:
            lat = float(r["LAT"]); lon = float(r["LON"])
        except ValueError:
            continue
        def num(k):
            v = r.get(k, "")
            try:
                return float(v)
            except ValueError:
                return None
        s["points"].append({
            "iso": r["ISO_TIME"], "lat": lat, "lon": lon,
            "wind_kt": num("USA_WIND") if num("USA_WIND") is not None else num("WMO_WIND"),
            "pres_mb": num("USA_PRES") if num("USA_PRES") is not None else num("WMO_PRES"),
            "rmw_nm": num("USA_RMW"),
        })
    return storms

def haversine_nm(la1, lo1, la2, lo2):
    R = 3440.065  # nautical miles
    p1, p2 = math.radians(la1), math.radians(la2)
    dp = p2 - p1; dl = math.radians(lo2 - lo1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*R*math.asin(math.sqrt(a))

years_all = set(range(2021, 2027))
storms = load_ibtracs(RAW / "ibtracs_last3years.csv", years_all)
# Ida (2021) is before the last3years window -> pull from the NA all-year list
na_storms = load_ibtracs(RAW / "ibtracs_na_all.csv", {2021})
for sid, s in na_storms.items():
    if s["name"].upper() in ("IDA",):
        storms[sid] = s

encounters = []
for sid, s in sorted(storms.items()):
    best = None
    for p in s["points"]:
        for bid, (blat, blon) in cand.items():
            d = haversine_nm(p["lat"], p["lon"], blat, blon)
            if best is None or d < best["dist_nm"]:
                best = {"buoy": bid, "dist_nm": d, "iso": p["iso"],
                        "lat": p["lat"], "lon": p["lon"], "wind_kt": p["wind_kt"]}
    if best and best["dist_nm"] < 120:
        encounters.append({"storm": s["name"], "sid": sid, "season": s["season"],
                           "buoy": best["buoy"], "min_dist_nm": round(best["dist_nm"], 1),
                           "closest_fix": best["iso"], "wind_kt_at_closest": best["wind_kt"]})
print(json.dumps(encounters, indent=1, ensure_ascii=False))
(RAW / "encounters.json").write_text(json.dumps(encounters, indent=1))

# ---------------------------------------------- 5. NDBC buoy historical files
print("[5/6] NDBC historical stdmet files ...")
wanted = {}
for e in encounters:
    yr = int(e["closest_fix"][:4])
    wanted.setdefault(e["buoy"], set()).add(yr)
# a couple of extra quiet-year controls
for b in ("42001", "42036"):
    if b in cand:
        wanted.setdefault(b, set()).add(2021)
        wanted.setdefault(b, set()).add(2023)
for bid, yrs in sorted(wanted.items()):
    for yr in sorted(yrs):
        name = f"{bid}h{yr}.txt.gz"
        url = f"https://www.ndbc.noaa.gov/data/historical/stdmet/{name}"
        try:
            data = get(url)
            save(name, data)
        except Exception as ex:
            print(f"  MISS {name}: {ex}")
        time.sleep(0.4)

# live control window (current ~45 days) for four flagship buoys
print("  live realtime2 (45-day control) ...")
for bid in ("42001", "42036", "42056", "41048"):
    if bid in cand:
        try:
            data = get(f"https://www.ndbc.noaa.gov/data/realtime2/{bid}.txt")
            save(f"{bid}_realtime2.txt", data)
        except Exception as ex:
            print(f"  MISS realtime2 {bid}: {ex}")
        time.sleep(0.4)

# ---------------------------------------------------- 6. NCEP/NCAR R1 SLP fields
# (real gridded pressure; 4x-daily analyses per year + monthly means 1948-2026)
print("[6/6] NCEP/NCAR Reanalysis-1 SLP fields (downloads.psl.noaa.gov) ...")
PSL = "https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface/"
for name in ("slp.2024.nc", "slp.2025.nc", "slp.2026.nc", "slp.mon.mean.nc"):
    out = RAW / name
    if out.exists() and out.stat().st_size > 1e6:
        print(f"  {name}: already present ({out.stat().st_size/1e6:.1f} MB)")
        continue
    print(f"  downloading {name} ...")
    try:
        data = get(PSL + name, timeout=590)
        save(name, data)
    except Exception as ex:
        print(f"    MISS {name}: {ex}")

(RAW / "era5_windows.json").unlink(missing_ok=True)
print("\nFETCH DONE. Raw inventory:")
for p in sorted(RAW.iterdir()):
    print(f"  {p.name:44s} {p.stat().st_size/1e6:8.2f} MB")
