#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P35 · THE REAL GYRE — run all real-data tracks and write package tables."""
from __future__ import annotations

import json
import math
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import real_gyre as rg  # noqa: E402

PKG = Path(__file__).resolve().parent.parent
DATA = PKG / "data"
SERIES = DATA / "buoy_series"
ANCHOR = DATA / "archive_anchor"
for d in (DATA, SERIES, ANCHOR):
    d.mkdir(parents=True, exist_ok=True)

summary: dict = {"constants": {
    "b": rg.B_CONST, "theta_b_rad": rg.THETA_B_RAD, "theta_b_deg": rg.THETA_B_DEG}}

# ---------------------------------------------------------------- Track A
print("== TRACK A · IBTrACS storm atlas (2024-2026, global) ==")
storms = rg.load_ibtracs(rg.RAW / "ibtracs_last3years.csv", seasons=(2024, 2025, 2026))
print(f"  storms in window: {len(storms)}")
rows = []
for s in storms:
    m = rg.storm_bkm_metrics(s)
    if m:
        rows.append(m)
print(f"  storms with wind fixes: {len(rows)}")
with open(DATA / "storms_bkm_table.csv", "w", newline="", encoding="utf-8") as fh:
    wtr = csv_w = __import__("csv").DictWriter(fh, fieldnames=list(rows[0].keys()))
    wtr.writeheader()
    for r in rows:
        wtr.writerow(r)

zNH = [r["zeta_mean_s1"] for r in rows if r.get("hemisphere") == "NH"]
zSH = [r["zeta_mean_s1"] for r in rows if r.get("hemisphere") == "SH"]
# ζ_max = 2V/R is a magnitude by construction; the handedness (cyclonic sense)
# is fixed by the hemisphere of each track. The honest consistency check is
# that every storm with ζ gets a defined hemisphere.
n_hemi = sum(1 for r in rows if r.get("hemisphere"))
sign_consistent = n_hemi == sum(1 for r in rows if "zeta_mean_s1" in r)
A_hemis = float(np.mean(zNH) / abs(np.mean(zSH))) if zSH and zNH else None
top = sorted([r for r in rows if "I_BKM_storm_s1h" in r],
             key=lambda r: -r["I_BKM_storm_s1h"])[:15]
phase_lags = [abs(r["dphi_phase_h"]) for r in rows if "dphi_phase_h" in r]
# RI slope ratio: mean |d zeta/dt| during RI steps vs other steps, median over storms
ri_ratios = []
for s in storms:
    fs = [f for f in s["fixes"] if f["wind_kt"] and f["rmw_nm"] and f["rmw_nm"] > 0]
    if len(fs) < 8:
        continue
    ts = [rg.parse_iso(f["iso"]) for f in fs]
    t_h = np.array([(t - ts[0]).total_seconds() / 3600 for t in ts])
    z = np.array([2 * f["wind_kt"] * rg.KT_TO_MS / (f["rmw_nm"] * rg.NM_TO_M) for f in fs])
    dz = np.diff(z) / np.maximum(np.diff(t_h), 1e-9) * 24.0          # s⁻¹ per day
    dw = np.diff([f["wind_kt"] for f in fs]) / np.maximum(np.diff(t_h), 1e-9) * 24.0  # kt/day
    ri_mask = dw >= 30.0
    if ri_mask.sum() >= 1 and (~ri_mask).sum() >= 3:
        ri_ratios.append(float(abs(dz[ri_mask]).mean() / (abs(dz[~ri_mask]).mean() + 1e-30)))
summary["track_A"] = {
    "n_storms": len(storms), "n_storms_with_wind": len(rows),
    "n_storms_with_zeta": sum(1 for r in rows if "I_BKM_storm_s1h" in r),
    "zeta_max_record_s1": max((r.get("zeta_max_s1", 0) for r in rows), default=0),
    "zeta_max_record_storm": max(rows, key=lambda r: r.get("zeta_max_s1", 0) or 0)["name"]
    if any("zeta_max_s1" in r for r in rows) else None,
    "I_BKM_top15": [{k: r[k] for k in ("name", "season", "basin", "wind_max_kt",
                                       "zeta_max_s1", "C_BKM_storm", "I_BKM_storm_s1h",
                                       "hemisphere", "dphi_phase_h") if k in r} for r in top],
    "hemisphere_zeta_mean_ratio_NH_over_absSH": A_hemis,
    "hemisphere_zeta_mean_ratio_absSH_over_NH": (1.0 / A_hemis) if A_hemis else None,
    "n_NH": len(zNH), "n_SH": len(zSH),
    "phase_abs_lag_median_h": float(np.median(phase_lags)) if phase_lags else None,
    "phase_abs_lag_iqr_h": [float(np.percentile(phase_lags, 25)),
                            float(np.percentile(phase_lags, 75))] if phase_lags else None,
    "n_phase": len(phase_lags),
    "sign_consistency_all": bool(sign_consistent),
    "ri_slope_ratio_median": float(np.median(ri_ratios)) if ri_ratios else None,
    "n_ri_storms": len(ri_ratios),
}

