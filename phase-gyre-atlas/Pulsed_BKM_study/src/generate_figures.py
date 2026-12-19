#!/usr/bin/env python3
"""Generate publication-grade diagnostic PNG figures from verified sweep & archive JSON."""

import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SWEEP_JSON = Path("artifacts/file_generation/ttl=63d/intermediate/sweep_data/bkm_multiparam_sweep.json")
UNIFIED_JSON = Path("artifacts/file_generation/ttl=63d/output/bkm_unified_results.json")
FIG_DIR = Path("artifacts/file_generation/ttl=63d/intermediate/repo_figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.facecolor": "#ffffff",
    "axes.facecolor": "#faf9f9",
    "axes.grid": True,
    "grid.color": "#e5e7eb",
    "grid.linewidth": 0.7,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

with open(SWEEP_JSON) as f:
    sweep = json.load(f)
with open(UNIFIED_JSON) as f:
    unified = json.load(f)

runs = sweep["runs"]

def get_run(Re, mode, gain):
    for r in runs:
        if r["Re"] == Re and r["mode"] == mode and abs(r["gain"] - gain) < 1e-9:
            return r
    raise KeyError((Re, mode, gain))

# Figure 1: BKM integral trajectories across Re = 500, 1000, 1600
fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2), sharey=True)
for ax, Re in zip(axes, [500, 1000, 1600]):
    rc = get_run(Re, "ctrl", 0.0)
    rb05 = get_run(Re, "bkm", 0.5)
    rb10 = get_run(Re, "bkm", 1.0)
    re05 = get_run(Re, "enstrophy", 0.5)
    ax.plot(rc["t"], rc["I_BKM"], color="#111827", lw=2.2, label="ctrl (g=0)")
    ax.plot(rb05["t"], rb05["I_BKM"], color="#3186ff", lw=1.8, ls="--", label="BKM g=0.5")
    ax.plot(rb10["t"], rb10["I_BKM"], color="#008052", lw=1.8, ls="-.", label="BKM g=1.0")
    ax.plot(re05["t"], re05["I_BKM"], color="#6a64fd", lw=1.5, ls=":", label="dΩ/dt g=0.5")
    ax.set_title(f"Re = {Re}  (ν = {rc['nu']:.4f})", fontsize=11, fontweight="bold")
    ax.set_xlabel("Время t")
    if Re == 500:
        ax.set_ylabel(r"Интеграл БКМ  $\int_0^t \|\omega\|_\infty \, d\tau$")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.suptitle("Накопленный интеграл Била–Като–Мажды (BKM) в Taylor–Green 32³", fontsize=12.5, fontweight="bold", y=1.02)
