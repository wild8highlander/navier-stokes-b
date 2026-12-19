"""Plate VII (P34) engine of the atlas visual suite.

visualpack : redraws fig34_creative_atlas{,_ru}.{png,svg} and the two
             pack-creative-atlas_{en,ru}{A,B}.{png,svg} charts — every
             number is read from the pinned protocol in ../results/ (no
             new measurements, no RNG).
animator   : redraws graphics/animations/{bandpass-les,tg-taming,
             holonomy-rescaling}_{en,ru}.gif and graphics/renders/*.png
             from the same pinned protocol.

Deterministic: fixed frame counts, no RNG. `CONFIG` below pins this copy
to its folder (labels + which parts it builds).
"""

from __future__ import annotations

import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter, ScalarFormatter
import imageio.v2 as imageio

CONFIG = {"labels": "en", "parts": "gifs,renders"}
LABELS = CONFIG["labels"]
PARTS = CONFIG["parts"].split(",")

HERE = os.path.dirname(os.path.abspath(__file__))
GRAPHICS = os.path.join(HERE, "..", "graphics")
PROTO_PATH = os.path.join(HERE, "..", "results", "creative-atlas-p34en.protocol.json")

BB_DEEP = "#16324F"
BB_TEAL = "#0E6E6E"
BB_AMB = "#8A4B08"
BB_VIO = "#54318C"
BB_GRAY = "#555555"
BB_RED = "#9B2C2C"
P6 = "#0B7285"
P7 = "#862E9C"
P6_LIGHT = "#66C4D4"
P7_LIGHT = "#C9A6DB"
GOLD = "#F7B733"
GREEN = "#2EA043"
SKY = "#38BDF8"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.0,
    "axes.edgecolor": BB_GRAY,
    "axes.labelcolor": BB_DEEP,
    "text.color": BB_DEEP,
    "xtick.color": BB_GRAY,
    "ytick.color": BB_GRAY,
    "axes.titlesize": 9.6,
    "axes.titleweight": "bold",
})

P = json.load(open(PROTO_PATH))

A_RUNS = P["exp_A_bandpass_les"]
KC = np.array([r["k_cut"] for r in A_RUNS])
DEPS_A = np.array([r["deps_odd_pct"] for r in A_RUNS])
CHRONIC = P["exp_A_chronic_les_120"]

B = P["exp_B_taylor_green"]
B_LOG = B["log"]
B_PEAKS = B["peaks"]
B_KICKS = B["adaptive_kicks"]

C = P["exp_C_reynolds_scaling"]
C_RUNS = C["runs"]
RELAM = np.array([r["Re_lambda"] for r in C_RUNS])
OM1O0 = np.array([abs(r["Omega1_over_Omega0"]) for r in C_RUNS])
QSHARE = np.array([r["q_share_germano"] for r in C_RUNS])
ALPHA_C = C["power_law_exponent_alpha"]

D = P["exp_D_alignment_pdfs"]

E = P["exp_E_holonomy_loop"]
E_THETA = np.array([r["theta"] for r in E["data"]])
E_ERR = np.array([r["holonomy_err"] for r in E["data"]])
E_ERR_PROJ = np.array([r["holonomy_err_proj"] for r in E["data"]])
E_SLOPE = E["power_law_slope"]

