# =========================================================================
#  PHASE-GYRE ATLAS · forge edition of B·BRIDGE study No.28 (upstream P28)
#  Editorial restructuring only: this figure generator reads the plate's
#  pinned protocol and writes the plate's figures (EN + RU variants).
#  Drawing code, palette and labels are the upstream forge, unchanged.
# =========================================================================
"""make_fig28.py - the figures of Research No. 28, the response spectrum of
the phase rotation. Reads plates/plate-01-response-spectrum/protocol/response-spectrum.protocol.json and writes
plates/plate-01-response-spectrum/figures/fig-plate01-response-spectrumresponse_spectrum.{png,svg} (EN) and the Russian-labelled
plates/plate-01-response-spectrum/figures/ru/fig-plate01-response-spectrumresponse_spectrum.{png,svg}. Deterministic: no new numbers
are computed, only the pinned protocol is drawn."""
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
#   EN -> plates/plate-01-response-spectrum/figures/    RU -> plates/plate-01-response-spectrum/figures/ru/
_ATLAS_DIR = os.path.dirname(HERE)
PLATE_DIR = os.path.join(_ATLAS_DIR, "plates", "plate-01-response-spectrum")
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

PROTO = json.load(open(os.path.join(PLATE_DIR, "protocol", "response-spectrum.protocol.json")))
THETA_B = PROTO["device"]["theta_b"]
FIELDS = {f["name"]: f for f in PROTO["cases"]}
GATE = 5e-3


def _norm(series, ref):
    ref = abs(ref) if abs(ref) > 0 else 1.0
    return np.abs(np.asarray(series, dtype=float)) / ref


