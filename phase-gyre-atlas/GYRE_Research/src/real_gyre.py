#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P35 · THE REAL GYRE — core library of REAL-data BKM indicators.

Every indicator here is computed from measured / archived physical data
(NOAA IBTrACS best tracks, HURDAT2, NDBC buoy instruments, NCEP/NCAR
Reanalysis-1 sea-level-pressure fields). Nothing is synthesised.

Pinned definitions (they mirror the archive's DNS conventions of
P34EN `compute_bkm_metrics` and the Phase-Gyre Atlas constants):

  b        = 1/(4π + 2√3) = 0.06238119412102824
  θ_b      = arcsin b     = 0.062421723636155446 rad = 3.5765013142837216°

  Track A (IBTrACS storm fixes):
    ζ_max(t)   = 2·V(t)/R(t)            Rankine solid-body angular velocity (s⁻¹)
    I_BKM(t)   = ∫ ζ_max dt             the real BKM integral (s⁻¹·h)
    C_BKM      = max(ζ_max)/rms(ζ_max)  crest factor (P34EN: ‖ω‖∞/ω_rms)
    Δφ_phase   = t(P_min) − t(V_max)    wind–pressure phase lag (h)

  Track B (NDBC buoy encounters, window ±72 h around closest fix):
    ω_proxy(t) = V_buoy(t)/r(t)         angular velocity of the flow at the
                                        instrument (s⁻¹); r = distance to the
                                        IBTrACS storm centre (pure kinematics)
    I_BKM_buoy = ∫ ω_proxy dt           (s⁻¹·h)
    C_BKM_buoy = max(GST/WSPD)          gust crest factor (sustained vs gust)
    κ_cyc      = ρV²/r / (Δp/r)         cyclostrophic imbalance at peak wind

  Track C (NCEP/NCAR R1 SLP, 2.5°, 4×daily):
    ζ_g        = (1/(ρf))·∇²p           geostrophic relative vorticity (s⁻¹)
    A_field    = mean(ζ|ζ>0)/|mean(ζ|ζ<0)|  cyclone-vs-anticyclone asymmetry
    I_BKM_field= Σ_t max|ζ_g|·Δt        (s⁻¹·h)

  Track A2 (HURDAT2 1851–2025):
    I_W        = ∫ V dt                 wind ledger (kt·h)
    PDI        = ∫ V³ dt                Power Dissipation Index (kt³·h)
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

# --------------------------------------------------------------- constants
B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
THETA_B_RAD = math.asin(B_CONST)
THETA_B_DEG = math.degrees(THETA_B_RAD)

KT_TO_MS = 0.514444
NM_TO_M = 1852.0
RHO_AIR = 1.15          # kg m⁻³, low-level air density
OMEGA_E = 7.292115e-5   # Earth rotation rate, s⁻¹
R_EARTH = 6.371e6       # m

MISSING_W = 99.0
MISSING_P = 9999.0
MISSING_G = 99.0

RAW = Path("/home/z/my-project/work/data/raw")
OUT = Path("/home/z/my-project/work/pkg/phase-gyre-atlas-real-gyre/data")


def ensure_out():
    OUT.mkdir(parents=True, exist_ok=True)


def parse_iso(s: str) -> datetime:
    return datetime.fromisoformat(s.strip().replace("Z", "+00:00")).replace(tzinfo=timezone.utc)


# =====================================================================
# TRACK A — IBTrACS storm atlas (2024–2026 seasons, global)
# =====================================================================
def load_ibtracs(path: Path, seasons: tuple[int, ...] | None = None) -> list[dict]:
    storms: dict[str, dict] = {}
    with open(path, newline="", encoding="utf-8", errors="ignore") as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            sid = r.get("SID", "")
            if not sid or sid == "SID":
                continue
            try:
                yr = int(r["SEASON"])
            except (ValueError, TypeError):
                continue
            if seasons and yr not in seasons:
                continue
            s = storms.setdefault(sid, {"sid": sid, "season": yr,
                                        "name": r["NAME"].strip() or "(unnamed)",
                                        "basin": r["BASIN"].strip(),
                                        "subbasin": r["SUBBASIN"].strip(),
                                        "fixes": []})
            try:
                lat = float(r["LAT"]); lon = float(r["LON"])
            except ValueError:
                continue

            def num(key: str):
                v = r.get(key, "")
                try:
                    x = float(v)
                except ValueError:
                    return None
                return x

            w = num("USA_WIND")
            if w is None:
                w = num("WMO_WIND")
            p = num("USA_PRES")
            if p is None:
                p = num("WMO_PRES")
            s["fixes"].append({
                "iso": r["ISO_TIME"],
                "lat": lat, "lon": lon,
                "wind_kt": w, "pres_mb": p,
                "rmw_nm": num("USA_RMW"),
                "sshs": num("USA_SSHS"),
                "landfall": num("LANDFALL"),
            })
    return list(storms.values())


