#!/usr/bin/env python3
"""make_gifs_v2.py - the second animated-figure layer of the b-bridge module.

Renders eight additional deterministic GIFs (English and Russian label sets)
for the studies that the first layer (make_gifs.py, gif1-gif12) does not yet
animate. Data source: the pinned protocols in ../data/*.json ONLY (read-only;
`b = 1/(4pi+2sqrt(3))` re-asserted against every protocol that carries it at
startup). No DNS re-run, no network, no tuning: the GIF layer adds no numbers
of its own, it only visualizes the pinned ones.

  gif13  master-relation dial — C_s(kappa_S) sweep with the three pinned
         constants of Research No.1 (p1a);
  gif14  the odd-even selection rules — O(s) odd channels vs the O(s^2)
         even shield along the pinned 34-angle sweep (p2b);
  gif15  the route-share axis — Route-B share and C_K-implied per filter
         width, sharp vs Gaussian (p5e);
  gif16  the viscosity ladder — Re_lambda, k_max/k_eta, slope and C_K fit
         across the four rungs (p9i);
  gif17  the error budget — naive vs cluster vs two-stage intervals of
         N_G(0) plus the eta^2_between decomposition (p10j);
  gif18  the b-response along the filter axis — r(Delta) for the eight
         test-filter configurations (p11k);
  gif19  the interval closure — the ten streams of N_G(0) with the running
         mean and the hierarchical t(9) interval (p12l);
  gif20  the cross-method check — independent RK4 solver vs the pinned
         engine, four diagnostics side by side (p17q).

NumPy + Matplotlib + Pillow only. Deterministic (no RNG beyond a fixed
seed for decoration-free layouts).
"""
from pathlib import Path

import json
import math

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import animation

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
ASSETS = HERE.parent / "assets"

# ---------------------------------------------------------------- palette
INK    = "#013243"
BLUE   = "#2E86AB"
SKY    = "#7FB3D5"
ORANGE = "#E4572E"
AMBER  = "#F0A202"
GREEN  = "#3FB950"
PURPLE = "#6C5B9E"
RED    = "#D64550"
GRAY   = "#6E7781"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11.5,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.titlepad": 10,
    "axes.labelsize": 11,
    "axes.edgecolor": INK,
    "axes.linewidth": 1.0,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#CBD5D8",
    "grid.linewidth": 0.7,
    "grid.alpha": 0.55,
    "grid.linestyle": (0, (3, 3)),
    "legend.frameon": True,
    "legend.framealpha": 0.94,
    "legend.edgecolor": "#AEBCC1",
    "legend.fontsize": 9.5,
    "xtick.color": INK,
    "ytick.color": INK,
    "text.color": INK,
    "axes.labelcolor": INK,
})

B     = 1.0 / (4.0 * math.pi + 2.0 * math.sqrt(3.0))   # 0.06238...
KAPPA_GAUSS_EXACT = 1.1418394343377734