L = {
 "en": {
  "fig_title": "Plate VII · №34 — the creative atlas: band-pass LES brake, Taylor–Green taming, Reλ scaling, alignment & holonomy",
  "A": "A · band-pass LES brake: Δε_odd vs k_c",
  "B": "B · Taylor–Green taming: Ω(t), ν = 0.002",
  "C": "C · Reynolds scaling: Ω₁/Ω₀ vs Reλ",
  "D": "D · Ashurst alignment: |ω̂·ê₂| PDFs",
  "E": "E · non-Abelian holonomy loop error",
  "F": "F · chronic band-pass LES: 120 steps (k_c = 4)",
  "x_kc": "k_c (the band-pass cut)",
  "y_deps_a": "Δε_odd (%)",
  "x_t": "t (DNS steps)",
  "y_pct": "change vs control (%)",
  "y_omega": "Ω(t) (enstrophy)",
  "x_relam": "Reλ",
  "y_om1o0": "|Ω₁/Ω₀|",
  "y_qshare": "Q-share of the Germano shift",
  "x_align": "|ω̂·ê₂| (bin center)",
  "y_pdf": "density",
  "x_theta": "θ (rad)",
  "y_err": "‖B₋θB₊θu − u‖₂ / ‖u‖₂",
  "ctrl": "control",
  "kick_p": "kick +θ_b at t = 3",
  "kick_m": "kick −θ_b at t = 3",
  "adaptive": "adaptive brake (27 kicks)",
  "Bp": "B₊θb",
  "Bm": "B₋θb",
  "proj": "Leray-projected",
  "raw": "raw probe",
  "peak_note": "peaks: ctrl 3.076 · +θb 3.053 · −θb 3.079 · adaptive 2.959 (−3.78%)",
  "adaptive_note": "adaptive brake: 27 weak kicks, only while dΩ/dt > 0",
  "chronic_note": "k_c = 4, +θb/2 every 5 steps: energy 99.953%, enstrophy −1.29%",
  "power_note": "power law: |Ω₁/Ω₀| ∝ Reλ^(−0.085)",
  "qshare_note": "Q-share 99.95–99.97% at every resolution",
  "align_note": "ctrl 0.5858 · B₊θb 0.5667 (away from stretching)\nB₋θb 0.6004 (toward stretching)",
  "slope_note": "loop error ∝ θ^1.840 — non-commuting local curvature",
  "kc_first": "k_c = 1.5: Δε_odd = −1.68%",
  "kc_last": "k_c = 9.0: −0.002%",
  "packA_title": "Plate VII · creative-atlas — the plate at a glance",
  "packB_title": "Plate VII · the five-experiment ledger",
  "exp_col": "experiment",
  "find_col": "measured verdict",
  "band_label": "the band k > k_c — the only modes B_θ touches",
 },
 "ru": {
  "fig_title": "Пластина Ⅶ · №34 — креативный атлас: полосной LES-тормоз, укрощение Taylor–Green, скейлинг Reλ, выравнивание и голономия",
  "A": "A · полосной LES-тормоз: Δε_odd vs k_c",
  "B": "B · укрощение Taylor–Green: Ω(t), ν = 0,002",
  "C": "C · скейлинг по Рейнольдсу: Ω₁/Ω₀ vs Reλ",
  "D": "D · выравнивание Ашурста: PDF |ω̂·ê₂|",
  "E": "E · неабелева голономия: ошибка цикла",
  "F": "F · хронический полосной LES: 120 шагов (k_c = 4)",
  "x_kc": "k_c (граница полосы)",
  "y_deps_a": "Δε_odd (%)",
  "x_t": "t (шаги DNS)",
  "y_pct": "изменение против контроля (%)",
  "y_omega": "Ω(t) (энстрофия)",
  "x_relam": "Reλ",
  "y_om1o0": "|Ω₁/Ω₀|",
  "y_qshare": "доля Q в сдвиге Германо",
  "x_align": "|ω̂·ê₂| (центр бина)",
  "y_pdf": "плотность",
  "x_theta": "θ (рад)",
  "y_err": "‖B₋θB₊θu − u‖₂ / ‖u‖₂",
  "ctrl": "контроль",
  "kick_p": "кик +θ_b при t = 3",
  "kick_m": "кик −θ_b при t = 3",
  "adaptive": "адаптивный тормоз (27 киков)",
  "Bp": "B₊θb",
  "Bm": "B₋θb",
  "proj": "лереевская проекция",
  "raw": "сырой зонд",
  "peak_note": "пики: ctrl 3.076 · +θb 3.053 · −θb 3.079 · адаптивный 2.959 (−3,78%)",
  "adaptive_note": "адаптивный тормоз: 27 слабых киков, только при dΩ/dt > 0",
  "chronic_note": "k_c = 4, +θb/2 каждые 5 шагов: энергия 99,953%, энстрофия −1,29%",
  "power_note": "степенной закон: |Ω₁/Ω₀| ∝ Reλ^(−0,085)",
  "qshare_note": "доля Q 99,95–99,97% на всех разрешениях",
  "align_note": "ctrl 0.5858 · B₊θb 0.5667 (от растяжения)\nB₋θb 0.6004 (к растяжению)",
  "slope_note": "ошибка цикла ∝ θ^1,840 — некоммутирующая локальная кривизна",
  "kc_first": "k_c = 1.5: Δε_odd = −1,68%",
  "kc_last": "k_c = 9.0: −0,002%",
  "packA_title": "Пластина Ⅶ · creative-atlas — пластина одним взглядом",
  "packB_title": "Пластина Ⅶ · реестр пяти экспериментов",
  "exp_col": "эксперимент",
  "find_col": "измеренный вердикт",
  "band_label": "полоса k > k_c — единственные моды, которых касается B_θ",
 },
}


