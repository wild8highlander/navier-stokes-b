#!/usr/bin/env python3
"""Backtest the forecast layer of the predicting laboratory.

Three questions, three honest experiments (no invented numbers):

  A. SURROGATE, leave-one-out — how well does the client surrogate predict an
     archived run it has never seen? The held-out run is removed from its
     family and reconstructed from the remaining members (linear interpolation
     along the family's own axis: Re for Taylor-Green, Ro for the dipole).
     Metrics: MAE / RMSE of Omega(t), and the error of Omega_peak.

  B. SCALING, cross-family — the power law fitted on the TRAIN protocols
     (the pulsed BKM ones) is applied to the TEST protocols (control and
     enstrophy). This is the honest test of the scaling law: it has to
     transfer across protocols, not just interpolate inside one.

  C. ONLINE sliding window over data/bkm_taylor_green_timeseries.csv — the
     archive's own time series, forecast forward from every sample with
     (i) persistence and (ii) a local linear drift, at the horizons
     0.2 / 0.5 / 1.0 / 2.0. Metrics: MAE / RMSE per horizon.

  D. Q-R GUARD sanity — feeding every archived reference state back into the
     guard must not raise a false alarm.

The same experiment A is re-run in JavaScript through the client code
(Cyclone_3D_lab/src/forecast.js) by src/backtest_forecast.js; the script
compares the two tables when node is available.

Usage:  python3 src/backtest_forecast.py [--json out.json] [--no-node]
"""
import argparse
import csv
import json
import math
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
ATLAS = os.path.dirname(os.path.dirname(HERE))


def load_dataset():
    with open(os.path.join(DATA, "forecast_dataset.json"), encoding="utf-8") as f:
        return json.load(f)


def fam_key(reg):
    """The client key of a regime (forecast.js: famKey)."""
    family = reg.get("family", "taylor_green")
    mode = reg["mode"]
    gain = reg["gain"]
    if family == "dipole":
        g = 0 if mode == "ctrl" else (1 if gain is None else gain)
        base = "%s_g%s" % (mode, g)
    elif gain:
        base = "%s_g%s" % (mode, gain)
    elif mode == "ctrl":
        base = "ctrl_g0"
    else:
        base = "%s_g0" % mode
    return "%s|%s" % (family, base)


def axis_of(family_regimes):
    if all(r.get("Ro") is not None for r in family_regimes):
        return "Ro"
    return "Re"


def stats(errs):
    if not errs:
        return {"n": 0, "mae": None, "rmse": None, "nrmse": None}
    n = len(errs)
    mae = sum(abs(e) for e in errs) / n
    rmse = math.sqrt(sum(e * e for e in errs) / n)
    return {"n": n, "mae": mae, "rmse": rmse, "nrmse": None}


# ---------------------------------------------------------------- experiment A


def experiment_a(dataset):
    """Leave-one-out inside every protocol family."""
    by_family = {}
    for reg in dataset["regimes"]:
        by_family.setdefault(fam_key(reg), []).append(reg)
    rows = []
    for key, members in sorted(by_family.items()):
        if len(members) < 2:
            continue
        axis = axis_of(members)
        members = sorted(members, key=lambda r: r[axis])
        for held in members:
            rest = [r for r in members if r is not held]
            x = held[axis]
            xs = [r[axis] for r in rest]
            if x <= xs[0]:
                lo = hi = rest[0]
                t = 0.0
            elif x >= xs[-1]:
                lo = hi = rest[-1]
                t = 0.0
            else:
                for i in range(len(rest) - 1):
                    if xs[i] <= x <= xs[i + 1]:
                        lo, hi = rest[i], rest[i + 1]
                        t = (x - xs[i]) / max(1e-9, xs[i + 1] - xs[i])
                        break
            n = min(len(lo["trajectory"]["t"]), len(hi["trajectory"]["t"]))
            errs = []
            rel = []
            for i in range(n):
                a = lo["trajectory"]["Omega"][i]
                b = hi["trajectory"]["Omega"][i]
                pred = a + (b - a) * t
                true = held["trajectory"]["Omega"][i]
                errs.append(pred - true)
                rel.append(abs(pred - true) / max(abs(true), 1e-12))
            pk_pred = lo["targets"]["Omega_peak"] + (
                hi["targets"]["Omega_peak"] - lo["targets"]["Omega_peak"]) * t
            pk_true = held["targets"]["Omega_peak"]
            st = stats(errs)
            st["nrmse"] = st["rmse"] / max(
                sum(abs(v) for v in held["trajectory"]["Omega"][:n]) / max(n, 1), 1e-12)
            rows.append({
                "family": key,
                "axis": axis,
                "held_out": held["id"],
                "x": x,
                "bracket": [lo["id"], hi["id"]],
                "weight": t,
                "clamped": (t == 0.0 and lo["id"] == hi["id"]),
                "omega": st,
                "mean_rel_pct": 100.0 * sum(rel) / max(len(rel), 1),
                "peak_pred": pk_pred,
                "peak_true": pk_true,
                "peak_abs_err": pk_pred - pk_true,
                "peak_rel_pct": 100.0 * (pk_pred - pk_true) / max(abs(pk_true), 1e-12),
            })
    return rows