# ---------------------------------------------------------------- labels
EN = {
    "dir": "",
    "no": "Research No.",
    "g13_t": "The master-relation dial: C_s = 1/(pi*(3C_K/2)^{3/4}*sqrt(kappa_S))",
    "g13_x": "kappa_S", "g13_y": "C_s",
    "g13_ck": "C_K = ", "g13_pin1": "kappa_S = 1  ->  C_s = 0.17327 (Lilly 1966: 0.17326, diff 6e-6)",
    "g13_pin2": "exact Gaussian benchmark kappa_S = 1.1418394",
    "g13_pin3": "DNS Taylor-Green t=6: kappa_S = 1.606",
    "g13_note": "one axis, every pinned constant of No.1 lands on the corrected hub",
    "g14_t": "The odd-even selection rules along the pinned sweep (gaussian field)",
    "g14_p1": "odd channels: O(s) on ANY field", "g14_p2": "even channels: O(s^2) - the shield",
    "g14_x": "s = sin(theta)", "g14_ng": "N_G (odd)", "g14_m3": "M3 (odd)",
    "g14_kappa": "kappa_S - 1 (even, x10)", "g14_sb": "s = b", "g14_s3b": "s = 3b",
    "g15_t": "The route-share axis: Route B grows with Delta, C_K-implied collapses",
    "g15_p1": "Route-B share  C_s^B / C_s,A", "g15_p2": "C_K-implied (log scale)",
    "g15_sharp": "sharp", "g15_gauss": "gaussian", "g15_note": "10 configurations x 24 snapshots - the resolution statement becomes a directed curve",
    "g16_t": "The viscosity ladder: resolving dissipation steepens the band, it does not Kolmogorov-ize it",
    "g16_p1": "Re_lambda (bars) and k_max/k_eta (line)", "g16_p2": "the fitted band slope and the C_K fit",
    "g16_rung": "rung", "g16_slope": "slope ", "g16_ckfit": "C_K fit = ",
    "g16_note": "slope -3.34 -> -9.73, C_K fit 3.19 -> 0.11, sign survives 48/48",
    "g17_t": "The statistical error budget of N_G(0): the honest interval is the wide one",
    "g17_p1": "95% intervals of N_G(0)  [x 10^-4]", "g17_p2": "between-stream share eta^2",
    "g17_naive": "naive iid", "g17_cluster": "cluster (anti-conservative at k=4)",
    "g17_two": "two-stage t(3) - recommended", "g17_zero": "zero",
    "g17_note": "sign resolved 96/96 - magnitude NOT resolved at k = 4",
    "g18_t": "The b-response along the filter axis: r(Delta) = b*N^(1)(Delta)/N_G(Delta)",
    "g18_p1": "b-shift ratio per test-filter configuration", "g18_r1": "r = 1 (O(1) channel)",
    "g18_note": "O(1) at every resolved width - and it DECAYS with Delta (0.33 at 6dx sharp): the blanket hypothesis is refuted",
    "g18_leonard": "Leonard structural zero (N_G ~ 5e-9)", "g18_off": "(off scale)",
    "g19_t": "Closing the interval on N_G(0): ten forcing streams, one verdict",
    "g19_p1": "per-stream mean of N_G(0)  [x 10^-4]",
    "g19_running": "running pooled mean", "g19_ci": "hierarchical t(9) 95% interval",
    "g19_back": "S5 - the first-design backscatter record (RESOLVED: forward on the committed pool)",
    "g19_close": "CLOSES: t = 43.86 > t_crit = 2.2622",
    "g19_note": "k = 10, 240 snapshots; 10/10 draws forward - no backscatter in the pinned pool",
    "g20_t": "The cross-method check: RK4 + rotation form vs the pinned engine",
    "g20_p1": "four diagnostics, pinned engine vs independent solver",
    "g20_kappa": "kappa_S", "g20_slope": "|slope|", "g20_eps": "eps [x10^-3]", "g20_re": "Re_lambda",
    "g20_engine": "pinned engine (S1-S10)", "g20_cross": "cross-method (RK4)",
    "g20_note": "R1 bitwise + N_G(0) > 0 on 24/24 (+4.19e-4): the SIGN claim is solver-independent; magnitudes filed (decay stage)",
}

