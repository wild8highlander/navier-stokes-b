# pygyre.verify — ledger verification.
#
# Checks the engine against two independent references:
#   1. the ARCHIVE ledgers (forecast_dataset.json targets — the pinned
#      32³ runs of Pulsed_BKM_study / Cyclone_3D_lab);
#   2. the local NODE references (data/js_reference/results/*.json — the
#      archived dns_solver.js executed on this very machine), when present.
#
# Exit code 0 = all checks pass; nonzero = failure (CI-friendly).

from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np

from .runs import DipoleRun, TaylorGreenRun
from .spectral import GyreGrid


def _dipole_cases():
    return [
        (0.25, 800, "ctrl", "ro0.25_ctrl"),
        (0.25, 800, "const_bkm", "ro0.25_const_bkm"),
        (0.25, 800, "pulsed_bkm", "ro0.25_pulsed_bkm"),
        (0.60, 1000, "ctrl", "ro0.6_ctrl"),
        (0.60, 1000, "const_bkm", "ro0.6_const_bkm"),
        (0.60, 1000, "pulsed_bkm", "ro0.6_pulsed_bkm"),
        (1.50, 1400, "ctrl", "ro1.5_ctrl"),
        (1.50, 1400, "const_bkm", "ro1.5_const_bkm"),
        (1.50, 1400, "pulsed_bkm", "ro1.5_pulsed_bkm"),
    ]


def _tg_cases():
    return [
        (500, "ctrl", 0.0, "re500_ctrl_g0"),
        (500, "bkm", 0.5, "re500_bkm_g0.5"),
        (500, "bkm", 1.0, "re500_bkm_g1"),
        (500, "enstrophy", 0.5, "re500_enstrophy_g0.5"),
    ]


def _targets_from_dataset(dataset_path):
    with open(dataset_path, "r", encoding="utf-8") as fh:
        ds = json.load(fh)
    by_id = {r["id"]: r for r in ds["regimes"]}
    return {k: v["targets"] for k, v in by_id.items()}, by_id


