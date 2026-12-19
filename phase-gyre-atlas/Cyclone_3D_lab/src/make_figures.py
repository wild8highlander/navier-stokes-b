#!/usr/bin/env python3
"""Generate publication-grade figures from 3D atmospheric DNS results."""
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
FIG_DIR = os.path.join(ROOT, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

with open(os.path.join(DATA_DIR, "dns_summary.json"), "r", encoding="utf-8") as f:
    DATA = json.load(f)

RUNS = DATA["runs"]

def get_run(Ro, mode):
    for r in RUNS:
        if abs(r["Ro"] - Ro) < 1e-6 and r["mode"] == mode:
            return r
    raise KeyError((Ro, mode))

# Dark atmospheric theme
plt.rcParams.update({
    "figure.facecolor": "#0b1220",
    "axes.facecolor": "#101a2e",
    "axes.edgecolor": "#2a3b5c",
    "axes.labelcolor": "#dce6f5",
    "text.color": "#e8effa",
    "xtick.color": "#a8b8d0",
    "ytick.color": "#a8b8d0",
    "grid.color": "#1e2e4a",
    "grid.linewidth": 0.7,
    "legend.facecolor": "#101a2e",
    "legend.edgecolor": "#2a3b5c",
    "font.size": 10,
})

COLORS = {
    "ctrl": "#ff6b4a",       # warm amber-crimson (cyclone / uncontrolled)
    "const_bkm": "#38bdf8",  # cool cyan (constant brake)
    "pulsed_bkm": "#34d399", # emerald (pulsed brake)
}
LABELS = {
    "ctrl": "Базовый (ctrl)",
    "const_bkm": "Постоянный (const_bkm)",
    "pulsed_bkm": "Импульсный (pulsed_bkm)",
}
ROS = [0.25, 0.60, 1.50]
RO_TITLES = [
    "Синоптический\nRo = 0.25 (f* = 4.0)",
    "Внетропический\nRo = 0.60 (f* = 1.67)",
    "Ядро тропического циклона\nRo = 1.50 (f* = 0.67)",
]

# --- FIG 1: Enstrophy & BKM Integral across 3 Rossby regimes ---
fig, axes = plt.subplots(2, 3, figsize=(14, 7.6), sharex=True)
for j, Ro in enumerate(ROS):
    ax1 = axes[0, j]
    ax2 = axes[1, j]
    for mode in ("ctrl", "const_bkm", "pulsed_bkm"):
        r = get_run(Ro, mode)
        t = r["timeseries"]["t"]
        ax1.plot(t, r["timeseries"]["Omega"], color=COLORS[mode], lw=2.0, label=LABELS[mode])
        ax2.plot(t, r["timeseries"]["I_BKM"], color=COLORS[mode], lw=2.0, label=LABELS[mode])
    ax1.axvspan(0.75, 2.15, color="#34d399", alpha=0.08)
    ax2.axvspan(0.75, 2.15, color="#34d399", alpha=0.08)
    ax1.set_title(RO_TITLES[j], fontsize=11, pad=8)
    ax1.grid(True, alpha=0.5)
    ax2.grid(True, alpha=0.5)
    ax2.set_xlabel("Безразмерное время t*")
    if j == 0:
        ax1.set_ylabel("Энстрофия Ω(t)")
        ax2.set_ylabel("Интеграл БКМ  I_BKM(t)")
    if j == 2:
        ax1.legend(loc="upper right", fontsize=8.5)

fig.suptitle("Динамика энстрофии и интеграла БКМ: циклон–антициклон при трёх числах Россби",
             fontsize=13.5, fontweight="bold", y=0.98)
fig.text(0.5, 0.01, "Зелёная полоса — окно активации импульсного тормоза pulsed_bkm (t* ∈ [0.75, 2.15]).",
         ha="center", fontsize=9, color="#8fa5c4")
plt.tight_layout(rect=[0, 0.03, 1, 0.94])
fig.savefig(os.path.join(FIG_DIR, "fig1_diagnostics_sweep.png"), dpi=160)
plt.close(fig)

# --- FIG 2: Cyclone vs Anticyclone Asymmetry & Dissipation Cost ---
fig, axes = plt.subplots(1, 3, figsize=(14, 4.7))

# Panel A: Ro=0.60 peak cyclone vs anticyclone vorticity over time
r_ctrl = get_run(0.60, "ctrl")
r_puls = get_run(0.60, "pulsed_bkm")
t = r_ctrl["timeseries"]["t"]
ax = axes[0]
ax.plot(t, r_ctrl["timeseries"]["cyc"], color="#ff6b4a", lw=2.0, label="Циклон max(ζ>0), ctrl")
ax.plot(t, r_ctrl["timeseries"]["anti"], color="#38bdf8", lw=2.0, ls="--", label="Антициклон |min(ζ<0)|, ctrl")
ax.plot(t, r_puls["timeseries"]["cyc"], color="#fbbf24", lw=1.6, label="Циклон, pulsed_bkm")
ax.axvspan(0.75, 2.15, color="#34d399", alpha=0.08)
ax.set_title("Асимметрия ядра (Ro = 0.60)")
ax.set_xlabel("Время t*")
ax.set_ylabel("Вертикальная завихренность |ζ|")
ax.grid(True, alpha=0.5)
ax.legend(fontsize=8)

# Panel B: Bar chart of I_BKM reduction (%) across regimes
ax = axes[1]
x = np.arange(len(ROS))
w = 0.34
d_const = [-get_run(ro, "const_bkm")["dIBKM_pct"] for ro in ROS]
d_puls = [-get_run(ro, "pulsed_bkm")["dIBKM_pct"] for ro in ROS]
b1 = ax.bar(x - w/2, d_const, w, color=COLORS["const_bkm"], label="const_bkm")
b2 = ax.bar(x + w/2, d_puls, w, color=COLORS["pulsed_bkm"], label="pulsed_bkm")
for bars in (b1, b2):
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 1.0, f"-{h:.1f}%", ha="center", va="bottom", fontsize=8.5)
ax.set_xticks(x)
ax.set_xticklabels([f"Ro={ro}" for ro in ROS])
ax.set_ylim(0, 74)
ax.set_ylabel("Снижение I_BKM относительно ctrl (%)")
ax.set_title("Эффективность подавления БКМ")
ax.grid(True, axis="y", alpha=0.5)
ax.legend(fontsize=8.5)

