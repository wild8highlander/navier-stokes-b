# =========================================================================
#  PHASE-GYRE ATLAS · forge edition of B·BRIDGE study No.30 (upstream P30)
#  Editorial restructuring only: this figure generator reads the plate's
#  pinned protocol and writes the plate's figures (EN + RU variants).
#  Drawing code, palette and labels are the upstream forge, unchanged.
# =========================================================================
"""make_fig30.py - the figures of Research No. 30, the response spectrum of
the phase rotation on the real cascade. Reads plates/plate-03-real-cascade/protocol/real-cascade.protocol.json
and writes plates/plate-03-real-cascade/figures/fig-plate03-real-cascadedns_response_spectrum.{png,svg} (EN) and the
Russian-labelled assets/ru/... .png/.svg. Deterministic: no new measured
numbers are computed; only the pinned protocol is drawn."""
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
#   EN -> plates/plate-03-real-cascade/figures/    RU -> plates/plate-03-real-cascade/figures/ru/
_ATLAS_DIR = os.path.dirname(HERE)
PLATE_DIR = os.path.join(_ATLAS_DIR, "plates", "plate-03-real-cascade")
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

PROTO = json.load(open(os.path.join(PLATE_DIR, "protocol", "real-cascade.protocol.json")))
THETA_B = PROTO["device"]["theta_b"]
SNAPS = PROTO["snapshots"]
ENS = PROTO["ensemble"]


def _norm(vals, ref):
    ref = abs(ref) if abs(ref) > 0 else 1.0
    return np.abs(np.asarray(vals, dtype=float)) / ref


