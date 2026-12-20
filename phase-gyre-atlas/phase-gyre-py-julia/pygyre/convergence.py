# pygyre.convergence — resolution / time-step convergence studies.
#
# Answers "how accurate is the run, and which scheme do I need":
#   * N-refinement: the pinned case at N and 2N (full float64) — the archived
#     32³ ledger is the coarse point, 2N is the reference;
#   * dt-refinement: rk2_if vs rk3 vs rk4 at dt and dt/2 — the budget
#     residual (dE/dt = −⟨u·F⟩ − 2νΩ) shows the formal order of the scheme.
#
# Output: printed table + JSON in --out.

from __future__ import annotations

import json
import os
import time


def _run_case(grid_kwargs, run_kwargs, scheme=None, fast_rhs=False):
    from .runs import DipoleRun
    from .spectral import GyreGrid

    grid = GyreGrid(**grid_kwargs)
    kw = dict(run_kwargs)
    if scheme:
        kw["scheme"] = scheme
    if fast_rhs:
        kw["fast_rhs"] = True
    t0 = time.perf_counter()
    run = DipoleRun(grid, **kw).run_all()
    s = run.finish()
    s["wall_seconds"] = time.perf_counter() - t0
    return s


def n_refinement(Ro=0.6, Re=1000, mode="ctrl", T=4.0, dt=0.025,
                 N_lo=32, N_hi=64, scheme="rk2_if", fft="full", out=None):
    """Run at N_lo and N_hi; report the metrics and the relative change."""
    rows = []
    for N in (N_lo, N_hi):
        s = _run_case({"N": N, "fft": fft}, dict(Ro=Ro, Re=Re, mode=mode, T=T, dt=dt),
                      scheme=scheme)
        rows.append({"N": N, "Omega_peak": s["Omega_peak"],
                     "wmax_peak": s["wmax_peak"], "I_BKM": s["I_BKM"],
                     "E_final": s["E_final"], "wall_s": round(s["wall_seconds"], 2)})
        print(f"  N={N:4d}: Ω_peak={s['Omega_peak']:.5f}  ‖ω‖∞={s['wmax_peak']:.5f}  "
              f"I_BKM={s['I_BKM']:.5f}  ({s['wall_seconds']:.2f}s)")
    if len(rows) == 2:
        d_om = abs(rows[1]["Omega_peak"] - rows[0]["Omega_peak"]) / rows[1]["Omega_peak"]
        d_ib = abs(rows[1]["I_BKM"] - rows[0]["I_BKM"]) / rows[1]["I_BKM"]
        print(f"  coarse-vs-fine: ΔΩ_peak {100 * d_om:.2f}%  ΔI_BKM {100 * d_ib:.2f}%")
    result = {"kind": "n_refinement", "scheme": scheme, "rows": rows}
    if out:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=1)
    return result


def dt_refinement(Ro=0.6, Re=1000, mode="ctrl", T=2.0, dt=0.05,
                  N=32, fft="full", out=None):
    """rk2_if / rk3 / rk4 at dt and dt/2; the budget residual exposes the order."""
    rows = []
    for scheme in ("rk2_if", "rk3", "rk4"):
        for factor, label in ((1.0, "dt"), (0.5, "dt/2")):
            s = _run_case({"N": N, "fft": fft},
                          dict(Ro=Ro, Re=Re, mode=mode, T=T, dt=dt * factor),
                          scheme=scheme)
            rows.append({"scheme": scheme, "dt": dt * factor,
                         "Omega_peak": s["Omega_peak"], "I_BKM": s["I_BKM"],
                         "budget_residual_max": s["budget_residual_max"],
                         "budget_residual_rms": s["budget_residual_rms"]})
            print(f"  {scheme:6s} {label:4s}: Ω_peak={s['Omega_peak']:.5f}  "
                  f"I_BKM={s['I_BKM']:.4f}  budget_max={s['budget_residual_max']:.2e}")
        r = rows[-2]["budget_residual_max"] / max(rows[-1]["budget_residual_max"], 1e-30)
        print(f"    budget residual shrink (dt → dt/2): ×{r:.1f}")
    result = {"kind": "dt_refinement", "N": N, "rows": rows}
    if out:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=1)
    return result