# Panel C: Dissipation balance R_eps
ax = axes[2]
re_const = [get_run(ro, "const_bkm")["R_eps"] for ro in ROS]
re_puls = [get_run(ro, "pulsed_bkm")["R_eps"] for ro in ROS]
b1 = ax.bar(x - w/2, re_const, w, color=COLORS["const_bkm"], label="const_bkm")
b2 = ax.bar(x + w/2, re_puls, w, color=COLORS["pulsed_bkm"], label="pulsed_bkm")
for bars in (b1, b2):
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.25, f"{h:.1f}×", ha="center", va="bottom", fontsize=8.5)
ax.axhline(1.0, color="#ff6b4a", ls="--", lw=1.2, label="База ctrl (1.0×)")
ax.set_xticks(x)
ax.set_xticklabels([f"Ro={ro}" for ro in ROS])
ax.set_ylim(0, 15.2)
ax.set_ylabel("Отношение диссипации R_ε")
ax.set_title("Энергетическая цена торможения")
ax.grid(True, axis="y", alpha=0.5)
ax.legend(fontsize=8.5)

fig.suptitle("Асимметрия циклон–антициклон и цена управления фазовым гироскопом",
             fontsize=13, fontweight="bold", y=0.98)
plt.tight_layout(rect=[0, 0.0, 1, 0.93])
fig.savefig(os.path.join(FIG_DIR, "fig2_asymmetry_coriolis.png"), dpi=160)
plt.close(fig)