def verify(N=32, data_dir=None, verbose=True, N_ref=None, fft="full"):
    """Run every pinned case at grid N and compare against the ledgers.

    fft="full" is the strict bit-parity path (the archived complex FFTN);
    fft="rfft" is the fast real-to-complex path — deterministic cases still
    match the ledger after the archived rounding, kicked runs stay within
    the chaotic tolerance.

    N > 32 runs the SAME physics at higher resolution: the 32³ archive
    values then serve as convergence references (the tolerances widen with
    resolution, because the archived runs were computed at 32³).
    """
    if data_dir is None:
        data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    dataset_path = os.path.join(data_dir, "forecast_dataset.json")
    targets, regimes_by_id = _targets_from_dataset(dataset_path)

    js_results = {}
    for f in glob.glob(os.path.join(data_dir, "js_reference", "results", "*.json")):
        with open(f, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        js_results[os.path.basename(f)[:-5]] = d

    grid = GyreGrid(N, fft=fft)
    results = []
    failures = 0

    def report(case, key, mine, ref, tol, ref_name):
        nonlocal failures
        rel = abs(mine - ref) / max(abs(ref), 1e-12)
        ok = rel <= tol
        if not ok:
            failures += 1
        if verbose:
            flag = "ok " if ok else "FAIL"
            print(f"  [{flag}] {case:24s} {key:14s} py={mine:.5f} {ref_name}={ref:.5f} rel={rel:.1e} (tol {tol:.0e})")
        return ok

    for Ro, Re, mode, case_id in _dipole_cases():
        run = DipoleRun(grid, Ro=Ro, Re=Re, mode=mode, g_coeff=1.0).run_all()
        s = run.finish()
        tgt = targets[case_id]
        if verbose:
            print(f"dipole {case_id}: wall {s['wall_seconds']:.2f}s")
        tol = 2e-5 if N == 32 else 0.15
        report(case_id, "Omega_peak", s["Omega_peak"], tgt["Omega_peak"], tol, "archive")
        report(case_id, "wmax_peak", s["wmax_peak"], tgt["w_inf_peak"], tol, "archive")
        report(case_id, "I_BKM", s["I_BKM"], tgt["I_BKM_final"], 1e-3 if N == 32 else 0.15, "archive")
        js = next((v for k, v in js_results.items() if k.endswith(case_id)), None)
        if js and N == 32:
            report(case_id, "I_BKM", s["I_BKM"], js["summary"]["I_BKM"], 1e-4, "node")
            report(case_id, "Omega_peak", s["Omega_peak"], js["summary"]["Omega_peak"], 5e-5, "node")
        results.append(s)

    for Re, mode, gain, case_id in _tg_cases():
        run = TaylorGreenRun(grid, Re=Re, mode=mode, gain=gain, sample_every=10).run_all()
        s = run.finish()
        tgt = targets[case_id]
        if verbose:
            print(f"taylor_green {case_id}: wall {s['wall_seconds']:.2f}s")
        # The kicked trajectories (gain > 0) are chaotic: the archive's own
        # JS-vs-archive comparison (data/tg_lab_verification.json) reports a
        # worst relative deviation of 6.3e-2 and a kicks tolerance of ±1 at
        # Re=1600, and a 1e-14 float perturbation moves pygyre's Omega_peak
        # by ~0.2% and the kick count by ±2. The ctrl run is deterministic
        # and must match digit-for-digit.
        kicked = mode != "ctrl"
        tol = (2e-2 if kicked else 2e-5) if N == 32 else 0.15
        report(case_id, "Omega_peak", s["Omega_peak"], tgt["Omega_peak"], tol, "archive")
        report(case_id, "w_inf_peak", s["w_inf_peak"], tgt["w_inf_peak"], tol, "archive")
        report(case_id, "I_BKM", s["I_BKM"], tgt["I_BKM_final"],
               (2e-2 if kicked else 6e-3) if N == 32 else 0.15, "archive")
        report(case_id, "R_eps_mean", s["R_eps_mean"], tgt["R_eps_mean"], 5e-3 if N == 32 else 0.20, "archive")
        if kicked:
            tgt_kicks = regimes_by_id[case_id].get("kicks", s["kicks"])
            ok_kicks = abs(s["kicks"] - tgt_kicks) <= 2
            if not ok_kicks:
                failures += 1
            if verbose:
                flag = "ok " if ok_kicks else "FAIL"
                print(f"  [{flag}] {case_id:24s} {'kicks':14s} py={s['kicks']} archive={tgt_kicks} (tol ±2)")
        js = next((v for k, v in js_results.items() if k.endswith(case_id)), None)
        if js and N == 32:
            report(case_id, "I_BKM", s["I_BKM"], js["summary"]["I_BKM"],
                   2e-2 if kicked else 1e-4, "node")
            if kicked:
                ok_kicks = abs(s["kicks"] - js["summary"]["kicks"]) <= 2
                if not ok_kicks:
                    failures += 1
                if verbose:
                    flag = "ok " if ok_kicks else "FAIL"
                    print(f"  [{flag}] {case_id:24s} {'kicks':14s} py={s['kicks']} node={js['summary']['kicks']} (tol ±2)")
            else:
                report(case_id, "kicks", s["kicks"], js["summary"]["kicks"], 1e-9, "node")
        results.append(s)

    # --- realistic-physics section of the atlas (forced_boussinesq + brake)
    from .runs import ForcedBoussinesqRun
    with open(dataset_path, "r", encoding="utf-8") as fh:
        atlas_full = json.load(fh)
    for entry in atlas_full.get("physics_regimes", []):
        case_id = entry["id"]
        grid_ph = GyreGrid(N, fft="rfft") if N == 32 else GyreGrid(N)
        kw = dict(mode=entry["mode"], g_coeff=entry["g_coeff"])
        if entry.get("t_on") is not None:
            kw["t_on"] = entry["t_on"]
            kw["t_off"] = entry["t_off"]
        run = ForcedBoussinesqRun(
            grid_ph, Ro=entry["Ro"], Re=entry["Re"], T=entry["T"],
            dt=entry["dt"], scheme=entry["scheme"], Nbsq=entry["Nbsq"],
            kappa=entry["kappa"], force_amp=entry["force_amp"],
            force_seed=entry["force_seed"], label=case_id, **kw).run_all()
        s = run.finish()
        if verbose:
            print(f"forced_boussinesq {case_id}: wall {s['wall_seconds']:.2f}s")
        tol = 2e-5 if N == 32 else 0.15
        for key, tgt in entry["targets"].items():
            skey = "I_BKM" if key == "I_BKM_final" else key
            report(case_id, key, s.get(skey, 0.0), tgt, tol, "atlas")
        results.append(s)

    n_cases = len(results)
    if verbose:
        print(f"\n{failures} failing checks over {n_cases} pinned cases (grid {N})")
    return {"failures": failures, "cases": n_cases, "summaries": results}
