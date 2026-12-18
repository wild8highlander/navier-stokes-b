# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — animator of plate Ⅱ (study No.29)
#  NEW editorial artifact of the atlas (not an upstream carry): animates the
#  study's constant-torsion helix (kappa = 0.8, tau = 0.4 — the pinned test
#  curve of the Frenet torsion track) with its moving Frenet trihedron
#  T (tangent), N (normal), B (binormal), on a slowly orbiting camera.
#  Deterministic, no numbers are computed or claimed — a visual only.
#  Writes: docs/EN/P29EN/graphics/animations/frenet-trihedron.gif
#          docs/EN/P29EN/graphics/renders/render-frenet-trihedron.png
#  (language-neutral: copied verbatim to docs/RU/P29/graphics/).
# =========================================================================
from __future__ import annotations

import gc
import os
import shutil

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PLATE = os.path.dirname(HERE)
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P29")

NIGHT = "#0D1421"
EDGE = "#1E2A44"
TEAL = "#0E6E6E"
RED = "#9B2C2C"
AMB = "#C98A2B"      # brightened amber for the dark stage
VIO = "#8B5CF6"     # brightened violet for the dark stage
GRAY = "#8FA3C4"

# -- the study's pinned curve: kappa = 0.8, tau = 0.4 ----------------------
KAPPA, TAU = 0.8, 0.4
R = KAPPA / (KAPPA ** 2 + TAU ** 2)          # helix radius
P = TAU / (KAPPA ** 2 + TAU ** 2)            # helix pitch / (2*pi)

T = np.linspace(0.0, 6.0 * np.pi, 600)
CURVE = np.stack([R * np.cos(T), R * np.sin(T), P * T], axis=1)


def frenet(t):
    """Exact tangent / normal / binormal of the helix at parameter t."""
    d1 = np.array([-R * np.sin(t), R * np.cos(t), P])
    d2 = np.array([-R * np.cos(t), -R * np.sin(t), 0.0])
    tng = d1 / np.linalg.norm(d1)
    nrm = d2 - (d2 @ tng) * tng
    nrm = nrm / np.linalg.norm(nrm)
    return tng, nrm, np.cross(tng, nrm)


def stage(ax):
    ax.set_facecolor(NIGHT)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor(NIGHT); pane.set_edgecolor(EDGE)
    ax.set_axis_off()
    ax.set_box_aspect((1, 1, 1.35))


def scene(ax, s):
    ax.clear()
    ax.set_facecolor(NIGHT)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor(NIGHT); pane.set_edgecolor(EDGE)
    ax.set_axis_off()
    ax.set_box_aspect((1, 1, 1.35))

    # the trail: swept arc brightens toward the trihedron
    cmap = LinearSegmentedColormap.from_list("trail", ["#16324F", TEAL])
    for j in range(0, len(T), 24):
        seg = slice(j, min(j + 25, len(T)))
        ax.plot(CURVE[seg, 0], CURVE[seg, 1], CURVE[seg, 2],
                color=cmap(j / len(T)), lw=1.7, alpha=0.85)

    # the moving trihedron
    tng, nrm, binm = frenet(T[s])
    o = CURVE[s]
    L = 0.9 / KAPPA * 0.75
    for vec, col, lab in ((tng, RED, "T"), (nrm, AMB, "N"), (binm, VIO, "B")):
        ax.quiver(*o, *(L * vec), color=col, lw=2.2,
                  arrow_length_ratio=0.16, normalize=False)
        tip = o + L * vec * 1.14
        ax.text(*tip, lab, color=col, fontsize=13, fontweight="bold")

    # the osculating circle hint (kappa = 0.8): a faint ring at the point
    phi = T[s]
    ring = np.stack([R * np.cos(phi + np.linspace(-0.5, 0.5, 24)),
                     R * np.sin(phi + np.linspace(-0.5, 0.5, 24)),
                     np.full(24, P * phi)], axis=1)
    ax.plot(ring[:, 0], ring[:, 1], ring[:, 2], color=GRAY, lw=0.7,
            alpha=0.5, ls=":")

    ax.set_xlim(-R * 1.35, R * 1.35)
    ax.set_ylim(-R * 1.35, R * 1.35)
    ax.set_zlim(P * T[0] - 1.2, P * T[-1] + 1.2)
    ax.text2D(0.5, 0.965, "kappa = 0.8   tau = 0.4   ·   B·BRIDGE №29",
              transform=ax.transAxes, ha="center", color=GRAY, fontsize=8.2)


def main():
    out_gif = os.path.join(PLATE, "graphics", "animations",
                           "frenet-trihedron.gif")
    out_png = os.path.join(PLATE, "graphics", "renders",
                           "render-frenet-trihedron.png")
    os.makedirs(os.path.dirname(out_gif), exist_ok=True)
    os.makedirs(os.path.dirname(out_png), exist_ok=True)

    fig = plt.figure(figsize=(6.2, 5.6), facecolor=NIGHT)
    ax = fig.add_subplot(111, projection="3d", facecolor=NIGHT)

    n_steps = 56
    frames = []
    for i in range(48):
        s = int(i * (len(T) - 1) / 48.0)          # the trihedron sweeps T
        az = 24 + i * 7.5                          # the camera orbits slowly
        scene(ax, s)
        ax.view_init(elev=16, azim=az)
        fig.canvas.draw()
        buf = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
        frames.append(Image.fromarray(buf))
    frames[0].save(out_gif, save_all=True, append_images=frames[1:],
                   duration=80, loop=0)
    print("gif:", out_gif, "%.0f KB" % (os.path.getsize(out_gif) / 1e3))
    del frames
    gc.collect()

    scene(ax, len(T) // 2)
    ax.view_init(elev=16, azim=40)
    fig.savefig(out_png, dpi=160, facecolor=NIGHT)
    print("png:", out_png, "%.0f KB" % (os.path.getsize(out_png) / 1e3))
    plt.close(fig)
    gc.collect()

    for sub in ("animations", "renders"):
        src = os.path.join(PLATE, "graphics", sub)
        dst = os.path.join(RU_TWIN, "graphics", sub)
        os.makedirs(dst, exist_ok=True)
        for f in sorted(os.listdir(src)):
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
        print("copied ->", dst)


if __name__ == "__main__":
    main()