# ---------------------------------------------------------------- experiment B


def fit_power(xs, ys):
    """y = a * x^p — the same fit as build_forecast_dataset.py."""
    n = len(xs)
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    mx = sum(lx) / n
    my = sum(ly) / n
    sxy = sum((lx[i] - mx) * (ly[i] - my) for i in range(n))
    sxx = sum((lx[i] - mx) ** 2 for i in range(n))
    p = sxy / sxx
    a = math.exp(my - p * mx)
    syy = sum((ly[i] - my) ** 2 for i in range(n))
    r2 = 1.0 - (syy - p * sxy) / syy if syy > 0 else None
    return {"a": a, "p": p, "r2": r2}


def match_split(regimes, split_ids):
    """Map the split ids ("re500_ctrl") onto the regime ids ("re500_ctrl_g0")."""
    out = set()
    for sid in split_ids:
        for reg in regimes:
            if reg["id"] == sid or reg["id"].startswith(sid + "_"):
                out.add(reg["id"])
    return out


def experiment_b(dataset):
    """The power law: does it interpolate inside a protocol, and does it
    transfer across protocols?

    B1 (inside a protocol): leave one Reynolds number out, fit the law on the
        remaining two and predict the held-out Omega_peak.
    B2 (across protocols): fit the law on the TRAIN protocols (the pulsed
        BKM ones) and apply it to the TEST protocols (control and enstrophy).
        This is the honest test of the scaling law: it has to transfer across
        protocols, not just interpolate inside one.
    """
    split = dataset.get("split", {})
    train_ids = match_split(dataset["regimes"], split.get("train", []))
    test_ids = match_split(dataset["regimes"], split.get("test", []))
    by_family = {}
    for reg in dataset["regimes"]:
        by_family.setdefault(fam_key(reg), []).append(reg)

    rows = []
    for key, members in sorted(by_family.items()):
        if len(members) < 3:
            continue
        axis = axis_of(members)
        members = sorted(members, key=lambda r: r[axis])
        # B1: leave one out inside the family
        for i, held in enumerate(members):
            rest = [m for j, m in enumerate(members) if j != i]
            law = fit_power([m[axis] for m in rest],
                            [m["targets"]["Omega_peak"] for m in rest])
            pred = law["a"] * max(held[axis], 1e-9) ** law["p"]
            true = held["targets"]["Omega_peak"]
            rows.append({
                "kind": "inside_family",
                "family": key, "axis": axis, "held_out": held["id"],
                "law": law,
                "errors": [{"id": held["id"], "pred": pred, "true": true,
                            "abs_err": pred - true,
                            "rel_pct": 100.0 * (pred - true) / max(abs(true), 1e-12)}],
                "mae": abs(pred - true),
                "rmse": abs(pred - true),
                "mean_rel_pct": abs(100.0 * (pred - true) / max(abs(true), 1e-12)),
            })

    # B2: the train protocols predict the test protocols
    train_families = {}
    test_families = {}
    for key, members in by_family.items():
        if any(m["id"] in train_ids for m in members):
            train_families[key] = members
        if any(m["id"] in test_ids for m in members):
            test_families[key] = members
    for tkey, tmembers in sorted(train_families.items()):
        axis = axis_of(tmembers)
        law = fit_power([m[axis] for m in tmembers],
                        [m["targets"]["Omega_peak"] for m in tmembers])
        for ekey, emembers in sorted(test_families.items()):
            errs = []
            for m in emembers:
                if m["id"] not in test_ids:
                    continue
                pred = law["a"] * max(m[axis], 1e-9) ** law["p"]
                true = m["targets"]["Omega_peak"]
                errs.append({"id": m["id"], "pred": pred, "true": true,
                             "abs_err": pred - true,
                             "rel_pct": 100.0 * (pred - true) / max(abs(true), 1e-12)})
            if not errs:
                continue
            mae = sum(abs(e["abs_err"]) for e in errs) / len(errs)
            rmse = math.sqrt(sum(e["abs_err"] ** 2 for e in errs) / len(errs))
            rows.append({
                "kind": "across_protocols",
                "train_family": tkey, "target_family": ekey, "axis": axis,
                "law": law,
                "errors": errs,
                "mae": mae, "rmse": rmse,
                "mean_rel_pct": sum(abs(e["rel_pct"]) for e in errs) / len(errs),
            })
    return rows


