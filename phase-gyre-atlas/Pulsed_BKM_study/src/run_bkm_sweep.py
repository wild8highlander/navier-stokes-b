#!/usr/bin/env python3
"""
Expanded Multi-Parameter 3D Pseudo-Spectral Taylor-Green DNS Sweep
Reynolds numbers: Re = 500, 1000, 1600
Adaptive Phase-Gyre Brake modes: ctrl (gain=0), bkm_0.5x, bkm_1.0x, enstrophy_0.5x
"""

import csv
import json
import math
import sys
import time
from pathlib import Path
import numpy as np

# Import SpectralGrid3D from P34EN
sys.path.insert(0, "artifacts/file_generation/ttl=63d/intermediate/atlas_unpacked/P34EN/code")
from protocolith_plate07_creative_atlas import (
    B_CONST,
    THETA_B,
    SpectralGrid3D,
    apply_B,
    energy_and_enstrophy,
    alignment_pdfs,
)

OUT_DIR = Path("artifacts/file_generation/ttl=63d/intermediate/sweep_data")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_tg_initial(grid: SpectralGrid3D):
    n = grid.n
    x = np.linspace(0, 2 * math.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    u0 = np.zeros((3, n, n, n), dtype=np.float64)
    u0[0] = np.sin(X) * np.cos(Y) * np.cos(Z)
    u0[1] = -np.cos(X) * np.sin(Y) * np.cos(Z)
    return grid.leray(grid.fft(u0)) * grid.dealias


def run_single(grid: SpectralGrid3D, Re: int, mode: str, gain: float, dt: float = 0.025, n_steps: int = 400, sample_every: int = 10):
    nu = 1.0 / Re
    uh = make_tg_initial(grid)
    t_log, E_log, Om_log, w_log, R_eps_log = [], [], [], [], []
    kick_count = 0
    prev_Om, prev_w, prev_E, prev_t = None, None, None, None

    for step in range(n_steps + 1):
        t = step * dt
        if step % sample_every == 0:
            u = grid.ifft(uh)
            E, Om, w_inf = energy_and_enstrophy(grid, u)
            eps_visc = 2.0 * nu * Om
            if prev_E is not None and (t - prev_t) > 0:
                dEdt = -(E - prev_E) / (t - prev_t)
                r_eps = dEdt / max(eps_visc, 1e-30)
            else:
                r_eps = 1.0

            t_log.append(round(t, 4))
            E_log.append(round(E, 6))
            Om_log.append(round(Om, 6))
            w_log.append(round(w_inf, 6))
            R_eps_log.append(round(r_eps, 5))

            if gain > 0.0 and t >= 0.4:
                trigger = False
                if mode == "bkm" and prev_w is not None and w_inf > prev_w:
                    trigger = True
                elif mode == "enstrophy" and prev_Om is not None and Om > prev_Om:
                    trigger = True
                if trigger:
                    u_rot = apply_B(grid, u, gain * THETA_B)
                    uh = grid.leray(grid.fft(u_rot)) * grid.dealias
                    kick_count += 1

            prev_Om, prev_w, prev_E, prev_t = Om, w_inf, E, t

        if step < n_steps:
            uh = grid.rk4(uh, dt, None, nu)

    u_final = grid.ifft(uh)
    align = alignment_pdfs(grid, u_final)["mean_abs_cos"]

    t_arr = np.asarray(t_log, dtype=np.float64)
    om_arr = np.asarray(Om_log, dtype=np.float64)
    w_arr = np.asarray(w_log, dtype=np.float64)
    w_rms = np.sqrt(np.maximum(2.0 * om_arr, 1e-30))
    c_bkm = w_arr / w_rms
    inc = 0.5 * (w_arr[:-1] + w_arr[1:]) * np.diff(t_arr)
    i_bkm = np.concatenate([[0.0], np.cumsum(inc)])
    eps_arr = 2.0 * nu * om_arr

    return {
        "Re": Re,
        "nu": round(nu, 6),
        "mode": mode,
        "gain": gain,
        "kicks": kick_count,
        "t": t_log,
        "E": E_log,
        "Omega": Om_log,
        "w_inf": w_log,
        "I_BKM": [round(float(x), 5) for x in i_bkm],
        "C_BKM": [round(float(x), 4) for x in c_bkm],
        "eps": [round(float(x), 6) for x in eps_arr],
        "R_eps": R_eps_log,
        "alignment": {k: round(float(v), 5) for k, v in align.items()},
        "summary": {
            "Omega_peak": round(float(np.max(om_arr)), 5),
            "t_Omega_peak": round(float(t_arr[int(np.argmax(om_arr))]), 2),
            "w_inf_peak": round(float(np.max(w_arr)), 5),
            "t_w_inf_peak": round(float(t_arr[int(np.argmax(w_arr))]), 2),
            "I_BKM_final": round(float(i_bkm[-1]), 5),
            "C_BKM_max": round(float(np.max(c_bkm)), 4),
            "eps_peak": round(float(np.max(eps_arr)), 6),
            "t_eps_peak": round(float(t_arr[int(np.argmax(eps_arr))]), 2),
            "E_retention_pct": round(float(100.0 * E_log[-1] / E_log[0]), 3),
            "R_eps_mean": round(float(np.mean(R_eps_log[1:])), 4),
        },
    }


def main():
    t0 = time.time()
    grid = SpectralGrid3D(32)
    configs = [
        ("ctrl", 0.0),
        ("bkm", 0.5),
        ("bkm", 1.0),
        ("enstrophy", 0.5),
    ]
    re_list = [500, 1000, 1600]
    runs = []
    summary_rows = []

    for Re in re_list:
        ctrl_ref = None
        for mode, gain in configs:
            label = f"Re={Re} {mode} g={gain}"
            res = run_single(grid, Re, mode, gain)
            if mode == "ctrl":
                ctrl_ref = res["summary"]
                res["summary"]["dOmega_peak_pct"] = 0.0
                res["summary"]["dw_inf_peak_pct"] = 0.0
                res["summary"]["dI_BKM_pct"] = 0.0
            else:
                res["summary"]["dOmega_peak_pct"] = round(100.0 * (res["summary"]["Omega_peak"] / ctrl_ref["Omega_peak"] - 1.0), 3)
                res["summary"]["dw_inf_peak_pct"] = round(100.0 * (res["summary"]["w_inf_peak"] / ctrl_ref["w_inf_peak"] - 1.0), 3)
                res["summary"]["dI_BKM_pct"] = round(100.0 * (res["summary"]["I_BKM_final"] / ctrl_ref["I_BKM_final"] - 1.0), 3)

            s = res["summary"]
            print(
                f"  {label:22s} | kicks={res['kicks']:2d} | Om_pk={s['Omega_peak']:.3f} ({s['dOmega_peak_pct']:+.2f}%) | "
                f"w_pk={s['w_inf_peak']:.2f} ({s['dw_inf_peak_pct']:+.2f}%) | I_BKM={s['I_BKM_final']:.2f} ({s['dI_BKM_pct']:+.2f}%) | "
                f"e2={res['alignment']['e2']:.4f}"
            )
            runs.append(res)
            summary_rows.append({
                "Re": Re,
                "nu": res["nu"],
                "mode": mode,
                "gain_theta_b": gain,
                "kicks": res["kicks"],
                "Omega_peak": s["Omega_peak"],
                "dOmega_peak_pct": s["dOmega_peak_pct"],
                "w_inf_peak": s["w_inf_peak"],
                "dw_inf_peak_pct": s["dw_inf_peak_pct"],
                "I_BKM_final": s["I_BKM_final"],
                "dI_BKM_pct": s["dI_BKM_pct"],
                "C_BKM_max": s["C_BKM_max"],
                "eps_peak": s["eps_peak"],
                "t_eps_peak": s["t_eps_peak"],
                "E_retention_pct": s["E_retention_pct"],
                "R_eps_mean": s["R_eps_mean"],
                "align_e1": res["alignment"]["e1"],
                "align_e2": res["alignment"]["e2"],
                "align_e3": res["alignment"]["e3"],
            })

    runtime = round(time.time() - t0, 2)
    payload = {
        "meta": {
            "grid": "32^3",
            "t_end": 10.0,
            "dt": 0.025,
            "b_const": B_CONST,
            "theta_b_rad": THETA_B,
            "re_values": re_list,
            "runtime_sec": runtime,
        },
        "runs": runs,
    }
    json_path = OUT_DIR / "bkm_multiparam_sweep.json"
    with open(json_path, "w") as f:
        json.dump(payload, f, indent=2)

    csv_path = OUT_DIR / "bkm_multiparam_sweep.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        w.writeheader()
        w.writerows(summary_rows)

    print(f"\nSWEEP COMPLETE in {runtime:.2f}s -> {json_path} & {csv_path}")


if __name__ == "__main__":
    main()