def summary_figure(lang):
    s = L[lang]
    fig, axs = plt.subplots(2, 3, figsize=(13.2, 7.2), dpi=200,
                            constrained_layout=True)
    fig.suptitle(s["fig_title"], fontsize=12.5, fontweight="bold", color=BB_DEEP)

    # A — band-pass LES
    ax = axs[0, 0]
    ax.plot(KC, DEPS_A, "o-", color=P7, lw=2, ms=6)
    ax.set_xscale("log")
    ax.set_xticks(KC)
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel(s["x_kc"])
    ax.set_ylabel(s["y_deps_a"])
    ax.set_title(s["A"], color=BB_DEEP)
    ax.axhline(0, color=BB_GRAY, lw=0.8)
    ax.annotate(s["kc_first"], (0.04, 0.90), xycoords="axes fraction",
                fontsize=7.8, color=BB_DEEP)
    ax.annotate(s["kc_last"], (0.96, 0.10), xycoords="axes fraction",
                fontsize=7.8, color=BB_GRAY, ha="right")
    ax.grid(alpha=0.3, which="both")

    # B — Taylor-Green taming
    ax = axs[0, 1]
    styles = (("ctrl", BB_GRAY, "-"), ("kick_p_t3", P7, "-"),
              ("kick_m_t3", BB_TEAL, "--"), ("adaptive", GOLD, "-"))
    for arm, col, ls in styles:
        t = np.array(B_LOG[arm]["t"])
        om = np.array(B_LOG[arm]["Omega"])
        ax.plot(t, om, ls, color=col, lw=1.9, label=s[arm.replace("kick_p_t3", "kick_p").replace("kick_m_t3", "kick_m")])
    for arm, col in (("kick_p_t3", P7), ("kick_m_t3", BB_TEAL)):
        ax.plot([3.0], [np.interp(3.0, B_LOG[arm]["t"], B_LOG[arm]["Omega"])],
                "v", color=col, ms=8)
    pk = B_PEAKS
    ax.set_xlabel(s["x_t"])
    ax.set_ylabel(s["y_omega"])
    ax.set_title(s["B"], color=BB_DEEP)
    ax.legend(fontsize=6.8, loc="upper left", framealpha=0.92)
    ax.annotate(s["peak_note"], (0.98, 0.03), xycoords="axes fraction",
                fontsize=7.0, color=BB_DEEP, va="bottom", ha="right")
    ax.grid(alpha=0.3)

    # C — Reynolds scaling
    ax = axs[0, 2]
    ax.plot(RELAM, OM1O0, "o-", color=P7, lw=2, ms=6)
    fit = OM1O0[0] * (RELAM / RELAM[0]) ** ALPHA_C
    ax.plot(RELAM, fit, "--", color=BB_GRAY, lw=1.2)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(s["x_relam"])
    ax.set_ylabel(s["y_om1o0"])
    ax.set_title(s["C"], color=BB_DEEP)
    ax2 = ax.twinx()
    ax2.plot(RELAM, QSHARE * 100, "s:", color=BB_TEAL, lw=1.4, ms=5)
    ax2.set_ylim(99.90, 100.0)
    ax2.set_ylabel(s["y_qshare"], color=BB_TEAL, fontsize=8.5)
    ax2.tick_params(axis="y", colors=BB_TEAL, labelsize=7.5)
    ax.set_xticks(RELAM)
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.annotate(s["power_note"], (0.5, 0.02), xycoords="axes fraction",
                fontsize=7.6, color=BB_DEEP, ha="center")
    ax.grid(alpha=0.3, which="both")

    # D — Ashurst alignment PDFs
    ax = axs[1, 0]
    arms = (("ctrl", BB_GRAY, "-"), ("B_plus", P7, "-"), ("B_minus", GOLD, "--"))
    for arm, col, ls in arms:
        centers = np.array(D[arm]["centers"])
        e2 = np.array(D[arm]["e2"])
        ax.plot(centers, e2, ls, color=col, lw=1.9, label=s.get(arm, arm))
    ax.set_xlabel(s["x_align"])
    ax.set_ylabel(s["y_pdf"])
    ax.set_title(s["D"], color=BB_DEEP)
    ax.legend(fontsize=7.5)
    ax.annotate(s["align_note"], (0.5, 0.02), xycoords="axes fraction",
                fontsize=6.9, color=BB_DEEP, ha="center", va="bottom")
    ax.grid(alpha=0.3)
    # E — holonomy
    ax = axs[1, 1]
    ax.plot(E_THETA, E_ERR, "o-", color=P7, lw=2, ms=5, label=s["raw"])
    ax.plot(E_THETA, E_ERR_PROJ, "s--", color=BB_TEAL, lw=1.5, ms=5,
            label=s["proj"])
    ref = E_ERR[-1] * (E_THETA / E_THETA[-1]) ** E_SLOPE
    ax.plot(E_THETA, ref, ":", color=BB_GRAY, lw=1.2)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(s["x_theta"])
    ax.set_ylabel(s["y_err"])
    ax.set_title(s["E"], color=BB_DEEP)
    ax.legend(fontsize=7.5, loc="upper left")
    ax.annotate(s["slope_note"], (0.03, 0.10), xycoords="axes fraction",
                fontsize=7.6, color=BB_DEEP)
    ax.grid(alpha=0.3, which="both")

    # F — chronic LES 120
    ax = axs[1, 2]
    t = np.array(CHRONIC["t"], dtype=float)
    ax.plot(t, (np.array(CHRONIC["E_ratio"]) - 1) * 100, "o-", color=BB_TEAL,
            lw=2, ms=4.5, label="E(t)/E₀")
    ax.plot(t, (np.array(CHRONIC["Om_ratio"]) - 1) * 100, "s-", color=P7,
            lw=2, ms=4.5, label="Ω(t)/Ω₀")
    ax.axhline(0, color=BB_GRAY, lw=0.8)
    ax.set_xlabel(s["x_t"])
    ax.set_ylabel(s["y_pct"])
    ax.set_title(s["F"], color=BB_DEEP)
    ax.legend(fontsize=7.5)
    ax.annotate(s["chronic_note"], (0.02, 0.03), xycoords="axes fraction",
                fontsize=6.9, color=BB_DEEP)
    ax.grid(alpha=0.3)

    return fig


