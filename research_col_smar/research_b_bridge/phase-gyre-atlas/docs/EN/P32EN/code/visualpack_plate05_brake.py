# =========================================================================
#  PHASE-GYRE ATLAS · visual suite — visual pack of plate Ⅴ (study No.32)
#  NEW editorial artifact of the atlas (not an upstream carry): the brake
#  ledger of the pinned protocol p32b — the evolved twins' odd dissipation
#  response, the decoherent floor, the mirror ghost and the retained energy
#  (bars with the pinned values) and the gate ledger with the filed gate
#  DB10 shown amber. Only pinned protocol numbers are drawn. Writes EN and
#  RU variants into the EN folder and the RU twin.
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
RU_TWIN = os.path.join(PLATE, "..", "..", "RU", "P32")

BB_DEEP, BB_TEAL, BB_AMB, BB_VIO = "#16324F", "#0E6E6E", "#8A4B08", "#54318C"
BB_GRAY, BB_RED = "#555555", "#9B2C2C"

PROTO = json.load(open(os.path.join(PLATE, "results",
                                    "dynamical-brake.protocol.json")))
GR = PROTO["gate_results"]
LED = PROTO["ledgers"]
DEPS_ODD_0 = LED["dEps_odd"]["0"] * 100.0
DEPS_DEC_0 = LED["dEps_dec_odd"]["0"] * 100.0
E_T = sorted(int(k) for k in LED["dE_odd"])
DE_LAST = LED["dE_odd"][str(E_T[-1])] * 100.0
RATIO = abs(DEPS_ODD_0) / max(abs(DEPS_DEC_0), 1e-12)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.0,
    "axes.edgecolor": BB_GRAY, "axes.labelcolor": BB_DEEP,
    "text.color": BB_DEEP, "xtick.color": BB_GRAY, "ytick.color": BB_GRAY,
    "axes.titlesize": 9.6, "axes.titleweight": "bold",
})

L = {
    "en": dict(
        title="the brake ledger of the evolved twins — the pinned verdicts (№32)",
        labs=["Δε odd at t = 0", "decoherent floor", "mirror (−θ)",
              "energy retained at t = 120"],
        ratio="%.2f%% vs %.3f%% — %.0f× above the decoherent floor"
              % (DEPS_ODD_0, DEPS_DEC_0, RATIO),
        ret="%.2f%%" % DE_LAST,
        gtitle="the gate ledger — %d of %d pass, DB10 filed" % (
            sum(1 for v in GR.values() if v), len(GR)),
        filed="filed, not failed — the pre-registered projection check",
    ),
    "ru": dict(
        title="бюджет торможения эволюционировавших близнецов — "
              "закреплённые вердикты (№32)",
        labs=["Δε нечёт. при t = 0", "декогерентный пол", "зеркало (−θ)",
              "сохранённая энергия при t = 120"],
        ratio="%.2f%% против %.3f%% — в %.0f раз выше декогерентного пола"
              % (DEPS_ODD_0, DEPS_DEC_0, RATIO),
        ret="%.2f%%" % DE_LAST,
        gtitle="реестр гейтов — пройдено %d из %d, DB10 в архиве" % (
            sum(1 for v in GR.values() if v), len(GR)),
        filed="в архиве, не провален — заранее зарегистрированная проверка",
    ),
}


def chart_a(lang):
    d = L[lang]
    fig, ax = plt.subplots(figsize=(8.6, 4.6), constrained_layout=True)
    vals = [DEPS_ODD_0, DEPS_DEC_0, -DEPS_ODD_0, DE_LAST]
    cols = [BB_TEAL, BB_GRAY, BB_VIO, BB_AMB]
    x = np.arange(4)
    ax.bar(x, vals, color=cols, width=0.6, alpha=0.92)
    ax.axhline(0.0, color=BB_GRAY, lw=0.8)
    for xi, v in zip(x, vals):
        ax.text(xi, v + (0.055 if v >= 0 else -0.075), "%.2f%%" % v,
                ha="center", fontsize=8.0, color=BB_DEEP)
    ax.text(1.98, DEPS_ODD_0 * 0.52, d["ratio"], color=BB_RED, fontsize=7.6,
            ha="center")
    ax.set_xticks(x); ax.set_xticklabels(d["labs"], fontsize=7.8)
    ax.set_ylabel("Δ (%, relative to the identity twin)", fontsize=8.4)
    ax.set_ylim(min(vals) * 1.45, max(vals) * 1.9)
    ax.set_title(d["title"], color=BB_DEEP)
    return fig


def chart_b(lang):
    d = L[lang]
    keys = list(GR)
    fig, ax = plt.subplots(figsize=(8.6, 0.30 * len(keys) + 1.2),
                           constrained_layout=True)
    y = np.arange(len(keys))
    cols = [BB_TEAL if GR[k] else BB_AMB for k in keys]   # filed = amber
    ax.barh(y, [1] * len(keys), color=cols, height=0.62, alpha=0.9)
    ax.set_yticks(y); ax.set_yticklabels(keys, fontsize=7.4)
    ax.invert_yaxis(); ax.set_xticks([])
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_title(d["gtitle"], color=BB_DEEP, loc="left")
    ax.text(1.005, len(keys) - 0.4, d["filed"], color=BB_AMB, fontsize=7.0,
            va="center")
    return fig


def main():
    for lang in ("en", "ru"):
        folder = PLATE if lang == "en" else RU_TWIN
        out = os.path.join(folder, "graphics",
                           "pack-dynamical-brake_%s" % lang)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        for tag, fig in (("A", chart_a(lang)), ("B", chart_b(lang))):
            fig.savefig(out + tag + ".png", dpi=190)
            fig.savefig(out + tag + ".svg")
            plt.close(fig)
        print("pack written ->", out + "_{A,B}.{png,svg}")


if __name__ == "__main__":
    main()