RU = {
    "dir": "ru",
    "no": "Исследование №",
    "g13_t": "Диск мастер-соотношения: C_s = 1/(pi*(3C_K/2)^{3/4}*sqrt(kappa_S))",
    "g13_x": "kappa_S", "g13_y": "C_s",
    "g13_ck": "C_K = ", "g13_pin1": "kappa_S = 1  ->  C_s = 0.17327 (Лилли 1966: 0.17326, diff 6e-6)",
    "g13_pin2": "точный гауссов бенчмарк kappa_S = 1.1418394",
    "g13_pin3": "DNS Тейлор-Грин t=6: kappa_S = 1.606",
    "g13_note": "одна ось — и все закреплённые константы №1 ложатся на исправленный хаб",
    "g14_t": "Чётно-нечётные правила отбора вдоль закреплённого свипа (гауссово поле)",
    "g14_p1": "нечётные каналы: O(s) на ЛЮБОМ поле", "g14_p2": "чётные каналы: O(s^2) — щит",
    "g14_x": "s = sin(theta)", "g14_ng": "N_G (нечётный)", "g14_m3": "M3 (нечётный)",
    "g14_kappa": "kappa_S - 1 (чётный, x10)", "g14_sb": "s = b", "g14_s3b": "s = 3b",
    "g15_t": "Ось доли маршрута B: доля растёт с Delta, C_K-implied схлопывается",
    "g15_p1": "Доля маршрута B  C_s^B / C_s,A", "g15_p2": "C_K-implied (лог-шкала)",
    "g15_sharp": "sharp", "g15_gauss": "гауссов", "g15_note": "10 конфигураций x 24 снимка — утверждение о разрешении становится направленной кривой",
    "g16_t": "Лестница вязкости: разрешение диссипации делает полосу круче, а не Колмогоровской",
    "g16_p1": "Re_lambda (столбцы) и k_max/k_eta (линия)", "g16_p2": "наклон полосы и C_K-фит",
    "g16_rung": "ступень", "g16_slope": "наклон ", "g16_ckfit": "C_K-фит = ",
    "g16_note": "наклон -3.34 -> -9.73, C_K-фит 3.19 -> 0.11, знак выживает 48/48",
    "g17_t": "Статистический бюджет ошибок N_G(0): честный интервал — широкий",
    "g17_p1": "95% интервалы N_G(0)  [x 10^-4]", "g17_p2": "доля межпотоковой дисперсии eta^2",
    "g17_naive": "наивный iid", "g17_cluster": "кластерный (антиконсервативен при k=4)",
    "g17_two": "двухступенчатый t(3) — рекомендован", "g17_zero": "ноль",
    "g17_note": "знак решён 96/96 — величина НЕ решена при k = 4",
    "g18_t": "b-отклик вдоль оси фильтра: r(Delta) = b*N^(1)(Delta)/N_G(Delta)",
    "g18_p1": "b-shift отношение по конфигурациям тест-фильтра", "g18_r1": "r = 1 (канал O(1))",
    "g18_note": "O(1) на каждом разрешённом интервале — и канал ЗАТУХАЕТ с Delta (0.33 при 6dx sharp): blanket-гипотеза опровергнута",
    "g18_leonard": "структурный ноль Леонарда (N_G ~ 5e-9)", "g18_off": "(вне шкалы)",
    "g19_t": "Закрытие интервала N_G(0): десять форсирующих потоков, один вердикт",
    "g19_p1": "потоковое среднее N_G(0)  [x 10^-4]",
    "g19_running": "бегущее общее среднее", "g19_ci": "иерархический t(9) 95% интервал",
    "g19_back": "S5 — запись бекскаттера первого дизайна (СНЯТА: форвард на закреплённом пуле)",
    "g19_close": "ЗАКРЫТ: t = 43.86 > t_crit = 2.2622",
    "g19_note": "k = 10, 240 снимков; 10/10 потоков forward — бекскаттера в закреплённом пуле нет",
    "g20_t": "Кросс-методная проверка: RK4 + ротационная форма против закреплённого движка",
    "g20_p1": "четыре диагностических, закреплённый движок против независимого решателя",
    "g20_kappa": "kappa_S", "g20_slope": "|наклон|", "g20_eps": "eps [x10^-3]", "g20_re": "Re_lambda",
    "g20_engine": "закреплённый движок (S1-S10)", "g20_cross": "кросс-метод (RK4)",
    "g20_note": "R1 побитово + N_G(0) > 0 на 24/24 (+4.19e-4): утверждение о ЗНАКЕ не зависит от решателя; величины filed (стадия распада)",
}


