"""make_fig26.py - the figures of the lemniscate track audit (Research
No. 26). Reads the pinned protocol data/p26x_lemniscate_track.json and
writes assets/fig26_*.{png,svg} (EN) and assets/ru/fig26_*.{png,svg} (RU).
Deterministic: the geometry is recomputed from the same curve module."""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from importlib import util as _ilu

_spec = _ilu.spec_from_file_location("st26", os.path.join(HERE, "26_lemniscate_track.py"))
st = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(st)

BB_DEEP = "#16324F"
BB_TEAL = "#0E6E6E"
BB_AMB = "#8A4B08"
BB_VIO = "#54318C"
BB_GRAY = "#555555"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.edgecolor": BB_GRAY,
    "axes.labelcolor": BB_DEEP,
    "text.color": BB_DEEP,
    "xtick.color": BB_GRAY, "ytick.color": BB_GRAY,
    "axes.titlesize": 10.5, "axes.titleweight": "bold",
})

PROTO = json.load(open(os.path.join(ROOT, "data", "p26x_lemniscate_track.json")))
THETA_B = st.THETA_B


def gallery(lang):
    RU_NAMES = {
        "bernoulli_a10": "Бернулли, a = 1.0 (каноническая)",
        "bernoulli_a06": "Бернулли, a = 0.6",
        "bernoulli_a15": "Бернулли, a = 1.5",
        "gerono": "Лемниската Жероро",
        "gerono_wide": "Жероро широкая (y × 1.4)",
        "gerono_3d": "Жероро с подъёмом z = 0.35 sin t (пространственная)",
        "bernoulli_3d": "Бернулли с подъёмом z = 0.30 sin t (пространственная)",
        "bernoulli_rot45": "Бернулли a = 1, повёрнутая на 45°",
        "circle_ctrl": "окружность (контроль)",
    }
    L = {
        "en": dict(title="The wave device on the lemniscates (the b-correction rides every track)",
                   sub="tube ±w (gray), helix quiver ±a/ω (teal), the uncorrected wave (thin)",
                   circle="circle (control)"),
        "ru": dict(title="Устройство волны на лемнискатах (поправка b едет по каждому треку)",
                   sub="труба ±w (серая), спиральное дрожание ±a/ω (бирюза), неисправленная волна (тонкая)",
                   circle="окружность (контроль)"),
    }[lang]
    fig, axes = plt.subplots(3, 3, figsize=(8.6, 8.9), constrained_layout=True)
    ref = st.Curve(*st.CURVES[0], scale_ref=1.0)
    for ax, (name, kind, fn) in zip(axes.flat, st.CURVES):
        cv = st.Curve(name, kind, fn, scale_ref=ref.arclen)
        pts = cv.points
        T, N = cv.tangent, cv.normal
        # the wave: helix quiver band at tau = 0
        psi = cv.k * cv.cum[:-1] + st.CHI0 + THETA_B
        wob = cv.a / cv.omega * np.cos(psi)
        band_hi = pts + wob[:, None] * N + cv.w * N
        band_lo = pts - wob[:, None] * N - cv.w * N
        for lo, hi, col, lw, al in ((pts - cv.w * N, pts + cv.w * N, BB_GRAY, 0.8, 0.35),
                                    (band_lo, band_hi, BB_TEAL, 1.3, 0.9)):
            poly = np.concatenate([lo, hi[::-1]], axis=0)
            ax.fill(poly[:, 0], poly[:, 1], color=col, alpha=al * 0.45, lw=0)
            ax.plot(lo[:, 0], lo[:, 1], color=col, lw=lw * 0.5, alpha=al)
            ax.plot(hi[:, 0], hi[:, 1], color=col, lw=lw * 0.5, alpha=al)
        ax.plot(pts[:, 0], pts[:, 1], color=BB_DEEP, lw=1.0)
        lim = 1.35 * max(np.abs(pts[:, :2]).max(), cv.w * 3)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        label = (RU_NAMES.get(name, kind) if lang == "ru"
                 else (L["circle"] if name.startswith("circle") else kind))
        for spine in ax.spines.values():
            spine.set_color(BB_GRAY); spine.set_linewidth(0.5)
        ax.set_title(label, fontsize=8.2, color=BB_DEEP, pad=3)
    fig.suptitle(L["title"], fontsize=11.5, color=BB_DEEP, fontweight="bold")
    fig.text(0.5, 0.005, L["sub"], ha="center", fontsize=8, color=BB_GRAY)
    return fig


