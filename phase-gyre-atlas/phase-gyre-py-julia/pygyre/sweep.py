# pygyre.sweep — parameter sweeps in parallel processes + archive refresh.
#
# A sweep is a grid of (family, parameters) jobs; every job runs in its own
# process (multiprocessing), writes summary.json (+ npz metrics) into its
# output folder, and can append its result to the forecast dataset so the
# archive learns the new regime (forecast.py:add_run).

from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor

from .runs import DipoleRun, TaylorGreenRun
from .spectral import GyreGrid


def _one(job):
    (idx, family, params, out_dir, N, dtype_str, update_dataset_path) = job
    os.makedirs(out_dir, exist_ok=True)
    import numpy as np

    grid = GyreGrid(N, dtype=np.dtype(dtype_str))
    if family == "dipole":
        run = DipoleRun(grid, **params)
    else:
        run = TaylorGreenRun(grid, **params)
    run.run_all()
    s = run.finish()
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, ensure_ascii=False)
    np.savez_compressed(
        os.path.join(out_dir, "metrics.npz"),
        **{k: np.asarray(v, dtype=float) for k, v in s["timeseries"].items()},
    )
    if update_dataset_path:
        from .forecast import GyreForecaster

        fc = GyreForecaster(update_dataset_path)
        traj = None
        if "Omega" in s["timeseries"] and s.get("family") == "taylor_green":
            ts = s["timeseries"]
            keep = slice(0, len(ts["t"]), 10)  # archive cadence (every 0.25)
            traj = {"t": ts["t"][keep], "Omega": ts["Omega"][keep],
                    "w_inf": ts["wmax"][keep], "I_BKM": ts["I_BKM"][keep]}
        fc.add_run(s, trajectory=traj)
    return idx, s.get("Omega_peak"), s.get("wall_seconds")


def run_sweep(jobs, out_root, N=32, dtype="float64", dataset_path=None, workers=None):
    """jobs: list of dicts {family, params, name}; results written under
    out_root/<name>/. Returns the list of summaries."""
    tasks = []
    for i, job in enumerate(jobs):
        out_dir = os.path.join(out_root, job["name"])
        tasks.append((i, job["family"], job["params"], out_dir, N, dtype, dataset_path))
    summaries = [None] * len(tasks)
    workers = workers or max(1, (os.cpu_count() or 2) - 1)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for idx, om, wall in pool.map(_one, tasks):
            summaries[idx] = om
            print(f"  [{idx + 1}/{len(tasks)}] Omega_peak={om} wall={wall}s", flush=True)
    return summaries


def protocol_sweep(family="dipole", N=32, T=None):
    """The archived 3×3 protocol grid: 3 control levels × 3 (Ro|Re) values."""
    jobs = []
    if family == "dipole":
        for ro, re in ((0.25, 800), (0.6, 1000), (1.5, 1400)):
            for mode in ("ctrl", "const_bkm", "pulsed_bkm"):
                params = {"Ro": ro, "Re": re, "mode": mode, "g_coeff": 1.0}
                if T:
                    params["T"] = T
                jobs.append({"family": "dipole", "name": f"ro{ro}_{mode}", "params": params})
    else:
        for re in (500, 1000, 1600):
            for mode, gain in (("ctrl", 0.0), ("bkm", 0.5), ("bkm", 1.0), ("enstrophy", 0.5)):
                params = {"Re": re, "mode": mode, "gain": gain}
                if T:
                    params["T"] = T
                jobs.append({"family": "taylor_green", "name": f"re{re}_{mode}_g{gain}", "params": params})
    return jobs