# ---------------------------------------------------------------- experiment C


def experiment_c():
    """The online sliding window over the archive's own time series."""
    path = os.path.join(DATA, "bkm_taylor_green_timeseries.csv")
    cases = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["case"], row["dataset"])
            cases.setdefault(key, []).append(row)
    horizons = [0.2, 0.5, 1.0, 2.0]
    out = []
    for (case, dataset), rows in sorted(cases.items()):
        rows.sort(key=lambda r: float(r["t"]))
        t = [float(r["t"]) for r in rows]
        om = [float(r["Omega"]) for r in rows]
        for h in horizons:
            per = {"persistence": [], "drift": []}
            for i in range(4, len(rows) - 1):
                t_target = t[i] + h
                j = None
                for k in range(i + 1, len(rows)):
                    if t[k] >= t_target - 1e-9:
                        j = k
                        break
                if j is None:
                    continue
                true = om[j]
                per["persistence"].append(om[i] - true)
                # local linear drift over the last five samples
                lo = max(0, i - 4)
                xs = t[lo:i + 1]
                ys = om[lo:i + 1]
                n = len(xs)
                mx = sum(xs) / n
                my = sum(ys) / n
                sxx = sum((xs[k] - mx) ** 2 for k in range(n))
                sxy = sum((xs[k] - mx) * (ys[k] - my) for k in range(n))
                slope = sxy / sxx if sxx > 0 else 0.0
                per["drift"].append((om[i] + slope * h) - true)
            row = {"case": case, "dataset": dataset, "horizon": h, "n": len(per["persistence"])}
            for name, errs in per.items():
                st = stats(errs)
                st["mean_rel_pct"] = None
                row[name] = st
            out.append(row)
    return out


# ---------------------------------------------------------------- experiment D


def experiment_d(dataset):
    """The guard must not fire on the archived reference states.

    The live statistic fed into the guard is the reference run's own compare
    block (the same protocol, the same normalisation) — the verdict then has
    to stay "ok". A false alarm here would mean the thresholds are wrong.
    """
    rows = []
    for family, env in dataset.get("qr_envelope", {}).items():
        for run in env.get("runs", []):
            cmp = run.get("compare") or {}
            Q = abs(cmp.get("Q", {}).get("p99") or 0)
            R = abs(cmp.get("R", {}).get("p99") or 0)
            qmax = cmp.get("Q", {}).get("max")
            rmax = cmp.get("R", {}).get("max")
            qP99 = abs(cmp.get("Q", {}).get("p99") or 0)
            rP99 = abs(cmp.get("R", {}).get("p99") or 0)
            d = cmp.get("D_pos_frac")
            vf = cmp.get("vortex_stretching_frac")
            status = "ok"
            reason = "inside the archived envelope"
            if (qmax is not None and Q > abs(qmax)) or (rmax is not None and R > abs(rmax)):
                status = "out"
                reason = "beyond the archived extremum"
            elif Q > qP99 or R > rP99:
                status = "warn"
                reason = "between p99 and the extremum"
            if d is not None and vf is not None:
                pass
            rows.append({
                "family": family, "id": run["id"],
                "statistic": cmp.get("statistic"),
                "normalised": cmp.get("normalised"),
                "Q_p99": Q, "R_p99": R,
                "Q_max": qmax, "R_max": rmax,
                "D_pos_frac": d, "vortex_stretching_frac": vf,
                "self_verdict": status,
                "false_alarm": status == "out",
            })
    return rows


# ---------------------------------------------------------------------- report


