#!/usr/bin/env python3
"""
Renders:
1. fig4_v2_qr_and_spectrum.png — (Q, R) teardrop invariants & Energy spectrum E(k) at Re=1600, t=8.0
2. vortex_gyre_dns_3d.mp4 — Real-data 3D ocean-water vorticity field animation (ctrl vs pulsed_gate, Re=1600)
"""

import json
import subprocess
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

V2_DIR = Path("artifacts/file_generation/ttl=63d/intermediate/v2_data")
OUT_DIR = Path("artifacts/file_generation/ttl=63d/output")
FIG_DIR = Path("artifacts/file_generation/ttl=63d/intermediate/repo_figures")
FRAME_DIR = Path("/tmp/gyre_video_frames")
FRAME_DIR.mkdir(parents=True, exist_ok=True)
for old in FRAME_DIR.glob("*.png"):
    old.unlink()

with open(V2_DIR / "v2_pulsed_qr_spectrum.json") as f:
    v2 = json.load(f)

# 1. Generate fig4_v2_qr_and_spectrum.png
runs_1600 = {r["mode"]: r for r in v2["runs"] if r["Re"] == 1600}
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.5))
colors = {"ctrl": "#111827", "const_bkm": "#008052", "pulsed_gate": "#3186ff"}
labels = {"ctrl": "ctrl (g=0)", "const_bkm": "const BKM (25 киков)", "pulsed_gate": "pulsed 4.2–7.0 (9 киков)"}

# Vieillefosse tail discriminant line: (27/4) R^2 + Q^3 = 0 -> Q = -((27/4)R^2)^(1/3)
R_line = np.linspace(-5.5, 5.5, 300)
Q_line = -((27.0 / 4.0) * (R_line ** 2)) ** (1.0 / 3.0)
ax1.plot(R_line, Q_line, color="#9ca3af", lw=1.2, ls="--", label="Граница Вьейфосса")
for mode in ["ctrl", "pulsed_gate", "const_bkm"]:
    qr = runs_1600[mode]["qr_t8"]
    ax1.scatter(qr["sample_R"], qr["sample_Q"], s=6, alpha=0.45, color=colors[mode], label=labels[mode], edgecolors="none")
ax1.set_xlim(-5.5, 5.5)
ax1.set_ylim(-4.5, 8.5)
ax1.axhline(0, color="#d1d5db", lw=0.7)
ax1.axvline(0, color="#d1d5db", lw=0.7)
ax1.set_xlabel("Норм. инвариант R / ⟨ω²/4⟩³/²")
ax1.set_ylabel("Норм. инвариант Q / ⟨ω²/4⟩")
ax1.set_title("Капля (Q, R) при Re=1600, t=8.0", fontsize=11, fontweight="bold")
ax1.legend(frameon=False, fontsize=8, markerscale=2.2)
ax1.grid(color="#e5e7eb", lw=0.6)

# Energy spectrum E(k)
for mode, ls in [("ctrl", "-"), ("const_bkm", "--"), ("pulsed_gate", ":")]:
    sp = runs_1600[mode]["spectrum_t8"]
    ax2.loglog(sp["k"], np.maximum(sp["E_k"], 1e-12), ls=ls, lw=2.0, color=colors[mode], label=labels[mode])
k_ref = np.array([2.0, 8.0])
ax2.loglog(k_ref, 0.06 * (k_ref ** (-5.0 / 3.0)), color="#9ca3af", lw=1.2, ls="-.", label=r"$k^{-5/3}$ (ориентир)")
ax2.set_xlabel("Волновое число k")
ax2.set_ylabel("Энергетический спектр E(k)")
ax2.set_title("Спектр энергии E(k) при Re=1600, t=8.0", fontsize=11, fontweight="bold")
ax2.legend(frameon=False, fontsize=8.5)
ax2.grid(color="#e5e7eb", lw=0.6, which="both")
fig.tight_layout()
fig.savefig(FIG_DIR / "fig4_v2_qr_and_spectrum.png", dpi=180, bbox_inches="tight")
plt.close(fig)
print("Saved fig4_v2_qr_and_spectrum.png")

# 2. Render 3D ocean-water vorticity animation from real DNS 32^3 frames
d_ctrl = np.load(V2_DIR / "frames_re1600_ctrl.npz")
d_puls = np.load(V2_DIR / "frames_re1600_pulsed_gate.npz")
w_ctrl_all = d_ctrl["wmag"]  # (41, 32, 32, 32)
w_puls_all = d_puls["wmag"]
ts = d_ctrl["t"]

# Deep-ocean realistic water colormap
ocean_cmap = LinearSegmentedColormap.from_list(
    "ocean_vortex",
    [
        (0.0,  "#04182b"),
        (0.28, "#0b4f7a"),
        (0.58, "#0ea5c6"),
        (0.82, "#5eead4"),
        (1.0,  "#e0f7ff"),
    ],
)

# Precompute normalized 3D grid coordinates on 16^3 stride for crisp fast volume scatter
stride = 2
n_s = 32 // stride
coords = np.linspace(-1, 1, n_s)
GX, GY, GZ = np.meshgrid(coords, coords, coords, indexing="ij")
gx, gy, gz = GX.ravel(), GY.ravel(), GZ.ravel()