# ---------------------------------------------------------------- Track A2
print("== TRACK A2 · HURDAT2 175-year ledger ==")
lrows = rg.run_track_a2()
with open(DATA / "ledger_175y.csv", "w", newline="", encoding="utf-8") as fh:
    w = __import__("csv").DictWriter(fh, fieldnames=list(lrows[0].keys()))
    w.writeheader(); w.writerows(lrows)
seasons: dict[int, dict] = {}
for r in lrows:
    s = seasons.setdefault(r["season"], {"n_storms": 0, "PDI_kt3h": 0.0, "I_W_kth": 0.0,
                                         "n_maj_fixes": 0, "wind_max_kt": 0.0})
    s["n_storms"] += 1
    s["PDI_kt3h"] += r["PDI_kt3h"]
    s["I_W_kth"] += r["I_W_kth"]
    s["n_maj_fixes"] += r["n_maj_fixes"]
    s["wind_max_kt"] = max(s["wind_max_kt"], r["wind_max_kt"])
with open(DATA / "ledger_seasons.csv", "w", newline="", encoding="utf-8") as fh:
    w = __import__("csv").writer(fh)
    w.writerow(["season", "n_storms", "PDI_kt3h", "I_W_kth", "n_maj_fixes", "wind_max_kt"])
    for yr in sorted(seasons):
        s = seasons[yr]
        w.writerow([yr, s["n_storms"], round(s["PDI_kt3h"], 1), round(s["I_W_kth"], 1),
                    s["n_maj_fixes"], s["wind_max_kt"]])
pdi_early = np.mean([seasons[y]["PDI_kt3h"] for y in seasons if 1950 <= y <= 1975])
pdi_late = np.mean([seasons[y]["PDI_kt3h"] for y in seasons if 2000 <= y <= 2025])
summary["track_A2"] = {
    "n_storms_total": len(lrows),
    "seasons": [min(seasons), max(seasons)],
    "PDI_mean_1950_1975": float(pdi_early), "PDI_mean_2000_2025": float(pdi_late),
    "PDI_ratio_late_over_early": float(pdi_late / pdi_early),
    "top_PDI_storms": [{"name": r["name"], "season": r["season"],
                        "PDI_kt3h": round(r["PDI_kt3h"], 0)}
                       for r in sorted(lrows, key=lambda r: -r["PDI_kt3h"])[:5]],
    "peak_season_storms": max(seasons.items(), key=lambda kv: kv[1]["n_storms"]),
}

# ---------------------------------------------------------------- Track B
print("== TRACK B · NDBC buoy encounters ==")
# buoy coordinates from the station table
LOC_RE = re.compile(r"(\d+\.\d+)\s*([NS])\s+(\d+\.\d+)\s*([EW])")
buoy_coords = {}
for line in (rg.RAW / "ndbc_station_table.txt").read_text(encoding="latin-1").splitlines():
    if line.startswith("#") or "|" not in line:
        continue
    parts = line.split("|")
    m = LOC_RE.search(parts[6] if len(parts) > 6 else "")
    if m:
        lat = float(m.group(1)) * (1 if m.group(2) == "N" else -1)
        lon = float(m.group(3)) * (1 if m.group(4) == "E" else -1)
        buoy_coords[parts[0].strip()] = (lat, lon)
storm_index = {s["sid"]: s for s in rg.load_ibtracs(rg.RAW / "ibtracs_last3years.csv")}
for s in rg.load_ibtracs(rg.RAW / "ibtracs_na_all.csv", seasons=(2021,)):
    storm_index[s["sid"]] = s