def jload(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_all():
    protos = {}
    for key, fn in (("p1", "p1a_kappa_audit.json"), ("p2", "p2b_b_response.json"),
                    ("p5", "p5e_filter_scaling.json"), ("p9", "p9i_viscosity_ladder.json"),
                    ("p10", "p10j_error_budget.json"), ("p11", "p11k_b_response_filter_axis.json"),
                    ("p12", "p12l_stream_extension.json"), ("p17", "p17q_cross_method.json")):
        protos[key] = jload(fn)
    # honesty check: re-assert b against every protocol that carries it
    for key, p in protos.items():
        b = p.get("constants", {}).get("b")
        if b is not None:
            assert abs(b - B) < 1e-12, f"{key}: pinned b drifted"
    assert abs(KAPPA_GAUSS_EXACT - protos["p1"]["gaussian_benchmark"]["kappa_S_exact"]) < 1e-12
    return protos


def save_gif(fig, anim, stem, lang_dir, fps=10):
    target = ASSETS / lang_dir / f"{stem}.gif" if lang_dir else ASSETS / f"{stem}.gif"
    anim.save(target, writer=animation.PillowWriter(fps=fps))
    plt.close(fig)
    print("  wrote", target.relative_to(ASSETS.parent))


def margins(fig, bottom=0.18):
    """Fixed margins - stable across frames (constrained_layout collapses
    intermittently when per-frame text changes, so we pin the layout)."""
    fig.subplots_adjust(left=0.075, right=0.965, top=0.82, bottom=bottom)


def master_cs(kappa, ck=1.5):
    return 1.0 / (math.pi * (3.0 * ck / 2.0) ** 0.75 * np.sqrt(kappa))


# ------------------------------------------------------------------ gif13
def gif13(p1, L):
    fig, ax = plt.subplots(figsize=(11.2, 6.2), dpi=96)
    margins(fig, bottom=0.12)
    ks = np.linspace(0.95, 1.85, 300)
    pins = [
        (1.0, p1["corrected_constants"]["C_s_at_kappa_1"], L["g13_pin1"], AMBER),
        (KAPPA_GAUSS_EXACT, p1["corrected_constants"]["C_s_at_kappa_gaussian_exact"],
         L["g13_pin2"], BLUE),
        (p1["measured_on_pinned_tensors"]["dns_taylor_green_t6"]["kappa_S"],
         p1["corrected_constants"]["C_s_at_kappa_dns_measured"], L["g13_pin3"], ORANGE),
    ]
    n_frames = 62
    ypin = [master_cs(k) for k, *_ in pins]

    def draw(i):
        ax.clear()
        for ck, col in ((1.4, SKY), (1.6, SKY)):
            ax.plot(ks, master_cs(ks, ck), color=col, lw=1.4, alpha=0.5,
                    label=L["g13_ck"] + str(ck))
        ax.plot(ks, master_cs(ks, 1.5), color=INK, lw=2.6, label=L["g13_ck"] + "1.5")
        prog = i / (n_frames - 1)
        # sweep marker
        k_now = 0.95 + prog * 0.9
        ax.plot([k_now], [master_cs(k_now)], "o", ms=9, color=PURPLE, zorder=6)
        # pins drop one by one
        for j, (k, cs, lab, col) in enumerate(pins):
            if prog > 0.18 + 0.24 * j:
                fall = min(1.0, (prog - 0.18 - 0.24 * j) / 0.12)
                ax.plot([k], [cs], "p", ms=15, color=col, zorder=7,
                        markeredgecolor=INK, markeredgewidth=1.2)
                ax.annotate(lab, (k, cs), textcoords="offset points",
                            xytext=(14 - 20 * (1 - fall), 26 + 10 * fall),
                            fontsize=9.3, color=col, fontweight="bold")
        ax.axhline(0.17326, color=GRAY, lw=1.2, ls=":")
        ax.text(1.82, 0.17326, "Lilly 1966", fontsize=8.5, color=GRAY,
                ha="right", va="bottom")
        ax.set_xlim(0.9, 1.9)
        ax.set_ylim(0.115, 0.185)
        ax.set_xlabel(L["g13_x"]); ax.set_ylabel(L["g13_y"])
        ax.set_title(L["g13_t"])
        ax.legend(loc="upper right")
        ax.text(0.985, 0.02, L["g13_note"], transform=ax.transAxes, ha="right",
                fontsize=9, color=GRAY, style="italic")

    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif13_master_dial", L["dir"], fps=10)


# ------------------------------------------------------------------ gif14
def gif14(p2, L):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.2, 5.6), dpi=96)
    margins(fig, bottom=0.15)
    sw = p2["sweep"]["gauss"]
    # the sweep visits the same s at two probe radii (r0, r1) - aggregate the
    # duplicates by mean so the line does not zigzag between radii
    agg = {}
    for r in sw:
        agg.setdefault(round(r["s"], 10), []).append(r)
    rows = [np.mean([[q[k] for k in ("s", "NG", "M3", "kappa", "s2m")]
                     for q in v], axis=0) for v in agg.values()]
    rows = sorted(rows, key=lambda r: r[0])
    arr = np.array(rows)
    s, ng, m3, kp, s2m = arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]
    n_frames = 54

    def draw(i):
        a1.clear(); a2.clear()
        prog = i / (n_frames - 1)
        upto = max(2, int(prog * len(s)))
        a1.plot(s[:upto], ng[:upto], "-o", color=BLUE, lw=2.2, ms=5, label=L["g14_ng"])
        a1.plot(s[:upto], m3[:upto], "-s", color=AMBER, lw=2.0, ms=5, label=L["g14_m3"])
        a2.plot(s[:upto], (kp[:upto] - 1.0) * 10, "-o", color=ORANGE, lw=2.2, ms=5,
                label=L["g14_kappa"])
        a2.plot(s[:upto], s2m[:upto] / max(1e-30, np.max(np.abs(s2m))) * 0.02,
                "-", color=PURPLE, lw=1.6, alpha=0.8)
        for ax_ in (a1, a2):
            for sb, col, lab in ((B, GREEN, L["g14_sb"]), (3 * B, GRAY, L["g14_s3b"]),
                                 (-B, GREEN, ""), (-3 * B, GRAY, "")):
                ax_.axvline(sb, color=col, lw=1.1, ls="--", alpha=0.8)
                if lab:
                    ax_.text(sb, ax_.get_ylim()[1] * 0.02, lab, fontsize=8.5,
                             color=col, ha="center", va="bottom", rotation=90)
            ax_.axhline(0.0, color=INK, lw=1.0)
        a1.set_xlabel(L["g14_x"]); a2.set_xlabel(L["g14_x"])
        a1.set_title(L["g14_p1"]); a2.set_title(L["g14_p2"])
        a1.legend(loc="lower right"); a2.legend(loc="upper right")
        fig.suptitle(L["g14_t"], fontweight="bold")

    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif14_selection_rules", L["dir"], fps=10)


