# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — animator of plate Ⅲ (study No.30)
#  NEW editorial artifact of the atlas (not an upstream carry): renders the
#  REAL pinned P4 cascade — the exact deterministic trajectory the study
#  audited (48^3, nu = 0.0035, dt = 0.004, seed 424242; 1600 spin-up steps,
#  then the audited snapshot window) — as rotating 3-D isosurfaces of the
#  vorticity magnitude |omega| at the 98.5th percentile: the intense vortex
#  tubes of real turbulence. Six snapshots of the decay window rotate in
#  sequence. The fields come from the pinned run; nothing is altered.
#  Writes: docs/EN/P30EN/graphics/animations/real-cascade-turbulence.gif
#          docs/EN/P30EN/graphics/renders/render-real-cascade.png
#  (language-neutral: copied verbatim to docs/RU/P30/graphics/).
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
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from skimage import measure
from scipy import ndimage
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PLATE = os.path.dirname(HERE)
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P30")

NIGHT = "#0D1421"
EDGE = "#1E2A44"
GRAY = "#8FA3C4"
RENDER_CMAP = LinearSegmentedColormap.from_list(
    "gyre", ["#16324F", "#0E6E6E", "#3FBFBF", "#D9A441", "#F2D7A0"])

# The cached fields of the pinned run (scripts/build_p4_field_cache.py).
CACHE = "/home/z/my-project/scripts/_cache/p4_fields_cache.npz"
LEVEL_Q = 0.985        # the intense vortex tubes
SNAP_ID = 3            # the middle snapshot for the static render
RENDER_N = 32          # display coarse-grain (48^3 -> 32^3) so the render
                       # stays light; the field itself is the pinned one


def isosurface(ax, w):
    mag = ndimage.zoom(w, RENDER_N / w.shape[0], order=1)
    level = float(np.quantile(mag, LEVEL_Q))
    verts, faces, _, _ = measure.marching_cubes(mag, level=level)
    vals = ndimage.map_coordinates(mag, verts.T - 0.5, order=1)
    vmin, vmax = float(vals.min()), float(vals.max())
    col = RENDER_CMAP((vals - vmin) / max(vmax - vmin, 1e-12))
    poly = Poly3DCollection(verts[faces], facecolors=col, edgecolor="none",
                            linewidths=0.0, alpha=0.96)
    ax.add_collection3d(poly)
    s = mag.shape[0]
    ax.set_xlim(0, s); ax.set_ylim(0, s); ax.set_zlim(0, s)
    ax.set_box_aspect((1, 1, 1))


def stage(ax, tag):
    ax.set_facecolor(NIGHT)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor(NIGHT); pane.set_edgecolor(EDGE)
    ax.set_axis_off()
    ax.text2D(0.5, 0.965, tag, transform=ax.transAxes, ha="center",
              color=GRAY, fontsize=8.2)


TAG = ("the pinned P4 cascade  ·  48³  ·  ν = 0.0035  ·  seed 424242"
       "  ·  |ω| iso at q98.5  ·  B·BRIDGE №30")


def main():
    data = np.load(CACHE)
    omegas = data["omega"]            # (6, 48, 48, 48) — the audited window

    out_gif = os.path.join(PLATE, "graphics", "animations",
                           "real-cascade-turbulence.gif")
    out_png = os.path.join(PLATE, "graphics", "renders",
                           "render-real-cascade.png")
    os.makedirs(os.path.dirname(out_gif), exist_ok=True)
    os.makedirs(os.path.dirname(out_png), exist_ok=True)

    fig = plt.figure(figsize=(5.4, 4.8), facecolor=NIGHT)
    ax = fig.add_subplot(111, projection="3d", facecolor=NIGHT)

    frames = []
    n_snaps = len(omegas)
    for si in range(n_snaps):
        ax.clear()
        isosurface(ax, omegas[si])
        stage(ax, TAG + "  ·  snapshot %d/%d" % (si + 1, n_snaps))
        for k in range(8):                      # 8 camera angles per snapshot
            ax.view_init(elev=20, azim=k * 7.5 + si * 15)
            fig.canvas.draw()
            buf = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
            frames.append(Image.fromarray(buf))
        gc.collect()
    frames[0].save(out_gif, save_all=True, append_images=frames[1:],
                   duration=110, loop=0)
    print("gif:", out_gif, "%.0f KB" % (os.path.getsize(out_gif) / 1e3))
    del frames
    gc.collect()

    ax.clear()
    isosurface(ax, omegas[SNAP_ID])
    stage(ax, TAG)
    ax.view_init(elev=20, azim=35)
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