def storm_bkm_metrics(s: dict) -> dict:
    """Real-data BKM analogs for one storm (Rankine-core ζ_max route)."""
    fixes = [f for f in s["fixes"] if f["wind_kt"] is not None and f["wind_kt"] > 0]
    if not fixes:
        return {}
    ts = [parse_iso(f["iso"]) for f in fixes]
    t_h = np.array([(t - ts[0]).total_seconds() / 3600.0 for t in ts])
    W = np.array([f["wind_kt"] for f in fixes], float)
    P = np.array([f["pres_mb"] if f["pres_mb"] is not None else np.nan for f in fixes], float)
    R = np.array([f["rmw_nm"] if (f["rmw_nm"] is not None and f["rmw_nm"] > 0) else np.nan
                  for f in fixes], float)
    zeta = 2.0 * (W * KT_TO_MS) / (R * NM_TO_M)          # s⁻¹ (valid where R present)
    ok = np.isfinite(zeta)
    out = {
        "sid": s["sid"], "name": s["name"], "season": s["season"],
        "basin": s["basin"], "subbasin": s["subbasin"],
        "n_fixes": len(fixes),
        "n_fixes_rmw": int(ok.sum()),
        "lat0": s["fixes"][0]["lat"], "lon0": s["fixes"][0]["lon"],
        "wind_max_kt": float(W.max()),
        "pres_min_mb": float(np.nanmin(P)) if np.isfinite(P).any() else None,
        "duration_h": float(t_h[-1]) if len(t_h) else 0.0,
    }
    if ok.sum() >= 3:
        z = zeta[ok]; t_ok = t_h[ok]
        out.update({
            "zeta_max_s1": float(z.max()),
            "zeta_rms_s1": float(np.sqrt(np.mean(z ** 2))),
            "C_BKM_storm": float(z.max() / np.sqrt(np.mean(z ** 2))),
            "I_BKM_storm_s1h": float(np.trapezoid(z, t_ok)),
            "zeta_mean_s1": float(z.mean()),
        })
        hemi = "NH" if s["fixes"][int(np.argmax(W))]["lat"] >= 0 else "SH"
        out["hemisphere"] = hemi
        out["zeta_sign_expected"] = 1.0 if hemi == "NH" else -1.0
    # wind–pressure phase lag from the storm's own fixes
    if np.isfinite(P).any():
        i_w = int(np.nanargmax(W)); i_p = int(np.nanargmin(P))
        out["dphi_phase_h"] = float(t_h[i_p] - t_h[i_w])
    # rapid intensification ledger (≥30 kt per 24 h)
    ri, pre_ri = [], []
    for i in range(1, len(W)):
        if t_h[i] > 0:
            ri.append((W[i] - W[i - 1]) / max(t_h[i] - t_h[i - 1], 1e-9) * 24.0)
    out["n_ri_steps"] = int(sum(1 for x in ri if x >= 30.0))
    return out


# =====================================================================
# TRACK A2 — HURDAT2 175-year ledger
# =====================================================================
def load_hurdat2(path: Path) -> list[dict]:
    storms = []
    cur = None
    rx = re.compile(r"^(\d{4})(\d{2})\d{2},\s*(\d{12}),\s*([A-Z]+[A-Z ]*)")
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("AL") and "," in line:
                parts = line.split(",")
                cur = {"atcf": parts[0].strip(), "name": parts[1].strip(),
                       "season": int(parts[0][4:8]), "fixes": []}
                storms.append(cur)
                continue
            if cur is None:
                continue
            fields = [f.strip() for f in line.split(",")]
            if len(fields) < 8:
                continue
            try:
                ts = datetime.strptime(f"{fields[0]}{int(fields[1]):04d}",
                                       "%Y%m%d%H%M").replace(tzinfo=timezone.utc)
            except (ValueError, TypeError):
                continue
            try:
                lat = float(fields[4][:-1]) * (1 if fields[4].endswith("N") else -1)
                lon = float(fields[5][:-1]) * (1 if fields[5].endswith("E") else -1)
            except ValueError:
                continue
            try:
                W = float(fields[6])
            except ValueError:
                W = None
            try:
                P = float(fields[7])
            except ValueError:
                P = None
            cur["fixes"].append({"iso": ts.isoformat(), "status": fields[3],
                                 "lat": lat, "lon": lon,
                                 "wind_kt": W, "pres_mb": P})
    return storms