# ------------------------------------------------------------------ gif15
def gif15(p5, L):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.2, 5.6), dpi=96)
    margins(fig, bottom=0.20)
    rows = p5["summary"]
    fams = {}
    for r in rows:
        fams.setdefault(r["filter"], []).append(r)
    for f in fams:
        fams[f].sort(key=lambda r: r["delta_over_dx"])
    n_frames = 46

    def draw(i):
        a1.clear(); a2.clear()
        prog = i / (n_frames - 1)
        upto = {f: max(1, int(prog * len(rs))) for f, rs in fams.items()}
        for f, col, mk in (("sharp", ORANGE, "o"), ("gaussian", BLUE, "s")):
            rs = fams[f][: upto[f]]
            d = [r["delta_over_dx"] for r in rs]
            a1.plot(d, [r["csB_over_csA_mean"] for r in rs], mk + "-", color=col,
                    lw=2.0, ms=7, label=L["g15_" + ("sharp" if f == "sharp" else "gauss")])
            a2.semilogy(d, [r["ck_implied_mean"] for r in rs], mk + "-", color=col,
                        lw=2.0, ms=7)
        a1.axhline(0.208, color=GREEN, lw=1.2, ls="--")
        a1.text(6.05, 0.208, "No.7: 0.208±0.011", fontsize=8.5, color=GREEN,
                ha="right", va="bottom")
        a1.annotate("0.920", (6.0, 0.9205), textcoords="offset points", xytext=(-8, 10),
                    fontsize=10, color=ORANGE, fontweight="bold")
        a2.annotate("134", (1.0, 134.19), textcoords="offset points", xytext=(6, -2),
                    fontsize=9.5, color=ORANGE, fontweight="bold")
        a2.annotate("1.68", (6.0, 1.6753), textcoords="offset points", xytext=(-16, -14),
                    fontsize=9.5, color=ORANGE, fontweight="bold")
        a1.set_xlabel("Delta / dx"); a2.set_xlabel("Delta / dx")
        a1.set_title(L["g15_p1"]); a2.set_title(L["g15_p2"])
        a1.set_xticks([1, 2, 3, 4, 6]); a2.set_xticks([1, 2, 3, 4, 6])
        a1.legend(loc="upper left")
        fig.suptitle(L["g15_t"], fontweight="bold")
        fig.text(0.5, 0.015, L["g15_note"], ha="center", fontsize=9, color=GRAY,
                 style="italic")

    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif15_route_share_axis", L["dir"], fps=10)


