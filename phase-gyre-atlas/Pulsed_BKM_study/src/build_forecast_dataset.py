#!/usr/bin/env python3
"""Build the forecast dataset for the unified predicting laboratory.

Reads the pinned archives of the atlas and writes ONE compact JSON artefact
that the browser-side forecast engine (src/forecast.js) consumes:

  * data/bkm_multiparam_sweep.json     - the 12-run Taylor-Green pulse sweep
  * data/bkm_unified_results.json       - the constants and the Re-scaling table
  * data/v2_pulsed_qr_spectrum.json     - the Q-R invariants and the spectrum
  * data/bkm_taylor_green_timeseries.csv - the backtesting target series
  * ../../Cyclone_3D_lab/data/dns_summary.json - the dipole run's QR sample

    python3 src/build_forecast_dataset.py          # -> data/forecast_dataset.json
    python3 src/build_forecast_dataset.py --check   # + a short self-report
"""
import argparse
import csv
import datetime
import hashlib
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
DIPOLE = os.path.join(os.path.dirname(ROOT), "Cyclone_3D_lab", "data")

SOURCES = [
    "data/bkm_multiparam_sweep.json",
    "data/bkm_unified_results.json",
    "data/v2_pulsed_qr_spectrum.json",
    "data/bkm_taylor_green_timeseries.csv",
    "data/bkm_re_scaling_unified.csv",
    "../Cyclone_3D_lab/data/dns_summary.json",
]


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def r5(x):
    if x is None:
        return None
    if isinstance(x, (list, tuple)):
        return [r5(v) for v in x]
    if isinstance(x, bool):
        return x
    if isinstance(x, (int, float)):
        if isinstance(x, int):
            return x
        return float(f"{x:.6g}")
    return x


def percentiles(values, ps=(1, 5, 50, 95, 99)):
    v = sorted(float(x) for x in values)
    n = len(v)
    out = {}
    for p in ps:
        if n == 0:
            out["p%02d" % p] = None
            continue
        k = (p / 100.0) * (n - 1)
        lo = int(math.floor(k))
        hi = min(lo + 1, n - 1)
        out["p%02d" % p] = v[lo] + (v[hi] - v[lo]) * (k - lo)
    out["min"] = v[0] if n else None
    out["max"] = v[-1] if n else None
    out["mean"] = sum(v) / n if n else None
    return out


def fit_power_law(xs, ys):
    """log-log least squares: y = a * x**p. Returns a, p, r2 (or None)."""
    pts = [(float(x), float(y)) for x, y in zip(xs, ys) if x and y is not None and x > 0]
    if len(pts) < 2:
        return None
    # signed fit: the law is fitted on |y| and the sign is carried by a
    lx = [math.log10(p[0]) for p in pts]
    ly = [math.log10(abs(p[1])) for p in pts]
    n = len(pts)
    mx = sum(lx) / n
    my = sum(ly) / n
    sxx = sum((a - mx) ** 2 for a in lx)
    if sxx == 0:
        return None
    sxy = sum((lx[i] - mx) * (ly[i] - my) for i in range(n))
    p = sxy / sxx
    intercept = my - p * mx
    a = 10.0 ** intercept
    if all(p[1] < 0 for p in pts):
        a = -a
    ss_tot = sum((y - my) ** 2 for y in ly)
    if ss_tot == 0:
        # a flat family (the brake clamps the peak to the same value at every
        # Reynolds number): the exponent is undefined, the level is exact
        return {"form": "y = const", "a": a, "p": 0.0, "r2": None, "n": n,
                "note": "the archived values are identical - the exponent is undefined"}
    ss_res = sum((ly[i] - (intercept + p * lx[i])) ** 2 for i in range(n))
    r2 = 1.0 - ss_res / ss_tot
    return {"form": "y = a * x**p", "a": a, "p": p, "r2": r2, "n": n}