enc = rg.run_track_b(rg.RAW / "encounters.json", storm_index, buoy_coords)
ok_enc = [e for e in enc if e.get("status") == "ok"]
# save per-encounter hourly series for figures/lab
for e in ok_enc:
    bid = e["buoy"]; sid = e["sid"]
    t_close = rg.parse_iso(e["closest_fix"])
    yr = t_close.year
    path = next((c for c in (rg.RAW / f"{bid}h{yr}.txt.gz", rg.RAW / f"{bid}h{yr}.txt",
                             rg.RAW / f"{bid}_realtime2.txt") if c.exists()), None)
    if path is None:
        continue
    _, recs = rg.load_buoy_file(path)
    win = [r for r in recs if abs((r["iso"] - t_close).total_seconds()) <= 72 * 3600.0]
    s = storm_index[sid]
    fx = s["fixes"]; fx_t = [rg.parse_iso(f["iso"]) for f in fx]
    with open(SERIES / f"{e['storm']}_{bid}_{yr}.csv", "w", newline="", encoding="utf-8") as fh:
        w = __import__("csv").writer(fh)
        w.writerow(["time", "wspd_ms", "gst_ms", "pres_hpa", "r_km", "omega_proxy_s1"])
        for r in win:
            best = min(range(len(fx_t)), key=lambda i: abs((fx_t[i] - r["iso"]).total_seconds()))
            rk = rg.haversine_m(buoy_coords[bid][0], buoy_coords[bid][1],
                                fx[best]["lat"], fx[best]["lon"]) / 1e3
            wsp = r.get("WSPD"); om = ""
            if wsp and wsp != rg.MISSING_W and rk > 1:
                om = round(wsp / (rk * 1e3), 6)
            w.writerow([r["iso"].isoformat(), wsp, r.get("GST"), r.get("PRES"),
                        round(rk, 1), om])
with open(DATA / "buoy_encounters.csv", "w", newline="", encoding="utf-8") as fh:
    keys = sorted({k for e in enc for k in e.keys()})
    w = __import__("csv").DictWriter(fh, fieldnames=keys)
    w.writeheader()
    for e in enc:
        w.writerow({k: e.get(k, "") for k in keys})
okm = [e for e in ok_enc]
summary["track_B"] = {
    "n_encounters_total": len(enc),
    "n_encounters_ok": len(okm),
    "n_encounters_no_archive": sum(1 for e in enc if e.get("status") == "no_met_archive"),
    "phase_abs_lag_median_h": float(np.median([abs(e["dphi_phase_h"]) for e in okm
                                               if e.get("dphi_phase_h") is not None]))
    if any(e.get("dphi_phase_h") is not None for e in okm) else None,
    "crest_gust_max": max((e.get("C_BKM_buoy_gust") or 0) for e in okm) if okm else None,
    "crest_gust_min": min((e.get("C_BKM_buoy_gust") or 9) for e in okm) if okm else None,
    "crest_quiet_median": float(np.median([e["C_BKM_quiet_control"] for e in okm
                                           if e.get("C_BKM_quiet_control")]))
    if any(e.get("C_BKM_quiet_control") for e in okm) else None,
    "omega_proxy_peak_max_s1": max((e.get("omega_proxy_peak_s1") or 0) for e in okm) if okm else None,
    "kappa_cyclostrophic_values": [round(e["kappa_cyclostrophic"], 3) for e in okm
                                   if e.get("kappa_cyclostrophic")],
    "events": [{k: e.get(k) for k in ("storm", "season", "buoy", "min_dist_nm", "status",
                                      "W_peak_ms", "P_min_hpa", "omega_proxy_peak_s1",
                                      "I_BKM_buoy_s1h", "C_BKM_buoy_gust",
                                      "C_BKM_quiet_control", "dphi_phase_h",
                                      "kappa_cyclostrophic", "r_min_km")} for e in enc],
}

# ---------------------------------------------------------------- Track C
print("== TRACK C · NCEP/NCAR R1 SLP gyre field ==")
events = [
    {"tag": "IDA_2021", "year": 2021, "t0": datetime(2021, 8, 26, tzinfo=timezone.utc),
     "t1": datetime(2021, 8, 31, 23, tzinfo=timezone.utc), "storm": "IDA"},
    {"tag": "BERYL_2024", "year": 2024, "t0": datetime(2024, 7, 3, tzinfo=timezone.utc),
     "t1": datetime(2024, 7, 9, 23, tzinfo=timezone.utc), "storm": "BERYL"},
    {"tag": "HELENE_2024", "year": 2024, "t0": datetime(2024, 9, 24, tzinfo=timezone.utc),
     "t1": datetime(2024, 9, 27, 23, tzinfo=timezone.utc), "storm": "HELENE"},
    {"tag": "MILTON_2024", "year": 2024, "t0": datetime(2024, 10, 8, tzinfo=timezone.utc),
     "t1": datetime(2024, 10, 11, 23, tzinfo=timezone.utc), "storm": "MILTON"},
    {"tag": "WINTER_ANTICYCLONE_2026", "year": 2026, "t0": datetime(2026, 1, 14, tzinfo=timezone.utc),
     "t1": datetime(2026, 1, 18, 23, tzinfo=timezone.utc), "storm": None},
    {"tag": "QUIET_CONTROL_2025", "year": 2025, "t0": datetime(2025, 5, 10, tzinfo=timezone.utc),
     "t1": datetime(2025, 5, 14, 23, tzinfo=timezone.utc), "storm": None},
]
fev = rg.run_track_c_field(events)
ev_rows = []
for fe in fev:
    ev_rows.append({k: v for k, v in fe.items() if not k.startswith("_")})
