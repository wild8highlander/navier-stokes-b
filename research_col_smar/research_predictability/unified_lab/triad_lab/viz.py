# -*- coding: utf-8 -*-
"""triad_lab.viz -- демонстрация: снимки на 850/500/250 -> детектор -> стопка -> цепочка -> рисунок."""
from __future__ import annotations

import math

import numpy as np

from . import chain, detect
from .gates import _demo_stack
from .stack import Level, VerticalStack
from .state import Breathing


def demo(png_path: str = "tower.png", verbose: bool = True):
    truth = _demo_stack()
    dx, cells_per_unit = 0.04, 25.0
    levels = []
    for L in truth.levels:                         # 1) синтетический снимок на каждом уровне
        xy = L.state.xy + np.array([3.2, 2.6])
        snap = detect.synthetic_snapshot(xy, L.state.gamma, shape=(160, 160), dx=dx,
                                         blob=3.0, level_hpa=L.state.level_hpa)
        res = detect.detect_triad(snap)             # 2) снимок -> триада
        assert res.ok, res.reason
        st = res.state
        st.xy = st.xy - np.array([3.2, 2.6])
        levels.append(Level(st, L.breathing))       # 3) качка ОБЪЯВЛЕНА (из снимка её не взять)
    stack = VerticalStack(levels)
    rows = stack.chain(sigma_a_rel=0.03)
    if verbose:
        print("уровень  a      G_tot   deficit  знаки  w0      K       w_eff   статус      интервал w_eff (фаза неизв.)")
        for L, r in zip(stack.levels, rows):
            lo, hi, ill = chain.omega_eff_range(L.state, L.breathing)
            print(f"{L.state.level_hpa:5.0f}    {L.state.a:.3f}  {L.state.gamma_tot:.3f}   {L.state.deficit:.3f}    "
                  f"{L.state.sign_pattern}   {r.omega0:.4f}  {r.K:.4f}  {r.omega_eff:.4f}  {r.status:10s}  "
                  f"[{lo:.3f}; {hi:.3f}]{' ill' if ill else ''}")
        print("\nкручение и наклон между соседними уровнями (PROVISIONAL):")
        for t in stack.twist_and_tilt(0.03):
            print(f"  {t['from_hpa']:.0f}->{t['to_hpa']:.0f} гПа: dw/dlnp = {t['twist_dw_dlnp']:+.4f}; наклон = {t['tilt_len']:.3f}")
        print(f"\nплавность: {stack.smoothness(64)}")
    _plot(stack, png_path)
    if verbose:
        print(f"\nрисунок: {png_path}")
    return stack


def _plot(stack: VerticalStack, path: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import cm
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fine = stack.fine(40)
    Ks = [chain.evaluate(L.state, L.breathing).K for L in fine]
    norm = matplotlib.colors.Normalize(min(Ks), max(Ks))
    z = [math.log(stack.p.max() / L.state.level_hpa) for L in fine]
    fig = plt.figure(figsize=(11, 5.2))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    for L, zz, k in zip(fine, z, Ks):
        xy = L.state.xy
        ax.add_collection3d(Poly3DCollection([[(x, y, zz) for x, y in xy]], facecolor=cm.viridis(norm(k)),
                                             edgecolor="k", linewidths=0.4, alpha=0.55))
    for L in stack.levels:
        zz = math.log(stack.p.max() / L.state.level_hpa)
        for (x, y), g in zip(L.state.xy, L.state.gamma):
            ax.scatter([x], [y], [zz], c="tab:red" if g > 0 else "tab:blue", s=22, depthshade=False)
        ax.text(L.state.xy[:, 0].max() + 0.1, L.state.xy[:, 1].mean(), zz, f"{L.state.level_hpa:.0f} гПа", fontsize=8)
    allxy = np.vstack([L.state.xy for L in fine])
    ax.set_xlim(allxy[:, 0].min() - .2, allxy[:, 0].max() + .6)
    ax.set_ylim(allxy[:, 1].min() - .2, allxy[:, 1].max() + .2)
    ax.set_zlim(0, max(z) * 1.02)
    ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel("ln(p0/p)")
    ax.set_title("стопка триад (цвет = поправка K); красные + / синие - ", fontsize=10)
    ax.view_init(22, -62)
    ax2 = fig.add_subplot(1, 2, 2)
    p = [L.state.level_hpa for L in fine]
    w0 = [chain.evaluate(L.state, L.breathing).omega0 for L in fine]
    we = [chain.evaluate(L.state, L.breathing).omega_eff for L in fine]
    ax2.plot(w0, p, label="w0 = G/(2 pi a^2)")
    ax2.plot(we, p, label="w_eff = w0 * K")
    ax2.invert_yaxis(); ax2.set_yscale("log"); ax2.set_ylabel("p, гПа"); ax2.set_xlabel("скорость вращения")
    ax2.legend(); ax2.set_title("поправка на качку по высоте", fontsize=10); ax2.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)