def build(lang):
    L = {
        "en": dict(
            title="B·BRIDGE — Research No.28: the response spectrum of the phase rotation",
            a="A · The odd/even response spectrum (Gaussian field, normalised at θ_b)",
            b="B · Second-order laws: relative error vs θ",
            c="C · Beltrami fixed point vs misalignment",
            d="D · The cubic channel F: odd linear, even negligible",
            x="θ (rad)", y="|response| / |value at θ_b|",
            h_odd="H odd ∝ θ³", h_even="H even ∝ θ²",
            o_odd="Ω odd ∝ θ¹", o_even="Ω even ∝ θ²",
            f_odd="F odd ∝ θ¹", f_even="F even ∝ θ²",
            gate="gate 5·10⁻³",
            maxu1="max |n × u| at θ_b",
            mu="μ = mean misalignment",
            fixed="Beltrami fixed point (|n × u| ≈ 10⁻¹⁴)",
            note=("protocol p28x: 4 fields × 5 angles, 14/14 gates pass. "
                  "The exact shields (energy, first-order helicity) and the "
                  "cubic channel are field-independent; the enstrophy odd part "
                  "is linear when Ω₁ ≠ 0 and cubic when Ω₁ = 0."),
            sup="even/odd at θ_b = 8.4·10⁻⁷",
            random="random", helical="helical",
            abc="ABC\n(Beltrami)", gauss="Gaussian", tg="Taylor-\nGreen", hel="helical",
        ),
        "ru": dict(
            title="B·BRIDGE — Исследование №28: спектр отклика фазового поворота",
            a="A · Нечётно-чётный спектр отклика (гауссово поле, нормировка на θ_b)",
            b="B · Законы второго порядка: относительная ошибка vs θ",
            c="C · Неподвижная точка Бельтрами vs рассогласование",
            d="D · Кубический канал F: нечётный и линейный",
            x="θ (рад)", y="|отклик| / |значение при θ_b|",
            h_odd="H нечёт. ∝ θ³", h_even="H чётн. ∝ θ²",
            o_odd="Ω нечёт. ∝ θ¹", o_even="Ω чётн. ∝ θ²",
            f_odd="F нечёт. ∝ θ¹", f_even="F чётн. ∝ θ²",
            gate="порог 5·10⁻³",
            maxu1="max |n × u| при θ_b",
            mu="μ = среднее рассогласование",
            fixed="неподвижная точка Бельтрами (|n × u| ≈ 10⁻¹⁴)",
            note=("протокол p28x: 4 поля × 5 углов, 14/14 ворот пройдено. "
                  "Точные щиты (энергия, спиральность на первом порядке) и "
                  "кубический канал не зависят от поля; нечётная часть "
                  "энстрофи линейна при Ω₁ ≠ 0 и кубична при Ω₁ = 0."),
            sup="чётн./нечётн. при θ_b = 8.4·10⁻⁷",
            random="гауссово", helical="спиральное",
            abc="ABC\n(Бельтрами)", gauss="гауссово", tg="Тейлор-\nГрин", hel="спиральное",
        ),
    }[lang]

    fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.4), constrained_layout=True)

    # --- A: the response spectrum of the Gaussian field
    ax = axes[0, 0]
    r = FIELDS["Gaussian_random"]["response"]
    th = np.array([q["theta"] for q in r])
    at_b = next(q for q in r if abs(q["theta"] - THETA_B) < 1e-12)
    series = [
        ("H_odd", at_b["H_odd"], BB_VIO, "o", L["h_odd"]),
        ("H_even", at_b["H_even"], BB_VIO, "s", L["h_even"]),
        ("O_odd", at_b["O_odd"], BB_TEAL, "^", L["o_odd"]),
        ("O_even", at_b["O_even"], BB_TEAL, "v", L["o_even"]),
        ("F_odd", at_b["F_odd"], BB_AMB, "D", L["f_odd"]),
    ]
    for key, ref, col, mk, lab in series:
        ax.loglog(th, _norm([q[key] for q in r], ref), mk + "-", color=col,
                  ms=4.0, lw=1.1, label=lab, alpha=0.9)
    # reference slopes, anchored at the first point of the F curve
    x0 = th[0]
    y0 = _norm([r[0]["F_odd"]], at_b["F_odd"])[0]
    for slope, ls in ((1.0, ":"), (2.0, "--"), (3.0, "-.")):
        ax.loglog(th, y0 * (th / x0) ** slope, color=BB_GRAY, lw=0.7,
                  ls=ls, alpha=0.55)
    ax.set_xlabel(L["x"]); ax.set_ylabel(L["y"])
    ax.set_title(L["a"], fontsize=9.0, pad=5)
    ax.legend(fontsize=7.2, frameon=False, loc="lower right", ncol=1)

    # --- B: the second-order laws
    ax = axes[0, 1]
    for name, col, ls in (("Gaussian_random", BB_DEEP, "-"),
                          ("helical", BB_TEAL, "--")):
        f = FIELDS[name]
        ax.semilogy([q["theta"] for q in f["laws"]],
                    [q["H_rel"] for q in f["laws"]], "o" + ls, color=col,
                    ms=3.5, lw=1.1, label="H · " + (L["random"] if name.startswith("Gauss") else L["helical"]))
        ax.semilogy([q["theta"] for q in f["laws"]],
                    [q["O_rel"] for q in f["laws"]], "s" + ls, color=col,
                    ms=3.0, lw=1.0, alpha=0.65, mfc="none",
                    label="Ω · " + (L["random"] if name.startswith("Gauss") else L["helical"]))
    ax.axhline(GATE, color=BB_RED, lw=1.1, ls=":")
    ax.text(0.066, 1.1e-3, L["gate"], color=BB_RED, fontsize=7.6,
            va="top", ha="center")
    ax.set_xlabel(L["x"]); ax.set_ylabel("|Δ_sym| / prediction")
    ax.set_title(L["b"], fontsize=9.0, pad=8)
    ax.legend(fontsize=7.0, frameon=False, loc="upper left", ncol=2)

    # --- C: the fixed point and the misalignment
    ax = axes[1, 0]
    names = ["ABC_Beltrami", "Gaussian_random", "Taylor-Green", "helical"]
    vals = [FIELDS[n]["max_u1"] for n in names]
    mus = [FIELDS[n]["misalignment_mean"] for n in names]
    cols = [BB_RED, BB_VIO, BB_TEAL, BB_AMB]
    x = np.arange(len(names))
    ax.bar(x, vals, color=cols, width=0.62, alpha=0.85)
    ax.set_yscale("log")
    ax.set_ylim(1e-15, 2.2)
    ax.axhline(1e-12, color=BB_GRAY, lw=1.0, ls="--")
    ax.text(0.02, 1.4e-12, "fixed point", fontsize=7.0, color=BB_GRAY,
            ha="left")
    for xi, v, m in zip(x, vals, mus):
        ax.text(xi, v * 0.55, "%.1e\nμ=%.2f" % (v, m), ha="center",
                va="center", fontsize=6.8, color="white")
    ax.set_xticks(x)
    ax.set_xticklabels([L["abc"], L["gauss"], L["tg"], L["hel"]], fontsize=7.8)
    ax.set_ylabel(L["maxu1"])
    ax.set_title(L["c"], fontsize=9.0, pad=9)

    # --- D: the cubic channel
    ax = axes[1, 1]
    r = FIELDS["Gaussian_random"]["response"]
    th = np.array([q["theta"] for q in r])
    at_b = next(q for q in r if abs(q["theta"] - THETA_B) < 1e-12)
    ax.loglog(th, _norm([q["F_odd"] for q in r], at_b["F_odd"]), "D-",
              color=BB_AMB, ms=4.0, lw=1.1, label=L["f_odd"])
    ax.loglog(th, _norm([q["F_even"] for q in r], at_b["F_odd"]), "s--",
              color=BB_GRAY, ms=3.5, lw=1.0, label=L["f_even"])
    y0 = _norm([r[0]["F_odd"]], at_b["F_odd"])[0]
    for slope, ls in ((1.0, ":"), (2.0, "--")):
        ax.loglog(th, y0 * (th / th[0]) ** slope, color=BB_GRAY, lw=0.7,
                  ls=ls, alpha=0.5)
    ax.text(0.011, 2e-6, L["sup"], fontsize=7.4, color=BB_GRAY)
    ax.set_xlabel(L["x"]); ax.set_ylabel("|ΔF| / |F_odd(θ_b)|")
    ax.set_title(L["d"], fontsize=9.0, pad=5)
    ax.legend(fontsize=7.2, frameon=False, loc="center left",
              bbox_to_anchor=(0.02, 0.52))

    fig.get_layout_engine().set(rect=(0, 0.085, 1, 0.90))
    fig.suptitle(L["title"], fontsize=11.8, color=BB_DEEP, fontweight="bold")
    fig.text(0.5, 0.018, L["note"], ha="center", va="bottom",
             fontsize=7.2, color=BB_GRAY, wrap=True)

    out_dir = os.path.join(PLATE_DIR, "figures", "ru") if lang == "ru" else os.path.join(PLATE_DIR, "figures")
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, "fig-plate01-response-spectrum")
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