def pack_a(lang):
    s = L[lang]
    fig, axs = plt.subplots(2, 2, figsize=(11.5, 7.0), dpi=200,
                            constrained_layout=True)
    fig.suptitle(s["packA_title"], fontsize=12.5, fontweight="bold", color=BB_DEEP)

    ax = axs[0, 0]
    ax.plot(KC, DEPS_A, "o-", color=P7, lw=2)
    ax.set_xscale("log")
    ax.set_xticks(KC)
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel(s["x_kc"], fontsize=8.5)
    ax.set_ylabel(s["y_deps_a"], fontsize=8.5)
    ax.set_title(s["A"], fontsize=9.5)
    ax.axhline(0, color=BB_GRAY, lw=0.8)
    ax.grid(alpha=0.3, which="both")

    ax = axs[0, 1]
    t = np.array(B_LOG["ctrl"]["t"])
    for arm, col, ls in (("ctrl", BB_GRAY, "-"), ("adaptive", GOLD, "-")):
        ax.plot(np.array(B_LOG[arm]["t"]), np.array(B_LOG[arm]["Omega"]), ls,
                color=col, lw=1.9, label=s.get(arm, arm))
    ax.set_xlabel(s["x_t"], fontsize=8.5)
    ax.set_ylabel(s["y_omega"], fontsize=8.5)
    ax.set_title(s["B"], fontsize=9.5)
    ax.legend(fontsize=7.5)
    ax.grid(alpha=0.3)

    ax = axs[1, 0]
    ax.plot(RELAM, OM1O0, "o-", color=P7, lw=2)
    fit = OM1O0[0] * (RELAM / RELAM[0]) ** ALPHA_C
    ax.plot(RELAM, fit, "--", color=BB_GRAY, lw=1.2)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(s["x_relam"], fontsize=8.5)
    ax.set_ylabel(s["y_om1o0"], fontsize=8.5)
    ax.set_title(s["C"], fontsize=9.5)
    ax.grid(alpha=0.3, which="both")

    ax = axs[1, 1]
    ax.plot(E_THETA, E_ERR, "o-", color=P7, lw=2, ms=4)
    ax.plot(E_THETA, E_ERR_PROJ, "s--", color=BB_TEAL, lw=1.4, ms=4)
    ref = E_ERR[-1] * (E_THETA / E_THETA[-1]) ** E_SLOPE
    ax.plot(E_THETA, ref, ":", color=BB_GRAY, lw=1.1)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(s["x_theta"], fontsize=8.5)
    ax.set_ylabel(s["y_err"], fontsize=8.5)
    ax.set_title(s["E"], fontsize=9.5)
    ax.grid(alpha=0.3, which="both")

    return fig


