#!/usr/bin/env python3
"""
v2 Physics Experiment:
1. Pulsed / Time-Gated Phase-Gyre Brake (B_theta) across Re = 500, 1000, 1600 (32^3 Taylor-Green DNS, t=0..10).
2. Velocity-Gradient Invariants (Q, R) teardrop statistics & Energy Spectrum E(k) at Re=1600 peak.
3. Saves live 3D vorticity magnitude frames (Re=1600 ctrl vs pulsed) for real-data 3D water-palette MP4 video.
"""

import csv
import json
import math
import sys
import time
from pathlib import Path
import numpy as np

sys.path.insert(0, "artifacts/file_generation/ttl=63d/intermediate/atlas_unpacked/P34EN/code")
from protocolith_plate07_creative_atlas import (
    B_CONST,
    THETA_B,
    SpectralGrid3D,
    apply_B,
    energy_and_enstrophy,
    alignment_pdfs,
)

OUT_V2 = Path("artifacts/file_generation/ttl=63d/intermediate/v2_data")
OUT_V2.mkdir(parents=True, exist_ok=True)


def make_tg_initial(grid: SpectralGrid3D):
    n = grid.n
    x = np.linspace(0, 2 * math.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    u0 = np.zeros((3, n, n, n), dtype=np.float64)
    u0[0] = np.sin(X) * np.cos(Y) * np.cos(Z)
    u0[1] = -np.cos(X) * np.sin(Y) * np.cos(Z)
    return grid.leray(grid.fft(u0)) * grid.dealias


def velocity_gradient(grid: SpectralGrid3D, u: np.ndarray) -> np.ndarray:
    uh = grid.fft(u)
    ks = (grid.kx, grid.ky, grid.kz)
    A = np.empty((3, 3, grid.n, grid.n, grid.n), dtype=np.float64)
    for i in range(3):
        for j in range(3):
            A[i, j] = grid.ifft_scalar(1j * ks[j] * uh[i])
    return A


def compute_QR_stats(grid: SpectralGrid3D, u: np.ndarray):
    A = velocity_gradient(grid, u)
    # A2 = A @ A, A3 = A2 @ A at each grid point
    Am = np.moveaxis(A, (0, 1), (-2, -1))  # (N,N,N,3,3)
    A2 = np.matmul(Am, Am)
    tr_A2 = A2[..., 0, 0] + A2[..., 1, 1] + A2[..., 2, 2]
    Q = -0.5 * tr_A2
    det_A = np.linalg.det(Am)
    R = -det_A  # For incompressible tr(A)=0, R = -(1/3)tr(A^3) = -det(A)

    # Normalize by mean enstrophy factor Q_w = <w^2>/4 = Omega/2
    w = grid.curl(u)
    w2_mean = float(np.mean(w[0]**2 + w[1]**2 + w[2]**2))
    qw = max(w2_mean / 4.0, 1e-30)
    Qn = (Q / qw).ravel()
    Rn = (R / (qw ** 1.5)).ravel()

    # Subsample 2500 points deterministically for JSON scatter & report stats
    step = max(1, len(Qn) // 2500)
    return {
        "Q_p99": float(np.percentile(Qn, 99)),
        "Q_p01": float(np.percentile(Qn, 1)),
        "Q_max": float(np.max(Qn)),
        "Q_min": float(np.min(Qn)),
        "Q_std": float(np.std(Qn)),
        "R_p99": float(np.percentile(Rn, 99)),
        "R_p01": float(np.percentile(Rn, 1)),
        "R_std": float(np.std(Rn)),
        "vortex_stretching_frac": float(np.mean((Qn > 0) & (Rn < 0))),
        "sample_Q": [round(float(x), 4) for x in Qn[::step][:2000]],
        "sample_R": [round(float(x), 4) for x in Rn[::step][:2000]],
    }


def energy_spectrum(grid: SpectralGrid3D, u: np.ndarray):
    uh = grid.fft(u)
    # rfftn weight: 2 for 0 < kz < n/2
    w_rfft = np.full(uh.shape[1:], 2.0, dtype=np.float64)
    w_rfft[:, :, 0] = 1.0
    if grid.n % 2 == 0:
        w_rfft[:, :, -1] = 1.0
    norm = float(grid.n ** 6)
    e_mode = 0.5 * w_rfft * (np.abs(uh[0])**2 + np.abs(uh[1])**2 + np.abs(uh[2])**2) / norm
    k_int = np.rint(grid.k_mag).astype(int)
    k_max = int(grid.n // 3)
    ks, ek = [], []
    for k in range(1, k_max + 1):
        val = float(np.sum(e_mode[k_int == k]))
        ks.append(k)
        ek.append(val)
    return {"k": ks, "E_k": ek}


def run_case(
    grid: SpectralGrid3D,
    Re: int,
    mode: str,
    gate_window=None,
    dt: float = 0.025,
    n_steps: int = 400,
    sample_every: int = 10,
    save_frames: bool = False,
):
    nu = 1.0 / Re
    uh = make_tg_initial(grid)
    t_log, Om_log, w_log, E_log, R_eps_log = [], [], [], [], []
    kicks = 0
    prev_w, prev_E, prev_t = None, None, None
    qr_peak, spec_peak = None, None
    frames_wmag = []
    frames_t = []

    for step in range(n_steps + 1):
        t = step * dt
        if step % sample_every == 0:
            u = grid.ifft(uh)
            E, Om, w_inf = energy_and_enstrophy(grid, u)
            eps_visc = 2.0 * nu * Om
            r_eps = (-(E - prev_E) / (t - prev_t) / max(eps_visc, 1e-30)) if (prev_E is not None and t > prev_t) else 1.0

            t_log.append(round(t, 4))
            E_log.append(round(E, 6))
            Om_log.append(round(Om, 6))
            w_log.append(round(w_inf, 6))
            R_eps_log.append(round(r_eps, 5))

            if save_frames:
                w = grid.curl(u)
                wmag = np.sqrt(w[0]**2 + w[1]**2 + w[2]**2).astype(np.float32)
                frames_wmag.append(wmag)
                frames_t.append(round(t, 3))

            if Re == 1600 and abs(t - 8.0) < 1e-6:
                qr_peak = compute_QR_stats(grid, u)
                spec_peak = energy_spectrum(grid, u)

            if mode == "const_bkm" and t >= 0.4 and prev_w is not None and w_inf > prev_w:
                u_rot = apply_B(grid, u, 1.0 * THETA_B)
                uh = grid.leray(grid.fft(u_rot)) * grid.dealias
                kicks += 1
            elif mode == "pulsed_gate" and gate_window is not None:
                t0_g, t1_g = gate_window
                if t0_g <= t <= t1_g and prev_w is not None and w_inf > prev_w:
                    u_rot = apply_B(grid, u, 1.0 * THETA_B)
                    uh = grid.leray(grid.fft(u_rot)) * grid.dealias
                    kicks += 1

            prev_w, prev_E, prev_t = w_inf, E, t

        if step < n_steps:
            uh = grid.rk4(uh, dt, None, nu)

    u_final = grid.ifft(uh)
    align = alignment_pdfs(grid, u_final)["mean_abs_cos"]

    t_arr = np.asarray(t_log)
    om_arr = np.asarray(Om_log)
    w_arr = np.asarray(w_log)
    i_bkm = np.concatenate([[0.0], np.cumsum(0.5 * (w_arr[:-1] + w_arr[1:]) * np.diff(t_arr))])
    c_bkm = w_arr / np.sqrt(np.maximum(2.0 * om_arr, 1e-30))

    res = {
        "Re": Re,
        "mode": mode,
        "gate_window": list(gate_window) if gate_window else None,
        "kicks": kicks,
        "t": t_log,
        "Omega": Om_log,
        "w_inf": w_log,
        "I_BKM": [round(float(x), 5) for x in i_bkm],
        "C_BKM": [round(float(x), 4) for x in c_bkm],
        "alignment": {k: round(float(v), 5) for k, v in align.items()},
        "summary": {
            "Omega_peak": round(float(np.max(om_arr)), 5),
            "t_Omega_peak": round(float(t_arr[int(np.argmax(om_arr))]), 2),
            "w_inf_peak": round(float(np.max(w_arr)), 5),
            "t_w_inf_peak": round(float(t_arr[int(np.argmax(w_arr))]), 2),
            "I_BKM_final": round(float(i_bkm[-1]), 5),
            "C_BKM_max": round(float(np.max(c_bkm)), 4),
            "E_retention_pct": round(float(100.0 * E_log[-1] / E_log[0]), 3),
            "R_eps_mean": round(float(np.mean(R_eps_log[1:])), 4),
        },
        "qr_t8": qr_peak,
        "spectrum_t8": spec_peak,
    }
    if save_frames:
        return res, np.stack(frames_wmag, axis=0), np.asarray(frames_t, dtype=np.float32)
    return res, None, None


def main():
    t0 = time.time()
    grid = SpectralGrid3D(32)
    # Time-gate windows targeting the peak stretching surge before dissipation peak
    gates = {
        500: (4.8, 7.6),
        1000: (4.4, 7.2),
        1600: (4.2, 7.0),
    }

    all_runs = []
    summary_rows = []
    for Re in [500, 1000, 1600]:
        ctrl_ref = None
        for mode in ["ctrl", "const_bkm", "pulsed_gate"]:
            save_f = (Re == 1600 and mode in ("ctrl", "pulsed_gate"))
            res, frames, ftimes = run_case(
                grid, Re, mode,
                gate_window=gates[Re] if mode == "pulsed_gate" else None,
                save_frames=save_f,
            )
            if save_f:
                np.savez_compressed(OUT_V2 / f"frames_re1600_{mode}.npz", wmag=frames, t=ftimes)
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
                f"Re={Re:4d} {mode:11s} | kicks={res['kicks']:2d} | Om_pk={s['Omega_peak']:.3f} ({s['dOmega_peak_pct']:+.2f}%) | "
                f"w_pk={s['w_inf_peak']:.2f} ({s['dw_inf_peak_pct']:+.2f}%) | I_BKM={s['I_BKM_final']:.2f} ({s['dI_BKM_pct']:+.2f}%) | "
                f"R_eps={s['R_eps_mean']:.3f}"
            )
            all_runs.append(res)
            summary_rows.append({
                "Re": Re,
                "mode": mode,
                "gate_window": f"{gates[Re][0]}-{gates[Re][1]}" if mode == "pulsed_gate" else "none/all",
                "kicks": res["kicks"],
                "Omega_peak": s["Omega_peak"],
                "dOmega_peak_pct": s["dOmega_peak_pct"],
                "w_inf_peak": s["w_inf_peak"],
                "dw_inf_peak_pct": s["dw_inf_peak_pct"],
                "I_BKM_final": s["I_BKM_final"],
                "dI_BKM_pct": s["dI_BKM_pct"],
                "C_BKM_max": s["C_BKM_max"],
                "E_retention_pct": s["E_retention_pct"],
                "R_eps_mean": s["R_eps_mean"],
                "align_e2": res["alignment"]["e2"],
            })

    runtime = round(time.time() - t0, 2)
    with open(OUT_V2 / "v2_pulsed_qr_spectrum.json", "w") as f:
        json.dump({"meta": {"grid": "32^3", "t_end": 10.0, "runtime_sec": runtime}, "runs": all_runs}, f, indent=2)
    with open(OUT_V2 / "v2_pulsed_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        w.writeheader()
        w.writerows(summary_rows)

    # Print Q, R and E(k) highlights for Re=1600
    print("\n=== Re=1600 (Q, R) Invariants at t=8.0 ===")
    for r in all_runs:
        if r["Re"] == 1600 and r["qr_t8"] is not None:
            q = r["qr_t8"]
            print(f"  {r['mode']:11s}: Q_p99={q['Q_p99']:.2f}, Q_max={q['Q_max']:.2f}, R_p01={q['R_p01']:.2f}, R_p99={q['R_p99']:.2f}, stretch_frac={q['vortex_stretching_frac']:.3f}")
    print(f"DONE in {runtime:.2f}s")


if __name__ == "__main__":
    main()