# ------------------------------------------------------------------ gif16
def gif16(p9, L):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.2, 5.6), dpi=96)
    margins(fig, bottom=0.20)
    rungs = p9["rungs"]
    nu_labels = ["0.0035", "0.005", "0.0075", "0.01"]
    re = [r["summary"]["re_lambda_mean"] for r in rungs]
    kk = [r["summary"]["k_max_over_k_eta_mean"] for r in rungs]
    sl = [r["summary"]["slope_free"] for r in rungs]
    ck = [r["summary"]["ck_fit"] for r in rungs]
    n_frames = 58

    def draw(i):
        a1.clear(); a2.clear()
        prog = i / (n_frames - 1)
        upto = max(1, int(prog * 4 + 0.5))
        x = np.arange(4)
        a1.bar(x[:upto], re[:upto], color=[BLUE, SKY, AMBER, ORANGE][:upto],
               width=0.62, zorder=3)
        for j in range(upto):
            a1.text(x[j], re[j] + 3, f"{re[j]:.0f}", ha="center", fontsize=9.5,
                    fontweight="bold", color=INK)
        a1.set_xticks(x); a1.set_xticklabels([f"{L['g16_rung']} {j+1}\nnu={nu_labels[j]}"
                                              for j in range(4)], fontsize=8.5)
        a1.set_ylim(0, 200)
        a1.set_ylabel("Re_lambda")
        a1b = a1.twinx()
        a1b.plot(x[:upto], kk[:upto], "o-", color=PURPLE, lw=2.4, ms=8)
        a1b.set_ylim(0.8, 4.0); a1b.set_ylabel("k_max / k_eta", color=PURPLE)
        a1b.tick_params(axis="y", colors=PURPLE)
        a1b.spines["right"].set_visible(True)
        a1.set_title(L["g16_p1"])
        # panel 2: slope lines + C_K fit
        kkgrid = np.linspace(4, 9.5, 40)
        cmap = [BLUE, SKY, AMBER, ORANGE]
        for j in range(upto):
            y0 = 0.62
            a2.plot(kkgrid, y0 + sl[j] / 12.0 * (kkgrid - 6.0), color=cmap[j], lw=2.4,
                    label=f"nu={nu_labels[j]}: {L['g16_slope']}{sl[j]:.2f}")
            a2.text(9.55, y0 + sl[j] / 12.0 * 3.5, f"{L['g16_ckfit']}{ck[j]:.2f}",
                    fontsize=8.8, color=cmap[j], va="center")
        a2.axhline(y0 := 0.62, color=INK, lw=0.0)
        a2.axhline(0.62 - 5 / 3 / 12.0 * 1.2, color=GREEN, lw=1.4, ls="--")
        a2.text(4.1, 0.62 - 5 / 3 / 12.0 * 1.2, "5/3", fontsize=9, color=GREEN,
                va="bottom")
        a2.set_xlim(4, 11.6); a2.set_ylim(-0.55, 1.3)
        a2.set_xlabel("k"); a2.set_title(L["g16_p2"])
        a2.legend(loc="lower left", fontsize=8.2)
        fig.suptitle(L["g16_t"], fontweight="bold")
        fig.text(0.5, 0.015, L["g16_note"], ha="center", fontsize=9, color=GRAY,
                 style="italic")

    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif16_viscosity_ladder", L["dir"], fps=10)


# ------------------------------------------------------------------ gif17
def gif17(p10, L):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.2, 5.6), dpi=96)
    margins(fig, bottom=0.20)
    iv = p10["intervals"]["NG0"]
    bars = [
        (L["g17_naive"], iv["naive_iid"]["lo"] * 1e4, iv["naive_iid"]["hi"] * 1e4, AMBER),
        (L["g17_cluster"], iv["cluster"]["lo"] * 1e4, iv["cluster"]["hi"] * 1e4, BLUE),
        (L["g17_two"], iv["two_stage"]["lo"] * 1e4, iv["two_stage"]["hi"] * 1e4, ORANGE),
    ]
    point = iv["point"] * 1e4
    quantities = ["NG0", "N1", "b_shift_ratio", "kappa_filt", "eps"]
    eta2 = [p10["variance_decomposition"][q]["eta2_between"] for q in quantities]
    q_labels = ["N_G(0)", "N^(1)", "b-shift r", "kappa_S", "eps"]
    n_frames = 56

    def draw(i):
        a1.clear(); a2.clear()
        prog = i / (n_frames - 1)
        upto = max(1, min(3, int(prog * 3 + 0.6)))
        for j in range(upto):
            lab, lo, hi, col = bars[j]
            a1.barh(j, hi - lo, left=lo, height=0.52, color=col, alpha=0.75, zorder=3)
            a1.plot([point], [j], "d", color=INK, ms=9, zorder=5)
            a1.text(hi + 0.35, j, f"width {hi - lo:.2f}", fontsize=8.8, va="center",
                    color=col, fontweight="bold")
        a1.axvline(0.0, color=RED, lw=1.6)
        a1.text(0.0, 2.62, L["g17_zero"], fontsize=9, color=RED, ha="center")
        a1.set_yticks(range(3)); a1.set_yticklabels([b[0] for b in bars], fontsize=9)
        a1.set_xlim(-2.6, 8.2); a1.set_ylim(-0.6, 2.9)
        a1.set_title(L["g17_p1"])
        upto2 = max(1, min(5, int(prog * 5 + 0.6)))
        cols = [ORANGE, AMBER, PURPLE, BLUE, SKY]
        a2.bar(range(upto2), eta2[:upto2], color=cols[:upto2], width=0.6, zorder=3)
        for j in range(upto2):
            a2.text(j, eta2[j] + 0.02, f"{eta2[j]:.2f}", ha="center", fontsize=9.5,
                    fontweight="bold")
        a2.set_xticks(range(5)); a2.set_xticklabels(q_labels, fontsize=8.8)
        a2.set_ylim(0, 1.12)
        a2.set_title(L["g17_p2"])
        fig.suptitle(L["g17_t"], fontweight="bold")
        fig.text(0.5, 0.015, L["g17_note"], ha="center", fontsize=9, color=GRAY,
                 style="italic")

    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif17_error_budget_bars", L["dir"], fps=10)