# --- FIG 3: (Q, R) Velocity-Gradient Teardrop at Ro = 0.60 ---
fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), sharex=True, sharey=True)
for ax, mode in zip(axes, ("ctrl", "const_bkm", "pulsed_bkm")):
    r = get_run(0.60, mode)
    Q = np.array(r["qr_sample"]["Q"])
    R = np.array(r["qr_sample"]["R"])
    ax.scatter(R, Q, s=5, alpha=0.38, color=COLORS[mode], edgecolors="none")
    # Vieillefosse discriminant curve: (27/4) R^2 + Q^3 = 0 => Q = -(27/4 * R^2)^(1/3)
    rr = np.linspace(-250, 250, 500)
    qq = -np.cbrt(6.75 * rr**2)
    ax.plot(rr, qq, color="#e2e8f0", lw=1.1, ls="--", alpha=0.8, label="Дискриминант D = 0")
    ax.axhline(0, color="#475569", lw=0.7)
    ax.axvline(0, color="#475569", lw=0.7)
    ax.set_title(f"{LABELS[mode]}\nQ>0: {r['frac_Q_pos']*100:.1f}% | (Q<0,R>0): {r['frac_strain_stretch']*100:.1f}%", fontsize=10)
    ax.set_xlabel("Инвариант R = -det(A)")
    ax.grid(True, alpha=0.4)
axes[0].set_ylabel("Инвариант Q = -½ Tr(A²)")
axes[0].set_xlim(-160, 160)
axes[0].set_ylim(-60, 80)
axes[0].legend(loc="upper left", fontsize=8)
fig.suptitle("«Капля» инвариантов градиента скорости (Q, R) при Ro = 0.60 (пик энстрофии)",
             fontsize=13, fontweight="bold", y=0.98)
plt.tight_layout(rect=[0, 0.0, 1, 0.92])
fig.savefig(os.path.join(FIG_DIR, "fig3_qr_teardrop.png"), dpi=160)
plt.close(fig)

# --- FIG 4: Isotropic 3D Energy Spectrum E(k) ---
fig, axes = plt.subplots(1, 3, figsize=(14, 4.5), sharey=True)
for ax, Ro in zip(axes, ROS):
    for mode in ("ctrl", "const_bkm", "pulsed_bkm"):
        r = get_run(Ro, mode)
        k = np.array(r["spectrum"]["k"], dtype=float)
        Ek = np.array(r["spectrum"]["E_k"], dtype=float)
        mask = Ek > 1e-12
        ax.loglog(k[mask], Ek[mask], "o-", ms=3.5, lw=1.8, color=COLORS[mode], label=LABELS[mode])
    kref = np.array([2.0, 10.0])
    ax.loglog(kref, 0.12 * (kref / 2.0)**(-5.0/3.0), ":", color="#fbbf24", lw=1.4, label="k⁻⁵/³")
    ax.loglog(kref, 0.12 * (kref / 2.0)**(-3.0), "--", color="#94a3b8", lw=1.2, label="k⁻³ (2D/QG)")
    ax.set_title(f"Ro = {Ro:.2f}")
    ax.set_xlabel("Волновое число k")
    ax.grid(True, which="both", alpha=0.35)
axes[0].set_ylabel("Спектр энергии E(k)")
axes[2].legend(loc="lower left", fontsize=7.8)
fig.suptitle("Трёхмерные спектры кинетической энергии E(k) в момент пика энстрофии",
             fontsize=13, fontweight="bold", y=0.98)
plt.tight_layout(rect=[0, 0.0, 1, 0.92])
fig.savefig(os.path.join(FIG_DIR, "fig4_energy_spectrum.png"), dpi=160)
plt.close(fig)

print("Generated 4 figures in figures/")