EXP_ROWS = {
 "en": [
  ("A · band-pass LES brake", "k_c = 1.5→9.0: Δε_odd −1.68% → −0.002%; chronic (k_c=4): energy 99.953% kept, enstrophy −1.29%"),
  ("B · Taylor–Green taming", "peak Ω: ctrl 3.076 → adaptive 2.959 (−3.78%); ‖ω‖∞ 15.30 → 15.05"),
  ("C · Reynolds scaling", "16³→48³, Reλ 25.6→115.8: |Ω₁/Ω₀| ∝ Reλ^(−0.085); Q-share 99.95–99.97%"),
  ("D · Ashurst alignment", "mean |ω̂·ê₂|: ctrl 0.5858; B₊θb 0.5667 (away from stretching); B₋θb 0.6004 (toward)"),
  ("E · non-Abelian holonomy", "loop error ∝ θ^1.840 (raw) — the signature of non-commuting local axis curvature"),
 ],
 "ru": [
  ("A · полосной LES-тормоз", "k_c = 1.5→9.0: Δε_odd −1,68% → −0,002%; хронический (k_c=4): энергия 99,953% сохранена, энстрофия −1,29%"),
  ("B · укрощение Taylor–Green", "пик Ω: ctrl 3.076 → адаптивный 2.959 (−3,78%); ‖ω‖∞ 15.30 → 15.05"),
  ("C · скейлинг по Рейнольдсу", "16³→48³, Reλ 25.6→115.8: |Ω₁/Ω₀| ∝ Reλ^(−0,085); доля Q 99,95–99,97%"),
  ("D · выравнивание Ашурста", "средний |ω̂·ê₂|: ctrl 0.5858; B₊θb 0.5667 (от растяжения); B₋θb 0.6004 (к растяжению)"),
  ("E · неабелева голономия", "ошибка цикла ∝ θ^1,840 (сырой зонд) — сигнатура некоммутирующей кривизны локальной оси"),
 ],
}


def pack_b(lang):
    s = L[lang]
    fig, ax = plt.subplots(figsize=(12.6, 4.6), dpi=200, constrained_layout=True)
    ax.set_title(s["packB_title"], fontsize=12.5, fontweight="bold", color=BB_DEEP)
    ax.axis("off")
    rows = [[e, f, "✓"] for e, f in EXP_ROWS[lang]]
    tab = ax.table(cellText=rows,
                   colLabels=[s["exp_col"], s["find_col"], "✓"],
                   colWidths=[0.24, 0.71, 0.05],
                   cellLoc="left", loc="center")
    tab.auto_set_font_size(False)
    tab.set_fontsize(8.4)
    tab.scale(1, 2.0)
    for (r, c), cell in tab.get_celld().items():
        cell.set_edgecolor("#B8C4D8")
        if r == 0:
            cell.set_facecolor(BB_DEEP)
            cell.set_text_props(color="white", fontweight="bold")
        else:
            if c == 2:
                cell.set_text_props(ha="center", color=GREEN, fontsize=11)
            elif r % 2 == 0:
                cell.set_facecolor("#F4EFF9")
    return fig


# ----------------------------------------------------------------- GIF helpers
def fig_to_frame(fig):
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()


def save_gif(figs, path, fps=8):
    frames = [fig_to_frame(f) for f in figs]
    imageio.mimsave(path, frames, fps=fps, loop=0)
    for f in figs:
        plt.close(f)