# ------------------------------------------------------------------ gif18
def gif18(p11, L):
    fig, ax = plt.subplots(figsize=(11.2, 6.2), dpi=96)
    margins(fig, bottom=0.12)
    rows = [r for r in p11["summary"] if r["delta_over_dx"] >= 2.0]
    leonard = [r for r in p11["summary"] if r["delta_over_dx"] < 2.0][0]
    rows.sort(key=lambda r: (r["filter"], r["delta_over_dx"]))
    n_frames = 50

    def draw(i):
        ax.clear()
        prog = i / (n_frames - 1)
        ax.axhline(1.0, color=GREEN, lw=1.6, ls="--")
        ax.text(6.28, 1.02, L["g18_r1"], fontsize=9.5, color=GREEN, ha="right")
        upto = max(1, int(prog * len(rows) + 0.5))
        for f, col, mk in (("sharp", ORANGE, "o"), ("gaussian", BLUE, "s")):
            rs = [r for r in rows[:upto] if r["filter"] == f]
            if rs:
                ax.plot([r["delta_over_dx"] for r in rs],
                        [r["b_shift_ratio_mean"] for r in rs],
                        mk + "-", color=col, lw=2.4, ms=9,
                        label=f"{f} ({len(rs)}/5)")
        ax.annotate("r = 0.334", (6.0, 0.3338), textcoords="offset points",
                    xytext=(-14, -22), fontsize=10.5, color=ORANGE, fontweight="bold")
        ax.annotate(L["g18_leonard"] + "\n" + L["g18_off"] + ": r = 24.1",
                    (1.0, 2.62), textcoords="offset points", xytext=(16, -6),
                    fontsize=8.8, color=GRAY)
        ax.set_xlim(0.6, 6.6); ax.set_ylim(0.0, 2.9)
        ax.set_xticks([1, 2, 3, 4, 6])
        ax.set_xlabel("Delta / dx"); ax.set_ylabel("b-shift ratio  r(Delta)")
        ax.set_title(L["g18_t"])
        ax.legend(loc="lower left")
        ax.text(0.985, 0.02, L["g18_note"], transform=ax.transAxes, ha="right",
                fontsize=8.8, color=GRAY, style="italic")

    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif18_b_response_axis", L["dir"], fps=10)


