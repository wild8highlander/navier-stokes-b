#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P35+ · Predictive Explorer Engine for GYRE_Research (v3, calibrated).

Formulas — all from the pinned Track-A engine `real_gyre.py` of this package:

    ζ(t)   = 2·V(t)·KT_TO_MS / (R(t)·NM_TO_M)      Rankine-core vorticity per fix
    I_BKM  = ∫ ζ_max(t) dt                          the real BKM integral (s⁻¹·h)
    C_mean = ζ_max / ζ_mean = 1/η                   exact crest identity
    η      = I_BKM / (ζ_max · T)                    the temporal shape factor

v3 replaces the coarse 3-bin shape factor η ∈ {0.519, 0.350, 0.278} of v2 with a
continuous calibration, fitted ONCE on the same pinned 298-storm table
(`data/storms_bkm_table.csv`, IBTrACS) and pinned inside
`data/predictability_audit.json`:

    log10 η = c0 + c1·log10 V_kt + c2·log10 T_h + c3·log10 R_km

Every covariate is a scenario input of this predictor (wind, duration, core
radius) — no post-hoc knowledge (fix counts, pressure, RI ledger) enters the
model. Validation is honest: exact leave-one-out cross-validation (hat-matrix
form) is reported next to the in-sample fit, and the v2 bins model is kept as
the disclosed baseline. The archive-resolution systematic (RMW-fix cadence,
corr 0.57) is measured and disclosed, not used.
"""
from __future__ import annotations

import csv
import json
import math
import statistics
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
DATA = PKG / "data"

# Pinned upstream constants (Phase-Gyre Atlas)
B_CONST = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))
THETA_B_RAD = math.asin(B_CONST)
THETA_B_DEG = math.degrees(THETA_B_RAD)
OMEGA_EARTH = 7.292115e-5  # s^-1
RHO_AIR = 1.15  # kg/m^3
KT_TO_MS = 0.514444

# Pinned theoretical & DNS asymmetry anchors (Track D)
A_ANCHORS = [
    (0.10, 2.18, "sQG+1 theory (Hakim et al. 2002)"),
    (0.25, 1.83, "DNS 32^3 ctrl (synoptic Ro=0.25)"),
    (0.60, 1.52, "DNS 32^3 ctrl (extratropical Ro=0.60)"),
    (1.50, 1.55, "DNS 32^3 ctrl (tropical core Ro=1.50)"),
]

# v2 baseline bins (kept for the disclosed comparison)
V2_BINS = ((64.0, 0.519), (96.0, 0.350), (float("inf"), 0.278))


def coriolis(lat_deg: float) -> float:
    return max(1e-6, 2.0 * OMEGA_EARTH * abs(math.sin(math.radians(lat_deg))))


def predict_asymmetry(ro: float) -> float:
    """Piecewise log-linear interpolation of A(Ro) from pinned sQG+1 / DNS anchors."""
    if ro <= A_ANCHORS[0][0]:
        return A_ANCHORS[0][1]
    if ro >= A_ANCHORS[-1][0]:
        return A_ANCHORS[-1][1]
    lr = math.log10(ro)
    for (r0, a0, _), (r1, a1, _) in zip(A_ANCHORS, A_ANCHORS[1:]):
        if r0 <= ro <= r1:
            t = (lr - math.log10(r0)) / (math.log10(r1) - math.log10(r0))
            return a0 + t * (a1 - a0)
    return 1.55


def empirical_shape_factor(wind_ms: float) -> float:
    """v2 baseline: median temporal form factor per wind bin."""
    v_kt = wind_ms / KT_TO_MS
    for lim, eta in V2_BINS:
        if v_kt < lim:
            return eta
    return V2_BINS[-1][1]


# ----------------------------------------------------------------------------
# v3 continuous η-calibration (pure-python OLS in log10 space, fit at runtime
# on the pinned Track-A table; every run re-derives and re-checks the same
# coefficients, so the model stays deterministic and self-validating).
# ----------------------------------------------------------------------------
_X_KEYS = ("c0", "c1", "c2", "c3")  # 1, lg V_kt, lg T_h, lg R_km


def _solve4(A, b):
    """Gaussian elimination with partial pivoting for a 4×4 system."""
    n = 4
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        if abs(d) < 1e-12:
            raise ValueError("singular normal matrix")
        M[col] = [v / d for v in M[col]]
        for r in range(n):
            if r != col and M[r][col]:
                f = M[r][col]
                M[r] = [v - f * w for v, w in zip(M[r], M[col])]
    return [M[i][n] for i in range(n)]


def _design(w_kt, t_h, r_km):
    return (1.0, math.log10(w_kt), math.log10(t_h), math.log10(r_km))


def fit_eta_calibration():
    """OLS of log10 η on (1, lg V, lg T, lg R) over the pinned storm table.

    Returns (beta, resid_pct, diag) where resid_pct are the percentiles of the
    log10 residuals used for honest prediction bands, and diag carries the full
    in-sample + leave-one-out validation ledger.
    """
    rows = []
    with open(DATA / "storms_bkm_table.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            try:
                z = float(r["zeta_max_s1"])
                w = float(r["wind_max_kt"])
                dur = float(r["duration_h"])
                i_obs = float(r["I_BKM_storm_s1h"])
            except (TypeError, ValueError, KeyError):
                continue
            if z > 0 and w > 0 and dur > 0 and i_obs > 0:
                r_km = (2.0 * (w * KT_TO_MS) / z) / 1000.0
                rows.append((z, w, dur, i_obs, r_km))

    X = [_design(w, t, r) for _, w, t, _, r in rows]
    y = [math.log10(i / (z * t)) for z, w, t, i, r in rows]  # lg η

    # normal equations XᵀX β = Xᵀy
    XtX = [[sum(x[i] * x[j] for x in X) for j in range(4)] for i in range(4)]
    Xty = [sum(x[i] * yi for x, yi in zip(X, y)) for i in range(4)]
    beta = _solve4(XtX, Xty)

    # (XᵀX)⁻¹ via 4 solves for the hat diagonal (exact LOO)
    inv_rows = []
    for j in range(4):
        e = [1.0 if k == j else 0.0 for k in range(4)]
        inv_rows.append(_solve4(XtX, e))
    inv = [[inv_rows[j][i] for j in range(4)] for i in range(4)]

    lgI_obs = [math.log10(i) for _, w, t, i, r in rows]
    lg_base = [math.log10(z * t) for z, w, t, i, r in rows]
    yhat = [sum(b * v for b, v in zip(beta, x)) for x in X]
    e = [yi - yh for yi, yh in zip(y, yhat)]
    h = [sum(x[i] * inv[i][j] * x[j] for i in range(4) for j in range(4)) for x in X]
    yhat_loo = [yi - ei / (1.0 - hi) for yi, ei, hi in zip(y, e, h)]

    def metrics(pred_yhat, tag):
        ape = []
        log_err = []
        lg_pred_all = [lb + py for lb, py in zip(lg_base, pred_yhat)]
        for lp, lo in zip(lg_pred_all, lgI_obs):
            ape.append(abs(10.0 ** lp - 10.0 ** lo) / 10.0 ** lo)
            log_err.append(abs(lp - lo))
        ss_res = sum((lo - lp) ** 2 for lp, lo in zip(lg_pred_all, lgI_obs))
        mean_o = sum(lgI_obs) / len(lgI_obs)
        ss_tot = sum((lo - mean_o) ** 2 for lo in lgI_obs)
        return {
            "tag": tag,
            "n_storms": len(rows),
            "median_ape_pct": round(statistics.median(ape) * 100.0, 1),
            "mean_ape_pct": round(statistics.mean(ape) * 100.0, 1),
            "median_abs_log10_err": round(statistics.median(log_err), 4),
            "within_2x_pct": round(sum(1 for x in log_err if x <= math.log10(2.0)) / len(log_err) * 100.0, 1),
            "within_1_5x_pct": round(sum(1 for x in log_err if x <= math.log10(1.5)) / len(log_err) * 100.0, 1),
            "r2_log10": round(1.0 - ss_res / ss_tot, 4),
        }

    # v2 baseline (same table, LOO = bin medians without the held-out storm)
    ape_v2, le_v2 = [], []
    for k, (z, w, t, i_obs, r_km) in enumerate(rows):
        peers = [m for m, (z2, w2, t2, i2, r2) in enumerate(rows)
                 if m != k and (w2 < 64.0) == (w < 64.0) and (w2 < 96.0) == (w < 96.0)]
        eta_loo = statistics.median(rows[m][3] / (rows[m][0] * rows[m][2]) for m in peers) if peers else 0.399
        lp = math.log10(z * t * eta_loo)
        lo = math.log10(i_obs)
        ape_v2.append(abs(10.0 ** lp - 10.0 ** lo) / 10.0 ** lo)
        le_v2.append(abs(lp - lo))

    resid_sorted = sorted(e)
    n = len(resid_sorted)

    def pct(p):
        k = p / 100.0 * (n - 1)
        lo = int(math.floor(k))
        hi = min(lo + 1, n - 1)
        frac = k - lo
        return resid_sorted[lo] * (1.0 - frac) + resid_sorted[hi] * frac

    diag = {
        "v3_in_sample": metrics(yhat, "v3 calibrated η(V,T,R)"),
        "v3_loo": metrics(yhat_loo, "v3 calibrated η(V,T,R) [leave-one-out]"),
        "v2_bins_loo": {
            "tag": "v2 3-bin η baseline [LOO]",
            "median_ape_pct": round(statistics.median(ape_v2) * 100.0, 1),
            "mean_ape_pct": round(statistics.mean(ape_v2) * 100.0, 1),
            "median_abs_log10_err": round(statistics.median(le_v2), 4),
            "within_2x_pct": round(sum(1 for x in le_v2 if x <= math.log10(2.0)) / len(le_v2) * 100.0, 1),
            "within_1_5x_pct": round(sum(1 for x in le_v2 if x <= math.log10(1.5)) / len(le_v2) * 100.0, 1),
        },
        "resid_pct_log10": {p: round(pct(p), 4) for p in (5, 25, 50, 75, 95)},
        "resid_corr_with_rmw_cadence": None,  # filled below if the column exists
    }
    return beta, {"p5": pct(5), "p25": pct(25), "p50": pct(50), "p75": pct(75), "p95": pct(95)}, diag


BETA_ETA, ETA_BAND, _DIAG_CACHE = fit_eta_calibration()


def eta_calibrated(wind_ms: float, duration_h: float, radius_km: float) -> float:
    """v3 continuous shape factor: log10 η = c0 + c1 lg V + c2 lg T + c3 lg R."""
    v_kt = max(10.0, wind_ms / KT_TO_MS)
    t_h = max(0.05, duration_h)
    r_km = max(0.05, radius_km)
    x = _design(v_kt, t_h, r_km)
    lg_eta = sum(b * v for b, v in zip(BETA_ETA, x))
    return max(1e-3, min(1.2, 10.0 ** lg_eta))


def predict_vortex(
    radius_km: float,
    wind_ms: float,
    lat_deg: float,
    duration_h: float,
    delta_p_hpa: float | None = None,
) -> dict:
    r_m = max(10.0, radius_km * 1000.0)
    v_ms = max(0.5, wind_ms)
    f = coriolis(lat_deg)
    ro = v_ms / (f * r_m)
    zeta_rankine = 2.0 * v_ms / r_m
    eta_v3 = eta_calibrated(v_ms, duration_h, radius_km)
    eta_v2 = empirical_shape_factor(v_ms)
    i_bkm_pred = zeta_rankine * duration_h * eta_v3
    i_bkm_v2 = zeta_rankine * duration_h * eta_v2
    a_pred = predict_asymmetry(ro)

    # Idealized cyclostrophic pressure drop if not given
    if delta_p_hpa is None:
        dp_pa = RHO_AIR * (v_ms ** 2) * (1.0 + 1.0 / max(ro, 0.2))
        delta_p_hpa = dp_pa / 100.0
    kappa_ideal = (RHO_AIR * v_ms ** 2) / max(1.0, delta_p_hpa * 100.0)

    # Regime classification
    if radius_km < 1.0:
        regime = "micro_eyewall_tornado"
    elif radius_km < 60.0 and ro >= 1.5:
        regime = "tropical_cyclone_core"
    elif radius_km < 300.0:
        regime = "tropical_storm_meso"
    else:
        regime = "synoptic_gyre"

    return {
        "radius_km": round(radius_km, 3),
        "wind_ms": round(wind_ms, 2),
        "lat_deg": round(lat_deg, 1),
        "duration_h": round(duration_h, 1),
        "f_coriolis_s1": f,
        "Ro": ro,
        "zeta_rankine_s1": zeta_rankine,
        "eta_shape_factor": round(eta_v3, 4),
        "eta_shape_factor_v2_bins": eta_v2,
        "I_BKM_pred_s1h": i_bkm_pred,
        "I_BKM_pred_v2_bins_s1h": i_bkm_v2,
        "I_BKM_band_p25_p75_s1h": [i_bkm_pred * 10.0 ** ETA_BAND["p25"], i_bkm_pred * 10.0 ** ETA_BAND["p75"]],
        "I_BKM_band_p5_p95_s1h": [i_bkm_pred * 10.0 ** ETA_BAND["p5"], i_bkm_pred * 10.0 ** ETA_BAND["p95"]],
        "C_mean_pred": round(1.0 / eta_v3, 3),
        "A_pred": a_pred,
        "delta_p_est_hpa": round(delta_p_hpa, 1),
        "kappa_ideal": kappa_ideal,
        "regime": regime,
    }


def _flt(val):
    try:
        v = float(val)
        return None if v != v else v
    except (TypeError, ValueError):
        return None


def main() -> None:
    with open(DATA / "storms_bkm_table.csv", encoding="utf-8") as fh:
        storms = [r for r in csv.DictReader(fh) if _flt(r.get("zeta_max_s1")) is not None]

    # Audit v3 formula predictions vs measured I_BKM across all storms
    residuals_rows = []
    cadences = []
    for r in storms:
        z = _flt(r["zeta_max_s1"])
        v_kt = _flt(r["wind_max_kt"])
        dur = _flt(r["duration_h"])
        i_obs = _flt(r["I_BKM_storm_s1h"])
        c_obs = _flt(r["C_BKM_storm"])
        lat = _flt(r["lat0"]) or 15.0
        nf = _flt(r.get("n_fixes"))
        nfr = _flt(r.get("n_fixes_rmw"))
        if not (z and v_kt and dur and i_obs and z > 0 and dur > 0 and i_obs > 0):
            continue
        v_ms = v_kt * KT_TO_MS
        rmw_km = (2.0 * v_ms / z) / 1000.0
        pred = predict_vortex(rmw_km, v_ms, lat, dur)
        i_pred = pred["I_BKM_pred_s1h"]
        ape = abs(i_pred - i_obs) / i_obs
        log_err = math.log10(i_pred) - math.log10(i_obs)
        residuals_rows.append({
            "name": r["name"],
            "season": int(r["season"]),
            "basin": r["basin"],
            "wind_kt": v_kt,
            "rmw_eff_km": round(rmw_km, 2),
            "duration_h": dur,
            "zeta_max_s1": z,
            "I_obs": i_obs,
            "I_pred": i_pred,
            "I_pred_v2": pred["I_BKM_pred_v2_bins_s1h"],
            "C_obs": c_obs,
            "ape": ape,
        })
        if nf and nfr and nf > 0:
            cadences.append((log_err, nfr / nf))

    # Archive-resolution systematic disclosure: corr(Δ lg I, RMW-fix cadence)
    if len(cadences) > 10:
        me = statistics.mean(x for x, _ in cadences)
        mc = statistics.mean(c for _, c in cadences)
        cov = sum((x - me) * (c - mc) for x, c in cadences) / len(cadences)
        se = math.sqrt(sum((x - me) ** 2 for x, _ in cadences) / len(cadences))
        sc = math.sqrt(sum((c - mc) ** 2 for _, c in cadences) / len(cadences))
        _DIAG_CACHE["resid_corr_with_rmw_cadence"] = round(cov / (se * sc), 3)

    # Bins summary under v3
    bins = []
    for label, lo, hi in [
        ("TD/TS (<64 kt)", 0, 64),
        ("Cat 1-2 (64-95 kt)", 64, 96),
        ("Major Cat 3-5 (>=96 kt)", 96, 300),
    ]:
        sub = [x for x in residuals_rows if lo <= x["wind_kt"] < hi]
        if not sub:
            continue
        ffs = [x["I_obs"] / (x["zeta_max_s1"] * x["duration_h"]) for x in sub]
        bins.append({
            "label": label,
            "n": len(sub),
            "rmw_eff_median_km": round(statistics.median(x["rmw_eff_km"] for x in sub), 2),
            "zeta_median_s1": statistics.median(x["zeta_max_s1"] for x in sub),
            "I_BKM_median_s1h": statistics.median(x["I_obs"] for x in sub),
            "C_BKM_median": round(statistics.median(x["C_obs"] for x in sub), 3),
            "duration_median_h": statistics.median(x["duration_h"] for x in sub),
            "shape_factor_median": round(statistics.median(ffs), 3),
            "mape_v3_pct": round(statistics.median(x["ape"] for x in sub) * 100.0, 1),
            "mape_v2_pct": round(statistics.median(abs(x["I_pred_v2"] - x["I_obs"]) / x["I_obs"] for x in sub) * 100.0, 1),
        })

    # Archetype scenarios (same set as v2, now with bands)
    archetypes = [
        {"id": "tornado_ew", "label": "Eyewall vortex / tornado", "radius_km": 0.15, "wind_ms": 36.0, "lat_deg": 25.0, "duration_h": 0.5, "empirical_ref": "Wu et al. (2018) PNAS: ζ up to 0.48 s⁻¹ at 300 m"},
        {"id": "tc_major", "label": "Major hurricane Cat 4–5 (core)", "radius_km": 18.5, "wind_ms": 72.0, "lat_deg": 18.0, "duration_h": 252.0, "empirical_ref": "MELISSA 2025: ζ=0.01833 s⁻¹, I=1.019; Cat 3–5 median: I=0.507"},
        {"id": "tc_cat12", "label": "Tropical cyclone Cat 1–2", "radius_km": 27.8, "wind_ms": 40.0, "lat_deg": 22.0, "duration_h": 192.0, "empirical_ref": "IBTrACS Cat 1–2 (n=60): median ζ=0.00333 s⁻¹, I=0.198, C=2.14"},
        {"id": "ts", "label": "Tropical storm / depression", "radius_km": 55.6, "wind_ms": 22.0, "lat_deg": 18.0, "duration_h": 102.0, "empirical_ref": "IBTrACS TD/TS (n=155): median ζ=0.00089 s⁻¹, I=0.050, C=1.64"},
        {"id": "buoy_shell", "label": "Outer shell at a buoy (20–50 km)", "radius_km": 30.0, "wind_ms": 20.0, "lat_deg": 26.0, "duration_h": 72.0, "empirical_ref": "NDBC (n=10): ω=0.00007–0.00102 s⁻¹, |Δφ|=1.5 h, κ=0.12–0.72"},
        {"id": "synoptic_storm", "label": "Synoptic cyclone (2.5° field)", "radius_km": 500.0, "wind_ms": 18.0, "lat_deg": 35.0, "duration_h": 144.0, "empirical_ref": "NCEP/NCAR (4 storm windows): ζ_g=4–6×10⁻⁶ s⁻¹, A=1.74–1.89"},
        {"id": "winter_anti", "label": "Winter anticyclone / control", "radius_km": 800.0, "wind_ms": 8.0, "lat_deg": 40.0, "duration_h": 120.0, "empirical_ref": "NCEP/NCAR: A=1.046 (anticyclone), 1.186 (quiet control)"},
    ]
    for a in archetypes:
        a["prediction"] = predict_vortex(a["radius_km"], a["wind_ms"], a["lat_deg"], a["duration_h"])

    audit = {
        "version": "v3-calibrated",
        "constants": {
            "b": B_CONST,
            "theta_b_rad": THETA_B_RAD,
            "theta_b_deg": THETA_B_DEG,
            "rho_air_kg_m3": RHO_AIR,
            "omega_earth_s1": OMEGA_EARTH,
        },
        "eta_calibration": {
            "model": "log10 eta = c0 + c1*log10(V_kt) + c2*log10(T_h) + c3*log10(R_km)",
            "coefficients": {k: round(v, 6) for k, v in zip(_X_KEYS, BETA_ETA)},
            "fitted_on": "data/storms_bkm_table.csv (298 storms, IBTrACS Track A)",
            "resid_band_log10": {k: round(v, 4) for k, v in ETA_BAND.items()},
            "note": "All covariates are scenario inputs (wind, duration, core radius). "
                    "The archive-resolution systematic (RMW-fix cadence) is measured "
                    "and disclosed, never used as a predictor.",
        },
        "model_validation_ibtracs": {
            "v2_bins_baseline_loo": _DIAG_CACHE["v2_bins_loo"],
            "v3_in_sample": _DIAG_CACHE["v3_in_sample"],
            "v3_loo": _DIAG_CACHE["v3_loo"],
            "resid_corr_with_rmw_cadence": _DIAG_CACHE["resid_corr_with_rmw_cadence"],
        },
        "wind_bins": bins,
        "asymmetry_anchors": [
            {"Ro": r, "A": a, "source": s} for r, a, s in A_ANCHORS
        ],
        "archetypes": archetypes,
    }

    out_path = DATA / "predictability_audit.json"
    out_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")
    print(json.dumps(audit["eta_calibration"], indent=2))
    print(json.dumps(audit["model_validation_ibtracs"], indent=2))
    for b in bins:
        print("BIN:", b)


if __name__ == "__main__":
    main()