def gif_bandpass(lang):
    s = L[lang]
    figs = []
    n_frames = 40
    for i in range(n_frames):
        f = i / (n_frames - 1)
        kc_cur = 1.5 * (9.0 / 1.5) ** f
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.4), dpi=100,
                                       constrained_layout=True)
        fig.suptitle(L[lang]["fig_title"].split("—")[0].strip() +
                     " · band-pass LES" if lang == "en" else
                     L[lang]["fig_title"].split("—")[0].strip() +
                     " · полосной LES", fontsize=11, fontweight="bold",
                     color=BB_DEEP)
        # left: measured Δε_odd vs k_c, the sweep marker moving right
        ax1.plot(KC, DEPS_A, "o", color=P7, ms=6, alpha=0.30)
        mask = KC <= kc_cur * 1.02
        ax1.plot(KC[mask], DEPS_A[mask], "-", color=P7, lw=2)
        cur = float(np.interp(np.log(kc_cur), np.log(KC), DEPS_A))
        ax1.plot([kc_cur], [cur], "o", color=BB_RED, ms=9)
        ax1.axvspan(kc_cur, 9.4, color=P7, alpha=0.12)
        ax1.set_xscale("log")
        ax1.set_xlim(1.2, 10.0)
        ax1.set_ylim(-1.95, 0.25)
        ax1.set_xlabel(s["x_kc"], fontsize=9)
        ax1.set_ylabel(s["y_deps_a"], fontsize=9)
        ax1.set_title(s["A"], fontsize=10)
        ax1.annotate(f"k_c = {kc_cur:.2f}\nΔε_odd = {cur:.3f}%", (0.03, 0.06),
                     xycoords="axes fraction", fontsize=11, color=BB_DEEP,
                     fontweight="bold")
        ax1.annotate(s["band_label"], (0.03, 0.92), xycoords="axes fraction",
                     fontsize=8, color=P7)
        ax1.grid(alpha=0.3, which="both")
        # right: chronic 120-step ledger builds
        t = np.array(CHRONIC["t"], dtype=float)
        tc = t[-1] * f
        ax2.plot(t, (np.array(CHRONIC["E_ratio"]) - 1) * 100, "o", color=BB_TEAL,
                 ms=4, alpha=0.30)
        ax2.plot(t, (np.array(CHRONIC["Om_ratio"]) - 1) * 100, "s", color=P7,
                 ms=4, alpha=0.30)
        e_pct = (np.array(CHRONIC["E_ratio"]) - 1) * 100
        o_pct = (np.array(CHRONIC["Om_ratio"]) - 1) * 100
        m = t <= tc + 1e-9
        ax2.plot(t[m], e_pct[m], "-", color=BB_TEAL, lw=2, label="E(t)/E₀")
        ax2.plot(t[m], o_pct[m], "-", color=P7, lw=2, label="Ω(t)/Ω₀")
        ax2.axhline(0, color=BB_GRAY, lw=0.8)
        ax2.set_xlim(0, 122)
        ax2.set_ylim(-1.45, 0.12)
        ax2.set_xlabel(s["x_t"], fontsize=9)
        ax2.set_ylabel(s["y_pct"], fontsize=9)
        ax2.set_title(s["F"], fontsize=10)
        ax2.legend(fontsize=8, loc="lower left")
        ax2.grid(alpha=0.3)
        figs.append(fig)
    return figs


def gif_tg_taming(lang):
    s = L[lang]
    figs = []
    arms = (("ctrl", BB_GRAY), ("kick_p_t3", P7), ("kick_m_t3", BB_TEAL),
            ("adaptive", GOLD))
    tmax = B_LOG["ctrl"]["t"][-1]
    n_frames = 48
    for i in range(n_frames):
        tc = tmax * i / (n_frames - 1)
        fig, ax = plt.subplots(figsize=(9.6, 4.8), dpi=100, constrained_layout=True)
        fig.suptitle(L[lang]["fig_title"].split("—")[0].strip() +
                     " · Taylor–Green" if lang == "en" else
                     L[lang]["fig_title"].split("—")[0].strip() +
                     " · Taylor–Green", fontsize=11, fontweight="bold",
                     color=BB_DEEP)
        for arm, col in arms:
            t = np.array(B_LOG[arm]["t"])
            om = np.array(B_LOG[arm]["Omega"])
            tt = np.linspace(0, min(tc, tmax), 240)
            ax.plot(tt, np.interp(tt, t, om), "-", color=col, lw=2.0)
            ax.plot(t, om, "o", color=col, ms=3, alpha=0.30)
        if tc >= 3.0:
            for arm, col in (("kick_p_t3", P7), ("kick_m_t3", BB_TEAL)):
                y = float(np.interp(3.0, B_LOG[arm]["t"], B_LOG[arm]["Omega"]))
                ax.plot([3.0], [y], "v", color=col, ms=10)
        ax.set_xlim(0, tmax * 1.03)
        ax.set_ylim(0.3, 3.35)
        ax.set_xlabel(s["x_t"], fontsize=9)
        ax.set_ylabel(s["y_omega"], fontsize=9)
        ax.legend([s[{"kick_p_t3": "kick_p", "kick_m_t3": "kick_m"}.get(a, a)]
                  for a, _ in arms], fontsize=8, loc="lower right")
        ax.grid(alpha=0.3)
        pk = B_PEAKS
        ax.annotate(s["peak_note"], (0.02, 0.97), xycoords="axes fraction",
                    fontsize=8.4, color=BB_DEEP, va="top")
        ax.annotate(s["adaptive_note"], (0.98, 0.30), xycoords="axes fraction",
                    fontsize=8.4, color=BB_AMB, ha="right")
        figs.append(fig)
    return figs


