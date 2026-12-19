# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — visual pack of plate Ⅳ (study No.31)
#  NEW editorial artifact of the atlas (not an upstream carry): the
#  brake-sign — the odd core-flux response at theta_b across all 24 audited
#  snapshots of the pinned protocol p31a (bars, all negative) and the gate
#  ledger. Only pinned protocol numbers are drawn. Writes EN and RU
#  variants into the EN folder and the RU twin.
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
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P31")

BB_DEEP, BB_TEAL, BB_AMB, BB_VIO = "#16324F", "#0E6E6E", "#8A4B08", "#54318C"
BB_GRAY, BB_RED = "#555555", "#9B2C2C"

PROTO = json.load(open(os.path.join(PLATE, "results",
                                    "transport-audit.protocol.json")))
SNAPS = PROTO["snapshots"]
GR = PROTO["gate_results"]
R = np.array([s["tb"]["dPi_core_odd_rel"] for s in SNAPS]) * 100.0
EX = np.array([s["tb"]["exch_odd"] for s in SNAPS])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.0,
    "axes.edgecolor": BB_GRAY, "axes.labelcolor": BB_DEEP,
    "text.color": BB_DEEP, "xtick.color": BB_GRAY, "ytick.color": BB_GRAY,
    "axes.titlesize": 9.6, "axes.titleweight": "bold",
})

L = {
    "en": dict(
        title="the brake-sign — the odd core-flux response ΔΠ_core at θ_b "
              "(№31, 24 snapshots)",
        xlab="snapshot of the pinned P4 window",
        ylab="ΔΠ_core (%, odd part)",
        mean="mean %.2f%% — 24/24 negative" % R.mean(),
        exch="compressive↔solenoidal exchange ≈ %.0f%% of ε" % (
            EX.mean() / PROTO["snapshots"][0]["eps0"] * 100.0),
        gtitle="the gate ledger — %d of %d pass" % (
            sum(1 for v in GR.values() if v), len(GR)),
    ),
    "ru": dict(
        title="знак торможения — нечётный отклик яд­рового потока ΔΠ_core "
              "при θ_b (№31, 24 снапшота)",
        xlab="снапшот закреплённого окна P4",
        ylab="ΔΠ_core (%, нечётная часть)",
        mean="среднее %.2f%% — 24/24 отрицательны" % R.mean(),
        exch="обмен сжимаемое↔соленоидальное ≈ %.0f%% от ε" % (
            EX.mean() / PROTO["snapshots"][0]["eps0"] * 100.0),
        gtitle="реестр гейтов — пройдено %d из %d" % (
            sum(1 for v in GR.values() if v), len(GR)),
    ),
}


def chart_a(lang):
    d = L[lang]
    fig, ax = plt.subplots(figsize=(8.6, 4.6), constrained_layout=True)
    x = np.arange(len(R))
    ax.bar(x, R, color=BB_AMB, width=0.72, alpha=0.92)
    ax.axhline(R.mean(), color=BB_RED, lw=1.2, ls=":")
    ax.axhline(0.0, color=BB_GRAY, lw=0.8)
    ax.text(len(R) - 0.6, R.mean() * 1.15, d["mean"], color=BB_RED,
            fontsize=7.6, ha="right")
    ax.text(0.4, R.min() * 0.35, d["exch"], color=BB_DEEP, fontsize=7.2)
    ax.set_xlabel(d["xlab"], fontsize=8.4)
    ax.set_ylabel(d["ylab"], fontsize=8.4)
    ax.set_xlim(-0.7, len(R) - 0.3)
    ax.set_ylim(R.min() * 1.3, 0.15)
    ax.set_title(d["title"], color=BB_DEEP)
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
                           "pack-transport-audit_%s" % lang)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        for tag, fig in (("A", chart_a(lang)), ("B", chart_b(lang))):
            fig.savefig(out + tag + ".png", dpi=190)
            fig.savefig(out + tag + ".svg")
            plt.close(fig)
        print("pack written ->", out + "_{A,B}.{png,svg}")


if __name__ == "__main__":
    main()
