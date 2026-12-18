# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — visual pack of plate Ⅲ (study No.30)
#  NEW editorial artifact of the atlas (not an upstream carry): THE BREAK —
#  the enstrophy response O1/O0 of the real cascade across all 24 audited
#  snapshots of the pinned protocol p30z (scatter + mean band), and the
#  gate ledger. Only pinned protocol numbers are drawn. Writes EN and RU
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
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P30")

BB_DEEP, BB_TEAL, BB_AMB, BB_VIO = "#16324F", "#0E6E6E", "#8A4B08", "#54318C"
BB_GRAY, BB_RED = "#555555", "#9B2C2C"

PROTO = json.load(open(os.path.join(PLATE, "results",
                                    "real-cascade.protocol.json")))
SNAPS = PROTO["snapshots"]
GR = PROTO["gate_results"]
R = np.array([s["O1_over_O0"] for s in SNAPS])
MU = float(np.mean([s["mu"] for s in SNAPS]))
PAR = float(np.mean([s["par_frac"] for s in SNAPS])) * 100.0

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.0,
    "axes.edgecolor": BB_GRAY, "axes.labelcolor": BB_DEEP,
    "text.color": BB_DEEP, "xtick.color": BB_GRAY, "ytick.color": BB_GRAY,
    "axes.titlesize": 9.6, "axes.titleweight": "bold",
})

L = {
    "en": dict(
        title="THE BREAK — the enstrophy response Ω₁/Ω₀ of the real cascade "
              "(№30, 24 snapshots)",
        xlab="snapshot of the pinned P4 window",
        ylab="Ω₁/Ω₀  (odd first-order response)",
        band="mean %.3f ± %.3f, 24/24 negative" % (R.mean(), R.std()),
        zero="the synthetic near-shield would sit at ~2.3·10⁻⁶",
        fp="fixed point: %.1f%% of energy is vorticity-parallel (μ = %.3f)"
           % (PAR, MU),
        gtitle="the gate ledger — %d of %d pass" % (
            sum(1 for v in GR.values() if v), len(GR)),
    ),
    "ru": dict(
        title="СЛОМ — отклик энстрофиности Ω₁/Ω₀ реального каскада "
              "(№30, 24 снапшота)",
        xlab="снапшот закреплённого окна P4",
        ylab="Ω₁/Ω₀  (нечётный отклик первого порядка)",
        band="среднее %.3f ± %.3f, 24/24 отрицательны" % (R.mean(), R.std()),
        zero="синтетический почти-щит сидел бы на ~2.3·10⁻⁶",
        fp="фиксированная точка: %.1f%% энергии параллельна завихренности "
           "(μ = %.3f)" % (PAR, MU),
        gtitle="реестр гейтов — пройдено %d из %d" % (
            sum(1 for v in GR.values() if v), len(GR)),
    ),
}


def chart_a(lang):
    d = L[lang]
    fig, ax = plt.subplots(figsize=(8.6, 4.6), constrained_layout=True)
    x = np.arange(len(R))
    ax.axhline(0.0, color=BB_GRAY, lw=0.8)
    ax.fill_between([-0.5, len(R) - 0.5], R.mean() - R.std(),
                    R.mean() + R.std(), color=BB_RED, alpha=0.12)
    ax.plot(x, R, "o-", color=BB_RED, ms=4.6, lw=1.4, zorder=3)
    ax.axhline(R.mean(), color=BB_RED, lw=1.1, ls=":")
    ax.text(len(R) - 0.6, R.mean() * 1.10, d["band"], color=BB_RED,
            fontsize=7.6, ha="right")
    ax.text(0.4, 0.012, d["zero"], color=BB_GRAY, fontsize=7.2)
    ax.text(0.4, R.mean() * 0.78, d["fp"], color=BB_DEEP, fontsize=7.2)
    ax.set_xlabel(d["xlab"], fontsize=8.4)
    ax.set_ylabel(d["ylab"], fontsize=8.4)
    ax.set_xlim(-0.5, len(R) - 0.5)
    ax.set_ylim(R.mean() * 1.35, 0.03)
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
        out = os.path.join(folder, "graphics", "pack-real-cascade_%s" % lang)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        for tag, fig in (("A", chart_a(lang)), ("B", chart_b(lang))):
            fig.savefig(out + tag + ".png", dpi=190)
            fig.savefig(out + tag + ".svg")
            plt.close(fig)
        print("pack written ->", out + "_{A,B}.{png,svg}")


if __name__ == "__main__":
    main()