def build():
    src_meta = []
    for rel in SOURCES:
        path = os.path.normpath(os.path.join(ROOT, rel))
        if os.path.isfile(path):
            src_meta.append({"path": rel, "sha256": sha256(path), "bytes": os.path.getsize(path)})

    with open(os.path.join(DATA, "bkm_multiparam_sweep.json"), encoding="utf-8") as f:
        sweep = json.load(f)
    with open(os.path.join(DATA, "bkm_unified_results.json"), encoding="utf-8") as f:
        unified = json.load(f)
    with open(os.path.join(DATA, "v2_pulsed_qr_spectrum.json"), encoding="utf-8") as f:
        qrspec = json.load(f)

    # ---------------- regimes: the labelled points of the sweep ----------------
    regimes = []
    for run in sweep["runs"]:
        summary = run["summary"]
        alignment = run.get("alignment") or {}
        regimes.append({
            "id": "re%d_%s_g%g" % (run["Re"], run["mode"], run["gain"]),
            "family": "taylor_green",
            "Re": run["Re"],
            "nu": run["nu"],
            "mode": run["mode"],
            "gain": run["gain"],
            "kicks": run["kicks"],
            "targets": {
                "Omega_peak": summary["Omega_peak"],
                "t_Omega_peak": summary["t_Omega_peak"],
                "w_inf_peak": summary["w_inf_peak"],
                "t_w_inf_peak": summary["t_w_inf_peak"],
                "I_BKM_final": summary["I_BKM_final"],
                "C_BKM_max": summary["C_BKM_max"],
                "eps_peak": summary["eps_peak"],
                "t_eps_peak": summary["t_eps_peak"],
                "E_retention_pct": summary["E_retention_pct"],
                "R_eps_mean": summary["R_eps_mean"],
                "dOmega_peak_pct": summary.get("dOmega_peak_pct", 0.0),
                "dw_inf_peak_pct": summary.get("dw_inf_peak_pct", 0.0),
                "dI_BKM_pct": summary.get("dI_BKM_pct", 0.0),
                "alignment": {k: round(float(v), 5) for k, v in alignment.items()},
            },
            "trajectory": {
                "t": run["t"],
                "Omega": run["Omega"],
                "w_inf": run["w_inf"],
                "I_BKM": run["I_BKM"],
                "C_BKM": run["C_BKM"],
                "E": run["E"],
            },
        })

    # ---------------- the dipole family (Cyclone_3D_lab archive) ----------
    with open(os.path.join(DIPOLE, "dns_summary.json"), encoding="utf-8") as f:
        dipole_summary = json.load(f)
    dipole_regimes = []
    for run in dipole_summary["runs"]:
        ts = run["timeseries"]
        dipole_regimes.append({
            "id": "ro%g_%s" % (run["Ro"], run["mode"]),
            "family": "dipole",
            "Ro": run["Ro"],
            "Re": run["Re"],
            "f_star": run["f_star"],
            "mode": run["mode"],
            "gain": 0.0 if run["mode"] == "ctrl" else 1.0,
            "kicks": 0,
            "targets": {
                "Omega_peak": run["Omega_peak"],
                "t_Omega_peak": run.get("t_peak"),
                "w_inf_peak": run["wmax_peak"],
                "t_w_inf_peak": run.get("t_peak"),
                "I_BKM_final": run["I_BKM"],
                "C_BKM_max": None,
                "eps_peak": None,
                "t_eps_peak": None,
                "E_retention_pct": 100.0 * run["E_final"] / run["E0"],
                "R_eps_mean": run.get("R_eps"),
                "dOmega_peak_pct": run.get("dOmega_pct", 0.0),
                "dw_inf_peak_pct": run.get("dwmax_pct", 0.0),
                "dI_BKM_pct": run.get("dIBKM_pct", 0.0),
                "alignment": {},
            },
            "trajectory": {
                "t": ts["t"],
                "Omega": ts["Omega"],
                "w_inf": ts["wmax"],
                "I_BKM": ts["I_BKM"],
                "C_BKM": [],
                "E": [],
            },
        })
    regimes.extend(dipole_regimes)

    # ---------------- scaling laws ----------------
    scaling = {}

    anchors = unified.get("unified_re_scaling") or []
    law = fit_power_law([a["Re_lambda"] for a in anchors], [a["Omega1_over_Omega0"] for a in anchors])
    scaling["omega1_over_omega0_vs_re_lambda"] = {
        "law": law,
        "anchors": anchors,
        "note": "P34EN/P33EN archives: the phase-gyre enstrophy response vs Re_lambda.",
    }

    families = {}
    for reg in regimes:
        families.setdefault((reg["family"], reg["mode"], reg["gain"]), []).append(reg)
    per_family = {}
    for (family, mode, gain), regs in families.items():
        key = "%s|%s_g%g" % (family, mode, gain)
        # the independent variable of the family: Reynolds number for the
        # Taylor-Green sweep, Rossby number for the cyclone-anticyclone dipole
        variable = "Ro" if family == "dipole" else "Re"
        entry = {"variable": variable, "Re": [r["Re"] for r in regs],
                 "Ro": [r.get("Ro") for r in regs]}
        for field in ("Omega_peak", "w_inf_peak", "I_BKM_final", "E_retention_pct"):
            vals = [r["targets"][field] for r in regs]
            entry[field] = {"values": vals,
                            "law": fit_power_law([r[variable] for r in regs], vals)}
        # the brake effect itself (brake minus control at the same Re)
        entry["dOmega_peak_pct"] = {"values": [r["targets"]["dOmega_peak_pct"] for r in regs]}
        per_family[key] = entry
    scaling["per_family"] = per_family

    # the universal brake response: Omega1/Omega0 of the archive families
    # the dipole family: Omega_peak ~ a * Ro^p, one law per protocol
    dipole_families = {}
    for reg in dipole_regimes:
        dipole_families.setdefault(reg["mode"], []).append(reg)
    scaling["dipole_per_protocol"] = {}
    for mode, regs in dipole_families.items():
        regs.sort(key=lambda r: r["Ro"])
        entry = {"variable": "Ro", "Ro": [r["Ro"] for r in regs], "Re": [r["Re"] for r in regs]}
        for field in ("Omega_peak", "w_inf_peak", "I_BKM_final"):
            vals = [r["targets"][field] for r in regs]
            entry[field] = {"values": vals, "law": fit_power_law([r["Ro"] for r in regs], vals)}
        scaling["dipole_per_protocol"][mode] = entry

    scaling["brake_response"] = {
        "anchor_table": [
            {"Re": 500, "mode": "const_bkm", "dOmega_peak_pct": -19.603},
            {"Re": 1000, "mode": "const_bkm", "dOmega_peak_pct": -13.245},
            {"Re": 1600, "mode": "const_bkm", "dOmega_peak_pct": -15.773},
            {"Re": 500, "mode": "pulsed_gate", "dOmega_peak_pct": -6.797},
            {"Re": 1000, "mode": "pulsed_gate", "dOmega_peak_pct": -4.317},
            {"Re": 1600, "mode": "pulsed_gate", "dOmega_peak_pct": -3.786},
        ],
    }

    # ---------------- Q-R envelopes ----------------
    qr_runs = []
    for run in qrspec["runs"]:
        q8 = run.get("qr_t8")
        if not q8:
            continue
        qr_runs.append({
            "id": "re%d_%s" % (run["Re"], run["mode"]),
            "Re": run["Re"],
            "mode": run["mode"],
            "Q": {"p01": q8.get("Q_p01"), "p99": q8.get("Q_p99"), "min": q8.get("Q_min"),
                  "max": q8.get("Q_max"), "std": q8.get("Q_std")},
            "R": {"p01": q8.get("R_p01"), "p99": q8.get("R_p99"), "std": q8.get("R_std"),
                  "min": q8.get("R_min"), "max": q8.get("R_max")},
            "vortex_stretching_frac": q8.get("vortex_stretching_frac"),
            "D_pos_frac": q8.get("D_pos_frac"),
            "protocol": "full field (32^3 = 32768 cells) at t = 8.0, spectral velocity gradient",
            # the archive normalises the invariants: Qn = Q/(Omega/2),
            # Rn = R/(Omega/2)^1.5 — the live side must do the same
            "compare": {
                "statistic": "full",
                "normalised": True,
                "normalisation": "Q / (Omega/2), R / (Omega/2)^1.5",
                "Q": {"p99": q8.get("Q_p99"), "max": q8.get("Q_max"),
                      "p01": q8.get("Q_p01"), "min": q8.get("Q_min")},
                "R": {"p99": q8.get("R_p99"), "max": q8.get("R_max"),
                      "p01": q8.get("R_p01"), "min": q8.get("R_min")},
                "vortex_stretching_frac": q8.get("vortex_stretching_frac"),
                "D_pos_frac": q8.get("D_pos_frac"),
            },
        })
    qr_envelope = {
        "taylor_green": {
            "coverage": "Re = 1600 only (the archive computes the invariants at the peak t = 8.0)",
            "statistic": "full",
            "normalised": True,
            "protocol": "full field (32^3 = 32768 cells), spectral velocity gradient, at t = 8.0",
            "runs": qr_runs,
            "rule": {
                "ok": "|Q| <= Q_p99 and |R| <= R_p99",
                "warn": "between p99 and the observed extremum",
                "out": "beyond the observed extremum, or D = 27R^2/4 + Q^3 > 0 (vortex stretching)",
            },
        }
    }

    # the dipole family: the archive's own QR sample (dns_summary.json)
    with open(os.path.join(DIPOLE, "dns_summary.json"), encoding="utf-8") as f:
        dipole_summary = json.load(f)
    dipole_runs = []
    for run in dipole_summary["runs"]:
        sample = run.get("qr_sample") or {}
        Q = sample.get("Q") or []
        R = sample.get("R") or []
        if not Q:
            continue
        d_pos = 0
        vortex = 0
        for q, rr in zip(Q, R):
            if (27.0 / 4.0) * rr * rr + q ** 3 > 0:
                d_pos += 1
            if q > 0 and rr < 0:
                vortex += 1
        dipole_runs.append({
            "id": "ro%g_%s" % (run["Ro"], run["mode"]),
            "Ro": run["Ro"],
            "Re": run["Re"],
            "mode": run["mode"],
            "Q": percentiles(Q),
            "R": percentiles(R),
            "D_pos_frac": d_pos / max(len(Q), 1),
            "frac_Q_pos": run.get("frac_Q_pos"),
            "frac_vortex_stretch": run.get("frac_vortex_stretch"),
            "frac_strain_stretch": run.get("frac_strain_stretch"),
            "protocol": "3000-cell subsample of the final field "
                        "(numpy default_rng(42).choice(..., 3000, replace=False)), "
                        "spectral velocity gradient",
            # the dipole archive keeps the invariants RAW — no normalisation
            "compare": {
                "statistic": "sample3000",
                "normalised": False,
                "normalisation": None,
                "Q": percentiles(Q),
                "R": percentiles(R),
                "D_pos_frac": d_pos / max(len(Q), 1),
                "vortex_stretching_frac": vortex / max(len(Q), 1),
            },
        })
    qr_envelope["dipole"] = {
        "coverage": "all nine pinned dipole runs (Ro 0.25/0.60/1.50 x 3 controls)",
        "statistic": "sample3000",
        "normalised": False,
        "protocol": "3000-cell subsample (the archive protocol), spectral velocity gradient, "
                    "of the peak state",
        "runs": dipole_runs,
        "rule": {
            "ok": "|Q| <= Q_p99 and |R| <= R_p99",
            "warn": "between p99 and the observed extremum",
            "out": "beyond the observed extremum, or D = 27R^2/4 + Q^3 > 0 (vortex stretching)",
        },
    }

    # ---------------- backtesting target: the Taylor-Green time series ------
    series = []
    with open(os.path.join(DATA, "bkm_taylor_green_timeseries.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            series.append({
                "dataset": row["dataset"],
                "case": row["case"],
                "t": float(row["t"]),
                "Omega": float(row["Omega"]),
                "w_inf": float(row["w_inf"]),
                "w_rms": float(row["w_rms"]),
                "C_BKM": float(row["C_BKM"]),
                "I_BKM": float(row["I_BKM"]),
                "dlnw_dt": float(row["dlnw_dt"]),
            })
    cases = {}
    for row in series:
        cases.setdefault((row["dataset"], row["case"]), []).append(row)
    for key in cases:
        cases[key].sort(key=lambda r: r["t"])
    tg = []
    for (dataset, case), rows in sorted(cases.items()):
        tg.append({
            "dataset": dataset,
            "case": case,
            "t": [r["t"] for r in rows],
            "Omega": [r["Omega"] for r in rows],
            "w_inf": [r["w_inf"] for r in rows],
            "I_BKM": [r["I_BKM"] for r in rows],
        })

    # ---------------- bounds + normalisation ----------------
    res = [r["Re"] for r in regimes]
    gains = sorted(set(r["gain"] for r in regimes))
    all_om = [v for reg in regimes for v in reg["trajectory"]["Omega"]]
    tg_om = [v for reg in regimes if reg.get("family") != "dipole" for v in reg["trajectory"]["Omega"]]
    dip_om = [v for reg in regimes if reg.get("family") == "dipole" for v in reg["trajectory"]["Omega"]]
    all_w = [v for reg in regimes for v in reg["trajectory"]["w_inf"]]
    all_i = [v for reg in regimes for v in reg["trajectory"]["I_BKM"]]

    def norm(vals):
        n = len(vals)
        mean = sum(vals) / n
        var = sum((v - mean) ** 2 for v in vals) / max(n - 1, 1)
        return {"min": min(vals), "max": max(vals), "mean": mean, "std": math.sqrt(var)}

    dataset = {
        "schema": "nsb.forecast-dataset/1",
        "meta": {
            "created": datetime.date.today().isoformat(),
            "generator": "Pulsed_BKM_study/src/build_forecast_dataset.py",
            "sources": src_meta,
            "grid": sweep["meta"]["grid"],
            "dt": sweep["meta"]["dt"],
            "t_end": sweep["meta"]["t_end"],
            "b": unified["constants"]["b"],
            "theta_b_rad": unified["constants"]["theta_b_rad"],
            "theta_b_deg": unified["constants"]["theta_b_deg"],
            "units": {
                "Omega": "enstrophy, non-dimensional (1/t)",
                "w_inf": "sup norm of the vorticity, non-dimensional",
                "I_BKM": "time integral of ||w||_inf, non-dimensional",
                "C_BKM": "||w||_inf / w_rms",
                "Re": "1/nu",
                "t": "non-dimensional solver time",
            },
            "families": {
                "taylor_green": "the pulse sweep (this dataset's training family)",
                "dipole": "the Cyclone_3D_lab cyclone-anticyclone dipole (a different flow)",
            },
        },
        "bounds": {
            "Re": [min(res), max(res)],
            "Ro": [min(r["Ro"] for r in dipole_regimes), max(r["Ro"] for r in dipole_regimes)],
            "t": [0.0, sweep["meta"]["t_end"]],
            "gain": [min(gains), max(gains)],
            "modes": sorted(set(r["mode"] for r in regimes)),
        },
        "regimes": regimes,
        "scaling": scaling,
        "qr_envelope": qr_envelope,
        "normalization": {
            "Omega": norm(all_om),
            "Omega_taylor_green": norm(tg_om),
            "Omega_dipole": norm(dip_om),
            "w_inf": norm(all_w),
            "I_BKM": norm(all_i),
        },
        "backtest_series": tg,
        "split": {
            "train": ["re500_bkm_g0.5", "re1000_bkm_g0.5", "re1600_bkm_g0.5",
                      "re500_bkm_g1", "re1000_bkm_g1", "re1600_bkm_g1"],
            "test": ["re500_ctrl", "re1000_ctrl", "re1600_ctrl",
                     "re500_enstrophy_g0.5", "re1000_enstrophy_g0.5", "re1600_enstrophy_g0.5"],
            "note": "the train/test split covers the Taylor-Green pulse family; "
                    "the dipole family is used for the live-surrogate check",
        },
    }

    out = os.path.join(DATA, "forecast_dataset.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, separators=(",", ":"))
    return out, dataset


def report(dataset):
    print("regimes        : %d" % len(dataset["regimes"]))
    for key, entry in dataset["scaling"]["per_family"].items():
        law = entry["Omega_peak"]["law"]
        if law:
            r2 = law["r2"]
            r2s = ("R2 %.4f" % r2) if r2 is not None else "R2 n/a (flat family)"
            print("  Omega_peak ~ %.4g * Re^%.3f   (%s)  [%s]"
                  % (law["a"], law["p"], r2s, key))
    law = dataset["scaling"]["omega1_over_omega0_vs_re_lambda"]["law"]
    if law:
        r2 = law["r2"]
        r2s = ("R2 %.4f" % r2) if r2 is not None else "R2 n/a"
        print("  Omega1/Omega0 ~ %.5g * Re_lambda^%.4f (%s)"
              % (law["a"], law["p"], r2s))
    print("qr envelope    : taylor_green %d run(s), dipole %d run(s)"
          % (len(dataset["qr_envelope"]["taylor_green"]["runs"]),
             len(dataset["qr_envelope"]["dipole"]["runs"])))
    print("backtest series: %d case(s)" % len(dataset["backtest_series"]))
    print("bounds         : Re %s, gain %s"
          % (dataset["bounds"]["Re"], dataset["bounds"]["gain"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    path, ds = build()
    print("written: %s (%.1f KB)" % (path, os.path.getsize(path) / 1024.0))
    if args.check:
        report(ds)