def gif_holonomy_rescaling(lang):
    s = L[lang]
    figs = []
    n_frames = 40
    for i in range(n_frames):
        f = i / (n_frames - 1)
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.4), dpi=100,
                                       constrained_layout=True)
        fig.suptitle(L[lang]["fig_title"].split("—")[0].strip() +
                     " · holonomy & Reλ" if lang == "en" else
                     L[lang]["fig_title"].split("—")[0].strip() +
                     " · голономия и Reλ", fontsize=11, fontweight="bold",
                     color=BB_DEEP)
        # left: holonomy
        m1 = E_THETA <= E_THETA[-1] * f + 1e-12
        m1 = np.maximum.accumulate(m1 | (E_THETA >= E_THETA[-1] * f))
        ax1.plot(E_THETA, E_ERR, "o", color=P7, ms=5, alpha=0.30)
        ax1.plot(E_THETA[m1], E_ERR[m1], "-", color=P7, lw=2)
        ax1.plot(E_THETA, E_ERR_PROJ, "s", color=BB_TEAL, ms=4, alpha=0.30)
        ax1.plot(E_THETA[m1], E_ERR_PROJ[m1], "--", color=BB_TEAL, lw=1.6)
        ref = E_ERR[-1] * (E_THETA / E_THETA[-1]) ** E_SLOPE
        ax1.plot(E_THETA, ref, ":", color=BB_GRAY, lw=1.1)
        ax1.set_xscale("log")
        ax1.set_yscale("log")
        ax1.set_ylim(3e-5, 2)
        ax1.set_xlabel(s["x_theta"], fontsize=9)
        ax1.set_ylabel(s["y_err"], fontsize=9)
        ax1.set_title(s["E"], fontsize=10)
        ax1.annotate(s["slope_note"], (0.03, 0.05), xycoords="axes fraction",
                     fontsize=8, color=BB_DEEP)
        ax1.grid(alpha=0.3, which="both")
        # right: Reλ scaling
        ax2.plot(RELAM, OM1O0, "o", color=P7, ms=6, alpha=0.30)
        m2 = RELAM <= RELAM[-1] * f + 1e-9
        ax2.plot(RELAM[m2], OM1O0[m2], "-", color=P7, lw=2)
        fit = OM1O0[0] * (RELAM / RELAM[0]) ** ALPHA_C
        ax2.plot(RELAM[m2], fit[m2], "--", color=BB_GRAY, lw=1.2)
        ax2.set_xscale("log")
        ax2.set_yscale("log")
        ax2.set_ylim(0.2, 0.42)
        ax2.set_xlabel(s["x_relam"], fontsize=9)
        ax2.set_ylabel(s["y_om1o0"], fontsize=9)
        ax2.set_title(s["C"], fontsize=10)
        ax2.annotate(s["power_note"], (0.03, 0.05), xycoords="axes fraction",
                     fontsize=8, color=BB_DEEP)
        ax2.grid(alpha=0.3, which="both")
        figs.append(fig)
    return figs