def build(lang):
    L = {
        "en": dict(
            title="B·BRIDGE — Research No.30: the response spectrum on the real cascade",
            a="A · Odd/even spectrum (snapshot 0, normalised at θ_b)",
            b="B · The near-shield breaks: Ω₁/Ω₀ per snapshot",
            c="C · Second-order laws: relative error vs θ",
            d="D · The fixed-point decomposition and the cubic channel",
            x="θ (rad)", y="|response| / |value at θ_b|",
            h_odd="H odd ∝ θ³", h_even="H even ∝ θ²",
            o_odd="Ω odd ∝ θ¹", o_even="Ω even ∝ θ²",
            f_odd="F odd ∝ θ¹", f_even="F even ∝ θ²",
            gate="gate 5·10⁻³", gateb="No.28 Gaussian: 2.3·10⁻⁶",
            dns="real cascade (24 snapshots)",
            mu="μ = mean |n × u|/|u| = 0.778",
            par="parallel fraction ⟨|u∥|²⟩/⟨|u|²⟩ = 0.354",
            f1="F₁ per snapshot (mean −5.84·10⁻³)",
            note=("protocol p30z: the pinned P4 DNS (48³, seed 424242), 24 snapshots, "
                  "11/11 gates pass. The exact shields survive on the real cascade; "
                  "the enstrophy near-shield of No.28 breaks: Ω₁/Ω₀ = −0.29, "
                  "consistently negative on 24/24 snapshots, odd/even ≈ 4 at θ_b."),
        ),
        "ru": dict(
            title="B·BRIDGE — Исследование №30: спектр отклика на реальном каскаде",
            a="A · Нечётно-чётный спектр (снимок 0, нормировка на θ_b)",
            b="B · Почти-щит ломается: Ω₁/Ω₀ по снимкам",
            c="C · Законы второго порядка: относительная ошибка vs θ",
            d="D · Разложение неподвижной точки и кубический канал",
            x="θ (рад)", y="|отклик| / |значение при θ_b|",
            h_odd="H нечёт. ∝ θ³", h_even="H чётн. ∝ θ²",
            o_odd="Ω нечёт. ∝ θ¹", o_even="Ω чётн. ∝ θ²",
            f_odd="F нечёт. ∝ θ¹", f_even="F чётн. ∝ θ²",
            gate="порог 5·10⁻³", gateb="№28 гауссово: 2.3·10⁻⁶",
            dns="реальный каскад (24 снимка)",
            mu="μ = среднее |n × u|/|u| = 0.778",
            par="параллельная доля ⟨|u∥|²⟩/⟨|u|²⟩ = 0.354",
            f1="F₁ по снимкам (среднее −5.84·10⁻³)",
            note=("протокол p30z: закреплённый P4 DNS (48³, сид 424242), 24 снимка, "
                  "11/11 ворот пройдено. Точные щиты выживают на реальном каскаде; "
                  "почти-щит энстрофи из №28 ломается: Ω₁/Ω₀ = −0.29, стабильно "
                  "отрицательно на 24/24 снимках, нечёт/чёт ≈ 4 при θ_b."),
        ),
    }[lang]

    fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.4), constrained_layout=True)

    # --- A: the response spectrum of snapshot 0
    ax = axes[0, 0]
    r0 = SNAPS[0]["response"]
    th = np.array([q["theta"] for q in r0])
    at_b = next(q for q in r0 if abs(q["theta"] - THETA_B) < 1e-12)
    series = [
        ("H_odd", at_b["H_odd"], BB_VIO, "o", L["h_odd"]),
        ("H_even", at_b["H_even"], BB_VIO, "s", L["h_even"]),
        ("O_odd", at_b["O_odd"], BB_TEAL, "^", L["o_odd"]),
        ("O_even", at_b["O_even"], BB_TEAL, "v", L["o_even"]),
        ("F_odd", at_b["F_odd"], BB_AMB, "D", L["f_odd"]),
    ]
    for key, ref, col, mk, lab in series:
        ax.loglog(th, _norm([q[key] for q in r0], ref), mk + "-", color=col,
                  ms=4.0, lw=1.1, label=lab, alpha=0.9)
    y0 = _norm([r0[0]["F_odd"]], at_b["F_odd"])[0]
    for slope, ls in ((1.0, ":"), (2.0, "--"), (3.0, "-.")):
        ax.loglog(th, y0 * (th / th[0]) ** slope, color=BB_GRAY, lw=0.7,
                  ls=ls, alpha=0.55)
    ax.set_xlabel(L["x"]); ax.set_ylabel(L["y"])
    ax.set_title(L["a"], fontsize=9.0, pad=5)
    ax.legend(fontsize=7.2, frameon=False, loc="lower right", ncol=1)

    # --- B: the near-shield break per snapshot
    ax = axes[0, 1]
    ratios = np.array([r["O1_over_O0"] for r in SNAPS])
    x = np.arange(len(ratios))
    cols = [BB_TEAL if v < 0 else BB_RED for v in ratios]
    ax.bar(x, ratios, color=cols, width=0.62, alpha=0.88)
    ax.axhline(-0.01, color=BB_RED, lw=1.1, ls=":")
    ax.axhline(0.0, color=BB_GRAY, lw=0.8)
    ax.text(1.0, -0.055, L["gateb"], color=BB_RED, fontsize=7.4, ha="left")
    ax.axhline(2.3e-6, color=BB_AMB, lw=1.0, ls="--")
    ax.set_ylim(-0.34, 0.02)
    ax.set_xlabel(L["dns"])
    ax.set_ylabel("Ω₁/Ω₀")
    ax.set_title(L["b"], fontsize=9.0, pad=5)
    ax.text(0.5, -0.318, "24/24 negative", fontsize=7.6, color=BB_TEAL,
            ha="center")

    # --- C: the second-order laws
    ax = axes[1, 0]
    ths = sorted({q["theta"] for r in SNAPS for q in r["laws"]})
    for key, col, ls, lab in (("H_rel", BB_VIO, "-", "H"),
                              ("O_rel", BB_TEAL, "--", "Ω")):
        per_theta = [[q[key] for r in SNAPS for q in r["laws"]
                      if abs(q["theta"] - t) < 1e-12] for t in ths]
        worst = [max(v) for v in per_theta]
        ax.semilogy(ths, worst, "o" + ls, color=col, ms=4.0, lw=1.1,
                    label=lab)
    ax.axhline(5e-3, color=BB_RED, lw=1.1, ls=":")
    ax.text(0.013, 5e-3 * 1.3, L["gate"], color=BB_RED, fontsize=7.6)
    ax.axvline(THETA_B, color=BB_AMB, lw=1.1)
    ax.set_xlabel(L["x"]); ax.set_ylabel("worst relative error")
    ax.set_title(L["c"], fontsize=9.0, pad=5)
    ax.legend(fontsize=7.6, frameon=False, loc="upper left")

    # --- D: the fixed-point decomposition + the cubic channel
    ax = axes[1, 1]
    mu = ENS["mu_mean"]
    par = ENS["par_frac_mean"]
    f1s = np.array([r["F1"] for r in SNAPS])
    x = np.arange(len(f1s))
    ax.bar(x - 0.2, f1s, width=0.4, color=BB_AMB, alpha=0.85,
           label=L["f1"])
    ax.axhline(0.0, color=BB_GRAY, lw=0.8)
    ax.set_ylabel("F₁", color=BB_AMB)
    ax.tick_params(axis="y", colors=BB_AMB)
    ax.set_ylim(-8.5e-3, 5e-4)
    ax2 = ax.twinx()
    ax2.plot(x, [mu] * len(x), "-", color=BB_VIO, lw=1.4)
    ax2.plot(x, [par] * len(x), "--", color=BB_TEAL, lw=1.4)
    ax2.set_ylim(0.0, 1.0)
    ax2.set_ylabel("μ / parallel fraction", color=BB_DEEP, fontsize=8.5)
    ax2.text(1.0, mu + 0.05, L["mu"], fontsize=7.4, color=BB_VIO)
    ax2.text(1.0, par - 0.09, L["par"], fontsize=7.4, color=BB_TEAL)
    ax.set_xlabel(L["dns"])
    ax.set_title(L["d"], fontsize=9.0, pad=5)
    ax.legend(fontsize=7.4, frameon=False, loc="lower right")

    fig.get_layout_engine().set(rect=(0, 0.085, 1, 0.90))
    fig.suptitle(L["title"], fontsize=11.8, color=BB_DEEP, fontweight="bold")
    fig.text(0.5, 0.018, L["note"], ha="center", va="bottom",
             fontsize=7.2, color=BB_GRAY, wrap=True)

    out_dir = os.path.join(PLATE_DIR, "figures", "ru") if lang == "ru" else os.path.join(PLATE_DIR, "figures")
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, "fig-plate03-real-cascade")
    fig.savefig(base + ".png", dpi=190)
    fig.savefig(base + ".svg")
    plt.close(fig)
    print("wrote", base + ".{png,svg}")


def main() -> int:
    build("en")
    build("ru")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