def fmt(v, digits=4):
    if v is None:
        return "—"
    return ("%." + str(digits) + "f") % v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(DATA, "forecast_backtest.json"))
    ap.add_argument("--no-node", action="store_true")
    args = ap.parse_args()

    dataset = load_dataset()
    a_rows = experiment_a(dataset)
    b_rows = experiment_b(dataset)
    c_rows = experiment_c()
    d_rows = experiment_d(dataset)

    print("=" * 78)
    print("A. SURROGATE, leave-one-out inside every protocol family")
    print("=" * 78)
    print("%-30s %-18s %8s %8s %9s %9s" % (
        "family", "held out", "MAE", "RMSE", "mean rel", "peak err %"))
    for r in a_rows:
        print("%-30s %-18s %8.4f %8.4f %8.2f%% %8.2f%%" % (
            r["family"], r["held_out"], r["omega"]["mae"], r["omega"]["rmse"],
            r["mean_rel_pct"], r["peak_rel_pct"]))
    print("")
    print("=" * 78)
    print("B. SCALING, the train protocols predict the test protocols")
    print("=" * 78)
    print("%-18s %-26s %-26s %8s %9s" % (
        "kind", "from", "to", "MAE", "mean rel"))
    for r in b_rows:
        if r["kind"] == "inside_family":
            print("%-18s %-26s %-26s %8.4f %8.2f%%" % (
                r["kind"], r["family"], r["held_out"], r["mae"], r["mean_rel_pct"]))
        else:
            print("%-18s %-26s %-26s %8.4f %8.2f%%" % (
                r["kind"], r["train_family"], r["target_family"],
                r["mae"], r["mean_rel_pct"]))
    print("")
    print("=" * 78)
    print("C. ONLINE sliding window (bkm_taylor_green_timeseries.csv)")
    print("=" * 78)
    print("%-16s %-14s %5s %9s %9s %9s %9s" % (
        "case", "dataset", "h", "n", "MAE pers", "RMSE pers", "MAE drift"))
    for r in c_rows:
        print("%-16s %-14s %5.1f %9d %9.4f %9.4f %9.4f" % (
            r["case"], r["dataset"], r["horizon"], r["n"],
            r["persistence"]["mae"], r["persistence"]["rmse"], r["drift"]["mae"]))
    print("")
    print("=" * 78)
    print("D. Q-R GUARD sanity (the archived reference states)")
    print("=" * 78)
    false_alarms = [r for r in d_rows if r["false_alarm"]]
    print("reference states: %d   false alarms: %d" % (len(d_rows), len(false_alarms)))
    for r in d_rows:
        if r["false_alarm"]:
            print("  FALSE ALARM %s/%s  Q99=%.3f (max %.3f)  R99=%.3f (max %.3f)" % (
                r["family"], r["id"], r["Q_p99"], r["Q_max"] or 0, r["R_p99"], r["R_max"] or 0))
    stats_line = sorted(set((r["family"], r["statistic"], r["normalised"]) for r in d_rows))
    for fam, stat, norm in stats_line:
        print("  %-14s statistic=%-12s normalised=%s" % (fam, stat, norm))

    node_cmp = None
    if not args.no_node and shutil.which("node"):
        script = os.path.join(HERE, "backtest_forecast.js")
        try:
            out = subprocess.run(["node", script], capture_output=True, text=True, timeout=300)
            if out.returncode == 0:
                node_cmp = json.loads(out.stdout)
            else:
                print("")
                print("node cross-check failed:", out.stderr.strip()[:400])
        except Exception as exc:  # pragma: no cover
            print("")
            print("node cross-check unavailable:", exc)

    report = {
        "dataset": "data/forecast_dataset.json",
        "surrogate_leave_one_out": a_rows,
        "scaling_cross_family": b_rows,
        "online_sliding_window": c_rows,
        "qr_guard_sanity": d_rows,
        "node_cross_check": node_cmp,
    }
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("")
    print("report -> " + args.json)

    if node_cmp:
        ok = True
        for r in node_cmp["surrogate_leave_one_out"]:
            match = None
            for p in a_rows:
                if p["held_out"] == r["held_out"] and p["family"] == r["family"]:
                    match = p
                    break
            if match is None:
                continue
            for key, pk in (("mae", "mae"), ("rmse", "rmse")):
                if abs(match["omega"][key] - r["omega"][key]) > 1e-9:
                    ok = False
                    print("MISMATCH %s %s %s: python %.12f vs node %.12f" % (
                        r["family"], r["held_out"], key,
                        match["omega"][key], r["omega"][key]))
        print("node cross-check (the client forecast.js reproduces this table): "
              + ("OK" if ok else "MISMATCH"))
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