# Smoothly interpolate 41 DNS snapshots -> 120 video frames (20 fps = 6 sec)
n_video = 120
src_idx = np.linspace(0, len(ts) - 1, n_video)
r_ctrl_ts = runs_1600["ctrl"]
r_puls_ts = runs_1600["pulsed_gate"]

fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor="#030d18")
ax_l = fig.add_axes([0.02, 0.22, 0.46, 0.68], projection="3d", facecolor="#030d18")
ax_r = fig.add_axes([0.52, 0.22, 0.46, 0.68], projection="3d", facecolor="#030d18")
ax_bot = fig.add_axes([0.07, 0.06, 0.86, 0.14], facecolor="#061626")

vmax_global = float(np.percentile(w_ctrl_all, 99.6))

def style_3d(ax, title, elev, azim):
    ax.clear()
    ax.set_facecolor("#030d18")
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.05, 1.05)
    ax.set_zlim(-1.05, 1.05)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor((0.02, 0.09, 0.16, 0.35))
        pane.set_edgecolor((0.18, 0.55, 0.78, 0.22))
    ax.set_title(title, color="#d8f3ff", fontsize=12.5, fontweight="bold", pad=-4)

for fi in range(n_video):
    si = src_idx[fi]
    i0 = int(np.floor(si))
    i1 = min(len(ts) - 1, i0 + 1)
    frac = si - i0

    t_cur = float(ts[i0] + frac * (ts[i1] - ts[i0]))
    wc = ((1 - frac) * w_ctrl_all[i0] + frac * w_ctrl_all[i1])[::stride, ::stride, ::stride].ravel()
    wp = ((1 - frac) * w_puls_all[i0] + frac * w_puls_all[i1])[::stride, ::stride, ::stride].ravel()

    # Keep water-coherent high-vorticity filaments visible
    thr = max(1.4, float(np.percentile(wc, 62)))
    mc = wc > thr
    mp = wp > thr

    elev = 22.0 + 6.0 * np.sin(2.0 * np.pi * fi / n_video)
    azim = 32.0 + 145.0 * (fi / n_video)

    style_3d(ax_l, "Контроль (Re = 1600)", elev, azim)
    if np.any(mc):
        nc = np.clip(wc[mc] / vmax_global, 0.0, 1.0)
        rgba_l = ocean_cmap(nc)
        rgba_l[:, 3] = 0.20 + 0.62 * nc
        ax_l.scatter(
            gx[mc], gy[mc], gz[mc],
            c=rgba_l,
            s=14.0 + 105.0 * (nc ** 1.6),
            edgecolors="none", depthshade=False,
        )

    style_3d(ax_r, "Импульсный Bθ-тормоз (t ∈ [4.2, 7.0])", elev, azim)
    if np.any(mp):
        np_ = np.clip(wp[mp] / vmax_global, 0.0, 1.0)
        rgba_r = ocean_cmap(np_)
        rgba_r[:, 3] = 0.20 + 0.62 * np_
        ax_r.scatter(
            gx[mp], gy[mp], gz[mp],
            c=rgba_r,
            s=14.0 + 105.0 * (np_ ** 1.6),
            edgecolors="none", depthshade=False,
        )

    # Bottom live enstrophy curve
    ax_bot.clear()
    ax_bot.set_facecolor("#061626")
    ax_bot.plot(r_ctrl_ts["t"], r_ctrl_ts["Omega"], color="#9be7ff", lw=1.8, alpha=0.85, label="Энстрофия Ω(t) ctrl")
    ax_bot.plot(r_puls_ts["t"], r_puls_ts["Omega"], color="#2dd4bf", lw=1.8, ls="--", label="Ω(t) импульсный Bθ")
    ax_bot.axvspan(4.2, 7.0, color="#0ea5c6", alpha=0.14, label="Окно тормоза")
    ax_bot.axvline(t_cur, color="#e0f7ff", lw=1.6)
    ax_bot.set_xlim(0, 10)
    ax_bot.set_ylim(0, 6.9)
    ax_bot.tick_params(colors="#8fb8d4", labelsize=8.5)
    for sp in ax_bot.spines.values():
        sp.set_color("#1e4e6e")
    ax_bot.legend(loc="upper left", frameon=False, labelcolor="#d8f3ff", fontsize=8.5, ncol=3)

    # Title banner
    fig.suptitle(
        f"Живое 3D-поле завихренности |ω(x,y,z,t)| · Taylor–Green DNS 32³ · t* = {t_cur:4.2f}",
        color="#e6f9ff", fontsize=14, fontweight="bold", y=0.96,
    )
    fig.savefig(FRAME_DIR / f"frame_{fi:04d}.png", dpi=100, facecolor="#030d18")

plt.close(fig)

out_mp4 = OUT_DIR / "vortex_gyre_dns_3d.mp4"
if out_mp4.exists():
    out_mp4.unlink()
cmd = [
    "ffmpeg", "-y", "-framerate", "20",
    "-i", str(FRAME_DIR / "frame_%04d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
    "-movflags", "+faststart",
    str(out_mp4),
]
subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"VIDEO CREATED: {out_mp4} ({out_mp4.stat().st_size:,} bytes)")
