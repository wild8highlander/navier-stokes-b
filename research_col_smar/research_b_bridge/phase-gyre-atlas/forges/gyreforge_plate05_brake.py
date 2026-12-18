# =========================================================================
#  PHASE-GYRE ATLAS · forge edition of B·BRIDGE study No.32 (upstream P32)
#  Editorial restructuring only: this figure generator reads the plate's
#  pinned protocol and writes the plate's figures (EN + RU variants).
#  Drawing code, palette and labels are the upstream forge, unchanged.
# =========================================================================
"""make_fig32.py - the figures of Research No. 32, the dynamical brake
test (the executed R13b). Reads plates/plate-05-dynamical-brake/protocol/dynamical-brake.protocol.json and writes
plates/plate-05-dynamical-brake/figures/fig-plate05-dynamical-brakedynamic_brake.{png,svg} (EN) and the Russian-labelled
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
#   EN -> plates/plate-05-dynamical-brake/figures/    RU -> plates/plate-05-dynamical-brake/figures/ru/
_ATLAS_DIR = os.path.dirname(HERE)
PLATE_DIR = os.path.join(_ATLAS_DIR, "plates", "plate-05-dynamical-brake")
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

PROTO = json.load(open(os.path.join(PLATE_DIR, "protocol", "dynamical-brake.protocol.json")))
ENS = PROTO["ensemble"]
LED = PROTO["ledgers"]
DEV = PROTO["device"]
THETA_B = DEV["theta_b"]


def build(lang):
    L = {
        "en": dict(
            title=("B·BRIDGE — Research No.32: the dynamical brake test "
                   "(the B_θb twin under the pinned engine)"),
            a="A · The solenoidal dissipation ledger Δε_odd(t) (24-snapshot mean)",
            b="B · The energy ledger ΔE_odd(t): from the shield level to the "
              "accumulated brake",
            c="C · The compressive exchange ΣT(t)/ε (the raw twins)",
            d="D · The per-snapshot brake ledger (early window)",
            t="t (steps of the twin window)",
            ya="odd dissipation response Δε_odd/ε (%)",
            yb="odd energy response ΔE_odd/E (%)",
            yc="ΣT/ε",
            yd="early-window Δε_odd/ε per snapshot (%)",
            pred="t=0: θ_b·O₁/Ω₀ prediction",
            dec="decoherent control (random axis)",
            ret="retention %.0f%% at t=120" % (100.0 * ENS["retention_eps_120"]),
            acc="24/24 positive at t=120",
            pump="raw+ (forward)",
            mirror="raw− (mirror)",
            floor="decoherent RAW control",
            band="gate band [0.6%, 3.0%]",
            sign="24/24 negative",
            note=("protocol p32b: the pinned P4 DNS (48³, seed 424242) "
                  "extended to step 1960, the twin window T=120 steps, the "
                  "forcing shared bitwise (the identity twin is bitwise). "
                  "The dynamical brake is REAL: Δε_odd(0) = %+.2f%% (the "
                  "θ_b·O₁/Ω₀ prediction %+.2f%%), retaining %.0f%% at "
                  "t=120; ΔE_odd grows from the shield level to %+.2f%% — "
                  "the forward twin RETAINS energy; the contrast vs the "
                  "decoherent control is %.0f×; the compressive exchange "
                  "%+.2fε persists (%.0f%% at t=120) and the compression "
                  "decays only viscously (the exact linear law at %.0e). "
                  "12/12 gates."
                  % (100.0 * ENS["meas_eps0"], 100.0 * ENS["pred_eps0"],
                     100.0 * ENS["retention_eps_120"],
                     100.0 * LED["dE_odd"]["120"],
                     ENS["contrast"], ENS["exch0_raw_plus"],
                     100.0 * ENS["exch120_raw_plus"] / ENS["exch0_raw_plus"],
                     ENS["comp_law_dev_max"])),
        ),
        "ru": dict(
            title=("B·BRIDGE — Исследование №32: динамический тормозной "
                   "тест (близнец B_θb под закреплённым движком)"),
            a="A · Соленоидальный леджер диссипации Δε_odd(t) (среднее 24 снимков)",
            b="B · Энергетический леджер ΔE_odd(t): от уровня щита к "
              "накопленному торможению",
            c="C · Компрессивный обмен ΣT(t)/ε (raw-близнецы)",
            d="D · Поточечный леджер торможения (раннее окно)",
            t="t (шагов окна близнеца)",
            ya="нечётный отклик диссипации Δε_odd/ε (%)",
            yb="нечётный энергетический отклик ΔE_odd/E (%)",
            yc="ΣT/ε",
            yd="Δε_odd/ε по снимкам, раннее окно (%)",
            pred="t=0: предсказание θ_b·O₁/Ω₀",
            dec="декогерентный контроль (случайная ось)",
            ret="удержание %.0f%% к t=120" % (100.0 * ENS["retention_eps_120"]),
            acc="24/24 положительно при t=120",
            pump="raw+ (прямое вращение)",
            mirror="raw− (зеркальное)",
            floor="декогерентный RAW-контроль",
            band="полоса ворот [0,6%, 3,0%]",
            sign="24/24 отрицательно",
            note=("протокол p32b: закреплённый P4 DNS (48³, сид 424242), "
                  "продлён до шага 1960, окно близнеца T=120 шагов, "
                  "вынуждающая сила разделена побитово (близнец-тождество "
                  "побитово). ДИНАМИЧЕСКОЕ ТОРМОЖЕНИЕ РЕАЛЬНО: Δε_odd(0) = "
                  "%+.2f%% (предсказание θ_b·O₁/Ω₀ %+.2f%%), удержание "
                  "%.0f%% к t=120; ΔE_odd растёт от уровня щита до %+.2f%% — "
                  "прямое вращение УДЕРЖИВАЕТ энергию; контраст против "
                  "декогерентного контроля %.0f×; компримирующий обмен "
                  "%+.2fε персистирует (%.0f%% к t=120), а компрессия "
                  "распадается только вязко (точный линейный закон на "
                  "уровне %.0e). 12/12 ворот."
                  % (100.0 * ENS["meas_eps0"], 100.0 * ENS["pred_eps0"],
                     100.0 * ENS["retention_eps_120"],
                     100.0 * LED["dE_odd"]["120"],
                     ENS["contrast"], ENS["exch0_raw_plus"],
                     100.0 * ENS["exch120_raw_plus"] / ENS["exch0_raw_plus"],
                     ENS["comp_law_dev_max"])),
        ),
    }[lang]

    fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.4),
                             constrained_layout=True)
    axA, axB, axC, axD = axes.flat

    ts = np.array(sorted(int(k) for k in LED["dEps_odd"]))
    vA = np.array([LED["dEps_odd"][str(j)] * 100 for j in ts])
    dA = np.array([LED["dEps_dec_odd"][str(j)] * 100 for j in ts])
    vB = np.array([LED["dE_odd"][str(j)] * 100 for j in ts])
    dB = np.array([LED["dE_dec_odd"][str(j)] * 100 for j in ts])

    # --- A: the solenoidal dissipation ledger --------------------------
    axA.plot(ts, vA, "o-", color=BB_VIO, ms=4, lw=1.6, label="sol± twins")
    axA.plot(ts, dA, "s--", color=BB_GRAY, ms=3.5, lw=1.0,
             label=L["dec"])
    axA.axhline(100.0 * ENS["pred_eps0"], color=BB_AMB, lw=1.2, ls=":",
                label=L["pred"])
    axA.axhline(0, color=BB_GRAY, lw=0.7)
    axA.annotate(L["ret"], xy=(ts[-1] * 0.42, vA[-1] * 1.06),
                 color=BB_VIO, fontsize=8)
    axA.set_xlabel(L["t"]); axA.set_ylabel(L["ya"])
    axA.set_title(L["a"])
    axA.legend(frameon=False, fontsize=8, loc="lower right")
    axA.set_ylim(-2.4, 0.5)

    # --- B: the energy ledger ------------------------------------------
    axB.plot(ts, vB, "o-", color=BB_TEAL, ms=4, lw=1.6, label="sol± twins")
    axB.plot(ts, dB, "s--", color=BB_GRAY, ms=3.5, lw=1.0,
             label=L["dec"])
    axB.axhline(0, color=BB_GRAY, lw=0.7)
    axB.annotate(L["acc"], xy=(ts[-1] * 0.30, vB[-1] * 1.05),
                 color=BB_TEAL, fontsize=8)
    axB.set_xlabel(L["t"]); axB.set_ylabel(L["yb"])
    axB.set_title(L["b"])
    axB.legend(frameon=False, fontsize=8, loc="upper left")

    # --- C: the compressive exchange ------------------------------------
    te = np.array(sorted(int(k) for k in LED["exchange_raw_plus"]))
    ep = [LED["exchange_raw_plus"][str(j)] for j in te]
    em = [LED["exchange_raw_minus"][str(j)] for j in te]
    dp = [LED["exchange_draw_plus"][str(j)] for j in te]
    dm = [LED["exchange_draw_minus"][str(j)] for j in te]
    axC.plot(te, ep, "o-", color=BB_RED, ms=5, lw=1.6, label=L["pump"])
    axC.plot(te, em, "o-", color=BB_DEEP, ms=5, lw=1.6, label=L["mirror"])
    axC.plot(te, dp, "s--", color=BB_GRAY, ms=3.5, lw=1.0, label=L["floor"])
    axC.plot(te, dm, "s--", color=BB_GRAY, ms=3.5, lw=1.0)
    axC.axhline(0, color=BB_GRAY, lw=0.7)
    axC.set_xlabel(L["t"]); axC.set_ylabel(L["yc"])
    axC.set_title(L["c"])
    axC.legend(frameon=False, fontsize=8, loc="upper right")
    axC.set_ylim(-0.75, 0.75)

    # --- D: the per-snapshot ledger --------------------------------------
    singles = np.array(LED["eps_early_singles"]) * 100
    axD.plot(range(1, len(singles) + 1), singles, "o", color=BB_VIO, ms=5)
    axD.axhspan(0.6, 3.0, color=BB_VIO, alpha=0.10, label=L["band"])
    axD.axhline(-100.0 * ENS["dec_floor"], color=BB_GRAY, lw=1.2, ls="--",
                label=L["dec"])
    axD.axhline(0, color=BB_GRAY, lw=0.7)
    axD.annotate(L["sign"], xy=(12, np.max(singles) * 0.92),
                 color=BB_VIO, fontsize=8)
    axD.set_xlabel("snapshot"); axD.set_ylabel(L["yd"])
    axD.set_title(L["d"])
    axD.legend(frameon=False, fontsize=8, loc="lower right")

    fig.suptitle(L["title"], fontsize=11, fontweight="bold")
    fig.text(0.5, 0.008, L["note"], ha="center", fontsize=7.4,
             color=BB_GRAY, wrap=True)

    out_dir = os.path.join(PLATE_DIR, "figures", "ru") if lang == "ru" else os.path.join(PLATE_DIR, "figures")
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, "fig-plate05-dynamical-brake")
    fig.savefig(base + ".png", dpi=190)
    fig.savefig(base + ".svg")
    plt.close(fig)
    print("wrote %s.{png,svg}" % base)


def main():
    build("en")
    build("ru")


if __name__ == "__main__":
    main()
