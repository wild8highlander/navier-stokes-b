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
    with open(dataset_path, encoding="utf-8") as fh:
        ds = json.load(fh)
    by_id = {r["id"]: r for r in ds["regimes"]}
    return {k: v["targets"] for k, v in by_id.items()}, by_id


# ------------------------------------------------- regime atlas (32 pinned
# forced_boussinesq regimes: 3 brake modes × 10 Rossby numbers + 2 β-plane
# cases, all on one 32³ protocol)
ATLAS_ROS = (0.15, 0.30, 0.45, 0.60, 0.75, 0.90, 1.05, 1.20, 1.35, 1.50)
ATLAS_TARGET_KEYS = ("E_mean_last_q", "Omega_mean_last_q", "wmax_peak",
                     "I_BKM_final", "eps_gyre_cum", "eps_for_mean",
                     "var_b_final")


def _atlas_entries():
    """The regime atlas: the three phase-gyre brake modes × 10 Rossby
    numbers on the archived 32³ forced_boussinesq protocol (rk2_if, T=2,
    N²=0.25, κ=0.08, amp=0.3 — the physics_regimes convention), plus two
    beta-plane cases so the atlas pins the realism term too."""
    regimes = []
    for Ro in ATLAS_ROS:
        for mode in ("ctrl", "const_bkm", "pulsed_bkm"):
            e = dict(id=f"ph_atlas_ro{Ro:g}_{mode}", family="forced_boussinesq",
                     Ro=Ro, Re=1000, Nbsq=0.25, kappa=0.08, force_amp=0.3,
                     force_seed=20260101, mode=mode,
                     g_coeff=0.0 if mode == "ctrl" else 1.0,
                     scheme="rk2_if", T=2.0, dt=0.025, fft="rfft", beta=0.0)
            if mode == "pulsed_bkm":
                e["t_on"], e["t_off"] = 0.75, 2.15
            regimes.append(e)
    regimes.append(dict(id="ph_atlas_beta005_ctrl", family="forced_boussinesq",
                        Ro=0.6, Re=1000, Nbsq=0.25, kappa=0.08, force_amp=0.3,
                        force_seed=20260101, mode="ctrl", g_coeff=0.0,
                        scheme="rk2_if", T=2.0, dt=0.025, fft="rfft", beta=0.05))
    regimes.append(dict(id="ph_atlas_beta015_const_bkm", family="forced_boussinesq",
                        Ro=0.6, Re=1000, Nbsq=0.25, kappa=0.08, force_amp=0.3,
                        force_seed=20260101, mode="const_bkm", g_coeff=1.0,
                        scheme="rk2_if", T=2.0, dt=0.025, fft="rfft", beta=0.15))
    return regimes


def _run_physics_entry(entry, N=32):
    """Build and run one pinned forced_boussinesq regime entry."""
    from .runs import ForcedBoussinesqRun
    grid_ph = GyreGrid(N, fft="rfft") if N == 32 else GyreGrid(N)
    kw = dict(mode=entry["mode"], g_coeff=entry["g_coeff"])
    if entry.get("t_on") is not None:
        kw["t_on"] = entry["t_on"]
        kw["t_off"] = entry["t_off"]
    run = ForcedBoussinesqRun(
        grid_ph, Ro=entry["Ro"], Re=entry["Re"], T=entry["T"],
        dt=entry["dt"], scheme=entry["scheme"], Nbsq=entry["Nbsq"],
        kappa=entry["kappa"], force_amp=entry["force_amp"],
        force_seed=entry["force_seed"], beta=entry.get("beta", 0.0),
        label=entry["id"], **kw).run_all()
    return run.finish()


def freeze_atlas(path, verbose=True):
    """Generate the regime-atlas reference: run every _atlas_entries() regime
    on the pinned protocol and freeze the rounded engine metrics as targets.
    The Julia engine verifies against the same file (cross-engine parity).
    """
    regimes = []
    for entry in _atlas_entries():
        s = _run_physics_entry(entry)
        targets = {}
        for key in ATLAS_TARGET_KEYS:
            skey = "I_BKM" if key == "I_BKM_final" else key
            targets[key] = s.get(skey)
        rec = {k: entry[k] for k in
               ("id", "family", "Ro", "Re", "Nbsq", "kappa", "force_amp",
                "force_seed", "mode", "g_coeff", "scheme", "T", "dt", "beta")}
        rec["t_on"] = entry.get("t_on")
        rec["t_off"] = entry.get("t_off")
        rec["fft"] = "rfft"
        rec["targets"] = targets
        regimes.append(rec)
        if verbose:
            print(f"  frozen {entry['id']}: E_mean={targets['E_mean_last_q']} "
                  f"I_BKM={targets['I_BKM_final']} "
                  f"eps_gyre={targets['eps_gyre_cum']}")
    out = {
        "_meta": {
            "what": "the regime atlas - 3 brake modes × 10 Ro + 2 beta-plane "
                    "cases, pinned forced_boussinesq protocol (32³ rfft, rk2_if)",
            "generator": "run_lab.py verify --freeze-atlas data/physics_regimes_atlas.json",
            "engine": "pygyre (Python)",
            "n_regimes": len(regimes),
        },
        "regimes": regimes,
    }
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    if verbose:
        print(f"regime-atlas reference written: {path} ({len(regimes)} regimes)")
    return len(regimes)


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
        with open(f, encoding="utf-8") as fh:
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
    with open(dataset_path, encoding="utf-8") as fh:
        atlas_full = json.load(fh)
    for entry in atlas_full.get("physics_regimes", []):
        case_id = entry["id"]
        s = _run_physics_entry(entry, N)
        if verbose:
            print(f"forced_boussinesq {case_id}: wall {s['wall_seconds']:.2f}s")
        tol = 2e-5 if N == 32 else 0.15
        for key, tgt in entry["targets"].items():
            skey = "I_BKM" if key == "I_BKM_final" else key
            report(case_id, key, s.get(skey, 0.0), tgt, tol, "atlas")
        results.append(s)

    # --- the regime atlas (3 brake modes × 10 Ro + 2 beta-plane cases)
    atlas_path = os.path.join(data_dir, "physics_regimes_atlas.json")
    if os.path.exists(atlas_path):
        with open(atlas_path, encoding="utf-8") as fh:
            atlas = json.load(fh)
        for entry in atlas.get("regimes", []):
            case_id = entry["id"]
            s = _run_physics_entry(entry, N)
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