def run_track_a2():
    storms = load_hurdat2(RAW / "hurdat2_atlantic.txt")
    rows = []
    for s in storms:
        fs = [f for f in s["fixes"] if f["wind_kt"] is not None and f["wind_kt"] > 0
              and f["status"] in ("TS", "HU")]
        if len(fs) < 4:
            continue
        ts = [parse_iso(f["iso"]) for f in fs]
        t_h = np.array([(t - ts[0]).total_seconds() / 3600.0 for t in ts])
        W = np.array([f["wind_kt"] for f in fs], float)
        I_W = float(np.trapezoid(W, t_h))
        PDI = float(np.trapezoid(W ** 3, t_h))
        rows.append({
            "atcf": s["atcf"], "name": s["name"], "season": s["season"],
            "n_fixes": len(fs), "wind_max_kt": float(W.max()),
            "I_W_kth": I_W, "PDI_kt3h": PDI,
            "n_hu_fixes": int((W >= 64).sum()), "n_maj_fixes": int((W >= 96).sum()),
        })
    return rows


# =====================================================================
# TRACK B — NDBC buoy encounters
# =====================================================================
BUOY_HDR_FALLBACK = ["YY", "MM", "DD", "hh", "mm", "WDIR", "WSPD", "GST", "WVHT",
                     "DPD", "APD", "MWD", "PRES", "ATMP", "WTMP", "DEWP", "VIS",
                     "PTDY", "TIDE"]


def load_buoy_file(path: Path) -> tuple[list[str], list[dict]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="latin-1") as fh:
        lines = fh.read().splitlines()
    hdr = None
    data_rows = []
    for ln in lines:
        if ln.lower().startswith("#y"):          # "#YY ..." or "#yr ..."
            hdr = [h.strip() for h in ln[1:].split() if h.strip()]
            continue
        if ln.startswith("#"):
            continue
        vals = ln.split()
        if not vals:
            continue
        data_rows.append(vals)
    if hdr is None:
        hdr = BUOY_HDR_FALLBACK[:len(data_rows[0])] if data_rows else BUOY_HDR_FALLBACK

    # column indices by header name, with positional fallbacks
    def idx_of(name, default):
        try:
            return hdr.index(name)
        except ValueError:
            return default
    ix = {"WDIR": idx_of("WDIR", 5), "WSPD": idx_of("WSPD", 6),
          "GST": idx_of("GST", 7), "PRES": idx_of("PRES", 12),
          "PTDY": idx_of("PTDY", 17)}
    recs = []
    for vals in data_rows:
        if len(vals) < 8:
            continue
        try:
            ts = datetime(int(vals[0]), int(vals[1]), int(vals[2]),
                          int(vals[3]), int(vals[4]), tzinfo=timezone.utc)
        except ValueError:
            continue
        rec = {"iso": ts}
        for name, j in ix.items():
            if j < len(vals):
                try:
                    rec[name] = float(vals[j])
                except ValueError:
                    rec[name] = None
            else:
                rec[name] = None
        recs.append(rec)
    return hdr, recs