def laws(lang):
    L = {
        "en": dict(a="Drift vs offset: the holonomy law",
                   b="Jitter: bounded, no walk-off",
                   c="Tilt channel: leak & shrink",
                   x1="offset Δθ (rad)", y1="drift (quiver radii)",
                   y2="max drift (quiver radii)",
                   x3="s = sin θ", y3="leak / (s·a·sin ε)",
                   fit="H·sin(Δθ) fits", thb="θ_b", bound="gate bound 0.30",
                   half="first half", full="full run", one="law = 1",
                   note="protocol p26x: 9 curves (8 lemniscates + circle control), 14/14 gates pass; θ_b drift ≤ 0.16 quiver = 0.13 tube"),
        "ru": dict(a="Дрейф vs смещение: закон голономии",
                   b="Дрожание: ограничено, без расползания",
                   c="Канал наклона: утечка и сжатие",
                   x1="смещение Δθ (рад)", y1="дрейф (радиусы дрожания)",
                   y2="макс. дрейф (радиусы дрожания)",
                   x3="s = sin θ", y3="утечка / (s·a·sin ε)",
                   fit="фит H·sin(Δθ)", thb="θ_b", bound="граница ворот 0.30",
                   half="первая половина", full="полный прогон", one="закон = 1",
                   note="протокол p26x: 9 кривых (8 лемнискат + окружность), 14/14 ворот пройдено; дрейф при θ_b ≤ 0.16 дрожания = 0.13 трубы"),
    }[lang]
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.9), constrained_layout=True)
    fig.get_layout_engine().set(rect=(0, 0.045, 1, 0.9))
    curves = PROTO["curves"]

    # --- panel A: the holonomy law
    ax = axes[0]
    dths = np.array([0.05, 0.2, 0.5])
    for cv_data, col in zip(curves, plt.cm.viridis(np.linspace(0.05, 0.85, len(curves)))):
        ys = [cv_data["offset_env_ratio"]["0.05"], cv_data["offset_env_ratio"]["0.20"],
              cv_data["offset_env_ratio"]["0.50"]]
        H = cv_data["holonomy_H"]
        ax.plot(dths, ys, "o-", color=col, ms=3.5, lw=1.0, alpha=0.85)
        grid = np.linspace(0.0, 0.55, 100)
        ax.plot(grid, H * np.sin(grid), color=col, lw=0.7, alpha=0.45, ls="--")
    ax.axvline(THETA_B, color=BB_AMB, lw=1.2)
    ax.text(THETA_B * 1.15, ax.get_ylim()[1] * 0.92, L["thb"], color=BB_AMB, fontsize=9)
    ax.set_xlabel(L["x1"]); ax.set_ylabel(L["y1"])
    ax.set_title(L["a"], fontsize=9.0, pad=6)
    ax.text(0.32, 0.06, L["fit"], transform=ax.transAxes, fontsize=8, color=BB_GRAY, style="italic")

    # --- panel B: jitter boundedness
    ax = axes[1]
    sigmas = [0.02, 0.05, 0.1, 0.2]
    full = [max(c["jitter_env_ratio"]["%.2f" % s] for c in curves) for s in sigmas]
    half = [max(c["jitter_env_ratio_half"]["%.2f" % s] for c in curves) for s in sigmas]
    ax.plot(sigmas, full, "o-", color=BB_DEEP, lw=1.4, label=L["full"])
    ax.plot(sigmas, half, "s--", color=BB_TEAL, lw=1.2, label=L["half"])
    ax.axhline(0.30, color=BB_AMB, lw=1.1, ls=":")
    ax.text(0.11, 0.273, L["bound"], color=BB_AMB, fontsize=8)
    ax.set_xlabel("σ (rad)"); ax.set_ylabel(L["y2"])
    ax.set_title(L["b"], fontsize=9.0, pad=6)
    ax.legend(fontsize=8, frameon=False, loc="lower right")

    # --- panel C: the tilt channel (canonical curve)
    ax = axes[2]
    cv0 = curves[0]
    keys = sorted(cv0["tilt_leak"]["grid"].keys())
    ss = sorted({float(k.split("_")[0][1:]) for k in keys})
    for e_t, col in ((0.02, BB_TEAL), (0.05, BB_VIO), (0.1, BB_AMB)):
        xs, ys = [], []
        for s_t in ss:
            g = cv0["tilt_leak"]["grid"]["s%.3f_e%.2f" % (s_t, e_t)]
            xs.append(s_t)
            ys.append(g["shape"])
        ax.plot(xs, ys, "o-", color=col, ms=4, lw=1.2, label="ε = %.2f" % e_t)
    ax.axhline(1.0, color=BB_GRAY, lw=0.9, ls="--")
    ax.text(0.05, 1.035, L["one"], fontsize=8, color=BB_GRAY)
    ax2 = ax.twinx()
    grid = sorted(cv0["tilt_quiver_law_field"]["grid"].keys())
    qxs = [float(k.split("_")[0][1:]) for k in grid if k.endswith("_e0.05")]
    qys = [abs(cv0["tilt_quiver_law_field"]["grid"][k]) for k in grid if k.endswith("_e0.05")]
    ax2.plot(qxs, qys, "^--", color=BB_GRAY, ms=4, lw=1.0, alpha=0.8)
    ax2.set_ylabel("|Δq⊥/q⊥| (shrink)", color=BB_GRAY, fontsize=8.5)
    ax2.tick_params(axis="y", colors=BB_GRAY)
    ax.set_xlabel(L["x3"]); ax.set_ylabel(L["y3"])
    ax.set_title(L["c"], fontsize=9.0, pad=6)
    ax.set_ylim(0.90, 1.06)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")

    if lang == "en":
        fig.suptitle("B·BRIDGE — Research No.26: the lemniscate track audit",
                     fontsize=11.5, color=BB_DEEP, fontweight="bold")
    else:
        fig.suptitle("B·BRIDGE — Исследование №26: лемнискатный аудит трека",
                     fontsize=11.5, color=BB_DEEP, fontweight="bold")
    fig.text(0.5, 0.008, L["note"], ha="center", fontsize=7.8, color=BB_GRAY)
    return fig


def main():
    for lang in ("en", "ru"):
        f1 = gallery(lang)
        out_dir = os.path.join(ROOT, "assets") if lang == "en" else os.path.join(ROOT, "assets", "ru")
        os.makedirs(out_dir, exist_ok=True)
        for ext in ("png", "svg"):
            f1.savefig(os.path.join(out_dir, "fig26_lemniscate_gallery.%s" % ext), dpi=160)
        plt.close(f1)
        f2 = laws(lang)
        for ext in ("png", "svg"):
            f2.savefig(os.path.join(out_dir, "fig26_lemniscate_track.%s" % ext), dpi=160)
        plt.close(f2)
        print("fig26 [%s] written" % lang)


if __name__ == "__main__":
    main()