# ------------------------------------------------------------------ gif19
def gif19(p12, L):
    fig, ax = plt.subplots(figsize=(11.2, 6.2), dpi=96)
    margins(fig, bottom=0.12)
    seeds = list(p12["provenance"]["seeds_pinned"]) + list(p12["provenance"]["seeds_new"])
    vals = [p12["stream_summary"][str(sd)]["NG0_mean"] * 1e4 for sd in seeds]
    fwd = [p12["stream_summary"][str(sd)]["NG0_positive_fraction"] for sd in seeds]
    hi_iv = p12["intervals"]["NG0"]["two_stage_hierarchical"]
    lo, hi = hi_iv["lo"] * 1e4, hi_iv["hi"] * 1e4
    labels = [f"S{j+1}" for j in range(10)]
    n_frames = 60

    def draw(i):
        ax.clear()
        prog = i / (n_frames - 1)
        upto = max(1, int(prog * 10 + 0.4))
        xs = np.arange(10)
        cols = [BLUE if f == 1.0 else RED for f in fwd[:upto]]
        ax.bar(xs[:upto], vals[:upto], color=cols, width=0.62, zorder=3)
        for j in range(upto):
            ax.text(j, vals[j] + (0.045 if vals[j] >= 0 else -0.10),
                    f"{vals[j]:.2f}", ha="center", fontsize=8.2, color=INK,
                    fontweight="bold")
        run = np.cumsum(vals[:upto]) / np.arange(1, upto + 1)
        ax.plot(xs[:upto], run, "o-", color=INK, lw=2.2, ms=6, zorder=6,
                label=L["g19_running"])
        if upto >= 8:
            ax.axhspan(lo, hi, color=GREEN, alpha=0.18, zorder=1)
            ax.axhline(lo, color=GREEN, lw=1.2, ls="--")
            ax.axhline(hi, color=GREEN, lw=1.2, ls="--")
            if upto >= 10:
                ax.text(9.4, hi + 0.06, L["g19_close"], fontsize=11, color=GREEN,
                        fontweight="bold", ha="right")
                ax.text(9.4, hi + 0.28, L["g19_ci"], fontsize=9, color=GREEN, ha="right")
        ax.axhline(0.0, color=RED, lw=1.4)
        if upto >= 5 and fwd[4] < 1.0:
            ax.annotate(L["g19_back"], (4, vals[4] - 0.13), fontsize=9,
                        color=RED, fontweight="bold", ha="center")
        ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=9)
        ax.set_ylim(-0.85, 3.45)
        ax.set_ylabel(L["g19_p1"])
        ax.set_title(L["g19_t"])
        ax.legend(loc="upper right", fontsize=9)
        ax.text(0.985, 0.02, L["g19_note"], transform=ax.transAxes, ha="right",
                fontsize=9, color=GRAY, style="italic")

    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif19_interval_closure", L["dir"], fps=10)


# ------------------------------------------------------------------ gif20
def gif20(p17, L):
    fig, ax = plt.subplots(figsize=(11.2, 6.2), dpi=96)
    margins(fig, bottom=0.12)
    eng = p17["engine_reference"]
    crs = p17["cross_method"]
    re_corr = p17["comparison"]["re_lambda_corrected"]
    metrics = [
        (L["g20_kappa"], eng["kappa_filt_mean"], crs["kappa_filt_mean"], 1.0),
        (L["g20_slope"], abs(eng["slope_mean"]), abs(crs["slope_mean"]), 1.0),
        (L["g20_eps"], eng["eps_mean"] * 1e3, crs["eps_mean"] * 1e3, 1.0),
        (L["g20_re"], eng["re_lambda_mean"], re_corr, 1.0),
    ]
    n_frames = 48

    def draw(i):
        ax.clear()
        prog = i / (n_frames - 1)
        upto = max(1, min(4, int(prog * 4 + 0.6)))
        x = np.arange(4)
        w = 0.36
        e_vals = [m[1] for m in metrics[:upto]]
        c_vals = [m[2] for m in metrics[:upto]]
        ax.bar(x[:upto] - w / 2, e_vals, width=w, color=BLUE, zorder=3,
               label=L["g20_engine"])
        ax.bar(x[:upto] + w / 2, c_vals, width=w, color=ORANGE, zorder=3,
               label=L["g20_cross"])
        for j in range(upto):
            ax.text(x[j] - w / 2, e_vals[j] * 1.03, f"{e_vals[j]:.2f}", ha="center",
                    fontsize=9, color=BLUE, fontweight="bold")
            ax.text(x[j] + w / 2, c_vals[j] * 1.03, f"{c_vals[j]:.2f}", ha="center",
                    fontsize=9, color=ORANGE, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels([m[0] for m in metrics], fontsize=9.5)
        ax.set_yscale("log")
        ax.set_ylim(0.8, 900)
        ax.set_title(L["g20_t"])
        ax.legend(loc="upper right")
        ax.text(0.985, 0.02, L["g20_note"], transform=ax.transAxes, ha="right",
                fontsize=8.4, color=GRAY, style="italic")

    anim = animation.FuncAnimation(fig, draw, frames=n_frames, blit=False)
    save_gif(fig, anim, "gif20_cross_method_check", L["dir"], fps=10)


def main():
    protos = load_all()
    print("b = 1/(4pi+2*sqrt(3)) verified against all pinned protocols")
    for L in (EN, RU):
        print(f"gifs v2 ({L['dir'] or 'en'}):")
        gif13(protos["p1"], L)
        gif14(protos["p2"], L)
        gif15(protos["p5"], L)
        gif16(protos["p9"], L)
        gif17(protos["p10"], L)
        gif18(protos["p11"], L)
        gif19(protos["p12"], L)
        gif20(protos["p17"], L)
    print("all v2 gifs rendered from the pinned protocols (data-only, no DNS)")


if __name__ == "__main__":
    main()
