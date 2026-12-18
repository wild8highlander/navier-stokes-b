# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — animator of plate Ⅳ (study No.31)
#  NEW editorial artifact of the atlas (not an upstream carry): draws the
#  study's measured response surface — the odd core-flux response
#  dPi_core_odd_rel(theta, t) across all 24 audited snapshots and every
#  swept angle of the pinned protocol p31a — as a rotating 3-D surface.
#  Only measured protocol points are drawn (the mesh joins them); no new
#  numbers are computed. Writes EN- and RU-labelled variants:
#    docs/EN/P31EN/graphics/animations/response-surface_en.gif
#    docs/RU/P31/graphics/animations/response-surface_ru.gif
#  and a static render in both folders.
# =========================================================================
from __future__ import annotations

import gc
import json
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
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P31")

NIGHT = "#0D1421"
EDGE = "#1E2A44"
GRAY = "#8FA3C4"
TEAL = "#3FBFBF"
SURF_CMAP = LinearSegmentedColormap.from_list(
    "gyre-div", ["#F2D7A0", "#D9A441", "#0E6E6E", "#16324F"])

PROTO = json.load(open(os.path.join(PLATE, "results",
                                    "transport-audit.protocol.json")))
SNAPS = [s for s in PROTO["snapshots"] if "sweep" in s]  # si 0, 8, 16, 23
THETAS = sorted(SNAPS[0]["sweep"], key=float)           # the swept angles
Z = np.array([[s["sweep"][th]["dPi_core_odd_rel"] * 100.0
               for th in THETAS] for s in SNAPS])
TH = np.array([float(t) for t in THETAS])
SI = np.arange(len(SNAPS))
THG, SIG = np.meshgrid(TH, SI)

L = {
    "en": dict(
        tag="the response surface  ΔΠ_core(θ, t)  ·  odd part, %  ·  "
            "B·BRIDGE №31 · 4 swept snapshots × 5 angles, pinned P4 cascade",
        snap="snapshot", ang="θ (rad)",
        val="ΔΠ_core  (%, odd part)"),
    "ru": dict(
        tag="поверхность отклика  ΔΠ_core(θ, t)  ·  нечётная часть, %  ·  "
            "B·BRIDGE №31 · 4 снапшотов × 5 углов, закреплённый каскад P4",
        snap="снапшот", ang="θ (рад)",
        val="ΔΠ_core  (%, нечётная часть)"),
}


def stage(ax, lang):
    d = L[lang]
    ax.set_facecolor(NIGHT)
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.set_facecolor(NIGHT); pane.set_edgecolor(EDGE)
    ax.set_xlabel(d["ang"], color=GRAY, fontsize=8)
    ax.set_ylabel(d["snap"], color=GRAY, fontsize=8)
    ax.set_zlabel(d["val"], color=GRAY, fontsize=8)
    ax.tick_params(colors=GRAY, labelsize=6.5)
    ax.set_zlim(Z.min() * 1.12, Z.max() * 0.6 + 0.05)
    ax.text2D(0.5, 0.965, d["tag"], transform=ax.transAxes, ha="center",
              color=GRAY, fontsize=7.4)


def build_frames(fig, ax, lang):
    frames = []
    for i in range(48):
        ax.view_init(elev=24, azim=i * 7.5)
        fig.canvas.draw()
        buf = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
        frames.append(Image.fromarray(buf))
    return frames


def main():
    fig = plt.figure(figsize=(6.4, 5.4), facecolor=NIGHT)
    ax = fig.add_subplot(111, projection="3d", facecolor=NIGHT)

    for lang in ("en", "ru"):
        ax.clear()
        ax.plot_surface(THG, SIG, Z, cmap=SURF_CMAP, rstride=1, cstride=1,
                        linewidth=0.1, edgecolor="#0D1421", antialiased=True,
                        alpha=0.98)
        stage(ax, lang)

        folder = PLATE if lang == "en" else RU_TWIN
        out_gif = os.path.join(folder, "graphics", "animations",
                               "response-surface_%s.gif" % lang)
        out_png = os.path.join(folder, "graphics", "renders",
                               "render-response-surface_%s.png" % lang)
        os.makedirs(os.path.dirname(out_gif), exist_ok=True)
        os.makedirs(os.path.dirname(out_png), exist_ok=True)

        frames = build_frames(fig, ax, lang)
        frames[0].save(out_gif, save_all=True, append_images=frames[1:],
                       duration=80, loop=0)
        print("gif:", out_gif, "%.0f KB" % (os.path.getsize(out_gif) / 1e3))
        del frames
        gc.collect()

        ax.view_init(elev=24, azim=40)
        fig.savefig(out_png, dpi=160, facecolor=NIGHT)
        print("png:", out_png, "%.0f KB" % (os.path.getsize(out_png) / 1e3))
        gc.collect()

    plt.close(fig)


if __name__ == "__main__":
    main()
