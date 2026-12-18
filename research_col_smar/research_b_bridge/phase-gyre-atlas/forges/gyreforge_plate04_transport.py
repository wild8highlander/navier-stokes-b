# =========================================================================
#  PHASE-GYRE ATLAS · forge edition of B·BRIDGE study No.31 (upstream P31)
#  Editorial restructuring only: this figure generator reads the plate's
#  pinned protocol and writes the plate's figures (EN + RU variants).
#  Drawing code, palette and labels are the upstream forge, unchanged.
# =========================================================================
"""make_fig31.py - the figures of Research No. 31, the transport audit of
the phase rotation on the real cascade. Reads
plates/plate-04-transport-audit/protocol/transport-audit.protocol.json and writes
plates/plate-04-transport-audit/figures/fig-plate04-transport-audittransport_audit.{png,svg} (EN) and the Russian-labelled
assets/ru/....png/.svg. Deterministic: no new measured numbers are
computed; only the pinned protocol is drawn."""
from __future__ import annotations

import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
# -- Phase-Gyre Atlas path bridge ----------------------------------------
# Reads the plate's pinned protocol, writes the plate's figures:
#   EN -> plates/plate-04-transport-audit/figures/    RU -> plates/plate-04-transport-audit/figures/ru/
_ATLAS_DIR = os.path.dirname(HERE)
PLATE_DIR = os.path.join(_ATLAS_DIR, "plates", "plate-04-transport-audit")
ROOT = _ATLAS_DIR  # legacy name kept so any stray reference stays harmless

BB_DEEP = "#16324F"
BB_TEAL = "#0E6E6E"
BB_AMB = "#8A4B08"
BB_VIO = "#54318C"
BB_GRAY = "#555555"
BB_RED = "#9B2C2C"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.0,
    "axes.edgecolor": BB_GRAY,
    "axes.labelcolor": BB_DEEP,
    "text.color": BB_DEEP,
    "xtick.color": BB_GRAY, "ytick.color": BB_GRAY,
    "axes.titlesize": 9.6, "axes.titleweight": "bold",
})

PROTO = json.load(open(os.path.join(PLATE_DIR, "protocol", "transport-audit.protocol.json")))
THETA_B = PROTO["device"]["theta_b"]
SNAPS = PROTO["snapshots"]
ENS = PROTO["ensemble"]
TB = "%+.4f" % THETA_B


