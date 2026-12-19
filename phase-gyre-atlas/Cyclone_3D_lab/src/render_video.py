#!/usr/bin/env python3
"""Render real 3D atmospheric cyclone-anticyclone DNS video (1280x720, 20 fps).

Directly renders the live 3D vorticity snapshots from data/snapshots_ro06.npz:
  - Left:  Baseline rotating flow (ctrl, Ro=0.60, f*=1.67)
  - Right: Constant phase-gyre BKM control (const_bkm, g=1.0)
  - Palette: Deep navy sky, warm amber/crimson cyclone core (zeta > 0),
             cool cyan/blue anticyclone dome (zeta < 0)
  - Bottom panel: Synchronized live curves of enstrophy Omega(t) & BKM integral I_BKM(t)
"""
import json
import os
import subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
FRAMES_DIR = os.path.join(ROOT, "tmp_frames")
OUT_MP4 = os.path.join(ROOT, "cyclone_anticyclone_dns_3d.mp4")

os.makedirs(FRAMES_DIR, exist_ok=True)

with open(os.path.join(DATA_DIR, "dns_summary.json"), "r", encoding="utf-8") as f:
    SUMMARY = json.load(f)

def get_run(Ro, mode):
    for r in SUMMARY["runs"]:
        if abs(r["Ro"] - Ro) < 1e-6 and r["mode"] == mode:
            return r
    raise KeyError((Ro, mode))

r_ctrl = get_run(0.60, "ctrl")
r_const = get_run(0.60, "const_bkm")

snaps_data = np.load(os.path.join(DATA_DIR, "snapshots_ro06.npz"))
snaps_ctrl = snaps_data["snaps_ctrl"]    # shape: (T, 2, N, N, N) -> [wz, wmag]
snaps_const = snaps_data["snaps_const_bkm"]
snap_t = snaps_data["snap_t"]

n_frames = len(snap_t)
N = snaps_ctrl.shape[2]

# Precompute physical coordinates (subsampled slightly for fast clean 3D scatter)
coords = np.linspace(0, 2 * np.pi, N, endpoint=False)
X, Y, Z = np.meshgrid(coords, coords, coords, indexing="ij")
# Flatten with stride 1 only for strong vorticity cores; for surface slice use z=mid
Z_MID = N // 2

# Precompute rotating camera azimuth
azims = np.linspace(-58, 12, n_frames)

fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor="#070d1a")
gs = GridSpec(2, 2, height_ratios=[3.3, 1.0], hspace=0.22, wspace=0.06,
              left=0.04, right=0.96, top=0.89, bottom=0.08)

ax_l = fig.add_subplot(gs[0, 0], projection="3d", facecolor="#070d1a")
ax_r = fig.add_subplot(gs[0, 1], projection="3d", facecolor="#070d1a")
ax_om = fig.add_subplot(gs[1, 0], facecolor="#0d1629")
ax_bk = fig.add_subplot(gs[1, 1], facecolor="#0d1629")

t_full = np.array(r_ctrl["timeseries"]["t"])
om_ctrl = np.array(r_ctrl["timeseries"]["Omega"])
om_const = np.array(r_const["timeseries"]["Omega"])
bk_ctrl = np.array(r_ctrl["timeseries"]["I_BKM"])
bk_const = np.array(r_const["timeseries"]["I_BKM"])

om_max = max(om_ctrl.max(), om_const.max()) * 1.12
bk_max = max(bk_ctrl.max(), bk_const.max()) * 1.10

# Reference vorticity threshold for 3D vortex cores
WZ_TH = 2.8

