#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_figures.py -- рисунки unified_lab: башня триад + ЭМПИРИЧЕСКИЕ панорамы.

  fig_tower.png            -- демонстрация (синтетика, тот же рисунок, что --demo);
  fig_emp_zeta.png         -- РЕАЛЬНАЯ завихренность 850 гПа с детектированной триадой;
  fig_emp_breathing.png    -- РЕАЛЬНЫЙ ряд (a, Gamma_tot) и гармонические модели качки;
  fig_emp_spectrum.png     -- РЕАЛЬНЫЙ зональный спектр E(k), наклон, eps, барьер k*, Ф.
Запуск: python3 make_figures.py            (нужны данные: python3 fetch_data.py)
        python3 make_figures.py --outdir . --no-empirical
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np


def fig_tower(outdir: str):
    from triad_lab import viz
    path = os.path.join(outdir, "fig_tower.png")
    viz.demo(path)
    print(f"  {path}")


def fig_emp_zeta(emp, outdir: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = emp.level_pipeline(None, 850.0, max_series=488)
    st = res["state"]
    f = res["field"]
    zeta = emp.vorticity_anomaly(f)                # синоптическая аномалия
    # срез состояния st0: его время = середина эпизода
    t_mid = int(round(res["t"][len(res["t"]) // 2] * 4))
    z = zeta[t_mid]
    fig, ax = plt.subplots(figsize=(7.4, 5.6), constrained_layout=True)
    vmax = float(np.nanpercentile(np.abs(z), 98)) * 1e4
    lv = np.linspace(-vmax, vmax, 33)
    im = ax.contourf(f.lon, f.lat, z * 1e4, levels=lv, cmap="RdBu_r", extend="both")
    plt.colorbar(im, ax=ax, label="аномалия завихренности, 1e-4 с^-1")
    lats = st.meta.get("lat_triad"); lons = st.meta.get("lon_triad")
    if lats and lons:
        for i, (la, lo) in enumerate(zip(lats, lons)):
            c = "red" if st.gamma[i] > 0 else "blue"
            ax.scatter([lo], [la], c=c, s=90, edgecolors="k", zorder=5)
        for i in range(3):
            j = (i + 1) % 3
            ax.plot([lons[i], lons[j]], [lats[i], lats[j]], "k-", lw=1.2, alpha=.8)
    ax.set_title(f"ЭМПИРИКА: NCEP/NCAR R2, {f.level_hpa:.0f} гПа, t={t_mid/4:.1f} сут; "
                 f"детекция триады аномалий (красные +, синие -)", fontsize=10)
    ax.set_xlabel("долгота, град"); ax.set_ylabel("широта, град")
    p = os.path.join(outdir, "fig_emp_zeta.png")
    fig.savefig(p, dpi=140); plt.close(fig)
    print(f"  {p}")


def fig_emp_breathing(emp, outdir: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = emp.level_pipeline(None, 850.0, max_series=488)
    t, a, G = res["t"], res["a"] / 1e3, res["G"] / 1e6
    P = res["period_d"]; br = res["breathing"]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), constrained_layout=True)
    for ax, y, name in ((axes[0], a, "сторона a, км"), (axes[1], G, "суммарная циркуляция, 1e6 м^2/с")):
        ax.plot(t, y, ".", ms=4, color="tab:blue", label="ЭМПИРИКА (NCEP R2)")
        om = 2 * np.pi / P
        A = np.column_stack([np.ones_like(t), np.cos(om * t), np.sin(om * t)])
        pred = A @ np.linalg.lstsq(A, y, rcond=None)[0]
        ax.plot(t, pred, "-", color="tab:red", lw=1.6,
                label=f"гармоника P={P:.1f} сут")
        ax.set_xlabel("время, сут"); ax.set_ylabel(name)
        ax.legend(fontsize=8); ax.grid(alpha=.3)
    axes[0].set_title(f"качка 'measured': ea={br.ea:+.3f}", fontsize=10)
    axes[1].set_title(f"eg={br.eg:+.3f}, psi={br.psi:+.2f} рад", fontsize=10)
    p = os.path.join(outdir, "fig_emp_breathing.png")
    fig.savefig(p, dpi=140); plt.close(fig)
    print(f"  {p}")


def laws_phi(k_a, kstar):
    from triad_lab import laws
    try:
        return laws.phi_fraction(k_a, kstar)
    except Exception:
        return float("nan")


def fig_emp_spectrum(emp, outdir: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fld = emp.load_fields(None, 850.0)
    spec = emp.zonal_spectrum(fld)
    k, P, slope, eps = spec["k"], spec["P"], spec["slope"], spec["eps"]
    br = emp.barrier_from_eps(eps)
    res = emp.level_pipeline(None, 850.0, max_series=488)
    k_a = 2 * math.pi / res["a_mean"]
    phi = laws_phi(k_a, br["kstar"])
    fig, ax = plt.subplots(figsize=(7.4, 5.2), constrained_layout=True)
    ax.loglog(k, P, "o-", ms=4, lw=1.2, color="tab:blue",
              label="E(k): зональный спектр KE (ЭМПИРИКА)")
    ref = P[2] * (k / k[2]) ** (-5.0 / 3.0)
    ax.loglog(k, ref, "--", color="tab:gray", lw=1.0, label="наклон -5/3 (K41, ориентир)")
    ax.axvspan(k[0], k[-1], color="tab:orange", alpha=.10,
               label=f"полоса прибора {emp.INSTRUMENT['band_km']} км")
    ax.axvline(k_a, color="tab:red", lw=1.4,
               label=f"k_a = 2*pi/a триады = {k_a:.2e} 1/м")
    ax.axvline(br["kstar"], color="tab:green", lw=1.4,
               label=f"k* = xi* eps^1/4 nu^-3/4 = {br['kstar']:.2e} 1/м")
    ax.set_xlabel("волновое число k, 1/м"); ax.set_ylabel("E(k), м^3/с^2")
    ax.set_title(f"ЭМПИРИКА: наклон {slope:.2f}; eps={eps:.1e} м^2/с^3; "
                 f"Ф(k_a)={phi:.3f}", fontsize=10)
    ax.legend(fontsize=8, loc="lower left")
    ax.grid(alpha=.3, which="both")
    p = os.path.join(outdir, "fig_emp_spectrum.png")
    fig.savefig(p, dpi=140); plt.close(fig)
    print(f"  {p}")


def main(argv):
    outdir = argv[argv.index("--outdir") + 1] if "--outdir" in argv else "."
    os.makedirs(outdir, exist_ok=True)
    from triad_lab import empirical as emp
    fig_tower(outdir)
    if "--no-empirical" in argv:
        return 0
    if not emp.fields_available():
        print("эмпирических данных нет (python3 fetch_data.py): эмпирические рисунки пропущены")
        return 0
    fig_emp_zeta(emp, outdir)
    fig_emp_breathing(emp, outdir)
    fig_emp_spectrum(emp, outdir)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