# ----------------------------------------------------------------- renders
def render_tg_taming(path):
    fig = plt.figure(figsize=(9.8, 6.8), dpi=140)
    ax = fig.add_subplot(111, projection="3d")
    arms = (("ctrl", BB_GRAY, 0), ("kick_p_t3", P7, 1), ("kick_m_t3", BB_TEAL, 2),
            ("adaptive", GOLD, 3))
    tmax = B_LOG["ctrl"]["t"][-1]
    for arm, col, row in arms:
        t = np.array(B_LOG[arm]["t"])
        om = np.array(B_LOG[arm]["Omega"])
        tt = np.linspace(0, tmax, 200)
        y = np.full_like(tt, row)
        ax.plot(tt, y, np.interp(tt, t, om), color=col, lw=2.2)
        pk = B_PEAKS[{"ctrl": "ctrl", "kick_p_t3": "kick_p_t3",
                      "kick_m_t3": "kick_m_t3", "adaptive": "adaptive"}[arm]]
        ax.scatter([t[np.argmax(om)]], [row], [om.max()], color=col, s=42,
                   depthshade=False)
        ax.text(tmax * 1.01, row, om.max() + 0.08,
                f"Ω_peak = {pk['Omega_peak']:.3f}", fontsize=8.5, color=col,
                fontweight="bold")
    ax.set_yticks([0, 1, 2, 3],
                  ["ctrl", "kick +θb", "kick −θb", "adaptive"], fontsize=8.5)
    ax.set_xlabel("t (DNS steps)", fontsize=9)
    ax.set_zlabel("Ω(t) enstrophy", fontsize=9)
    ax.set_title("Taylor–Green peak taming: four arms, one engine (ν = 0.002)\n"
                 "the adaptive brake cuts the enstrophy peak by −3.78%",
                 fontsize=10.5, fontweight="bold", color=BB_DEEP)
    ax.view_init(elev=24, azim=-60)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def render_alignment_triad(path):
    fig = plt.figure(figsize=(9.8, 6.8), dpi=140)
    ax = fig.add_subplot(111, projection="3d")
    e1 = np.array([1, 0, 0])
    e2 = np.array([0, 1, 0])
    e3 = np.array([0, 0, 1])
    for vec, lab, col in ((e1, "ê₁ (extreme)", BB_GRAY), (e2, "ê₂ (intermediate)", P7),
                          (e3, "ê₃", BB_GRAY)):
        ax.quiver(0, 0, 0, *vec, color=col, lw=2.4, arrow_length_ratio=0.10)
        ax.text(*(vec * 1.12), lab, color=col, fontsize=10, fontweight="bold")
    groups = ("ctrl", "B_plus", "B_minus")
    names = {"ctrl": "ctrl", "B_plus": "B₊θb", "B_minus": "B₋θb"}
    cols = (BB_GRAY, P7, GOLD)
    xoff = np.array([1.45, 0, 0])
    for gi, (arm, col) in enumerate(zip(groups, cols)):
        m = D[arm]["mean_abs_cos"]
        base = xoff * gi + np.array([0, -0.15, 0])
        for axis, vec, h in (("e1", e1, m["e1"]), ("e2", e2, m["e2"]),
                             ("e3", e3, m["e3"])):
            tip = base + vec * (0.8 + h * 0.8)
            ax.plot([base[0] + vec[0] * 0.02, tip[0]],
                    [base[1] + vec[1] * 0.02, tip[1]],
                    [base[2] + vec[2] * 0.02, tip[2]], color=col, lw=3.0)
            ax.scatter([tip[0]], [tip[1]], [tip[2]], color=col, s=26,
                       depthshade=False)
        ax.text(base[0], base[1] - 0.32, 0, names[arm], color=col, fontsize=10,
                fontweight="bold", ha="center")
    ax.set_title("Ashurst alignment: mean |cos(ω̂, êᵢ)| of the S_ij eigenframe\n"
                 "B₊θb tilts ω̂ away from the stretching axis ê₂ (0.5858 → 0.5667);"
                 " B₋θb tilts toward (0.6004)",
                 fontsize=10.5, fontweight="bold", color=BB_DEEP)
    ax.set_xlim(-0.2, 4.4)
    ax.set_ylim(-0.5, 1.35)
    ax.set_zlim(-0.1, 1.5)
    ax.set_box_aspect((2.0, 0.8, 0.8))
    ax.view_init(elev=18, azim=-58)
    ax.set_axis_off()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def _sfx():
    return "_ru" if CONFIG["labels"] == "ru" else "_en"


def _out(name):
    return os.path.join(GRAPHICS, name)


def main():
    os.makedirs(os.path.join(GRAPHICS, "animations"), exist_ok=True)
    os.makedirs(os.path.join(GRAPHICS, "renders"), exist_ok=True)
    parts = CONFIG["parts"].split(",")
    if "fig" in parts:
        fig = summary_figure(CONFIG["labels"])
        slug = _figslug("fig34_creative_atlas")
        fig.savefig(_out(slug + ".png"), facecolor="white")
        fig.savefig(_out(slug + ".svg"), facecolor="white")
        plt.close(fig)
        print("[visualpack]", slug, "->", GRAPHICS)
    if "packs" in parts:
        for tag, fn in (("A", pack_a), ("B", pack_b)):
            f = fn(CONFIG["labels"])
            f.savefig(_out(f"pack-creative-atlas{_psfx()}{tag}.png"), facecolor="white")
            f.savefig(_out(f"pack-creative-atlas{_psfx()}{tag}.svg"), facecolor="white")
            plt.close(f)
        print("[visualpack] packs ->", GRAPHICS)
    if "gifs" in parts:
        save_gif(gif_bandpass(CONFIG["labels"]),
                 _out(os.path.join("animations", f"bandpass-les{_psfx()}.gif")), fps=9)
        save_gif(gif_tg_taming(CONFIG["labels"]),
                 _out(os.path.join("animations", f"tg-taming{_psfx()}.gif")), fps=9)
        save_gif(gif_holonomy_rescaling(CONFIG["labels"]),
                 _out(os.path.join("animations", f"holonomy-rescaling{_psfx()}.gif")), fps=9)
        print("[animator] gifs ->", GRAPHICS)
    if "renders" in parts:
        render_tg_taming(_out(os.path.join("renders", "render-tg-taming.png")))
        render_alignment_triad(_out(os.path.join("renders", "render-alignment-triad.png")))
        print("[animator] renders ->", GRAPHICS)


if __name__ == "__main__":
    main()