def haversine_m(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    dp = p2 - p1; dl = math.radians(lo2 - lo1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_EARTH * math.asin(math.sqrt(a))


def run_track_b(encounters_file: Path, storm_index: dict[str, dict], buoy_coords: dict[str, tuple]) -> list[dict]:
    encs = json.loads(encounters_file.read_text())
    results = []
    for e in encs:
        sid = e["sid"]
        if sid not in storm_index:
            continue
        s = storm_index[sid]
        bid = e["buoy"]
        t_close = parse_iso(e["closest_fix"])
        lat_b, lon_b = buoy_coords.get(bid, (None, None))
        if lat_b is None:
            continue
        # find buoy data file: historical year file, else realtime2
        yr = t_close.year
        cands = [RAW / f"{bid}h{yr}.txt.gz", RAW / f"{bid}h{yr}.txt",
                 RAW / f"{bid}_realtime2.txt", RAW / f"{bid}h{yr-1}.txt.gz",
                 RAW / f"{bid}h{yr+1}.txt.gz"]
        path = next((c for c in cands if c.exists()), None)
        if path is None:
            results.append({**e, "status": "no_met_archive", "note":
                            "closest buoy has no usable stdmet file (IDA×42084 is waves-only)"})
            continue
        _, recs = load_buoy_file(path)
        win = [r for r in recs if abs((r["iso"] - t_close).total_seconds()) <= 72 * 3600.0]
        if len(win) < 24:
            results.append({**e, "status": "insufficient_window",
                            "n_records": len(win)})
            continue
        # hourly grid
        t0 = min(r["iso"] for r in win); t1 = max(r["iso"] for r in win)
        hours = int((t1 - t0).total_seconds() // 3600) + 1
        grid_t = [t0 + timedelta(hours=h) for h in range(hours)]
        col = {k: [] for k in ("WSPD", "GST", "PRES")}
        for g in grid_t:
            near = [r for r in win if abs((r["iso"] - g).total_seconds()) <= 1800.0]
            for k in col:
                vals = [r[k] for r in near if r.get(k) is not None
                        and r[k] not in (MISSING_W, MISSING_P, MISSING_G, 999.0)]
                col[k].append(float(np.mean(vals)) if vals else np.nan)
        W_ms = np.array(col["WSPD"], float)                 # m/s, nan = missing
        GST = np.array(col["GST"], float)
        P = np.array(col["PRES"], float)
        # r(t): distance to storm centre, interpolated from IBTrACS fixes
        fx = s["fixes"]
        fx_t = [parse_iso(f["iso"]) for f in fx]
        r_m = []
        for g in grid_t:
            best_i = min(range(len(fx_t)), key=lambda i: abs((fx_t[i] - g).total_seconds()))
            r_m.append(haversine_m(lat_b, lon_b, fx[best_i]["lat"], fx[best_i]["lon"]))
        r_m = np.array(r_m)
        # control window: 7-14 days before the encounter (quiet baseline)
        ctl = [r for r in recs
               if timedelta(days=14) <= (t_close - r["iso"]) <= timedelta(days=7)
               or timedelta(days=7) <= (r["iso"] - t_close) <= timedelta(days=14)]
        ctl_C = None
        if ctl:
            cW = [r["WSPD"] for r in ctl if r.get("WSPD") not in (None, MISSING_W, 99.0)]
            cG = [r["GST"] for r in ctl if r.get("GST") not in (None, MISSING_G, 99.0)]
            if cW and cG and len(cW) == len(cG):
                arrW = np.array(cW); arrG = np.array(cG)
                m = np.isfinite(arrW) & np.isfinite(arrG) & (arrW > 0.5)
                if m.sum() > 12:
                    ctl_C = float(np.max(arrG[m] / arrW[m]))
        # indicators over the storm window (valid points only)
        okW = np.isfinite(W_ms) & (r_m > 1e3)
        omega = np.where(okW, W_ms / r_m, np.nan)          # s⁻¹
        if okW.sum() < 12:
            results.append({**e, "status": "wind_missing"})
            continue
        t_h = np.arange(hours, dtype=float)
        # gap-filled integral: linear interpolation across missing-wind hours
        omega_fill = np.interp(t_h, t_h[okW], omega[okW], left=0.0, right=0.0)
        I_BKM_buoy = float(np.trapezoid(omega_fill, t_h))
        om_ok = omega[okW]
        crest = None
        mG = np.isfinite(GST) & np.isfinite(W_ms) & (W_ms > 0.5)
        if mG.sum() > 10:
            crest = float(np.max(GST[mG] / W_ms[mG]))
        i_w = int(np.nanargmax(np.where(okW, W_ms, -np.inf)))
        p_i = int(np.nanargmin(np.where(np.isfinite(P), P, np.inf))) if np.isfinite(P).any() else None
        dphi = float(p_i - i_w) if p_i is not None else None
        # cyclostrophic imbalance at peak wind: centre pressure at that instant
        kappa = None
        dt_peak = min(range(len(fx_t)), key=lambda i: abs((fx_t[i] - grid_t[i_w]).total_seconds()))
        pc = fx[dt_peak]["pres_mb"]
        if pc is not None and np.isfinite(P[i_w]) and r_m[i_w] > 0:
            dpdr = (P[i_w] * 100.0 - pc * 100.0) / r_m[i_w]     # Pa/m (buoy > centre outside)
            if dpdr > 0:
                kappa = float((RHO_AIR * W_ms[i_w] ** 2 / r_m[i_w]) / dpdr)
        results.append({
            **e, "status": "ok",
            "buoy_lat": lat_b, "buoy_lon": lon_b,
            "n_records": len(win), "window_h": hours,
            "r_min_km": float(r_m.min() / 1e3), "r_at_peak_km": float(r_m[i_w] / 1e3),
            "W_peak_ms": float(np.nanmax(W_ms)),
            "P_min_hpa": float(np.nanmin(P)) if np.isfinite(P).any() else None,
            "omega_proxy_peak_s1": float(np.nanmax(om_ok)),
            "omega_proxy_mean_s1": float(om_ok.mean()),
            "I_BKM_buoy_s1h": I_BKM_buoy,
            "C_BKM_buoy_gust": crest,
            "C_BKM_quiet_control": ctl_C,
            "dphi_phase_h": dphi,
            "kappa_cyclostrophic": kappa,
        })
    return results


# =====================================================================
# TRACK C — NCEP/NCAR R1 SLP field (real geostrophic vorticity)
# =====================================================================
def _read_slp_year(path: Path):
    import netCDF4  # local import: heavy
    ds = netCDF4.Dataset(path)
    v = ds.variables["slp"]
    units = getattr(v, "units", "")
    slp = np.array(v[:], dtype=float)                     # (time, lat, lon)
    tvar = ds.variables["time"]
    times = netCDF4.num2date(tvar[:], tvar.units,
                             only_use_cftime_datetimes=False, only_use_python_datetimes=True)
    lat = np.array(ds.variables["lat"][:], float)
    lon = np.array(ds.variables["lon"][:], float)
    ds.close()
    if slp.max() > 20000:                                 # Pascals -> hPa
        slp = slp / 100.0
    return slp, [t.replace(tzinfo=timezone.utc) for t in times], lat, lon, units


def geo_vorticity(p: np.ndarray, lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    """ζ_g = (1/(ρf)) ∇²p on a regular lat/lon grid (spherical Laplacian, s⁻¹).

    Accepts (lat, lon) or (time, lat, lon) pressure arrays."""
    dphi = math.radians(float(lat[1] - lat[0]))
    dlam = math.radians(float(lon[1] - lon[0]))
    ph = np.radians(lat)[:, None]
    cph = np.cos(ph)
    ax_phi = 1 if p.ndim == 3 else 0
    ax_lam = 2 if p.ndim == 3 else 1
    d2p_dphi2 = (np.roll(p, -1, axis=ax_phi) - 2 * p + np.roll(p, 1, axis=ax_phi)) / dphi ** 2
    dp_dphi = (np.roll(p, -1, axis=ax_phi) - np.roll(p, 1, axis=ax_phi)) / (2 * dphi)
    d2p_dlam2 = (np.roll(p, -1, axis=ax_lam) - 2 * p + np.roll(p, 1, axis=ax_lam)) / dlam ** 2
    ph_b = ph[:, :, None] if p.ndim == 3 else ph
    cph_b = cph[:, :, None] if p.ndim == 3 else cph
    lap = (d2p_dphi2 - np.tan(ph_b) * dp_dphi + d2p_dlam2 / cph_b ** 2) \
        / (R_EARTH ** 2)
    f = 2 * OMEGA_E * np.sin(ph_b)
    return lap / (RHO_AIR * f)


def box_mask(lat, lon, lat0, lat1, lon0, lon1):
    mlat = (lat >= lat0) & (lat <= lat1)
    lonw = lon.copy()
    lonw[lonw > 180] -= 360
    mlon = (lonw >= lon0) & (lonw <= lon1)
    return mlat[:, None] & mlon[None, :]


def run_track_c_field(events, gulf=(16.0, 31.0, -97.0, -79.0)):
    """events: list of dicts {tag, year, t0, t1, storm}"""
    out = []
    fields_cache = {}
    for ev in events:
        yr = ev["year"]
        if yr not in fields_cache:
            fields_cache[yr] = _read_slp_year(RAW / f"slp.{yr}.nc")
        slp, times, lat, lon, units = fields_cache[yr]
        m = box_mask(lat, lon, *gulf)
        rows = []
        for k, t in enumerate(times):
            if not (ev["t0"] <= t <= ev["t1"]):
                continue
            p = slp[k]
            z = geo_vorticity(p, lat, lon)
            zz = z[m]
            zz = zz[np.isfinite(zz)]
            if zz.size < 25:
                continue
            zp = zz[zz > 0]; zn = zz[zz < 0]
            rows.append({
                "tag": ev["tag"], "storm": ev.get("storm") or "", "time": t.isoformat(),
                "zeta_g_max_s1": float(zz.max()), "zeta_g_min_s1": float(zz.min()),
                "zeta_pos_mean_s1": float(zp.mean()) if zp.size else 0.0,
                "zeta_neg_mean_s1": float(zn.mean()) if zn.size else 0.0,
                "A_field": float(zp.mean() / abs(zn.mean())) if zn.size and zp.size else None,
                "skew_zeta": float(((zz - zz.mean()) ** 3).mean() / (zz.std() ** 3 + 1e-30)),
            })
        if not rows:
            continue
        I_field = 0.0
        for i in range(1, len(rows)):
            dt_h = (parse_iso(rows[i]["time"]) - parse_iso(rows[i - 1]["time"])).total_seconds() / 3600.0
            I_field += max(rows[i]["zeta_g_max_s1"], abs(rows[i]["zeta_g_min_s1"])) * dt_h
        peak = max(rows, key=lambda r: max(r["zeta_g_max_s1"], abs(r["zeta_g_min_s1"])))
        out.append({
            "tag": ev["tag"], "storm": ev.get("storm") or "", "year": yr,
            "n_fields": len(rows),
            "A_field_mean": float(np.mean([r["A_field"] for r in rows if r["A_field"]])),
            "A_field_peak": peak["A_field"],
            "zeta_g_max_s1": max(r["zeta_g_max_s1"] for r in rows),
            "zeta_g_min_s1": min(r["zeta_g_min_s1"] for r in rows),
            "skew_mean": float(np.mean([r["skew_zeta"] for r in rows])),
            "I_BKM_field_s1h": float(I_field),
            "peak_time": peak["time"],
            "_rows": rows,
        })
    return out


def run_track_c_ledger(years=(1948, 2026), gulf=(16.0, 31.0, -97.0, -79.0),
                       natl=(5.0, 35.0, -85.0, -30.0)):
    """78-year monthly geostrophic-vorticity asymmetry ledger."""
    import netCDF4
    ds = netCDF4.Dataset(RAW / "slp.mon.mean.nc")
    v = ds.variables["slp"]
    slp = np.array(v[:], float)
    if slp.max() > 20000:
        slp /= 100.0
    lat = np.array(ds.variables["lat"][:], float)
    lon = np.array(ds.variables["lon"][:], float)
    time_v = ds.variables["time"]
    times = netCDF4.num2date(time_v[:], time_v.units,
                             only_use_cftime_datetimes=False, only_use_python_datetimes=True)
    ds.close()
    rows = []
    for k, t in enumerate(times):
        if t.year < years[0] or t.year > years[1]:
            continue
        p = slp[k]
        rec = {"year": t.year, "month": t.month}
        for tag, box in (("GULF", gulf), ("NATL", natl)):
            m = box_mask(lat, lon, *box)
            z = geo_vorticity(p, lat, lon)
            zz = z[m]; zz = zz[np.isfinite(zz)]
            zp = zz[zz > 0]; zn = zz[zz < 0]
            rec[f"A_{tag}"] = float(zp.mean() / abs(zn.mean())) if zp.size and zn.size else None
            rec[f"skew_{tag}"] = float(((zz - zz.mean()) ** 3).mean() / (zz.std() ** 3 + 1e-30))
        rows.append(rec)
    return rows