def draw_3d_panel(ax, wz_field, wmag_field, title, azim, accent):
    ax.cla()
    ax.set_facecolor("#070d1a")
    ax.set_xlim(0, 2 * np.pi)
    ax.set_ylim(0, 2 * np.pi)
    ax.set_zlim(0, 2 * np.pi)
    ax.view_init(elev=25, azim=azim)

    # Bottom pressure-like vorticity contour plane (z = mid)
    plane = wz_field[:, :, Z_MID]
    ax.contourf(X[:, :, 0], Y[:, :, 0], plane, zdir="z", offset=0.0,
                levels=np.linspace(-9.0, 9.0, 25), cmap="RdBu_r", alpha=0.58)

    # Select intense cyclone (zeta > +th) and anticyclone (zeta < -th) 3D core points
    mask_c = wz_field > WZ_TH
    mask_a = wz_field < -WZ_TH

    # Cap plotted points for crisp performance and visual clarity
    def sample_pts(mask, max_n=2600):
        idx = np.flatnonzero(mask)
        if idx.size > max_n:
            vals = np.abs(wz_field.ravel()[idx])
            top = np.argpartition(vals, -max_n)[-max_n:]
            idx = idx[top]
        return X.ravel()[idx], Y.ravel()[idx], Z.ravel()[idx], wz_field.ravel()[idx]

    if np.any(mask_a):
        xa, ya, za, va = sample_pts(mask_a)
        aa = np.clip((np.abs(va) - WZ_TH) / 8.0, 0.22, 0.90)
        sz_a = 8.0 + 18.0 * aa
        colors_a = np.zeros((len(va), 4))
        colors_a[:, 0] = 0.14
        colors_a[:, 1] = 0.62 + 0.25 * aa
        colors_a[:, 2] = 0.98
        colors_a[:, 3] = 0.28 + 0.50 * aa
        ax.scatter(xa, ya, za, c=colors_a, s=sz_a, depthshade=False, edgecolors="none")

    if np.any(mask_c):
        xc, yc, zc, vc = sample_pts(mask_c)
        ac = np.clip((vc - WZ_TH) / 9.0, 0.22, 0.95)
        sz_c = 9.0 + 22.0 * ac
        colors_c = np.zeros((len(vc), 4))
        colors_c[:, 0] = 1.00
        colors_c[:, 1] = 0.58 - 0.34 * ac
        colors_c[:, 2] = 0.18 - 0.08 * ac
        colors_c[:, 3] = 0.32 + 0.55 * ac
        ax.scatter(xc, yc, zc, c=colors_c, s=sz_c, depthshade=False, edgecolors="none")

    # Subtle Coriolis vertical rotation axis indicator
    ax.plot([np.pi, np.pi], [np.pi, np.pi], [0, 2 * np.pi],
            color="#94a3b8", ls=":", lw=1.0, alpha=0.55)

    # Clean dark panes
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.fill = False
        pane.set_edgecolor("#1e2f4d")
    ax.grid(False)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([])
    ax.set_title(title, color=accent, fontsize=11.5, fontweight="bold", pad=2)

    # Compact live stats overlay
    wmax_now = float(np.max(wmag_field))
    cyc_now = float(np.max(wz_field))
    anti_now = float(abs(np.min(wz_field)))
    ax.text2D(0.03, 0.03,
              f"||ω||∞ = {wmax_now:5.1f}   ζ+ = {cyc_now:4.1f}   |ζ−| = {anti_now:4.1f}",
              transform=ax.transAxes, color="#dbeafe", fontsize=8.8,
              bbox=dict(boxstyle="round,pad=0.3", fc="#0b1426", ec="#243a5e", alpha=0.88))

