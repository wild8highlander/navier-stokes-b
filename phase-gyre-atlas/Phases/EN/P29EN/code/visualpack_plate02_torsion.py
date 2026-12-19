# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — visual pack of plate Ⅱ (study No.29)
#  NEW editorial artifact of the atlas (not an upstream carry): the study's
#  packet holonomy per curve of the pinned protocol p29y (bars, with the
#  curve classes) and the gate ledger. Only pinned protocol numbers are
#  drawn. Writes EN and RU variants into the EN folder and the RU twin.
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
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P29")

BB_DEEP, BB_TEAL, BB_AMB, BB_VIO = "#16324F", "#0E6E6E", "#8A4B08", "#54318C"
BB_GRAY, BB_RED = "#555555", "#9B2C2C"

PROTO = json.load(open(os.path.join(PLATE, "results",
                                    "frenet-torsion.protocol.json")))
CURVES = PROTO["curves"]
GR = PROTO["gate_results"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.0,
    "axes.edgecolor": BB_GRAY, "axes.labelcolor": BB_DEEP,
    "text.color": BB_DEEP, "xtick.color": BB_GRAY, "ytick.color": BB_GRAY,
    "axes.titlesize": 9.6, "axes.titleweight": "bold",
})

L = {
    "en": dict(
        title="the packet holonomy per curve — the pinned protocol (№29)",
        ylab="packet holonomy  H",
        gtitle="the gate ledger — %d of %d pass" % (
            sum(1 for v in GR.values() if v), len(GR)),
    ),
    "ru": dict(
        title="голономия пакета по кривым — закреплённый протокол (№29)",
        ylab="голономия пакета  H",
        gtitle="реестр гейтов — пройдено %d из %d" % (
            sum(1 for v in GR.values() if v), len(GR)),
    ),
}
CLS_COL = {"helix": BB_TEAL, "lemniscate": BB_VIO, "planar": BB_AMB}


def chart_a(lang):
    d = L[lang]
    fig, ax = plt.subplots(figsize=(8.6, 4.4), constrained_layout=True)
    names = [c["name"].replace("_", " ") for c in CURVES]
    vals = [c["packet"]["holonomy_H"] for c in CURVES]
    def _col(kind):
        k = kind.lower()
        if "helix" in k: return BB_TEAL
        if any(s in k for s in ("gerono", "bernoulli", "lemnisc")): return BB_VIO
        if any(s in k for s in ("planar", "circle")): return BB_AMB
        return BB_GRAY
    cols = [_col(c["kind"]) for c in CURVES]
    x = np.arange(len(names))
    ax.bar(x, vals, color=cols, width=0.62, alpha=0.9)
    ax.set_xticks(x); ax.set_xticklabels(names, fontsize=7.6)
    ax.set_ylabel(d["ylab"], fontsize=8.4)
    ax.set_title(d["title"], color=BB_DEEP)
    for xi, v in zip(x, vals):
        ax.text(xi, v + 0.06, "%.2f" % v, ha="center", fontsize=7.4,
                color=BB_DEEP)
    ax.set_ylim(0, max(vals) * 1.22)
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
    ax.invert_yaxis(); ax.set_xticks([])
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_title(d["gtitle"], color=BB_DEEP, loc="left")
    return fig


def main():
    for lang in ("en", "ru"):
        folder = PLATE if lang == "en" else RU_TWIN
        out = os.path.join(folder, "graphics",
                           "pack-frenet-torsion_%s" % lang)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        for tag, fig in (("A", chart_a(lang)), ("B", chart_b(lang))):
            fig.savefig(out + tag + ".png", dpi=190)
            fig.savefig(out + tag + ".svg")
            plt.close(fig)
        print("pack written ->", out + "_{A,B}.{png,svg}")


if __name__ == "__main__":
    main()