fig.tight_layout()
fig.savefig(FIG_DIR / "fig1_bkm_sweep_comparison.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Figure 2: Enstrophy trajectories & Peak Reduction bars
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
for Re, col in [(500, "#6b7280"), (1000, "#3186ff"), (1600, "#111827")]:
    rc = get_run(Re, "ctrl", 0.0)
    rb = get_run(Re, "bkm", 1.0)
    ax1.plot(rc["t"], rc["Omega"], color=col, lw=2.0, label=f"Re={Re} ctrl")
    ax1.plot(rb["t"], rb["Omega"], color=col, lw=1.7, ls="--", label=f"Re={Re} BKM g=1.0")
ax1.set_title("Эволюция энстрофии Ω(t): ctrl vs BKM g=1.0", fontsize=11, fontweight="bold")
ax1.set_xlabel("Время t")
ax1.set_ylabel("Энстрофия Ω")
ax1.legend(frameon=False, fontsize=8, ncol=2)

re_labels = ["Re=500", "Re=1000", "Re=1600"]
x = np.arange(len(re_labels))
w = 0.25
om_b05 = [get_run(re, "bkm", 0.5)["summary"]["dOmega_peak_pct"] for re in [500, 1000, 1600]]
om_b10 = [get_run(re, "bkm", 1.0)["summary"]["dOmega_peak_pct"] for re in [500, 1000, 1600]]
w_b10  = [get_run(re, "bkm", 1.0)["summary"]["dw_inf_peak_pct"] for re in [500, 1000, 1600]]
ax2.bar(x - w, om_b05, width=w, color="#3186ff", label="ΔΩ_peak (BKM g=0.5)")
ax2.bar(x,     om_b10, width=w, color="#008052", label="ΔΩ_peak (BKM g=1.0)")
ax2.bar(x + w, w_b10,  width=w, color="#111827", label="Δ‖ω‖∞_peak (BKM g=1.0)")
ax2.axhline(0, color="#374151", lw=0.9)
ax2.set_xticks(x)
ax2.set_xticklabels(re_labels)
ax2.set_ylabel("Изменение пика к ctrl (%)")
ax2.set_title("Снижение пиков энстрофии и максимума завихренности", fontsize=11, fontweight="bold")
ax2.legend(frameon=False, fontsize=8.5)
fig.tight_layout()
fig.savefig(FIG_DIR / "fig2_enstrophy_and_peak_reduction.png", dpi=180, bbox_inches="tight")
plt.close(fig)

# Figure 3: Re_lambda scaling (archive P33EN+P34EN) & Ashurst alignment <|w_hat.e2|>
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.3))
sc_p34 = [r for r in unified["unified_re_scaling"] if r["source"] == "P34EN_archive"]
sc_p33 = [r for r in unified["unified_re_scaling"] if r["source"] == "P33EN_archive"]
ax1.plot([r["Re_lambda"] for r in sc_p34], [abs(r["Omega1_over_Omega0"]) for r in sc_p34],
         "o-", color="#111827", lw=2, ms=7, label="P34EN (16³→48³)")
ax1.scatter([r["Re_lambda"] for r in sc_p33], [abs(r["Omega1_over_Omega0"]) for r in sc_p33],
            s=95, marker="s", color="#3186ff", zorder=5, label="P33EN (32³)")
ax1.set_xlabel(r"Тейлоровское число Рейнольдса  $Re_\lambda$")
ax1.set_ylabel(r"$|\Omega_1 / \Omega_0|$")
ax1.set_title(r"Скейлинг фазового тормоза по $Re_\lambda$ (α = −0.085)", fontsize=11, fontweight="bold")
ax1.legend(frameon=False, fontsize=9)

cats = ["P34EN\nB₋θ", "P34EN\nctrl", "P34EN\nB₊θ", "Re=1600\nctrl", "Re=1600\ndΩ/dt", "Re=1600\nBKM g=1"]
vals = [
    unified["archive_p34en_alignment_means"]["B_minus"]["e2"],
    unified["archive_p34en_alignment_means"]["ctrl"]["e2"],
    unified["archive_p34en_alignment_means"]["B_plus"]["e2"],
    get_run(1600, "ctrl", 0.0)["alignment"]["e2"],
    get_run(1600, "enstrophy", 0.5)["alignment"]["e2"],
    get_run(1600, "bkm", 1.0)["alignment"]["e2"],
]
cols = ["#c52824", "#6b7280", "#008052", "#374151", "#6a64fd", "#3186ff"]
bars = ax2.bar(cats, vals, color=cols, width=0.62)
for b, v in zip(bars, vals):
    ax2.text(b.get_x() + b.get_width()/2, v + 0.008, f"{v:.3f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
ax2.set_ylim(0.45, 0.65)
ax2.set_ylabel(r"$\langle |\hat{\omega}\cdot\hat{e}_2| \rangle$")
ax2.set_title("Выравнивание Ашурста (промежуточная ось e₂)", fontsize=11, fontweight="bold")
fig.tight_layout()
fig.savefig(FIG_DIR / "fig3_ashurst_alignment_and_re_scaling.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("Generated 3 figures in", FIG_DIR)
