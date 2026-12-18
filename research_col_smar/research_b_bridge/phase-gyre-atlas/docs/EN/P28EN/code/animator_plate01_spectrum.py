# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — animator of plate Ⅰ (study No.28)
#  NEW editorial artifact of the atlas (not an upstream carry): renders the
#  study's own synthetic fields — ABC Beltrami and Taylor–Green, exactly as
#  defined in protocolith_plate01_spectrum.py — as rotating 3-D magnitude
#  isosurfaces, plus a static 3-D render of every field of the study.
#  Deterministic, no numbers are computed or claimed — a visual only.
#  Writes: docs/EN/P28EN/graphics/animations/*.gif, graphics/renders/*.png
#  (language-neutral: copied verbatim to docs/RU/P28/graphics/).
# =========================================================================
from __future__ import annotations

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
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P28")

TEAL = "#0E6E6E"
NIGHT = "#0D1421"
EDGE = "#1E2A44"

# the atlas render palette: deep navy -> teal -> amber
RENDER_CMAP = LinearSegmentedColormap.from_list(
    "gyre", ["#16324F", "#0E6E6E", "#3FBFBF", "#D9A441", "#F2D7A0"])

N = 24                                   # render grid (fields are analytic)
_g = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)
X, Y, Z = np.meshgrid(_g, _g, _g, indexing="ij")

# -- the study's own fields (protocolith_plate01_spectrum.py, main()) -----
ABC = np.array([np.sin(Z) + np.cos(Y), np.sin(X) + np.cos(Z),
                np.sin(Y) + np.cos(X)])
TG = np.array([np.sin(X) * np.cos(Y), -np.cos(X) * np.sin(Y),
               np.zeros_like(X)])
HELIC = np.array([np.sin(Y) + 0.3 * np.sin(Z),
                  np.sin(Z) + 0.3 * np.sin(X),
                  np.sin(X) + 0.3 * np.sin(Y)])

FIELDS = {"abc-beltrami": ABC, "taylor-green": TG, "helical": HELIC}
ANIMATED = ("abc-beltrami", "taylor-green")   # the two rotating GIFs


def surface_polys(ax, u, level_q):
    """Isosurface of |u| at the level_q quantile.

    Colored by the field value on the surface; for fields whose |u| is
    (near-)constant on the level set (Taylor–Green tubes), falls back to a
    height coloring so the render keeps its depth gradient."""
    mag = np.sqrt((u * u).sum(0))
    level = float(np.quantile(mag, level_q))
    verts, faces, _, _ = measure.marching_cubes(mag, level=level)
    vals = ndimage.map_coordinates(mag, verts.T - 0.5, order=1)
    if float(vals.max() - vals.min()) < 1e-6 * max(1.0, abs(level)):
        vals = verts[:, 2]
    vmin, vmax = float(vals.min()), float(vals.max())
    col = RENDER_CMAP((vals - vmin) / max(vmax - vmin, 1e-12))
    poly = Poly3DCollection(verts[faces], facecolors=col, edgecolor="none",
                            linewidths=0.0, alpha=0.94)
    ax.add_collection3d(poly)
    s = mag.shape[0]
    ax.set_xlim(0, s); ax.set_ylim(0, s); ax.set_zlim(0, s)
    ax.set_box_aspect((1, 1, 1))


def stage(ax, tag):
    ax.set_facecolor(NIGHT)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor(NIGHT); pane.set_edgecolor(EDGE)
    ax.set_axis_off()
    ax.view_init(elev=18, azim=0)
    ax.text2D(0.5, 0.965, tag, transform=ax.transAxes, ha="center",
              color="#8FA3C4", fontsize=8.2)


def render_gif(name, u, level_q, tag):
    """Rotating render as an animated GIF: a manual frame loop (each frame is
    rasterized once and handed to PIL immediately, so nothing accumulates)."""
    out = os.path.join(PLATE, "graphics", "animations",
                       f"field-{name}.gif")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig = plt.figure(figsize=(5.6, 4.6), facecolor=NIGHT)
    ax = fig.add_subplot(111, projection="3d", facecolor=NIGHT)
    surface_polys(ax, u, level_q)
    stage(ax, tag)
    frames = []
    for i in range(48):
        ax.view_init(elev=18, azim=i * 7.5)
        fig.canvas.draw()
        buf = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
        frames.append(Image.fromarray(buf))
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=80, loop=0)
    plt.close(fig)
    del frames
    gc.collect()
    print("gif:", out, "%.0f KB" % (os.path.getsize(out) / 1e3))


import gc


def render_png(name, u, level_q, tag):
    out = os.path.join(PLATE, "graphics", "renders",
                       f"render-{name}.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig = plt.figure(figsize=(6.0, 5.0), facecolor=NIGHT,
                     constrained_layout=True)
    ax = fig.add_subplot(111, projection="3d", facecolor=NIGHT)
    surface_polys(ax, u, level_q)
    stage(ax, tag)
    ax.view_init(elev=20, azim=35)
    fig.savefig(out, dpi=160, facecolor=NIGHT)
    plt.close(fig)
    gc.collect()
    print("png:", out, "%.0f KB" % (os.path.getsize(out) / 1e3))


def main():
    tags = {"abc-beltrami": "ABC Beltrami  ·  B·BRIDGE №28",
            "taylor-green": "Taylor–Green  ·  B·BRIDGE №28",
            "helical": "helical  ·  B·BRIDGE №28"}
    levels = {"abc-beltrami": 0.86, "taylor-green": 0.84, "helical": 0.86}
    for name, u in FIELDS.items():
        render_png(name, u, levels[name], tags[name])
    for name in ANIMATED:
        render_gif(name, FIELDS[name], levels[name], tags[name])

    # language-neutral artifacts -> the RU twin folder
    for sub in ("animations", "renders"):
        src = os.path.join(PLATE, "graphics", sub)
        dst = os.path.join(RU_TWIN, "graphics", sub)
        os.makedirs(dst, exist_ok=True)
        for f in sorted(os.listdir(src)):
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
        print("copied ->", dst)


if __name__ == "__main__":
    main()
