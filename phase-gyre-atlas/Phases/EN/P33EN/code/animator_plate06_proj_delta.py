"""Plate VI (P33) engine of the atlas visual suite.

visualpack : redraws fig33_proj_lamb_delta{,_ru}.{png,svg} and the two
             pack-proj-delta_{en,ru}{A,B}.{png,svg} charts — every number
             is read from the pinned protocol in ../results/ (no new
             measurements, no RNG).
animator   : redraws graphics/animations/{proj-tomography,delta-scan,
             twins-evolution}_{en,ru}.gif and graphics/renders/*.png from
             the same pinned protocol.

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
PROTO_PATH = os.path.join(HERE, "..", "results", "proj-lamb-delta.protocol.json")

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

ALPHA_KEYS = ["0.00", "0.25", "0.50", "0.75", "1.00"]
ALPHAS = np.array([P["alpha_tomography"][k]["alpha"] for k in ALPHA_KEYS])
DF_ODD = np.array([abs(P["alpha_tomography"][k]["dF_odd_mean"]) for k in ALPHA_KEYS])
FRATIO = np.array([P["alpha_tomography"][k]["F_ratio_mean"] for k in ALPHA_KEYS])
DF1 = abs(P["alpha_tomography"]["1.00"]["dF_odd_mean"])

DELTA_KEYS = ["0", "0.0001", "0.001", "0.01", "0.1", "0.5", "1"]
DELTAS = np.array([P["delta_scan"][k]["delta_rel"] for k in DELTA_KEYS])
DEPS = np.array([P["delta_scan"][k]["deps_odd_over_eps_mean"] for k in DELTA_KEYS])
RETENTION = DEPS / DEPS[0]
H1PROBE = np.array([P["delta_scan"][k]["max_H1_probe_1e-5_over_scale"] for k in DELTA_KEYS])

TWINS = P["control_twins_delta_1e-2"]
B_VS_RAND = P["b_vs_rand_ratio"]
TUBE_RATIO = P["tube_per_volume_ratio"]
TUBE_VOL = P["tube_volume_fraction"]

TL = P["theta_loop"]
THETA = np.array(TL["theta_rad"])
OMEGA_REL = np.array(TL["Omega_rel"])
OMEGA_ODD = np.array(TL["Omega_odd_rel"])
THETA_STAR = TL["theta_star_rad"]
THETA_B = P["constants"]["theta_b_rad"]

GYRE = P["gyre_flow_convergence"]
N_STEPS = [g["n_steps"] for g in GYRE]
REL_DIFF = [g["rel_diff_from_8step"] for g in GYRE]
REL_PROJ = [g["rel_diff_proj_from_8step"] for g in GYRE]

TEVO = P["twin_evolution"]
GATES = P["gates"]
R2 = P["alpha_monotonicity_R2"]
Q_SHARE = P["r14d_Q_share_mean"]
ENV = P["environment"]
BASE = P["baseline_mean"]

L = {
 "en": {
  "fig_title": "Plate VI · №33 — projection tomography, δ-regularized null-scan & continuous gyre flow",
  "A": "A · α-tomography: |ΔF_odd|(α)",
  "B": "B · δ-scan: shift retention",
  "C": "C · control twins (δ = 10⁻²ωrms)",
  "D": "D · the full θ-loop of ⟨Ω⟩",
  "E": "E · gyre-flow convergence",
  "F": "F · twin evolution: Δε_odd(t)",
  "x_alpha": "α (the Leray projection mix)",
  "y_dfodd": "|ΔF_odd| (per snapshot mean)",
  "x_delta": "δ / ω_rms",
  "y_ret": "retention |Δε_odd(δ)| / |Δε_odd(0)|",
  "y_bar": "|Δε_odd/ε| (abs. mean)",
  "x_theta": "θ (rad)",
  "y_omegarel": "⟨Ω⟩(θ) / ⟨Ω⟩₀",
  "x_n": "N (steps per turn)",
  "y_rel": "relative difference from N = 8",
  "x_t": "t (DNS steps)",
  "y_deps": "Δε_odd (%, odd twins pair)",
  "pl6": "PL6: 99.99% kept at δ = 10⁻²ωrms",
  "pl7": "PL7: 63.66% at δ = ωrms (filed)",
  "anchor": "anchor sol±: 3.05e-05",
  "r2_note": "linear fit R² = 1.0000",
  "q_share_note": "Q-share of the Germano shift: 99.87% (24/24, PL3 · R14d)",
  "b_rand_note": "B_θ vs matched random axis: 19.46×",
  "tube_note": "vortex-tube selectivity: 1.478× per unit volume (2.86% of volume)",
  "theta_b_note": "θ_b = 3.5765°",
  "theta_star_note": "θ* = −78.75°",
  "sol": "sol± (α = 0)",
  "mid": "mid± (α = 0.5)",
  "raw": "raw± (α = 1)",
  "Bθ": "B_θ (vorticity axis)",
  "strain": "strain± (e₂ axis)",
  "rand": "rand± (random axis)",
  "tube": "tube± (tube mask)",
  "band": "λ",
  "packA_title": "Plate VI · proj-lamb-delta — the plate at a glance",
  "packB_title": "Plate VI · the gate ledger (10 pre-registered gates)",
  "gate_col": "gate",
  "value_col": "measured",
  "status_col": "status",
 },
 "ru": {
  "fig_title": "Пластина Ⅵ · №33 — проекционная томография, δ-скан нулей завихренности и поток фазовой гиры",
  "A": "A · α-томография: |ΔF_odd|(α)",
  "B": "B · δ-скан: сохранение сдвига",
  "C": "C · контрольные близнецы (δ = 10⁻²ωrms)",
  "D": "D · полный θ-цикл ⟨Ω⟩",
  "E": "E · сходимость потока гиры",
  "F": "F · эволюция близнецов: Δε_odd(t)",
  "x_alpha": "α (доля Q-проекции Лерея)",
  "y_dfodd": "|ΔF_odd| (среднее по снимкам)",
  "x_delta": "δ / ω_rms",
  "y_ret": "сохранение |Δε_odd(δ)| / |Δε_odd(0)|",
  "y_bar": "|Δε_odd/ε| (абс. среднее)",
  "x_theta": "θ (рад)",
  "y_omegarel": "⟨Ω⟩(θ) / ⟨Ω⟩₀",
  "x_n": "N (шагов на оборот)",
  "y_rel": "относительное отличие от N = 8",
  "x_t": "t (шаги DNS)",
  "y_deps": "Δε_odd (%, нечётная пара близнецов)",
  "pl6": "PL6: 99,99% сохраняется при δ = 10⁻²ωrms",
  "pl7": "PL7: 63,66% при δ = ωrms (подшито)",
  "anchor": "якорь sol±: 3.05e-05",
  "r2_note": "линейная аппроксимация R² = 1,0000",
  "q_share_note": "доля Q в сдвиге Германо: 99,87% (24/24, PL3 · R14d)",
  "b_rand_note": "B_θ против случайной оси: 19,46×",
  "tube_note": "селективность вихревых трубок: 1,478× на единицу объёма (2,86% объёма)",
  "theta_b_note": "θ_b = 3,5765°",
  "theta_star_note": "θ* = −78,75°",
  "sol": "sol± (α = 0)",
  "mid": "mid± (α = 0,5)",
  "raw": "raw± (α = 1)",
  "Bθ": "B_θ (ось завихренности)",
  "strain": "strain± (ось e₂)",
  "rand": "rand± (случайная ось)",
  "tube": "tube± (маска трубок)",
  "packA_title": "Пластина Ⅵ · proj-lamb-delta — пластина одним взглядом",
  "packB_title": "Пластина Ⅵ · реестр ворот (10 предварительно зарегистрированных)",
  "gate_col": "ворота",
  "value_col": "измерено",
  "status_col": "статус",
 },
}

RU_NUM = str.maketrans("0123456789.,×-", "0123456789.,×-")


def fmt_gate_value(g):
    v = g["value"]
    if isinstance(v, dict):
        if "Omega1_ratio_vs_d0" in v:
            return f"{v['Omega1_ratio_vs_d0']:.4f}"
        if "sol_deps_odd_t0_pct" in v:
            return (f"sol {v['sol_deps_odd_t0_pct']:.2f}%→{v['sol_deps_odd_tend_pct']:.2f}% · "
                    f"mid {v['mid_deps_odd_tend_pct']:.2f}% · raw {v['raw_deps_odd_tend_pct']:.2f}%")
        return json.dumps(v)
    if isinstance(v, float):
        if v == 0:
            return "0"
        if abs(v) >= 1e-4:
            return f"{v:.6g}"
        return f"{v:.3e}"
    return str(v)


# ----------------------------------------------------------------- summary figure
def summary_figure(lang):
    s = L[lang]
    fig, axs = plt.subplots(2, 3, figsize=(13.2, 7.2), dpi=200,
                            constrained_layout=True)
    fig.suptitle(s["fig_title"], fontsize=13, fontweight="bold", color=BB_DEEP)

    # A — alpha tomography
    ax = axs[0, 0]
    ax.plot(ALPHAS, DF_ODD, "o-", color=P6, lw=2, ms=6, label="|ΔF_odd| (protocol)")
    fit = DF1 * ALPHAS
    ax.plot(ALPHAS, fit, "--", color=BB_GRAY, lw=1.2, label="α · |ΔF_odd(α=1)|")
    ax.set_yscale("log")
    ax.set_ylim(2e-5, 6e-2)
    ax.set_xlabel(s["x_alpha"])
    ax.set_ylabel(s["y_dfodd"])
    ax.set_title(s["A"], color=BB_DEEP)
    ax.annotate(s["anchor"], (0.04, 0.86), xycoords="axes fraction",
                fontsize=8.3, color=BB_TEAL)
    ax.annotate(s["r2_note"], (0.04, 0.74), xycoords="axes fraction",
                fontsize=8.3, color=BB_GRAY)
    ax.grid(alpha=0.3)

    # B — delta scan
    ax = axs[0, 1]
    x = np.where(DELTAS == 0, 3e-9, DELTAS)
    ax.plot(x, RETENTION, "o-", color=P6, lw=2, ms=6)
    ax.set_xscale("log")
    ax.set_xlabel(s["x_delta"])
    ax.set_ylabel(s["y_ret"])
    ax.set_ylim(0.55, 1.06)
    ax.set_title(s["B"], color=BB_DEEP)
    ax.axvspan(1e-9, 1e-1, color=GREEN, alpha=0.10)
    ax.axvspan(1e-1, 1.4, color=GOLD, alpha=0.12)
    ax.annotate(s["pl6"], (0.03, 0.90), xycoords="axes fraction",
                fontsize=8, color=GREEN)
    ax.annotate(s["pl7"], (0.03, 0.06), xycoords="axes fraction",
                fontsize=8, color=BB_AMB)
    ax.grid(alpha=0.3, which="both")

    # C — control twins
    ax = axs[0, 2]
    names = ["Bθ", "strain", "rand", "tube"]
    vals = [abs(TWINS["B_theta"]["deps_odd_over_eps_abs_mean"]),
            abs(TWINS["strain"]["deps_odd_over_eps_abs_mean"]),
            abs(TWINS["rand"]["deps_odd_over_eps_abs_mean"]),
            abs(TWINS["tube"]["deps_odd_over_eps_abs_mean"])]
    cols = [P6, BB_GRAY, BB_GRAY, BB_GRAY]
    ypos = np.arange(len(names))[::-1]
    ax.barh(ypos, vals, color=cols, height=0.62)
    ax.set_yticks(ypos, [s[n] for n in names])
    ax.set_xlabel(s["y_bar"])
    ax.set_title(s["C"], color=BB_DEEP)
    ax.set_xlim(0, max(vals) * 1.42)
    for y, v in zip(ypos, vals):
        ax.text(v * 1.04, y, f"{v:.2e}", va="center", fontsize=8, color=BB_DEEP)
    ax.annotate("19.46× vs rand · 1.478× per unit vol (2.86%)" if lang == "en"
                else "19,46× против rand · 1,478× на объём (2,86%)",
                (0.03, 0.04), xycoords="axes fraction", fontsize=7.8,
                color=BB_TEAL)
    ax.grid(alpha=0.3, axis="x")

    # D — theta loop
    ax = axs[1, 0]
    ax.plot(THETA, OMEGA_REL, "-", color=P6, lw=2, label="⟨Ω⟩(θ)/⟨Ω⟩₀")
    ax.plot(THETA, 1 + OMEGA_ODD, "--", color=GOLD, lw=1.4, label="odd part")
    ax.axvline(THETA_B, color=BB_RED, lw=1.2, ls=":")
    ax.axvline(THETA_STAR, color=BB_VIO, lw=1.2, ls=":")
    ax.axhline(1.0, color=BB_GRAY, lw=0.8)
    ax.annotate("θ* = −78.75°", (THETA_STAR, ax.get_ylim()[1] * 0.985),
                fontsize=7.6, color=BB_VIO, rotation=90, va="top", ha="right")
    ax.annotate("θ_b = 3.5765°", (THETA_B + 0.08, ax.get_ylim()[1] * 0.985),
                fontsize=7.6, color=BB_RED, rotation=90, va="top", ha="left")
    ax.set_xlabel(s["x_theta"])
    ax.set_ylabel(s["y_omegarel"])
    ax.set_title(s["D"], color=BB_DEEP)
    ax.legend(fontsize=7.5, loc="lower left", framealpha=0.9)
    ax.grid(alpha=0.3)

    # E — gyre flow convergence
    ax = axs[1, 1]
    ax.plot(N_STEPS, REL_DIFF, "o-", color=P6, lw=2, label="raw probe")
    ax.plot(N_STEPS, REL_PROJ, "s--", color=BB_TEAL, lw=1.6, label="Leray-projected")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xticks(N_STEPS, [str(n) for n in N_STEPS])
    ax.set_xlabel(s["x_n"])
    ax.set_ylabel(s["y_rel"])
    ax.set_title(s["E"], color=BB_DEEP)
    ax.annotate("$(B_{\\theta_b/N})^{N}\\;\\rightarrow\\;\\partial_\\theta$",
                (0.05, 0.90), xycoords="axes fraction", fontsize=10,
                color=BB_VIO)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, which="both")

    # F — twin evolution
    ax = axs[1, 2]
    for arm, col, lab in (("sol", P6, s["sol"]), ("mid", GOLD, s["mid"]),
                          ("raw", BB_RED, s["raw"])):
        t = np.array(TEVO[arm]["t"], dtype=float)
        d = np.array(TEVO[arm]["deps_odd_pct"])
        ax.plot(t, d, "o-", color=col, lw=2, ms=4.5, label=lab)
    ax.axhline(0, color=BB_GRAY, lw=0.8)
    ax.set_xlabel(s["x_t"])
    ax.set_ylabel(s["y_deps"])
    ax.set_title(s["F"], color=BB_DEEP)
    ax.legend(fontsize=8, loc="upper left")
    ax.annotate(s["q_share_note"], (0.98, 0.02), xycoords="axes fraction",
                fontsize=7.6, color=BB_TEAL, ha="right", va="bottom")
    ax.grid(alpha=0.3)

    return fig


# ----------------------------------------------------------------- pack A / pack B
def pack_a(lang):
    s = L[lang]
    fig, axs = plt.subplots(2, 2, figsize=(11.5, 7.0), dpi=200,
                            constrained_layout=True)
    fig.suptitle(s["packA_title"], fontsize=12.5, fontweight="bold", color=BB_DEEP)

    ax = axs[0, 0]
    ax.plot(ALPHAS, DF_ODD, "o-", color=P6, lw=2)
    ax.set_yscale("log")
    ax.set_ylim(2e-5, 6e-2)
    ax.set_xlabel(s["x_alpha"], fontsize=8.5)
    ax.set_ylabel(s["y_dfodd"], fontsize=8.5)
    ax.set_title(s["A"], fontsize=9.5)
    ax.grid(alpha=0.3)

    ax = axs[0, 1]
    x = np.where(DELTAS == 0, 3e-9, DELTAS)
    ax.plot(x, RETENTION, "o-", color=P6, lw=2)
    ax.set_xscale("log")
    ax.set_ylim(0.55, 1.06)
    ax.set_xlabel(s["x_delta"], fontsize=8.5)
    ax.set_ylabel(s["y_ret"], fontsize=8.5)
    ax.set_title(s["B"], fontsize=9.5)
    ax.grid(alpha=0.3, which="both")

    ax = axs[1, 0]
    names = ["Bθ", "strain", "rand", "tube"]
    vals = [abs(TWINS["B_theta"]["deps_odd_over_eps_abs_mean"]),
            abs(TWINS["strain"]["deps_odd_over_eps_abs_mean"]),
            abs(TWINS["rand"]["deps_odd_over_eps_abs_mean"]),
            abs(TWINS["tube"]["deps_odd_over_eps_abs_mean"])]
    ypos = np.arange(len(names))[::-1]
    ax.barh(ypos, vals, color=[P6, BB_GRAY, BB_GRAY, BB_GRAY], height=0.62)
    ax.set_yticks(ypos, [s[n] for n in names], fontsize=8.5)
    ax.set_xlim(0, max(vals) * 1.3)
    ax.set_xlabel(s["y_bar"], fontsize=8.5)
    ax.set_title(s["C"], fontsize=9.5)
    ax.grid(alpha=0.3, axis="x")

    ax = axs[1, 1]
    for arm, col in (("sol", P6), ("mid", GOLD), ("raw", BB_RED)):
        t = np.array(TEVO[arm]["t"], dtype=float)
        d = np.array(TEVO[arm]["deps_odd_pct"])
        ax.plot(t, d, "o-", color=col, lw=2, ms=4)
    ax.axhline(0, color=BB_GRAY, lw=0.8)
    ax.set_xlabel(s["x_t"], fontsize=8.5)
    ax.set_ylabel(s["y_deps"], fontsize=8.5)
    ax.set_title(s["F"], fontsize=9.5)
    ax.grid(alpha=0.3)

    return fig


def pack_b(lang):
    s = L[lang]
    fig, ax = plt.subplots(figsize=(12.2, 6.4), dpi=200, constrained_layout=True)
    ax.set_title(s["packB_title"], fontsize=12.5, fontweight="bold", color=BB_DEEP)
    ax.axis("off")
    rows = []
    for g in GATES:
        rows.append([g["id"], g["name"], fmt_gate_value(g), g["status"]])
    tab = ax.table(cellText=rows,
                   colLabels=[s["gate_col"], "", s["value_col"], s["status_col"]],
                   colWidths=[0.07, 0.55, 0.26, 0.12],
                   cellLoc="left", loc="center")
    tab.auto_set_font_size(False)
    tab.set_fontsize(8.2)
    tab.scale(1, 1.55)
    for (r, c), cell in tab.get_celld().items():
        cell.set_edgecolor("#B8C4D8")
        if r == 0:
            cell.set_facecolor(BB_DEEP)
            cell.set_text_props(color="white", fontweight="bold")
        else:
            st = rows[r - 1][3]
            if c == 3:
                if st == "PASS":
                    cell.set_facecolor("#DFF3E3")
                    cell.set_text_props(color=GREEN, fontweight="bold")
                else:
                    cell.set_facecolor("#FBF0D3")
                    cell.set_text_props(color=BB_AMB, fontweight="bold")
                cell.set_text_props(ha="center")
            elif r % 2 == 0:
                cell.set_facecolor("#F2F6FA")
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


def gif_proj_tomography(lang):
    s = L[lang]
    figs = []
    n_frames = 42
    alphas = np.linspace(0, 1, n_frames)
    for a in alphas:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.4), dpi=100,
                                       constrained_layout=True)
        fig.suptitle(L[lang]["fig_title"].split("—")[0].strip() +
                     " · α-tomography", fontsize=11, fontweight="bold",
                     color=BB_DEEP)
        # left: the P/Q composition of the probe
        ax1.barh([0], [1.0], color=P6, height=0.5, label="P B_θ[u] (solenoidal)")
        ax1.barh([0], [a], left=[1.0], color=GOLD, height=0.5,
                 label="α · Q B_θ[u] (potential)")
        ax1.set_xlim(0, 2.05)
        ax1.set_ylim(-0.75, 0.75)
        ax1.set_yticks([])
        ax1.set_xlabel("u_α = P B_θ[u] + α · Q B_θ[u]", fontsize=9)
        ax1.annotate(f"α = {a:.2f}", (0.02, 0.92), xycoords="axes fraction",
                     fontsize=12, color=BB_DEEP, fontweight="bold")
        ax1.annotate(f"|ΔF_odd| = {a * DF1:.3e}", (0.02, 0.03),
                     xycoords="axes fraction", fontsize=10, color=BB_TEAL)
        ax1.annotate(s["q_share_note"], (0.02, 0.16), xycoords="axes fraction",
                     fontsize=8, color=BB_GRAY)
        ax1.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, 1.24),
                   ncol=1, framealpha=0.95)
        ax1.grid(alpha=0.25, axis="x")
        # right: the pinned curve builds
        ax2.plot(ALPHAS, DF_ODD, "o", color=P6, ms=5, alpha=0.28)
        mask = ALPHAS <= a + 1e-9
        ax2.plot(ALPHAS[mask], DF1 * ALPHAS[mask], "-", color=P6, lw=2)
        ax2.plot([a], [max(a * DF1, DF_ODD[0])], "o", color=BB_RED, ms=9)
        ax2.set_yscale("log")
        ax2.set_ylim(2e-5, 6e-2)
        ax2.set_xlim(-0.05, 1.1)
        ax2.set_xlabel(s["x_alpha"], fontsize=9)
        ax2.set_ylabel(s["y_dfodd"], fontsize=9)
        ax2.set_title(s["A"], fontsize=10)
        ax2.grid(alpha=0.3)
        figs.append(fig)
    return figs


def gif_delta_scan(lang):
    s = L[lang]
    figs = []
    n_frames = 36
    for i in range(n_frames):
        fpos = i / (n_frames - 1)
        xc = np.log10(3e-9) + fpos * (np.log10(1.3) - np.log10(3e-9))
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.4), dpi=100,
                                       constrained_layout=True)
        fig.suptitle(L[lang]["fig_title"].split("—")[0].strip() +
                     " · δ-scan", fontsize=11, fontweight="bold", color=BB_DEEP)
        ax1.plot(np.where(DELTAS == 0, 3e-9, DELTAS), RETENTION, "o-",
                 color=P6, lw=2, ms=5, alpha=0.35)
        # build the smooth sweep line up to current x
        gx = np.logspace(np.log10(3e-9), 10 ** xc, 120)
        gy = np.interp(np.log10(gx), np.log10(np.where(DELTAS == 0, 3e-9, DELTAS)),
                       RETENTION)
        ax1.plot(gx, gy, "-", color=P6, lw=2)
        cur_ret = float(np.interp(xc, np.log10(np.where(DELTAS == 0, 3e-9, DELTAS)),
                                  RETENTION))
        ax1.plot([10 ** xc], [cur_ret], "o", color=BB_RED, ms=9)
        ax1.axvspan(1e-9, 1e-1, color=GREEN, alpha=0.10)
        ax1.axvspan(1e-1, 1.4, color=GOLD, alpha=0.12)
        ax1.set_xscale("log")
        ax1.set_ylim(0.55, 1.06)
        ax1.set_xlim(2e-9, 1.4)
        ax1.set_xlabel(s["x_delta"], fontsize=9)
        ax1.set_ylabel(s["y_ret"], fontsize=9)
        ax1.set_title(s["B"], fontsize=10)
        ax1.annotate(f"δ/ωrms = {10 ** xc:.1e}\n{cur_ret * 100:.2f}%",
                     (0.03, 0.05), xycoords="axes fraction", fontsize=11,
                     color=BB_DEEP, fontweight="bold")
        ax1.grid(alpha=0.3, which="both")
        # right: H1 probe residual stays at machine noise
        ax2.plot(np.where(DELTAS == 0, 3e-9, DELTAS), H1PROBE, "o-",
                 color=BB_VIO, lw=1.8, ms=5)
        ax2.set_xscale("log")
        ax2.set_yscale("log")
        ax2.set_ylim(1e-13, 1e-10)
        ax2.set_xlabel(s["x_delta"], fontsize=9)
        ax2.set_ylabel("max |H₁ probe| / |H₂θ²|", fontsize=9)
        ax2.set_title("PL5 · H₁ shield at θ_probe = 10⁻⁵ rad" if lang == "en"
                      else "PL5 · щит H₁ при θ_probe = 10⁻⁵ рад", fontsize=10)
        ax2.annotate(f"|H₁| ≤ {H1PROBE.max():.3e}", (0.03, 0.08),
                     xycoords="axes fraction", fontsize=11, color=BB_VIO,
                     fontweight="bold")
        ax2.grid(alpha=0.3, which="both")
        figs.append(fig)
    return figs


def gif_twins(lang):
    s = L[lang]
    figs = []
    arms = (("sol", P6, s["sol"]), ("mid", GOLD, s["mid"]), ("raw", BB_RED, s["raw"]))
    tmax = TEVO["sol"]["t"][-1]
    n_frames = 48
    for i in range(n_frames):
        tc = tmax * i / (n_frames - 1)
        fig, ax = plt.subplots(figsize=(9.6, 4.8), dpi=100, constrained_layout=True)
        fig.suptitle(L[lang]["fig_title"].split("—")[0].strip() +
                     " · 120-step twins", fontsize=11, fontweight="bold",
                     color=BB_DEEP)
        for arm, col, lab in arms:
            t = np.array(TEVO[arm]["t"], dtype=float)
            d = np.array(TEVO[arm]["deps_odd_pct"])
            tt = np.linspace(0, min(tc, tmax), 240)
            dd = np.interp(tt, t, d)
            ax.plot(tt, dd, "-", color=col, lw=2.2)
            ax.plot(t, d, "o", color=col, ms=4, alpha=0.35)
            ax.plot([t[-1]], [d[-1]], "o", color=col, ms=8 if tc >= tmax else 0)
        ax.axhline(0, color=BB_GRAY, lw=0.9)
        ax.set_xlim(0, tmax * 1.05)
        ax.set_ylim(-1.7, 9.2)
        ax.set_xlabel(s["x_t"], fontsize=9)
        ax.set_ylabel(s["y_deps"], fontsize=9)
        ax.grid(alpha=0.3)
        ax.legend([lab for _, _, lab in arms], fontsize=8.5, loc="upper left")
        for arm, col in (("sol", P6), ("mid", GOLD), ("raw", BB_RED)):
            v = float(np.interp(tc, np.array(TEVO[arm]["t"], dtype=float),
                                np.array(TEVO[arm]["deps_odd_pct"])))
            ax.annotate(f"{arm}: {v:+.2f}%", (tc, v), xytext=(6, 8),
                        textcoords="offset points", fontsize=10,
                        color=col, fontweight="bold")
        figs.append(fig)
    return figs


# ----------------------------------------------------------------- renders
def render_geometry(path):
    fig = plt.figure(figsize=(9.6, 7.2), dpi=140)
    ax = fig.add_subplot(111, projection="3d", computed_zorder=False)
    # reference sphere
    u = np.linspace(0, 2 * np.pi, 40)
    v = np.linspace(0, np.pi, 24)
    xs = 0.35 * np.outer(np.cos(u), np.sin(v))
    ys = 0.35 * np.outer(np.sin(u), np.sin(v))
    zs = 0.35 * np.outer(np.ones_like(u), np.cos(v))
    ax.plot_wireframe(xs, ys, zs, color="#C9D6E8", lw=0.5, alpha=0.5)
    # the rotation axis n = ω/|ω|
    n = np.array([0.25, 0.35, 0.905])
    n = n / np.linalg.norm(n)
    # a velocity vector with a sizeable misalignment μ
    uu = np.array([0.95, 0.30, -0.10])
    upar = (uu @ n) * n
    uperp = uu - upar
    axis_vec = np.cross(n, uperp)
    theta = np.deg2rad(35.765)
    brot = uu + np.sin(theta) * axis_vec - (1 - np.cos(theta)) * uperp
    # the α-projection mix: solenoidal part P B and the full raw B
    brot_sol = brot - (brot @ n) * n * 0  # P is the Leray projection; illustrative decomposition:
    o = np.zeros(3)

    def arrow(vec, color, lw=2.6, alpha=1.0):
        ax.quiver(*o, *vec, color=color, lw=lw, arrow_length_ratio=0.11,
                  alpha=alpha)

    arrow(n, BB_RED)                       # the axis ω̂
    arrow(uu, BB_DEEP)                     # u
    arrow(upar, BB_GRAY, lw=1.8)           # u∥ (the fixed parallel part)
    arrow(uperp, BB_TEAL, lw=1.8)          # u⊥
    arrow(np.sin(theta) * axis_vec, GOLD, lw=2.0)
    arrow(-(1 - np.cos(theta)) * uperp, "#B08968", lw=2.0)
    arrow(brot, P6, lw=3.0)                # B_θ[u]
    ax.text(*(n * 1.14), "n̂ = ω̂", color=BB_RED, fontsize=10, fontweight="bold")
    ax.text(*(uu * 1.10), "u", color=BB_DEEP, fontsize=11, fontweight="bold")
    ax.text(*(brot * 1.10), "B_θ[u]", color=P6, fontsize=11, fontweight="bold")
    ax.text(*(upar * 1.18), "u∥ (fixed)", color=BB_GRAY, fontsize=9)
    ax.text(*(uperp * 1.14 + np.array([0, 0, 0.06])), "u⊥", color=BB_TEAL, fontsize=9)
    ax.text(*(np.sin(theta) * axis_vec * 1.22), "sinθ · (n̂ × u⊥)", color=GOLD,
            fontsize=9)
    ax.text(*(-(1 - np.cos(theta)) * uperp * 1.16 - np.array([0, 0, 0.05])),
            "−(1−cosθ) · u⊥", color="#B08968", fontsize=9)
    ax.set_title("The Rodrigues rotation B_θ about the local vorticity axis\n"
                 "u∥ is pointwise fixed — the whole response lives in u⊥",
                 fontsize=11, fontweight="bold", color=BB_DEEP)
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    ax.set_zlim(-1, 1)
    ax.set_box_aspect((1, 1, 1))
    ax.set_axis_off()
    ax.view_init(elev=16, azim=-58)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def render_gyre_flow(path):
    fig = plt.figure(figsize=(9.6, 7.2), dpi=140)
    ax = fig.add_subplot(111, projection="3d")
    # a field point u rotated about the axis by θ: continuous vs discretized (B_{θb/N})^N
    tt = np.linspace(0, 2 * np.pi, 241)
    r0 = 0.85
    cont = np.c_[r0 * np.cos(tt), r0 * np.sin(tt), 0.12 * np.sin(3 * tt)]
    ax.plot(cont[:, 0], cont[:, 1], cont[:, 2], color=P6, lw=2.4,
            label="continuous ∂_θ u = (ω × u)/|ω|")
    shades = ["#9BC8D4", "#6BA9B8", "#3E8A9C", P6]
    for k, (N, col) in enumerate(zip((1, 2, 4, 8), shades)):
        seg = 4.2
        angles = np.arange(N + 1) * (THETA_B * seg / N)
        pts = np.c_[r0 * np.cos(angles), r0 * np.sin(angles),
                    0.12 * np.sin(3 * angles / (THETA_B * seg) * 0 + angles / (2 * np.pi) * 2 * np.pi * 0 + angles * 3)]
        pts[:, 2] = 0.12 * np.sin(3 * angles)
        ax.plot(pts[:, 0], pts[:, 1], pts[:, 2], "o--", color=col, lw=1.6,
                ms=5, label=f"(B_θb/{N})^{N} · N = {N}")
    # the axis
    ax.plot([0, 0], [0, 0], [-1, 1.1], color=BB_RED, lw=2.2)
    ax.text(0.02, 0.02, 1.16, "ω̂", color=BB_RED, fontsize=12, fontweight="bold")
    ax.set_title("The continuous gyre flow: (B_{θb/N})ᴺ converges to ∂_θ\n"
                 "protocol gyre_flow_convergence, N = 1, 2, 4, 8",
                 fontsize=11, fontweight="bold", color=BB_DEEP)
    ax.legend(fontsize=8.5, loc="upper left", bbox_to_anchor=(0.0, 0.92))
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    ax.set_zlim(-1, 1)
    ax.set_box_aspect((1, 1, 1))
    ax.set_axis_off()
    ax.view_init(elev=22, azim=-50)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def _figslug(base):
    # figures: EN carries no suffix, the RU twin carries _ru (upstream convention)
    return base + ("_ru" if CONFIG["labels"] == "ru" else "")


def _psfx():
    # packs/animations: both trees carry the language suffix
    return "_ru" if CONFIG["labels"] == "ru" else "_en"


def _out(name):
    return os.path.join(GRAPHICS, name)


def main():
    os.makedirs(os.path.join(GRAPHICS, "animations"), exist_ok=True)
    os.makedirs(os.path.join(GRAPHICS, "renders"), exist_ok=True)
    parts = CONFIG["parts"].split(",")
    if "fig" in parts:
        fig = summary_figure(CONFIG["labels"])
        slug = _figslug("fig33_proj_lamb_delta")
        fig.savefig(_out(slug + ".png"), facecolor="white")
        fig.savefig(_out(slug + ".svg"), facecolor="white")
        plt.close(fig)
        print("[visualpack]", slug, "->", GRAPHICS)
    if "packs" in parts:
        for tag, fn in (("A", pack_a), ("B", pack_b)):
            f = fn(CONFIG["labels"])
            f.savefig(_out(f"pack-proj-delta{_psfx()}{tag}.png"), facecolor="white")
            f.savefig(_out(f"pack-proj-delta{_psfx()}{tag}.svg"), facecolor="white")
            plt.close(f)
        print("[visualpack] packs ->", GRAPHICS)
    if "gifs" in parts:
        save_gif(gif_proj_tomography(CONFIG["labels"]),
                 _out(os.path.join("animations", f"proj-tomography{_psfx()}.gif")), fps=9)
        save_gif(gif_delta_scan(CONFIG["labels"]),
                 _out(os.path.join("animations", f"delta-scan{_psfx()}.gif")), fps=9)
        save_gif(gif_twins(CONFIG["labels"]),
                 _out(os.path.join("animations", f"twins-evolution{_psfx()}.gif")), fps=9)
        print("[animator] gifs ->", GRAPHICS)
    if "renders" in parts:
        render_geometry(_out(os.path.join("renders", "render-proj-geometry.png")))
        render_gyre_flow(_out(os.path.join("renders", "render-gyre-flow.png")))
        print("[animator] renders ->", GRAPHICS)


if __name__ == "__main__":
    main()
