# =========================================================================
#  PHASE-GYRE ATLAS · forge edition of B·BRIDGE study No.29 (upstream P29)
#  Editorial restructuring only: this figure generator reads the plate's
#  pinned protocol and writes the plate's figures (EN + RU variants).
#  Drawing code, palette and labels are the upstream forge, unchanged.
# =========================================================================
"""make_fig29.py - the figures of Research No. 29, the 3-D torsion channel.
Reads plates/plate-02-frenet-torsion/protocol/frenet-torsion.protocol.json and writes plates/plate-02-frenet-torsion/figures/fig-plate02-frenet-torsiontorsion_track.{png,svg}
(EN) and plates/plate-02-frenet-torsion/figures/ru/fig-plate02-frenet-torsiontorsion_track.{png,svg} (RU). Deterministic: the
helix geometry is recomputed from the same module; no new measured numbers."""
from __future__ import annotations

import json
import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
# -- Phase-Gyre Atlas path bridge ----------------------------------------
# Reads the plate's pinned protocol, writes the plate's figures:
#   EN -> plates/plate-02-frenet-torsion/figures/    RU -> plates/plate-02-frenet-torsion/figures/ru/
_ATLAS_DIR = os.path.dirname(HERE)
PLATE_DIR = os.path.join(_ATLAS_DIR, "plates", "plate-02-frenet-torsion")
ROOT = _ATLAS_DIR  # legacy name kept so any stray reference stays harmless
import importlib.util as _ilu

_spec = _ilu.spec_from_file_location("r29", os.path.join(HERE, "29_torsion_track.py"))
r29 = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(r29)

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

PROTO = json.load(open(os.path.join(PLATE_DIR, "protocol", "frenet-torsion.protocol.json")))
THETA_B = PROTO["device"]["theta_b"]
RECS = {r["name"]: r for r in PROTO["curves"]}


def _helix():
    ref = r29.st.Curve(*r29.st.CURVES[0], scale_ref=1.0)
    return r29.Helix("helix_R1_h05", 1.0, 0.5, 4, ref.arclen)