def build(lang):
    L = {
        "en": dict(
            title=("B·BRIDGE — Research No.31: the transport audit of the "
                   "b-rotation on the real cascade"),
            a="A · The transport profile: Π₀(kc) of the pinned Leray operator",
            b="B · The odd flux response at θ_b (projected probe, core band)",
            c="C · The compressive channel: ⟨(∇·v)²⟩ = θ²·C",
            d="D · The compressible exchange: ΣT(B_θu)/ε₀",
            x="kc (shell cutoff)", y="Π₀(kc)",
            yb="odd response ΔΠ/Π₀ at θ_b",
            mean="core mean −1.52 %", band="spread [−1.66, −1.39] %",
            yc="⟨(∇·v)²⟩", th="θ (rad)",
            law="θ² law", src="×1.12 of the twist-defect source",
            yd="ΣT(B_θu)/ε₀", exch="mean +0.469 ε₀ (24/24)",
            lin="∝ θ (linear to ~1%)",
            core="core band",
            note=("protocol p31a: the pinned P4 DNS (48³, seed 424242), 24 "
                  "snapshots, 10/10 gates pass. The exact shields hold; the "
                  "compressive channel is a θ² law at 1.12× the twist-defect "
                  "source; the solenoidal flux response is odd, linear and "
                  "brake-signed AT PROBE LEVEL (−1.52 % at θ_b, 24/24); the "
                  "compressible exchange is +0.47 ε₀ (odd). No dynamical "
                  "braking is demonstrated: the rotated field is not "
                  "evolved."),
        ),
        "ru": dict(
            title=("B·BRIDGE — Исследование №31: транспортный аудит "
                   "b-поворота на реальном каскаде"),
            a="A · Транспортный профиль: Π₀(kc) закреплённого оператора Лерея",
            b="B · Нечётный поток-отклик при θ_b (спроецированный зонд, ядро)",
            c="C · Компрессивный канал: ⟨(∇·v)²⟩ = θ²·C",
            d="D · Компрессивный обмен: ΣT(B_θu)/ε₀",
            x="kc (оболочка-срез)", y="Π₀(kc)",
            yb="нечётный отклик ΔΠ/Π₀ при θ_b",
            mean="ядро-среднее −1,52 %", band="разброс [−1,66, −1,39] %",
            yc="⟨(∇·v)²⟩", th="θ (рад)",
            law="закон θ²", src="×1,12 от источника кручения-дефекта",
            yd="ΣT(B_θu)/ε₀", exch="среднее +0,469 ε₀ (24/24)",
            lin="∝ θ (линейно с ~1%)",
            core="ядро",
            note=("протокол p31a: закреплённый P4 DNS (48³, сид 424242), "
                  "24 снимка, 10/10 ворот пройдено. Точные щиты держатся; "
                  "компрессивный канал — закон θ² при 1,12 от источника "
                  "кручения-дефекта; соленоидальный поток-отклик нечётный, "
                  "линейный и «тормозной» НА УРОВНЕ ЗОНДА (−1,52 % при θ_b, "
                  "24/24); компрессивный обмен +0,47 ε₀ (нечётный). "
                  "Динамическое торможение НЕ демонстрируется: повёрнутое "
                  "поле не эволюционирует."),
        ),
    }[lang]

    fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.4),
                             constrained_layout=True)
    axA, axB, axC, axD = axes.flat

    # --- A: the base flux profiles ------------------------------------
    for r in SNAPS:
        kc = np.arange(1, len(r["Pi0"]) + 1)
        axA.plot(kc, r["Pi0"], color=BB_GRAY, lw=0.6, alpha=0.35)
    r0 = SNAPS[0]
    kc = np.arange(1, len(r0["Pi0"]) + 1)
    axA.plot(kc, r0["Pi0"], color=BB_DEEP, lw=1.8,
             label="snapshot 0")
    core = r0["core"]
    axA.axvspan(core[0] - 0.5, core[-1] + 0.5, color=BB_TEAL, alpha=0.12)
    axA.axhline(r0["eps0"], color=BB_AMB, lw=1.0, ls="--",
                label="ε₀ (ν⟨ω²⟩)")
    axA.annotate(L["core"], xy=(core[-1], r0["Pi0_max"]),
                 color=BB_TEAL, fontsize=8, ha="right")
    axA.set_xlabel(L["x"]); axA.set_ylabel(L["y"])
    axA.set_title(L["a"])
    axA.legend(frameon=False, fontsize=8)
    axA.set_xlim(0, 25)

    # --- B: the odd flux response at theta_b ---------------------------
    vals = [r["tb"]["dPi_core_odd_rel"] * 100 for r in SNAPS]
    axB.plot(range(1, 25), vals, "o", color=BB_VIO, ms=5)
    axB.axhline(ENS["dPi_odd_mean"] * 100, color=BB_DEEP, lw=1.4,
                label=L["mean"])
    axB.axhspan(ENS["dPi_odd_min"] * 100, ENS["dPi_odd_max"] * 100,
                color=BB_VIO, alpha=0.12, label=L["band"])
    axB.axhline(0, color=BB_GRAY, lw=0.8)
    axB.set_xlabel("snapshot"); axB.set_ylabel(L["yb"] + " (%)")
    axB.set_title(L["b"])
    axB.legend(frameon=False, fontsize=8)
    axB.set_ylim(-2.2, 0.4)

    # --- C: the compressive channel ------------------------------------
    ths = [0.01, 0.02, 0.04, THETA_B, 0.08]
    colors = [BB_DEEP, BB_TEAL, BB_AMB, BB_VIO]
    for si, col in zip((0, 8, 16, 23), colors):
        r = SNAPS[si]
        cs = [r["sweep"]["%+.4f" % t]["C_comp"] * t**2 for t in ths]
        axC.plot(np.array(ths) * 1000, cs, "o-", color=col, ms=4,
                 lw=1.2, label="snapshot %d" % si)
    axC.set_xlabel(L["th"] + " (×10⁻³)"); axC.set_ylabel(L["yc"])
    axC.set_title(L["c"])
    axC.text(0.04, 0.06, L["law"] + "\n" + L["src"],
             transform=axC.transAxes, fontsize=8, color=BB_GRAY)
    axC.legend(frameon=False, fontsize=7.5, loc="upper left")

    # --- D: the exchange -----------------------------------------------
    ex = [r["tb"]["exch_odd"] / r["eps0"] for r in SNAPS]
    axD.plot(range(1, 25), ex, "o", color=BB_RED, ms=5)
    axD.axhline(ENS["exch_ratio_mean"], color=BB_DEEP, lw=1.4,
                label=L["exch"])
    # the linearity inset from snapshot 0
    r0s = SNAPS[0]["sweep"]
    lins = [r0s["%+.4f" % t]["exch_odd"] / r0["eps0"] for t in ths]
    axD.plot(np.array(ths) / THETA_B, np.array(lins) / ENS["exch_ratio_mean"],
             "s--", color=BB_AMB, ms=4, lw=1.0, label=L["lin"])
    axD.set_xlabel("snapshot   (squares: θ/θ_b)")
    axD.set_ylabel(L["yd"])
    axD.set_title(L["d"])
    axD.legend(frameon=False, fontsize=8)
    axD.set_ylim(0.0, 0.75)

    fig.suptitle(L["title"], fontsize=11, fontweight="bold")
    fig.text(0.5, 0.008, L["note"], ha="center", fontsize=7.4,
             color=BB_GRAY, wrap=True)

    out_dir = os.path.join(PLATE_DIR, "figures", "ru") if lang == "ru" else os.path.join(PLATE_DIR, "figures")
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, "fig-plate04-transport-audit")
    fig.savefig(base + ".png", dpi=190)
    fig.savefig(base + ".svg")
    plt.close(fig)
    print("wrote %s.{png,svg}" % base)


def main():
    build("en")
    build("ru")


if __name__ == "__main__":
    main()