with open(DATA / "field_events.csv", "w", newline="", encoding="utf-8") as fh:
    w = __import__("csv").DictWriter(fh, fieldnames=list(ev_rows[0].keys()))
    w.writeheader(); w.writerows(ev_rows)
# peak field snapshots for figures + lab (gridded ζ_g at peak time)
for fe in fev:
    slp, times, lat, lon, _ = rg._read_slp_year(rg.RAW / f"slp.{fe['year']}.nc")
    t_peak = rg.parse_iso(fe["peak_time"])
    k = min(range(len(times)), key=lambda i: abs((times[i] - t_peak).total_seconds()))
    z = rg.geo_vorticity(slp[k], lat, lon)
    m = rg.box_mask(lat, lon, 16.0, 31.0, -97.0, -79.0)
    zout = np.where(m, z, np.nan)
    with open(DATA / f"field_peak_{fe['tag']}.csv", "w", newline="", encoding="utf-8") as fh:
        w = __import__("csv").writer(fh)
        w.writerow(["lat", "lon", "zeta_g_s1"])
        for i, la in enumerate(lat):
            for j, lo in enumerate(lon):
                if np.isfinite(zout[i, j]):
                    lonw = lo - 360 if lo > 180 else lo
                    w.writerow([round(float(la), 2), round(float(lonw), 2),
                                f"{zout[i, j]:.6g}"])
print("  ledger 1948-2026 ...")
led = rg.run_track_c_ledger()
with open(DATA / "ledger_78y.csv", "w", newline="", encoding="utf-8") as fh:
    w = __import__("csv").DictWriter(fh, fieldnames=list(led[0].keys()))
    w.writeheader(); w.writerows(led)
for box in ("GULF", "NATL"):
    Avals = [r[f"A_{box}"] for r in led if r[f"A_{box}"] is not None]
    yrs = [r["year"] for r in led if r[f"A_{box}"] is not None]
    frac_above_1 = float(np.mean([a > 1.0 for a in Avals]))
    # annual means
    yr_means = {}
    for r in led:
        if r[f"A_{box}"] is not None:
            yr_means.setdefault(r["year"], []).append(r[f"A_{box}"])
    ann = {y: float(np.mean(v)) for y, v in yr_means.items()}
    summary.setdefault("track_C", {})[f"ledger_{box}"] = {
        "n_months": len(Avals),
        "A_mean": float(np.mean(Avals)),
        "A_annual_frac_above_1": frac_above_1,
        "A_annual_1960s": float(np.mean([v for y, v in ann.items() if 1960 <= y <= 1969])),
        "A_annual_2000s": float(np.mean([v for y, v in ann.items() if 2000 <= y <= 2009])),
        "A_annual_2015_2026": float(np.mean([v for y, v in ann.items() if 2015 <= y])),
    }
summary["track_C"]["events"] = ev_rows

# ---------------------------------------------------------------- Track D
print("== TRACK D · DNS ↔ REALITY bridge ==")
# carry the small archive anchor protocols into the package
anchors = {
    "proj-lamb-delta.protocol.json": "/home/z/my-project/work/p33p34/P33EN/results/proj-lamb-delta.protocol.json",
    "creative-atlas-p34en.protocol.json": "/home/z/my-project/work/p33p34/P34EN/results/creative-atlas-p34en.protocol.json",
    "bkm_unified_results.json": "/home/z/my-project/work/v2pulsed/phase-gyre-atlas-v2-pulsed-3d/data/bkm_unified_results.json",
    "cyclone_dns_summary.json": "/home/z/my-project/work/cyclone3dlab/cyclone-gyre-atlas-3d-lab/data/dns_summary.json",
}
for name, src in anchors.items():
    p = Path(src)
    if p.exists():
        shutil.copy(p, ANCHOR / name)
        print(f"  anchored: {name}")
    else:
        print(f"  MISS anchor: {src}")

cy = {}
if (ANCHOR / "cyclone_dns_summary.json").exists():
    cy = json.loads((ANCHOR / "cyclone_dns_summary.json").read_text())
p33 = {}
if (ANCHOR / "proj-lamb-delta.protocol.json").exists():
    p33 = json.loads((ANCHOR / "proj-lamb-delta.protocol.json").read_text())
summary["track_D_archive_anchor"] = {
    "cyclone_lab_keys": list(cy.keys())[:12],
    "p33_keys": list(p33.keys())[:12],
}

summary["generated_utc"] = datetime.now(timezone.utc).isoformat()
(DATA / "real_gyre_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
print("\nSUMMARY (headline):")
print(json.dumps({k: summary[k] for k in ("track_A", "track_B")}, indent=1)[:2200])
print("\nRUN_ALL DONE -> data/ tables written.")
