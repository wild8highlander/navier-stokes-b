# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — visual pack of plate Ⅰ (study No.28)
#  NEW editorial artifact of the atlas (not an upstream carry): draws the
#  study's pinned shield coefficients as an at-a-glance bar chart (the two
#  second-order shields H1, O1 per synthetic field, log scale, with the
#  5e-3 near-shield gate band) and the gate ledger of the protocol.
#  Only pinned protocol numbers are drawn. Writes EN and RU variants:
#    docs/EN/P28EN/graphics/pack-response-spectrum_{en,ru}.{png,svg}
#    docs/RU/P28/graphics/pack-response-spectrum_{en,ru}.{png,svg}
# =========================================================================
from __future__ import annotations

import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
PLATE = os.path.dirname(HERE)
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P28")

BB_DEEP = "#16324F"
BB_TEAL = "#0E6E6E"
BB_AMB = "#8A4B08"
BB_VIO = "#54318C"
BB_GRAY = "#555555"
BB_RED = "#9B2C2C"
GATE = 5e-3

PROTO = json.load(open(os.path.join(PLATE, "results",
                                    "response-spectrum.protocol.json")))
CASES = PROTO["cases"]
GR = PROTO["gate_results"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.0,
    "axes.edgecolor": BB_GRAY, "axes.labelcolor": BB_DEEP,
    "text.color": BB_DEEP, "xtick.color": BB_GRAY, "ytick.color": BB_GRAY,
    "axes.titlesize": 9.6, "axes.titleweight": "bold",
})

L = {
    "en": dict(
        title="the shields at a glance — the pinned second-order coefficients (№28)",
        ylab="coefficient at θ² (log scale)",
        hlab="helicity shield  H₁",
        olab="enstrophy  O₁ (the near-shield)",
        gate="the 5·10⁻³ near-shield gate",
        gtitle="the gate ledger — %d of %d pass" % (
            sum(1 for v in GR.values() if v), len(GR)),
    ),
    "ru": dict(
        title="щиты одним взглядом — закреплённые коэффициенты второго порядка (№28)",
        ylab="коэффициент при θ² (лог. шкала)",
        hlab="щит спиральности  H₁",
        olab="энстрофиность  O₁ (почти-щит)",
        gate="порог почти-щита 5·10⁻³",
        gtitle="реестр гейтов — пройдено %d из %d" % (
            sum(1 for v in GR.values() if v), len(GR)),
    ),
}


def chart_a(lang):
    d = L[lang]
    fig, ax = plt.subplots(figsize=(8.6, 4.6), constrained_layout=True)
    names = [c["name"].replace("_", " ") for c in CASES]
    x = np.arange(len(names))
    h1 = [max(c["H1_rel"], 1e-9) for c in CASES]
    o1 = [max(c["O1_rel"], 1e-9) for c in CASES]
    ax.bar(x - 0.19, h1, width=0.36, color=BB_TEAL, alpha=0.9,
           label=d["hlab"])
    ax.bar(x + 0.19, o1, width=0.36, color=BB_AMB, alpha=0.9,
           label=d["olab"])
    ax.set_yscale("log")
    ax.axhline(GATE, color=BB_RED, lw=1.2, ls=":")
    ax.text(len(names) - 0.5, GATE * 1.6, d["gate"], color=BB_RED,
            fontsize=7.6, ha="right")
    ax.set_xticks(x); ax.set_xticklabels(names, fontsize=8)
    ax.set_ylabel(d["ylab"], fontsize=8.4)
    ax.set_title(d["title"], color=BB_DEEP)
    ax.legend(fontsize=7.8, frameon=False)
    for xi, v in zip(x - 0.19, h1):
        ax.text(xi, v * 1.35, "%.0e" % v, ha="center", fontsize=6.4,
                color=BB_TEAL, rotation=0)
    for xi, v in zip(x + 0.19, o1):
        ax.text(xi, v * 1.35, "%.0e" % v, ha="center", fontsize=6.4,
                color=BB_AMB)
    return fig


def chart_b(lang):
    d = L[lang]
    keys = list(GR)
    fig, ax = plt.subplots(figsize=(8.6, 0.30 * len(keys) + 1.1),
                           constrained_layout=True)
    y = np.arange(len(keys))
    cols = [BB_TEAL if GR[k] else BB_RED for k in keys]
    ax.barh(y, [1] * len(keys), color=cols, height=0.62, alpha=0.9)
    ax.set_yticks(y); ax.set_yticklabels(keys, fontsize=7.4)
    ax.invert_yaxis()
    ax.set_xticks([])
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_title(d["gtitle"], color=BB_DEEP, loc="left")
    return fig


def main():
    outs = []
    for lang in ("en", "ru"):
        folder = PLATE if lang == "en" else RU_TWIN
        out = os.path.join(folder, "graphics",
                           "pack-response-spectrum_%s" % lang)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        for tag, fig in (("A", chart_a(lang)), ("B", chart_b(lang))):
            fig.savefig(out + tag + ".png", dpi=190)
            fig.savefig(out + tag + ".svg")
            plt.close(fig)
        outs.append(out)
    for o in outs:
        print("pack written ->", o + "_{A,B}.{png,svg}")


if __name__ == "__main__":
    main()