def build(lang):
    L = {
        "en": dict(
            title="B·BRIDGE — Research No.29: the 3-D torsion channel",
            a="A · The helix and its Frenet frame {T, N, B}",
            b="B · Field-level phase advance relative to the Frenet frame",
            c="C · Packet holonomy: drift vs offset",
            d="D · Tilt channel: leak law on the helix",
            x3="s = sin θ", y3="leak / (s·a·sin ε)",
            xc="offset Δθ (rad)", yc="drift (quiver radii)",
            gate="gate 1.0", gateb="gate 1e-10",
            one="law = 1", band="8 % band",
            thb="θ_b",
            note=("protocol p29y: 4 curves × 5 angles, 7/7 gates pass. "
                  "The b-rotation tracks the Frenet frame exactly on every "
                  "curve; the packet holonomy is bounded and the only leak "
                  "is the axis tilt."),
            helix="helix", g3="Gerono 3D", b3="Bernoulli 3D", gp="Gerono planar",
            t="T", n="N", bb="B",
        ),
        "ru": dict(
            title="B·BRIDGE — Исследование №29: трёхмерный канал кручения",
            a="A · Спираль и её рама Френе {T, N, B}",
            b="B · Фазовый сдвиг на уровне поля относительно рамы Френе",
            c="C · Голономия пакета: дрейф vs смещение",
            d="D · Канал наклона: закон утечки на спирали",
            x3="s = sin θ", y3="утечка / (s·a·sin ε)",
            xc="смещение Δθ (рад)", yc="дрейф (радиусы дрожания)",
            gate="порог 1.0", gateb="порог 1e-10",
            one="закон = 1", band="полоса 8 %",
            thb="θ_b",
            note=("протокол p29y: 4 кривые × 5 углов, 7/7 ворот пройдено. "
                  "Поворот b точно следует раме Френе на каждой кривой; "
                  "голономия пакета ограничена, единственная утечка — наклон оси."),
            helix="спираль", g3="Жероро 3D", b3="Бернулли 3D", gp="Жероро планарная",
            t="T", n="N", bb="B",
        ),
    }[lang]

    fig = plt.figure(figsize=(10.4, 7.4), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.0])

    # --- A: the helix and the Frenet frame
    ax = fig.add_subplot(gs[0, 0], projection="3d")
    hx = _helix()
    n_show = hx.m // 2  # first two turns
    P = hx.points[:n_show]
    ax.plot(P[:, 0], P[:, 1], P[:, 2], color=BB_DEEP, lw=1.0)
    idx = [0, n_show // 5, 2 * n_show // 5, 3 * n_show // 5, 4 * n_show // 5]
    scale = 0.55
    for i, col, lab in ((0, BB_TEAL, L["t"]), (1, BB_VIO, L["n"]), (2, BB_AMB, L["bb"])):
        vec = (hx.tangent if i == 0 else hx.normal if i == 1 else hx.binormal)
        xs = np.array([hx.points[j, 0] for j in idx])
        ys = np.array([hx.points[j, 1] for j in idx])
        zs = np.array([hx.points[j, 2] for j in idx])
        us = np.array([vec[j, 0] for j in idx]) * scale
        vs = np.array([vec[j, 1] for j in idx]) * scale
        ws = np.array([vec[j, 2] for j in idx]) * scale
        ax.quiver(xs, ys, zs, us, vs, ws, color=col, lw=1.4,
                  arrow_length_ratio=0.22)
        ax.plot([], [], [], color=col, lw=1.4, label=lab)
    ax.set_xlim(-1.25, 1.25); ax.set_ylim(-1.25, 1.25); ax.set_zlim(0, 2 * math.pi * hx.h * 2 + 0.3)
    ax.set_box_aspect((1, 1, 2.2))
    ax.set_xticks([-1, 0, 1]); ax.set_yticks([-1, 0, 1]); ax.set_zticks([0, 3, 6])
    ax.tick_params(labelsize=6.8, pad=0)
    ax.set_title(L["a"], fontsize=9.0, pad=2)
    ax.legend(fontsize=7.0, frameon=False, loc="upper left",
              bbox_to_anchor=(0.02, 0.98))

    # --- B: the field-level phase deviation
    ax = fig.add_subplot(gs[0, 1])
    names = ["helix_R1_h05", "gerono_3d", "bernoulli_3d", "gerono_planar"]
    labels = [L["helix"], L["g3"], L["b3"], L["gp"]]
    vals = [RECS[n]["field"]["phase"] for n in names]
    cols = [BB_TEAL, BB_VIO, BB_AMB, BB_DEEP]
    x = np.arange(len(names))
    ax.bar(x, vals, color=cols, width=0.62, alpha=0.88)
    ax.set_yscale("log")
    ax.set_ylim(1e-18, 1e-9)
    ax.axhline(1e-10, color=BB_RED, lw=1.1, ls=":")
    ax.text(0.05, 1.6e-10, L["gateb"], color=BB_RED, fontsize=7.4)
    for xi, v in zip(x, vals):
        ax.text(xi, v * 2.2, "%.1e" % v, ha="center", va="bottom", fontsize=7.0)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=7.4)
    ax.set_ylabel("max |Δψ − θ| (rad)")
    ax.set_title(L["b"], fontsize=9.0, pad=6)

    # --- C: packet drift vs offset
    ax = fig.add_subplot(gs[1, 0])
    dths = np.array([0.05, 0.20, 0.50])
    for name, col, lab in (("helix_R1_h05", BB_TEAL, L["helix"]),
                           ("gerono_3d", BB_VIO, L["g3"]),
                           ("bernoulli_3d", BB_AMB, L["b3"]),
                           ("gerono_planar", BB_DEEP, L["gp"])):
        rec = RECS[name]
        ys = [rec["packet"]["offset_env_ratio"]["%.2f" % d] for d in dths]
        ax.plot(dths, ys, "o-", color=col, ms=3.8, lw=1.1, label=lab)
        H = rec["packet"]["holonomy_H"]
        grid = np.linspace(0.0, 0.55, 100)
        ax.plot(grid, H * np.sin(grid), color=col, lw=0.7, ls="--", alpha=0.5)
    ax.axvline(THETA_B, color=BB_AMB, lw=1.1)
    ax.text(0.075, 0.55, L["thb"], color=BB_AMB, fontsize=8)
    ax.axhline(1.0, color=BB_RED, lw=1.0, ls=":")
    ax.text(0.31, 1.02, L["gate"], color=BB_RED, fontsize=7.2)
    ax.set_xlabel(L["xc"]); ax.set_ylabel(L["yc"])
    ax.set_title(L["c"], fontsize=9.0, pad=6)
    ax.legend(fontsize=7.0, frameon=False, loc="lower right", ncol=2)

    # --- D: the tilt leak law on the helix
    ax = fig.add_subplot(gs[1, 1])
    grid = RECS["helix_R1_h05"]["tilt"]["leak_grid"]
    ss = sorted({float(k.split("_")[0][1:]) for k in grid})
    for e_t, col in ((0.05, BB_TEAL), (0.10, BB_AMB)):
        xs, ys = [], []
        for s_t in ss:
            key = "s%.3f_e%.2f" % (s_t, e_t)
            if key in grid:
                xs.append(s_t)
                ys.append(grid[key]["shape"])
        ax.plot(xs, ys, "o-", color=col, ms=4.0, lw=1.2,
                label="ε = %.2f" % e_t)
    ax.axhline(1.0, color=BB_GRAY, lw=0.9, ls="--")
    ax.axhspan(0.92, 1.08, color=BB_GRAY, alpha=0.10)
    ax.text(0.04, 1.02, L["one"], fontsize=7.4, color=BB_GRAY)
    ax.text(0.04, 0.925, L["band"], fontsize=7.0, color=BB_GRAY)
    ax.set_xlabel(L["x3"]); ax.set_ylabel(L["y3"])
    ax.set_title(L["d"], fontsize=9.0, pad=6)
    ax.set_ylim(0.90, 1.06)
    ax.legend(fontsize=7.2, frameon=False, loc="lower right")

    fig.get_layout_engine().set(rect=(0, 0.085, 1, 0.90))
    fig.suptitle(L["title"], fontsize=11.8, color=BB_DEEP, fontweight="bold")
    fig.text(0.5, 0.018, L["note"], ha="center", va="bottom",
             fontsize=7.2, color=BB_GRAY, wrap=True)

    out_dir = os.path.join(PLATE_DIR, "figures", "ru") if lang == "ru" else os.path.join(PLATE_DIR, "figures")
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, "fig-plate02-frenet-torsion")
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
