# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — animator of plate Ⅴ (study No.32)
#  NEW editorial artifact of the atlas (not an upstream carry): animates the
#  study's measured dissipation ledgers of the dynamical brake twins — the
#  odd response of the rotated twin dEps_odd(t), the decoherent control
#  dEps_dec_odd(t) and the mirror ghost (-dEps_odd, oddness made visible) —
#  from the pinned protocol p32b. Only measured protocol points are drawn;
#  no new numbers are computed. Writes EN- and RU-labelled variants:
#    docs/EN/P32EN/graphics/animations/brake-twins_en.gif
#    docs/RU/P32/graphics/animations/brake-twins_ru.gif
#  and a static render in both folders.
# =========================================================================
from __future__ import annotations

import gc
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PLATE = os.path.dirname(HERE)
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P32")

NIGHT = "#0D1421"
EDGE = "#31405E"
TEAL = "#3FBFBF"
GRAY = "#8FA3C4"
VIO = "#A78BFA"
AMBER = "#D9A441"

PROTO = json.load(open(os.path.join(PLATE, "results",
                                    "dynamical-brake.protocol.json")))
LED = PROTO["ledgers"]
T = np.array(sorted(int(k) for k in LED["dEps_odd"]))
ODD = np.array([LED["dEps_odd"][str(t)] * 100.0 for t in T])
DEC = np.array([LED["dEps_dec_odd"][str(t)] * 100.0 for t in T])
RATIO = abs(ODD[0]) / max(abs(DEC[0]), 1e-12) if DEC[0] else float("nan")

L = {
    "en": dict(
        title="the dynamical brake — the dissipation ledger of the twins  ·  B·BRIDGE №32",
        ylab="Δε (%, odd part)",
        xlab="t (steps of the 120-step window)",
        rot="rotated twin  $\\Delta\\varepsilon_{odd}$",
        dec="decoherent control",
        mir="mirror ghost  $-\\Delta\\varepsilon_{odd}$",
        note="%.2f %% at t = 0   ·   %.0f× above the decoherent floor"
             % (ODD[0], RATIO)),
    "ru": dict(
        title="динамическое торможение — бюджет диссипации близнецов  ·  B·BRIDGE №32",
        ylab="Δε (%, нечётная часть)",
        xlab="t (шаги 120-шагового окна)",
        rot="повёрнутый близнец  $\\Delta\\varepsilon_{odd}$",
        dec="декогерентный контроль",
        mir="зеркальный призрак  $-\\Delta\\varepsilon_{odd}$",
        note="%.2f %% при t = 0   ·   в %.0f раз выше декогерентного пола"
             % (ODD[0], RATIO)),
}


def scene(ax, upto, lang):
    d = L[lang]
    ax.clear()
    ax.set_facecolor(NIGHT)
    ax.set_title(d["title"], color=GRAY, fontsize=9.0, pad=10)
    ax.set_xlabel(d["xlab"], color=GRAY, fontsize=8)
    ax.set_ylabel(d["ylab"], color=GRAY, fontsize=8)
    ax.tick_params(colors=GRAY, labelsize=7)
    for s in ax.spines.values():
        s.set_color(EDGE)
    ax.grid(color=EDGE, lw=0.4, alpha=0.5)

    ax.axhline(0.0, color=GRAY, lw=0.8, alpha=0.7)
    m = upto + 1
    ax.plot(T[:m], ODD[:m], color=TEAL, lw=2.4, label=d["rot"])
    ax.plot(T[:m], DEC[:m], color=GRAY, lw=1.6, ls="--", label=d["dec"])
    ax.plot(T[:m], -ODD[:m], color=VIO, lw=1.2, ls=":", alpha=0.8,
            label=d["mir"])
    ax.plot(T[upto], ODD[upto], "o", color=AMBER, ms=5, zorder=5)

    if upto == len(T) - 1:
        ax.annotate(d["note"], xy=(T[0], ODD[0]),
                    xytext=(T[len(T) // 3], ODD[0] * 0.45),
                    color=AMBER, fontsize=8.4,
                    arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.0))
    ax.set_xlim(T[0], T[-1])
    ax.set_ylim(min(ODD.min(), DEC.min()) * 1.30,
                max(-ODD.min(), 0.05) * 1.25)
    leg = ax.legend(loc="upper right", fontsize=7.2, facecolor=NIGHT,
                    edgecolor=EDGE, labelcolor=GRAY)


def main():
    fig = plt.figure(figsize=(6.6, 4.6), facecolor=NIGHT)
    ax = fig.add_subplot(111)
    ax.set_facecolor(NIGHT)

    for lang in ("en", "ru"):
        frames = []
        n = len(T)
        for i in range(n + 10):            # sweep + hold on the final frame
            upto = min(i, n - 1)
            scene(ax, upto, lang)
            fig.canvas.draw()
            buf = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
            frames.append(Image.fromarray(buf))
        folder = PLATE if lang == "en" else RU_TWIN
        out_gif = os.path.join(folder, "graphics", "animations",
                               "brake-twins_%s.gif" % lang)
        out_png = os.path.join(folder, "graphics", "renders",
                               "render-brake-twins_%s.png" % lang)
        os.makedirs(os.path.dirname(out_gif), exist_ok=True)
        os.makedirs(os.path.dirname(out_png), exist_ok=True)
        frames[0].save(out_gif, save_all=True, append_images=frames[1:],
                       duration=90, loop=0)
        print("gif:", out_gif, "%.0f KB" % (os.path.getsize(out_gif) / 1e3))
        del frames
        gc.collect()

        scene(ax, n - 1, lang)
        fig.savefig(out_png, dpi=160, facecolor=NIGHT)
        print("png:", out_png, "%.0f KB" % (os.path.getsize(out_png) / 1e3))
        gc.collect()

    plt.close(fig)


if __name__ == "__main__":
    main()
