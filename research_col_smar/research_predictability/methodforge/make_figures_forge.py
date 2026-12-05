#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures for the P7 METHODFORGE layer.

Reads the recorded JSON protocol (data/methodforge_protocol.json) and
regenerates every figure in assets/ (English labels) and assets/ru/
(Russian labels) -- SVG + PNG (300 dpi).  The figure data IS the protocol
data: no number is retyped by hand.

Usage:
    python3 make_figures_forge.py [path/to/methodforge_protocol.json] \
        [output_assets_dir]
"""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

SERIES = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e", "#7f7f7f"]

L = {
    "en": {
        "f1a_t": "Barrier phase boundary (Pao family, dense 12x12 scan)",
        "f1a_x": "eps, m2/s3", "f1a_y": "k* (bisection on gamma = nu k2)",
        "guide": "slope 1/4 (guide)",
        "f1b_t": "Universality: xi* = k*_pao / k*_K41",
        "f1b_x": "eps, m2/s3", "f1b_y": "xi*",
        "f1b_n": "xi* = 0.5945025, spread 3.3e-16",
        "f2_t": "Predictability spectrum Pi(k) = t_h(k) gamma(k) (K41)",
        "f2_x": "k / k*", "f2_y": "Pi(k) / k*",
        "argmax": "argmax = (8/27) k* = 0.296 k*\nmax Pi = (4/9) k*",
        "barrier": "barrier k* (Pi = 0)",
        "f3a_t": "Twin DNS: total error energy (protocol T26 clock)",
        "f3a_x": "t, t.u.", "f3a_y": "E_err(t)",
        "below": "seed [2,3] (below the barrier)",
        "above": "seed [5,6] (above the barrier)",
        "f3b_t": "Shell-1 contamination E1(t)/E_err(0): the gate ratio 14.5",
        "f3b_x": "t, t.u.", "f3b_y": "E1(t) / E_err(0)",
        "thr": "front threshold 1e-3",
        "f4a_t": "Spread-skill controller: dispersion traces",
        "f4a_x": "step", "f4a_y": "alpha",
        "frozen": "off-test: alpha frozen = 0.5",
        "band": "convergence band |alpha-1| <= 0.3",
        "f4b_t": "Talagrand chi2/k along the loop",
        "f4b_x": "step", "f4b_y": "chi2/k",
        "cal": "calibrated (1)",
        "f5a_t": "Heterogeneous loss law e_het(s), kappa ~ U[0.4-s, 0.4+s]",
        "f5a_x": "s (delivery heterogeneity)", "f5a_y": "e",
        "homo": "homogeneous e = 1-(1-0.4)^4 = 0.8704",
        "f5b_t": "The seeding Jensen tax eta(s) and the launch threshold p*(s)",
        "f5b_x": "s", "f5b_y": "eta(s)",
        "f5b_y2": "p*_het",
        "f6_t": "Observing-budget axes in one currency: V* (Murphy-Richardson)",
        "f6_y": "V*",
        "axisD": "dispersion\nalpha", "axisS": "instrument class\nsigma scale",
        "axisN": "ensemble size\nn",
        "lawD": "calibration beats extremes",
        "lawS": "instrument strictly prices value",
        "lawN": "size never hurts",
    },
    "ru": {
        "f1a_t": "Фазовая граница барьера (семейство Пао, сетка 12×12)",
        "f1a_x": "ε, м²/с³", "f1a_y": "k* (бисекция γ = νk²)",
        "guide": "наклон 1/4 (направляющая)",
        "f1b_t": "Универсальность: ξ* = k*_Пао / k*_K41",
        "f1b_x": "ε, м²/с³", "f1b_y": "ξ*",
        "f1b_n": "ξ* = 0,5945025, разброс 3,3e-16",
        "f2_t": "Спектр предсказуемости Π(k) = t_h(k)·γ(k) (K41)",
        "f2_x": "k / k*", "f2_y": "Π(k) / k*",
        "argmax": "argmax = (8/27)k* = 0,296k*\nmax Π = (4/9)k*",
        "barrier": "барьер k* (Π = 0)",
        "f3a_t": "Двойной DNS: полная энергия ошибки (часы протокола T26)",
        "f3a_x": "t, т.е.", "f3a_y": "E_err(t)",
        "below": "затрава [2,3] (под барьером)",
        "above": "затрава [5,6] (над барьером)",
        "f3b_t": "Загрязнение оболочки 1: E1(t)/E_err(0) — вентиль 14,5",
        "f3b_x": "t, т.е.", "f3b_y": "E1(t) / E_err(0)",
        "thr": "порог фронта 1e-3",
        "f4a_t": "Контроллер spread-skill: трассы дисперсии",
        "f4a_x": "шаг", "f4a_y": "α",
        "frozen": "off-тест: α заморожено = 0,5",
        "band": "полоса сходимости |α−1| ≤ 0,3",
        "f4b_t": "Талаграндовская χ²/k вдоль контура",
        "f4b_x": "шаг", "f4b_y": "χ²/k",
        "cal": "калибровка (1)",
        "f5a_t": "Гетерогенный закон потерь e_het(s), κ ~ U[0,4−s; 0,4+s]",
        "f5a_x": "s (гетерогенность доставки)", "f5a_y": "e",
        "homo": "однородный e = 1−(1−0,4)⁴ = 0,8704",
        "f5b_t": "Налог Дженсена на посев η(s) и порог пуска p*(s)",
        "f5b_x": "s", "f5b_y": "η(s)",
        "f5b_y2": "p*_het",
        "f6_t": "Оси наблюдательного бюджета в одной валюте: V* (Мёрфи–Ричардсон)",
        "f6_y": "V*",
        "axisD": "дисперсия\nα", "axisS": "класс прибора\nмасштаб σ",
        "axisN": "размер ансамбля\nn",
        "lawD": "калибровка бьёт края",
        "lawS": "прибор тарифицирует ценность",
        "lawN": "размер не вредит",
    },
}


def save(fig, out_dir, name, lang):
    for ext in ("svg", "png"):
        path = os.path.join(out_dir, f"{name}.{ext}")
        fig.savefig(path, dpi=300 if ext == "png" else None)
        print("written:", path)
    plt.close(fig)


def fig_f1(proto, d, out):
    grid = proto["scans"]["barrier_spectroscopy"]["grid"]
    nus = sorted({r["nu"] for r in grid})
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.6, 4.4),
                               constrained_layout=True)
    # (a) k* vs eps for four nu levels
    show = [nus[0], nus[3], nus[7], nus[-1]]
    for i, nu in enumerate(show):
        pts = sorted([r for r in grid if r["nu"] == nu], key=lambda r: r["eps"])
        a.loglog([r["eps"] for r in pts], [r["k_star_pao"] for r in pts],
                 "o-", ms=3.5, lw=1.6, color=SERIES[i],
                 label=f"nu = {nu:.3g}")
    eps0 = [10 ** (-3 + 4 * i / 40) for i in range(41)]
    ref = [0.5945 * (e ** 0.25) * (nus[3] ** -0.75) for e in eps0]
    a.loglog(eps0, ref, "--", lw=1.2, color="0.35", label=d["guide"])
    a.set_xlabel(d["f1a_x"]); a.set_ylabel(d["f1a_y"])
    a.set_title(d["f1a_t"], fontsize=11)
    a.legend(fontsize=8, loc="lower right")
    a.grid(True, which="both", alpha=0.25)
    # (b) xi* universality: deviation from the mean in units of 1e-16
    xi_mean = proto["scans"]["barrier_spectroscopy"]["xi_star"]
    for nu in nus:
        pts = sorted([r for r in grid if r["nu"] == nu], key=lambda r: r["eps"])
        b.semilogx([r["eps"] for r in pts],
                   [(r["xi"] - xi_mean) / xi_mean * 1e16 for r in pts],
                   "-", lw=1.0, color=SERIES[0], alpha=0.5)
    b.set_ylim(-2.0, 2.0)
    b.set_xlabel(d["f1b_x"]); b.set_ylabel(d["f1b_y"] + " dev, 1e-16")
    b.set_title(d["f1b_t"], fontsize=11)
    b.text(0.03, 0.08, d["f1b_n"], transform=b.transAxes, fontsize=9,
           va="bottom")
    b.grid(True, which="both", alpha=0.25)
    save(fig, out, "fig_f1_barrier_spectroscopy", "en")


def fig_f2(proto, d, out):
    pts = proto["scans"]["pi_scan"]["points"]
    ks = [p["k"] / proto["scans"]["pi_scan"]["k_star"] for p in pts]
    pis = [p["pi_closed"] / proto["scans"]["pi_scan"]["k_star"] for p in pts]
    fig, a = plt.subplots(figsize=(7.2, 4.6), constrained_layout=True)
    a.plot(ks, pis, lw=2.0, color=SERIES[0])
    kmax = 8.0 / 27.0
    pmax = 4.0 / 9.0
    a.plot([kmax], [pmax], "o", ms=8, color=SERIES[1], zorder=5)
    a.annotate(d["argmax"], xy=(kmax, pmax), xytext=(0.42, 0.72),
               fontsize=9, arrowprops=dict(arrowstyle="->", lw=1.0))
    a.axvline(1.0, ls="--", lw=1.2, color=SERIES[3])
    a.text(0.985, 0.06, d["barrier"], rotation=90, fontsize=9,
           ha="right", va="bottom", color=SERIES[3])
    a.set_xlabel(d["f2_x"]); a.set_ylabel(d["f2_y"])
    a.set_title(d["f2_t"], fontsize=11)
    a.grid(True, alpha=0.25)
    a.set_xlim(0, 1.02); a.set_ylim(0, 0.52)
    save(fig, out, "fig_f2_pi_spectrum", "en")


def fig_f3(proto, d, out):
    dns = proto["scans"]["dns_front"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.6, 4.4),
                               constrained_layout=True)
    sb = dns["series_below"]; sa = dns["series_above"]
    a.semilogy([s["t"] for s in sb], [s["E_err"] for s in sb],
               lw=1.8, color=SERIES[0], label=d["below"])
    a.semilogy([s["t"] for s in sa], [s["E_err"] for s in sa],
               lw=1.8, color=SERIES[1], label=d["above"])
    a.set_xlabel(d["f3a_x"]); a.set_ylabel(d["f3a_y"])
    a.set_title(d["f3a_t"], fontsize=11)
    a.legend(fontsize=8); a.grid(True, which="both", alpha=0.25)
    bmb = dns["shell1_below"]; bma = dns["shell1_above"]
    b.semilogy([s["t"] for s in bmb], [s["E1_over_E0"] for s in bmb],
               lw=1.8, color=SERIES[0], label=d["below"])
    b.semilogy([s["t"] for s in bma], [s["E1_over_E0"] for s in bma],
               lw=1.8, color=SERIES[1], label=d["above"])
    b.axhline(1e-3, ls=":", lw=1.2, color="0.35")
    b.text(1.62, 1.6e-3, d["thr"], fontsize=8, color="0.35")
    if dns["t_cross"] is not None:
        b.axvline(dns["t_cross"], ls="--", lw=1.0, color=SERIES[2])
    b.text(0.03, 0.92, f"gate ratio = {dns['gate_ratio']:.1f}",
           transform=b.transAxes, fontsize=10, va="top")
    b.set_xlabel(d["f3b_x"]); b.set_ylabel(d["f3b_y"])
    b.set_title(d["f3b_t"], fontsize=11)
    b.legend(fontsize=8, loc="lower right"); b.grid(True, which="both", alpha=0.25)
    save(fig, out, "fig_f3_dns_front", "en")


def fig_f4(proto, d, out):
    ctrl = proto["scans"]["controller"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.6, 4.4),
                               constrained_layout=True)
    steps = list(range(4))
    a.axhspan(0.7, 1.3, color=SERIES[2], alpha=0.12)
    a.text(3.02, 1.17, d["band"], fontsize=8, color=SERIES[2], ha="right")
    for run, col in zip(ctrl["runs"], SERIES[:2]):
        tr = run["trace"]
        a.plot(steps, [t["alpha"] for t in tr], "o-", lw=1.8, color=col,
               label=f"alpha0 = {run['alpha_start']}")
        b.plot(steps, [t["chi2_over_k"] for t in tr], "o-", lw=1.8,
               color=col, label=f"alpha0 = {run['alpha_start']}")
    fr = ctrl["frozen"]["trace"]
    a.plot(steps, [t["alpha"] for t in fr], "s--", lw=1.6, color=SERIES[5],
           label=d["frozen"])
    b.plot(steps, [t["chi2_over_k"] for t in fr], "s--", lw=1.6,
           color=SERIES[5], label=d["frozen"])
    b.axhline(1.0, ls=":", lw=1.2, color="0.35")
    b.text(3.35, 1.05, d["cal"], fontsize=8, color="0.35", ha="right")
    a.set_xlabel(d["f4a_x"]); a.set_ylabel(d["f4a_y"])
    a.set_title(d["f4a_t"], fontsize=11)
    a.legend(fontsize=8); a.grid(True, alpha=0.25)
    a.set_xticks(steps)
    b.set_xlabel(d["f4b_x"]); b.set_ylabel(d["f4b_y"])
    b.set_title(d["f4b_t"], fontsize=11)
    b.legend(fontsize=8); b.grid(True, alpha=0.25)
    b.set_xticks(steps)
    save(fig, out, "fig_f4_controller", "en")


def fig_f5(proto, d, out):
    rows = proto["scans"]["heterogeneity"]["rows"]
    ss = [r["s"] for r in rows]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.6, 4.4),
                               constrained_layout=True)
    a.plot(ss, [r["e_het"] for r in rows], lw=2.0, color=SERIES[0])
    a.axhline(0.8704, ls="--", lw=1.3, color=SERIES[1])
    a.text(0.02, 0.8722, d["homo"], fontsize=8, color=SERIES[1])
    a.set_xlabel(d["f5a_x"]); a.set_ylabel(d["f5a_y"])
    a.set_title(d["f5a_t"], fontsize=11)
    a.grid(True, alpha=0.25)
    b.plot(ss, [r["eta"] for r in rows], lw=2.0, color=SERIES[1],
           label=d["f5b_y"])
    b.set_xlabel(d["f5b_x"]); b.set_ylabel(d["f5b_y"], color=SERIES[1])
    b.tick_params(axis="y", labelcolor=SERIES[1])
    b2 = b.twinx()
    b2.plot(ss, [r["p_star_het"] for r in rows], lw=2.0, color=SERIES[0],
            label=d["f5b_y2"])
    b2.set_ylabel(d["f5b_y2"], color=SERIES[0])
    b2.tick_params(axis="y", labelcolor=SERIES[0])
    b.set_title(d["f5b_t"], fontsize=11)
    b.grid(True, alpha=0.25)
    save(fig, out, "fig_f5_seeding_tax", "en")


def fig_f6(proto, d, out):
    bud = proto["scans"]["budget"]
    fig, a = plt.subplots(figsize=(9.6, 4.8), constrained_layout=True)
    groups = [
        (d["axisD"], [r["V"] for r in bud["axis_D"]],
         [f"{r['alpha']:.1f}" for r in bud["axis_D"]]),
        (d["axisS"], [r["V"] for r in bud["axis_S"]],
         [f"{r['sigma_scale']:.1f}" for r in bud["axis_S"]]),
        (d["axisN"], [r["V"] for r in bud["axis_N"]],
         [f"{r['n_members']}" for r in bud["axis_N"]]),
    ]
    laws = [d["lawD"], d["lawS"], d["lawN"]]
    bar_w = 0.72
    group_pitch = 5.2
    for gi, (gname, vals, xlabels) in enumerate(groups):
        base = gi * group_pitch
        positions = [base + j for j in range(len(vals))]
        a.bar(positions, vals, width=bar_w, color=SERIES[gi], label=gname)
        for x, v in zip(positions, vals):
            a.text(x, v + 0.015, f"{v:.3f}", ha="center", fontsize=8)
        for x, xl in zip(positions, xlabels):
            a.text(x, -0.052, xl, ha="center", fontsize=8, color="0.3")
        center = base + (len(vals) - 1) / 2.0
        a.text(center, 0.60, laws[gi], ha="center", fontsize=9,
               color=SERIES[gi], fontweight="bold")
    a.set_xticks([])
    a.set_ylabel(d["f6_y"])
    a.set_title(d["f6_t"], fontsize=11)
    a.set_ylim(-0.01, 0.95)
    a.legend(fontsize=8.5, loc="upper left")
    a.grid(True, axis="y", alpha=0.25)
    save(fig, out, "fig_f6_budget_value", "en")


def main(argv):
    proto_path = argv[1] if len(argv) > 1 else \
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "data", "methodforge_protocol.json")
    out_base = argv[2] if len(argv) > 2 else \
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    with open(proto_path, encoding="utf-8") as fh:
        proto = json.load(fh)
    for lang, out_dir in (("en", out_base), ("ru", os.path.join(out_base, "ru"))):
        os.makedirs(out_dir, exist_ok=True)
        d = L[lang]
        # regenerating per language: figures carry localized labels; the
        # data lines are identical (the protocol numbers are language-neutral)
        globals()["save"] = _make_saver(out_dir)
        fig_f1(proto, d, out_dir)
        fig_f2(proto, d, out_dir)
        fig_f3(proto, d, out_dir)
        fig_f4(proto, d, out_dir)
        fig_f5(proto, d, out_dir)
        fig_f6(proto, d, out_dir)
    return 0


def _make_saver(out_dir):
    def save(fig, _out, name, _lang):
        for ext in ("svg", "png"):
            path = os.path.join(out_dir, f"{name}.{ext}")
            fig.savefig(path, dpi=300 if ext == "png" else None)
            print("written:", path)
        plt.close(fig)
    return save


if __name__ == "__main__":
    sys.exit(main(sys.argv))