print(f"Rendering {n_frames} frames at 1280x720 ...", flush=True)
for i in range(n_frames):
    t_cur = float(snap_t[i])
    draw_3d_panel(ax_l, snaps_ctrl[i, 0], snaps_ctrl[i, 1],
                  "БАЗОВЫЙ ПОТОК (ctrl) — Ro = 0.60, f* = 1.67", azims[i], "#ff7854")
    draw_3d_panel(ax_r, snaps_const[i, 0], snaps_const[i, 1],
                  "ФАЗОВЫЙ ГИРОСКОП (const_bkm, g = 1.0)", azims[i], "#38bdf8")

    # Bottom curve 1: Enstrophy Omega(t)
    ax_om.cla()
    ax_om.set_facecolor("#0d1629")
    ax_om.plot(t_full, om_ctrl, color="#ff7854", lw=1.4, alpha=0.35)
    ax_om.plot(t_full, om_const, color="#38bdf8", lw=1.4, alpha=0.35)
    mask_t = t_full <= t_cur + 1e-6
    ax_om.plot(t_full[mask_t], om_ctrl[mask_t], color="#ff7854", lw=2.3, label="ctrl")
    ax_om.plot(t_full[mask_t], om_const[mask_t], color="#38bdf8", lw=2.3, label="const_bkm")
    ax_om.axvline(t_cur, color="#e2e8f0", lw=1.0, ls="--", alpha=0.7)
    ax_om.set_xlim(0, 4.0)
    ax_om.set_ylim(0, om_max)
    ax_om.set_ylabel("Энстрофия Ω(t)", color="#cbd5e1", fontsize=9)
    ax_om.set_xlabel("Время t*", color="#cbd5e1", fontsize=9)
    ax_om.tick_params(colors="#94a3b8", labelsize=8)
    ax_om.grid(True, color="#1e2e4a", lw=0.6)
    ax_om.legend(loc="upper left", fontsize=8, facecolor="#0d1629", edgecolor="#243a5e", labelcolor="#e2e8f0")

    # Bottom curve 2: Cumulative BKM Integral
    ax_bk.cla()
    ax_bk.set_facecolor("#0d1629")
    ax_bk.plot(t_full, bk_ctrl, color="#ff7854", lw=1.4, alpha=0.35)
    ax_bk.plot(t_full, bk_const, color="#38bdf8", lw=1.4, alpha=0.35)
    ax_bk.plot(t_full[mask_t], bk_ctrl[mask_t], color="#ff7854", lw=2.3, label="ctrl")
    ax_bk.plot(t_full[mask_t], bk_const[mask_t], color="#38bdf8", lw=2.3, label="const_bkm")
    ax_bk.axvline(t_cur, color="#e2e8f0", lw=1.0, ls="--", alpha=0.7)
    ax_bk.set_xlim(0, 4.0)
    ax_bk.set_ylim(0, bk_max)
    ax_bk.set_ylabel("Интеграл БКМ I_BKM(t)", color="#cbd5e1", fontsize=9)
    ax_bk.set_xlabel("Время t*", color="#cbd5e1", fontsize=9)
    ax_bk.tick_params(colors="#94a3b8", labelsize=8)
    ax_bk.grid(True, color="#1e2e4a", lw=0.6)
    ax_bk.legend(loc="upper left", fontsize=8, facecolor="#0d1629", edgecolor="#243a5e", labelcolor="#e2e8f0")

    # Title bar
    fig.suptitle(f"3D DNS АТМОСФЕРНОГО ДИПОЛЯ: ЦИКЛОН (янтарный ζ>0) И АНТИЦИКЛОН (голубой ζ<0)   |   t* = {t_cur:4.2f}",
                 color="#f1f5f9", fontsize=12.8, fontweight="bold", y=0.96)

    frame_path = os.path.join(FRAMES_DIR, f"frame_{i:04d}.png")
    fig.savefig(frame_path, dpi=100, facecolor="#070d1a")

plt.close(fig)

# Encode MP4 with H.264 (yuv420p for universal playback)
cmd = [
    "ffmpeg", "-y", "-framerate", "20",
    "-i", os.path.join(FRAMES_DIR, "frame_%04d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
    "-movflags", "+faststart",
    OUT_MP4,
]
print("Encoding MP4 with ffmpeg ...", flush=True)
subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Clean up temporary frames
for fn in os.listdir(FRAMES_DIR):
    os.remove(os.path.join(FRAMES_DIR, fn))
os.rmdir(FRAMES_DIR)

sz_mb = os.path.getsize(OUT_MP4) / (1024 * 1024)
print(f"Saved {OUT_MP4} ({sz_mb:.2f} MB, {n_frames} frames @ 20 fps)")
